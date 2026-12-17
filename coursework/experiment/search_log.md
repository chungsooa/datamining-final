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

2026-11-09 | repo 중간 저장본 확정 (build\_repo\_v6.py 직접 실행) | 223 복사, 경로 집합 223=223, 읽기 오류 0, 분류 누락 0, 로그 SHA 일치, 65 MB. 실행 뒤 Codex가 스크립트를 고쳐 자기복사본 해시가 어긋난 1회 실패 → 직접 재실행으로 통과(규칙: 자기 자신을 복사하는 스크립트는 실행 뒤 수정 금지)

2026-11-09 | UniProt + Reactome API v1 (24개 유전자, query\_uniprot\_reactome\_v1.py) | UniProt 24/24 성공. Reactome FDR<0.05 경로 49개: NGF-stimulated transcription(5개 유전자, IEG 묶음과 동일 증거), Potassium transport channels(KCNJ1), Cation-coupled Chloride cotransporters(SLC12A5), Axon guidance, Nervous system development. 번역·리보솜 경로 다수는 Y연관 유전자(RPS4Y1, EIF1AY 등) 포함 때문이라 성별 교란 가능성 → 17개(non-Y)로 재조회 예정. 경로 0개 유전자 8개 중 Reactome 404는 '경로 없음'(오류 아님)

2026-11-11 | KEGG 유전자 항목 확인 (kegg\_gene\_entry\_pathways\_v1.csv, 4개 시드 유전자) | FOSB: Cocaine·Amphetamine addiction, Alcoholism, IL-17, Osteoclast differentiation / SLC12A5: GABAergic synapse / NR4A2: Aldosterone·PTH 경로 / SCN3B: Cadherin signaling(원본과 대조 필요). 약물 중독·GABA 경로는 마약류·정신과 약 연결 후보(경로 소속은 기전 증명 아님, 혈액 발현과 뇌 약물 반응은 다름)

2026-11-11 | Reactome v2 실패 (query\_reactome\_v2.py) | ① AnalysisService 응답의 identifiersNotFound가 목록이 아니라 숫자인데 join 사용 → TypeError ② 오류 출력 중 Windows 콘솔(cp949)이 '—'를 못 찍어 UnicodeEncodeError ③ 요약 작성 전에 CSV가 먼저 저장돼 부분 결과가 남음. 부분 결과는 failed\_attempts\\reactome\_v2에 보관, v3에서 수정

2026-11-11 | KEGG 지도 확인 (map05030 Cocaine addiction, map04727 GABAergic synapse) | 분류 Human Diseases; Substance dependence / Organismal Systems; Nervous system. 일반 지도 페이지만 캡처(유전자 강조는 hsa05030+2354, hsa04727+57468로 재캡처 예정). 문헌 후보: PMID 15582154, 14566342 (ΔFosB, 뇌 측좌핵 만성 노출 기준), PMID 12888801 (GABAergic dysfunction in mood disorders). 혈액 발현과 뇌 약물 반응은 달라 연결 후보로만 사용

2026-11-11 | STRING 채널 열 확인 (string\_network\_full\_v1.tsv, string\_seed\_NR4A2\_v1.tsv) | 채널 열 있음(nscore\~tscore). ZFY–RPS4Y1 0.956은 공발현 0.824+텍스트 0.765(Y 모듈=성별 공발현). 수업 증거 한 줄 요건 충족

2026-11-11 | iLINCS 웹 haloperidol 검색 | Found 0 LINCS datasets / 11 NON LINCS datasets / 29 signatures / 1 compounds / 5 genes (슬라이드 11/06 캡처와 화면 구성 다름). 서명 상세는 펼쳐서 확인 예정

2026-11-11 | Reactome v3 성공 (release 98, 17개 non-Y 유전자, query\_reactome\_v3.py) | FDR<0.05 경로 5개(NGF-stimulated transcription, Nuclear Events, NTRK1, NTRKs, RTK signaling): 포함 관계인 경로에 같은 5개 유전자가 들어가 독립 증거 아님(IEG/NGF 묶음). 24개 때 유의했던 49개 중 44개는 Y연관 유전자를 빼자 사라짐(번역·리보솜 등, 성별 교란). 신경 흥분성 경로(Potassium channels FDR 0.069, Cl cotransporters 0.147)는 17개에서 비유의. identifiersNotFound=4(이름 미확인). 화합물 7개 전부 no\_entry(404, 2026-11-11). found\_symbols는 비어 있어 확인 필요(토큰 이중 인코딩 의심)

2026-11-11 | Reactome v3 첫 시도 | 응답에서 token이 최상위가 아니라 summary.token 에 있어 중단 → 코드 보완 후 재실행. 규칙: 응답 구조를 확인하고 키 위치를 가정하지 않는다

2026-11-11 | KEGG 지도 확인 (hsa05030+2354, hsa04727+57468) | FOSB→Cocaine addiction 지도의 "Adaptation to long-term cocaine exposure"에서 ΔFosB 상자 빨간색(KEGG는 변이체 이름으로 표기, 우리 데이터는 변이체 구분 못 함). SLC12A5→GABAergic synapse 지도에서 KCC2 상자 빨간색(Cl-/K+ 수송, hyperpolarization 쪽). 경로 소속 ≠ 기전, 뇌 조직 설명 ≠ 혈액 발현

2026-11-11 | ID 크로스워크 v1 (build\_id\_crosswalk\_v1.py) | 24개 유전자 Entrez/KEGG/UniProt/STRING ID 연결, 누락·충돌 0. KEGG 항목의 Other DBs(FOSB, SLC12A5)와 수동 대조 일치. kegg\_gene\_id는 Entrez 숫자와 동일(hsa:+Entrez)

2026-11-11 | Reactome Y-confound dumbbell 그림 v1 (plot\_reactome\_ycontrol\_v1.py) | 49개(both\_sig 5, only\_24 44) 정상 생성. 점검: 범례가 하단 점 가림, FDR 라벨 겹침, 긴 경로명 겹침, 반복 문구 → v2에서 수정. 관찰: both\_sig 5개는 17개에서 더 유의, FDR은 입력 크기 영향이므로 '유의하지 않음 ≠ 효과 없음'

2026-11-11 | ID 크로스워크/KEGG 지도 (위 항목)

2026-11-11 | Reactome Y-confound dumbbell 그림 v2 (plot\_reactome\_ycontrol\_v2.py) | v1 문제(범례가 점 가림, 라벨 겹침, 반복 문구) 수정. 남은 점검: 제목 길이, 회색 점 범례 부재. 관찰: both\_sig 5개 중 4개는 17개에서 더 유의, Receptor Tyrosine Kinases는 거의 동일(0.012→0.017). v1은 failed\_attempts\\figures\_v5로 이동 예정

2026-11-16 | W12-1 TCGA/GDC/cBioPortal 수업 (선택 내용, 기말 필수 아님) | 슬라이드(24장)와 학생 안내 HTML 2개 확인. 핵심: 한 코호트·한 유전자·한 그림, 메모는 관찰/한계/다음 질문. CYP3A4 예시는 우리 프로젝트(PBO·CYP 대사 개인차 가설)와 닿을 수 있으나 간암 조직 데이터라 해석 범위 제한. 직접 확인 예정: cBioPortal CYP3A4 OncoPrint/mRNA-CNA 캡처 (study ID, 날짜, 분모 기록)

2026-11-16 | GDC TCGA-LIHC 임상·생체시료 TSV 10개 확인 (다운로드 2026-11-16) | 모든 파일 case 377명(행 수는 파일마다 다름). exposure.tsv는 헤더만 있고 0행. GDC(남255/여122, 생존245/사망132)와 cBioPortal(372명, 남251/여121, 생존241/사망131)은 숫자가 달라 둘 다 기록(원인 미확인, 어느 쪽이 틀렸다고 단정하지 않음)