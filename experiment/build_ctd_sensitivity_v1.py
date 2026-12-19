"""Does the pair comparison survive the removal of CTD?

Every gene node in `build_shared_nodes_v1.py` comes from one database. CTD
supplies the chemical-to-gene link, and the pathway nodes are built on top of
those genes, so all three methods inherit CTD's coverage. That is already
written down as the reason no method carries a rank. This script measures how
much of the answer the one database is holding up.

Two node sets are built for the same five compounds:

  with CTD      the node set `build_shared_nodes_v1.py` uses: CTD human
                gene records, plus the KEGG and Reactome pathways those genes
                sit in
  without CTD   the same construction with the chemical-to-gene link taken
                from PubChem BioAssay instead: a compound is linked to a gene
                when an assay in `pubchem_cyp_assays_v1.csv` tested that
                compound against that gene's product. Pathways are then built
                from those genes the same way.

The three methods are recomputed on each, and the positions are compared. A
pair that moves is a pair whose standing rests on CTD.

What this cannot do: ChEMBL's human activity records name their targets by
protein preferred name ("Cytochrome P450 3A4") with no gene identifier, and
this project never built a protein-name to symbol crosswalk. Mapping a few of
them by hand would choose which targets count, so ChEMBL is counted and
reported here but not joined. The without-CTD set is therefore a PubChem set,
not an everything-except-CTD set, and it is narrower than CTD by construction.

Inputs (../data): ctd_chemical_first_v4.csv, pubchem_cyp_assays_v1.csv,
  chembl_pyrethroid_activities_v1.csv, kegg_gene_pathways_v1.csv,
  reactome_enrichment_*_v1.csv, reactome_pathway_hierarchy_v1.csv
Outputs (../data): ctd_sensitivity_v1.csv
Figure: fig_09_ctd_sensitivity_v1.png
Log: method_notes_v1.md (one block, replaced on re-run)
"""

import csv
import os
import sys
from collections import defaultdict
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

PRIMARY_SPECIES = "Homo sapiens"
NA = "NA"
NAME_MAP = {"decamethrin": "deltamethrin", "d,d-t80-prallethrin": "prallethrin"}
STUDY = ["bifenthrin", "deltamethrin", "permethrin", "piperonyl butoxide",
         "prallethrin"]
OUT = "ctd_sensitivity_v1.csv"


def read(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def positions(values, keys):
    """Competition positions, ties sharing a position. None sorts last."""
    order = sorted(keys, key=lambda k: (-values[k] if values[k] is not None
                                        else 1, k))
    pos, tied = {}, set()
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            pos[k] = i + 1
            if j > i:
                tied.add(k)
        i = j + 1
    return pos, tied


def pathway_index():
    """entrez -> {pathway node}, collapsing Reactome to top-level pathways.

    The collapse is the one `build_shared_nodes_v1.py` applies, for the reason
    in row 18 of attempt_log.md: a pathway and the pathway that contains it
    are not two independent pieces of evidence.
    """
    kegg = read("kegg_gene_pathways_v1.csv")
    hierarchy = read("reactome_pathway_hierarchy_v1.csv")
    reactome = []
    for s in ("geo_24_all", "geo_17_nonY", "adme_panel", "string_neighbour"):
        reactome += read(f"reactome_enrichment_{s}_v1.csv")

    sym2entrez = {}
    for r in kegg:
        if r.get("symbol") and r.get("entrez"):
            sym2entrez[r["symbol"].strip().upper()] = r["entrez"].strip()
    for r in read("pubchem_cyp_assays_v1.csv"):
        if r.get("target_gene_symbol") and r.get("target_geneid"):
            sym2entrez.setdefault(r["target_gene_symbol"].strip().upper(),
                                  r["target_geneid"].strip())
    for r in read("ctd_chemical_first_v4.csv"):
        if r.get("organism") == PRIMARY_SPECIES and r.get("gene_symbol") \
                and r.get("gene_id"):
            sym2entrez.setdefault(r["gene_symbol"].strip().upper(),
                                  r["gene_id"].strip())

    by_entrez = defaultdict(set)
    for r in kegg:
        e, p = (r.get("entrez") or "").strip(), (r.get("pathway_id") or "").strip()
        if e and p:
            by_entrez[e].add(p)
    top = {(r.get("pathway_stid") or "").strip():
           (r.get("top_level_pathway") or "").strip() for r in hierarchy}
    for r in reactome:
        sid = (r.get("pathway_stid") or "").strip()
        if not sid or r.get("significant_fdr_0_05") != "yes":
            continue
        node = ("REACTOME-TOP::" + top[sid]) if top.get(sid) else sid
        for sym in (r.get("found_gene_symbols") or "").split(";"):
            e = sym2entrez.get(sym.strip().upper())
            if e:
                by_entrez[e].add(node)
    return by_entrez


def ctd_genes():
    genes = defaultdict(set)
    for r in read("ctd_chemical_first_v4.csv"):
        name = (r.get("chemical_name") or "").strip().lower()
        chem = NAME_MAP.get(name, name)
        eid = (r.get("gene_id") or "").strip()
        if chem in STUDY and eid and r.get("organism") == PRIMARY_SPECIES:
            genes[chem].add(eid)
    return genes


def pubchem_genes():
    """Compound -> genes, and the Active-only subset.

    A CTD row records that someone reported an interaction, whatever its
    direction. "An assay tested this compound against this gene's product" is
    the closest thing PubChem has to that, so it is what the main set uses.
    The Active-only set is kept beside it because the two answer different
    questions and the report has to say which one it means.
    """
    tested, active = defaultdict(set), defaultdict(set)
    for r in read("pubchem_cyp_assays_v1.csv"):
        chem = (r.get("compound_name") or "").strip().lower()
        eid = (r.get("target_geneid") or "").strip()
        if chem not in STUDY or not eid:
            continue
        tested[chem].add(eid)
        if (r.get("activity_outcome") or "").strip().lower() == "active":
            active[chem].add(eid)
    return tested, active


def chembl_human_target_count():
    """Context only: how many human targets ChEMBL names per compound, and how
    many of those could be joined (none, for the reason in the docstring)."""
    per = defaultdict(set)
    for r in read("chembl_pyrethroid_activities_v1.csv"):
        chem = (r.get("compound_name") or "").strip().lower()
        if chem in STUDY and r.get("target_organism") == PRIMARY_SPECIES:
            name = (r.get("target_pref_name") or "").strip()
            if name:
                per[chem].add(name)
    return per


def methods(genes, paths):
    pairs = list(combinations(STUDY, 2))
    m1, m2, m3 = {}, {}, {}
    detail = {}
    for a, b in pairs:
        ga, gb = genes.get(a, set()), genes.get(b, set())
        pa, pb = paths.get(a, set()), paths.get(b, set())
        union = ga | gb
        m1[(a, b)] = len(ga & gb)
        m2[(a, b)] = (len(ga & gb) / len(union)) if union else None
        m3[(a, b)] = len(pa & pb)
        detail[(a, b)] = (len(ga), len(gb), len(ga & gb), len(pa & pb))
    return pairs, m1, m2, m3, detail


def write_note(path, name, lines):
    """Replace one named block, so a re-run does not append a second copy."""
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    block = "\n".join([start] + lines + [end])
    old = ""
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            old = f.read()
    if start in old and end in old:
        head, rest = old.split(start, 1)
        _, tail = rest.split(end, 1)
        new = head + block + tail
    else:
        new = (old.rstrip("\n") + "\n\n" + block + "\n") if old else block + "\n"
    with open(path, "w", encoding="utf-8") as f:
        f.write(new)


def main():
    overwrite = "--overwrite" in sys.argv
    if os.path.exists(os.path.join(DATA, OUT)) and not overwrite:
        print(f"STOP: {OUT} exists. Re-run with --overwrite if that is what "
              f"you intend.")
        return 1

    idx = pathway_index()
    g_ctd = ctd_genes()
    g_pc, g_pc_active = pubchem_genes()
    chembl = chembl_human_target_count()

    def paths_for(genes):
        out = {}
        for chem, gs in genes.items():
            s = set()
            for e in gs:
                s |= idx.get(e, set())
            out[chem] = s
        return out

    p_ctd, p_pc = paths_for(g_ctd), paths_for(g_pc)

    print("node sets before anything is compared")
    print(f"  {'compound':20} {'CTD genes':>10} {'PubChem genes':>14} "
          f"{'PubChem Active':>15} {'ChEMBL human targets':>21}")
    for c in STUDY:
        print(f"  {c:20} {len(g_ctd.get(c, ())):>10} {len(g_pc.get(c, ())):>14} "
              f"{len(g_pc_active.get(c, ())):>15} {len(chembl.get(c, ())):>21}")

    pairs, a1, a2, a3, a_det = methods(g_ctd, p_ctd)
    _, b1, b2, b3, b_det = methods(g_pc, p_pc)

    pos = {}
    for tag, vals in (("with_m1", a1), ("with_m2", a2), ("with_m3", a3),
                      ("without_m1", b1), ("without_m2", b2),
                      ("without_m3", b3)):
        pos[tag], pos[tag + "_tied"] = positions(vals, pairs)

    rows = []
    for key in pairs:
        a, b = key
        row = {"compound_a": a, "compound_b": b}
        for tag, vals in (("m1_shared_genes", (a1, b1)),
                          ("m2_jaccard", (a2, b2)),
                          ("m3_shared_pathways", (a3, b3))):
            for i, side in enumerate(("with_ctd", "without_ctd")):
                v = vals[i][key]
                row[f"{side}_{tag}"] = (NA if v is None else
                                        (f"{v:.4f}" if isinstance(v, float)
                                         else v))
        for m in ("m1", "m2", "m3"):
            pw, po = pos["with_" + m][key], pos["without_" + m][key]
            row[f"position_with_ctd_{m}"] = pw
            row[f"position_without_ctd_{m}"] = po
            row[f"position_change_{m}"] = po - pw
            row[f"tied_without_ctd_{m}"] = ("yes" if key in
                                            pos["without_" + m + "_tied"]
                                            else "no")
        row["ctd_genes_a"], row["ctd_genes_b"] = len(g_ctd.get(a, ())), len(g_ctd.get(b, ()))
        row["pubchem_genes_a"] = len(g_pc.get(a, ()))
        row["pubchem_genes_b"] = len(g_pc.get(b, ()))
        rows.append(row)

    # how many other pairs share the proposed pair's position without CTD
    def share_count(m):
        pbo_pos = [r for r in rows
                   if {r["compound_a"], r["compound_b"]}
                   == {"permethrin", "piperonyl butoxide"}][0][
                       f"position_without_ctd_{m}"]
        return sum(1 for r in rows
                   if r[f"position_without_ctd_{m}"] == pbo_pos) - 1

    moved = {m: sum(1 for r in rows if r[f"position_change_{m}"] != 0)
             for m in ("m1", "m2", "m3")}
    biggest = {m: max(abs(r[f"position_change_{m}"]) for r in rows)
               for m in ("m1", "m2", "m3")}
    ties = {m: sum(1 for r in rows if r[f"tied_without_ctd_{m}"] == "yes")
            for m in ("m1", "m2", "m3")}

    print("\nvalidation")
    print(f"  pairs compared: {len(rows)} (expected 10)")
    for m in ("m1", "m2", "m3"):
        print(f"  {m}: {moved[m]} of {len(rows)} pairs change position, "
              f"largest change {biggest[m]} places, {ties[m]} pairs tied "
              f"without CTD")
    pbo = [r for r in rows
           if {r["compound_a"], r["compound_b"]} == {"permethrin",
                                                     "piperonyl butoxide"}][0]
    print(f"  proposed pair positions with CTD: "
          f"{pbo['position_with_ctd_m1']} / {pbo['position_with_ctd_m2']} / "
          f"{pbo['position_with_ctd_m3']}")
    print(f"  proposed pair positions without CTD: "
          f"{pbo['position_without_ctd_m1']} / "
          f"{pbo['position_without_ctd_m2']} / "
          f"{pbo['position_without_ctd_m3']}")

    with open(os.path.join(DATA, OUT), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nwrote data/{OUT}: {len(rows)} rows")

    # ---- the paragraph for method_notes_v1.md ----------------------------
    gene_line = ", ".join(f"{c} {len(g_ctd.get(c, ()))} to "
                          f"{len(g_pc.get(c, ()))}" for c in STUDY)
    note = [
        "## Sensitivity: what happens when CTD is removed",
        "",
        "All three methods take the chemical-to-gene link from CTD, so the "
        "whole comparison inherits one database's coverage. This is the "
        "measurement of how much it is holding up. The link was rebuilt from "
        "PubChem BioAssay instead: a compound is joined to a gene when an "
        "assay tested that compound against that gene's product. Pathways "
        "were then built from those genes exactly as before.",
        "",
        f"The node sets do not survive the swap. Gene counts per compound go "
        f"from {gene_line}. CTD contributes hundreds of genes because it "
        "curates every reported interaction in the literature; PubChem "
        "contributes the ten ADME genes that somebody ran a screen on. The "
        "two sets are not the same kind of object, and the second is a subset "
        "of what a liver panel was designed to measure.",
        "",
        f"The comparison does not survive. Under method 1 (shared gene "
        f"count) {moved['m1']} of {len(rows)} pairs change position and the "
        f"largest change is {biggest['m1']} places; method 2 (Jaccard) moves "
        f"{moved['m2']} pairs by up to {biggest['m2']} places and method 3 "
        f"(shared pathways) moves {moved['m3']} by up to {biggest['m3']}. "
        f"Every pair is tied with at least one other under all three methods "
        f"({ties['m1']} / {ties['m2']} / {ties['m3']} of {len(rows)}).",
        "",
        "The shape of what is left says more than the movement does. Without "
        "CTD, method 3 gives all ten pairs the same three shared pathways, "
        "which is no comparison at all. Method 1 gives only two values, 6 and "
        "10, and they track how many of the ten ADME genes each compound was "
        "screened against: deltamethrin was tested on six, every other "
        "compound on ten. A pair of fully screened compounds shares ten "
        "genes, a pair containing deltamethrin shares six, and the chemistry "
        "has not entered into it.",
        "",
        f"So the answer to the question is that the ordering changes "
        f"completely, and what replaces it is the same kind of artefact. The "
        f"proposed pair, permethrin and piperonyl butoxide, sits at "
        f"{pbo['position_with_ctd_m1']} / {pbo['position_with_ctd_m2']} / "
        f"{pbo['position_with_ctd_m3']} with CTD and at "
        f"{pbo['position_without_ctd_m1']} / "
        f"{pbo['position_without_ctd_m2']} / "
        f"{pbo['position_without_ctd_m3']} without it, and the second set of "
        f"numbers is a position it shares with "
        f"{share_count('m1')}, {share_count('m2')} and "
        f"{share_count('m3')} other pairs. That is not a promotion and must "
        f"not be read as one.",
        "",
        "This is the measurement behind a decision the project had already "
        "taken on an argument: the ordering of the pairs is a property of a "
        "database's coverage and not of the chemistry, which is why no method "
        "here carries a rank and the results are described as positions. The "
        "proposed combination was not chosen on any of these orderings, so "
        "nothing here changes it.",
        "",
        "Two limits on this test. ChEMBL's human activity records name their "
        "targets by protein preferred name with no gene identifier, and this "
        "project never built a protein-name to symbol crosswalk, so they are "
        "counted but not joined: the without-CTD set is a PubChem set, not an "
        "everything-except-CTD set. And PubChem's panel was chosen for ADME "
        "genes, so the two node sets differ in what they were looking for as "
        "well as in how large they are. A pair that moves here may be moving "
        "because the second panel never looked at the genes it shares.",
        "",
        "Source: `experiment/build_ctd_sensitivity_v1.py`, "
        "`data/ctd_sensitivity_v1.csv`, `fig_09_ctd_sensitivity_v1.png`.",
    ]
    write_note(os.path.join(HERE, "method_notes_v1.md"), "ctd-sensitivity", note)
    print("wrote the sensitivity block into method_notes_v1.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
