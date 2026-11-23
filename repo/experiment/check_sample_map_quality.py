import csv
import random
import re
from collections import Counter
from datetime import date

import GEOparse


def structured_group(characteristics):
    # title 전체 검색이 아니라 characteristics의 key-value 항목만 확인합니다.
    fields = {}
    for item in characteristics:
        if ":" in item:
            key, value = item.split(":", 1)
            fields[key.strip().lower()] = value.strip()
    diagnosis = fields.get("diagnosis", "")
    group = fields.get("group", "")
    if diagnosis.lower() in {"mdd", "major depressive disorder"} or group.lower() in {"mdd", "major depressive disorder"}:
        return "MDD"
    if diagnosis.lower() in {"control", "healthy control", "healthy controls"} or group.lower() in {"control", "healthy control", "healthy controls"}:
        return "control"
    return "확인 못 함"


def main():
    gse = GEOparse.get_GEO("GSE251778", destdir="data", silent=True)
    by_gsm = gse.gsms
    with open("sample_map.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    structured = {}
    for row in rows:
        gsm = row["GSM"]
        if gsm in by_gsm:
            chars = by_gsm[gsm].metadata.get("characteristics_ch1", [])
            structured[gsm] = structured_group(chars)
        else:
            structured[gsm] = "확인 못 함"

    differences = []
    for row in rows:
        old = row["group(MDD/control)"]
        new = structured.get(row["GSM"], "확인 못 함")
        if old != new:
            differences.append((row["count_column_name"], row["GSM"], old, new))

    cross = Counter((structured.get(r["GSM"], "확인 못 함"), r["platform(GPL)"]) for r in rows)
    platforms = sorted({r["platform(GPL)"] for r in rows})
    groups = ["MDD", "control", "확인 못 함"]

    with open("group_platform_crosstab.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group"] + platforms)
        for group in groups:
            w.writerow([group] + [cross[(group, p)] for p in platforms])

    with open("structured_group_comparison.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["count_column_name", "GSM", "old_group", "structured_characteristics_group", "different"])
        for r in rows:
            new = structured.get(r["GSM"], "확인 못 함")
            w.writerow([r["count_column_name"], r["GSM"], r["group(MDD/control)"], new, r["group(MDD/control)"] != new])

    rng = random.Random(20261028)
    sample10 = rng.sample(rows, 10)
    with open("sample_map_random10.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["count_column_name", "GSM", "title", "group", "platform"])
        for r in sample10:
            w.writerow([r["count_column_name"], r["GSM"], r["title"], structured.get(r["GSM"], "확인 못 함"), r["platform(GPL)"]])

    with open("sample_map_quality_report.md", "w", encoding="utf-8") as f:
        f.write(f"# sample_map.csv 품질 확인\n\n접근일: {date.today().isoformat()}\n\n")
        f.write("## 1. Group × platform 교차표\n\n")
        f.write("자세한 표: `group_platform_crosstab.csv`\n\n")
        f.write("## 2. 구조화된 characteristics 기반 그룹 재계산\n\n")
        f.write("- 사용 필드: GEO `characteristics_ch1`의 key-value 항목 중 `diagnosis`, `group`\n")
        f.write("- title 전체 문자열 검색은 구조화 그룹 재계산에 사용하지 않음\n")
        f.write(f"- 샘플 단위 기존 group과 다른 개수: {len(differences)}\n")
        f.write("- 상세 비교: `structured_group_comparison.csv`\n\n")
        f.write("## 3. count 열 이름 숫자 연결 규칙\n\n")
        f.write("- 코드에서 각 GEO title의 샘플 번호를 추출하여 `숫자_rna`와 연결함\n")
        f.write("- 169개 전체가 고유하게 매칭되었는지는 기존 매핑 결과에서 확인됨\n")
        f.write("- 그러나 GEO 기록 또는 supplementary 안내에서 `111_rna` 같은 count 열 이름이 GSM title 숫자에서 만들어졌다는 명시적 규칙은 확인 못 함\n")
        f.write("- 따라서 숫자 연결은 데이터 전체에서 성립한 매핑 결과이지, GEO가 명시한 명명 규칙으로 주장하지 않음\n\n")
        f.write("## 4. 무작위 10개 샘플\n\n")
        f.write("- 난수 seed: 20261028\n")
        f.write("- 표 파일: `sample_map_random10.csv`\n\n")
        f.write("## 출처 및 코드\n\n")
        f.write("- GEO Series: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778\n")
        f.write("- GEOparse 호출: `GEOparse.get_GEO(\"GSE251778\", destdir=\"data\")`\n")
        f.write("- 코드: `check_sample_map_quality.py`\n")

    with open("sample_map_quality_console.txt", "w", encoding="utf-8") as f:
        f.write(f"cross-tab: {dict(cross)}\n")
        f.write(f"structured group differences: {len(differences)}\n")
        f.write("numeric naming-rule explicit GEO evidence: 근거 확인 못 함\n")

    print("cross-tab:", dict(cross))
    print("structured group differences:", len(differences))
    print("numeric naming-rule explicit GEO evidence: 근거 확인 못 함")


if __name__ == "__main__":
    main()
