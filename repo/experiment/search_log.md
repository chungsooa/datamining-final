\# search\_log



2026-11-09 | CTD 파일 확인 | decamethrin = CAS 52820-00-5 (CTD 기록)

2026-11-09 | OEHHA 확인 | deltamethrin = 52918-63-5만 표기, 52820-00-5 언급 없음

2026-11-09 | PubChem 52820-00-5 | CID 2982, 입체 미지정, InChIKey OWZREIFADZCYQD-UHFFFAOYSA-N

2026-11-09 | PubChem 52918-63-5 | CID 40585 (deltamethrin; Decamethrin 동의어), InChIKey OWZREIFADZCYQD-NSHGMRRFSA-N

2026-11-09 | CTD 웹 decamethrin | MeSH C017180, equivalent terms에 deltamethrin, CID:40585, curated synonym 52918-63-5

2026-11-09 | 최종 | KEGG+PubChem+CTD 일치 → deltamethrin 병합 (canonical 52918-63-5, alt 52820-00-5)

2026-11-09 | KEGG 파싱 v1 실패 → v2 PASS | 여러 줄 DBLINKS 처리 오류, 원본 파일로 재파싱해 CAS 5개 검증. STRING v12.5 확인

2026-11-09 | 유전자 증거표 v1 → v2 | STRING TSV를 쉼표로 읽어 이웃 수 전부 0 → 구분자 수정 + 자체 검증(degree 합=2×연결선) 추가. 결과: STRING은 Y모듈(성별)+IEG모듈(FOSB-FOSL1-EGR3-NR4A2)뿐

2026-11-09 | STRING v12.5 / KEGG REST 조회 (query\_string\_kegg\_v1.py) | 24개 유전자 STRING 연결 25개(점수 0.700 이상), physical 1개(FOSB-FOSL1), KEGG 유전자 경로 44행. 피레스로이드 5종 KEGG 화합물에는 PATHWAY 항목 없음

2026-11-09 | 유전자 증거표 v2 결과 | CTD 피레스로이드 연결 13/24 유전자 (permethrin: FOSB, NR4A2, SEMA6B / bifenthrin: NR4A2 / prallethrin: 0). both 8개 중 6개 연결, PMID 1건짜리가 대부분. DDX3Y는 Y염색체 유전자라 성별 교란

2026-11-09 | 그림 D/E/F v1 → v2 | 제목·범례·캡션 겹침, KEGG 라벨 접미사, F 연결선 검증이 항상 참인 비교였음 → 레이아웃 수정, 진짜 검증, 시드 이웃 목록을 파일에서 계산

2026-11-09 | 그림 v2 → v3 | 라벨이 노드에서 떨어지거나 옆 패널로 넘어감, E 범례·캡션 잘림 → 점 단위 오프셋 + 글자 겹침 자동 검사 추가

2026-11-09 | 그림 v3 확인 | D·F 라벨 OK. E는 캡션에 Bold라고 썼는데 굵은 글씨 없음, F 패널이 작음 → v4에서 수정 예정

2026-11-09 | 시드 네트워크 해석 | NR1I2 이웃에 CYP3A4/2B6/2C9/ABCB1 있음(24개 GEO 유전자는 없음). SCN3B 이웃은 SCN 채널 계열뿐. NR4A2 이웃에 TH/SLC6A3/PITX3 등 도파민 뉴런 유전자. FOSB 이웃은 AP-1 계열

2026-11-09 | 그림 v5 PASS + 재현성 확인 | D를 데이터에서 코드로 복원. SHA-256 비교: D v3=v5, E v4=v5, F v4=v5 해시 동일 (같은 입력·코드로 바이트까지 같은 그림 재생성). 최종 그림 = D/E/F v5

2026-11-09 | Enrichr 웹(17 non-Y genes) | 상위: ClinVar=EPILEPSY·Bartter·Movement disorder, GWAS Catalog=citalopram/escitalopram 반응, PhenGenI=Citalopram, TG GATES=haloperidol, ARCHS4 IDG=CACNA2D3/CACNB3(이온채널), LINCS Chem Pert=피레스로이드·정신과약 없음. 조정 p는 화면에 없어 API로 재조회 예정 → (순위만, 유의성 아님: API v2에서 비유의로 확인)

2026-11-09 | Enrichr API v1 실패 | datasetStatistics 응답에서 키워드에 맞는 라이브러리를 못 찾음(ValueError: No matching Enrichr libraries found). 원본 응답 구조 확인 후 v2 예정

2026-11-09 | Enrichr v1 실패 원인 확인 | datasetStatistics 응답은 {"statistics":\[{"libraryName":...}]} 구조인데 목록을 최상위로 읽음 → v2에서 statistics 키 + libraryName 으로 수정, 연도 규칙으로 라이브러리 선택

2026-11-09 | Enrichr API v2 성공 (17 non-Y genes, 22개 라이브러리) | 유의(adj p<0.05): ClinVar 2019/2025(SCN3B-Brugada, NR4A2-Parkinson, SLC12A5·SEMA6B-Epilepsy, KCNJ1-Bartter, SLC12A5-Movement disorder), Reactome(IEG 4개: FOSL1·EGR3·ID1·FOSB, NGF/NTRK), ARCHS4 IDG(이온채널 공발현), LINCS Chem Pert 622개(전부 IEG 중심, 비특이). 비유의: DisGeNET, GWAS Catalog, PhenGenI, TG-GATEs, DrugMatrix, KEGG 전체. 웹 화면의 citalopram/haloperidol 상위 항목은 유의하지 않았음(정정)

2026-11-09 | Enrichr 타깃 검색 v1 (LINCS/DrugMatrix/TG-GATEs, 화합물 키워드 35개) | 피레스로이드 6종 전부 0건 = coverage gap(PBO만 LINCS에 1건, adj p 0.052 비유의). 유의: Fluoxetine Down(0.0015), Escitalopram Down(0.010), 둘 다 IEG 중심. LINCS 유의 622개 중 FOSB 69%, NR4A2 57%, EGR3 57% → 비특이. DrugMatrix/TG-GATEs 유의 0개

2026-11-09 | repo 폴더 생성 v1 실패 (build\_repo\_v1.py) | MANIFEST 경로에 repo/ 접두사가 붙어 검증 비교가 어긋남(개수는 132=132로 일치, 오류 메시지가 오해를 부름). 부분 생성 repo는 failed\_attempts\\repo\_build\_v1에 보관, v2에서 경로 형식 수정

2026-11-09 | repo 생성 v2 실패 (build\_repo\_v2.py) | 분류 전에 모든 파일을 SHA-256으로 읽다가 PowerPoint 잠금 파일(\~$\*.pptx)에서 PermissionError. 제외 대상은 읽지 않도록 순서 변경. 부분 repo는 failed\_attempts\\repo\_build\_v1에 보관

2026-11-09 | repo 생성 v2 두 번째 실패 (build\_repo\_v3.py) | failed\_attempts 전체를 복사하는 규칙이 방금 보관한 실패 repo 잔해(failed\_attempts\\repo\_build\_v1\\repo\_partial\*)까지 복사하려다 older\_versions 와 이름 충돌. repo 생성 실패 잔해는 복사 대상에서 제외

2026-11-09 | GitHub용 repo 폴더 생성 PASS (build\_repo\_v5.py) | 복사 218개(data 43, experiment 175, 그중 failed\_attempts 69), 경로 집합 218=218, SHA-256 일치, 읽기 오류 0, 분류 누락 0, 65 MB. 실패 3회(경로 접두사 검증 버그 / 분류 전 해시 계산으로 잠금 파일 PermissionError / failed\_attempts 복사 규칙이 실패 잔해를 다시 복사). CTD 원본은 URL+SHA-256만 MANIFEST에 기록

2026-11-09 | GitHub용 repo 폴더 생성 v5 PASS (build\_repo\_v5.py) | 복사 218개, 경로 집합 218=218, SHA-256 일치, 읽기 오류 0, 분류 누락 0. 실패 3회(경로 접두사 검증 버그 / 분류 전 해시 계산으로 잠금 파일 PermissionError / failed\_attempts 복사 규칙이 실패 잔해를 다시 복사). CTD 원본은 URL+SHA-256만 MANIFEST에 기록

2026-11-09 | repo 점검 | 메인 폴더 search\_log.md는 10월 7일 구버전(35줄), 진짜 로그는 experiment\\search\_log.md(52줄)였음. data\\GSE251778\_family.soft.gz, geo\_sample\_map\_output\\도 누락 → v6에서 반영

