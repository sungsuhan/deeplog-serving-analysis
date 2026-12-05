# 실증 벤치마크 비교 연구의 석사 논문 기여 요건과 심사자 비판 포인트 (DeepLog 서빙 비교에 적용)

> 작성일: 2026-12-01. 각 항목에 출처 URL 명시. "확인된 사실(Cited Findings)"과 "추론(Inferences)"을 분리했다.
> 대상 설계 요약: 동일 소형 DeepLog LSTM을 FastAPI / BentoML / Triton(자체 HTTP 래퍼 경유)으로 서빙, 부하 생성 클라이언트가 서버와 같은 4 vCPU g4dn.xlarge에 동거, concurrency 6단계, 무작위 순서 5사이클, 쌍별 Mann-Whitney U(데이터셋당 27검정, 다중비교 보정 없음), 두 데이터셋을 다른 날짜·인스턴스에서 측정, GPU 사용률 <15%, 결론 범위는 "소형 모델에서는 프레임워크 오버헤드가 지연을 지배".

## Q1. 석사 논문 평가 기준에서 실증/엔지니어링형 비교 연구는 기여로 인정되는가?

### Takeaway
확인 가능한 국제 CS 석사 가이드라인은 "독창적 학문 기여는 석사 합격의 전제조건이 아니며(박사 요건), 비교 연구(comparative study)는 정식 연구 방법 유형"이라고 명시한다. 독창성은 등급을 가르는 한 축일 뿐 합격선은 "역량 있는 독립적 연구 수행·방법의 타당성"에 있다. 한국 대학(성균관대 포함)의 공식 채점 루브릭은 공개 자료에서 확인하지 못했다.

### Cited Findings
- University of Antwerp CS 석사 논문 가이드라인: 논문은 CS 하위 분야의 방법·기법·도구에 대한 이론적 통찰과 실무 경험을 보여야 하며, "The delivery of an original contribution to said scientific domain is not a prerequisite for a successful thesis. Such a contribution is required for a doctoral dissertation (PhD)." — [UAntwerp Guidelines Master's Thesis CS (2021)](https://esp.uantwerpen.be/get-document/GuidelinesMasterThesisComputerScienceJune2021FINAL.pdf)
- 같은 문서는 평가 시 논문을 연구 방법 유형별로 분류하며 "Comparative Study"를 독립 유형으로 둔다: "a scientific method to compare different techniques (tools, methods) in order to solve a certain kind of problem"; 기법은 새롭지 않지만 어느 쪽이 항상 좋은지 불분명한 경우이고, 실험은 "어떤 기법에도 유리하지 않은(that don't favor any particular technique)" 기준 목록을 만들어 비교한다. 요건: 문제가 비자명하고 유용할 것, 기법이 둘 이상 존재할 것, 어느 기법이 때로 더 낫다고 믿을 근거가 있을 것. — [UAntwerp Guidelines](https://esp.uantwerpen.be/get-document/GuidelinesMasterThesisComputerScienceJune2021FINAL.pdf)
- 같은 문서: 최소 요건은 학생이 독립적으로 주제에 대한 통찰을 얻었고, 복잡한 주제를 동료 학생이 이해할 수준으로 제시할 수 있음을 보이는 것. — [UAntwerp Guidelines](https://esp.uantwerpen.be/get-document/GuidelinesMasterThesisComputerScienceJune2021FINAL.pdf)
- Leiden LIACS 석사 루브릭은 독창성을 "지식·데이터·방법을 검증/확장하지 못함"부터 "방법·데이터·통찰에 기여"까지의 등급 척도로 다루고, 독립성을 별도 항목으로 평가한다(검색 요약 기준, 원문 미열람). — [LIACS master thesis rubric](https://universiteitleiden.nl/binaries/content/assets/science/liacs/board-of-examiners/liacs-master-thesis-rubric.pdf)
- Tampere(TUNI) CS 채점 가이드: 최상위 등급은 저자의 상당한 독립적 기여를 요구하고, 하위 등급은 본인 기여가 modest한 경우로 서술(검색 요약 기준). — [TUNI CS grading 2020](https://content-webapi.tuni.fi/proxy/public/2020-11/opas_cs_grading_2020.pdf)
- 한국: 법령 별표의 "논문내용 평가표"(100점) 예시는 주제(참신성·독창성) 10점, 구성체제 20점, 자료 수집·활용 20점, 연구 실적과 대안의 실용성(충분한 증거로 입증, 적용 가능성, 선행연구 대비 창의성) 30점, 서술·논리 20점으로 구성 — 공공기관 양식이며 대학원 표준이 아님. — [law.go.kr 별표 양식](https://www.law.go.kr/LSW/flDownload.do?flSeq=161649843)
- 명지대 대학원 규정: 1차로 "논문내용의 타당성과 적격성"을 심사해 수정·보완 후 공개구술시험, 심사위원 개별 100점 만점 80점 이상 합격(검색 요약 기준). — [명지대 대학원](https://www.mju.ac.kr/gs/2773/subview.do?)
- 성균관대: 공개 자료에서는 제출 절차(심사 통과 후 기한 내 전자파일·인쇄본 제출, 석사 인쇄본 3부 등)만 확인되고 채점 항목은 찾지 못함. — [SKKU 학위논문 제출 공지](https://saint.skku.edu/05_03/443), [does.skku.edu 자료](https://does.skku.edu/files/97)

### Inferences
- 범위가 명확한 비교 평가(세 프레임워크, 동일 모델, 통제된 부하)는 국제 기준상 석사 수준 연구 유형으로 충분히 정당화된다. 심사 쟁점은 "새롭냐"보다 **"비교가 공정하고 방법이 타당하냐"**(Antwerp의 "어떤 기법에도 유리하지 않은 기준", 한국 양식의 "충분한 증거로 입증")로 이동한다.
- 따라서 논문의 기여 문장은 "새 시스템 제안"이 아니라 (1) 통제된 측정 방법론(무작위 순서·반복·비모수 검정), (2) 로그 이상탐지 소형 LSTM이라는 구체 워크로드에서의 정량 결과, (3) "소형 모델에서는 프레임워크 오버헤드가 지배"라는 실무적 판단 근거, (4) 재현 가능한 아티팩트(스크립트·CI)로 쓰는 것이 기준에 맞는다.

### Gaps
- 성균관대 일반대학원/빅데이터학과의 석사 심사 평가표(항목·배점)는 공개 웹에서 찾지 못함 — 학과 행정실·지도교수 확인 필요.
- 한국 대학원 중 "비교 연구형 석사 논문"을 명시적으로 허용/규정하는 문구는 찾지 못함.

## Q2. 벤치마킹 방법론 모범 사례: 반복, 통계, 부하 생성기, 워밍업, 중앙값·백분위, 효과크기, 다중비교

### Takeaway
Hoefler & Belli(SC'15)는 비결정적 데이터에 대해 정규성 가정 없이 신뢰구간·비모수 비교(Kruskal-Wallis 등)를 권하고, 비모수 CI에는 n>5 측정이 필요하다고 명시한다. Heiser의 "benchmarking crimes"는 분산 미보고·경쟁자 불공정 설정·플랫폼 미기재·상대값만 보고를 범죄로 꼽는다. MLPerf는 표준화된 독립 부하 생성기, 최소 60초·대량 쿼리, 꼬리 지연 기준을 규정한다. 부하 생성기 동거(co-location)와 closed-loop 측정은 잘 알려진 함정이다.

### Cited Findings
**Hoefler & Belli, "Scientific Benchmarking of Parallel Computing Systems" (SC'15)** — [PDF](https://htor.inf.ethz.ch/publications/img/hoefler-scientific-benchmarking.pdf)
- 3개 학회 120편(적용 가능 95편) 조사: 비결정적 데이터를 보고하면서 분산 척도를 언급한 논문은 15편, 평균의 신뢰구간 보고는 2/95편, 통계적 논증으로 결과를 비교한 논문은 없음, 중앙값을 통계적으로 건전하게 비교한 논문도 0/95.
- Rule 1(일반화): 절대값 없이 비율만 보고하지 말 것.
- Rule 2: 표준 벤치마크의 일부만 보고하거나 **시스템 자원을 전부 쓰지 않는 이유를 명시**할 것; 최선 결과만이 아닌 모든 결과 보고.
- Rule 3/4: 비용은 산술평균, 비율(rate)은 조화평균; 비율(ratio) 요약은 피하고 불가피하면 기하평균.
- Rule 5: 측정값이 결정적인지 보고하고, 비결정적이면 신뢰구간 보고.
- Rule 6: 표본 수만 보고 정규성을 가정하지 말고 진단(Q-Q 플롯 등) 수행.
- Rule 7: 비결정적 데이터는 통계적으로 건전하게 비교(겹치지 않는 CI, ANOVA 등). 비모수 Kruskal-Wallis로 중앙값 비교, 분위수 회귀(quantile regression)로 임의 분위수 비교 제시.
- Rule 8: 평균·중앙값이 적절한지 검토 — 최악 지연 같은 문제는 다른 백분위가 필요.
- Rule 9: 모든 변동 요인과 수준, 전체 실험 환경(SW·HW·기법) 문서화.
- Rule 11: 가능하면 상한 성능(upper bound)을 제시해 해석을 돕기.
- Rule 12: 해석에 필요한 만큼 플롯하고, 보간이 유효할 때만 선으로 연결.
- 워밍업: 작업 상태를 온디맨드로 구축하는 시스템은 첫 측정 반복을 평균에서 제외; 충분한 측정이면 중앙값엔 영향 없음. 캐시 warm/cold 상태 고려.
- 측정 횟수: 분포 미지 시 k회마다 CI를 재계산해 목표 정밀도 도달 시 중단; "n > 5 measurements are needed to assess confidence intervals nonparametrically."

**Gernot Heiser, "Systems Benchmarking Crimes"** — [gernot-heiser.org](https://gernot-heiser.org/benchmarking-crimes.html)
- Selective data set: 시스템에 유리한 부하 범위만 고르고 중요한 범위를 생략하는 것.
- Throughput loss ≠ overhead: 처리량 감소율이 아닌 전체 CPU 부하·단위당 비용을 비교. "Offloading to a free core"(추가 코어의 부하를 비용에서 제외)는 부정행위.
- No significance indication: 분산 없는 평균은 오해 소지 — 표준편차 보고, 의심되면 검정.
- Unfair treatment of competitors: 경쟁 시스템도 자기 시스템만큼 튜닝하고 설정을 문서화할 것.
- Missing platform specification(HW·OS·버전), missing sub-benchmark results, relative numbers only.
- 모범 사례: 여러 번 실행해 표준편차 확인(1% 초과 시 조사), 측정 순서를 바꿔 캐시/간섭 효과 탐지, 워밍업, 조용한(quiescent) 시스템, 이상치는 명시적 통계 절차로만 제거.

**Georges, Buytaert, Eeckhout, "Statistically Rigorous Java Performance Evaluation" (OOPSLA'07)** — [요약: The Morning Paper](https://blog.acolyer.org/2017/11/06/statistically-rigorous-java-performance-evaluation/), [원문 PDF](https://dri.es/files/oopsla07-georges.pdf)
- 50편 Java 성능 논문 조사 결과 방법론 합의 부재; 흔한 방법(best-of-N 등)은 최대 16% 비교에서 오해를 낳고 최대 3%에서 틀린 결론.
- 여러 VM invocation(=독립 반복) + 95% CI; 30개 미만 표본은 t 분포; 정상상태는 마지막 k회 변동계수(CoV)가 0.01~0.02 이하가 되는 지점으로 판단.
- 셋 이상 비교는 ANOVA 후 Tukey HSD로 어떤 쌍이 다른지 판별(=다중비교 통제).
- 단일 수치 보고 시 best/worst보다 평균·중앙값이 낫다.
- (블로그 댓글, 논문 아님) 비정규 지연 데이터엔 Mann-Whitney U·부트스트랩 제안.

**MLPerf Inference (Reddi et al., ISCA 2020)** — [arXiv HTML](https://arxiv.org/html/1911.02549v2)
- 시나리오: Single-stream(90번째 백분위 지연), Multistream, Server(Poisson 도착, 지연 한도 내 QPS), Offline(처리량).
- 모든 실행 최소 60초; Server 99백분위 보장용 쿼리 수 270,336(99% 신뢰도, 마진=(1−백분위)/20에서 도출); Server는 5회 실행 후 최소값 보고.
- LoadGen: 제출자 코드와 분리된 표준 C++ 트래픽 생성기 — 도착 시점·타이밍·정확도 로깅이 모든 제출에 동일 규칙으로 적용되도록.
- 허용 최적화: 수학적 등가 재구현, **dynamic batch sizing**, 연산 융합 등; 금지: 재학습·가지치기("to ensure comparability"), 캐싱, 데이터셋/LoadGen 특화 최적화.

**부하 생성기 동거·측정 방식 함정**
- Coordinated omission: closed-loop 부하 생성기가 서버 지연에 동기화되어 최악 샘플을 누락하는 측정 방법론 문제(Gil Tene). wrk2는 계획된 송신 시각 기준으로 지연을 측정해 이를 회피. — [wrk2 README](https://raw.githubusercontent.com/giltene/wrk2/master/README.md), [mechanical-sympathy 토론](https://groups.google.com/g/mechanical-sympathy/c/icNZJejUHfE)
- closed-system 부하 생성기(이전 요청 완료가 다음 요청을 트리거)가 원인. — [arXiv 2405.11182](https://arxiv.org/pdf/2405.11182)
- AWS Graviton perf runbook: 부하 생성기가 한계에 가까우면 SUT가 아닌 생성기 용량을 측정하게 됨; 생성기 사용률 약 50% 이하 유지 권고. — [AWS Graviton runbook](https://aws.github.io/graviton/perfrunbook/configuring_your_loadgen.html)
- HP Labs 보고서: 클라이언트 호스트 CPU·메모리(JVM)가 실제 병목이었고, 워크로드 생성기가 크게 부정확해 확장성 추정이 틀릴 수 있음. — [HPL-2010-163](https://cs.uwaterloo.ca/~brecht/courses/854-Experimental-Performance-Evaluation-2018/readings/new/HPL-2010-163.pdf)
- 같은 머신에서 트래픽을 생성하면 측정 대상과 경쟁; 같은 호스트의 VM도 CPU 공유. — [BenchKit docs](https://serversideup.net/open-source/benchkit/docs/benchmarks/testing-from-another-machine)
- 반론/완화: duet benchmarking은 두 버전을 같은 VM에서 동시에 돌려 외부 간섭을 공유시키는 A/B 비교가 유효할 수 있으나, 내부 경합은 cgroup·CPU pinning 등으로 격리 필요. — [arXiv 2511.03533](https://arxiv.org/pdf/2511.03533v1)

**효과크기·다중비교**
- Arcuri & Briand(ICSE 2011 / STVR 2014): 비정규 결과엔 Mann-Whitney U와 함께 표준화 효과크기 Vargha-Delaney Â12 보고 권고; 반복이 많으면 사소한 차이도 유의해지므로 효과크기가 중요(2차 요약 기준, 원문 미열람). — [Simula 페이지](https://www.simula.no/research/practical-guide-using-statistical-tests-assess-randomized-algorithms-software-engineering), [UW 강의 읽기자료 PDF](https://homes.cs.washington.edu/~rjust/courses/CSE503/2021_02_26-reading.pdf)

### Inferences
- **Mann-Whitney U, n=5 vs 5의 수학적 한계(직접 계산, 출처 불필요한 조합 사실)**: 가능한 순위 배치 C(10,5)=252, 정확 양측 검정의 최소 p = 2/252 ≈ 0.0079. 데이터셋당 27검정에 Bonferroni를 적용하면 임계값 0.05/27 ≈ 0.00185로 **어떤 결과도 유의할 수 없다**. Holm도 첫 단계 임계값이 같아 동일. 반면 Benjamini-Hochberg(FDR)는 27개 모두 p=0.0079여도 최대 순위 임계값이 0.05이므로 통과 가능. → 보정 방법 선택이 결론을 좌우하므로 반드시 사전에 명시해야 한다. (만약 검정 단위가 사이클 요약값이 아니라 개별 요청 지연 수천 개라면 p는 거의 항상 극소가 되고, 요청들이 같은 사이클 안에서 독립이 아니므로 의사반복(pseudo-replication) 비판을 받는다 — 어느 단위인지 논문에 명시 필요.)
- 권장 보강: (a) 사이클 단위(n=5) 검정을 주 분석으로 두고 Â12(또는 Cliff's δ) 효과크기를 함께 보고 — n=5에서 Â12=1.0(완전 분리)은 "5사이클 모두 한쪽이 빨랐다"는 직관적 근거가 된다; (b) 다중비교는 Holm(엄격) 대신 BH-FDR을 쓰거나, Kruskal-Wallis 전체검정 → 사후 쌍별 비교의 2단계 구조(Hoefler Rule 7, Georges의 ANOVA+Tukey 논리)를 채택하고 이유를 명시; (c) 중앙값 차이의 부트스트랩 CI 병기.
- 무작위 순서 5사이클은 Heiser의 "측정 순서 바꾸기" 권고와 Georges의 "여러 독립 invocation" 권고에 부합 — 강점으로 서술 가능.
- p99를 다루므로 단계별 샘플 수가 p99 추정에 충분한지 제시 필요(MLPerf는 99백분위 보장에 ~27만 쿼리를 요구 — 그 정도까진 아니더라도 단계별 요청 수를 표로 보고).

### Gaps
- Arcuri & Briand 원문에서 Bonferroni에 대한 정확한 입장(권고/비권고)은 원문 미열람으로 확인 못함.
- SPEC(예: SPECjbb, SPEC run rules)의 반복·보고 규칙은 이번 조사에서 직접 확인하지 못함.

## Q3. ML 서빙 비교 연구에 대한 흔한 비판

### Takeaway
기존 서빙 프레임워크 비교 논문들 상당수가 반복·통계검정·부하 생성기 위치·기본값/튜닝 여부를 보고하지 않는다. 심사자가 집중할 지점은 (1) 설정 공정성(동적 배칭 등 기본값 vs 튜닝), (2) 하드웨어·실행 경로 불일치(CPU vs GPU, 래퍼), (3) 클라이언트 병목, (4) 단일 모델·단일 하드웨어의 일반화다.

### Cited Findings
- arXiv 2602.00053(FastAPI vs Triton, g4dn.xlarge 단일 인스턴스, DistilBERT): FastAPI는 CPU의 PyTorch, Triton은 GPU의 ONNX로 실행해 하드웨어가 맞지 않음; batch 1에서 FastAPI p50 22ms·p95 45ms·450 req/s, Triton(배칭 없음) 28/52ms·420 req/s, Triton(dynamic batching 16) 34/60ms·780 req/s. 반복·분산·통계검정·부하 생성기 위치 미보고, 동료심사 미게재 프리프린트. — [arXiv 2602.00053](https://arxiv.org/html/2602.00053v1)
- arXiv 2411.10337 "On the Cost of Model-Serving Frameworks"(IEEE IC2E 2024): TF Serving·TorchServe·BentoML·MLflow·MLServer 비교, DL 전용 프레임워크가 범용 프레임워크(BentoML 등)보다 유의하게 낮은 지연. oha로 1분·200 req/s 고정 부하; 반복·워밍업·튜닝 여부·통계검정 미보고, 별도 threats-to-validity 절 없음; TF→ONNX→PyTorch 변환을 스스로 "potential threat to validity"로 언급. 소형 DNN 시나리오에서 범용 최선 최소 평균 지연 0.0860s vs DL 전용 0.0039s. — [arXiv 2411.10337](https://arxiv.org/html/2411.10337)
- arXiv 2311.18659(오토스케일링 프레임워크 비교): 프레임워크 간 모델 로딩·전·후처리에 동일 소스코드를 사용해 통제(검색 요약 기준). — [arXiv 2311.18659](https://arxiv.org/pdf/2311.18659)
- MLPerf은 dynamic batch sizing을 허용 최적화로 명시 — 즉 배칭을 끈 Triton은 "Triton의 대표 성능"이 아니라는 비판의 근거가 될 수 있음. — [MLPerf Inference](https://arxiv.org/html/1911.02549v2)
- Heiser: "Unfair treatment of competitors" — 경쟁 시스템도 동일하게 튜닝하고 설정을 문서화. — [Heiser](https://gernot-heiser.org/benchmarking-crimes.html)

### Inferences (사용자 설계에 매핑 — 심각도 판정)

| # | 이슈 | 예상 비판 | 판정 | 대응 |
|---|---|---|---|---|
| 1 | 부하 생성기 서버 동거(4 vCPU) | 클라이언트가 CPU를 빼앗아 고부하(c=32/64)에서 측정값이 클라이언트 한계를 반영 ([AWS runbook](https://aws.github.io/graviton/perfrunbook/configuring_your_loadgen.html), [HPL](https://cs.uwaterloo.ca/~brecht/courses/854-Experimental-Performance-Evaluation-2018/readings/new/HPL-2010-163.pdf)) | **심각(가장 큰 위협)** — 특히 "프레임워크 오버헤드가 지배"라는 결론이 CPU 경합과 혼동될 수 있음 | 최소: 세 프레임워크에 동일 조건이므로 *상대 비교*는 유지된다는 논리 + 클라이언트 프로세스 CPU 사용률을 기록해 포화 여부 제시. 가능하면: 별도 인스턴스 클라이언트로 소규모 검증 실험(1개 데이터셋·몇 단계)을 부록에 넣어 순위가 유지됨을 보임. 또는 taskset/cgroup 핀닝 |
| 2 | Triton 자체 HTTP 래퍼 경유 | 측정한 것이 "Triton"이 아니라 "래퍼+Triton", 추가 홉이 Triton에 불리 | **중간~심각** — 결론 문구에 직접 영향 | 래퍼 단독 오버헤드 분해 측정(래퍼→Triton 구간 vs 전체), 또는 Triton 네이티브 HTTP/gRPC 직접 호출 한 단계 보조 측정. 최소한 결론을 "Triton(래퍼 포함 배포 구성)"으로 한정 |
| 3 | 기본값 vs 튜닝(dynamic batching, 워커 수) | 불공정 설정(Heiser), MLPerf도 배칭 허용 | **중간** — "기본 설정 비교"라고 연구 질문에 명시하면 정당한 설계 선택 | 각 프레임워크 설정(워커 수·배칭·인스턴스 그룹)을 표로 공개; "out-of-the-box 비교"임을 RQ에 명시; 튜닝 비교는 향후 연구 |
| 4 | 다중비교 보정 없음(27검정) | 1종 오류 누적 | **중간이지만 수정 쉬움** — 단, n=5에선 Bonferroni/Holm이 수학적으로 불가능(위 계산) | BH-FDR 또는 Kruskal-Wallis→사후검정 구조 + 효과크기(Â12) 병기, 선택 이유 명시 |
| 5 | n=5 사이클 | 표본 작음 | **허용 가능(한계로 명시)** — Hoefler의 비모수 CI 최소 n>5에 경계선 | 사이클 내 요청 단위 분포(p50/p99)와 사이클 간 변동을 분리해 보고; CoV 제시 |
| 6 | 두 데이터셋을 다른 날짜·인스턴스에서 측정 | 인스턴스 간 성능 변동(클라우드 노이즈)이 데이터셋 효과와 교락 | **중간** — 데이터셋 간 절대값 비교 시에만 문제 | 데이터셋 내 프레임워크 간 비교를 주 결론으로, 데이터셋 간 비교는 "순위/경향이 같은가"로만 서술; 인스턴스 정보(AMI, 드라이버, CPU 모델) 기록 |
| 7 | GPU 사용률 <15% | "GPU 서빙 비교"로서 의미 약함, Triton 강점 미발휘 | **허용 가능 — 오히려 결론의 근거** | "소형 모델에서는 연산이 아닌 프레임워크/네트워크 오버헤드가 지배"의 직접 증거로 제시; 다만 일반화 범위를 소형 모델로 한정 |
| 8 | 단일 모델·단일 HW(g4dn.xlarge) | 일반화 불가 | **허용 가능(범위 한정 시)** | 외적 타당도 절에 명시, 대형 모델·다른 GPU는 향후 연구 |
| 9 | closed-loop 부하(동시성 고정) 여부 | coordinated omission으로 꼬리 지연 과소추정 | **확인 필요** — 벤치마크 클라이언트 구조에 따라 다름 | closed-loop이면 "동시성 고정 closed-loop" 임을 명시하고 p99 해석에 단서; 가능하면 open-loop 고정 RPS 보조 측정 |
| 10 | 탐지 성능 미비교 | — | 이미 스코프 밖으로 명시돼 있어 문제 아님 | 유지 |

### Gaps
- ML 서빙 비교 논문 중 정식 threats-to-validity 절을 갖춘 동료심사 논문은 이번 조사에서 찾지 못함(조사한 2편 모두 해당 절이 없거나 부분적). 이 자체가 "기존 연구 대비 방법론 엄밀성"을 기여로 주장할 근거가 될 수 있으나(추론), 체계적 문헌 조사로 확인한 것은 아님.
- 사용자 벤치마크 클라이언트가 open/closed-loop 중 어느 구조인지는 이 조사에서 코드 확인하지 않음.

## Q4. 한계(limitations)를 어떻게 서술해야 방어 가능한가?

### Takeaway
방법론 문헌의 공통 원칙은 "숨기지 말고, 이유를 명시하고, 결론을 그 범위로 한정하라"이다(Hoefler Rule 2·9, Heiser의 설정 문서화, Antwerp의 "어떤 기법에도 유리하지 않은 기준"). 한계는 내적 타당도(측정이 맞나)·구성 타당도(측정하려는 걸 측정했나)·외적 타당도(일반화)·결론 타당도(통계)로 나눠 각각 완화 조치와 함께 적는 것이 표준적이다.

### Cited Findings
- Hoefler Rule 2: 시스템 자원을 전부 쓰지 않거나 일부만 보고하는 경우 **이유를 명시**. Rule 9: 모든 변동 요인과 전체 환경 문서화. — [Hoefler & Belli](https://htor.inf.ethz.ch/publications/img/hoefler-scientific-benchmarking.pdf)
- Heiser: 경쟁 시스템 설정 문서화, 플랫폼 명세(HW·OS·버전) 기재, 절대값 병기, 이상치 제거는 명시적 통계 절차로만. — [Heiser](https://gernot-heiser.org/benchmarking-crimes.html)
- arXiv 2411.10337은 모델 변환을 스스로 "potential threat to validity"로 밝히고 TF 학습 모델이 TF Serving에 유리할 수 있음을 인정 — 동료심사 통과 논문에서 편향 가능성을 자가 공개한 사례. — [arXiv 2411.10337](https://arxiv.org/html/2411.10337)
- duet benchmarking 연구는 동거 실행이 외부 간섭을 공유해 A/B 비교에 유리할 수 있다고 주장 — "같은 조건 동거"를 방어하는 논리적 근거로 인용 가능(단, 내부 경합 격리 필요하다는 단서 포함). — [arXiv 2511.03533](https://arxiv.org/pdf/2511.03533v1)

### Inferences
- **결론 문구를 측정 조건에 묶기**: "g4dn.xlarge 단일 노드, 클라이언트 동거, 기본 설정, 배치 1, 소형 LSTM 조건에서 …" 식으로 RQ와 결론 모두에 조건을 박는다. 범위 한정 결론("소형 모델에서는 프레임워크 오버헤드가 지배")은 GPU<15% 데이터가 직접 뒷받침하므로 방어력이 높다.
- **한계는 '심각' 항목부터 실험으로 줄이고, 나머지는 서술로 처리**: 표의 #1(클라이언트 동거)·#2(래퍼)는 서술만으로는 "결론이 측정 산물일 수 있다"는 반론을 막기 어렵다 → 작은 보조 실험(별도 클라이언트 인스턴스 또는 래퍼 오버헤드 분해) 하나씩이 방어 효율이 가장 높다. #4(다중비교)는 재분석만으로 해결 가능하므로 반드시 고친다. #5–#8은 한계 절 서술로 충분.
- **"공정성 = 동일 조건" 논리 명시**: 세 프레임워크가 같은 인스턴스·같은 클라이언트·같은 가중치·무작위 순서로 측정됐다는 점을 내적 타당도 강점으로 먼저 서술하고, 그 다음 절대값 해석의 한계를 인정하는 구조가 설득적.
- **Kafka 경로 분리, 탐지 성능 비교 제외** 같은 기존 스코프 결정도 "통제된 부하를 위한 의도적 설계"로 한계 절이 아닌 방법론 절에서 근거와 함께 제시.
- 데이터셋 간 비교(다른 날짜·인스턴스)는 "데이터셋 간 절대 지연 비교는 하지 않고 프레임워크 순위의 일관성만 본다"고 선언하면 교락 비판을 대부분 피할 수 있다.

### Gaps
- 한국 학위논문 심사에서 한계 서술 방식에 대한 공식 지침은 찾지 못함.
