import csv
import gzip
import hashlib
import importlib.metadata
import os
from datetime import date

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
from pydeseq2.dds import DeseqDataSet
from pydeseq2.ds import DeseqStats


COUNT_FILE = "GSE251778_Mokhtari_rna_counts.csv.gz"
MAP_FILE = "sample_map.csv"
TODAY = date.today().isoformat()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_counts():
    with gzip.open(COUNT_FILE, "rt", encoding="utf-8-sig", newline="") as f:
        raw = pd.read_csv(f)
    # 원본의 첫 열은 행 번호이고 두 번째 열은 원래 ENSG gene_ID입니다.
    counts = raw.iloc[:, 2:].copy()
    counts.index = raw.iloc[:, 1].astype(str)
    counts = counts.apply(pd.to_numeric, errors="coerce")
    if counts.isna().any().any():
        raise ValueError("count table contains non-numeric or missing count values")
    if counts.index.duplicated().any():
        raise ValueError("duplicate ENSG gene IDs found; analysis stopped")
    return counts.astype(int)


def read_map():
    mapping = pd.read_csv(MAP_FILE, dtype=str).fillna("")
    required = ["count_column_name", "GSM", "group(MDD/control)", "platform(GPL)"]
    missing = [x for x in required if x not in mapping.columns]
    if missing:
        raise ValueError("missing sample_map columns: " + ", ".join(missing))
    return mapping


def run_model(counts, metadata, design, label):
    # PyDESeq2는 행=sample, 열=gene 형식을 사용합니다.
    dds = DeseqDataSet(counts=counts.T, metadata=metadata, design=design, refit_cooks=True, quiet=True)
    dds.deseq2()
    stat = DeseqStats(dds, contrast=["group", "MDD", "control"], quiet=True)
    stat.summary()
    result = stat.results_df.copy()
    result.index.name = "gene_id"
    result.reset_index(inplace=True)
    result.to_csv(f"results_{label}_all.csv", index=False)
    selected = result[result["padj"].notna() & (result["log2FoldChange"].abs() > 1) & (result["padj"] < 0.05)].copy()
    selected["direction"] = np.where(selected["log2FoldChange"] > 0, "up_in_MDD", "down_in_MDD")
    selected.to_csv(f"results_{label}_selected.csv", index=False)
    return result, selected


def annotate_gene_ids(gene_ids):
    rows = []
    failures = []
    # MyGene.info의 공식 REST API를 annotation 전용 표에만 사용합니다.
    for start in range(0, len(gene_ids), 500):
        batch = gene_ids[start:start + 500]
        try:
            response = requests.post(
                "https://mygene.info/v3/gene",
                json={"ids": batch, "fields": "symbol,name,summary,ensembl"},
                timeout=60,
            )
            response.raise_for_status()
            data = response.json()
            by_id = {str(x.get("_id")): x for x in data if isinstance(x, dict) and not x.get("notfound")}
            for gene_id in batch:
                item = by_id.get(gene_id, {})
                rows.append({
                    "gene_id": gene_id,
                    "gene_symbol": item.get("symbol", "확인 못 함"),
                    "gene_name": item.get("name", "확인 못 함"),
                    "gene_function_summary": item.get("summary", "확인 못 함"),
                    "annotation_source": "MyGene.info v3 REST API",
                    "annotation_date": TODAY,
                    "annotation_match": "yes" if item else "no",
                })
                if not item:
                    failures.append(gene_id)
        except Exception as exc:
            for gene_id in batch:
                rows.append({"gene_id": gene_id, "gene_symbol": "확인 못 함", "gene_name": "확인 못 함", "gene_function_summary": "확인 못 함", "annotation_source": "MyGene.info v3 REST API; request failed", "annotation_date": TODAY, "annotation_match": "no"})
                failures.append(gene_id)
            with open("annotation_failure_log.txt", "a", encoding="utf-8") as log:
                log.write(f"batch_start={start}; error={repr(exc)}\n")
    annotation = pd.DataFrame(rows)
    annotation.to_csv("gene_annotation.csv", index=False)
    return annotation, failures


def main():
    counts = read_counts()
    mapping = read_map()
    count_columns = list(counts.columns)
    map_columns = list(mapping["count_column_name"])
    if count_columns != map_columns:
        with open("analysis_failure.txt", "w", encoding="utf-8") as f:
            f.write("STOPPED: count column order does not exactly match sample_map.csv count_column_name order.\n")
            f.write(f"count columns: {count_columns[:10]} ... total={len(count_columns)}\n")
            f.write(f"map columns: {map_columns[:10]} ... total={len(map_columns)}\n")
        raise SystemExit("column order mismatch; analysis stopped")

    metadata = mapping[["group(MDD/control)", "platform(GPL)"]].copy()
    metadata.columns = ["group", "platform"]
    metadata.index = count_columns
    if set(metadata["group"]) != {"MDD", "control"}:
        raise ValueError("unexpected group labels")
    if metadata["group"].value_counts().to_dict() != {"MDD": 80, "control": 89}:
        raise ValueError("group counts are not MDD=80 and control=89")

    counts.columns = count_columns
    result_group, selected_group = run_model(counts, metadata[["group"]], "~ group", "group_only")
    result_platform, selected_platform = run_model(counts, metadata[["platform", "group"]], "~ platform + group", "platform_group")

    set_a = set(selected_group["gene_id"])
    set_b = set(selected_platform["gene_id"])
    overlap = set_a & set_b
    comparison = pd.DataFrame([
        {"model": "~ group", "selected_total": len(set_a), "up_in_MDD": int((selected_group["direction"] == "up_in_MDD").sum()), "down_in_MDD": int((selected_group["direction"] == "down_in_MDD").sum())},
        {"model": "~ platform + group", "selected_total": len(set_b), "up_in_MDD": int((selected_platform["direction"] == "up_in_MDD").sum()), "down_in_MDD": int((selected_platform["direction"] == "down_in_MDD").sum())},
        {"model": "overlap between selected lists", "selected_total": len(overlap), "up_in_MDD": "not applicable", "down_in_MDD": "not applicable"},
    ])
    comparison.to_csv("model_selection_comparison.csv", index=False)

    annotation, failures = annotate_gene_ids(list(counts.index))
    for name in ["results_group_only_all.csv", "results_group_only_selected.csv", "results_platform_group_all.csv", "results_platform_group_selected.csv"]:
        df = pd.read_csv(name)
        df.merge(annotation, on="gene_id", how="left").to_csv(name.replace(".csv", "_annotated.csv"), index=False)

    # 두 모델의 volcano plot을 한 그림에 표시합니다.
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    for ax, result, title in zip(axes, [result_group, result_platform], ["~ group", "~ platform + group"]):
        x = result["log2FoldChange"]
        y = -np.log10(result["padj"].clip(lower=np.finfo(float).tiny))
        sig = result["padj"].notna() & (x.abs() > 1) & (result["padj"] < 0.05)
        ax.scatter(x[~sig], y[~sig], s=5, alpha=0.35, color="gray")
        ax.scatter(x[sig], y[sig], s=7, alpha=0.65, color="crimson")
        ax.axvline(1, color="black", linestyle="--", linewidth=0.7)
        ax.axvline(-1, color="black", linestyle="--", linewidth=0.7)
        ax.axhline(-np.log10(0.05), color="black", linestyle="--", linewidth=0.7)
        ax.set_title(title)
        ax.set_xlabel(r"$\log_2(\mathrm{FC})$")
        ax.set_ylabel(r"$-\log_{10}(\mathrm{padj})$")
    fig.tight_layout()
    fig.savefig("volcano_pydeseq2.png", dpi=200)
    plt.close(fig)

    versions = {p: importlib.metadata.version(p) for p in ["pydeseq2", "pandas", "numpy", "matplotlib", "requests"]}
    with open("pydeseq2_analysis_report.md", "w", encoding="utf-8") as f:
        f.write("# GSE251778 PyDESeq2 differential expression\n\n")
        f.write(f"Access date: {TODAY}\n\n")
        f.write("## Fixed settings\n\n")
        f.write("- Contrast: MDD vs control; control is the reference. Positive log2FC means higher in MDD.\n")
        f.write("- Selection: abs(log2FC) > 1 and padj < 0.05.\n")
        f.write("- Models: `~ group` and `~ platform + group`.\n")
        f.write("- Original count file was not modified; ENSG IDs were retained as input gene IDs.\n\n")
        f.write("## Input checks\n\n")
        f.write(f"- Count columns exactly equal sample_map count_column_name order: yes ({len(count_columns)} columns).\n")
        f.write(f"- Input gene rows: {len(counts)}.\n")
        f.write(f"- Model `~ group` rows with non-missing padj: {result_group['padj'].notna().sum()}.\n")
        f.write(f"- Model `~ platform + group` rows with non-missing padj: {result_platform['padj'].notna().sum()}.\n")
        f.write("- Missing padj is not interpreted as no effect; it is reported as missing statistical result.\n\n")
        f.write("## Selected genes\n\n")
        f.write("| model | selected_total | up_in_MDD | down_in_MDD |\n|---|---:|---:|---:|\n")
        for _, row in comparison.iterrows():
            f.write(f"| {row['model']} | {row['selected_total']} | {row['up_in_MDD']} | {row['down_in_MDD']} |\n")
        f.write("\n")
        f.write("## Annotation\n\n")
        f.write("- Separate annotation table: `gene_annotation.csv`; it was not mixed into the count matrix.\n")
        f.write("- Source: MyGene.info v3 REST API.\n")
        f.write(f"- Annotation lookup date: {TODAY}.\n")
        f.write(f"- Annotation matching failures: {len(failures)}.\n\n")
        f.write("## Input SHA-256\n\n")
        f.write(f"- `{COUNT_FILE}`: `{sha256(COUNT_FILE)}`\n")
        f.write(f"- `{MAP_FILE}`: `{sha256(MAP_FILE)}`\n\n")
        f.write("## Package versions\n\n")
        for k, v in versions.items():
            f.write(f"- {k}: {v}\n")
        f.write("\n## Output files\n\n")
        f.write("- `results_group_only_all.csv` and `_selected.csv`\n- `results_platform_group_all.csv` and `_selected.csv`\n- annotated versions of each result table\n- `model_selection_comparison.csv`\n- `gene_annotation.csv`\n- `volcano_pydeseq2.png`\n")

    with open("pydeseq2_console_output.txt", "w", encoding="utf-8") as out:
        out.write(f"column_order_match=True; n_samples={len(count_columns)}\n")
        out.write(f"input_gene_rows={len(counts)}\n")
        out.write(f"group_only_nonmissing_padj={result_group['padj'].notna().sum()}\n")
        out.write(f"platform_group_nonmissing_padj={result_platform['padj'].notna().sum()}\n")
        out.write(f"group_only_selected={len(set_a)}; up={int((selected_group['direction']=='up_in_MDD').sum())}; down={int((selected_group['direction']=='down_in_MDD').sum())}\n")
        out.write(f"platform_group_selected={len(set_b)}; up={int((selected_platform['direction']=='up_in_MDD').sum())}; down={int((selected_platform['direction']=='down_in_MDD').sum())}\n")
        out.write(f"selected_overlap={len(overlap)}\n")
        out.write(f"annotation_failures={len(failures)}\n")

    print("PyDESeq2 analysis completed")
    print("Input gene rows:", len(counts))
    print("Selection comparison:\n", comparison.to_string(index=False))
    print("Annotation failures:", len(failures))


if __name__ == "__main__":
    main()
