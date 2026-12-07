"""
본 측정과 보조 측정(2026-12-06, EXPERIMENT.md §8C)을 한 그림에 겹쳐 그린다.

본 측정 그림(plot_results.py, fig1~6)은 건드리지 않는다. 이 스크립트는 두 측정의
차이(부하 클라이언트를 분리했을 때 무엇이 바뀌는지)를 보여주는 보조 그림만 만든다.

생성 그림(experiments/figures/):
  figS1_main_vs_supp.png   처리량·p99 vs concurrency — 본 측정(점선, 속 빈 표시)과
                           보조 측정(실선)을 데이터셋별로 겹침. Triton 직접 호출 포함.
  figS2_c1_latency.png     단일 요청(c=1) p50 — 래퍼 비용(Triton 래퍼 − Triton 직접) 표시
  figS3_server_cpu.png     보조 측정 서버 컨테이너 CPU vs concurrency — 처리량을 막는 곳

보조 측정 곡선은 §8C 표와 같은 규칙으로 잇는다: c=1·4는 보조 1(supp_client_split,
단일 프로세스 클라이언트), c=8 이상은 보조 2(supp_client_multiproc, 8프로세스).
보조 1에서 클라이언트 CPU가 포화된 셀(triton-native c=4)은 속 빈 표시로 구분한다 —
하한값이다. 모든 점은 사이클 중앙값, 에러바는 사이클 최소~최대.

Usage:
  python experiments/plot_supplementary.py
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd

# plot_results.py의 rcParams·한글 폰트 설정과 프레임워크 색을 그대로 쓴다(import 시 적용됨).
import plot_results as base

FRAMEWORKS = ["fastapi", "bentoml", "triton", "triton-native"]
LABELS = {"fastapi": "FastAPI", "bentoml": "BentoML",
          "triton": "Triton (래퍼)", "triton-native": "Triton (직접 호출)"}
COLORS = {**base.COLORS, "triton-native": "#8172B3"}
MARKERS = {**base.MARKERS, "triton-native": "D"}
DATASETS = base.DATASETS
DS_LABEL = base.DATASET_LABELS

SPLIT_LEVELS = [1, 4]          # 보조 1에서 가져오는 레벨
MP_LEVELS = [8, 16, 32, 64]    # 보조 2에서 가져오는 레벨
# 보조 1 단일 프로세스 클라이언트가 포화된 셀(client_proc_cpu 98~100%, §8C.1 *)
SATURATED = {("triton-native", 4)}


def load(results_dir: Path, frameworks: list[str]) -> pd.DataFrame:
  frames = []
  for cycle_dir in sorted(results_dir.glob("cycle*")):
    cycle = int(cycle_dir.name.removeprefix("cycle"))
    for fw in frameworks:
      for ds in DATASETS:
        path = cycle_dir / f"{fw}_{ds}.csv"
        if path.exists():
          df = pd.read_csv(path)
          df["cycle"] = cycle
          frames.append(df)
  if not frames:
    raise FileNotFoundError(f"{results_dir}/cycle*/ 아래 결과 CSV가 없습니다.")
  return pd.concat(frames, ignore_index=True)


def summarize(df: pd.DataFrame, col: str) -> pd.DataFrame:
  """(framework, dataset, concurrency)별 사이클 중앙값·최소·최대."""
  return (df.groupby(["framework", "dataset", "concurrency"])[col]
            .agg(median="median", lo="min", hi="max").reset_index())


def supp_combined(split: pd.DataFrame, mp: pd.DataFrame) -> pd.DataFrame:
  return pd.concat([split[split["concurrency"].isin(SPLIT_LEVELS)],
                    mp[mp["concurrency"].isin(MP_LEVELS)]], ignore_index=True)


def _errorbar(ax, s: pd.DataFrame, fw: str, **kw) -> None:
  s = s.sort_values("concurrency")
  ax.errorbar(s["concurrency"], s["median"],
              yerr=[s["median"] - s["lo"], s["hi"] - s["median"]],
              color=COLORS[fw], capsize=2, markersize=5, linewidth=1.6, **kw)


def _log2_x(ax) -> None:
  ax.set_xscale("log", base=2)
  ax.xaxis.set_major_formatter(ticker.ScalarFormatter())
  ax.set_xticks([1, 4, 8, 16, 32, 64])


def plot_main_vs_supp(main: pd.DataFrame, supp: pd.DataFrame, out: Path) -> None:
  metrics = [("throughput_rps", "Throughput (req/s)"), ("p99_ms", "P99 Latency (ms)")]
  fig, axes = plt.subplots(2, 2, figsize=(12, 9))
  fig.suptitle("본 측정(점선, 클라이언트 동거·단일 프로세스) vs 보조 측정(실선, 클라이언트 분리)",
               fontweight="bold", y=1.0)

  for col_i, ds in enumerate(DATASETS):
    for row_i, (metric, ylabel) in enumerate(metrics):
      ax = axes[row_i, col_i]
      m_sum = summarize(main[main["dataset"] == ds], metric)
      s_sum = summarize(supp[supp["dataset"] == ds], metric)
      for fw in FRAMEWORKS:
        m = m_sum[m_sum["framework"] == fw]
        if not m.empty:
          _errorbar(ax, m, fw, linestyle="--", marker=MARKERS[fw],
                    markerfacecolor="white", alpha=0.75)
        s = s_sum[s_sum["framework"] == fw]
        if s.empty:
          continue
        _errorbar(ax, s, fw, linestyle="-", marker=MARKERS[fw], label=LABELS[fw])
        sat = s[[(fw, c) in SATURATED for c in s["concurrency"]]]
        if not sat.empty:
          ax.scatter(sat["concurrency"], sat["median"], s=90, facecolors="white",
                     edgecolors=COLORS[fw], linewidths=1.6, zorder=5)
      _log2_x(ax)
      ax.set_yscale("log")
      ax.yaxis.set_major_locator(ticker.LogLocator(subs=(1, 2, 5)))
      ax.yaxis.set_minor_formatter(ticker.NullFormatter())
      ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:g}"))
      ax.set_title(f"{DS_LABEL[ds]} — {ylabel}")
      ax.set_xlabel("Concurrent Requests")
      ax.set_ylabel(ylabel + " (log)")

  handles, labels = axes[0, 0].get_legend_handles_labels()
  handles += [plt.Line2D([], [], color="gray", linestyle="--", marker="o",
                         markerfacecolor="white", label="본 측정"),
              plt.Line2D([], [], color="gray", linestyle="-", marker="o", label="보조 측정"),
              plt.Line2D([], [], color="gray", linestyle="", marker="o", markersize=9,
                         markerfacecolor="white", label="클라이언트 포화(하한값)")]
  fig.legend(handles=handles, loc="lower center", ncol=4, bbox_to_anchor=(0.5, -0.05))
  fig.text(0.5, -0.085, "점: 사이클 중앙값(n=5), 에러바: 사이클 최소~최대. 보조 측정은 "
           "c=1·4 보조 1(단일 프로세스), c≥8 보조 2(8프로세스).",
           ha="center", fontsize=9, color="dimgray")
  fig.tight_layout()
  base._save(fig, out / "figS1_main_vs_supp.png")


def plot_c1_latency(split: pd.DataFrame, out: Path) -> None:
  s = summarize(split[split["concurrency"] == 1], "p50_ms")
  fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
  fig.suptitle("단일 요청(c=1) P50 지연 — 래퍼 비용 분해 (보조 1)", fontweight="bold", y=1.02)
  for ax, ds in zip(axes, DATASETS):
    d = s[s["dataset"] == ds].set_index("framework").reindex(FRAMEWORKS)
    x = np.arange(len(FRAMEWORKS))
    ax.bar(x, d["median"], color=[COLORS[f] for f in FRAMEWORKS], alpha=0.85,
           yerr=[d["median"] - d["lo"], d["hi"] - d["median"]], capsize=3,
           edgecolor="white")
    for xi, v in zip(x, d["median"]):
      ax.text(xi, v * 1.02 + 0.05, f"{v:.2f}", ha="center", va="bottom", fontsize=9)
    wrap, native = d.loc["triton", "median"], d.loc["triton-native", "median"]
    ax.annotate("", xy=(3.55, wrap), xytext=(3.55, native),
                arrowprops=dict(arrowstyle="<->", color="black", lw=1.2))
    ax.hlines(wrap, 2, 3.55, colors="black", linestyles=":", linewidth=1)
    ax.text(3.65, (wrap + native) / 2, f"래퍼 비용\n{wrap - native:.2f} ms",
            va="center", fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels([LABELS[f].replace(" (", "\n(") for f in FRAMEWORKS])
    ax.set_xlim(-0.6, 4.5)
    ax.set_title(DS_LABEL[ds])
    ax.set_ylabel("P50 Latency (ms)")
  fig.tight_layout()
  base._save(fig, out / "figS2_c1_latency.png")


def plot_server_cpu(supp: pd.DataFrame, out: Path) -> None:
  if "cpu_pct_mean" not in supp.columns:
    print("[WARN] cpu_pct_mean 없음 - figS3 건너뜀")
    return
  s_all = summarize(supp, "cpu_pct_mean")
  fig, axes = plt.subplots(1, 2, figsize=(11, 4.5), sharey=True)
  fig.suptitle("보조 측정 — 서버 컨테이너 CPU 사용률 (100% = 코어 1개, 서버 4 vCPU)",
               fontweight="bold", y=1.02)
  for ax, ds in zip(axes, DATASETS):
    s = s_all[s_all["dataset"] == ds]
    for fw in FRAMEWORKS:
      f = s[s["framework"] == fw]
      if not f.empty:
        _errorbar(ax, f, fw, marker=MARKERS[fw], label=LABELS[fw])
    ax.axhline(100, color="gray", linestyle=":", linewidth=1)
    ax.text(1, 104, "코어 1개", fontsize=8, color="gray")
    _log2_x(ax)
    ax.set_title(DS_LABEL[ds])
    ax.set_xlabel("Concurrent Requests")
    ax.set_ylabel("CPU Usage (%)")
    ax.legend(fontsize=9)
  fig.text(0.5, -0.04, "Triton (래퍼)의 값은 Triton 서버 컨테이너 기준 — 래퍼 컨테이너 CPU는 "
           "기록하지 않았다(§8C.2).", ha="center", fontsize=9, color="dimgray")
  fig.tight_layout()
  base._save(fig, out / "figS3_server_cpu.png")


def main() -> None:
  here = Path(__file__).parent
  parser = argparse.ArgumentParser()
  parser.add_argument("--main-dir", type=Path, default=here / "results")
  parser.add_argument("--split-dir", type=Path, default=here / "results" / "supp_client_split")
  parser.add_argument("--mp-dir", type=Path, default=here / "results" / "supp_client_multiproc")
  parser.add_argument("--figures-dir", type=Path, default=here / "figures")
  args = parser.parse_args()

  # 본 측정은 있는 파일을 전부 쓴다 — HDFS Triton은 cycle4~8(1~3은 버그로 보관 처리,
  # _archived_buggy_triton/)이고 나머지는 cycle1~5라 모두 프레임워크·데이터셋별 5사이클이다
  # (stat_test.py와 같은 표본).
  main_df = load(args.main_dir, base.FRAMEWORKS)
  split = load(args.split_dir, FRAMEWORKS)
  mp = load(args.mp_dir, FRAMEWORKS)
  supp = supp_combined(split, mp)

  plot_main_vs_supp(main_df, supp, args.figures_dir)
  plot_c1_latency(split, args.figures_dir)
  plot_server_cpu(supp, args.figures_dir)


if __name__ == "__main__":
  main()
