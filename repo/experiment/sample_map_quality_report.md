# sample_map.csv 품질 확인

접근일: 2026-10-28

## 1. Group × platform 교차표

자세한 표: `group_platform_crosstab.csv`

## 2. 구조화된 characteristics 기반 그룹 재계산

- 사용 필드: GEO `characteristics_ch1`의 key-value 항목 중 `diagnosis`, `group`
- title 전체 문자열 검색은 구조화 그룹 재계산에 사용하지 않음
- 샘플 단위 기존 group과 다른 개수: 0
- 상세 비교: `structured_group_comparison.csv`

## 3. count 열 이름 숫자 연결 규칙

- 코드에서 각 GEO title의 샘플 번호를 추출하여 `숫자_rna`와 연결함
- 169개 전체가 고유하게 매칭되었는지는 기존 매핑 결과에서 확인됨
- 그러나 GEO 기록 또는 supplementary 안내에서 `111_rna` 같은 count 열 이름이 GSM title 숫자에서 만들어졌다는 명시적 규칙은 확인 못 함
- 따라서 숫자 연결은 데이터 전체에서 성립한 매핑 결과이지, GEO가 명시한 명명 규칙으로 주장하지 않음

## 4. 무작위 10개 샘플

- 난수 seed: 20261028
- 표 파일: `sample_map_random10.csv`

## 출처 및 코드

- GEO Series: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778
- GEOparse 호출: `GEOparse.get_GEO("GSE251778", destdir="data")`
- 코드: `check_sample_map_quality.py`
