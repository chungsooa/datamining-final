import csv
import gzip
import hashlib
import os
from datetime import date

BASE = r"C:\Users\DS\data-mining"
FILE = os.path.join(BASE, "GSE251778_Mokhtari_rna_counts.csv.gz")
URL = "https://ftp.ncbi.nlm.nih.gov/geo/series/GSE251nnn/GSE251778/suppl/GSE251778_Mokhtari_rna_counts.csv.gz"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main():
    with gzip.open(FILE, "rt", encoding="utf-8-sig", newline="") as f:
        header = next(csv.reader(f))

    # 실제 파일 구조에서 첫 열은 행 번호이고 두 번째 열은 gene_ID입니다.
    excluded = {"", "gene_ID"}
    sample_columns = header[2:]
    result = {
        "access_date": date.today().isoformat(),
        "file": FILE,
        "url": URL,
        "sha256": sha256(FILE),
        "total_columns": len(header),
        "sample_column_count": len(sample_columns),
        "first_five_sample_names": sample_columns[:5],
        "count_file_group_metadata": "없음. 열 이름은 숫자_rna 형식이며 MDD/control 라벨을 포함하지 않음.",
        "group_source": "GEO의 개별 GSM sample record의 title/characteristics에서 확인해야 함.",
        "platform_in_count_file": "없음.",
        "series_platform_record": "GEO Series 기록에는 GPL20301 Illumina HiSeq 4000과 GPL24676 Illumina NovaSeq 6000 두 플랫폼이 기재됨.",
        "sample_level_platform_mapping": "확인 못 함. count 파일의 열에는 플랫폼 정보가 없으며, 각 GSM 기록을 개별적으로 매핑해야 함.",
        "source_series": "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778",
    }

    with open(os.path.join(BASE, "GSE251778_counts_validation.md"), "w", encoding="utf-8") as out:
        out.write("# GSE251778 count 파일 검증\n\n")
        out.write(f"접근 날짜: {result['access_date']}\n\n")
        out.write("## 1. SHA-256\n\n")
        out.write(f"- 파일: `{os.path.basename(FILE)}`\n")
        out.write(f"- SHA-256: `{result['sha256']}`\n")
        out.write(f"- 다운로드 URL: {URL}\n\n")
        out.write("## 2. 샘플 열\n\n")
        out.write(f"- 전체 열 수: {len(header)}\n")
        out.write("- 제외한 열: 첫 번째 행 번호 열, 두 번째 `gene_ID` 열\n")
        out.write(f"- 샘플 열 개수: {len(sample_columns)}\n")
        out.write(f"- 앞 5개 샘플 열 이름: {', '.join(sample_columns[:5])}\n\n")
        out.write("## 3. 그룹 연결\n\n")
        out.write("- count 파일의 샘플 열 이름에는 `MDD` 또는 `control` 문자열이 없습니다.\n")
        out.write("- 따라서 count 파일만으로 샘플 그룹을 판정할 수 없습니다.\n")
        out.write("- 그룹은 GEO의 개별 GSM sample record에 있는 title/characteristics에서 가져와야 합니다.\n")
        out.write("- GEO Series 기록에는 이 연구가 MDD 80명과 healthy control 89명으로 구성된다고 기재되어 있지만, 이 파일의 열 이름과 GSM을 연결한 매핑표는 파일 안에 없습니다.\n")
        out.write("- 샘플 열 이름만으로 그룹을 추정하지 않았습니다.\n\n")
        out.write("## 4. 샘플별 플랫폼\n\n")
        out.write("- GEO Series 기록에는 GPL20301 (Illumina HiSeq 4000)과 GPL24676 (Illumina NovaSeq 6000)이 기재되어 있습니다.\n")
        out.write("- count 파일의 열에는 샘플별 플랫폼 정보가 없습니다.\n")
        out.write("- 각 샘플의 HiSeq/NovaSeq 매핑은 개별 GSM 기록을 모두 확인해야 하며, 이번 파일 검증에서는 확인 못 함으로 기록합니다.\n\n")
        out.write("## 출처\n\n")
        out.write(f"- GEO Series: {result['source_series']}\n")
        out.write(f"- Supplementary file: {URL}\n")
        out.write("- 사용 코드: `validate_GSE251778_counts.py`\n")

    with open(os.path.join(BASE, "GSE251778_sample_columns.csv"), "w", encoding="utf-8-sig", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["column_order", "sample_column_name", "group_in_count_file", "platform_in_count_file", "GEO_GSM_mapping_status"])
        for i, name in enumerate(sample_columns, 1):
            writer.writerow([i, name, "없음", "없음", "개별 GSM 기록 확인 필요"])

    print("SHA-256:", result["sha256"])
    print("Sample column count:", len(sample_columns))
    print("First five sample names:", sample_columns[:5])
    print("Group metadata in count file: 없음")
    print("Sample-level platform mapping: 확인 못 함")


if __name__ == "__main__":
    main()
