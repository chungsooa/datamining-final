# SKILL — 이 폴더의 안내

보고서를 쓰는 모델이 읽어야 할 지시서는 이 파일이 아니라
**`skill/evidence-report/SKILL.md`** 입니다.

이 파일은 폴더 안내만 합니다.

| 파일 | 역할 |
|---|---|
| `evidence-report/SKILL.md` | **보고서 작성 지시서. 이것을 읽으세요.** |
| `report_facts.md` | 보고서가 쓸 수 있는 유일한 수치 출처. 데이터에서 자동 생성 |
| `report_facts.json` | 같은 내용의 기계 판독용 |
| `data_dictionary.md` | `data/`·`experiment/` 의 각 파일이 무엇을 담는지 |
| `outline.md` | 절 구성과 분량 예산 (지시서 §6 의 근거) |
| `style.md` | 문체 규칙 상세 (지시서 §6 의 근거) |
| `prompt.md` | Solar Pro4 에 넣는 방법 — API / 수동 붙여넣기 |
| `run_solar.py` | API 로 호출하는 스크립트 |
| `build_report_facts.py` | `report_facts.md` 생성 |
| `build_data_dictionary.py` | `data_dictionary.md` 생성 |

`report_facts.md`, `data_dictionary.md` 는 **손으로 고치지 않습니다.** 생성
스크립트를 고치고 다시 돌립니다.
