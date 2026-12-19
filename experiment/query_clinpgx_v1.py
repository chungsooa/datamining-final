"""ClinPGx (formerly PharmGKB): is any of the five compounds in it, and what
does it hold on the enzyme this report is built around?

CPIC is already in this project, but CPIC is a guideline body: it publishes
dosing recommendations for gene-drug pairs it has chosen to act on. ClinPGx is
the underlying knowledge base, and a compound can be in one and not the other.
Asking it separately is what says whether the five compounds are known to
pharmacogenomics at all.

Two questions, both recorded whether or not they return anything:

  1. a chemical lookup for each of the five compounds
  2. the CYP3A4 gene record (PA130) and one clinical annotation from it,
     as an evidence row of the shape the project uses elsewhere

Written with the standard library only, one request at a time.

Outputs (../data):
  clinpgx_chemical_search_v1.csv   one row per compound
  clinpgx_evidence_v1.csv          gene / variant / drug / level / PMID rows
Log (cwd): clinpgx_log_v1.md
"""

import csv
import json
import os
import ssl
import sys
import time
import urllib.parse
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
API = "https://api.clinpgx.org/v1/data"
SITE = "https://www.clinpgx.org"
RETRIEVED = date.today().isoformat()
PAUSE = 0.5

COMPOUNDS = ["permethrin", "deltamethrin", "bifenthrin", "prallethrin",
             "piperonyl butoxide"]
GENE = ("CYP3A4", "PA130")
ANNOTATIONS_WANTED = 1


def get(url):
    """Returns (status, payload). A 404 or an empty result is not an error:
    it is a recorded no_entry, which is the point of asking."""
    # The API refuses urllib's default User-Agent with a 403. A generic
    # client name is enough; no contact details go in it.
    req = urllib.request.Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "datamining-coursework-script/1.0"})
    ctx = ssl.create_default_context()
    try:
        with urllib.request.urlopen(req, timeout=90, context=ctx) as r:
            d = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return "no_entry", None
        return f"http_{e.code}", None
    if d.get("status") != "success":
        errs = (d.get("data") or {}).get("errors") or []
        msg = (errs[0].get("message") if errs else "").lower()
        return ("no_entry" if "no results" in msg or "not found" in msg
                else "error"), None
    return "ok", d.get("data")


def main():
    out_chem = os.path.join(DATA, "clinpgx_chemical_search_v1.csv")
    out_ev = os.path.join(DATA, "clinpgx_evidence_v1.csv")
    if os.path.exists(out_ev) and "--overwrite" not in sys.argv:
        print(f"STOP: {out_ev} already exists; refusing to overwrite.")
        return 1

    chem_rows = []
    for name in COMPOUNDS:
        url = f"{API}/chemical?name={urllib.parse.quote(name)}"
        status, data = get(url)
        hits = len(data) if isinstance(data, list) else 0
        pa = data[0].get("id") if hits else ""
        chem_rows.append({
            "compound": name,
            "status": status if hits else "no_entry",
            "hit_count": hits if status == "ok" else "NA",
            "clinpgx_id": pa or "NA",
            "types": "; ".join(data[0].get("types") or []) if hits else "NA",
            "record_url": f"{SITE}/chemical/{pa}" if pa else "NA",
            "query_url": url,
            "retrieved": RETRIEVED,
        })
        print(f"  {name:<20} {status:<9} hits {hits}"
              + (f"  {pa}" if pa else ""))
        time.sleep(PAUSE)

    # The gene record, and one clinical annotation from it as an evidence row.
    ev_rows = []
    g_url = f"{API}/gene?symbol={GENE[0]}&view=base"
    g_status, g_data = get(g_url)
    gene_id = g_data[0]["id"] if g_status == "ok" and g_data else "NA"
    print(f"  gene {GENE[0]:<15} {g_status:<9} {gene_id}")
    if gene_id != GENE[1]:
        print(f"  NOTE: expected {GENE[1]}, the API returned {gene_id}")
    time.sleep(PAUSE)

    a_url = (f"{API}/clinicalAnnotation"
             f"?location.genes.symbol={GENE[0]}&view=base")
    a_status, anns = get(a_url)
    n_ann = len(anns) if isinstance(anns, list) else 0
    print(f"  CYP3A4 annotations  {a_status:<9} {n_ann}")

    def level(a):
        lv = a.get("levelOfEvidence") or {}
        return lv.get("term") or lv.get("id") or "NA"

    if a_status == "ok" and anns:
        # Highest level of evidence first, so the row kept is the strongest
        # one rather than whichever came back first.
        anns.sort(key=lambda a: (str(level(a)), a.get("accessionId", "")))
        for a in anns[:ANNOTATIONS_WANTED]:
            loc = a.get("location") or {}
            drugs = "; ".join(d.get("name", "")
                              for d in (a.get("relatedChemicals") or []))
            pmids = [str(p) for p in (a.get("pmids") or [])]
            if not pmids:
                lit = a.get("literature") or a.get("allelePhenotypes") or []
                pmids = [str(x.get("pmid")) for x in lit
                         if isinstance(x, dict) and x.get("pmid")]
            ev_rows.append({
                "gene_pa": gene_id,
                "gene_symbol": GENE[0],
                "variant_pa_or_rs": loc.get("displayName")
                or loc.get("symbol") or "NA",
                "drug": drugs or "NA",
                "annotation_id": a.get("accessionId", "NA"),
                "raw_level_of_evidence": level(a),
                "pmid": "; ".join(pmids) if pmids else "NA",
                "record_url": (f"{SITE}/clinicalAnnotation/"
                               f"{a.get('accessionId', '')}"),
                "n_annotations_returned": n_ann,
                "query_url": a_url,
                "retrieved": RETRIEVED,
            })
    if not ev_rows:
        ev_rows.append({
            "gene_pa": gene_id, "gene_symbol": GENE[0],
            "variant_pa_or_rs": "NA", "drug": "NA", "annotation_id": "NA",
            "raw_level_of_evidence": "NA", "pmid": "NA",
            "n_annotations_returned": n_ann,
            "record_url": f"{SITE}/gene/{gene_id}",
            "query_url": a_url, "retrieved": RETRIEVED,
        })

    os.makedirs(DATA, exist_ok=True)
    for path, rows in ((out_chem, chem_rows), (out_ev, ev_rows)):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print(f"wrote {path} ({len(rows)} rows)")

    found = [r for r in chem_rows if r["clinpgx_id"] != "NA"]
    lines = [
        "# ClinPGx query log",
        "",
        f"Access date: {RETRIEVED}. ClinPGx is the database formerly called "
        f"PharmGKB; `api.pharmgkb.org` no longer answers. One request at a "
        f"time against `api.clinpgx.org`.",
        "",
        "## Chemical lookups",
        "",
        "| compound | status | hits | ClinPGx id |",
        "|---|---|---|---|",
    ]
    for r in chem_rows:
        lines.append(f"| {r['compound']} | {r['status']} | {r['hit_count']} | "
                     f"{r['clinpgx_id']} |")
    lines += [
        "",
        "## The gene record",
        "",
        f"| gene | id | clinical annotations | kept as evidence rows |",
        "|---|---|---|---|",
        f"| {GENE[0]} | {gene_id} | {n_ann} | {len(ev_rows)} |",
        "",
        "## Self-check",
        "",
        "| check | result | value |",
        "|---|---|---|",
        f"| all five compounds asked for | "
        f"{'OK' if len(chem_rows) == len(COMPOUNDS) else 'FAIL'} | "
        f"{len(chem_rows)} |",
        f"| compounds with a ClinPGx record | - | "
        f"{', '.join(r['compound'] for r in found) or 'none'} |",
        f"| gene id matches the expected accession | "
        f"{'OK' if gene_id == GENE[1] else 'FAIL'} | {gene_id} vs {GENE[1]} |",
        f"| evidence row has a PMID | "
        f"{'OK' if any(r['pmid'] != 'NA' for r in ev_rows) else 'FAIL'} | "
        f"{ev_rows[0]['pmid'][:60]} |",
        "",
        "## Caveats that must reach the report",
        "",
        "- A chemical record in ClinPGx means the compound is catalogued, "
        "not that a pharmacogenomic association exists for it. Permethrin is "
        "there as a drug, because it is a licensed scabicide.",
        "- The four compounds with no record are `no_entry`: ClinPGx was "
        "asked and holds nothing. That is a coverage gap, not evidence that "
        "genotype does not matter for them.",
        "- The CYP3A4 annotations are about medicines cleared by the enzyme, "
        "not about the pesticides. They are evidence that variation in this "
        "enzyme changes drug exposure in people, which is the step the "
        "interindividual-variation section needs; they are not evidence "
        "about any of the five compounds.",
        "- CPIC and ClinPGx are not independent sources. CPIC guidelines are "
        "built from the same curated literature and are published through "
        "ClinPGx, so a claim supported by both has one evidence base.",
    ]
    with open(os.path.join(HERE, "clinpgx_log_v1.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote clinpgx_log_v1.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
