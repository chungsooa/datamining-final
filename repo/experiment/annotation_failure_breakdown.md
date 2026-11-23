# Annotation failure breakdown

접근일: 2026-10-28

1. `annotation_failure_log.txt` 존재 여부: 없음
- 파일 오류 내용: 기록 없음

2. 실패 원인 분류

- 요청 오류: 확인 못 함 (로그 파일이 없어 요청 오류가 있었는지 별도로 확인할 수 없음)
- MyGene.info에서 해당 ID를 찾지 못함으로 기록된 행: 34233
- 이 수치는 `gene_annotation.csv`의 `annotation_match=no`와 요청 오류 로그 부재를 기준으로 기록한 것이며, 로그가 없으므로 요청 오류와 미조회 원인의 완전한 분리는 확인 못 함.

3. 선별 유전자 중 annotation 실패

- `~group` 선별 59개 중 실패: 37
- `~platform+group` 선별 53개 중 실패: 30
- 공통 35개 중 실패: 20

4. 선별 실패 ID Ensembl REST 재조회: 47개 시도, 성공 47개
- 갱신된 출처는 `gene_annotation.csv`의 `annotation_source` 열에 기록함.

5. 공통 35개 표: `common_35_annotated.csv`
