# 화합물 노출 전후 → 신경독성 AOP 분석 파이프라인

혼합물(활성 성분 + 첨가제) 노출 **전후(pre/post)** 의 생물학적 변화를 추적하고,
분자 수준 변화가 어떤 **신경독성(AO)** 으로 이어지는지 연결하는 재현 가능한 파이프라인.

```bash
python run_demo.py            # 합성 데이터로 전체 실행 → figures/ 8종 + CSV 8종
python run_demo.py --list     # 생성 파일 확인
```

의존성: `pandas`, `numpy`, `matplotlib`, `scipy` (네트워크X·pandas3 환경 검증 완료).
한글 렌더링은 Malgun Gothic 을 사용합니다.

---

## 1. 설계 원칙

| 원칙 | 구현 |
|---|---|
| 환자/정상 대조가 아닌 **전후 paired 비교** | `paired_change()` — 동일 개체의 pre/post 차이, 개체 간 변이를 차분으로 제거 |
| **부재를 명시** | 결측은 `NaN` 이 아니라 `EvidenceState.MISSING` 으로 존재시킴. "음성"과 "미측정"을 분리 |
| 최적값은 **재현성** 기반 | 단순 `max(AC50)` 대신 Hill 4-파라미터 적합 → pAC50 + 곡선 R² + 반복 수 |
| **근거 상태**와 **신뢰도**를 분리 | 5단계 상태(Active/Weak/Inconclusive/Inactive/Missing) × 신뢰도 0~1 |
| AOP 연결의 **위상을 명시** | `aop_topology="parallel"`(기본) / `"chain"` — KE 를 직렬로 강제하면 근거 없는 강한 경로가 만들어짐 |

---

## 2. 데이터 계약 (`schemas.py`)

필수 테이블 6종. 각 테이블의 컬럼 정의와 검증 로직이 문서화되어 있습니다.

| 테이블 | 키 | 출처 예시 |
|---|---|---|
| `compounds` | `compound_id` | 시약 성분 목록 + 함량 |
| `bioactivity` | `assay_id` (고유) | ChEMBL (`pchembl_value`) |
| `targets` | `target_id` | UniProt / HGNC |
| `pathways` + `membership` | `pathway_id` | KEGG / Reactome |
| `interactions` | `source_id`,`target_id` | OmniPath / DoRothEA (활성·억제 사인) |
| `omics` | `subject_id`,`feature_id`,`assay`,`timepoint` | PRIDE / GEO / ProteomeXchange |
| `aop_elements` | `aop_id`,`step_type` | AOPWiki |

`sources.py`에 각 공개 DB 어댑터를 구현했습니다 (ChEMBL webresource, CTD batchQuery,
KEGG REST, OmniPath). `mock_data.load_all()`을 이 어댑터 호출로 교체하면 됩니다.

```python
from aop_pipeline import sources
bio = sources.harmonize_target_ids(
    sources.fetch_chembl_activity(["CHEMBL939", "CHEMBL553"]),
    sources.fetch_chembl_targets([...]))
```

---

## 3. 분석 모듈

### 3.1 최적 활성값 도출 (`activity.py`)

`pAC50 = 9 − log10(IC50[nM])`. 한 화합물–타겟 쌍에 assay가 여러 개이므로
우선순위별로 축약합니다.

| 경로 | 조건 | `method` | 신뢰도 처리 |
|---|---|---|---|
| 1. Hill 적합 | 농도-반응 데이터 존재, R² ≥ 0.80 | `hill_fit` | 가장 높음 |
| 2. 품질가중 평균 | numeric IC50/EC50/Ki 존재 | `assay_weighted` | `is_estimated=True`, ×0.75 감점 |
| 3. AR 추정 | %inhibition 단독 측정 | `ar_imputed` | 추정값 플래그 |
| 4. 명시적 비활성 | `activity_comment="Not Active"` | `inactive_declared` | 판정 자체가 관측 |

> **비대칭 판정 규칙**: 활성 주장은 반복 수·방향 일관성·곡선 품질을 모두 요구하지만,
> 비활성 주장은 대칭적으로 요구하지 않습니다. 음성 결과까지 동일 요건으로 걸면
> 실제로 수행된 음성 검사가 통째로 사라집니다.

### 3.2 증거 상태 + 신뢰도 (`evidence.py`)

```
MISSING (시험 없음) → INCONCLUSIVE (판정 불가) → WEAK → ACTIVE
                                        INACTIVE (시험했으나 무효과)
```

`confidence = √(반복수 × 곡선품질 × 방향일관성)`, 추정값이면 ×0.75.

### 3.3 혼합물 시너지 (`mixture.py`) — **두 층위를 분리**

| 층위 | 함수 | 비교 대상 | 성격 |
|---|---|---|---|
| 생화학 | `synergy_models()` | 타겟 억제율 vs Bliss/Loewe/HSA | **예측 모델** |
| 관측 | `observed_supra_additivity()` | 혼합 log2FC vs 단독 log2FC **합** | **실측 지표** |

두 층위는 단위·축이 다르므로 같은 그래프에 섞지 않습니다. `observed_*`는
동일 축이므로 직접 해석 가능하며, 모델 가정에 의존하지 않습니다.

> **필수 조건**: 시너지는 *특정 조합*의 성질입니다. 모든 성분쌍을 하나의 혼합 군과
> 비교하면 배합은 단독보다 항상 크므로 전부 시너지로 판정되어 판별력이 사라집니다.
> 쌍마다 별도의 배합 군(`pair_omics`)이 필요하며, 코드가 이를 강제합니다.

### 3.4 네트워크 & AOP (`network.py`)

5레이어: `화합물 → 타겟 → Pathway → Key Event → Adverse Outcome`

- 엣지 색 = 활성화/억제/인산화, 굵기·알파 = 신뢰도
- 경로 WoE 2종: `woe_product`(누적곱) / `woe_weakest`(병목 신뢰도)
  AOP 해석에서는 통상 병목 지점이 더 유의미합니다.
- MIE 노드는 경로의 중간 정점에서 제외 — 포함 시 화합물–타겟 엣지를 우회해
  타겟 활성 근거가 경로 신뢰도에 반영되지 않습니다.

---

## 4. 시각화 (`viz.py`)

| 파일 | 내용 |
|---|---|
| `01_evidence_bubble.png` | **핵심.** 버블 크기 = 최대 pAC50, 색 = 증거 상태, 테두리 굵기 = 신뢰도, 중심 ✕ = 추정값 |
| `02_state_matrix.png` | 인类是 문자로(`A`/`w`/`?`/`-`/`·`), 농도는 숫자로. 빈 곳을 빠르게 탐색 |
| `03_network.png` | 5레이어 네트워크. 타겟이 많으면 2열 자동 펼침 |
| `04_pre_post_slope.png` | 개체별 paired 꺾은선 + 95% CI, Δlog2FC·q·FDR 통과 별표 |
| `05_synergy.png` | 관측 vs 가산 기준선 1:1 산점 + 쌍×표적 excess 막대 |
| `06_aop_chain.png` | AOP 도식. 단계별 근거 등급(QAR/Wehi-KE/NR-KE/Expert)과 통과 화합물 |
| `07_coverage.png` | 화합물별 상태 분포 + 커버리지/신뢰도 산점 |
| `08_synergy_radar.png` | 성분별 pathway 활성 프로필 레이더 (겹침 축 = 시너지 후보) |

색은 Okabe–Ito 계열(색각 이상 안전), 상태는 색이 아닌 **마커 모양**으로도
구분되어 흑백 인쇄·본문 링크에서 정보가 손실되지 않습니다.

---

## 5. 실제 데이터 적용

```python
from aop_pipeline import run_analysis
res = run_analysis(
    bioactivity=..., targets=..., pathways=..., membership=...,
    interactions=..., omics=...,          # 혼합 군 전후
    single_omics=...,                     # 성분 단독 군 전후 (사전)
    pair_omics=...,                       # 쌍별 배합 군 전후 (시너지 판정용)
    dose_response=...,                    # 선택: 농도-반응 → Hill 적합
    aop_elements=...,
    aop_topology="parallel",
    outdir="figures/real",
)
print(res.summary_text())
```

임계값은 `config.THRESHOLDS` 한 곳에서 조정됩니다 (활성 pAC50 하한, 최소 반복 수,
FDR, 시너지 허용 오차 등). 도표를 다시 그리지 않고 임계값만 바꿔 재분석할 수 있습니다
— 모든 중간 테이블이 `AnalysisResult` 에 남아 있습니다.

---

## 6. 알아둘 한계

- 데모 데이터는 **합성**입니다 (`mock_data.py`). 숫자는 파이프라인 검증을 위한 것이며
  실제 활성치를 담지 않습니다.
- 생화학 시너지 모델(Bliss/Loewe/HSA)은 동종 표적에 대한 가정 위에 서 있습니다.
  서로 다른 표적을 억제하는 성분들은 이 모델이 과소평가하는 경향이 있습니다.
  그런 경우 `observed_supra_additivity` 결과를 우선 보십시오.
- `CTD` 데이터는 큐레이션 큐이므로 `sources.fetch_ctd_chemical_gene()`는
  보수적 신뢰도(0.45)를 부여하며, ChEMBL 을 대체하지 않고 보강 용도로만 씁니다.
- 전후 비교는 회귀·비정규 오염에 취약합니다. 배치 효과 보정(`batch_id`)을
  전처리 단계에서 수행해야 합니다.
