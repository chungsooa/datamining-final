# Codex 작업 2 — PubChem 생물검정(BioAssay) 수집

아래 내용을 레포 루트에서 Codex CLI 에 그대로 붙여넣으세요.

---

## 배경

데이터마이닝 기말 프로젝트입니다. 과제 요구사항에 "화학물질 리스트 내 물질을 기준으로
각 데이터베이스에서 연관 정보(assay 정보, 유전자, 단백질, pathway 등)를 수집"이 있는데,
**assay 정보가 아직 없습니다.** PubChem BioAssay 로 채워야 합니다.

대상 화합물은 이미 레포에 정리돼 있습니다 — `repo/data/kegg_compound_ids_v2.csv`:

| compound_id | 이름 | CAS |
|---|---|---|
| C18510 | Prallethrin | 23031-36-9 |
| C14388 | Permethrin | 52645-53-1 |
| C18880 | Piperonyl butoxide | 51-03-6 |
| C10985 | Deltamethrin | 52918-63-5 |
| C10980 | Bifenthrin | 82657-04-3 |

Piperonyl butoxide(PBO)는 살충 성분이 아니라 **공력제(synergist)** 입니다.
CYP 억제로 피레스로이드 대사를 늦춰 효력을 올린다고 알려져 있고,
이 프로젝트의 혼합 독성 가설에서 핵심이라 **PBO 의 CYP 관련 assay 를 특히 꼼꼼히** 받아주세요.

## 작업

`repo/experiment/query_pubchem_bioassay_v1.py` 를 작성해서 실행하세요.
PubChem PUG-REST: `https://pubchem.ncbi.nlm.nih.gov/rest/pug/`

### (1) CID 확정 — `repo/data/pubchem_cid_map_v1.csv`

CAS 로 조회하고, 이름으로도 조회해서 **두 결과가 일치하는지 확인**하세요.
불일치하면 둘 다 기록하고 로그에 적으세요. (Deltamethrin 은 CAS 가 두 개 돌아다니는 전례가 있습니다 —
`repo/experiment/search_log.md` 참고.)

칼럼: `compound_id, name, cas, cid_by_cas, cid_by_name, cid_final, inchikey, molecular_formula, canonical_smiles, lookup_method, agreement (yes|no), note`

### (2) Assay 요약 — `repo/data/pubchem_assaysummary_v1.csv`

각 CID 에 대해:
`GET /compound/cid/{cid}/assaysummary/JSON`

칼럼은 응답이 주는 대로 전부 보존하되 최소한 다음은 있어야 합니다:
`cid, compound_name, aid, assay_name, assay_type, activity_outcome, activity_value, activity_name, target_geneid, target_gene_symbol, target_name, pubmed_id, source`

### (3) 사람 단백질 표적만 추린 표 — `repo/data/pubchem_human_targets_v1.csv`

(2)에서 `target_geneid` 가 있는 행만 남기고, 사람 유전자인지 확인해서 정리.
사람 유전자 확인은 `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=gene&id={geneid}&retmode=json` 로
`taxid == 9606` 인지 보세요.

칼럼: `cid, compound_name, aid, target_geneid, target_gene_symbol, taxid, is_human, activity_outcome, activity_value, activity_name, assay_name, pubmed_id`

### (4) CYP 관련 assay — `repo/data/pubchem_cyp_assays_v1.csv`

(2)(3)에서 assay 이름이나 표적 유전자가 아래에 걸리는 행만:

```
CYP1A2, CYP2B6, CYP2C9, CYP2C19, CYP2D6, CYP3A4, CYP3A5, CES1, CES2,
그리고 assay_name 에 "cytochrome", "CYP", "carboxylesterase", "P450" 포함 (대소문자 무시)
```

칼럼은 (3)과 동일 + `match_reason` (어떤 규칙으로 걸렸는지).

### (5) 활성 요약 — `repo/data/pubchem_activity_summary_v1.csv`

화합물 × 표적 유전자 단위로 집계:
`compound_name, target_gene_symbol, n_assays, n_active, n_inactive, n_inconclusive, min_activity_value, median_activity_value, max_activity_value, activity_name_modes, aids (세미콜론 구분, 최대 20개)`

**주의**: `activity_value` 는 assay 마다 단위가 다릅니다(IC50 µM, % inhibition 등).
단위가 섞인 걸 그냥 평균 내면 안 됩니다. `activity_name` 별로 나눠서 집계하거나,
최소한 `activity_name_modes` 에 어떤 지표들이 섞였는지 남기세요.
단위를 환산하지 말고 원본 그대로 두세요.

### 규칙

- 표준 라이브러리만 (`urllib.request`, `csv`, `json`).
- **PubChem 은 초당 5요청 제한.** 요청 사이 0.25초 이상, 429 받으면 지수 백오프로 재시도(최대 3회).
- CSV 는 `utf-8-sig`.
- assay 가 수천 건일 수 있습니다. 전부 받되, 너무 크면 `repo/data/` 대신
  행 수를 로그에 적고 CYP/사람표적 중심으로 추린 파일만 남겨도 됩니다. 판단해서 하고 로그에 쓰세요.
- **값을 지어내지 마세요.** 없으면 빈 칸 + 사유.

### 로그

`repo/experiment/pubchem_bioassay_log_v1.md` 에:

- 조회 날짜, 엔드포인트
- CID 확정 결과 (CAS 조회와 이름 조회가 일치했는지 화합물별로)
- 파일별 행 수
- 화합물별 assay 수, 그중 active 수
- 자체 검증 표: CID 형식(정수), 중복 (cid, aid) 쌍 수, `is_human` 플래그 분포
- 실패 요청은 `repo/experiment/pubchem_bioassay_errors_v1.log`

### 끝내고

```
git add repo/data repo/experiment
git commit -m "add PubChem bioassay data for pyrethroids and PBO"
git push
```

커밋 후 **화합물별 assay 수와 CYP 관련 assay 수를 한 줄로 요약**해서 알려주세요.
