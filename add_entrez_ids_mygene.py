import csv
import os
from datetime import date
import requests

INPUT = "common_35_annotated.csv"
OUTPUT = "gene_ids.csv"
ERROR_LOG = "gene_id_errors.log"

def main():
    if os.path.exists(OUTPUT):
        raise FileExistsError("gene_ids.csv already exists; refusing to overwrite")
    with open(INPUT, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    today = date.today().isoformat()
    ids = [r.get("gene_id", "").strip() for r in rows]
    errors = []
    found = {}
    for start in range(0, len(ids), 1000):
        batch = ids[start:start + 1000]
        try:
            response = requests.post(
                "https://mygene.info/v3/gene",
                json={"ids": batch, "fields": "symbol,ensembl.gene,entrezgene", "species": "human"},
                timeout=60,
            )
            response.raise_for_status()
            payload = response.json()
            for item in payload:
                gid = str(item.get("_id", ""))
                if item.get("notfound"):
                    found[gid] = None
                else:
                    entrez = item.get("entrezgene", "")
                    found[gid] = str(entrez) if entrez not in (None, "") else None
        except Exception as exc:
            errors.append(f"batch_start={start}; error={repr(exc)}")
            for gid in batch:
                found[gid] = None

    output_rows = []
    resolved = 0
    for row in rows:
        gid = row.get("gene_id", "").strip()
        entrez = found.get(gid)
        reason = "" if entrez else ("요청 오류: " + errors[0] if errors else "MyGene.info에서 human Entrez GeneID를 찾지 못함")
        if entrez:
            resolved += 1
        output_rows.append({
            "symbol": row.get("symbol", ""),
            "ensembl_id": gid,
            "entrez_geneid": entrez or "",
            "species": "human",
            "source": "MyGene.info v3 REST API",
            "lookup_date": today,
            "failure_reason": reason,
        })

    with open(OUTPUT, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["symbol", "ensembl_id", "entrez_geneid", "species", "source", "lookup_date", "failure_reason"])
        writer.writeheader()
        writer.writerows(output_rows)
    with open(ERROR_LOG, "w", encoding="utf-8") as f:
        if errors:
            f.write("\n".join(errors) + "\n")
        else:
            f.write("No request errors recorded.\n")
    print(f"total={len(rows)}")
    print(f"resolved={resolved}")
    print(f"unresolved={len(rows)-resolved}")

if __name__ == "__main__":
    main()
