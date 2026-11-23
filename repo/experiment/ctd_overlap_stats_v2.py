import csv
import gzip
import hashlib
import math
import os
import traceback
from collections import defaultdict
from datetime import date

CTD = "CTD_chem_gene_ixns.csv.gz"
CHEM_FIRST = "ctd_chemical_first_v4.csv"
UNION = "union_gene_ids_v1.csv"
OUT_STATS = "ctd_overlap_stats_v2.csv"
OUT_PAIR = "ctd_pair_shared_genes_v2.csv"
OUT_MD = "ctd_overlap_stats_v2.md"
OUT_ERRORS = "ctd_overlap_errors_v2.log"
TODAY = date.today().isoformat()
TARGETS = {"prallethrin": "23031-36-9", "permethrin": "52645-53-1", "piperonyl butoxide": "51-03-6", "decamethrin": "52820-00-5", "bifenthrin": "82657-04-3"}
PAIR_TARGETS = ["permethrin", "piperonyl butoxide", "decamethrin", "bifenthrin"]
HEADER = ["ChemicalName", "ChemicalID", "CasRN", "GeneSymbol", "GeneID", "GeneForms", "Organism", "OrganismID", "Interaction", "InteractionActions", "PubMedIDs"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def fisher_tail(k, nchem, ntest, universe):
    hi = min(nchem, ntest)
    denom = math.comb(universe, ntest)
    return sum(math.comb(nchem, x) * math.comb(universe - nchem, ntest - x) for x in range(k, hi + 1)) / denom


def bh(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values); running = 1.0; m = len(values)
    for rank, idx in reversed(list(enumerate(order, 1))):
        running = min(running, values[idx] * m / rank); out[idx] = running
    return out


def main():
    outputs = [OUT_STATS, OUT_PAIR, OUT_MD, OUT_ERRORS]
    existing = [p for p in outputs if os.path.exists(p)]
    if existing:
        raise FileExistsError("Refusing to overwrite existing output(s): " + ", ".join(existing))
    with open(UNION, encoding="utf-8-sig", newline="") as f:
        union_rows = list(csv.DictReader(f))
    test_sets = {
        "protein_coding_24": {r["entrez_geneid"].strip() for r in union_rows if r.get("gene_type") == "protein-coding" and r.get("entrez_geneid", "").strip()},
        "all_entrez_resolved_47": {r["entrez_geneid"].strip() for r in union_rows if r.get("failure_type") == "resolved" and r.get("entrez_geneid", "").strip()},
    }
    symbols = {r["entrez_geneid"].strip(): r.get("symbol", "") for r in union_rows if r.get("entrez_geneid", "").strip()}
    records = []
    with gzip.open(CTD, "rt", encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f):
            if row and not row[0].startswith("#") and len(row) >= 11:
                records.append(dict(zip(HEADER, row)))
    all_genes = {r["GeneID"] for r in records if r["GeneID"]}
    human_genes = {r["GeneID"] for r in records if r["GeneID"] and r["Organism"] == "Homo sapiens"}
    with open(CHEM_FIRST, encoding="utf-8-sig", newline="") as f:
        chem_rows = list(csv.DictReader(f))
    chem_sets = {name: {r["gene_id"].strip() for r in chem_rows if r.get("cas_rn", "").strip() == cas and r.get("gene_id", "").strip()} for name, cas in TARGETS.items()}
    stats = []
    for universe_name, universe in [("U1_all_CTD_GeneIDs", all_genes), ("U2_Homo_sapiens_CTD_GeneIDs", human_genes)]:
        for test_name, test in test_sets.items():
            pvals = []; temp = []
            test_in = test & universe
            for chemical, genes in chem_sets.items():
                chem_in = genes & universe; k = len(chem_in & test_in); nchem = len(chem_in); ntest = len(test_in); N = len(universe)
                p = fisher_tail(k, nchem, ntest, N) if N and nchem and ntest else 1.0
                temp.append((chemical, N, len(genes), nchem, len(test), ntest, len(test - universe), k, nchem * ntest / N if N else 0.0, p)); pvals.append(p)
            for item, q in zip(temp, bh(pvals)):
                chemical, N, raw_nchem, nchem, raw_ntest, ntest, test_out, k, expected, p = item
                stats.append({"universe": universe_name, "test_set": test_name, "chemical": chemical, "universe_size": N, "chemical_gene_set_size_before_intersection": raw_nchem, "chemical_gene_set_size": nchem, "test_set_size_before_intersection": raw_ntest, "test_set_size": ntest, "test_genes_not_in_universe": test_out, "overlap_k": k, "expected_k": expected, "fisher_one_sided_p": p, "BH_adjusted_p": q})
    with open(OUT_STATS, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(stats[0])); w.writeheader(); w.writerows(stats)

    evidence = defaultdict(lambda: defaultdict(lambda: {"pmids": set(), "orgs": set(), "symbol": ""}))
    for name in ["prallethrin"] + PAIR_TARGETS:
        for r in chem_rows:
            if r.get("cas_rn", "").strip() == TARGETS[name]:
                e = evidence[name][r["gene_id"]]; e["symbol"] = r.get("gene_symbol", "") or symbols.get(r["gene_id"], ""); e["pmids"].update(x.strip() for x in r.get("pmids", "").split("|") if x.strip()); e["orgs"].add(r.get("organism", ""))
    pair_rows = []
    for other in PAIR_TARGETS:
        for gid in sorted(set(evidence["prallethrin"]) & set(evidence[other]), key=lambda x: int(x) if x.isdigit() else x):
            a, b = evidence["prallethrin"][gid], evidence[other][gid]
            pair_rows.append({"chemical_a": "prallethrin", "chemical_b": other, "gene_id": gid, "symbol": a["symbol"], "prallethrin_distinct_pmid_count": len(a["pmids"]), "other_distinct_pmid_count": len(b["pmids"]), "prallethrin_distinct_organism_count": len(a["orgs"]), "other_distinct_organism_count": len(b["orgs"]), "single_pmid_prallethrin_side": "yes" if len(a["pmids"]) == 1 else "no"})
    with open(OUT_PAIR, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pair_rows[0]) if pair_rows else ["chemical_a", "chemical_b", "gene_id", "symbol"]); w.writeheader(); w.writerows(pair_rows)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(f"# CTD overlap statistics v2 (exploratory)\n\nAccess date: {TODAY}\n\nCTD SHA-256: `{sha256(CTD)}`\n\n")
        f.write(f"U1 all distinct CTD GeneIDs: {len(all_genes)}\nU2 distinct GeneIDs with Organism == Homo sapiens: {len(human_genes)}\n\n")
        f.write("All results are exploratory overlap tests. They do not establish synergy, causation, or biological effect.\n\n")
        f.write("## Overlap results\n\n| universe | chemical | overlap k | expected k | p | BH p |\n|---|---|---:|---:|---:|---:|\n")
        for r in stats: f.write(f"| {r['universe']} / {r['test_set']} | {r['chemical']} | {r['overlap_k']} | {float(r['expected_k']):.4f} | {float(r['fisher_one_sided_p']):.6g} | {float(r['BH_adjusted_p']):.6g} |\n")
        f.write("\nDeltamethrin (CAS 52918-63-5) was not included in v2 because it has 0 CTD records.\n\n## Pair-level shared genes\n\n")
        for other in PAIR_TARGETS: f.write(f"- prallethrin vs {other}: {sum(r['chemical_b']==other for r in pair_rows)} shared genes\n")
        f.write("\nPair-level evidence counts distinct PMIDs and distinct organisms. No synergy or causation interpretation is made.\n")
    with open(OUT_ERRORS, "w", encoding="utf-8") as f: f.write("No errors recorded.\n")
    print("universe | chemical | overlap k | expected k | p | BH p")
    for r in stats: print(r["universe"], "|", r["chemical"], "|", r["overlap_k"], "|", f"{r['expected_k']:.4f}", "|", f"{r['fisher_one_sided_p']:.6g}", "|", f"{r['BH_adjusted_p']:.6g}")
    print("pair shared rows:", len(pair_rows))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        with open(OUT_ERRORS, "w", encoding="utf-8") as f: f.write(traceback.format_exc())
        raise
