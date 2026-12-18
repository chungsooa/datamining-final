# Attempt log

Every row is something that was actually run. Where a fix has not been made
yet, the status says 예정 and nothing claims otherwise. Sources: this
repository's `search_log.md` and the per-database logs beside it.

| # | 시도 | 결과 | 배운 점 | 개선 | 상태 |
|---|---|---|---|---|---|
| 1 | CTD 의 `decamethrin` 과 deltamethrin 이 같은 물질인지 확인 | CAS 가 52820-00-5 와 52918-63-5 로 갈림. PubChem CID 2982 는 입체 미지정, CID 40585 는 입체 지정 | 같은 이름이라도 입체화학이 다르면 다른 레코드다. 이름만 보고 합치면 안 된다 | MeSH C017180 의 equivalent terms 로 교차 확인 후 canonical 을 52918-63-5 로 고정, alt CAS 를 별도 칼럼에 보존 | 완료 |
| 2 | KEGG 화합물 파싱 v1 | DBLINKS 가 여러 줄일 때 CAS 를 놓침 | 줄 단위로 끊어 읽으면 여러 줄 필드를 잃는다 | v2 에서 원본 파일 재파싱 + CAS 5개 전수 검증 | 완료 |
| 3 | STRING 결과로 유전자 증거표 v1 작성 | 이웃 수가 전부 0 | TSV 를 쉼표로 읽었는데 오류 없이 빈 값이 나왔다. 조용한 실패가 가장 위험하다 | 구분자 수정 + `degree 합 = 2 × 연결선` 자체 검증을 스크립트에 넣음 | 완료 |
| 4 | Enrichr 웹 화면에서 상위 항목 읽기 | citalopram·haloperidol 이 상위로 보임 | 화면의 순위는 조정 p 가 아니다 | API v2 로 재조회했더니 해당 항목은 비유의. 보고서에서 **정정**하고 순위와 유의성을 분리해 기술 | 완료 |
| 5 | Enrichr API v1 | `ValueError: No matching Enrichr libraries found` | 응답이 `{"statistics":[...]}` 구조인데 최상위를 목록으로 읽었다 | v2 에서 `statistics` 키 + `libraryName` 으로 수정 | 완료 |
| 6 | LINCS·DrugMatrix·TG-GATEs 에서 피레스로이드 검색 | 6종 전부 0건, PBO 만 1건(조정 p 0.052, 비유의) | **0건은 "효과 없음"이 아니라 커버리지 갭이다.** NA 로 적어야 한다 | 0건을 NA 로 기록하고 "항목 없음"과 "효과 없음"을 구분하는 규칙을 SKILL 에 명시 | 완료 |
| 7 | repo 폴더 생성 v1~v3 | 3회 실패 — 경로 접두사 검증 버그, 분류 전 해시 계산으로 PowerPoint 잠금 파일 PermissionError, failed_attempts 복사 규칙이 직전 실패 잔해를 다시 복사 | 개수가 맞아도(132=132) 경로 형식이 다르면 검증은 통과한 게 아니다 | v5 에서 제외 대상을 읽기 전에 분류하도록 순서 변경. 복사 218개 전수 SHA-256 일치 | 완료 |
| 8 | 클라우드에서 PubChem·CTD·STRING·KEGG·Reactome·CPIC·AOP-Wiki 조회 | 전부 HTTP 403 (프록시 차단) | 차단(403)과 항목 없음(404)은 다른 사건이다. 섞어 기록하면 나중에 구분할 수 없다 | EBI 경로로 우회 가능한 것은 우회하고, 나머지는 허용 목록에 호스트를 추가해 직접 수집 | 완료 |
| 9 | GWAS Catalog v2 로 형질 자유검색 | `/efotraits` 404, `/efotraits/{id}/associations` 500 | 엔드포인트가 있다고 문서에 적혀 있어도 실제로 동작하지 않을 수 있다 | 형질 쪽 조회를 **삭제**하고 코드와 로그에 실패한 엔드포인트를 그대로 남김. 약물반응 약물유전체는 CPIC 로 대체 | 완료 |
| 10 | UniProt Proteins API 에 `organism=9606` 으로 조회 | 36개 유전자 전부 "NOT FOUND", 오류는 0건 | 파라미터 이름이 틀리면 빈 결과가 성공처럼 돌아온다. 오류 0건이 성공의 증거가 아니다 | `taxid=9606` 으로 수정하고 isoform accession 제외. 36/36 해결 | 완료 |
| 11 | INCB 마약류 목록과 ChEMBL 대사표 이름 매칭 | 373개 중 3개만 일치 (0.8%) | 두 DB 가 애초에 다른 모집단을 담고 있었다. 정규화·동의어를 더 넣어도 해결되지 않는다 | 약물 패널을 WHO ATC class N 으로 교체하고, 실패한 매칭 시도와 그 비율을 한계로 기술 | 완료 |
| 12 | 조합 후보에 공유 CYP 근거축 적용 | 모든 쌍이 공백 — 5개 화합물 중 CYP assay 기록이 있는 건 PBO 하나뿐이었음 | 근거축을 설계할 때 그 축을 채울 데이터가 있는지 먼저 확인해야 한다 | PubChem BioAssay 를 수집해 5종 전부 실측 확보. Active 만 링크로 인정하고 Inactive 는 반대 증거로 따로 집계 | 완료 |
| 13 | 쌍별 공통 유전자 계산 (v2, v3) | v2 는 프랄레트린 쌍 4개만 담고 있어 프랄레트린 조합이 1위로 나옴. v3 는 10쌍으로 고쳤으나 **유전자 심볼로 조인** | 내보낸 범위가 곧 결론이 된다. 그리고 심볼 조인은 사람 ABCB1(5243)과 마우스 Abcb1b(18669)를 말없이 합친다 | `build_shared_nodes_v1.py` 에서 Entrez ID 조인 + 종을 칼럼으로 분리. CTD 14,234행 중 사람은 692행뿐이었음이 드러남 | 완료 |
| 14 | 조합 순위를 "공유 경로를 측정한 독립 assay 수"로 매김 | 피레스로이드+PBO 4쌍이 1~4위 | 그 수치는 PubChem **한 곳**에서만 나온다. 단일 DB 순위는 그 DB 의 커버리지와 구분할 수 없다 | 순위를 철회하고 `method_comparison_v1.csv` 의 해당 칼럼을 NA 로 둠. 세 방법 비교로 대체 | 완료 |
| 15 | 같은 질문을 세 방법(공통 유전자 수 / 자카드 / 경로 수준)으로 재계산 | 위치가 최대 5계단 바뀜. 세 방법 모두에서 상위 세 위치에 나타난 쌍은 2개뿐 | 답이 방법에 따라 바뀌면 단일 순위를 보고서 결론으로 쓸 수 없다 | `fig_08_method_comparison_v1.png` 으로 불안정성을 그림으로 제시하고, 결론을 "방법 의존적"으로 기술 | 완료 |
| 16 | Reactome 농축을 24개 유전자로 수행 | 유의 경로 49개 | Y염색체 유전자 7개를 빼면 5개로 떨어짐 — 농축의 대부분을 성별 모듈이 끌고 있었다 | 두 집합을 모두 보고하고, 교란 변수를 확인하지 않은 농축은 결론으로 쓰지 않는다는 규칙을 SKILL 에 명시 | 완료 |
| 17 | AOP-Wiki 에서 유전자 매핑 추출 | JSON 에 유전자 필드가 없어 본문 텍스트 매칭으로 시도 → 사실상 0건 | 텍스트 일치는 큐레이션된 주석이 아니다 | 유전자 축은 포기하고 stressor 축만 사용(화합물 8종 등재 확인). 텍스트 매칭 결과를 큐레이션 근거와 **같이 세지 않음** | 완료 |
| 18 | Reactome 유의 경로 174개를 근거 수로 사용 | 상하위 포함 관계가 섞여 있어 중복 (NGF-stimulated transcription ⊂ Nuclear Events ⊂ Signal Transduction) | 포함 관계인 경로 여러 개는 독립 근거가 아니다 | `reactome_pathway_hierarchy_v1.csv` 로 174개를 최상위 17개로 접어 방법 3 을 재계산. 경로 노드 153→35, 위치 변동 최대 6→5계단. 접기 전 값은 `m3_shared_pathways_nested` 로 남김 | 완료 |
| 19 | 근거축 5개로 쌍 점수화 | 축 간 PMID 중복을 확인하지 않음 | 같은 논문을 인용한 두 DB 는 독립 근거 두 건이 아니다 | 쌍별 공유 유전자의 단일 PMID 의존은 `shared_genes_resting_on_one_pmid` 로 집계함. 축 간 전면 PMID 교차검사는 미구현 | 예정 |
| 20 | Solar Pro4 로 보고서 생성 | 아직 실행하지 않음 | — | 사용자가 직접 실행 예정. 어색한 문장은 보고서가 아니라 SKILL 을 고쳐 재생성 | 예정 |
| 21 | 조합 근거로 "PBO 와 바이펜트린 둘 다 CYP3A4 에 Active 기록" 을 사용 | PubChem 의 Active 를 역할 구분 없이 합산했음. 실제로는 억제 assay 126건, 유전자 발현(유도) assay 88건, 수용체 작용 62건이 섞여 있었고, 같은 "Active" 가 서로 다른 주장이었음 | **공력 기전은 역할이 달라야 성립한다** — 한쪽은 억제제, 다른 쪽은 기질. 억제제 둘은 공력 관계가 아니다. 그리고 억제 screen 의 Inactive 는 "기질이 아니다"가 아니라 "억제하지 않는다"일 뿐이라, 배제 사유로 쓰면 PBO 공력 효과가 가장 잘 알려진 조합을 스스로 뺀다 | `classify_assay_roles_v1.py` 로 292건 전부를 종점별로 분류(미분류 1건은 그대로 표기). 역할로 다시 보니 PBO 는 CYP3A4 억제 Active 7/Inactive 0 (0.045–3 µM) 로 억제제, 퍼메트린은 억제 Active 0/Inactive 4 로 억제제 아님. 조합을 **퍼메트린 + PBO** 로 바꾸고, 바이펜트린을 뺀 이유를 "Inactive 라서"가 아니라 "억제 기록이 있어 PBO 와 역할이 겹쳐서"로 수정. 기질 여부는 어느 assay 도 재지 않았고 ChEMBL 대사표에도 5종이 없어 **문헌 근거뿐**임을 한계로 명시 | 완료 |
