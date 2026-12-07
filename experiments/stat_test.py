"""
프레임워크 간 지연시간·처리량 분포 차이를 Mann-Whitney U 검정으로 비교한다.
CLAUDE.md "벤치마크 측정 규칙" — 결과 비교 시 통계 검정은 Mann-Whitney U 사용.

검정의 표본 단위: benchmark.py는 concurrency 레벨마다 p50/p99/throughput 등
"요약 통계"만 CSV에 저장하고 개별 요청의 원본 지연시간 배열은 저장하지 않는다.
대신 run_benchmark.sh가 순서 랜덤화 반복 측정을 여러 사이클(기본 3회) 도므로,
이 스크립트는 "사이클"을 검정의 표본 단위로 삼는다 — 예를 들어 concurrency=16
에서 FastAPI의 사이클별 p50 값 3개 vs Triton의 사이클별 p50 값 3개를 비교.

사이클 수가 적으면(n=3) Mann-Whitney U(양측)가 도달 가능한 최소 p-value가
제한된다(n1=n2=3이면 약 0.1) — 즉 사이클을 늘리지 않는 한 전통적 유의수준
(0.05)에 원천적으로 도달할 수 없는 경우가 생긴다. 이 스크립트는 그 한계를
결과와 함께 출력한다.

다중 비교 처리(2026-12-07 추가, 기존 컬럼은 그대로 두고 컬럼만 덧붙임):
  패밀리 = (데이터셋, concurrency, 지표) 하나. 패밀리마다
  1) Kruskal-Wallis로 프레임워크 전체에 차이가 있는지 먼저 보고(kw_p),
  2) 쌍별 Mann-Whitney U의 정확 순열 p-value(p_exact)에 패밀리 내 쌍 수
     (k개 프레임워크면 k(k-1)/2)로 Bonferroni 보정을 한다(p_bonferroni).
  p_exact를 따로 두는 이유: scipy mannwhitneyu는 값에 동점이 있으면 정확 분포
  대신 정규 근사로 넘어간다. 사이클 요약값은 소수 셋째 자리로 반올림돼 그룹 안
  동점이 흔해서, 두 그룹이 완전히 분리돼도(U=0) 정확값 0.0079 대신 0.0119가
  나오고 6쌍 Bonferroni 임계(0.0083)를 넘지 못하는 일이 생겼다(2026-12-07 확인).
  p_exact는 가능한 그룹 배정 C(n_a+n_b, n_a)개를 전부 열거해 중간 순위 기반 U의
  양측 확률을 직접 센다. 기존 p_value 컬럼(scipy 기본)은 그대로 둔다.
  significant_corrected = kw_p < 0.05 이고 p_bonferroni < 0.05.
  n=5 vs 5의 최소 p는 2/252 ≈ 0.0079라, 3쌍(임계 0.0167)·6쌍(임계 0.0083) 모두
  완전 분리된 경우 통과할 수 있다. 패밀리를 전체 검정으로 넓히면(예: 27건)
  n=5로는 어떤 차이도 통과할 수 없어 이 정의를 쓴다(Georges 외 OOPSLA'07의
  전체 검정→사후 쌍별 비교 2단계 구조).
  효과 크기 a12 = Vargha-Delaney Â12 = P(A > B) + 0.5·P(A = B) = U_A / (n_a·n_b).
  지연시간이면 a12=0은 "모든 사이클에서 A가 B보다 빠름", 처리량이면 a12=1이
  "모든 사이클에서 A가 B보다 높음"이다.

Usage:
  python experiments/stat_test.py --dataset hdfs
  python experiments/stat_test.py --dataset hdfs --concurrency 4 16 64
  # 보조 측정(2026-12-06, EXPERIMENT.md §8C) — triton-native 포함, 결과는 해당 디렉토리에
  python experiments/stat_test.py --dataset bgl     --results-dir experiments/results/supp_client_multiproc     --frameworks fastapi bentoml triton triton-native --concurrency 8 16 32 64
"""

import argparse
import itertools
from math import comb
from pathlib import Path

import pandas as pd
from scipy import stats

FRAMEWORKS = ["fastapi", "bentoml", "triton"]
DATASETS   = ["hdfs", "bgl"]
METRICS    = ["p50_ms", "p99_ms", "throughput_rps"]


def load_results(results_dir: Path, frameworks: list[str] = FRAMEWORKS) -> pd.DataFrame:
  """results_dir/cycle{N}/{framework}_{dataset}.csv를 전부 읽어 합친다.
  plot_results.py의 load_results와 로직이 같다 — 두 스크립트를 독립적으로
  실행할 수 있게 각자 자기완결적으로 유지했다."""
  cycle_dirs = sorted(results_dir.glob("cycle*"))
  if not cycle_dirs:
    raise FileNotFoundError(
      f"{results_dir} 아래에 cycle*/ 디렉토리가 없습니다.\n"
      "  Run: bash experiments/run_benchmark.sh"
    )

  frames = []
  for cycle_dir in cycle_dirs:
    cycle_num = int(cycle_dir.name.removeprefix("cycle") or -1)
    for fw in frameworks:
      for ds in DATASETS:
        csv_path = cycle_dir / f"{fw}_{ds}.csv"
        if csv_path.exists():
          df = pd.read_csv(csv_path)
          df["cycle"] = cycle_num
          frames.append(df)
  if not frames:
    raise FileNotFoundError(f"No result CSVs found under {results_dir}/cycle*/.")
  return pd.concat(frames, ignore_index=True)


def _min_reachable_p(n1: int, n2: int) -> float:
  """이 표본 크기에서 Mann-Whitney U(양측)가 도달 가능한 최소 p-value.
  가능한 순위 배열 C(n1+n2, n1)개 중 가장 극단적인 배열(양쪽 끝 각 1가지)의
  확률이라 최소 p ≈ 2/C(n1+n2, n1)."""
  return 2 / comb(n1 + n2, n1)


def _exact_mwu_p(a, b) -> float:
  """Mann-Whitney U 양측 정확 순열 p-value(동점은 중간 순위). n=5 vs 5면 252가지."""
  pooled = list(a) + list(b)
  ranks = stats.rankdata(pooled)
  n_a, n_b = len(a), len(b)
  offset = n_a * (n_a + 1) / 2
  center = n_a * n_b / 2
  u_obs = sum(ranks[:n_a]) - offset
  dev_obs = abs(u_obs - center) - 1e-9
  hits = total = 0
  for idx in itertools.combinations(range(n_a + n_b), n_a):
    total += 1
    if abs(sum(ranks[i] for i in idx) - offset - center) >= dev_obs:
      hits += 1
  return hits / total


def _kruskal(groups: list) -> tuple[float, float]:
  """패밀리 전체 검정. 모든 값이 같으면 scipy가 예외를 내므로 차이 없음(p=1)으로 둔다."""
  groups = [g for g in groups if len(g) >= 2]
  if len(groups) < 2:
    return float("nan"), float("nan")
  try:
    h, p = stats.kruskal(*groups)
  except ValueError:
    return 0.0, 1.0
  return float(h), float(p)


def run_tests(df: pd.DataFrame, dataset: str, concurrencies: list[int],
              frameworks: list[str] = FRAMEWORKS) -> pd.DataFrame:
  """(concurrency, metric, 프레임워크 쌍)마다 Mann-Whitney U를 돌려 표로 만든다."""
  rows = []
  sub = df[(df["dataset"] == dataset) & (df["concurrency"].isin(concurrencies))]
  n_pairs = len(frameworks) * (len(frameworks) - 1) // 2

  for concurrency in concurrencies:
    level_df = sub[sub["concurrency"] == concurrency]
    for metric in METRICS:
      kw_h, kw_p = _kruskal([
        level_df.loc[level_df["framework"] == fw, metric].dropna().to_numpy()
        for fw in frameworks
      ])
      for fw_a, fw_b in itertools.combinations(frameworks, 2):
        a = level_df.loc[level_df["framework"] == fw_a, metric].dropna().to_numpy()
        b = level_df.loc[level_df["framework"] == fw_b, metric].dropna().to_numpy()
        if len(a) < 2 or len(b) < 2:
          continue  # U 검정 자체가 성립하려면 그룹당 최소 2개 표본 필요

        u_stat, p_value = stats.mannwhitneyu(a, b, alternative="two-sided")
        p_exact = _exact_mwu_p(a, b)
        p_bonf = min(1.0, p_exact * n_pairs)
        rows.append({
          "dataset":            dataset,
          "concurrency":        concurrency,
          "metric":             metric,
          "framework_a":        fw_a,
          "framework_b":        fw_b,
          "n_a":                len(a),
          "n_b":                len(b),
          "median_a":           round(float(pd.Series(a).median()), 3),
          "median_b":           round(float(pd.Series(b).median()), 3),
          "u_statistic":        round(float(u_stat), 3),
          "p_value":            round(float(p_value), 4),
          "min_reachable_p":    round(_min_reachable_p(len(a), len(b)), 4),
          "significant_at_0.05": bool(p_value < 0.05),
          # ↓ 2026-12-07 추가 — 위 컬럼(보정 전)은 기존 CSV와 같게 유지
          "a12":                round(float(u_stat) / (len(a) * len(b)), 3),
          "kw_h":               round(kw_h, 3),
          "kw_p":               round(kw_p, 4),
          "p_exact":            round(p_exact, 4),
          "n_pairs":            n_pairs,
          "p_bonferroni":       round(p_bonf, 4),
          "significant_corrected": bool(kw_p < 0.05 and p_bonf < 0.05),
        })

  return pd.DataFrame(rows)


def main() -> None:
  parser = argparse.ArgumentParser(
    description="프레임워크 간 지연시간/처리량 분포 비교 (Mann-Whitney U)"
  )
  parser.add_argument("--dataset", choices=DATASETS, required=True)
  parser.add_argument("--results-dir", type=Path,
                      default=Path(__file__).parent / "results")
  parser.add_argument("--concurrency", type=int, nargs="+", default=[4, 16, 64],
                      help="검정할 concurrency 값 (기본값: 저/중/고 대표값 4 16 64 "
                           "- plot_results.py의 LOAD_LEVELS와 동기화)")
  parser.add_argument("--frameworks", nargs="+", default=FRAMEWORKS,
                      help="비교할 프레임워크 (기본값: 본 측정 3종). 보조 측정의 "
                           "triton-native(Triton 직접 호출)를 넣을 때만 지정")
  parser.add_argument("--output", type=Path, default=None,
                      help="결과 CSV 저장 경로 (기본값: {results-dir}/stat_test_{dataset}.csv)")
  args = parser.parse_args()

  df = load_results(args.results_dir, args.frameworks)
  # 사이클 수는 이 데이터셋에서 프레임워크별로 센다 — cycle*/ 디렉토리 전체를 세면
  # 다른 데이터셋이나 특정 프레임워크만 재측정한 사이클(HDFS Triton cycle6~8)까지
  # 포함돼 실제 표본 크기(n_a/n_b)보다 크게 출력된다(2026-11-30 수정, 출력만 해당 —
  # 검정 자체는 원래부터 그룹별 실제 표본으로 계산했다).
  per_fw = (df[df["dataset"] == args.dataset]
            .groupby("framework")["cycle"].nunique())
  n_cycles = int(per_fw.min()) if not per_fw.empty else 0
  print(f"[stat_test] dataset={args.dataset}  cycles={n_cycles}  "
        f"concurrency={args.concurrency}")
  if n_cycles < 3:
    print(f"[WARN] 사이클 수가 {n_cycles}개뿐입니다 - CLAUDE.md 권장(3사이클)보다 "
          "적으면 통계적 검정력이 더 낮습니다.")

  result_df = run_tests(df, args.dataset, args.concurrency, args.frameworks)
  if result_df.empty:
    print("[stat_test] 비교 가능한 데이터가 없습니다 (표본 부족 또는 결과 없음).")
    return

  out_path = args.output or (args.results_dir / f"stat_test_{args.dataset}.csv")
  result_df.to_csv(out_path, index=False)
  print(f"\n[stat_test] {len(result_df)}건 검정 완료 -> {out_path}")

  n1, n2 = int(result_df["n_a"].min()), int(result_df["n_b"].min())
  print(
    f"\n[주의] 사이클 수(프레임워크별 n={ {k: int(v) for k, v in per_fw.items()} })가 곧 검정의 표본 크기입니다. "
    f"n={n1} vs n={n2}에서 Mann-Whitney U(양측)가 도달 가능한 최소 p-value는 "
    f"약 {_min_reachable_p(n1, n2):.3f}입니다 - 이보다 작은 값이 안 나온다고 "
    "차이가 없다는 뜻은 아니며, 사이클 수를 늘리지 않는 한 통계적 유의성 판정 "
    "자체가 제한적입니다. median_a/median_b의 차이 크기(effect size)를 "
    "p-value와 함께 보고하는 걸 권장합니다."
  )

  n_pairs = int(result_df["n_pairs"].iloc[0])
  n_sig = int(result_df["significant_at_0.05"].sum())
  n_cor = int(result_df["significant_corrected"].sum())
  print(f"\n보정 전 p<0.05: {n_sig}/{len(result_df)}건  |  보정 후(Kruskal-Wallis "
        f"p<0.05 + 쌍별 Bonferroni x{n_pairs}): {n_cor}/{len(result_df)}건")
  lost = result_df[result_df["significant_at_0.05"] & ~result_df["significant_corrected"]]
  if not lost.empty:
    print("\n보정 후 유의성을 잃은 비교:")
    print(lost[["concurrency", "metric", "framework_a", "framework_b",
                "p_value", "p_exact", "p_bonferroni", "kw_p"]].to_string(index=False))


if __name__ == "__main__":
  main()
