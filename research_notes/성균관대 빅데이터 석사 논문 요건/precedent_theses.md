# 선행 학위논문·논문 사례: 서빙 프레임워크 비교형 석사논문의 전형성 판단

> 조사일 2026-12-01. 도구: 웹 검색, RISS 검색결과·상세페이지 직접 조회. 일부 PDF(HAW Hamburg, ThinkMind, Horchidan)는 바이너리라 본문을 읽지 못했다. 이 문서들은 저장소 메타데이터와 검색 스니펫에만 근거하므로 아래에 [본문 미확인]으로 표시했다.
> 표기 규칙: "확인" = 출처 페이지에서 직접 확인한 사실. "추론" = 조사자 판단.

## Q1. 국내(RISS·KCI·DBpia 등)에 모델 서빙 프레임워크·추론 서버를 비교한 석사논문이 있는가? 기여와 스코프는?

### Takeaway
RISS 학위논문에서 "모델 서빙"으로 검색하면 82건이 나온다(대부분 서빙로봇 등 무관 주제). Triton, BentoML, FastAPI, TorchServe를 **정면으로 비교한 국내 석사논문은 찾지 못했다**. 가장 가까운 사례는 숭실대 2023 석사논문 하나다. "기존 Python(Django) 서빙 vs Java+H2O 서빙"을 로드 시간·안정성·처리 속도로 비교한 실증·구현형 논문이다. 즉 국내에서 이 주제는 선례가 드문 편이다. 동시에 비슷한 스코프의 서빙 성능 비교가 석사논문으로 통과한 사례도 존재한다.

### Cited Findings
- RISS 학위논문 "모델 서빙" 검색 결과는 82건이다. 1페이지에서 ML 서빙과 관련된 것은 다음과 같다. (a) 김종현, 「오픈 소스 H2O를 활용한 머신러닝 모델 서빙 성능 향상에 관한 연구」, 숭실대 IT융합학과(일원), 석사, 2023. (b) 박천명, 「이기종 프로세서를 사용하는 딥러닝 모델을 위한 서빙 시스템」, KAIST 전산학부, 석사, 2021. (c) 차수현, 「Efficient Serving of Large Language Models with Adaptive Speculative Decoding」, 서울대, 석사, 2026. (d) Yeongwoo Ha, 「Supporting Hard and Soft Real-Time Tasks in Batched LLM Serving」, 고려대, 석사, 2026. (e) 김성균, 「Adaptive Runtime Optimization for Efficient LLM Serving」, 한양대, 박사, 2026. — [RISS 검색 "모델 서빙"](https://www.riss.kr/search/Search.do?isDetailSearch=N&searchGubun=true&viewYn=OP&query=%EB%AA%A8%EB%8D%B8+%EC%84%9C%EB%B9%99&colName=bib_t)
- **숭실대 김종현(2023, 지도 박민호)** 논문의 요약은 다음과 같다. Flask·Django 같은 Python 웹 프레임워크로 서빙하면 인터프리터 특성상 느리다는 문제의식에서 출발한다. H2O로 Python 모델을 Java(Spring) 환경에서 서빙하고, Django 서빙 API 서버를 베이스라인으로 삼아 "모델 로드 시간, 안정성, 처리 속도"를 비교했다. 새 알고리즘이 아니라 **기존 도구 조합을 구현하고 성능을 비교한 논문**이다. 실험 환경과 수치는 상세페이지에 없다. 반복 횟수나 통계 검정이 있었는지는 확인하지 못했다. — [RISS 상세](https://www.riss.kr/search/detail/DetailView.do?p_mat_type=be54d9b8bc7cdb09&control_no=e0d05360130abfceffe0bdc3ef48d419)
- **KAIST 박천명(2021, 지도 강지훈)** 논문은 상세페이지에 초록이 없어 내용을 확인하지 못했다. 제목으로 보아 시스템 제안형이다. — [RISS 상세](https://www.riss.kr/search/detail/DetailView.do?p_mat_type=be54d9b8bc7cdb09&control_no=11af5c849ecb0ec5ffe0bdc3ef48d419)
- 웹 검색으로는 KCI·DBpia·한국정보처리학회 학술대회에서 Triton/TorchServe/BentoML 비교 논문을 찾지 못했다. 검색 결과는 블로그와 GitHub 이슈뿐이었다. — [검색 결과 예: velog Triton 정리](https://velog.io/@yoonsnowdev/250908)
- 웹 검색에서 사용자 본인의 저장소가 이 주제의 대표 결과로 노출되었다. 저장소 제목은 "실시간 로그 이상탐지를 위한 ML 서빙 프레임워크의 성능 비교 연구 — FastAPI, BentoML, Triton을 중심으로"이고 "예정 발표: 2027년 상반기"로 표기되어 있다. — [GitHub](https://github.com/sungsuhan/deeplog-serving-analysis)

### Inferences
- (추론) 서울대·고려대·KAIST 같은 일반대학원 전산학과의 서빙 석사논문은 "새 서빙 기법·스케줄러 제안"형이다. 특수대학원·IT융합 계열(숭실대 일원 과정)에서는 "기존 서빙 도구를 비교하거나 대체해 성능을 측정"하는 실증형 석사논문이 통과한 선례가 있다. 사용자의 소속은 정보통신대학원 빅데이터학과(특수대학원)이므로 후자 유형에 해당한다.
- (추론) 국내에 FastAPI·BentoML·Triton을 직접 비교한 학위논문이 보이지 않는다는 점은 그 자체로 "국내 선행연구 부재"라는 연구 필요성 근거로 쓸 수 있다. 다만 RISS 82건 중 1페이지(10건)만 확인했으므로 완전 부재라고 단정할 수는 없다.

### Gaps
- RISS "모델 서빙" 2~9페이지, "추론 서버", "Triton", "BentoML", "TorchServe" 검색은 하지 못했다. 사용자가 RISS에서 직접 추가 확인하기를 권한다.
- 숭실대 논문의 실험 설계(반복 횟수, 통계 검정, 부하 단계)는 원문을 열람해야 확인할 수 있다.
- KCI·DBpia·ScienceON은 직접 조회하지 못했다(웹 검색만 함).

## Q2. 성균관대 빅데이터학과(정보통신대학원) 석사논문 중 구현형·실증 비교형 사례가 있는가?

### Takeaway
있다. RISS에서 확인한 성균관대 정보통신대학원 빅데이터학과 석사논문은 다음 세 유형이 공존한다. ① 시스템 구현형(Kafka·Spark·Elastic Stack 플랫폼 구축, 44쪽). ② 문헌·사례 비교 분석형(실험 없이 플랫폼 6종 비교, 38쪽). ③ 기존 모델 성능 비교형(39쪽). 새 알고리즘 제안이 필수가 아니라는 근거가 된다. 분량은 38~44쪽 수준이다.

### Cited Findings
- RISS에서 "성균관대학교 정보통신대학원 빅데이터학과"로 검색하면 51건(석사)이 나온다. 2019~2025년 예시는 다음과 같다. 「빅데이터 기반 인공지능 플랫폼에 대한 분석」(호태규, 2020), 「빅데이터를 활용한 상품 가격 결정 플랫폼 구축」(황태현, 2019), 「잠재 변수를 활용한 통신사 고객 이탈 예측 모델의 성능 및 설명 가능성 비교 연구」(신지은, 2025), 「온라인 판매 데이터를 활용한 K-Means 기반 Prophet 모델 성능 비교 연구」(제갈민, 2025), 「SAM2 기반 항공 사진 분할을 위한 바운딩 박스 스케일링 방식 연구」(박현수, 2025). 목록 페이지에는 학과가 개별 표기되어 있지 않다. 학과는 아래 상세 3건에서만 확인했다. — [RISS 검색](https://www.riss.kr/search/Search.do?isDetailSearch=N&searchGubun=true&viewYn=OP&query=%EC%84%B1%EA%B7%A0%EA%B4%80%EB%8C%80%ED%95%99%EA%B5%90+%EC%A0%95%EB%B3%B4%ED%86%B5%EC%8B%A0%EB%8C%80%ED%95%99%EC%9B%90+%EB%B9%85%EB%8D%B0%EC%9D%B4%ED%84%B0%ED%95%99%EA%B3%BC&colName=bib_t)
- **황태현(2019.2, 지도 신동렬, 44쪽, 빅데이터학과 확인)** 「빅데이터를 활용한 상품 가격 결정 플랫폼 구축」: 웹 크롤링, **Kafka Producer/Consumer 이중 구조**(장애 대비), Elastic Stack 실시간 모니터링, Spark ML(Decision Tree vs Random Forest)으로 구성한 플랫폼을 설계·구현했다. Kafka 이중 구조 실험과 두 모델 성능 비교가 들어 있다. 목차의 중심은 아키텍처와 구현 세부다. — [RISS 상세](https://www.riss.kr/search/detail/DetailView.do?p_mat_type=be54d9b8bc7cdb09&control_no=29000ff1ac9ee57cffe0bdc3ef48d419)
- **호태규(2020.8, 지도 김문현, iv+38쪽, 빅데이터학과 확인)** 「빅데이터 기반 인공지능 플랫폼에 대한 분석」: 국내 3종(Brightics AI, DAP, Maum.ai)과 해외 3종(IBM PowerAI, Azure, AWS) AI 플랫폼을 문헌·사례로 비교했다. **실험도 새 시스템 구현도 없다.** — [RISS 상세](https://www.riss.kr/search/detail/DetailView.do?p_mat_type=be54d9b8bc7cdb09&control_no=2daf1d697cfa3be8ffe0bdc3ef48d419)
- **신지은(2025.8, 지도 김장현, 39쪽, 빅데이터학과 확인)** 「잠재 변수를 활용한 … 비교 연구」: SEM으로 도출한 잠재 변수 입력과 관측 변수 입력을 RF, XGBoost, LR, SVC, KNN 5종에 적용해 성능과 SHAP 해석력을 비교했다. 결과는 "차이가 크지 않음"이었고, 이 결론도 그대로 기여로 서술했다. 통계 검정을 썼는지는 상세페이지에 없다. — [RISS 상세](https://www.riss.kr/search/detail/DetailView.do?p_mat_type=be54d9b8bc7cdb09&control_no=28b4679c3e6b4cbeffe0bdc3ef48d419)
- 빅데이터학과의 교육목표는 "빅데이터의 저장, 관리, 계산, 플랫폼 구축의 IT 기술역량과 통계, 분석, 예측역량"을 함께 강화하는 것이다. 석사 졸업 요건은 24학점 이상, 논문제출자격시험, 지도교수 논문지도 완료다. — [정보통신대학원 빅데이터학과 소개](https://gsic.skku.edu/gsic/data_info.do), [2022 학사안내](https://gsic.skku.edu/gsic/notice.do?mode=download&articleNo=137789&attachNo=102980)

### Inferences
- (추론) 학과 교육목표에 "플랫폼 구축"이 명시되어 있다. 같은 학과에서 Kafka 기반 플랫폼 구축 논문(2019)과 실험 없는 비교 분석 논문(2020)이 통과했다. 따라서 "서빙 아키텍처 3종을 구현하고 통제된 부하로 정량 비교"하는 사용자 논문은 이 학과의 수용 범위 안에 있으며, 실험 설계는 위 사례들보다 엄밀한 편이다.
- (추론) 신지은(2025)처럼 "유의미한 차이가 크지 않다"는 결과도 비교 연구의 결론으로 받아들여졌다. 사용자의 "소형 모델에서는 추론 연산보다 프레임워크·요청 처리 오버헤드가 지배적"이라는 한정된 결론도 같은 맥락에서 정당한 기여로 볼 수 있다.
- (추론) 분량 기준은 대략 40쪽 내외로 보인다(확인된 3건 38~44쪽).

### Gaps
- SKKU dCollection(학교 저장소)은 직접 조회하지 못했다. 51건 중 10건의 목록과 3건의 상세만 확인했다.
- 빅데이터학과 논문 중 ML 서빙·MLOps·로그 이상탐지를 다룬 논문이 있는지는 확인하지 못했다.
- 학과 심사 기준(통계 검정 요구 여부 등)을 명시한 공개 문서는 찾지 못했다.

## Q3. 해외 석사·학사 논문, 워크숍·arXiv 논문 중 서빙 프레임워크 벤치마크 사례와 "소형 모델에서 프레임워크 오버헤드가 지배적"이라는 소견이 있는가?

### Takeaway
해외에는 서빙 프레임워크 비교가 학사논문, arXiv 실증논문, 산업 트랙 논문(ICSE SEIP 2025) 수준에서 꾸준히 나온다. 대부분 **반복 횟수나 통계 검정을 명시하지 않는다**. 결과는 모델, 하드웨어, 배칭 설정에 따라 서로 엇갈린다. "소형 모델에서는 프레임워크·전후처리 오버헤드가 지배적"이라는 관찰은 일부 연구에서 간접적으로 지지된다. 이를 정면 분석한 연구는 찾지 못했다. 이 공백이 사용자 연구의 차별점이 될 수 있다.

### Cited Findings
- **De Rosa, Bromberg, Felber, Mvondo, Schiavoni, "On the Cost of Model-Serving Frameworks: An Experimental Evaluation", arXiv 2411.10337, 2024.11** (Univ. of Neuchâtel, Univ. Rennes/CNRS/INRIA). 비교 대상은 TF Serving, TorchServe, MLServer, MLflow, BentoML 5종이다. 모델은 4개 시나리오(200유닛 2층 DNN 2종, MobileNetV2, 소형 CNN 감성분석)다. 하드웨어는 **CPU만**(Xeon Gold 5215 40코어) 썼다. 부하는 oha로 200 req/s 고정, 1분, 페이로드 3종이다. 지표는 평균·p99 지연과 turn-around CDF다. **반복 횟수와 통계 검정은 명시되지 않았다.** 결과는 TF Serving 최상, TorchServe 2위였고, DL 전용 프레임워크가 범용(BentoML 포함)보다 지연이 크게 낮았다(crypto 시나리오 최소 평균지연 95.47% 낮음). 매크로벤치마크에서는 전처리가 turn-around를 지배해 프레임워크 간 차이가 작아졌다. — [arXiv](https://arxiv.org/html/2411.10337v1)
- **Divyesh Joshi, "Evaluation of Model Serving Frameworks for Machine Learning", HAW Hamburg 학사논문, 2024.10** (지도 Kolja Eger). 이론 분석으로 후보를 고른 뒤 TF Serving, Triton, BentoML을 실증 평가했다. **CPU 전용 REST 시나리오**에서 TF Serving의 지연이 우수했다. 최종 시스템은 TF Serving(추론)과 FastAPI(전후처리) 조합이다. GPU 환경 테스트는 향후 과제로 남겼다. [본문 미확인] — [HAW REPOSIT](https://reposit.haw-hamburg.de/handle/20.500.12738/18245?mode=full)
- **Egi Brako, "A Quantitative and Qualitative Comparison of Machine Learning Inference Frameworks", 학사논문(Applied Computer Science).** TF Serving, TorchServe, Triton을 3개 ML 과제에서 정량·정성 비교했다. 검색 스니펫에 따르면 결과는 "PyTorch(TorchServe)가 지연·처리량에서 일관되게 우세하고 Triton이 근소하게 뒤따름"이다. 같은 주제로 ThinkMind SCALABILITY 2024 학회 논문도 존재하며, 같은 연구의 학회판으로 추정된다. [본문 미확인] — [학사논문 PDF](https://hps.vi4io.org/_media/research/theses/egi_brako_a_qualitative_and_quantitative_comparison_of_machine_learning_inference_runtimes.pdf), [ThinkMind 2024](https://personales.upv.es/thinkmind/dl/conferences/scalability/scalability_2024/scalability_2024_1_20_20010.pdf)
- **Beck, Stein, Wegener, Helmer, "Evaluation of Tools and Frameworks for Machine Learning Model Serving", ICSE 2025 SEIP 트랙** (Fraunhofer IAIS, T-Systems). NLP 시나리오에서 서빙 도구들을 기능 분석, 런타임 실험, 실무 교훈 세 측면으로 평가했다. "ML 엔지니어의 도구 선택 지원"이 기여로 명시되어 있다. 이 정도 스코프의 비교 연구가 ICSE 산업 트랙에 채택되었다는 뜻이다. 구체적 도구 목록과 수치는 페이지에 없다. — [ICSE 2025 SEIP](https://conf.researchr.org/details/icse-2025/icse-2025-software-engineering-in-practice/23/Evaluation-of-Tools-and-Frameworks-for-Machine-Learning-Model-Serving)
- **Horchidan et al., "Evaluating Model Serving Strategies over Streaming Data"(2022).** 스트림 처리 시스템(Flink 등)에 모델을 내장하는 방식과 외부 서버(TorchServe, TF Serving)를 호출하는 방식을 비교했다. 검색 스니펫에 따르면 외부 서버 두 종 중 TF Serving이 일관되게 우세했다. 사용자 논문의 Kafka 스트리밍 + 서빙 구조와 가장 가까운 학술 선례다. [본문 미확인, 게재처 미확인] — [PDF](https://sites.bu.edu/casp/files/2022/05/Horchidan22Evaluating.pdf)
- **Hamdi & Jabou, "Green MLOps: … NVIDIA Triton, FastAPI …", arXiv 2601.04250, 2026.1.** DistilBERT와 ResNet-18을 FastAPI+ONNX Runtime과 Triton으로 서빙하고, "경량 로컬 서빙(ORT)과 관리형 배칭(Triton)의 효율 경계"를 다뤘다. 검색 스니펫에는 batch 1에서 FastAPI가 Triton보다 지연이 낮다는 표가 있다(DistilBERT 약 125 ms vs 1876 ms). 초록 페이지에서는 이 수치를 확인하지 못했다. 반복과 통계 검정은 언급이 없다. 동료심사 게재처도 없다. — [arXiv](https://arxiv.org/abs/2601.04250)
- 블로그 수준 자료: FastAPI와 BentoML이 같은 XGBoost 모델에서 처리량 약 6% 이내 차이를 보였다는 글, BentoML이 FastAPI보다 느렸다는 사용자 이슈 등이 있다. 학술 근거로는 부적합하다. — [computingforgeeks](https://computingforgeeks.com/xgboost-fastapi-bentoml-evidently-drift/), [BentoML Issue #3431](https://github.com/bentoml/BentoML/issues/3431)

### Inferences
- (추론) 해외 선례는 대부분 학사논문이나 arXiv 수준이다. 사용자 논문과 같은 "GPU 인스턴스 + 소형 시퀀스 모델 + FastAPI/BentoML/Triton 3종" 조합은 찾지 못했다. Joshi(2024)가 GPU 테스트를 향후 과제로 남긴 점은 사용자 연구(g4dn T4)가 그 공백을 메운다는 논거로 쓸 수 있다.
- (추론) "FastAPI ≥ Triton > BentoML"이라는 사용자 결과는 선행연구와 정면으로 충돌하지 않는다. De Rosa 등은 BentoML 같은 범용 프레임워크가 DL 전용 서버보다 느리다고 보고했다. Green MLOps는 batch 1·저부하에서 경량 FastAPI 경로가 Triton보다 빠를 수 있다고 시사한다. 다만 이 두 연구는 모두 사용자와 조건(CPU 전용, 다른 모델)이 다르므로 "부분적 정합"으로만 인용해야 한다.
- (추론) "전처리·요청 처리 오버헤드가 추론 연산을 압도한다"는 관찰은 De Rosa 등의 매크로벤치마크 결과(전처리가 turn-around를 지배)와 방향이 같다. 이를 모델 크기(vocab 59K→368K 파라미터) 변화로 직접 보인 연구는 찾지 못했으므로 사용자 연구의 고유 관찰로 내세울 수 있다.

### Gaps
- KTH·Aalto·TU Delft 등에서 서빙 프레임워크를 비교한 **석사논문**은 이번 조사에서 확인하지 못했다. KTH DiVA 검색에서는 마이크로서비스 지연이나 gRPC vs REST 비교 석사논문만 나왔다.
- Brako, Joshi, Horchidan의 반복 횟수와 통계 처리는 PDF 본문을 읽지 못해 확인하지 못했다.
- ICSE SEIP 2025 논문이 평가한 도구 목록과 결과는 확인하지 못했다.

## Q4. 사용자 설계(n=5 사이클, 무작위 순서, Mann-Whitney U, 2개 데이터셋, 자원 모니터링)의 엄밀성은 선례 대비 어떤가? (로그 이상탐지 구현형 석사논문 포함)

### Takeaway
확인한 선례 중 반복 사이클, 순서 효과 통제, 비모수 통계 검정을 **명시한 서빙 비교 연구는 하나도 없었다.** 사용자 설계는 실험 엄밀성 면에서 국내 특수대학원 석사논문 평균은 물론 해외 학사논문·arXiv 비교 연구보다 높은 편이다. 로그 이상탐지 분야의 국내 석사논문은 HDFS·BGL을 쓰는 모델 중심 연구가 다수다. 서빙·배포 성능을 다룬 경우도 지표는 정확도와 모델 크기에 그친다.

### Cited Findings
- De Rosa 등(2024)은 1분 고정부하(200 req/s)만 썼다. 반복 횟수와 통계 검정은 명시되지 않았고, 동시성 단계 sweep 없이 단일 부하율이었다. — [arXiv 2411.10337](https://arxiv.org/html/2411.10337v1)
- Green MLOps(2026)는 초록 페이지 기준으로 반복과 통계 검정에 대한 언급이 없다. — [arXiv 2601.04250](https://arxiv.org/abs/2601.04250)
- RISS "로그 이상탐지" 학위논문 검색 결과는 271건이다. 최근 석사 예시는 다음과 같다. 배상호(연세대 디지털융합엔지니어링, 2025) 「로그 데이터 활용 실시간 이상 탐지를 위한 경량 양자화 모델 연구」, 최연우(전남대, 2023) 「LSTM-RBM을 사용한 시퀀스 로그 이상 탐지」, 신태호(전남대, 2023) 「딥러닝 기반 시스템 로그 이상 탐지에 대한 연합 학습 적용의 효용성 분석」, 양현지(전남대, 2025) 「Transformer AutoEncoder를 활용한 보안 로그 이상 탐지 성능 평가 및 비교」, 박서현(서강대 AI.SW대학원, 2026), 안주영(한양대 공학대학원, 2026), 고은우(경북대, 2026). — [RISS 검색 "로그 이상탐지"](https://www.riss.kr/search/Search.do?isDetailSearch=N&searchGubun=true&viewYn=OP&query=%EB%A1%9C%EA%B7%B8+%EC%9D%B4%EC%83%81%ED%83%90%EC%A7%80&colName=bib_t)
- **배상호(2025, 연세대, 지도 이형석)** 논문은 HDFS와 BGL에서 Bi-LSTM 베이스라인과 경량 TCN을 비교하고, PCA·PTQ·QAT를 적용해 엣지 실시간 추론용 경량화 파이프라인을 제안했다. 보고 지표는 탐지 정확도와 모델 크기(TCN은 90% 이상 축소, FP16은 약 80% 축소)다. 상세페이지에서는 **지연시간·처리량 측정을 확인할 수 없었다.** 새 알고리즘이 아니라 기존 기법을 조합해 실증한 논문이다. — [RISS 상세](https://www.riss.kr/search/detail/DetailView.do?p_mat_type=be54d9b8bc7cdb09&control_no=231b0c09028b36e4ffe0bdc3ef48d419)
- DeepLog 원논문(Du et al., CCS 2017)은 LSTM으로 로그 키 시퀀스를 모델링하고 온라인·스트리밍 환경의 이상탐지를 지향했다. — [DeepLog PDF](https://users.cs.utah.edu/~lifeifei/papers/deeplog.pdf)
- ELK와 Kafka에 딥러닝을 결합한 로그 이상탐지 플랫폼 구현 논문(ICCC 2024로 표기)이 있다. Kafka 기반 로그 이상탐지 시스템 구현이 학술 발표 주제로 받아들여진 사례다. [본문 미확인] — [Semantic Scholar](https://www.semanticscholar.org/paper/Research-and-Implementation-of-Log-Based-Anomaly-on-Xu-Meng/3b6e633d28060d82857186ab442cf3adf7632911)
- HDFS(약 1,117만 건)와 BGL(약 475만 건, 이상 약 7.3%)은 로그 이상탐지 문헌의 표준 데이터셋이다. — [arXiv 2402.10350](https://arxiv.org/pdf/2402.10350); [CEUR-WS Vol-3885 리뷰](https://ceur-ws.org/Vol-3885/paper21.pdf)

### Inferences
- (추론) 엄밀성을 비교하면 다음과 같다.

  | 항목 | 사용자 논문 | De Rosa 2024 | Joshi 2024 | 숭실대 2023 | 배상호 2025 |
  |---|---|---|---|---|---|
  | 반복 측정 | 5사이클 | 미명시 | 미확인 | 미확인 | 해당 없음 |
  | 순서 효과 통제 | 사이클별 순서 교대 | 미명시 | 미확인 | 미확인 | 해당 없음 |
  | 통계 검정 | Mann-Whitney U | 없음(확인 범위) | 미확인 | 미확인 | 미확인 |
  | 부하 sweep | 동시성 1~64, 6단계 | 단일 200 req/s | CPU REST | 미확인 | 없음 |
  | 자원 모니터링 | CPU/GPU | 미명시 | 미확인 | "안정성" | 없음 |
  | GPU | T4 | 없음 | 없음(향후 과제) | 미확인 | 미확인 |
  | 데이터셋 수 | 2 (HDFS, BGL) | 4 시나리오 | 미확인 | 미확인 | 2 (HDFS, BGL) |

  - 해석: 사용자 설계는 반복, 순서 통제, 비모수 검정, 부하 단계 측면에서 확인된 모든 선례보다 명시적이다.
  - 상대적 약점:
    - 모델이 1종(DeepLog)이다. De Rosa 등은 4개 시나리오, Brako는 3개 과제를 썼다.
    - Triton이 HTTP 래퍼를 거치므로 Triton 고유 성능이 아니라 "래퍼 + Triton" 조합을 측정한 것이다.
    - 이 두 가지는 논문의 한계 절에 명시해야 할 사항이다.
- (추론) n=5에서 Mann-Whitney U 양측 검정의 최소 p는 약 0.008(=2/252)이다. 따라서 0.05 유의수준에 도달할 수 있다. 다만 검정을 동시성 단계 6개 × 프레임워크 쌍 3개 × 지표 여러 개로 반복하면 다중비교 문제가 생긴다. Holm·Bonferroni 보정이나 효과크기(Cliff's delta 등)를 함께 보고하면 엄밀성이 한층 높아진다. 이 내용은 선행연구에 근거한 것이 아니라 통계적 일반론이다.
- (추론) 국내 로그 이상탐지 석사논문은 대부분 "모델 정확도" 연구다. 배상호(2025)처럼 실시간성을 내세운 경우도 모델 크기 지표에 머문다. 사용자 논문은 같은 데이터셋(HDFS·BGL)을 쓰면서 축을 "서빙 시스템 성능"으로 옮겼다는 점에서 국내 로그 이상탐지 학위논문과 차별된다. 탐지 성능을 비교 대상에서 제외한 것은 연구 범위를 명확히 하려는 정당한 스코핑이다. 다만 심사에서 "왜 탐지 성능을 보고하지 않는가"라는 질문을 대비해 근거를 서술해 두는 편이 좋다.
- (종합 판단, 추론) "기존 모델을 고정하고 서빙 프레임워크 3종을 통제 실험으로 정량 비교하며, 결론을 소형 모델 조건으로 한정"하는 논문은 다음 근거로 수용 가능한 석사논문 유형이라고 판단한다.
  - 국내: 숭실대(2023)라는 서빙 성능 비교 석사논문 선례가 있다.
  - 성균관대 빅데이터학과: 구현형(2019) 논문과 비교 분석형(2020, 2025) 논문이 통과했다.
  - 해외: 학사논문, arXiv, ICSE SEIP 수준에서 같은 유형의 비교 연구가 발표되고 있다.
  - 엄밀성: 선례보다 높다.

### Gaps
- 배상호(2025)의 실험 환경과 지연 측정 여부는 원문을 열람해야 확인할 수 있다.
- Kafka 스트리밍 경로를 성능 측정 없이 "시스템 구성"으로만 포함한 석사논문 선례는 확인하지 못했다. 황태현(2019)은 Kafka 이중 구조 실험을 포함했다.
- 성균관대 빅데이터학과 심사위원이 통계 검정이나 반복 측정을 요구하는지에 대한 공개 정보는 없다.
