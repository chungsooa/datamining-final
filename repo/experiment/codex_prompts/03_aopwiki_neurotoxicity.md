# Codex 작업 3 — AOP-Wiki 신경독성 유해결과경로 수집

아래 내용을 레포 루트에서 Codex CLI 에 그대로 붙여넣으세요.

---

## 배경

데이터마이닝 기말 프로젝트입니다. 지금까지 "살충제 → 유전자 → 질환" 연결은
통계적 연관(CTD, STRING, Open Targets)으로만 만들어져 있습니다.
여기에 **독성학에서 인정되는 인과 경로 틀(AOP, Adverse Outcome Pathway)** 을 얹어서,
"분자 개시 사건(MIE) → 중간 핵심 사건(KE) → 유해 결과(AO)" 사슬로 설명하려 합니다.

피레스로이드의 고전적 MIE 는 **전압개폐 나트륨채널(VGSC) 개폐 지연**입니다.
레포에 이미 `repo/data/Insecticide_..._VGSC_analysis.xlsx` 가 있고,
GEO 유전자 중 `SCN3B`(나트륨채널 베타3 소단위)가 잡혀 있습니다. 이 연결을 AOP 로 뒷받침해야 합니다.

**주의**: 레포의 `compound_aop_analysis/` 폴더에는 AOP 파이프라인이 있지만
`mock_data.py` 로 돌아가는 **합성 데이터**입니다. 보고서 근거로 쓸 수 없습니다.
이 작업의 목적은 그 자리를 **실제 AOP-Wiki 기록**으로 채우는 것입니다.

## 작업

`repo/experiment/query_aopwiki_v1.py` 를 작성해서 실행하세요.

AOP-Wiki 접근 방법은 둘 중 되는 쪽을 쓰세요. **먼저 어느 쪽이 되는지 확인하고 로그에 적으세요.**

- (A) SPARQL 엔드포인트: `https://aopwiki.rdf.bigcat-bioinformatics.org/sparql`
- (B) XML 전체 덤프: `https://aopwiki.org/downloads/aop-wiki-xml.gz` 를 받아 `xml.etree` 로 파싱
  (덤프가 크면 받아서 파싱만 하고, 원본 gz 는 `.gitignore` 에 있으니 커밋하지 마세요.)

### (1) 관련 AOP 목록 — `repo/data/aopwiki_neurotox_aops_v1.csv`

아래 키워드가 AOP 제목/MIE/KE/AO 어디든 들어가는 AOP 를 전부:

```
sodium channel, voltage-gated, neurotoxicity, neurodegeneration, seizure, convulsion,
learning and memory, cognitive, neuroinflammation, dopamin, GABA, acetylcholinesterase,
developmental neurotoxicity, neuronal, synaptic, axon
```

칼럼: `aop_id, aop_title, aop_url, oecd_status, saaop_status, weight_of_evidence, taxonomic_applicability, sex_applicability, life_stage_applicability, short_description`

### (2) 사건(KE) 구성 — `repo/data/aopwiki_key_events_v1.csv`

(1)의 AOP 각각에 대해 사건들을 순서대로:

칼럼: `aop_id, event_id, event_title, event_type (MIE|KE|AO), biological_level (molecular|cellular|tissue|organ|individual|population), event_order, event_url`

### (3) 사건 관계 — `repo/data/aopwiki_key_event_relationships_v1.csv`

칼럼: `aop_id, ker_id, upstream_event_id, upstream_event_title, downstream_event_id, downstream_event_title, adjacency (adjacent|non-adjacent), evidence (High|Moderate|Low), quantitative_understanding`

### (4) 유전자/단백질 매핑 — `repo/data/aopwiki_event_gene_map_v1.csv`

각 사건에 붙은 생물학적 객체(gene/protein) 주석을 뽑으세요.
AOP-Wiki 는 사건에 Entrez/UniProt/Ensembl 중 하나를 달아둡니다.

칼럼: `aop_id, event_id, event_title, object_name, object_type, entrez_geneid, gene_symbol, uniprot_accession, ensembl_id, source_field`

**이 파일이 제일 중요합니다.** 이걸로 GEO 24개 유전자와 AOP 를 연결합니다.

### (5) 화학물질 스트레서 — `repo/data/aopwiki_stressors_v1.csv`

(1)의 AOP 에 등록된 스트레서(chemical) 목록:

칼럼: `aop_id, stressor_id, stressor_name, casrn, dtxsid, evidence`

피레스로이드 5종(permethrin, deltamethrin, bifenthrin, prallethrin, piperonyl butoxide)과
CAS 로 대조해서 `repo/data/aopwiki_pyrethroid_match_v1.csv` 도 만드세요:
`compound_name, cas, matched_aop_id, matched_stressor_name, match_method (cas|name|none), note`
매칭 안 되면 `match_method=none` 으로 남기세요. **없는 걸 있다고 하면 안 됩니다.**

### (6) GEO 유전자 교차 — `repo/data/aopwiki_geo_gene_overlap_v1.csv`

`repo/data/union_gene_ids_v1.csv` 의 유전자(특히 아래 24개)와 (4)를 Entrez GeneID 로 조인:

```
TMEM132A, UTS2, G0S2, SLC12A5, FOSB, ID1, KCNJ1, NR4A2, SCGB3A1, SCN3B,
SEMA6B, ENTPD3, FOSL1, EGR3, DDN, KLRF2, RPL3L, KDM5D, DDX3Y, ZFY, USP9Y, RPS4Y1, UTY, EIF1AY
```

칼럼: `gene_symbol, entrez_geneid, model_support, group_direction, aop_id, aop_title, event_id, event_title, event_type, biological_level`

겹치는 게 0건일 수도 있습니다. **0건이면 0건이라고 로그에 쓰세요.** 억지로 맞추지 마세요.
대신 그 경우 SCN3B 와 같은 계열(SCN1B/2B/4B, SCN1A~SCN11A)로 확장 조인한 결과를
`repo/data/aopwiki_geo_gene_overlap_family_v1.csv` 에 따로 만들고, 확장 기준을 로그에 명시하세요.

### 규칙

- 표준 라이브러리만 (`urllib.request`, `xml.etree.ElementTree`, `csv`, `json`, `gzip`).
- 요청 사이 1초 이상.
- CSV 는 `utf-8-sig`.
- 큰 XML 은 `iterparse` 로 스트리밍 파싱하고 다 쓴 엘리먼트는 `clear()` 하세요. 메모리로 죽지 않게.
- **값을 지어내지 마세요.** 특히 (5)(6)의 매칭.

### 로그

`repo/experiment/aopwiki_log_v1.md` 에:

- 어느 접근 방법(A/B)을 썼는지, 왜 그쪽인지
- AOP-Wiki 덤프/릴리스 날짜
- 파일별 행 수
- 키워드별로 몇 개 AOP 가 걸렸는지
- 피레스로이드 CAS 매칭 결과 (화합물별 성공/실패)
- GEO 24개 유전자 교차 결과 (몇 개 유전자가 몇 개 AOP 에 걸렸는지)
- 자체 검증 표: `event_type` 값이 MIE/KE/AO 중 하나인지, `aop_id` 가 (1)에 다 있는지,
  KER 의 upstream/downstream 이 (2)에 존재하는 event_id 인지
- 실패 요청은 `repo/experiment/aopwiki_errors_v1.log`

### 끝내고

```
git add repo/data repo/experiment
git commit -m "add AOP-Wiki neurotoxicity pathway data"
git push
```

커밋 후 **AOP 수, 피레스로이드 매칭 결과, GEO 유전자 교차 건수를 한 줄로 요약**해서 알려주세요.
