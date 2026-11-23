"""감사 기준선(baseline) CSV 재생성.

최초 감사 실행 결과를 그대로 기록한 파일이다. W4-2 "A real revision story" 의
'BEFORE' 측정에 해당하며, 임의로 편집하지 않는다.
"""
import csv
import sys
from pathlib import Path

ROWS = [
    ("IDENTITY", "유전자 심볼이 아니라 UniProt accession 으로 단백질 신원 표현", "FAIL", "critical"),
    ("GENE_PROTEIN_SPLIT", "유전자 노드와 단백질 노드를 합치지 않음", "FAIL", "critical"),
    ("CTD_EXPRESSION", "CTD affects-expression 를 binds-protein 언어로 바꾸지 않음", "NA", "critical"),
    ("RETRIEVAL_STATUS", "0 / ID? / WAIT / * / R / P 를 구분 (부재와 미해결은 다름)", "FAIL", "critical"),
    ("DEDUP_ID", "중복 ChEMBL ID 를 합산하지 않음", "FAIL", "critical"),
    ("NULL_MODEL", "시너지에 선언된 무작용(null) 모델이 있음", "FAIL", "critical"),
    ("MATCHED_PAIRS", "경로 공유만으로 시너지를 판정하지 않음", "PASS", "critical"),
    ("DASHED_GAP", "미확인 단계는 점선으로 표시", "FAIL", "major"),
    ("EDGE_PROVENANCE", "엣지에 source/species/dose/time/status 보존", "FAIL", "major"),
    ("PATHWAY_IS_NOT_EDGE", "경로 소속과 직접 상호작용을 구분", "PASS", "major"),
    ("LAYERS", "측정 층(단백질/인산화/전사)을 구분 유지", "PASS", "major"),
    ("AOP_CLAIM", "AOP 경로는 가설 수준으로 표기", "FAIL", "major"),
    ("ROLE_ROW_LEVEL", "역할은 행/케이스 단위 속성", "FAIL", "major"),
    ("REQUEST_STATUS", "요청 상태/실패를 기록한 뒤에 0 으로 표기", "FAIL", "major"),
    ("STATUS_GLOSS", "상태 의미를 셀에 병기 (0 과 비활성은 다름)", "FAIL", "minor"),
]


def main() -> int:
    out = Path(__file__).parent / "aop_pipeline" / "audit_baseline.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(["rule_id", "requirement", "status", "severity"])
        w.writerows(ROWS)
    print(f"written: {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
