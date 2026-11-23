# KEGG compound metadata parsing v2

입력 파일 5개를 읽었다.

파싱 규칙: NAME부터 다음 대문자 항목 전까지 모든 줄을 이름으로 수집하고, DBLINKS부터 다음 대문자 항목 전까지 들여쓰기 줄을 수집했다. 수집한 DBLINKS에서 CAS:, PubChem:, ChEBI: 값을 추출했다.

| compound_id | kegg_names | cas_kegg | cas_expected | cas_match |
|---|---|---|---|---|
| C18510 | Prallethrin | 23031-36-9 | 23031-36-9 | yes |
| C14388 | Permethrin | 52645-53-1 | 52645-53-1 | yes |
| C18880 | Piperonyl butoxide | 51-03-6 | 51-03-6 | yes |
| C10985 | Deltamethrin; Decamethrin | 52918-63-5 | 52918-63-5 | yes |
| C10980 | Bifenthrin | 82657-04-3 | 82657-04-3 | yes |

불일치 목록: 없음
이전 v1 로그가 틀린 원인은 여러 줄 DBLINKS 처리 오류였다.
