# Codex 작업 1 — 약물유전체(CPIC + PharmGKB) 수집

아래 내용을 레포 루트에서 Codex CLI 에 그대로 붙여넣으세요.

---

## 배경

데이터마이닝 기말 프로젝트입니다. 피레스로이드계 살충제와 향정신성의약품이
**같은 약물대사효소(CYP)를 두고 경쟁할 가능성**이 있고, 그 효소의 유전형이
사람마다 달라서 **부작용 정도가 개인별로 달라진다**는 가설을 검증하려고 합니다.

이미 레포에 있는 것:
- `repo/data/union_gene_ids_v1.csv` — GEO GSE251778(주요우울장애 혈액 전사체)에서 나온 유전자
- `repo/data/INCB_PubChem_대조표.xlsx` — INCB 관제 마약/향정신성의약품 373종 (CAS, InChIKey, PubChem CID 포함)
- `repo/data/opentargets_gene_disease_v1.csv` — Open Targets 유전자-질환 연관 (Claude 가 수집)

지금 필요한 것: **유전형별 대사 표현형과 약물 권고**, 그리고 **집단별 대립유전자 빈도**.
이 두 가지가 "개인별 부작용 차이"의 정량적 근거가 됩니다.

## 작업

`repo/experiment/query_cpic_pharmgkb_v1.py` 를 새로 작성해서 실행하고,
결과를 `repo/data/` 에 저장하세요.

### 대상 유전자

```
CYP2B6, CYP2C9, CYP2C19, CYP2D6, CYP3A4, CYP3A5, ABCB1, NR1I2, CES1, COMT, HTR2A, SLC6A4
```

### 가져올 데이터

**(1) CPIC API** — `https://api.cpicpgx.org/v1/` (PostgREST, 키 불필요)

- `GET /pair?select=*` → 유전자-약물 쌍, CPIC 수준(A/B/C/D), FDA 라벨 표시 여부
  → `repo/data/cpic_gene_drug_pairs_v1.csv`
  칼럼: `gene, drug, cpic_level, pgx_on_fda_label, guideline_id, guideline_name, guideline_url, used_for_recommendation`

- `GET /recommendation?select=*` → 표현형별 처방 권고
  대상 유전자의 쌍만 남김.
  → `repo/data/cpic_phenotype_recommendation_v1.csv`
  칼럼: `gene, drug, phenotypes, activity_score, implications, drug_recommendation, classification, comments`

- `GET /allele_frequency?select=*` 와 `GET /population?select=*` 을 조인
  → `repo/data/cpic_allele_frequency_v1.csv`
  칼럼: `gene, allele_name, population_group, ethnicity, frequency, subject_count, pmid`
  (biogeographical group 별 빈도가 핵심입니다. 없으면 population 테이블의 해당 칼럼명을 확인해서 맞춰 쓰세요.)

- `GET /diplotype?select=*` → 이배체형 → 표현형 매핑
  → `repo/data/cpic_diplotype_phenotype_v1.csv`
  칼럼: `gene, diplotype, generesult (또는 phenotype), activity_score, lookupkey`

**(2) PharmGKB API** — `https://api.pharmgkb.org/v1/data/` (공개 읽기, 키 불필요)

- `GET /clinicalAnnotation?location.genes.symbol=<유전자>&view=max`
  → `repo/data/pharmgkb_clinical_annotations_v1.csv`
  칼럼: `gene, variant, allele, drugs, phenotype_categories, level_of_evidence, score, text, pmid_count, pharmgkb_id`
  `phenotype_categories` 에 `Toxicity`, `Dosage`, `Efficacy`, `Metabolism/PK` 가 들어갑니다. 그대로 보존하세요.

- `GET /variantAnnotation?...` 가 너무 무거우면 생략해도 됩니다. clinicalAnnotation 이 우선입니다.

### 필수 가공

`repo/data/pgx_psychotropic_link_v1.csv` 를 만드세요. 이게 보고서에 직접 들어갈 표입니다.

INCB 대조표(`repo/data/INCB_PubChem_대조표.xlsx`, 시트 2개: Yellow List, Green List)의
약물명(`약물명(일반명/INN)` 칼럼)과 CPIC/PharmGKB 의 약물명을 **대소문자 무시 + 공백 정규화**로 맞춰
교집합을 찾습니다. 칼럼:

```
incb_ids_code, incb_schedule, incb_drug_name, incb_cas, incb_cid,
matched_source (cpic|pharmgkb|both), gene, cpic_level, phenotype_or_allele,
implication_or_recommendation, level_of_evidence, match_method (exact|normalized|synonym), match_note
```

매칭이 안 된 INCB 약물도 전부 남기되 `matched_source` 를 빈 칸으로 두세요.
**매칭률(몇 개 중 몇 개)을 로그에 반드시 적으세요.** 보고서에서 커버리지로 씁니다.

### 규칙

- 표준 라이브러리만 (`urllib.request`, `csv`, `json`). xlsx 읽기는 `openpyxl` 만 허용.
- 요청 사이 1초 이상 간격. PostgREST 는 `Range` 헤더나 `limit`/`offset` 으로 페이지네이션.
- CSV 는 `utf-8-sig`.
- **값을 지어내지 마세요.** 응답에 없으면 빈 칸 + 로그에 사유.
- API 응답 구조가 문서와 다르면, 먼저 `limit=1` 로 한 건 받아서 실제 키를 확인하고 거기에 맞추세요.
  추측해서 KeyError 로 죽으면 안 됩니다.

### 로그

`repo/experiment/cpic_pharmgkb_log_v1.md` 에:

- 조회 날짜, 각 엔드포인트 URL, CPIC/PharmGKB 데이터 버전(응답 헤더나 `/version` 에 있으면)
- 파일별 행 수
- INCB ↔ CPIC/PharmGKB 매칭률
- 자체 검증 표: 필수 칼럼 결측 수, 빈도값이 0~1 범위인지, 중복 행 수
- 실패한 요청은 `repo/experiment/cpic_pharmgkb_errors_v1.log` 에

### 끝내고

```
git add repo/data repo/experiment
git commit -m "add CPIC and PharmGKB pharmacogenomics data"
git push
```

커밋 후 **각 파일의 행 수와 INCB 매칭률을 한 줄로 요약**해서 알려주세요.
