"""Shared CTD target genes for every pair of the five study compounds.

Why v3 exists. `ctd_pair_shared_genes_v2.csv` was built for an earlier,
prallethrin-centred question, so it only holds the four pairs that include
prallethrin. Scoring combination candidates off that table made every
prallethrin pair look better supported than permethrin + deltamethrin, which
is an artefact of which pairs were exported, not a finding. This script builds
the full 10-pair table from `ctd_chemical_first_v4.csv`, which holds all five
compounds.

Two gene universes are reported for each pair, because they answer different
questions:

  all          every gene CTD reports for both compounds. Deltamethrin alone
               has 9,330 CTD genes, so this count is large for any pair and
               says little on its own. It is kept for completeness.
  panel        the 45 genes this project actually studies: the 24 genes
               differentially expressed in GSE251778 plus the ADME panel and
               the STRING neighbours. This is the count the report should use.

CTD's own chemical names are kept in the source file and mapped here:
  decamethrin         -> deltamethrin
  d,d-t80-prallethrin -> prallethrin

Outputs (../data):
  ctd_pair_shared_genes_v3.csv        one row per pair
  ctd_pair_shared_genes_long_v3.csv   one row per pair x shared panel gene
Logs (cwd):
  ctd_pair_shared_genes_log_v3.md
"""

import csv
import os
from collections import defaultdict
from datetime import date
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

CTD_NAME_MAP = {
    "decamethrin": "deltamethrin",
    "d,d-t80-prallethrin": "prallethrin",
}
COMPOUNDS = ["permethrin", "deltamethrin", "bifenthrin", "prallethrin",
             "piperonyl butoxide"]


def read(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    ctd = read("ctd_chemical_first_v4.csv")
    panel = sorted({r["query_symbol"] for r
                    in read("opentargets_gene_disease_v1.csv")})
    geo24 = {r["symbol"] for r in read("union_gene_ids_v1.csv")} \
        if os.path.exists(os.path.join(DATA, "union_gene_ids_v1.csv")) else set()
    psych = {r["query_symbol"] for r
             in read("opentargets_psychiatric_v1.csv")}

    genes = defaultdict(set)
    actions = defaultdict(lambda: defaultdict(set))
    pmids = defaultdict(lambda: defaultdict(set))
    unmapped = set()
    for r in ctd:
        name = (r["chemical_name"] or "").lower()
        comp = CTD_NAME_MAP.get(name, name)
        if comp not in COMPOUNDS:
            unmapped.add(name)
            continue
        sym = r["gene_symbol"]
        if not sym:
            continue
        genes[comp].add(sym)
        for a in (r["interaction_actions"] or "").split("|"):
            if a.strip():
                actions[comp][sym].add(a.strip())
        for p in (r["pmids"] or "").split("|"):
            if p.strip():
                pmids[comp][sym].add(p.strip())

    panel_set = set(panel)
    rows, long_rows = [], []
    for a, b in combinations(COMPOUNDS, 2):
        shared = genes[a] & genes[b]
        shared_panel = sorted(shared & panel_set)
        shared_geo = sorted(shared & geo24)
        shared_psych = sorted(set(shared_panel) & psych)
        rows.append({
            "compound_a": a,
            "compound_b": b,
            "ctd_genes_a": len(genes[a]),
            "ctd_genes_b": len(genes[b]),
            "shared_genes_all": len(shared),
            "shared_genes_panel": len(shared_panel),
            "shared_panel_genes": "; ".join(shared_panel),
            "shared_genes_geo24": len(shared_geo),
            "shared_geo24_genes": "; ".join(shared_geo),
            "shared_genes_psychiatric": len(shared_psych),
            "shared_psychiatric_genes": "; ".join(shared_psych),
        })
        for sym in shared_panel:
            long_rows.append({
                "compound_a": a, "compound_b": b, "symbol": sym,
                "in_geo24": "yes" if sym in geo24 else "no",
                "psychiatric_association": "yes" if sym in psych else "no",
                "actions_a": "; ".join(sorted(actions[a][sym])),
                "actions_b": "; ".join(sorted(actions[b][sym])),
                "pmid_count_a": len(pmids[a][sym]),
                "pmid_count_b": len(pmids[b][sym]),
            })

    rows.sort(key=lambda r: -r["shared_genes_panel"])
    with open(os.path.join(DATA, "ctd_pair_shared_genes_v3.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    with open(os.path.join(DATA, "ctd_pair_shared_genes_long_v3.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(long_rows[0].keys()))
        w.writeheader()
        w.writerows(long_rows)

    single_pmid = sum(1 for r in long_rows
                      if r["pmid_count_a"] == 1 or r["pmid_count_b"] == 1)
    with open("ctd_pair_shared_genes_log_v3.md", "w", encoding="utf-8") as f:
        f.write("# CTD pair shared genes log v3\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- source: `ctd_chemical_first_v4.csv` ({len(ctd)} rows)\n")
        f.write(f"- pairs: {len(rows)}  |  pair x shared panel gene rows: {len(long_rows)}\n")
        f.write(f"- study panel size: {len(panel)} genes; GSE251778 DE genes: {len(geo24)}\n\n")
        f.write("## CTD genes per compound\n\n| Compound | CTD genes | In study panel |\n|---|---|---|\n")
        for c in COMPOUNDS:
            f.write(f"| {c} | {len(genes[c])} | {len(genes[c] & panel_set)} |\n")
        f.write("\n## Shared genes per pair\n\n")
        f.write("| A | B | All | Panel | GSE251778 | Psychiatric |\n|---|---|---|---|---|---|\n")
        for r in rows:
            f.write(f"| {r['compound_a']} | {r['compound_b']} | {r['shared_genes_all']} | "
                    f"{r['shared_genes_panel']} | {r['shared_genes_geo24']} | "
                    f"{r['shared_genes_psychiatric']} |\n")
        f.write("\n## Checks\n\n| Check | Result |\n|---|---|\n")
        f.write(f"| all five compounds present in CTD export | "
                f"{'PASS' if all(genes[c] for c in COMPOUNDS) else 'FAIL'} |\n")
        f.write(f"| every pair has a row | "
                f"{'PASS' if len(rows) == 10 else 'FAIL'} |\n")
        f.write(f"| shared count never exceeds either compound's gene count | "
                f"{'PASS' if all(r['shared_genes_all'] <= min(r['ctd_genes_a'], r['ctd_genes_b']) for r in rows) else 'FAIL'} |\n")
        f.write(f"| CTD chemical names outside the five | "
                f"{', '.join(sorted(unmapped)) if unmapped else 'none'} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write("- A shared CTD gene means both compounds have a curated interaction with "
                "that gene somewhere in the literature. It does not mean the two were "
                "tested together, and it does not mean the interactions point the same "
                "way. `actions_a` and `actions_b` in the long table hold the direction "
                "CTD recorded for each side.\n")
        f.write(f"- CTD coverage is very uneven: deltamethrin has {len(genes['deltamethrin'])} "
                f"genes and prallethrin has {len(genes['prallethrin'])}. A pair involving "
                f"prallethrin therefore shares few genes because prallethrin is "
                f"under-studied, not because the compounds are unrelated. Shared-gene "
                f"counts must not be read as a measure of mechanistic similarity.\n")
        f.write(f"- {single_pmid} of {len(long_rows)} pair-gene rows rest on a single PubMed "
                f"ID on at least one side. Those are single reports.\n")
        f.write("- Rows include non-human organisms. CTD's `organism` field is kept in the "
                "source export and the species must be checked before any human claim.\n")

    print(f"pairs={len(rows)} long_rows={len(long_rows)} "
          f"single_pmid_rows={single_pmid} unmapped={sorted(unmapped)}")
    for r in rows:
        print(f"  {r['shared_genes_panel']:3d} panel  {r['compound_a']} + {r['compound_b']}"
              f"  (all {r['shared_genes_all']})")


if __name__ == "__main__":
    main()
