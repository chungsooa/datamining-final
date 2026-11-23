import csv
import os
from collections import Counter
from datetime import date

import requests


INPUT = "common_35_annotated.csv"
OUTPUT = "gene_ids_v3.csv"
ERROR_LOG = "gene_id_errors_v3.log"


def ensembl_values(value):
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
        result = {
            "symbol": row.get("symbol", ""), "ensembl_id": ensembl_id,
            "entrez_geneid": "", "species": "human",
            "source": "MyGene.info v3 REST API", "lookup_date": lookup_date,
            "failure_reason": "", "failure_type": "", "gene_type": "",
        }
        try:
            response = requests.get(
                "https://mygene.info/v3/query",
                params={"q": ensembl_id, "species": "human", "fields": "symbol,entrezgene,ensembl.gene,type_of_gene", "size": 10},
                timeout=30,
            )
            response.raise_for_status()
            hits = response.json().get("hits", [])
            if not hits:
                result["failure_type"] = "no_hits"
                result["failure_reason"] = "MyGene.info query returned zero hits"
            else:
                exact = [hit for hit in hits if ensembl_id in ensembl_values(hit.get("ensembl"))]
                if not exact:
                    result["failure_type"] = "no_exact_ensembl_match"
                    result["failure_reason"] = "Query returned hits, but no hit contained the exact Ensembl gene ID"
                else:
                    hit = exact[0]
                    entrez = hit.get("entrezgene")
                    gene_type = hit.get("type_of_gene", "")
                    if isinstance(gene_type, list):
                        gene_type = ";".join(str(item) for item in gene_type)
                    result["gene_type"] = str(gene_type) if gene_type else ""
                    if entrez not in (None, ""):
                        result["entrez_geneid"] = str(entrez)
                        result["failure_type"] = "resolved"
                    else:
                        result["failure_type"] = "ensembl_only_no_entrez"
                        result["failure_reason"] = "Exact Ensembl match found, but Entrez GeneID was unavailable"
        except Exception as exc:
            message = repr(exc)
            result["failure_type"] = "request_error"
            result["failure_reason"] = message
            request_errors.append(f"{ensembl_id}: {message}")
        output_rows.append(result)

    fields = ["symbol", "ensembl_id", "entrez_geneid", "species", "source", "lookup_date", "failure_reason", "failure_type", "gene_type"]
    with open(OUTPUT, "w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(output_rows)
    with open(ERROR_LOG, "w", encoding="utf-8") as handle:
        handle.write("\n".join(request_errors) + ("\n" if request_errors else "No request errors recorded.\n"))

    counts = Counter(row["failure_type"] for row in output_rows)
    print(f"total={len(output_rows)}")
    print(f"resolved={counts.get('resolved', 0)}")
    print("failure_type_counts=" + repr(dict(counts)))


if __name__ == "__main__":
    main()
