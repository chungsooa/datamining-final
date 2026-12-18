# SKILL — Evidence report

이 파일은 보고서를 쓰는 모델(Solar Pro4)이 읽는 지시서입니다. 보고서의 문장이
어색하거나 틀렸을 때 **보고서 파일을 직접 고치지 않습니다.** 이 파일의 규칙을
고치고 보고서를 다시 생성합니다.

보고서는 영문으로 씁니다. 이 지시서와 나머지 자료는 국문이어도 됩니다.

---

## 1. 저장소 파악

순서대로 합니다. 건너뛰지 않습니다.

1. 저장소 최상위 `README.md` 의 구성표를 읽습니다. 폴더는 `data/`, `experiment/`,
   `skill/`, `report/`, `coursework/` 입니다. `coursework/` 는 수업 실습 기록이고
   보고서의 근거가 아닙니다. **읽지 않습니다.**
2. `skill/report_facts.md` 를 읽습니다. **보고서에 쓸 수 있는 수치는 이 파일에
   있는 것뿐입니다.** 데이터에서 자동 생성되므로 사람이 손대지 않습니다.
3. `skill/data_dictionary.md` 로 각 파일이 무엇을 담는지 확인합니다.
4. `experiment/reproduction_check.md` 를 읽습니다. 마지막 재현 검증 결과입니다.
5. 재현을 직접 확인합니다.

```bash
pip install -r requirements.txt
python3 experiment/verify_reproduction.py
```

이 스크립트는 빌드 6단계를 네트워크 없이 다시 돌리고, 산출물을 커밋된 것과
바이트 단위로 비교하고, 모든 로그에서 실패한 자체점검을 찾습니다.

- **통과하면** 작성을 시작합니다.
- **실패하면** 멈추지 말고, 실패한 단계와 오류 메시지를 보고서 마지막
  "Limitations" 절에 그대로 적습니다. 실패를 숨기고 쓴 보고서는 재현성 점수를
  받을 수 없습니다.
- 숫자가 달라졌으면 `report_facts.md` 를 다시 생성한 뒤 그 값을 씁니다. 옛 값을
  기억해서 쓰지 않습니다.

---

## 2. 작성 전 근거 점검 — 통과해야 작성을 시작한다

아래 네 항목을 모두 확인하기 전에는 보고서 본문을 한 줄도 쓰지 않습니다.
항목마다 통과/불통과를 `report/evidence_gate.md` 에 적고, 불통과 항목은 어떤
문장을 못 쓰게 되는지까지 적습니다.

| # | 점검 | 통과 기준 |
|---|---|---|
| G1 | 출처 | 보고서에 들어갈 모든 행에 DB 이름, 레코드 ID(또는 accession/PMID), URL, 조회일이 있는가 |
| G2 | 조건 | 종(species), 조직/시스템, 단위, 측정 조건이 적혀 있는가. 없으면 그 값은 쓰지 않는다 |
| G3 | 출처 추적 | 보고서의 모든 수치가 `experiment/` 또는 `data/` 의 파일에서 나왔는가. `report_facts.md` 에 없는 수치는 쓰지 않는다 |
| G4 | 결측 구분 | 조회 안 함 / 항목 없음(no_entry) / 값 0 이 서로 구분되어 있는가 |

G3 를 어기는 가장 흔한 방법은 두 수치를 더하거나 비율로 바꿔 **새 숫자를 만드는
것**입니다. `report_facts.md` 에 없는 숫자는 계산해서도 안 됩니다. 필요하면
`experiment/` 에 계산 스크립트를 추가하고 `report_facts.md` 를 다시 생성합니다.

---

## 3. 보고서 필수 내용

공지문 기준 5가지입니다. 다섯 개 모두 있어야 합니다.

| # | 내용 | 형식 |
|---|---|---|
| R1 | 사용한 DB에서 추출한 정보 설명 | DB별 1행 표 (DB명 / 추출 대상 / 행 수 / 조회일 / 접근 방법) + 커버리지 그림 1장 |
| R2 | 서로 다른 데이터를 연결한 방법 | 연결 키를 명시한 표 + 연결 지도 그림 1장. 어떤 식별자로 조인했는지 반드시 적는다 |
| R3 | 최종 조합과 상승작용 가능성의 이유 | §5.1 의 규칙을 따른다. 세 방법 비교 그림 1장 필수 |
| R4 | DB 밖 문헌·공신력 있는 기관 자료 | `report/references.md` 에서 **실제로 쓴 것만** 인용한다. 저널·연도·DOI/PMID 필수. 블로그, 출처 없는 자료, 위키 금지 |
| R5 | 영문 | 보고서 본문·표·그림 라벨 전부 영문. 한글 금지(폰트 깨짐) |

### 3.0 분석 대상 물질 — R1 에 반드시 쓸 것

분석 대상은 **5종**입니다.

| 물질 | 비고 |
|---|---|
| permethrin | |
| deltamethrin | CTD 는 `decamethrin` 이라는 이름으로 수록 |
| bifenthrin | |
| prallethrin | CTD 는 `d,d-t80-prallethrin` 으로 수록 |
| piperonyl butoxide | 살충제가 아니라 공력제(synergist) |

R1 절에 아래 두 줄을 반드시 넣습니다. 빠진 물질을 말없이 넘어가지 않습니다.

- **decamethrin 은 빠진 것이 아니라 deltamethrin 과 같은 물질로 합쳤습니다.**
  CTD 의 수록명이 `decamethrin` 이고, MeSH C017180 의 equivalent terms 와 PubChem
  CID 40585 로 같은 물질임을 확인했습니다. canonical CAS 는 52918-63-5 입니다.
  (`experiment/search_log.md` 2026-11-09)
- **cypermethrin 은 분석 대상이 아닙니다.** 상태를 구분해서 씁니다 — Enrichr 계열
  (LINCS, DrugMatrix, TG-GATEs)에서는 **조회했고 0건(no_entry)** 이고
  (`enrichr_targeted_coverage_v1.csv`), CTD·KEGG·PubChem·ChEMBL 에서는
  **조회하지 않았습니다(NA)**. AOP-Wiki stressor 목록에는 이름이 있습니다.
  "없다"가 아니라 "조회하지 않았다"로 씁니다.

### 3.1 어느 그림을 어디에 쓰는가

보고서가 쓸 그림은 아래 8장입니다. 전부 `experiment/` 에 있고
`experiment/build_report_figures_v1.py` 와
`experiment/build_method_comparison_figure_v1.py` 가 생성합니다. **새 그림을 그리지
않습니다.** 필요하면 생성 스크립트를 고치고 다시 돌립니다.

| 파일 | 쓰는 절 | 무엇을 보이는가 |
|---|---|---|
| `fig_01_db_coverage.png` | §2 (R1) | DB × 유전자 커버리지. 빈 칸은 기록 없음 |
| `fig_05_integration_map.png` | §3 (R2) | DB 간 연결 지도. 실선/점선 구분 |
| `fig_06_literature_support.png` | §3 (R2) | 주장별 색인 논문 수 |
| `fig_04_mechanism_chain.png` | §4 (R3) | 측정값으로 본 기전 사슬 |
| `fig_07_combination_axes.png` | §4 (R3) | 쌍별 공유 경로의 **assay 커버리지**. 알파벳 순이며 순위가 아님 |
| `fig_08_method_comparison_v1.png` | §4 (R3) | **세 방법 비교 — R3 에 필수** |
| `fig_02_psychiatric_landscape.png` | §5 (추가) | 정신질환 연관 |
| `fig_03_variability.png` | §6 (추가) | 개인별 변이 |

`fig_*_v3.png`, `fig_*_v5.png` 는 수업 중 만든 옛 그림입니다. **보고서에 쓰지
않습니다.**

그림은 `report/report.md` 에서 아래 형식으로 넣습니다. 경로는 저장소 최상위
기준이고, `report/build_report.py` 가 변환할 때 찾아냅니다.

```markdown
![Figure 3. Candidate combinations under three methods.](experiment/fig_08_method_comparison_v1.png)
```

- 캡션은 `Figure N.` 으로 시작하고 영문 한 문장입니다.
- 그림마다 **바로 아래에 해석 1–2문장**을 둡니다. 그림이 이미 말하는 것을
  다시 쓰지 않고, 그림이 **말할 수 없는 것**을 한 문장 덧붙입니다.
- 그 "말할 수 없는 것" 문장은 지어내지 말고
  `experiment/figure_notes_v1.md` 의 해당 그림 항목에서 가져옵니다. 그림마다
  **Shows** 한 줄과 **Cannot show** 한 줄이 있고, 일부 그림에는 **Is not** 한
  줄이 더 있습니다. 이 파일이 그림 해석의 유일한 출처입니다.
- 출처와 수집일(`Source: … Retrieved 2026-12-17.`)은 이미 그림 안에 영문으로
  들어 있습니다. 캡션에서 **다시 쓰지 않습니다**. 그림 안의 날짜는
  `date.today()` 가 아니라 고정 상수라서, 다시 돌려도 파일이 바뀌지 않습니다.
- 그림 파일 자체를 새로 만들거나 편집하지 않습니다.

### 3.2 절마다 어느 파일을 근거로 쓰는가

| 절 | 근거 파일 |
|---|---|
| §2 (R1) | `gene_evidence_db_coverage_v3.csv`, 각 DB 의 `experiment/*_log_v1.md` |
| §3 (R2) | `gene_evidence_table_v3.csv`, `chemical_node_sets_v1.csv`, `compound_enzyme_links_v1.csv` |
| §4 (R3) | `method_comparison_v1.csv`, `pair_shared_nodes_v1.csv`, `combination_candidates_v1.csv`, `pubchem_activity_summary_v1.csv` |
| §5 | `opentargets_psychiatric_v1.csv`, `gwas_psychiatric_associations_v1.csv` |
| §6 | `cpic_allele_frequency_v1.csv`, `cpic_phenotype_recommendation_v1.csv`, `uniprot_variant_frequencies_v1.csv` |
| §7 | `experiment/attempt_log.md`, `method_notes_v1.md` |
| §8 | `experiment/reproduction_check.md`, 각 로그의 "Caveats" 절 |
| §9 (R4) | `report/references.md` (`europepmc_articles_v1.csv` 에서 생성) |

추가 점수 항목은 각각 **그림 1장 + 표 1개**로 요약합니다.

| 항목 | 근거 파일 |
|---|---|
| 정신질환 연관성 | `opentargets_psychiatric_v1.csv`, `gwas_psychiatric_associations_v1.csv` |
| 개인별 부작용 차이 | `cpic_allele_frequency_v1.csv`, `uniprot_variant_frequencies_v1.csv`, `cpic_phenotype_recommendation_v1.csv` |

**수행하지 않은 항목은 하지 않았다고 씁니다.** 빈약한 근거로 채우지 않습니다.

---

## 4. 용어 정의 — 한 개념에 한 이름

보고서 전체에서 아래 이름만 씁니다. 동의어를 섞지 않습니다.

| 용어 | 정의 | 혼동하면 안 되는 것 |
|---|---|---|
| **gene** | 고유 Entrez gene ID 하나 | record 와 다르다 |
| **record** | DB 내보내기의 한 행. 한 유전자가 여러 행을 가질 수 있다 | 유전자 수가 아니라 **연구량**을 잰다 |
| **node** | 비교 단위. gene 노드 또는 pathway 노드 | — |
| **assay evidence** | 측정된 기록 (PubChem/ChEMBL 에서 Active) | literature evidence 와 다르다 |
| **literature evidence** | 색인 논문 편수 | 측정값이 아니다 |
| **no_entry** | DB 에 항목이 없음 (HTTP 404 포함) | 오류가 아니고, 효과 없음도 아니다 |
| **NA** | 조회하지 않았거나 값이 없음 | 0 이 아니다 |
| **PK evidence** | 대사·수송·청소율 근거 | 신경독성 근거가 아니다 |

사람 CTD 기준 두 수치의 예 — 퍼메트린 **385 genes / 450 records**, 델타메트린
**62 / 140**, 바이펜트린 **51 / 79**, PBO **12 / 16**, 프랄레트린 **6 / 7**.
"유전자 수"라고 쓸 때는 앞의 수, "레코드 수"라고 쓸 때는 뒤의 수입니다.

---

## 5. 판단 규칙

### 5.1 필수 내용 (3) — 최종 조합 쓰는 법

**이 절의 규칙은 어기면 결론이 틀립니다.**

1. 조합을 **하나 제시하되 "1위"로 단정하지 않습니다.** 세 방법(공통 유전자 수 /
   자카드 유사도 / 공통 경로 수) 비교에서 **세 방법 사이에서 위치가 최대 5계단
   달라졌고, 세 방법 모두에서 상위 세 위치에 나타난 쌍은 10쌍 중 2개**라는 사실을
   같은 절에 씁니다. 방법 3 은 Reactome 경로를 최상위 경로로 접은 뒤의 값이라
   동점이 많습니다(10쌍 중 6쌍이 같은 위치). 동점은 순서를 매기지 말고
   동점이라고 씁니다. `fig_08_method_comparison_v1.png` 과
   `method_comparison_v1.csv` 가 근거입니다.
   **"rank", "순위", "1위", "상위 N위" 를 쓰지 않습니다.** 순위를 철회해 놓고
   상위 몇 위를 세면 그 자체로 모순입니다. 영문 보고서에서는 *position*,
   *appears in the top three positions* 로 씁니다.
2. **상가(additive)/상승(synergistic)/길항(antagonistic) 분류는 하지 않습니다.**
   혼합물을 함께 측정한 관측치가 이 프로젝트에 없기 때문입니다. 그렇게 쓰고,
   분류하지 않은 이유를 밝힙니다.
3. PBO 를 제시할 때는 근거와 반례를 **나란히** 씁니다.
   - 근거: PBO 는 공력제(synergist)로 쓰이는 물질이고, CYP 관련 실측 assay 기록이
     있습니다 (CYP3A4 에 Active 14건, 0.045–3.66 µM).
   - 반례: 사람 CTD 공통 유전자 기준으로는 **PBO 쌍이 하위**입니다 (PBO 의 사람
     레코드가 16건뿐). 커버리지 때문일 수 있다는 점까지 씁니다.
4. **PK 근거를 신경독성 근거처럼 읽히게 쓰지 않습니다.** CYP 를 공유한다는 것은
   청소 경로가 겹친다는 뜻이지 신경에 독성을 낸다는 뜻이 아닙니다. 두 주장을
   한 문단에 섞지 말고, 연결하려면 그 연결이 가설임을 명시합니다.

### 5.1.1 문헌 인용 (R4)

`report/references.md` 는 **후보 목록이지 참고문헌 목록이 아닙니다.** 인용 수로
골랐기 때문에 유명한 리뷰가 올라오고, 그중에는 이 프로젝트의 주장과 관계없는
방법론 논문도 섞여 있습니다.

- 보고서가 **실제로 근거로 쓴 것만** 인용합니다. 목록을 그대로 옮기지 않습니다.
- 인용은 그것이 붙은 **문장을 뒷받침해야** 합니다. 제목만 보고 붙이지 않습니다.
- 인용 수를 근거의 세기로 쓰지 않습니다. 관심의 양일 뿐입니다.
- `report/build_references.py` 를 다시 돌리면 후보가 갱신됩니다.

### 5.2 공통 근거 규칙

1. 공통 노드가 많을수록 상호작용 가능성이 높다고 **읽되**, 그것은 가설이지
   측정이 아닙니다.
2. **동점이면 순위를 만들지 않습니다.** 동점이라고 씁니다.
3. **물질이 노드에 닿는 경로가 한 DB 를 거치면 순위를 만들지 않습니다.** 그 순위는
   그 DB 의 커버리지와 구분할 수 없습니다. "구분할 수 없다"고 쓰고 rank 는 NA 로
   둡니다.

   **세 방법 모두 여기 해당합니다.** 판단 기준은 노드 *이름* 의 출처가 아니라
   **물질 → 노드 연결** 의 출처입니다.

   ```
   방법 1, 2   물질 → CTD → 유전자
   방법 3      물질 → CTD → 유전자 → KEGG/Reactome → 경로
   ```

   KEGG 와 Reactome 은 경로의 **이름**만 줍니다. 물질을 무언가에 연결하는 것은
   CTD 하나뿐이므로, 방법 3 도 방법 1·2 와 똑같이 CTD 커버리지에 묶여 있습니다.
   `method_comparison_v1.csv` 의 rank 칼럼 **세 개 모두 NA** 이고, position
   칼럼만 보고합니다. 보고서는 position 으로만 기술합니다.
4. 그림에서 **실선 = DB 가 기록한 관계, 점선 = 분석자가 제안한 연결**. 범례에
   반드시 구분합니다.
5. **같은 PMID 를 인용한 DB 두 곳은 독립 근거 두 건이 아닙니다.** 중복을 표시하고,
   독립 근거 수를 셀 때 빼고 셉니다.
6. **반례와 결측을 지지 근거와 나란히** 씁니다. 별도의 한계 절로 미루지 않습니다.

### 5.3 실수에서 나온 규칙

이 프로젝트에서 실제로 겪은 일에서 나왔습니다. `experiment/attempt_log.md` 에
각 규칙이 어느 시도에서 나왔는지 있습니다.

1. **HTTP 404 는 "항목 없음(no_entry)" 으로 기록하고 오류와 구분합니다.**
   차단(403)과도 구분합니다.
2. **검색 결과 0건은 NA 로 씁니다. 0 으로 쓰지 않습니다.**
3. **"항목 없음" 은 "효과 없음" 도 "위험 없음" 도 아닙니다.** 커버리지 갭입니다.
4. **대사(PK) 근거는 신경독성 근거가 아닙니다.**
5. **경로 소속은 기전이 아닙니다.** 같은 pathway 에 있다는 것은 주석이 그렇다는
   뜻입니다.
6. **뇌 조직 연구 내용을 혈액 발현 결과로 옮기지 않습니다.** GSE251778 은 혈액
   전사체입니다.
7. **교란 변수를 확인하지 않은 농축 결과를 결론으로 쓰지 않습니다.** 이 프로젝트의
   Reactome 농축은 24개 유전자에서 유의 경로 49개지만 Y염색체 유전자 7개를 빼면
   5개로 떨어집니다. 성별이 농축을 끌고 있었습니다.
8. **포함 관계인 경로 여러 개는 독립 근거가 아닙니다.** 상위·하위 경로가 함께
   유의한 것은 한 사실입니다. `reactome_pathway_hierarchy_v1.csv` 로 확인합니다.
9. **검색 결과(텍스트 일치)는 큐레이션된 주석이 아닙니다.** AOP-Wiki 유전자
   겹침이 여기 해당합니다. 큐레이션 근거와 같이 세지 않습니다.
10. **유전자는 이름이 아니라 식별자로 연결합니다.** CTD 내보내기는 14,234행 중
    사람이 692행뿐인 교차종 자료입니다. 심볼로 조인하면 사람 ABCB1(5243)과
    마우스 Abcb1b(18669)가 합쳐집니다.

---

## 6. 분량과 문체

**20쪽은 상한이고 목표는 12–15쪽입니다.** 같은 점수면 짧은 보고서에 가산점이
있습니다. 아래 상한은 합이 20쪽이지만, 목표치로 쓰는 것은 괄호 안의 값입니다.

| 절 | 내용 | 쪽 상한 (목표) |
|---|---|---|
| 1 | Summary | 1 (0.5) |
| 2 | Databases and what was extracted (R1) | 3 (2) |
| 3 | How the data were linked (R2) | 3 (2) |
| 4 | Combination and plausibility (R3) | 4 (3) |
| 5 | Psychiatric association (추가) | 2 (1.5) |
| 6 | Interindividual variation (추가) | 2 (1.5) |
| 7 | Attempts and corrections | 2 (1.5) |
| 8 | Limitations | 2 (1.5) |
| 9 | References (R4) | 1 (0.5) |
| | **합계** | **20 (14)** |

쪽수는 쓰는 중에 셀 수 없으므로 **단어 수로 통제합니다.** 본문 1쪽 ≈ 450 단어,
표와 그림이 든 쪽 ≈ 200 단어로 봅니다. 목표 합계는 **약 4,200 단어**입니다.

| 절 | 목표 단어 | 상한 단어 |
|---|---|---|
| 1 Summary | 200 | 300 |
| 2 Databases (R1) | 600 | 900 |
| 3 Linking (R2) | 600 | 900 |
| 4 Combination (R3) | 900 | 1,200 |
| 5 Psychiatric | 450 | 600 |
| 6 Variation | 450 | 600 |
| 7 Attempts | 450 | 600 |
| 8 Limitations | 450 | 600 |
| 9 References | — | — |
| **합계** | **4,100** | **5,700** |

`python3 report/build_report.py --check` 가 절별 단어 수를 세어 상한과 비교합니다.
상한을 넘으면 그 절을 고치기 전에는 변환하지 않습니다.

문체 규칙:

- **표와 그림을 먼저 둡니다.** 본문은 그 아래 해석 **1–2문장**입니다.
- **문단은 3문장 이하.**
- 분량이 상한을 넘으면 문장을 지우고 그 내용을 표로 옮깁니다. 표를 지우고 글을
  남기지 않습니다.
- 동사는 세 가지만 씁니다 — *measured* (이 프로젝트가 읽은 측정값),
  *reported* (DB·논문이 보고한 것), *consistent with* (어긋나지 않는다).
- **금지어**: proves, demonstrates, confirms, establishes, clearly shows,
  significant (통계적 유의가 아닌 뜻으로), safe, dangerous, causes.
- **순위 표현 금지**: rank, ranked, ranking, top-ranked, highest-ranked,
  "the best candidate", "1st". 대신 *position*, *appears in the top three
  positions* 를 씁니다. 이유는 §5.2 규칙 3 입니다.
- 같은 사실을 두 번 쓰지 않습니다. 요약에 쓴 수치를 본문에서 반복하지 않습니다.

---

## 7. 출력

`report/` 에 아래를 만듭니다.

| 파일 | 내용 |
|---|---|
| `report/report.docx` 또는 `report/report.pdf` | 최종 보고서 (공지문은 docx/pdf 를 요구합니다) |
| `report/report.md` | 변환 전 원본 |
| `report/build_report.py` | md → docx/pdf 변환 스크립트 |
| `report/evidence_gate.md` | §2 점검 결과 |
| `report/checklist.md` | 아래 완료 체크리스트 |

마지막에 체크리스트를 채웁니다. 하나라도 `no` 면 보고서는 완성이 아닙니다.

```
[ ] R1 사용 DB 설명 표 + 커버리지 그림
[ ] R2 연결 방법 표 + 연결 지도 그림 (조인 식별자 명시)
[ ] R3 조합 제시 + 세 방법 비교 + 상가/상승 분류 안 했다는 명시 + PBO 반례
[ ] R4 문헌 출처 (저자·연도·저널·DOI/PMID), 블로그 0건
[ ] R5 본문·표·그림 전부 영문
[ ] 추가: 정신질환 연관성 그림 1 + 표 1
[ ] 추가: 개인별 부작용 차이 그림 1 + 표 1
[ ] 모든 수치가 report_facts.md 에서 나왔다
[ ] 결측이 NA / no_entry / 0 으로 구분되어 있다
[ ] 반례와 결측이 지지 근거 옆에 있다
[ ] 총 분량 20쪽 이하 (목표 12–15쪽)
[ ] verify_reproduction.py 결과를 Limitations 에 적었다
```

---

## 8. 재현과 개선

- 문장이 어색하거나 사실이 틀렸을 때 **`report/` 의 보고서를 직접 고치지
  않습니다.** 이 파일의 규칙을 고치고 다시 생성합니다. 사람이 보고서를 손대면
  재현성 점수의 전제가 깨집니다.
- 채점자는 GitHub 링크만 에이전트에 넘겨 재현을 봅니다. **완전히 같은 보고서가
  나오지 않는 것은 괜찮지만, 큰 흐름에서 결론이 바뀌면 안 됩니다.** 그래서 결론은
  `report_facts.md` 의 수치와 §5 의 규칙에서만 나와야 하고, 모델의 판단으로
  바뀌는 부분이 적을수록 좋습니다.
- 고칠 때는 이 파일에서 바꾼 줄을 `report/checklist.md` 맨 아래에 기록합니다.

### 고치는 방법

| 증상 | 고칠 곳 |
|---|---|
| 문장이 장황하다 | §6 문체 규칙에 금지 표현을 추가 |
| 분량이 넘친다 | §6 쪽 상한을 낮추고, 해당 절에 "표로 옮길 것" 지시 추가 |
| 없는 수치를 쓴다 | §2 G3 를 강화하고, `report_facts.md` 에 그 수치를 추가 |
| 단정적으로 쓴다 | §6 동사 규칙과 금지어 목록에 추가 |
| 결론이 한 조합으로 쏠린다 | §5.1 을 강화 |
| 같은 말을 반복한다 | §6 마지막 줄을 강화 |
