# Codex 작업 4 — Reactome 과대표현 분석 + KEGG 경로 보강

아래 내용을 레포 루트에서 Codex CLI 에 그대로 붙여넣으세요.

---

## 배경

데이터마이닝 기말 프로젝트입니다. 레포에 Reactome/KEGG 조회 결과가 일부 있지만
(`repo/data/kegg_gene_pathways_v1.csv`, `repo/experiment/reactome_*`),
**통계적 과대표현 분석(over-representation, 조정 p값 포함)이 없습니다.**
Enrichr 결과는 이미 받아봤는데 조정 p 가 유의하지 않았습니다
(`repo/experiment/enrichr_summary_v2.md` 참고). 그래서 다른 틀로 다시 봐야 합니다.

Reactome 분석 서비스는 `reactome.org` 에 있고 클라우드에서 막혀 있어서 로컬에서 받아야 합니다.

## 작업

`repo/experiment/query_reactome_enrichment_v1.py` 를 작성해서 실행하세요.

### 입력 유전자 집합 (세 가지를 각각 따로 돌립니다)

1. `geo_17_nonY` — Y염색체 유전자를 뺀 17개 (성별 교란 제거):
   `TMEM132A, UTS2, G0S2, SLC12A5, FOSB, ID1, KCNJ1, NR4A2, SCGB3A1, SCN3B, SEMA6B, ENTPD3, FOSL1, EGR3, DDN, KLRF2, RPL3L`
2. `geo_24_all` — 위 17개 + Y염색체 7개 (`KDM5D, DDX3Y, ZFY, USP9Y, RPS4Y1, UTY, EIF1AY`)
3. `adme_panel` — 약물대사·수송 패널:
   `NR1I2, NR1I3, CYP3A4, CYP3A5, CYP2B6, CYP2C9, CYP2C19, CYP2D6, CYP1A2, CES1, CES2, ABCB1`

세 집합을 따로 돌리는 이유: 1 vs 2 를 비교하면 **Y염색체 유전자가 결과를 얼마나 끌고 가는지**
보여줄 수 있고, 3 은 혼합 독성 가설 쪽 경로를 따로 잡기 위해서입니다. 세 결과를 꼭 분리해서 저장하세요.

### (1) Reactome 과대표현 분석

`POST https://reactome.org/AnalysisService/identifiers/projection?interactors=false&pageSize=100&page=1&sortBy=ENTITIES_PVALUE&order=ASC&resource=TOTAL&pValue=1&includeDisease=true`
- `Content-Type: text/plain`, 본문은 유전자 심볼 줄바꿈 구분
- `pValue=1` 로 두고 **전부 받은 뒤** 나중에 거르세요. 유의한 것만 받으면 "안 나온 것"을 보고할 수 없습니다.

→ `repo/data/reactome_enrichment_{집합이름}_v1.csv`
칼럼: `gene_set, stId, pathway_name, species, entities_found, entities_total, entities_ratio, entities_pValue, entities_fdr, reactions_found, reactions_total, reactions_ratio, found_gene_symbols (세미콜론 구분)`

`found_gene_symbols` 는 분석 토큰으로 `GET /AnalysisService/token/{token}/found/all/{stId}?resource=TOTAL` 에서 받으세요.
이게 있어야 "어떤 유전자가 그 경로에 들어갔는지"를 보고서에 쓸 수 있습니다.

### (2) Reactome 경로 계층 — `repo/data/reactome_pathway_hierarchy_v1.csv`

(1)에서 나온 경로들의 상위 경로(top-level event)를 붙이세요.
`GET https://reactome.org/ContentService/data/event/{stId}/ancestors`

칼럼: `stId, pathway_name, top_level_stId, top_level_name, depth`

보고서 그림에서 경로를 상위 범주로 묶어 보여주려고 합니다. (예: Signal Transduction, Metabolism of xenobiotics)

### (3) KEGG 보강 — `repo/data/kegg_gene_pathways_v2.csv`

`repo/data/kegg_gene_pathways_v1.csv` 가 이미 있지만 세 집합 전체는 아닙니다.
`https://rest.kegg.jp/link/pathway/hsa:{entrez_id}` 와 `https://rest.kegg.jp/get/{pathway_id}` 로
위 세 집합 전체(53개 유전자, 중복 제거)의 경로를 다시 받으세요.

칼럼: `gene_set, gene_symbol, entrez_geneid, pathway_id, pathway_name, pathway_class`

`pathway_class` 는 KEGG 엔트리의 `CLASS` 줄입니다 (예: "Environmental Information Processing; Signal transduction").
이걸로 경로를 범주별로 묶습니다.

### (4) KEGG 약물·이종생물 대사 경로 확인 — `repo/data/kegg_xenobiotic_pathways_v1.csv`

아래 경로에 세 집합의 유전자가 들어있는지 직접 확인:

```
hsa00980 Metabolism of xenobiotics by cytochrome P450
hsa00982 Drug metabolism - cytochrome P450
hsa00983 Drug metabolism - other enzymes
hsa04976 Bile secretion
hsa05204 Chemical carcinogenesis - DNA adducts
hsa05207 Chemical carcinogenesis - receptor activation
hsa05208 Chemical carcinogenesis - reactive oxygen species
```

칼럼: `pathway_id, pathway_name, gene_symbol, entrez_geneid, gene_set, in_pathway (yes|no)`

### 규칙

- 표준 라이브러리만 (`urllib.request`, `csv`, `json`).
- KEGG 는 요청 사이 **1초 이상** (초과하면 차단당합니다). Reactome 도 1초.
- CSV 는 `utf-8-sig`.
- Reactome 분석 토큰은 유효기간이 있으니, 한 집합 분석이 끝날 때까지 토큰을 들고 쓰세요.
- **p값을 반올림하거나 지어내지 마세요.** 응답 값 그대로.
- 유전자 심볼이 Reactome/KEGG 에서 매핑 실패하면 그 사실을 `repo/data/` 의 결과에
  `not_found` 행으로 남기거나 최소한 로그에 유전자별로 적으세요.

### 로그

`repo/experiment/reactome_kegg_enrichment_log_v1.md` 에:

- 조회 날짜, Reactome 버전(`GET /ContentService/data/database/version`), KEGG 버전(`GET /info/kegg`)
- 집합별 입력 유전자 수 / 매핑 성공 수 / 실패 유전자 목록
- 집합별 FDR < 0.05 경로 수, FDR < 0.25 경로 수, 전체 경로 수
- **17개 집합과 24개 집합 결과 차이** (Y염색체 유전자를 넣었을 때 상위 경로가 어떻게 바뀌는지) — 한 단락
- 자체 검증 표: `entities_found <= entities_total` 인지, p값이 0~1 범위인지,
  `found_gene_symbols` 의 개수가 `entities_found` 와 맞는지
- 실패 요청은 `repo/experiment/reactome_kegg_errors_v1.log`

### 끝내고

```
git add repo/data repo/experiment
git commit -m "add Reactome over-representation and KEGG pathway data"
git push
```

커밋 후 **집합별 FDR<0.05 경로 수와, 17 vs 24 비교 한 줄**을 알려주세요.
