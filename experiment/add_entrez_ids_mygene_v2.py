import csv
import os
from collections import Counter
from datetime import date

import requests


INPUT = "common_35_annotated.csv"
OUTPUT = "gene_ids_v2.csv"
ERROR_LOG = "gene_id_errors_v2.log"


def ensembl_values(value):
    """MyGene.info ensembl 필드가 dict 또는 list일 때 Ensembl ID들을 반환합니다."""
    if isinstance(value, dict):
        return [str(value.get("gene", ""))]
    if isinstance(value, list):
        return [str(item.get("gene", "")) for item in value if isinstance(item, dict)]
    return []


def main():
    if os.path.exists(OUTPUT):
        raise FileExistsError(f"{OUTPUT} already exists; refusing to overwrite")

    with open(INPUT, encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))

    lookup_date = date.today().isoformat()
    output_rows = []
    request_errors = []

    for row in rows:
        ensembl_id = row.get("gene_id", "").strip()
        base = {
            "symbol": row.get("symbol", ""),
            "ensembl_id": ensembl_id,
            "entrez_geneid": "",
            "species": "human",
            "source": "MyGene.info v3 REST API",
            "lookup_date": lookup_date,
            "failure_reason": "",
            "failure_type": "",
            "gene_type": "",
        }
        try:
            response = requests.get(
                "https://mygene.info/v3/query",
                params={
                    "q": ensembl_id,
                    "species": "human",
                    "fields": "symbol,entrezgene,ensembl.gene,type_of_gene",
                    "size": 10,
                },
                timeout=30,
            )
            response.raise_for_status()
            hits = response.json().get("hits", [])
            if not hits:
                base["failure_type"] = "no_hits"
                base["failure_reason"] = "MyGene.info query returned zero hits"
            else:
                exact = []
                for hit in hits:
                    if ensembl_id in ensembl_values(hit.get("ensembl")):
                        exact.append(hit)
                if not exact:
                    base["failure_type"] = "no_exact_ensembl_match"
                    base["failure_reason"] = "Query returned hits, but no hit contained the exact Ensembl gene ID"
                else:
                    hit = exact[0]
                    entrez = hit.get("entrezgene")
                    if entrez not in (None, ""):
                        base["entrez_geneid"] = str(entrez)
                        base["failure_type"] = "resolved"
                    else:
                        base["failure_type"] = "no_exact_ensembl_match"
                        base["failure_reason"] = "Exact Ensembl match found, but Entrez GeneID was unavailable"
                    gene_type = hit.get("type_of_gene", "")
                    if isinstance(gene_type, list):
                        gene_type = ";".join(str(x) for x in gene_type)
                    base["gene_type"] = str(gene_type) if gene_type else ""
        except Exception as exc:
            message = repr(exc)
            base["failure_type"] = "request_error"
            base["failure_reason"] = message
            request_errors.append(f"{ensembl_id}: {message}")
        output_rows.append(base)

    fields = ["symbol", "ensembl_id", "entrez_geneid", "species", "source", "lookup_date", "failure_reason", "failure_type", "gene_type"]
    with open(OUTPUT, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)

    with open(ERROR_LOG, "w", encoding="utf-8") as handle:
        if request_errors:
            handle.write("\n".join(request_errors) + "\n")
        else:
            handle.write("No request errors recorded.\n")

    failure_counts = Counter(row["failure_type"] for row in output_rows)
    gene_type_counts = Counter(row["gene_type"] or "empty/unavailable" for row in output_rows)
    unresolved = [row for row in output_rows if row["failure_type"] != "resolved"]

    print(f"total={len(output_rows)}")
    print(f"resolved={failure_counts.get('resolved', 0)}")
    print("failure_type_counts=" + repr(dict(failure_counts)))
    print("gene_type_counts=" + repr(dict(gene_type_counts)))
    print("unresolved_rows=")
    for row in unresolved:
        print(f"{row['symbol']}\t{row['ensembl_id']}\t{row['failure_type']}\t{row['failure_reason']}")


if __name__ == "__main__":
    main()
