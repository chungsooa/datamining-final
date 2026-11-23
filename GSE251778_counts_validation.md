# GSE251778 count 파일 검증

접근 날짜: 2026-10-28

## 1. SHA-256

- 파일: `GSE251778_Mokhtari_rna_counts.csv.gz`
- SHA-256: `c78ac40912c8077400c238f95ca3e1d53dbf12912b5d0b02b90fbf2fcdc967f7`
- 다운로드 URL: https://ftp.ncbi.nlm.nih.gov/geo/series/GSE251nnn/GSE251778/suppl/GSE251778_Mokhtari_rna_counts.csv.gz

## 2. 샘플 열

- 전체 열 수: 171
- 제외한 열: 첫 번째 행 번호 열, 두 번째 `gene_ID` 열
- 샘플 열 개수: 169
- 앞 5개 샘플 열 이름: 111_rna, 113_rna, 114_rna, 117_rna, 118_rna

## 3. 그룹 연결

- count 파일의 샘플 열 이름에는 `MDD` 또는 `control` 문자열이 없습니다.
- 따라서 count 파일만으로 샘플 그룹을 판정할 수 없습니다.
- 그룹은 GEO의 개별 GSM sample record에 있는 title/characteristics에서 가져와야 합니다.
- GEO Series 기록에는 이 연구가 MDD 80명과 healthy control 89명으로 구성된다고 기재되어 있지만, 이 파일의 열 이름과 GSM을 연결한 매핑표는 파일 안에 없습니다.
- 샘플 열 이름만으로 그룹을 추정하지 않았습니다.

## 4. 샘플별 플랫폼

- GEO Series 기록에는 GPL20301 (Illumina HiSeq 4000)과 GPL24676 (Illumina NovaSeq 6000)이 기재되어 있습니다.
- count 파일의 열에는 샘플별 플랫폼 정보가 없습니다.
- 각 샘플의 HiSeq/NovaSeq 매핑은 개별 GSM 기록을 모두 확인해야 하며, 이번 파일 검증에서는 확인 못 함으로 기록합니다.

## 출처

- GEO Series: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778
- Supplementary file: https://ftp.ncbi.nlm.nih.gov/geo/series/GSE251nnn/GSE251778/suppl/GSE251778_Mokhtari_rna_counts.csv.gz
- 사용 코드: `validate_GSE251778_counts.py`
