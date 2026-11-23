# GEO 정신질환 연구 비교 정리

접근일: 2026-10-28  
기준: 각 GEO Series 기록에 명시된 내용만 사용

## 1. 한눈에 보는 결론

| 항목 | GSE208338 | GSE251778 |
|---|---|---|
| 정신질환 | Schizophrenia, bipolar disorder, major depressive disorder | Major depressive disorder |
| 조직/검체 | 사후 인간 dorsolateral prefrontal cortex, Brodmann area 9 | 인간 peripheral blood / WholeBlood |
| 분석법 | Expression profiling by array | Expression profiling by high-throughput sequencing |
| 플랫폼 | Affymetrix Human Exon 1.0 ST v2, GPL5188 | Illumina HiSeq 4000, GPL20301; Illumina NovaSeq 6000, GPL24676 |
| 전체 샘플 수 | 169 | 169 |

## 2. 그룹별 샘플 수

### GSE208338

| 그룹 | GEO 기록의 샘플 수 |
|---|---:|
| Schizophrenia (SCZ) | 68 |
| Bipolar disorder (BD) | 15 |
| Major depressive disorder (MDD) | 24 |
| Matched controls | 62 |
| 합계 | 169 |

### GSE251778

| 그룹 | GEO 기록의 샘플 수 |
|---|---:|
| MDD | 80 |
| Healthy controls | 89 |
| 합계 | 169 |

## 3. 연구 간 차이

| 비교 항목 | 해석 가능한 차이 |
|---|---|
| 조직 | GSE208338은 뇌 피질 조직, GSE251778은 말초혈액 |
| 질환 구성 | GSE208338은 SCZ·BD·MDD를 모두 포함, GSE251778은 MDD만 포함 |
| assay | GSE208338은 exon array, GSE251778은 RNA-seq |
| 직접 통합 가능성 | 조직과 assay가 다르므로 발현값을 직접 합쳐 비교할 수 없음 |

## 4. GEO 기록의 파일 목록

### GSE208338

| 파일/다운로드 | GEO 기록 내용 |
|---|---|
| `GSE208338_RAW.tar` | 3.5 Gb, TAR of CEL |
| Processed data | Sample table에 포함 |
| Family downloads | SOFT, MINiML, Series Matrix 제공 |

### GSE251778

| 파일/다운로드 | GEO 기록 내용 |
|---|---|
| `GSE251778_Mokhtari_rna_counts.csv.gz` | 6.4 Mb, CSV |
| Raw reads | SRA에서 제공 |
| Family downloads | SOFT, MINiML, Series Matrix 제공 |

## 5. 다운로드한 supplementary 파일 검증

검증 대상: `GSE251778_Mokhtari_rna_counts.csv.gz`  
공식 URL: https://ftp.ncbi.nlm.nih.gov/geo/series/GSE251nnn/GSE251778/suppl/GSE251778_Mokhtari_rna_counts.csv.gz

| 검증 항목 | 결과 |
|---|---|
| 파일 크기 | 6,687,473 bytes |
| gzip 형식 | 정상 — gzip magic bytes 확인 |
| CSV 형식 | 정상 — gzip 해제 후 CSV 파싱 성공 |
| 열 구조 | 첫 번째 열은 행 번호, 두 번째 열은 `gene_ID`, 이후 샘플별 RNA count 열 |
| 유전자 ID | `gene_ID`에 `ENSG...` 형식의 Ensembl human gene ID 사용 |
| 앞 5행 | 원문은 `supplementary_validation.txt`에 기록 |

## 6. 반드시 구분할 점

- GSE208338과 GSE251778은 모두 정신질환 관련 GEO 연구이다.
- 하지만 뇌 조직과 말초혈액은 서로 다른 검체이다.
- Exon array와 RNA-seq도 서로 다른 assay이다.
- 따라서 두 연구의 원시 발현값을 직접 합쳐 질환 차이를 계산하지 않았다.
- 이 문서는 GEO 기록의 메타데이터 비교이며, 두 연구의 생물학적 결과가 동일하다는 의미가 아니다.

## 출처

- GSE208338: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE208338
- GSE251778: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778
- GEO 다운로드 안내: https://www.ncbi.nlm.nih.gov/geo/info/download.html
- 검색·코드·실패 기록: `geo_search_log.md`
