import csv
import os
from datetime import date
import requests

INPUT = "common_35_annotated.csv"
OUTPUT = "gene_ids_corrected.csv"
ERROR_LOG = "gene_id_errors_corrected.log"

def main():
    with open(INPUT, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    today = date.today().isoformat()
    errors = []
    result = {}
    for row in rows:
        gid = row.get("gene_id", "").strip()
        try:
            r = requests.get("https://mygene.info/v3/query", params={"q": gid, "species": "human", "fields": "symbol,entrezgene,ensembl.gene", "size": 10}, timeout=30)
            r.raise_for_status()
            hits = r.json().get("hits", [])
            exact = [h for h in hits if h.get("ensembl", {}).get("gene") == gid]
            if exact and exact[0].get("entrezgene") not in (None, ""):
                result[gid] = (str(exact[0]["entrezgene"]), "")
            elif not hits:
                result[gid] = ("", "MyGene.info에서 human Entrez GeneID를 찾지 못함")
            else:
                result[gid] = ("", "MyGene.info 결과에 정확한 Ensembl ID의 Entrez GeneID가 없음")
        except Exception as exc:
            msg = f"{gid}: {repr(exc)}"
            errors.append(msg)
            result[gid] = ("", "요청 오류: " + msg)
    with open(OUTPUT, "w", encoding="utf-8-sig", newline="") as f:
        fields = ["symbol", "ensembl_id", "entrez_geneid", "species", "source", "lookup_date", "failure_reason"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        for row in rows:
            entrez, reason = result[row["gene_id"]]
            w.writerow({"symbol": row.get("symbol", ""), "ensembl_id": row["gene_id"], "entrez_geneid": entrez, "species": "human", "source": "MyGene.info v3 REST API", "lookup_date": today, "failure_reason": reason})
    with open(ERROR_LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(errors) + ("\n" if errors else "No request errors recorded.\n"))
    resolved = sum(bool(v[0]) for v in result.values())
    print(f"total={len(rows)}")
    print(f"resolved={resolved}")
    print(f"unresolved={len(rows)-resolved}")
    print(f"created={OUTPUT}")

if __name__ == "__main__":
    main()
