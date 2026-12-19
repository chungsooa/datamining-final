"""What did each PubChem assay actually measure, and what does "Active" mean?

The combination argument used to read: piperonyl butoxide and bifenthrin both
have Active records on CYP3A4, therefore they share a clearance route. That
conflates three different experiments. A CYP3A4 *antagonist* assay scores a
compound Active when it **inhibits** the enzyme. A HepaRG or CellzDirect gene
expression assay scores it Active when it **induces** the enzyme. Neither one
asks whether the compound is a **substrate** of it.

The synergist mechanism this project proposes needs two different roles: one
compound inhibits the enzyme, the other is cleared by it. Two inhibitors of
the same enzyme are not that relationship. So every record is classified here
by what its assay measured, before any pair is argued for.

The classification is by assay name, which is the only field PubChem gives
that says what was done. Every name is matched against the rules below; a
name that matches nothing is written as `unclassified` and counted in the log
rather than quietly folded into another class.

Input  (../data): pubchem_cyp_assays_v1.csv
Outputs (../data): pubchem_assay_roles_v1.csv, pubchem_role_summary_v1.csv
Log (cwd): assay_roles_log_v1.md

    python3 classify_assay_roles_v1.py [--overwrite]
"""

import csv
import io
import os
import re
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
NA = "NA"

OUT_RECORDS = "pubchem_assay_roles_v1.csv"
OUT_SUMMARY = "pubchem_role_summary_v1.csv"

# (regex on the assay name, endpoint, what an Active record means,
#  does the assay test substrate status?)
#
# Order matters: the first rule that matches wins, so the specific
# "Inhibitors and Substrates" screen is tested before the generic
# inhibition rule.
RULES = [
    (r"inhibitors and substrates",
     "enzyme_inhibition_or_substrate_turnover",
     "the compound changed the assay signal, which this screen cannot "
     "separate into inhibition and substrate turnover",
     "ambiguous"),
    (r"antagonis|inhibition assay",
     "enzyme_or_receptor_inhibition",
     "the compound inhibited the enzyme or blocked the receptor",
     "no"),
    (r"nvs_adme_h",
     "enzyme_activity_inhibition",
     "the compound reduced the enzyme's activity in a cell-free assay",
     "no"),
    (r"gene expression assay|life technologies and expression analysis",
     "enzyme_induction_gene_expression",
     "the compound increased or decreased the enzyme's mRNA in hepatocytes",
     "no"),
    (r"induction through human pregnane x receptor",
     "enzyme_induction_via_pxr",
     "the compound induced CYP3A4 through PXR",
     "no"),
    (r"activators of cytochrome",
     "enzyme_activation",
     "the compound increased the enzyme's activity",
     "no"),
    (r"agonis|activation by small molecules|activators of the human pregnane|"
     r"attagene|atg_",
     "receptor_agonism",
     "the compound activated the nuclear receptor",
     "no"),
    (r"binding affinity|nuclear receptor binding assay",
     "receptor_binding",
     "the compound bound the receptor; binding alone does not say whether it "
     "activates or blocks it",
     "no"),
    (r"mdr1-selective",
     "transporter_cell_viability",
     "the compound was selectively toxic to the transporter-expressing line",
     "no"),
]


def read(name):
    path = os.path.join(DATA, name)
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def classify(assay_name):
    low = (assay_name or "").lower()
    for pattern, endpoint, meaning, substrate in RULES:
        if re.search(pattern, low):
            return endpoint, meaning, substrate
    return "unclassified", NA, NA


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main():
    existing = [n for n in (OUT_RECORDS, OUT_SUMMARY)
                if os.path.exists(os.path.join(DATA, n))]
    if existing and "--overwrite" not in sys.argv:
        print("STOP: these outputs already exist; refusing to overwrite:")
        for n in existing:
            print("  " + n)
        print("Re-run with --overwrite if that is what you intend.")
        return 1

    rows = read("pubchem_cyp_assays_v1.csv")

    out_rows = []
    unclassified = set()
    for r in rows:
        endpoint, meaning, substrate = classify(r.get("assay_name"))
        if endpoint == "unclassified":
            unclassified.add((r.get("assay_name") or "")[:120])
        out_rows.append({
            "compound_name": r.get("compound_name", NA),
            "target_gene_symbol": r.get("target_gene_symbol", NA),
            "activity_outcome": r.get("activity_outcome", NA),
            "assay_endpoint": endpoint,
            "active_means": meaning,
            "tests_substrate_status": substrate,
            "activity_name": r.get("activity_name") or NA,
            "activity_value": r.get("activity_value") or NA,
            "activity_units": r.get("activity_units") or NA,
            "aid": r.get("aid", NA),
            "assay_name": r.get("assay_name", NA),
        })

    # compound x target x endpoint
    buckets = defaultdict(lambda: {"Active": 0, "Inactive": 0, "other": 0,
                                   "vals": [], "names": set(), "sub": set()})
    for r in out_rows:
        key = (r["compound_name"], r["target_gene_symbol"],
               r["assay_endpoint"])
        b = buckets[key]
        outcome = (r["activity_outcome"] or "").title()
        if outcome in ("Active", "Inactive"):
            b[outcome] += 1
        else:
            b["other"] += 1
        b["sub"].add(r["tests_substrate_status"])
        if outcome == "Active":
            v = fnum(r["activity_value"])
            if v is not None:
                b["vals"].append(v)
                b["names"].add(r["activity_name"])

    sum_rows = []
    for key in sorted(buckets):
        c, g, e = key
        b = buckets[key]
        vals = b["vals"]
        sum_rows.append({
            "compound_name": c, "target_gene_symbol": g, "assay_endpoint": e,
            "active_records": b["Active"], "inactive_records": b["Inactive"],
            "other_outcome_records": b["other"],
            "min_active_value": f"{min(vals):g}" if vals else NA,
            "max_active_value": f"{max(vals):g}" if vals else NA,
            "value_units": "uM" if vals else NA,
            "readouts_behind_the_range": "; ".join(sorted(b["names"])) or NA,
            "tests_substrate_status": "; ".join(sorted(b["sub"])),
        })

    # ---- validation, printed before anything is written ------------------
    by_endpoint = defaultdict(int)
    for r in out_rows:
        by_endpoint[r["assay_endpoint"]] += 1
    print("validation")
    print(f"  records read                {len(rows)}")
    print(f"  records classified          {len(out_rows)}")
    print(f"  distinct assay names        {len({r['assay_name'] for r in rows})}")
    print(f"  unclassified assay names    {len(unclassified)}")
    for e in sorted(by_endpoint):
        print(f"    {e:<42} {by_endpoint[e]}")
    subs = {r["compound_name"] for r in out_rows
            if r["tests_substrate_status"] == "yes"}
    print(f"  compounds with an assay that tests substrate status  "
          f"{sorted(subs) if subs else 'none'}")

    def write(name, rows_):
        path = os.path.join(DATA, name)
        with io.open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows_[0].keys()))
            w.writeheader()
            w.writerows(rows_)

    write(OUT_RECORDS, out_rows)
    write(OUT_SUMMARY, sum_rows)
    print(f"\nwrote {OUT_RECORDS}, {OUT_SUMMARY}")

    # ---- log --------------------------------------------------------------
    cyp3a4 = [r for r in sum_rows if r["target_gene_symbol"] == "CYP3A4"]
    with io.open(os.path.join(HERE, "assay_roles_log_v1.md"), "w",
                 encoding="utf-8") as f:
        f.write("# Assay roles log v1\n\n")
        f.write("Every PubChem record in `pubchem_cyp_assays_v1.csv` "
                "classified by what its assay measured. The classification "
                "is by assay name, the only field that says what was done.\n\n")
        f.write("## Self-checks\n\n")
        f.write("| check | value | result |\n|---|---|---|\n")
        f.write(f"| records read | {len(rows)} | - |\n")
        f.write(f"| records classified | {len(out_rows)} | "
                f"{'PASS' if len(out_rows) == len(rows) else 'FAIL'} |\n")
        f.write(f"| assay names matching no rule | {len(unclassified)} | "
                f"{'PASS' if not unclassified else 'CHECK'} |\n")
        f.write(f"| assays that test substrate status | "
                f"{len(subs)} compounds | "
                f"{'CHECK' if not subs else 'PASS'} |\n\n")
        if unclassified:
            f.write("Assay names matching no rule:\n\n")
            for n in sorted(unclassified):
                f.write(f"- `{n}`\n")
            f.write("\n")
        f.write("## Records per endpoint\n\n")
        f.write("| endpoint | records |\n|---|---|\n")
        for e in sorted(by_endpoint):
            f.write(f"| {e} | {by_endpoint[e]} |\n")
        f.write("\n## CYP3A4, by compound and endpoint\n\n")
        f.write("| compound | endpoint | Active | Inactive | range (uM) |\n")
        f.write("|---|---|---|---|---|\n")
        for r in cyp3a4:
            rng = (f"{r['min_active_value']}-{r['max_active_value']}"
                   if r["min_active_value"] != NA else NA)
            f.write(f"| {r['compound_name']} | {r['assay_endpoint']} | "
                    f"{r['active_records']} | {r['inactive_records']} | "
                    f"{rng} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write("1. **No assay in this collection tests substrate status.** "
                "The one screen whose title mentions substrates, *qHTS Assay "
                "for Inhibitors and Substrates of Cytochrome P450 3A4*, "
                "reports a single activity outcome and cannot be separated "
                "into the two. Whether a pyrethroid is a substrate of CYP3A4 "
                "is therefore **not measured anywhere in this project**; the "
                "only support for it is indexed literature, and it must be "
                "reported as literature.\n")
        f.write("2. **Active means different things in different rows.** On "
                "an antagonist assay it means the compound inhibited the "
                "enzyme; on a gene-expression assay it means the compound "
                "changed how much enzyme the cell made. Counting the two "
                "together, as an earlier version of the combination argument "
                "did, produces a number that means nothing.\n")
        f.write("3. **Inactive on an inhibition assay does not mean the "
                "compound is unaffected by the enzyme.** It means the "
                "compound did not inhibit it. A substrate is expected to be "
                "Inactive on an inhibition screen, so an Inactive record is "
                "consistent with a substrate role rather than evidence "
                "against one.\n")
        f.write("4. ChEMBL's curated metabolism tables "
                "(`chembl_metabolism_v1.csv`, "
                "`chembl_cyp_metabolism_v1.csv`) contain **no record for any "
                "of the five study compounds**, so no curated substrate "
                "annotation exists for them in this project either.\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
