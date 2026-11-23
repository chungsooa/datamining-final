import csv
import gzip
import hashlib
import math
import os
from collections import defaultdict
from datetime import date

CTD = "CTD_chem_gene_ixns.csv.gz"
CHEM_FIRST = "ctd_chemical_first_v4.csv"
UNION = "union_gene_ids_v1.csv"
OUT_STATS = "ctd_overlap_stats_v1.csv"
OUT_PAIR = "ctd_pair_shared_genes_v1.csv"
OUT_MD = "ctd_overlap_stats_v1.md"
TODAY = date.today().isoformat()
TARGETS = {"prallethrin": "23031-36-9", "permethrin": "52645-53-1", "piperonyl butoxide": "51-03-6", "deltamethrin": "52918-63-5", "bifenthrin": "82657-04-3"}
PAIR_TARGETS = ["permethrin", "piperonyl butoxide", "decamethrin", "bifenthrin"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def fisher_tail(k, nchem, ntest, universe):
    lo = max(0, nchem + ntest - universe)
    hi = min(nchem, ntest)
    denom = math.comb(universe, ntest)
    return sum(math.comb(nchem, x) * math.comb(universe - nchem, ntest - x) for x in range(k, hi + 1)) / denom


def bh_adjust(values):
    order = sorted(range(len(values)), key=lambda i: values[i])
    out = [0.0] * len(values)
    running = 1.0
    m = len(values)
    for rank, idx in reversed(list(enumerate(order, start=1))):
        running = min(running, values[idx] * m / rank)
        out[idx] = running
    return out


def main():
    outputs = [OUT_STATS, OUT_PAIR, OUT_MD]
    existing = [x for x in outputs if os.path.exists(x)]
    if existing:
        raise FileExistsError("Refusing to overwrite: " + ", ".join(existing))
    with open(UNION, encoding="utf-8-sig", newline="") as f:
        union_rows = list(csv.DictReader(f))
    protein = {r["entrez_geneid"].strip() for r in union_rows if r.get("gene_type") == "protein-coding" and r.get("entrez_geneid", "").strip()}
    all_resolved = {r["entrez_geneid"].strip() for r in union_rows if r.get("failure_type") == "resolved" and r.get("entrez_geneid", "").strip()}
    symbol_by_id = {r["entrez_geneid"].strip(): r.get("symbol", "") for r in union_rows if r.get("entrez_geneid", "").strip()}

    universe = set()
    with gzip.open(CTD, "rt", encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f):
            if row and not row[0].startswith("#") and len(row) >= 11 and row[4].strip():
                universe.add(row[4].strip())
    with open(CHEM_FIRST, encoding="utf-8-sig", newline="") as f:
        chem_rows = list(csv.DictReader(f))

    chem_genes = {}
    evidence = defaultdict(lambda: defaultdict(lambda: {"pmids": set(), "organisms": set(), "symbol": ""}))
    for name, cas in TARGETS.items():
        rows = [r for r in chem_rows if r.get("cas_rn", "").strip() == cas]
        chem_genes[name] = {r["gene_id"].strip() for r in rows if r.get("gene_id", "").strip()}
        for r in rows:
            gid = r["gene_id"].strip()
            e = evidence[name][gid]
            e["symbol"] = r.get("gene_symbol", "")
            e["pmids"].update(x.strip() for x in r.get("pmids", "").split("|") if x.strip())
            e["organisms"].add(r.get("organism", ""))

    stat_rows = []
    for test_name, test_set in [("protein_coding_24", protein), ("all_entrez_resolved_47", all_resolved)]:
        pvals = []
        temp = []
        for chemical, genes in chem_genes.items():
            k = len(genes & test_set); nchem = len(genes); ntest = len(test_set); N = len(universe)
            expected = nchem * ntest / N if N else math.nan
            p = fisher_tail(k, nchem, ntest, N) if N and nchem and ntest else 1.0
            pvals.append(p); temp.append((chemical, nchem, ntest, k, expected, p))
        adjusted = bh_adjust(pvals)
        for (chemical, nchem, ntest, k, expected, p), q in zip(temp, adjusted):
            stat_rows.append({"analysis": "exploratory_overlap", "test_set": test_name, "chemical": chemical, "chemical_gene_set_size": nchem, "test_set_size": ntest, "universe_size": len(universe), "overlap_k": k, "expected_k": expected, "fisher_one_sided_p": p, "BH_adjusted_p": q})
    with open(OUT_STATS, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(stat_rows[0])); w.writeheader(); w.writerows(stat_rows)

    pair_rows = []
    for other in PAIR_TARGETS:
        shared = chem_genes["prallethrin"] & chem_genes[other]
        for gid in sorted(shared, key=lambda x: int(x) if x.isdigit() else x):
            left, right = evidence["prallethrin"][gid], evidence[other][gid]
            pair_rows.append({"chemical_a": "prallethrin", "chemical_b": other, "gene_id": gid, "symbol": left["symbol"] or symbol_by_id.get(gid, ""), "prallethrin_distinct_pmid_count": len(left["pmids"]), "other_distinct_pmid_count": len(right["pmids"]), "prallethrin_distinct_organism_count": len(left["organisms"]), "other_distinct_organism_count": len(right["organisms"]), "single_pmid_prallethrin_side": "yes" if len(left["pmids"]) == 1 else "no"})
    pair_fields = list(pair_rows[0]) if pair_rows else ["chemical_a", "chemical_b", "gene_id", "symbol", "prallethrin_distinct_pmid_count", "other_distinct_pmid_count", "prallethrin_distinct_organism_count", "other_distinct_organism_count", "single_pmid_prallethrin_side"]
    with open(OUT_PAIR, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=pair_fields); w.writeheader(); w.writerows(pair_rows)

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write(f"# CTD overlap statistics (exploratory)\n\nAccess date: {TODAY}\n\nCTD SHA-256: `{sha256(CTD)}`\n\n")
        f.write(f"CTD universe: {len(universe)} distinct GeneIDs\n\nProtein-coding Entrez test set: {len(protein)}; all Entrez-resolved sensitivity set: {len(all_resolved)}.\n\n")
        f.write("All tests are exploratory overlap tests. They do not establish synergy, causation, or biological effect.\n\n")
        f.write("## Overlap results\n\n| test set | chemical | n chemical genes | n test genes | overlap k | expected k | Fisher one-sided p | BH adjusted p |\n|---|---|---:|---:|---:|---:|---:|---:|\n")
        for r in stat_rows: f.write(f"| {r['test_set']} | {r['chemical']} | {r['chemical_gene_set_size']} | {r['test_set_size']} | {r['overlap_k']} | {float(r['expected_k']):.4f} | {float(r['fisher_one_sided_p']):.6g} | {float(r['BH_adjusted_p']):.6g} |\n")
        f.write("\n## Pair-level shared genes\n\n")
        for other in PAIR_TARGETS: f.write(f"- prallethrin vs {other}: {sum(r['chemical_b']==other for r in pair_rows)} shared genes\n")
        f.write("\nPMID evidence is counted by distinct PMID, not by CTD row. All organism values are preserved for counting.\n")
    print("CTD universe size:", len(universe))
    for test in ["protein_coding_24", "all_entrez_resolved_47"]:
        print(test, [(r["chemical"], r["overlap_k"], r["fisher_one_sided_p"]) for r in stat_rows if r["test_set"] == test])
    print("pair shared gene rows:", len(pair_rows))


if __name__ == "__main__": main()
