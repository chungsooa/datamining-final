import csv
import json
import os
import re
from collections import Counter
from datetime import date

import GEOparse


def parse_group(title, characteristics):
    text = " ".join([title] + characteristics).lower()
    if re.search(r"\bmdd\b|major depressive", text):
        return "MDD"
    if re.search(r"\bcontrol\b|healthy", text):
        return "control"
    return "확인 못 함"


def parse_platform(gsm):
    platforms = gsm.metadata.get("platform_id", [])
    if isinstance(platforms, str):
        return platforms
    return ";".join(platforms) if platforms else "확인 못 함"


def main():
    os.makedirs("data", exist_ok=True)
    os.makedirs("geo_sample_map_output", exist_ok=True)
    log = []
    accession = "GSE251778"
    try:
        gse = GEOparse.get_GEO(accession, destdir="data", silent=True)
        log.append("GEOparse.get_GEO 성공")
        log.append("사용 방식: GEOparse SOFT family record")
    except Exception as exc:
        log.append("GEOparse.get_GEO 실패")
        log.append("실패 내용: " + repr(exc))
        log.append("대체 메타데이터 다운로드를 추측하여 수행하지 않음")
        with open("geo_sample_map_output/metadata_download_log.txt", "w", encoding="utf-8") as out:
            out.write("\n".join(log) + "\n")
        raise

    # count 파일의 열 이름을 읽습니다. 첫 열은 행 번호, 둘째 열은 gene_ID입니다.
    with gzip_open_text("GSE251778_Mokhtari_rna_counts.csv.gz") as handle:
        reader = csv.reader(handle)
        header = next(reader)
    count_columns = header[2:]

    rows = []
    for gsm_id, gsm in gse.gsms.items():
        title = " ".join(gsm.metadata.get("title", []))
        characteristics = gsm.metadata.get("characteristics_ch1", [])
        rows.append({
            "GSM": gsm_id,
            "title": title,
            "group": parse_group(title, characteristics),
            "platform": parse_platform(gsm),
            "characteristics": " | ".join(characteristics),
        })

    # count 열 이름은 111_rna처럼 GEO title의 환자/샘플 번호를 사용합니다.
    by_name = {}
    for item in rows:
        title = item["title"]
        number = re.search(r"(?:-|\b)(\d{2,4})(?:\b|$)", title)
        if number:
            key = number.group(1) + "_rna"
            by_name.setdefault(key, []).append(item)

    matched = 0
    output_rows = []
    for count_name in count_columns:
        candidates = by_name.get(count_name, [])
        if len(candidates) == 1:
            item = candidates[0]
            matched += 1
            output_rows.append([count_name, item["GSM"], item["title"], item["group"], item["platform"], item["characteristics"]])
        else:
            output_rows.append([count_name, "매칭 실패", "매칭 실패", "확인 못 함", "확인 못 함", "매칭 실패: 고유한 GSM title 번호 연결 없음"])

    with open("sample_map.csv", "w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["count_column_name", "GSM", "title", "group(MDD/control)", "platform(GPL)", "원문 characteristics"])
        writer.writerows(output_rows)

    groups = Counter(row[3] for row in output_rows)
    failures = sum(row[1] == "매칭 실패" for row in output_rows)
    labels_in_columns = {"MDD": sum("mdd" in x.lower() for x in count_columns), "control": sum("control" in x.lower() for x in count_columns)}

    with open("geo_sample_map_output/mapping_report.md", "w", encoding="utf-8") as out:
        out.write(f"# GSE251778 GEO sample metadata mapping\n\n접근일: {date.today().isoformat()}\n\n")
        out.write("## 사용 방식\n\n")
        out.write("- `GEOparse.get_GEO(\"GSE251778\", destdir=\"data\")`\n")
        out.write("- SOFT family record에서 각 GSM의 `title`, `characteristics_ch1`, `platform_id`를 읽음\n\n")
        out.write("## 매칭 결과\n\n")
        out.write(f"- count 파일 샘플 열: {len(count_columns)}\n")
        out.write(f"- 고유하게 매칭된 열: {matched}\n")
        out.write(f"- 매칭 실패 열: {failures}\n")
        out.write("- 매칭 실패 열은 삭제하지 않고 `sample_map.csv`에 그대로 남김\n\n")
        out.write("## 그룹 수\n\n")
        out.write(f"- 코드로 계산한 MDD: {groups.get('MDD', 0)}\n")
        out.write(f"- 코드로 계산한 control: {groups.get('control', 0)}\n")
        out.write(f"- 확인 못 함: {groups.get('확인 못 함', 0)}\n")
        out.write("- GEO Series 기록의 비교 기준: MDD 80, control 89\n")
        out.write(f"- 80/89와 일치 여부: {'예' if groups.get('MDD', 0) == 80 and groups.get('control', 0) == 89 and failures == 0 else '아니오 또는 확인 못 함'}\n\n")
        out.write("## 열 이름 자체의 그룹 문자열 검사\n\n")
        out.write(f"- `MDD` 문자열을 포함한 count 열: {labels_in_columns['MDD']}\n")
        out.write(f"- `control` 문자열을 포함한 count 열: {labels_in_columns['control']}\n")
        out.write("- 이 검사는 169개 전체 열에 대해 코드로 수행함\n\n")
        out.write("## 플랫폼 주의사항\n\n")
        out.write("- 플랫폼은 GEO GSM metadata의 `platform_id`에서 가져옴\n")
        out.write("- count 파일의 열 이름만으로 플랫폼을 추정하지 않음\n")
        out.write("- GSM metadata에 없는 값은 `확인 못 함`으로 기록함\n")

    with open("geo_sample_map_output/console_output.txt", "w", encoding="utf-8") as out:
        out.write(f"count columns: {len(count_columns)}\n")
        out.write(f"matched: {matched}\n")
        out.write(f"match failures: {failures}\n")
        out.write(f"group counts: {dict(groups)}\n")
        out.write(f"MDD/control in count-column names: {labels_in_columns}\n")

    print("count columns:", len(count_columns))
    print("matched:", matched)
    print("match failures:", failures)
    print("group counts:", dict(groups))
    print("MDD/control in count-column names:", labels_in_columns)


def gzip_open_text(path):
    import gzip
    return gzip.open(path, "rt", encoding="utf-8-sig", newline="")


if __name__ == "__main__":
    main()
