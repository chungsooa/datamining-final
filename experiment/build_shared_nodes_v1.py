"""Shared nodes between chemical pairs, and the same question answered three
different ways.

This replaces the earlier pair analysis, which had two faults that the
project's own rules catch:

  1. It joined genes by symbol. CTD's export mixes species, so symbol joining
     silently merges human ABCB1 (Entrez 5243) with mouse Abcb1b (18669).
     Everything here joins on Entrez ID, and species is a column, never a
     thing to be pooled.
  2. It ranked pairs on a count that came from one database. A ranking built
     on a single source cannot be distinguished from that source's coverage,
     so this script refuses to rank in that case and says so.

Three methods answer "which pair is most likely to interact":

  method 1  shared gene count      simple intersection size
  method 2  Jaccard similarity     intersection / union, which removes the
                                   advantage a heavily studied chemical gets
  method 3  shared pathway count   the comparison lifted from genes to KEGG
                                   and Reactome pathways

The point is not to pick a winner but to see whether the answer survives a
change of method.

Inputs (../data): ctd_chemical_first_v4.csv, kegg_gene_pathways_v1.csv,
  reactome_enrichment_*_v1.csv, union_gene_ids_v1.csv
Outputs (../data):
  chemical_node_sets_v1.csv   one row per chemical x node
  pair_shared_nodes_v1.csv    one row per pair
  method_comparison_v1.csv    the three rankings side by side
Logs (cwd):
  method_notes_v1.md
"""

import csv
import os
import sys
from collections import defaultdict
from datetime import date
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

PRIMARY_SPECIES = "Homo sapiens"
NA = "NA"

# CTD's own chemical names, mapped to the names this project uses.
NAME_MAP = {"decamethrin": "deltamethrin", "d,d-t80-prallethrin": "prallethrin"}

OUTPUTS = ["chemical_node_sets_v1.csv", "pair_shared_nodes_v1.csv",
           "method_comparison_v1.csv"]


def read(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows, fallback):
    header = list(rows[0].keys()) if rows else fallback
    with open(os.path.join(DATA, name), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def rank_of(values, keys):
    """Competition ranking, ties sharing a rank. Returns key -> rank, and the
    set of keys that are tied with at least one other key."""
    order = sorted(keys, key=lambda k: -values[k] if values[k] is not None else 1)
    ranks, tied = {}, set()
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            ranks[k] = i + 1
            if j > i:
                tied.add(k)
        i = j + 1
    return ranks, tied


def main():
    # Rule: do not overwrite. Finish in memory, then write once.
    existing = [n for n in OUTPUTS if os.path.exists(os.path.join(DATA, n))]
    if existing and "--overwrite" not in sys.argv:
        print("STOP: these outputs already exist; refusing to overwrite:")
        for n in existing:
            print("  " + n)
        print("Re-run with --overwrite if that is what you intend.")
        return 1

    ctd = read("ctd_chemical_first_v4.csv")
    kegg = read("kegg_gene_pathways_v1.csv")
    union = read("union_gene_ids_v1.csv")
    reactome = []
    for s in ("geo_24_all", "geo_17_nonY", "adme_panel", "string_neighbour"):
        reactome += read(f"reactome_enrichment_{s}_v1.csv")
    hierarchy = read("reactome_pathway_hierarchy_v1.csv")

    # ---- symbol -> Entrez crosswalk, built only from files that carry both --
    sym2entrez = {}
    for r in kegg:
        if r.get("symbol") and r.get("entrez"):
            sym2entrez[r["symbol"].strip().upper()] = r["entrez"].strip()
    for r in union:
        if r.get("symbol") and r.get("entrez_geneid", "").strip():
            sym2entrez.setdefault(r["symbol"].strip().upper(),
                                  r["entrez_geneid"].strip())
    for r in ctd:
        if r.get("organism") == PRIMARY_SPECIES and r.get("gene_symbol") \
                and r.get("gene_id"):
            sym2entrez.setdefault(r["gene_symbol"].strip().upper(),
                                  r["gene_id"].strip())

    # ---- gene nodes, joined on Entrez and kept per species ----------------
    # Two different counts, kept apart on purpose:
    #   genes[c]    distinct Entrez gene ids  -> the node set
    #   records[c]  CTD rows                  -> how much evidence there is
    # One gene can carry several CTD rows (different interaction types or
    # different papers), so the two numbers are not interchangeable and the
    # report must say which one it means.
    genes = defaultdict(set)              # chemical -> {entrez} (primary species)
    records = defaultdict(int)            # chemical -> CTD rows (primary species)
    genes_other = defaultdict(set)        # chemical -> {entrez} (other species)
    records_other = defaultdict(int)
    gene_label = {}
    pmids = defaultdict(lambda: defaultdict(set))   # chemical -> entrez -> pmids
    species_seen = defaultdict(set)
    for r in ctd:
        name = (r.get("chemical_name") or "").strip().lower()
        chem = NAME_MAP.get(name, name)
        eid = (r.get("gene_id") or "").strip()
        if not chem or not eid:
            continue
        org = (r.get("organism") or "").strip()
        species_seen[chem].add(org)
        if org == PRIMARY_SPECIES:
            genes[chem].add(eid)
            records[chem] += 1
            gene_label[eid] = (r.get("gene_symbol") or "").strip()
            for p in (r.get("pmids") or "").split("|"):
                if p.strip():
                    pmids[chem][eid].add(p.strip())
        else:
            genes_other[chem].add(eid)
            records_other[chem] += 1

    chemicals = sorted(genes)

    # ---- pathway nodes ----------------------------------------------------
    kegg_by_entrez = defaultdict(set)
    kegg_name = {}
    for r in kegg:
        e = (r.get("entrez") or "").strip()
        p = (r.get("pathway_id") or "").strip()
        if e and p:
            kegg_by_entrez[e].add(p)
            kegg_name[p] = r.get("pathway_name", "")
    # Reactome pathways nest: "NGF-stimulated transcription" sits inside
    # "Nuclear Events", which sits inside "Signal Transduction". Counting all
    # three as three shared pathways counts one fact three times, which
    # attempt_log.md row 18 records as a defect. Each significant pathway is
    # therefore collapsed to its top-level pathway before anything is counted.
    # The nested count is kept beside it so the change is visible rather than
    # silent.
    reac_top = {(r.get("pathway_stid") or "").strip():
                (r.get("top_level_pathway") or "").strip()
                for r in hierarchy}
    reac_by_entrez = defaultdict(set)       # top-level, used for the methods
    reac_nested_by_entrez = defaultdict(set)  # every significant pathway
    reac_name = {}
    reac_unmapped = set()
    for r in reactome:
        sid = (r.get("pathway_stid") or "").strip()
        if not sid or r.get("significant_fdr_0_05") != "yes":
            continue
        top = reac_top.get(sid)
        if top:
            node = "REACTOME-TOP::" + top
            reac_name[node] = top + " (Reactome top-level pathway)"
        else:
            # not in the hierarchy export: kept as itself rather than dropped,
            # and reported, so an incomplete hierarchy cannot pass unnoticed
            node = sid
            reac_name[node] = r.get("pathway_name", "")
            reac_unmapped.add(sid)
        reac_name.setdefault(sid, r.get("pathway_name", ""))
        for sym in (r.get("found_gene_symbols") or "").split(";"):
            e = sym2entrez.get(sym.strip().upper())
            if e:
                reac_by_entrez[e].add(node)
                reac_nested_by_entrez[e].add(sid)

    paths = defaultdict(set)
    paths_nested = defaultdict(set)
    path_source = defaultdict(set)
    for chem in chemicals:
        for e in genes[chem]:
            for p in kegg_by_entrez.get(e, ()):
                paths[chem].add(p)
                paths_nested[chem].add(p)
                path_source[p].add("KEGG")
            for p in reac_by_entrez.get(e, ()):
                paths[chem].add(p)
                path_source[p].add("Reactome")
            for p in reac_nested_by_entrez.get(e, ()):
                paths_nested[chem].add(p)

    # ---- node table -------------------------------------------------------
    node_rows = []
    for chem in chemicals:
        for e in sorted(genes[chem]):
            node_rows.append({
                "chemical": chem, "node_type": "gene", "node_id": e,
                "node_label": gene_label.get(e, NA),
                "node_sources": "CTD", "species": PRIMARY_SPECIES,
                "supporting_pmids": "; ".join(sorted(pmids[chem][e])) or NA,
                "pmid_count": len(pmids[chem][e]) or NA,
            })
        for p in sorted(paths[chem]):
            node_rows.append({
                "chemical": chem, "node_type": "pathway", "node_id": p,
                "node_label": kegg_name.get(p) or reac_name.get(p, NA),
                "node_sources": "; ".join(sorted(path_source[p])),
                "species": PRIMARY_SPECIES,
                "supporting_pmids": NA, "pmid_count": NA,
            })

    # ---- pairs ------------------------------------------------------------
    pair_rows, m1, m2, m3, m3_nested = [], {}, {}, {}, {}
    for a, b in combinations(chemicals, 2):
        ga, gb = genes[a], genes[b]
        pa, pb = paths[a], paths[b]
        sg, sp = ga & gb, pa & pb
        sp_nested = paths_nested[a] & paths_nested[b]
        union_g = ga | gb
        jac = (len(sg) / len(union_g)) if union_g else None

        # Rule: two databases citing the same paper are not two independent
        # pieces of evidence. The same applies within one database: if both
        # chemicals' support for a shared gene rests on one paper, that gene
        # is one observation, not two.
        shared_one_pmid = 0
        for e in sg:
            pm_a, pm_b = pmids[a][e], pmids[b][e]
            if pm_a and pm_b and len(pm_a | pm_b) == 1:
                shared_one_pmid += 1

        key = (a, b)
        m1[key] = len(sg)
        m2[key] = jac
        m3[key] = len(sp)
        m3_nested[key] = len(sp_nested)
        pair_rows.append({
            "chemical_a": a, "chemical_b": b,
            "shared_genes": len(sg),
            "shared_pathways": len(sp),
            "shared_pathways_nested": len(sp_nested),
            "shared_total": len(sg) + len(sp),
            "node_sources": "; ".join(sorted(
                {"CTD"} | {s for p in sp for s in path_source[p]})) or NA,
            "genes_a": len(ga), "genes_b": len(gb),
            "ctd_records_a": records[a], "ctd_records_b": records[b],
            "jaccard_genes": round(jac, 5) if jac is not None else NA,
            "shared_genes_resting_on_one_pmid": shared_one_pmid,
            "shared_gene_symbols": "; ".join(
                sorted(gene_label.get(e, e) for e in sg)) or NA,
            "species": PRIMARY_SPECIES,
            "other_species_genes_a": len(genes_other[a]) or NA,
            "other_species_genes_b": len(genes_other[b]) or NA,
        })

    keys = [(r["chemical_a"], r["chemical_b"]) for r in pair_rows]
    r1, t1 = rank_of(m1, keys)
    r2, t2 = rank_of(m2, keys)
    r3, t3 = rank_of(m3, keys)

    # Rule: if a method's nodes come from a single database, it cannot be
    # ranked against that database's coverage, so the ranking is withheld.
    #
    # What matters is the provenance of the *chemical to node* link, not of
    # the node's label. All three methods reach their nodes the same way:
    #
    #   method 1, 2   chemical -> CTD -> gene
    #   method 3      chemical -> CTD -> gene -> KEGG/Reactome -> pathway
    #
    # KEGG and Reactome supply the pathway names, but the only thing joining a
    # chemical to anything is CTD. So method 3 is no more independent of CTD's
    # coverage than methods 1 and 2, and none of the three may be ranked.
    # An earlier version of this script checked where the pathway annotation
    # came from and wrongly concluded that method 3 was rankable.
    gene_sources = {"CTD"}
    path_label_sources = {s for p in path_source for s in path_source[p]}
    chemical_link_sources = {"CTD"}
    m1_rankable = len(chemical_link_sources) > 1
    m3_rankable = len(chemical_link_sources) > 1

    comp_rows = []
    for r in pair_rows:
        k = (r["chemical_a"], r["chemical_b"])
        comp_rows.append({
            "chemical_a": k[0], "chemical_b": k[1],
            "m1_shared_genes": m1[k],
            "m1_position": r1[k],
            "m1_rank": r1[k] if m1_rankable else NA,
            "m1_tied": "yes" if k in t1 else "no",
            "m2_jaccard": round(m2[k], 5) if m2[k] is not None else NA,
            "m2_position": r2[k],
            "m2_rank": r2[k] if m1_rankable else NA,
            "m2_tied": "yes" if k in t2 else "no",
            "m3_shared_pathways": m3[k],
            "m3_shared_pathways_nested": m3_nested[k],
            "m3_position": r3[k],
            "m3_rank": r3[k] if m3_rankable else NA,
            "m3_tied": "yes" if k in t3 else "no",
            "methods_placing_pair_in_top_3_positions": sum(
                1 for rk, ok in ((r1[k], m1_rankable), (r2[k], m1_rankable),
                                 (r3[k], m3_rankable)) if ok and rk <= 3),
        })
    # Sorted by position under method 1 so the file is readable. The order of
    # rows is not a ranking; the rank columns are NA.
    comp_rows.sort(key=lambda r: (r["m1_position"], r["chemical_a"]))

    # ---- validation counts, printed before anything is written ------------
    na_cells = sum(1 for r in node_rows for v in r.values() if v == NA)
    print("validation")
    print(f"  chemicals                 {len(chemicals)}")
    print(f"  pairs                     {len(pair_rows)}")
    print(f"  gene nodes = distinct Entrez ids ({PRIMARY_SPECIES})  "
          f"{sum(len(genes[c]) for c in chemicals)}")
    print(f"  CTD records behind them ({PRIMARY_SPECIES})          "
          f"{sum(records[c] for c in chemicals)}")
    print(f"  pathway nodes (Reactome collapsed to top level)  "
          f"{sum(len(paths[c]) for c in chemicals)}")
    print(f"  pathway nodes if nesting were kept               "
          f"{sum(len(paths_nested[c]) for c in chemicals)}")
    print(f"  Reactome pathways with no top-level parent       "
          f"{len(reac_unmapped)}")
    print(f"  node rows                 {len(node_rows)}")
    print(f"  NA cells in node table    {na_cells}")
    print(f"  CTD rows read             {len(ctd)}")
    print(f"  CTD rows used ({PRIMARY_SPECIES}) "
          f"{sum(1 for r in ctd if r.get('organism') == PRIMARY_SPECIES)}")
    print(f"  gene node databases       {sorted(gene_sources)}")
    print(f"  pathway label databases   {sorted(path_label_sources)}")
    print(f"  chemical->node databases  {sorted(chemical_link_sources)}"
          f"  rankable={m1_rankable} (all three methods)")

    write("chemical_node_sets_v1.csv", node_rows,
          ["chemical", "node_type", "node_id"])
    write("pair_shared_nodes_v1.csv", pair_rows,
          ["chemical_a", "chemical_b", "shared_genes"])
    write("method_comparison_v1.csv", comp_rows,
          ["chemical_a", "chemical_b", "m1_shared_genes"])

    # ---- notes ------------------------------------------------------------
    top3 = {name: {k for k, v in rk.items() if v <= 3}
            for name, rk in (("m1", r1), ("m2", r2), ("m3", r3))}
    all_three = top3["m1"] & top3["m2"] & top3["m3"]
    only_one = {k for k in keys
                if sum(1 for s in top3.values() if k in s) == 1}

    with open("method_notes_v1.md", "w", encoding="utf-8") as f:
        f.write("# Method comparison notes v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- species: {PRIMARY_SPECIES} only. CTD rows for other "
                f"species are counted per chemical but never pooled with "
                f"human rows, because the Entrez id differs between species "
                f"and joining by symbol would merge them.\n")
        f.write(f"- genes are joined on Entrez id, never on symbol.\n\n")
        f.write("## Definitions used throughout\n\n")
        f.write("Two counts are easy to confuse, so the report uses one of "
                "them and names it every time.\n\n")
        f.write("- **gene** = one distinct Entrez gene id. This is the node "
                "set, and every count in this project called a gene count "
                "means this.\n")
        f.write("- **CTD record** = one row of CTD's chemical-gene export. A "
                "single gene can carry several rows, because CTD records each "
                "interaction type and each supporting paper separately. Row "
                "counts measure how much has been written, not how many genes "
                "there are, and must never be reported as a gene count.\n\n")
        f.write("## Chemicals and node counts\n\n")
        f.write("| Chemical | Human genes (distinct Entrez ids) | "
                "CTD records behind them | Records per gene | "
                "Pathways (top level) | Pathways if nesting kept | "
                "Other-species genes | Other-species records |\n")
        f.write("|---|---|---|---|---|---|---|---|\n")
        for c in chemicals:
            per = records[c] / len(genes[c]) if genes[c] else None
            f.write(f"| {c} | {len(genes[c])} | {records[c]} | "
                    f"{f'{per:.2f}' if per else NA} | {len(paths[c])} | "
                    f"{len(paths_nested[c])} | "
                    f"{len(genes_other[c]) or NA} | "
                    f"{records_other[c] or NA} |\n")
        f.write("\nThe gene column is what every position and Jaccard value "
                "here is computed from. Within the human subset the distinct "
                "symbol count happens to equal the distinct Entrez count for "
                "all five chemicals, so joining on Entrez changes no number in "
                "this table. It matters because CTD's full export is "
                "cross-species: joining on symbol merges human ABCB1 (5243) "
                "with mouse Abcb1b (18669), and that is what the species "
                "filter and the id join together prevent.\n")
        f.write("\n## Do the three methods agree?\n\n")
        f.write(f"- pairs appearing in the **top three positions under all "
                f"three** methods: "
                f"{', '.join(' + '.join(k) for k in sorted(all_three)) or 'none'}\n")
        f.write(f"- pairs in the top three positions under **only one** "
                f"method: "
                f"{', '.join(' + '.join(k) for k in sorted(only_one)) or 'none'}\n")
        f.write("- *Position* means where a pair sits when the ten pairs are "
                "ordered by that method's value. It is not a rank this "
                "project endorses: see below.\n")
        f.write(f"\n### None of the three methods is ranked\n\n")
        f.write(f"Every chemical reaches its nodes through one database:\n\n")
        f.write("```\nmethod 1, 2   chemical -> CTD -> gene\n"
                "method 3      chemical -> CTD -> gene -> KEGG/Reactome -> pathway\n```\n\n")
        f.write(f"{sorted(path_label_sources)} supply the pathway *names*, but "
                f"the only thing joining a chemical to anything is "
                f"{sorted(chemical_link_sources)[0]}. So method 3 is no more "
                f"independent of that coverage than methods 1 and 2. All three "
                f"rank columns are {NA}; the position columns are reported so "
                f"the instability can be seen, and the report must describe "
                f"them as positions, never as ranks.\n")
        f.write("\n## Attempt table\n\n")
        f.write("| Method | Result | What it assumes | Limitation |\n|---|---|---|---|\n")
        f.write(f"| 1. shared gene count | "
                f"{'ranked' if m1_rankable else 'counted, not ranked'} | "
                f"that a larger intersection means a closer relationship | "
                f"a heavily studied chemical has more genes, so the count "
                f"partly measures research attention |\n")
        f.write(f"| 2. Jaccard similarity | "
                f"{'ranked' if m1_rankable else 'counted, not ranked'} | "
                f"that dividing by the union removes the size advantage | "
                f"a chemical with very few genes can score high on one or two "
                f"shared genes |\n")
        f.write(f"| 3. shared pathway count | "
                f"{'ranked' if m3_rankable else 'counted, not ranked'} | "
                f"that pathway membership carries the comparison upward | "
                f"Reactome pathways nest, so they are collapsed to their "
                f"top-level pathway before counting; that leaves many ties, "
                f"and pathway membership is still not mechanism |\n")
        f.write("\n## Rules applied\n\n")
        f.write("- Genes joined on Entrez id. CTD's export is mostly mouse and "
                "rat, and symbol joining would have merged them with human "
                "genes.\n")
        f.write("- Missing values are written NA and never as 0.\n")
        f.write(f"- Reactome pathways are collapsed to their top-level "
                f"pathway before anything is counted, because a pathway and "
                f"the pathway containing it are not two independent facts. "
                f"Across the five chemicals this takes the pathway nodes from "
                f"{sum(len(paths_nested[c]) for c in chemicals)} to "
                f"{sum(len(paths[c]) for c in chemicals)}; the uncollapsed "
                f"count is kept as `m3_shared_pathways_nested` so the change "
                f"is visible. {len(reac_unmapped)} significant Reactome "
                f"pathways had no top-level parent in the hierarchy export "
                f"and were left as themselves.\n")
        f.write("- KEGG pathways are not collapsed: the KEGG extract used "
                "here carries no parent-child relation, so there is nothing "
                "to collapse them with. This is a limitation, not a "
                "decision.\n")
        f.write("- A ranking is withheld where the chemical reaches its nodes "
                "through one database, which is the case for all three "
                "methods here.\n")
        f.write("- Shared genes whose support on both sides rests on a single "
                "PubMed id are counted in "
                "`shared_genes_resting_on_one_pmid`, because one paper cited "
                "twice is one observation.\n")
        f.write("- Ties are reported as ties. Where every pair ties, that is "
                "the result.\n")

    print("\nwrote chemical_node_sets_v1.csv, pair_shared_nodes_v1.csv, "
          "method_comparison_v1.csv, method_notes_v1.md")
    print(f"  top-3 by all three methods: "
          f"{[' + '.join(k) for k in sorted(all_three)] or 'none'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
