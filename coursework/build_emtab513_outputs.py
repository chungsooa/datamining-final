import csv
import math
import os
import xml.etree.ElementTree as ET
from datetime import date

import matplotlib.pyplot as plt


BASE = r"C:\Users\DS\data-mining"
TPM_FILE = os.path.join(BASE, "E-MTAB-513-tpms.tsv")
TPM_URL = "ftp://ftp.ebi.ac.uk/pub/databases/microarray/data/atlas/experiments/E-MTAB-513/E-MTAB-513-tpms.tsv"
PAGE_URL = "https://www.ebi.ac.uk/gxa/experiments/E-MTAB-513/Results"

TARGETS = {
    "ACHE": "ENSG00000087085",
    "SCN1A": "ENSG00000144285",
    "SCN2A": "ENSG00000136531",
    "CYP3A4": "ENSG00000160868",
}


def clean_id(value):
    value = value.strip()
    if value.startswith("gene-"):
        value = value[5:]
    return value.split(".")[0]


def number(value):
    value = value.strip()
    if value == "" or value.lower() in {"na", "nan", "null"}:
        return math.nan
    try:
        return float(value)
    except ValueError:
        return math.nan


def main():
    with open(TPM_FILE, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, delimiter="\t")
        header = next(reader)
        # 주석 행이 있으면 실제 헤더가 나올 때까지 건너뜁니다.
        while header and header[0].startswith("#"):
            header = next(reader)

        # TPM 파일의 열은 Gene ID, Gene Name, g1~g16 구조이므로
        # g1~g16을 공식 configuration.xml의 tissue label로 매핑합니다.
        group_ids = header[2:]
        config = ET.parse(os.path.join(BASE, "E-MTAB-513-configuration.xml")).getroot()
        label_map = {x.attrib["id"]: x.attrib["label"] for x in config.findall(".//assay_group")}
        tissue_columns = [label_map.get(group_id, group_id) for group_id in group_ids]
        values = {gene: [math.nan] * len(tissue_columns) for gene in TARGETS}
        ids = dict(TARGETS)
        found = set()

        for row in reader:
            if not row:
                continue
            row = row + [""] * (len(header) - len(row))
            gene_id = clean_id(row[0])
            gene_symbol = row[1].strip().upper() if len(row) > 1 else ""
            matched = None
            for symbol, ensembl in TARGETS.items():
                if gene_id == ensembl or gene_symbol == symbol:
                    matched = symbol
                    if gene_id.startswith("ENS"):
                        ids[symbol] = gene_id
                    break
            if matched is not None:
                # 파일에서 유전자명 열이 두 번째 열인 경우를 고려합니다.
                start = 2 if len(row) > len(tissue_columns) else 1
                raw = row[2:2 + len(tissue_columns)]
                values[matched] = [number(x) for x in raw]
                found.add(matched)

    # 파일에 실제로 들어 있는 열명에서 접두어만 제거하고 원래 이름은 보존합니다.
    tissues = [x.strip() for x in tissue_columns]
    neuro = {"brain"}
    classifications = []
    for tissue in tissues:
        lower = tissue.lower()
        if lower == "brain":
            category = "CNS"
            reason = "The tissue name in the official file is 'brain'; brain is classified as central nervous system (CNS)."
        elif any(term in lower for term in ("nerve", "spinal cord", "peripheral", "ganglion")):
            category = "분류 불가"
            reason = "The official tissue name contains a neuro-related term, but the exact anatomical context is not sufficient for a CNS/PNS assignment."
        else:
            category = "other"
            reason = "The official tissue name is not brain, nerve, spinal cord, peripheral, or ganglion."
        classifications.append((tissue, category, reason))

    order = {"CNS": 0, "PNS": 1, "분류 불가": 2, "other": 3}
    tissues_ordered = [x[0] for x in sorted(classifications, key=lambda x: (order[x[1]], tissues.index(x[0])))]
    class_map = {x[0]: x[1] for x in classifications}

    with open(os.path.join(BASE, "tissue_classification.csv"), "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["tissue", "CNS_or_PNS_or_other", "reason"])
        writer.writerows(classifications)

    with open(os.path.join(BASE, "tidy_expression.csv"), "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["gene", "ensembl_id", "tissue", "tpm", "log1p_tpm"])
        for gene, ensembl in TARGETS.items():
            by_tissue = dict(zip(tissues, values[gene]))
            for tissue in tissues_ordered:
                tpm = by_tissue.get(tissue, math.nan)
                log_value = math.log1p(tpm) if math.isfinite(tpm) and tpm >= 0 else math.nan
                writer.writerow([gene, ids[gene], tissue, tpm, log_value])

    # 히트맵: NaN은 회색으로 표시하고 조직 그룹 사이에 경계선을 표시합니다.
    matrix = []
    for gene in TARGETS:
        by_tissue = dict(zip(tissues, values[gene]))
        matrix.append([math.log1p(by_tissue.get(t, math.nan)) if math.isfinite(by_tissue.get(t, math.nan)) else math.nan for t in tissues_ordered])
    fig, ax = plt.subplots(figsize=(max(12, len(tissues_ordered) * 0.65), 4.8))
    cmap = plt.cm.viridis.copy()
    cmap.set_bad("lightgray")
    im = ax.imshow(matrix, aspect="auto", cmap=cmap)
    ax.set_xticks(range(len(tissues_ordered)))
    ax.set_xticklabels(tissues_ordered, rotation=60, ha="right")
    ax.set_yticks(range(len(TARGETS)))
    ax.set_yticklabels(list(TARGETS))
    ax.set_xlabel("Tissue")
    ax.set_ylabel("Gene")
    ax.set_title("E-MTAB-513 log1p(TPM) expression")
    for i in range(1, len(tissues_ordered)):
        if class_map[tissues_ordered[i]] != class_map[tissues_ordered[i - 1]]:
            ax.axvline(i - 0.5, color="white", linewidth=2)
    fig.colorbar(im, ax=ax, label="log1p(TPM)")
    fig.tight_layout()
    fig.savefig(os.path.join(BASE, "heatmap.png"), dpi=200)
    plt.close(fig)

    # 점도표: 결측값은 점을 그리지 않습니다.
    fig, ax = plt.subplots(figsize=(max(12, len(tissues_ordered) * 0.65), 5.2))
    offsets = [-0.27, -0.09, 0.09, 0.27]
    for offset, gene in zip(offsets, TARGETS):
        by_tissue = dict(zip(tissues, values[gene]))
        xs, ys = [], []
        for i, tissue in enumerate(tissues_ordered):
            value = by_tissue.get(tissue, math.nan)
            if math.isfinite(value) and value >= 0:
                xs.append(i + offset)
                ys.append(math.log1p(value))
        ax.scatter(xs, ys, s=42, label=gene)
    ax.set_xticks(range(len(tissues_ordered)))
    ax.set_xticklabels(tissues_ordered, rotation=60, ha="right")
    ax.set_xlabel("Tissue")
    ax.set_ylabel("log1p(TPM)")
    ax.set_title("E-MTAB-513 gene expression by tissue")
    ax.legend(title="Gene")
    fig.tight_layout()
    fig.savefig(os.path.join(BASE, "dotplot.png"), dpi=200)
    plt.close(fig)

    print("Official Results page:", PAGE_URL)
    print("Official TPM download URL:", TPM_URL)
    print("Access date:", date.today().isoformat())
    print("Tissues from downloaded official TPM header:", tissues)
    print("Target genes found:", sorted(found))
    print("Target genes not found:", sorted(set(TARGETS) - found))
    print("Tissue classification:")
    for tissue, category, reason in classifications:
        print(f"  {tissue}: {category} - {reason}")


if __name__ == "__main__":
    main()
