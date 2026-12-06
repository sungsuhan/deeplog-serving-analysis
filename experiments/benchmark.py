"""
DeepLog 서빙 프레임워크 HTTP 부하 테스트.

측정 방식 — Closed-loop benchmark:
  동시에 N개의 요청을 항상 in-flight 상태로 유지한다.
  하나가 완료되면 즉시 다음 요청을 보내는 방식.
  → 프레임워크가 처리할 수 있는 최대 처리량을 측정하는 표준 기법.

  (반대 개념인 Open-loop는 정해진 RPS로 요청을 보내지만,
   서버가 따라오지 못하면 큐가 쌓여 지연이 폭발적으로 증가.)

concurrency sweep: 1 → 4 → 8 → 16 → 32 → 64
  낮은 concurrency: 단일 요청 지연시간 (latency-oriented)
  높은 concurrency: 최대 처리량 (throughput-oriented)
  → 논문의 "부하 단계별 성능 곡선" 그래프의 x축이 됨.

출력 CSV 컬럼:
  {framework}_{dataset}.csv
    framework, dataset, concurrency, n_requests, n_errors,
    throughput_rps, p50_ms, p99_ms, mean_ms, min_ms, max_ms,
    cpu_pct_mean, cpu_pct_max, mem_used_mb_mean,
    gpu_util_pct_mean, gpu_util_pct_max, gpu_mem_used_mb_mean
  {framework}_{dataset}_resources.csv  (--container/--monitor-gpu 지정 시)
    timestamp_unix, datetime_utc, framework, dataset, concurrency,
    cpu_pct, mem_used_mb, gpu_util_pct, gpu_mem_used_mb
    — latency 측정과 동일한 time.time() 기준 타임스탬프로 기록되어 사후에
      "이 시점에 concurrency=N이었다"를 대조할 수 있다.

사용법:
  python experiments/benchmark.py \\
    --framework fastapi --endpoint http://localhost:8000 \\
    --dataset hdfs --concurrency 1 4 8 16 32 64 --duration 30 \\
    --container <docker-container-id-or-name> --monitor-gpu

보조 실험용 옵션 (2026-12-05 추가 — 지정하지 않으면 본 측정과 동작이 같다):
  --framework triton-native
    래퍼 없이 Triton 서버(HTTP v2, 바이너리 텐서 확장)를 직접 호출한다. 래퍼가
    하던 one-hot 인코딩은 측정 전에 payload마다 한 번 미리 만들어 두고, 타이머에는
    Triton 호출(요청 전송~응답 수신)만 들어간다. 같은 세션의 triton(래퍼 경유)과
    비교해 래퍼 비용을 분해하는 용도이며, 응답 스키마가 다르므로 세 프레임워크
    본 비교를 대체하지 않는다. --endpoint는 Triton HTTP 주소(예: :8001).
  --gpu-ssh-host user@host
    nvidia-smi를 ssh로 원격 실행한다 — 부하 클라이언트를 서버와 다른 인스턴스에서
    돌릴 때(클라이언트 분리 측정) GPU는 서버 쪽에 있기 때문. docker stats는
    DOCKER_HOST 환경변수로 원격 데몬을 가리키면 그대로 동작한다.
  --log-client-cpu
    부하 클라이언트 프로세스·호스트의 CPU 사용률을 함께 기록한다(클라이언트가
    병목이 아니었음을 보이기 위함). 지정 시 CSV에 client_* 컬럼이 추가된다.
  --client-procs P   (2026-12-06 추가)
    부하 클라이언트를 P개 프로세스로 나눈다. 각 concurrency c를 워커에 c/P씩
    배분해 같은 시각에 시작하고, 지연시간 원본을 합쳐 백분위수를 계산한다.
    단일 프로세스 클라이언트가 코어 1개에서 포화돼 고 concurrency 구간이 클라이언트
    한계를 재던 문제를 피하기 위함. --log-client-cpu와 함께 쓰면 client_proc_cpu는
    메인+워커 합, client_worker_cpu_pct_max는 가장 바쁜 워커 1개의 CPU다.
"""

import argparse
import asyncio
import csv
import json
import os
import random
import re
import struct
import time
from datetime import datetime, timezone
from pathlib import Path

import httpx
import numpy as np
import psutil

_PROJECT_ROOT = Path(__file__).parent.parent


def _load_payloads(dataset: str, n_samples: int = 2000) -> list[dict]:
  """
  테스트 시퀀스를 무작위로 샘플링해 요청 payload 목록을 만든다.

  전체 데이터셋을 쓰지 않고 2000개만 샘플링하는 이유:
    CPU 메모리를 절약하면서도 충분히 다양한 입력으로 캐시 편향을 방지.
  """
  data_dir = _PROJECT_ROOT / "data" / "processed" / dataset
  seqs     = np.load(data_dir / "test.npy")  # (N, window_size)

  idx      = random.sample(range(len(seqs)), min(n_samples, len(seqs)))
  payloads = []
  for i in idx:
    payloads.append({
      "log_keys": seqs[i, :-1].tolist(),  # 입력 윈도우 (window_size-1개)
      "next_key": int(seqs[i, -1]),        # 실제 다음 키 (이상 판정용)
    })
  return payloads


# ── triton-native: Triton HTTP v2 바이너리 요청을 미리 만들어 둔다 ──────────────
_TRITON_MODEL = "deeplog"


def _triton_model_shape(endpoint: str) -> tuple[int, int]:
  """Triton 모델 메타데이터에서 (window-1, num_classes)를 읽는다.
  입력 텐서 shape은 [-1, window-1, num_classes] (config.pbtxt, dynamic batching)."""
  resp = httpx.get(f"{endpoint}/v2/models/{_TRITON_MODEL}", timeout=10.0)
  resp.raise_for_status()
  shape = resp.json()["inputs"][0]["shape"]
  return int(shape[-2]), int(shape[-1])


def _build_triton_bodies(endpoint: str, payloads: list[dict]
                         ) -> tuple[list[tuple[bytes, int]], int]:
  """payload마다 래퍼(serving/triton/app.py)와 같은 one-hot FP32 텐서를 만들고,
  tritonclient가 보내는 것과 같은 형식(JSON 헤더 + raw 바이너리)의 요청 본문으로
  직렬화한다. 측정 전에 한 번만 수행하므로 인코딩 비용은 타이머에 들어가지 않는다.
  반환: ([(본문, JSON 헤더 길이), ...], num_classes)"""
  seq_len, num_classes = _triton_model_shape(endpoint)
  bodies = []
  for p in payloads:
    keys = p["log_keys"]
    if len(keys) != seq_len:
      raise ValueError(f"log_keys 길이 {len(keys)} != Triton 입력 {seq_len}")
    x = np.zeros((1, seq_len, num_classes), dtype=np.float32)
    for i, k in enumerate(keys):
      x[0, i, k] = 1.0
    raw = x.tobytes()
    header = json.dumps({
      "inputs": [{
        "name": "input__0", "shape": list(x.shape), "datatype": "FP32",
        "parameters": {"binary_data_size": len(raw)},
      }],
      "outputs": [{"name": "output__0", "parameters": {"binary_data": True}}],
    }).encode()
    bodies.append((header + raw, len(header)))
  print(f"  [triton-native] 입력 shape=(1, {seq_len}, {num_classes})  "
        f"요청 본문 {len(bodies[0][0])} bytes  ({len(bodies)}개 미리 생성)")
  return bodies, num_classes


def _check_triton_response(resp: httpx.Response, num_classes: int) -> None:
  """응답이 output__0 로짓(num_classes개 FP32)을 담고 있는지 확인한다(최초 1회)."""
  hlen = int(resp.headers["Inference-Header-Content-Length"])
  meta = json.loads(resp.content[:hlen])
  out = meta["outputs"][0]
  n_bytes = out["parameters"]["binary_data_size"]
  if out["name"] != "output__0" or n_bytes != num_classes * 4:
    raise RuntimeError(f"Triton 응답 형식이 예상과 다름: {meta}")
  logits = struct.unpack(f"<{num_classes}f", resp.content[hlen:hlen + n_bytes])
  if not all(np.isfinite(logits)):
    raise RuntimeError("Triton 응답 로짓에 NaN/inf가 있음")


# ── 자원 사용률(CPU/메모리/GPU) 샘플링 ─────────────────────────────────────────
_MEM_UNIT_TO_MB = {"B": 1e-6, "KB": 1e-3, "MB": 1.0, "GB": 1000.0,
                   "KiB": 1 / 1024, "MiB": 1.0, "GiB": 1024.0}


def _parse_docker_mem(mem_usage: str) -> float | None:
  """docker stats의 '123.4MiB' 형태 문자열에서 MB 단위 수치만 추출한다."""
  m = re.match(r"([\d.]+)\s*([A-Za-z]+)", mem_usage.strip())
  if not m:
    return None
  value, unit = float(m.group(1)), m.group(2)
  return value * _MEM_UNIT_TO_MB.get(unit, 1.0)


async def _run_cmd(*args: str) -> str | None:
  """서브프로세스를 비동기로 실행해 stdout을 반환한다. 실패 시 None."""
  try:
    proc = await asyncio.create_subprocess_exec(
      *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL,
    )
    stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=5.0)
    if proc.returncode != 0:
      return None
    return stdout.decode().strip()
  except Exception:
    return None


_PROC = psutil.Process()


def _prime_client_cpu() -> None:
  """psutil.cpu_percent(interval=None)는 첫 호출이 항상 0이라 미리 한 번 호출한다."""
  psutil.cpu_percent(interval=None)
  _PROC.cpu_percent(interval=None)


async def _sample_once(container: str | None, monitor_gpu: bool,
                       gpu_ssh_host: str | None = None,
                       client_cpu: bool = False) -> dict:
  """CPU·메모리·GPU 사용률을 한 시점에 대해 샘플링한다."""
  sample = {
    "timestamp_unix":  time.time(),
    "cpu_pct":         None,
    "mem_used_mb":     None,
    "gpu_util_pct":    None,
    "gpu_mem_used_mb": None,
  }
  if client_cpu:
    # 직전 호출 이후 구간의 평균. host는 전체 코어 기준 %, process는 코어 1개=100%.
    sample["client_host_cpu_pct"] = psutil.cpu_percent(interval=None)
    sample["client_proc_cpu_pct"] = _PROC.cpu_percent(interval=None)
    if _WORKER_PROCS:
      # 다중 프로세스 클라이언트: 메인+워커 합(코어 수×100% 가능)과 가장 바쁜 워커 1개
      worker_pcts = []
      for w in _WORKER_PROCS:
        try:
          worker_pcts.append(w.cpu_percent(interval=None))
        except psutil.Error:
          pass
      sample["client_proc_cpu_pct"] += sum(worker_pcts)
      sample["client_worker_cpu_pct_max"] = max(worker_pcts, default=None)

  if container:
    out = await _run_cmd(
      "docker", "stats", "--no-stream", "--no-trunc",
      "--format", "{{.CPUPerc}}|{{.MemUsage}}", container,
    )
    if out:
      cpu_str, _, mem_str = out.partition("|")
      try:
        sample["cpu_pct"] = float(cpu_str.strip().rstrip("%"))
      except ValueError:
        pass
      mem_used, _, _ = mem_str.partition("/")
      sample["mem_used_mb"] = _parse_docker_mem(mem_used)
  else:
    # 특정 컨테이너를 지정하지 않으면 host 전체 CPU/메모리를 psutil로 대체 측정
    sample["cpu_pct"]     = psutil.cpu_percent(interval=None)
    sample["mem_used_mb"] = psutil.virtual_memory().used / 1e6

  if monitor_gpu:
    smi = ("nvidia-smi", "--query-gpu=utilization.gpu,memory.used",
           "--format=csv,noheader,nounits")
    if gpu_ssh_host:
      # ControlMaster로 연결을 재사용해 매 샘플마다 ssh 핸드셰이크를 하지 않는다.
      smi = ("ssh", "-o", "BatchMode=yes", "-o", "ControlMaster=auto",
             "-o", "ControlPath=/tmp/bench-ssh-%r@%h:%p", "-o", "ControlPersist=120",
             gpu_ssh_host, *smi)
    out = await _run_cmd(*smi)
    if out:
      first_line = out.splitlines()[0]  # 다중 GPU면 GPU 0만 사용
      try:
        util_str, mem_str = [p.strip() for p in first_line.split(",")]
        sample["gpu_util_pct"]    = float(util_str)
        sample["gpu_mem_used_mb"] = float(mem_str)
      except ValueError:
        pass

  return sample


async def _resource_sampler(
  container: str | None,
  monitor_gpu: bool,
  interval_s: float,
  level_state: dict,
  samples: list[dict],
  stop_event: asyncio.Event,
  gpu_ssh_host: str | None = None,
  client_cpu: bool = False,
) -> None:
  """
  벤치마크가 도는 동안 백그라운드에서 주기적으로 자원 사용률을 기록한다.

  latency 측정과 동일한 time.time() 기준 타임스탬프를 남겨, 사후에 특정
  concurrency 구간과 자원 사용률을 시간으로 대조할 수 있게 한다.
  """
  while not stop_event.is_set():
    sample = await _sample_once(container, monitor_gpu, gpu_ssh_host, client_cpu)
    sample["concurrency"] = level_state.get("concurrency")
    samples.append(sample)
    try:
      await asyncio.wait_for(stop_event.wait(), timeout=interval_s)
    except asyncio.TimeoutError:
      pass


def _summarize_resources(samples: list[dict], t_start: float, t_end: float,
                         client_cpu: bool = False) -> dict:
  """[t_start, t_end] 구간에 속하는 샘플만 모아 평균/최댓값을 계산한다."""
  window = [s for s in samples if t_start <= s["timestamp_unix"] <= t_end]

  def _agg(key: str, fn):
    vals = [s[key] for s in window if s.get(key) is not None]
    return round(fn(vals), 2) if vals else None

  agg = {
    "cpu_pct_mean":         _agg("cpu_pct", lambda v: sum(v) / len(v)),
    "cpu_pct_max":          _agg("cpu_pct", max),
    "mem_used_mb_mean":     _agg("mem_used_mb", lambda v: sum(v) / len(v)),
    "gpu_util_pct_mean":    _agg("gpu_util_pct", lambda v: sum(v) / len(v)),
    "gpu_util_pct_max":     _agg("gpu_util_pct", max),
    "gpu_mem_used_mb_mean": _agg("gpu_mem_used_mb", lambda v: sum(v) / len(v)),
  }
  if client_cpu:
    agg["client_host_cpu_pct_mean"] = _agg("client_host_cpu_pct", lambda v: sum(v) / len(v))
    agg["client_proc_cpu_pct_mean"] = _agg("client_proc_cpu_pct", lambda v: sum(v) / len(v))
    agg["client_proc_cpu_pct_max"]  = _agg("client_proc_cpu_pct", max)
    if any("client_worker_cpu_pct_max" in s for s in window):
      agg["client_worker_cpu_pct_max"] = _agg("client_worker_cpu_pct_max", max)
  return agg


async def _collect_level(
  endpoint: str,
  payloads: list[dict],
  concurrency: int,
  duration_s: int,
  triton_bodies: list[tuple[bytes, int]] | None = None,
  payload_offset: int = 0,
) -> tuple[list[float], int, float, float]:
  """
  고정 concurrency로 duration_s 초 동안 Closed-loop 부하를 가하고 원시 결과
  (지연시간 목록 ms, 오류 수, 시작·종료 wall-clock)를 돌려준다.

  asyncio.Semaphore로 동시 요청 수를 제한:
    Semaphore(N) → 최대 N개의 코루틴이 동시에 await 상태로 대기.
    하나가 완료되면 세마포어가 해제되어 다음 요청이 즉시 시작.

  triton_bodies가 주어지면(triton-native) payloads 대신 미리 만든 Triton
  바이너리 요청을 /v2/models/deeplog/infer로 보낸다. 그 외 동작은 동일.
  payload_offset은 다중 프로세스 클라이언트에서 워커마다 payload 순환 시작점을
  달리하려는 것(기본 0 = 단일 프로세스 본 측정과 동일).
  """
  if triton_bodies is not None:
    payloads = triton_bodies  # 순환 인덱싱만 공유
    infer_url = f"{endpoint}/v2/models/{_TRITON_MODEL}/infer"
  t_level_start = time.time()  # 자원 사용률 샘플과 대조할 wall-clock 시작 시각

  latencies: list[float] = []
  errors     = 0
  deadline   = time.monotonic() + duration_s
  payload_it = payload_offset
  semaphore  = asyncio.Semaphore(concurrency)

  async def _one_request(client: httpx.AsyncClient, payload) -> None:
    nonlocal errors, payload_it
    async with semaphore:
      t0 = time.perf_counter()
      try:
        if triton_bodies is None:
          resp = await client.post(f"{endpoint}/predict", json=payload)
        else:
          body, header_len = payload
          resp = await client.post(infer_url, content=body, headers={
            "Inference-Header-Content-Length": str(header_len),
            "Content-Type": "application/octet-stream",
          })
        resp.raise_for_status()
        latencies.append((time.perf_counter() - t0) * 1000.0)
      except Exception:
        errors += 1

  async with httpx.AsyncClient(
    timeout = httpx.Timeout(10.0),
    limits  = httpx.Limits(max_connections=concurrency + 10),
  ) as client:
    tasks: set[asyncio.Task] = set()

    while time.monotonic() < deadline or tasks:
      # 세마포어 슬롯을 채울 만큼 태스크를 생성
      while len(tasks) < concurrency and time.monotonic() < deadline:
        payload = payloads[payload_it % len(payloads)]
        payload_it += 1
        t = asyncio.create_task(_one_request(client, payload))
        tasks.add(t)

      if tasks:
        # 완료된 태스크를 제거하고 루프 계속
        done, tasks = await asyncio.wait(
          tasks, return_when=asyncio.FIRST_COMPLETED
        )

  return latencies, errors, t_level_start, time.time()


def _summarize_level(latencies: list[float], errors: int, duration_s: int,
                     t_level_start: float, t_level_end: float) -> dict:
  n = len(latencies)
  if n == 0:
    return {"n_requests": 0, "n_errors": errors,
            "t_start": t_level_start, "t_end": t_level_end}

  arr = np.array(latencies)
  return {
    "n_requests":     n,
    "n_errors":       errors,
    # throughput = 총 성공 요청 수 / 측정 시간 (RPS)
    "throughput_rps": round(n / duration_s, 2),
    # p50 (중앙값): 전형적인 요청의 지연시간
    "p50_ms":         round(float(np.percentile(arr, 50)), 3),
    # p99: 상위 1% 느린 요청의 지연시간 — SLA 기준으로 사용
    "p99_ms":         round(float(np.percentile(arr, 99)), 3),
    "mean_ms":        round(float(arr.mean()), 3),
    "min_ms":         round(float(arr.min()), 3),
    "max_ms":         round(float(arr.max()), 3),
    "t_start":        t_level_start,
    "t_end":          t_level_end,
  }


async def _run_concurrency_level(
  endpoint: str,
  payloads: list[dict],
  concurrency: int,
  duration_s: int,
  level_state: dict | None = None,
  triton_bodies: list[tuple[bytes, int]] | None = None,
) -> dict:
  """단일 프로세스(본 측정) 경로: 한 이벤트 루프에서 부하를 가하고 요약한다."""
  if level_state is not None:
    level_state["concurrency"] = concurrency
  latencies, errors, t0, t1 = await _collect_level(
    endpoint, payloads, concurrency, duration_s, triton_bodies=triton_bodies)
  return _summarize_level(latencies, errors, duration_s, t0, t1)


# ── 다중 프로세스 부하 클라이언트 (2026-12-06 추가, --client-procs > 1) ─────────
# 단일 프로세스 asyncio 클라이언트는 코어 1개를 넘지 못해, 클라이언트 분리 측정에서
# concurrency 16 이상부터 클라이언트 CPU가 100%에 붙고 처리량이 서버가 아니라
# 클라이언트 한계를 재게 됐다(EXPERIMENT.md 보조 실험 기록). 총 concurrency c를
# P개 워커 프로세스에 나눠(합 = c) 같은 wall-clock 시각에 동시에 시작시키고, 원시
# 지연시간을 모아 한 번에 백분위수를 계산한다 — 측정 지표 정의는 단일 프로세스와 같다.

_WORKER_PROCS: list[psutil.Process] = []  # 클라이언트 CPU 합산용


def _worker_main(cmd_q, res_q, endpoint, payloads, triton_bodies) -> None:
  """워커 프로세스: (concurrency, duration, start_at, offset) 명령마다 한 구간을 측정."""
  # 메인 프로세스와 같은 워밍업. 새 프로세스는 첫 httpx 클라이언트 생성(모듈 로드·
  # SSL 초기화)에 수 초가 걸려, 이걸 측정 구간 안에서 하면 deadline이 먼저 지나
  # 요청을 하나도 못 보낸다(로컬 드라이런에서 실제 발생, 2026-12-06).
  try:
    asyncio.run(_collect_level(endpoint, payloads, 1, 2, triton_bodies=triton_bodies))
    res_q.put("ready")
  except Exception as e:
    res_q.put(e)
    return
  while True:
    cmd = cmd_q.get()
    if cmd is None:
      return
    conc, duration_s, start_at, offset = cmd
    delay = start_at - time.time()
    if delay > 0:
      time.sleep(delay)
    try:
      res_q.put(asyncio.run(_collect_level(
        endpoint, payloads, conc, duration_s,
        triton_bodies=triton_bodies, payload_offset=offset)))
    except Exception as e:  # 워커 실패는 메인에서 측정 중단으로 처리
      res_q.put(e)


class _WorkerPool:
  def __init__(self, n_procs: int, endpoint, payloads, triton_bodies):
    import multiprocessing as mp
    ctx = mp.get_context("spawn")  # 이벤트 루프·스레드를 가진 부모를 fork하지 않는다
    self.res_q = ctx.Queue()
    self.cmd_qs = [ctx.Queue() for _ in range(n_procs)]
    self.procs = [ctx.Process(target=_worker_main, daemon=True,
                              args=(q, self.res_q, endpoint, payloads, triton_bodies))
                  for q in self.cmd_qs]
    for p in self.procs:
      p.start()
    for _ in self.procs:  # 모든 워커 워밍업 완료까지 대기
      r = self.res_q.get(timeout=180)
      if isinstance(r, Exception):
        raise RuntimeError(f"부하 워커 워밍업 실패: {r!r}")
    self.n_payloads = len(triton_bodies if triton_bodies is not None else payloads)
    _WORKER_PROCS[:] = [psutil.Process(p.pid) for p in self.procs]

  def run_level(self, concurrency: int, duration_s: int) -> dict:
    n = len(self.procs)
    shares = [concurrency // n + (1 if i < concurrency % n else 0) for i in range(n)]
    active = [(q, s, i) for i, (q, s) in enumerate(zip(self.cmd_qs, shares)) if s > 0]
    start_at = time.time() + 1.0  # 모든 워커가 명령을 받을 시간
    for q, s, i in active:
      q.put((s, duration_s, start_at, i * self.n_payloads // n))
    latencies: list[float] = []
    errors, t0, t1 = 0, float("inf"), 0.0
    for _ in active:
      r = self.res_q.get(timeout=duration_s + 120)
      if isinstance(r, Exception):
        raise RuntimeError(f"부하 워커 실패: {r!r}")
      lat, err, s0, s1 = r
      latencies += lat; errors += err; t0 = min(t0, s0); t1 = max(t1, s1)
    return _summarize_level(latencies, errors, duration_s, t0, t1)

  def close(self) -> None:
    for q in self.cmd_qs:
      q.put(None)
    for p in self.procs:
      p.join(timeout=10)
    _WORKER_PROCS.clear()


async def _benchmark(args: argparse.Namespace) -> None:
  payloads = _load_payloads(args.dataset)
  print(f"[Benchmark] framework={args.framework}  endpoint={args.endpoint}  "
        f"dataset={args.dataset}  payloads={len(payloads)}")

  triton_bodies = None
  if args.framework == "triton-native":
    triton_bodies, num_classes = _build_triton_bodies(args.endpoint, payloads)
    body, hlen = triton_bodies[0]
    resp = httpx.post(f"{args.endpoint}/v2/models/{_TRITON_MODEL}/infer",
                      content=body, timeout=10.0,
                      headers={"Inference-Header-Content-Length": str(hlen),
                               "Content-Type": "application/octet-stream"})
    resp.raise_for_status()
    _check_triton_response(resp, num_classes)
    print("  [triton-native] 응답 형식 확인 (output__0 로짓)")

  if args.log_client_cpu:
    _prime_client_cpu()

  # 워밍업: JIT 컴파일·커넥션 풀 초기화 등을 안정시키기 위해 5초 선행 실행
  print("  워밍업 (concurrency=1, 5s) ...")
  await _run_concurrency_level(args.endpoint, payloads, 1, 5,
                               triton_bodies=triton_bodies)

  # 자원 사용률 백그라운드 샘플러 — concurrency 레벨 루프와 동시에 계속 돈다
  resource_samples: list[dict] = []
  level_state: dict = {"concurrency": None}
  stop_event = asyncio.Event()
  sampler_task = None
  if args.container or args.monitor_gpu or args.log_client_cpu:
    sampler_task = asyncio.create_task(_resource_sampler(
      args.container, args.monitor_gpu, args.sample_interval,
      level_state, resource_samples, stop_event,
      gpu_ssh_host=args.gpu_ssh_host, client_cpu=args.log_client_cpu,
    ))
  else:
    print("  [자원 모니터링 비활성] --container 또는 --monitor-gpu 미지정")

  pool = None
  if args.client_procs > 1:
    pool = _WorkerPool(args.client_procs, args.endpoint, payloads, triton_bodies)
    if args.log_client_cpu:
      for w in _WORKER_PROCS:
        w.cpu_percent(interval=None)  # 첫 호출 0 방지
    print(f"  [다중 프로세스 클라이언트] 워커 {args.client_procs}개")

  results = []
  for c in args.concurrency:
    print(f"  concurrency={c:3d}  duration={args.duration}s ...", end="", flush=True)
    if pool is None:
      metrics = await _run_concurrency_level(
        args.endpoint, payloads, c, args.duration, level_state=level_state,
        triton_bodies=triton_bodies,
      )
    else:
      level_state["concurrency"] = c
      metrics = await asyncio.to_thread(pool.run_level, c, args.duration)
    resource_agg = _summarize_resources(
      resource_samples, metrics["t_start"], metrics["t_end"],
      client_cpu=args.log_client_cpu,
    )
    row = {
      "framework": args.framework, "dataset": args.dataset, "concurrency": c,
      **{k: v for k, v in metrics.items() if k not in ("t_start", "t_end")},
      **resource_agg,
    }
    results.append(row)
    print(f"  rps={metrics.get('throughput_rps')}  "
          f"p50={metrics.get('p50_ms')}ms  p99={metrics.get('p99_ms')}ms  "
          f"cpu={resource_agg['cpu_pct_mean']}%  gpu={resource_agg['gpu_util_pct_mean']}%"
          + (f"  client_proc_cpu={resource_agg['client_proc_cpu_pct_mean']}%"
             if args.log_client_cpu else "")
          + (f"  worker_max={resource_agg.get('client_worker_cpu_pct_max')}%"
             if args.log_client_cpu and pool is not None else ""))

  if pool is not None:
    pool.close()
  if sampler_task is not None:
    stop_event.set()
    await sampler_task

  # 결과 CSV 저장
  args.output.mkdir(parents=True, exist_ok=True)
  out_csv    = args.output / f"{args.framework}_{args.dataset}.csv"
  fieldnames = [
    "framework", "dataset", "concurrency", "n_requests", "n_errors",
    "throughput_rps", "p50_ms", "p99_ms", "mean_ms", "min_ms", "max_ms",
    "cpu_pct_mean", "cpu_pct_max", "mem_used_mb_mean",
    "gpu_util_pct_mean", "gpu_util_pct_max", "gpu_mem_used_mb_mean",
  ]
  if args.log_client_cpu:
    fieldnames += ["client_host_cpu_pct_mean", "client_proc_cpu_pct_mean",
                   "client_proc_cpu_pct_max"]
    if args.client_procs > 1:
      fieldnames += ["client_worker_cpu_pct_max"]
  with open(out_csv, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

  print(f"\n[Benchmark] 결과 저장 → {out_csv}")

  # 자원 사용률 시계열 원본 — latency 측정과 동일한 timestamp_unix 기준
  if resource_samples:
    res_csv = args.output / f"{args.framework}_{args.dataset}_resources.csv"
    res_fieldnames = [
      "timestamp_unix", "datetime_utc", "framework", "dataset", "concurrency",
      "cpu_pct", "mem_used_mb", "gpu_util_pct", "gpu_mem_used_mb",
    ]
    if args.log_client_cpu:
      res_fieldnames += ["client_host_cpu_pct", "client_proc_cpu_pct"]
      if args.client_procs > 1:
        res_fieldnames += ["client_worker_cpu_pct_max"]
    with open(res_csv, "w", newline="") as f:
      writer = csv.DictWriter(f, fieldnames=res_fieldnames)
      writer.writeheader()
      for s in resource_samples:
        extra = ({"client_host_cpu_pct": s.get("client_host_cpu_pct"),
                  "client_proc_cpu_pct": s.get("client_proc_cpu_pct")}
                 if args.log_client_cpu else {})
        if args.log_client_cpu and args.client_procs > 1:
          extra["client_worker_cpu_pct_max"] = s.get("client_worker_cpu_pct_max")
        writer.writerow({
          **extra,
          "timestamp_unix":  round(s["timestamp_unix"], 3),
          "datetime_utc":    datetime.fromtimestamp(
            s["timestamp_unix"], tz=timezone.utc
          ).isoformat(),
          "framework":       args.framework,
          "dataset":         args.dataset,
          "concurrency":     s.get("concurrency"),
          "cpu_pct":         s.get("cpu_pct"),
          "mem_used_mb":     s.get("mem_used_mb"),
          "gpu_util_pct":    s.get("gpu_util_pct"),
          "gpu_mem_used_mb": s.get("gpu_mem_used_mb"),
        })
    print(f"[Benchmark] 자원 사용률 로그 → {res_csv}")


def main() -> None:
  parser = argparse.ArgumentParser(description="DeepLog 서빙 프레임워크 부하 테스트")
  parser.add_argument("--framework",   required=True,
                      choices=["fastapi", "bentoml", "triton", "triton-native"],
                      help="triton-native: 래퍼 없이 Triton HTTP v2 직접 호출(보조 실험)")
  parser.add_argument("--endpoint",    required=True,
                      help="기본 URL (예: http://localhost:8000)")
  parser.add_argument("--dataset",     choices=["hdfs", "bgl"], required=True)
  parser.add_argument("--concurrency", type=int, nargs="+",
                      default=[1, 4, 8, 16, 32, 64],
                      help="동시 요청 수 목록 (기본값: 1 4 8 16 32 64)")
  parser.add_argument("--duration",    type=int, default=30,
                      help="concurrency 단계별 측정 시간(초) (기본값: 30)")
  parser.add_argument("--output",      type=Path,
                      default=Path(__file__).parent / "results")
  parser.add_argument("--container",   default=None,
                      help="자원 사용률을 측정할 Docker 컨테이너 이름/ID "
                           "(미지정 시 host 전체를 psutil로 대체 측정)")
  parser.add_argument("--monitor-gpu", action="store_true",
                      help="nvidia-smi로 GPU 사용률·메모리도 함께 기록")
  parser.add_argument("--sample-interval", type=float, default=1.0,
                      help="자원 사용률 샘플링 주기(초) (기본값: 1.0)")
  parser.add_argument("--gpu-ssh-host", default=None,
                      help="nvidia-smi를 이 호스트에서 ssh로 실행 (user@host, 클라이언트 분리 측정용)")
  parser.add_argument("--log-client-cpu", action="store_true",
                      help="부하 클라이언트의 host/process CPU 사용률도 기록 (client_* 컬럼 추가)")
  parser.add_argument("--client-procs", type=int, default=1,
                      help="부하 클라이언트 프로세스 수 (기본 1 = 본 측정과 동일). "
                           ">1이면 각 concurrency를 워커들에 나눠 동시에 건다")
  args = parser.parse_args()
  if args.client_procs < 1:
    parser.error("--client-procs는 1 이상이어야 합니다")

  asyncio.run(_benchmark(args))


if __name__ == "__main__":
  main()
