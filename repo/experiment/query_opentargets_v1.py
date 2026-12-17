"""Open Targets gene-disease associations via the EBI Search REST API.

Why EBI Search instead of the Open Targets GraphQL API: this project's network
allows only www.ebi.ac.uk, which mirrors the Open Targets association index.

Outputs (../data):
  opentargets_gene_disease_v1.csv   all retrieved gene-disease pairs with scores
  opentargets_psychiatric_v1.csv    pairs whose disease matches a psychiatric term
Logs (cwd):
  opentargets_log_v1.md, opentargets_errors_v1.log
"""

import csv
import json
import os
import re
import time
from datetime import date
from urllib.parse import quote
from urllib.request import Request, urlopen

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
BASE = "https://www.ebi.ac.uk/ebisearch/ws/rest/opentargets"
FIELDS = "disease_name,disease_id,association_score_overall,target_id"
UA = "Mozilla/5.0 (compatible; course-opentargets-query/1.0)"
PAGE = 100
MAX_PER_GENE = 600

# 24 GEO genes (GSE251778 MDD blood transcriptome, union_gene_ids_v1.csv)
GEO_GENES = [
    "TMEM132A", "UTS2", "G0S2", "SLC12A5", "FOSB", "ID1", "KCNJ1", "NR4A2",
    "SCGB3A1", "SCN3B", "SEMA6B", "ENTPD3", "FOSL1", "EGR3", "DDN", "KLRF2",
    "RPL3L", "KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY",
]
# xenobiotic metabolism / transport panel (pyrethroid + psychotropic drug ADME)
ADME_GENES = [
    "NR1I2", "NR1I3", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C9", "CYP2C19",
    "CYP2D6", "CYP1A2", "CES1", "CES2", "ABCB1",
]
# STRING seed neighbours worth carrying into the disease layer
NEIGHBOUR_GENES = ["TH", "SLC6A3", "PITX3", "JUN", "JUNB", "EGR1", "FOS", "SCN2A", "SCN9A"]

GENES = [(g, "GEO_24") for g in GEO_GENES]
GENES += [(g, "ADME_panel") for g in ADME_GENES]
GENES += [(g, "STRING_neighbour") for g in NEIGHBOUR_GENES]

PSYCH_TERMS = [
    "depress", "schizophren", "bipolar", "anxiety", "psychiatric", "psychosis",
    "suicide", "mood disorder", "attention deficit", "autism", "substance",
    "addiction", "alcohol", "cocaine", "opioid", "cannabis", "nicotine",
    "smoking", "neurotic", "insomnia", "sleep", "antidepressant", "citalopram",
    "escitalopram", "sertraline", "fluoxetine", "antipsychotic", "haloperidol",
    "clozapine", "parkinson", "epilep", "seizure", "neurodegener", "cognitive",
    "intelligence", "neuroticism", "well-being", "mental",
]
PSYCH_RE = re.compile("|".join(re.escape(t) for t in PSYCH_TERMS), re.IGNORECASE)

errors = []
_last = 0.0


def get_json(url):
    global _last
    wait = 0.4 - (time.monotonic() - _last)
    if wait > 0:
        time.sleep(wait)
    req = Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urlopen(req, timeout=60) as r:
            _last = time.monotonic()
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception as exc:
        _last = time.monotonic()
        errors.append(f"{url}\t{type(exc).__name__}: {exc}")
        return None


def fetch_gene(symbol):
    rows = []
    start = 0
    while start < MAX_PER_GENE:
        url = (f"{BASE}?query={quote('gene:' + symbol)}&format=json&size={PAGE}"
               f"&start={start}&fields={FIELDS}"
               f"&sort=association_score_overall:descending")
        data = get_json(url)
        if data is None:
            break
        entries = data.get("entries", [])
        if not entries:
            break
        for e in entries:
            f = e.get("fields", {})
            score = (f.get("association_score_overall") or [""])[0]
            rows.append({
                "query_symbol": symbol,
                "target_id": (f.get("target_id") or [""])[0],
                "disease_id": (f.get("disease_id") or [""])[0],
                "disease_name": (f.get("disease_name") or [""])[0],
                "association_score_overall": score,
            })
        if len(entries) < PAGE or start + PAGE >= data.get("hitCount", 0):
            break
        start += PAGE
    return rows


def write_csv(path, rows, header):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    all_rows = []
    per_gene = {}
    for symbol, group in GENES:
        rows = fetch_gene(symbol)
        for r in rows:
            r["gene_group"] = group
        per_gene[symbol] = len(rows)
        all_rows.extend(rows)
        print(f"{symbol}\t{group}\t{len(rows)}")

    header = ["query_symbol", "gene_group", "target_id", "disease_id",
              "disease_name", "association_score_overall"]
    write_csv(os.path.join(OUT_DIR, "opentargets_gene_disease_v1.csv"), all_rows, header)

    psych = [r for r in all_rows if PSYCH_RE.search(r["disease_name"])]
    write_csv(os.path.join(OUT_DIR, "opentargets_psychiatric_v1.csv"), psych, header)

    # self-check: every retrieved row must carry a parsable score and an EFO/MONDO id
    bad_score = [r for r in all_rows if not re.fullmatch(r"0(\.\d+)?|1(\.0+)?", r["association_score_overall"] or "")]
    bad_id = [r for r in all_rows if not r["disease_id"]]
    genes_with_psych = sorted({r["query_symbol"] for r in psych})

    with open("opentargets_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# Open Targets query log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- endpoint: {BASE} (EBI Search mirror of the Open Targets association index)\n")
        f.write(f"- genes queried: {len(GENES)}\n")
        f.write(f"- rows retrieved: {len(all_rows)}\n")
        f.write(f"- psychiatric/neuro rows: {len(psych)} over {len(genes_with_psych)} genes\n\n")
        f.write("## Self-check\n\n")
        f.write(f"| Check | Result | Value |\n|---|---|---|\n")
        f.write(f"| score parsable as 0-1 | {'PASS' if not bad_score else 'FAIL'} | {len(bad_score)} bad |\n")
        f.write(f"| disease id present | {'PASS' if not bad_id else 'FAIL'} | {len(bad_id)} missing |\n")
        f.write(f"| genes with >=1 row | {'PASS' if all(per_gene.values()) else 'CHECK'} | "
                f"{sum(1 for v in per_gene.values() if v)}/{len(per_gene)} |\n\n")
        f.write("## Rows per gene\n\n| Gene | Rows |\n|---|---|\n")
        for g, n in per_gene.items():
            f.write(f"| {g} | {n} |\n")
        if errors:
            f.write(f"\n## Errors\n\n{len(errors)} request(s) failed; see opentargets_errors_v1.log\n")

    if errors:
        with open("opentargets_errors_v1.log", "w", encoding="utf-8") as f:
            f.write("\n".join(errors))

    print(f"\nrows={len(all_rows)} psychiatric={len(psych)} errors={len(errors)}")


if __name__ == "__main__":
    main()
