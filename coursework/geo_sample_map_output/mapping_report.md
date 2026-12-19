# GSE251778 GEO sample metadata mapping

접근일: 2026-10-28

## 사용 방식

- `GEOparse.get_GEO("GSE251778", destdir="data")`
- SOFT family record에서 각 GSM의 `title`, `characteristics_ch1`, `platform_id`를 읽음

## 매칭 결과

- count 파일 샘플 열: 169
- 고유하게 매칭된 열: 169
- 매칭 실패 열: 0
- 매칭 실패 열은 삭제하지 않고 `sample_map.csv`에 그대로 남김

## 그룹 수

- 코드로 계산한 MDD: 80
- 코드로 계산한 control: 89
- 확인 못 함: 0
- GEO Series 기록의 비교 기준: MDD 80, control 89
- 80/89와 일치 여부: 예

## 열 이름 자체의 그룹 문자열 검사

- `MDD` 문자열을 포함한 count 열: 0
- `control` 문자열을 포함한 count 열: 0
- 이 검사는 169개 전체 열에 대해 코드로 수행함

## 플랫폼 주의사항

- 플랫폼은 GEO GSM metadata의 `platform_id`에서 가져옴
- count 파일의 열 이름만으로 플랫폼을 추정하지 않음
- GSM metadata에 없는 값은 `확인 못 함`으로 기록함
