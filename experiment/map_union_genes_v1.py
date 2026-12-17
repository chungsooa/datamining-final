import csv
import os
from collections import Counter
from datetime import date

import requests

GROUP_FILE = "results_group_only_selected.csv"
PLATFORM_FILE = "results_platform_group_selected.csv"
OUTPUT = "union_gene_ids_v1.csv"
ERROR_LOG = "union_gene_errors_v1.log"


def exact_ensembl(value):
    if isinstance(value, dict):
        return [str(value.get("gene", ""))]
    if isinstance(value, list):
        return [str(x.get("gene", "")) for x in value if isinstance(x, dict)]
    return []


def read_selected(path, prefix):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    required = {"gene_id", "log2FoldChange", "padj", "direction"}
    if not required.issubset(rows[0]):
        raise ValueError(f"{path} missing required columns: {sorted(required - set(rows[0]))}")
    return {
        row["gene_id"]: {
            f"{prefix}_log2FC": row["log2FoldChange"],
            f"{prefix}_padj": row["padj"],
            f"{prefix}_direction": row["direction"],
        }
        for row in rows
    }


def main():
    if os.path.exists(OUTPUT) or os.path.exists(ERROR_LOG):
        raise FileExistsError("output already exists; refusing to overwrite")
    group = read_selected(GROUP_FILE, "group")
    platform = read_selected(PLATFORM_FILE, "platform")
    union = list(dict.fromkeys(list(group) + list(platform)))
    error_lines = []
    result = []
    for gene_id in union:
        row = {"ensembl_id": gene_id, "symbol": "", "entrez_geneid": "", "gene_type": "", "failure_reason": "", "failure_type": "", "model_support": "both" if gene_id in group and gene_id in platform else ("group_only" if gene_id in group else "platform_only")}
        row.update(group.get(gene_id, {"group_log2FC": "", "group_padj": "", "group_direction": ""}))
        row.update(platform.get(gene_id, {"platform_log2FC": "", "platform_padj": "", "platform_direction": ""}))
        try:
            response = requests.get("https://mygene.info/v3/query", params={"q": gene_id, "species": "human", "fields": "symbol,entrezgene,ensembl.gene,type_of_gene", "size": 10}, timeout=30)
            response.raise_for_status()
            hits = response.json().get("hits", [])
            if not hits:
                row["failure_type"] = "no_hits"; row["failure_reason"] = "MyGene.info query returned zero hits"
            else:
                exact = [h for h in hits if gene_id in exact_ensembl(h.get("ensembl"))]
                if not exact:
                    row["failure_type"] = "no_exact_ensembl_match"; row["failure_reason"] = "Query returned hits, but no hit contained the exact Ensembl gene ID"
                else:
                    hit = exact[0]
                    row["symbol"] = str(hit.get("symbol", ""))
                    row["gene_type"] = str(hit.get("type_of_gene", "") or "")
                    if hit.get("entrezgene") not in (None, ""):
                        row["entrez_geneid"] = str(hit["entrezgene"]); row["failure_type"] = "resolved"
                    else:
                        row["failure_type"] = "ensembl_only_no_entrez"; row["failure_reason"] = "Exact Ensembl match found, but Entrez GeneID was unavailable"
        except Exception as exc:
            msg = repr(exc); row["failure_type"] = "request_error"; row["failure_reason"] = msg; error_lines.append(f"{gene_id}: {msg}")
        result.append(row)

    fields = ["ensembl_id", "symbol", "entrez_geneid", "gene_type", "model_support", "group_log2FC", "group_padj", "group_direction", "platform_log2FC", "platform_padj", "platform_direction", "failure_type", "failure_reason"]
    with open(OUTPUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(result)
    with open(ERROR_LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(error_lines) + ("\n" if error_lines else "No request errors recorded.\n"))

    supports = Counter(r["model_support"] for r in result)
    failures = Counter(r["failure_type"] for r in result)
    protein_with_entrez = sum(r["gene_type"] == "protein-coding" and bool(r["entrez_geneid"]) for r in result)
    print("union_total=", len(result))
    print("model_support_counts=", dict(supports))
    print("failure_type_counts=", dict(failures))
    print("protein_coding_with_entrez=", protein_with_entrez)


if __name__ == "__main__":
    main()
