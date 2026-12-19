"""Gene evidence table v3: one row per gene, one column group per database.

v2 covered CTD, STRING and KEGG. v3 adds the layers collected later:
Open Targets, GWAS Catalog, UniProt variation, Europe PMC, and — when the
Codex-side collection has landed — AOP-Wiki and Reactome.

Design rules:
  * Every database contributes an explicit column, and a gene with no evidence
    in a database gets 0 or an empty string, never a dropped row. "Not found"
    is a finding and has to survive into the table.
  * Files that have not been collected yet are skipped, and the log says which
    columns are therefore absent. The script must run before and after the
    Codex tasks finish.

Outputs (../data):
  gene_evidence_table_v3.csv
  gene_evidence_db_coverage_v3.csv   which database contributed to which gene
Logs (cwd):
  gene_evidence_v3_log.md
"""

import csv
import os
from collections import defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

GEO_24 = [
    "TMEM132A", "UTS2", "G0S2", "SLC12A5", "FOSB", "ID1", "KCNJ1", "NR4A2",
    "SCGB3A1", "SCN3B", "SEMA6B", "ENTPD3", "FOSL1", "EGR3", "DDN", "KLRF2",
    "RPL3L", "KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY",
]
Y_LINKED = {"KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY"}

missing_sources = []


def read(name, required=False):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        if not required:
            missing_sources.append(name)
            return []
        raise FileNotFoundError(path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(x, default=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def inum(x, default=0):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return default


def main():
    with open(os.path.join(HERE, "gene_evidence_table_v2.csv"),
              encoding="utf-8-sig", newline="") as f:
        base = {r["symbol"]: r for r in csv.DictReader(f)}

    ot = read("opentargets_gene_disease_v1.csv")
    ot_psy = read("opentargets_psychiatric_v1.csv")
    gw = read("gwas_gene_associations_v1.csv")
    gw_psy = read("gwas_psychiatric_associations_v1.csv")
    up_prot = read("uniprot_proteins_v1.csv")
    up_var = read("uniprot_variants_v1.csv")
    up_freq = read("uniprot_variant_frequencies_v1.csv")
    epmc = read("europepmc_claim_hits_v1.csv")
    aop = read("aopwiki_geo_gene_overlap_v1.csv")          # Codex task 3
    # Both gene sets are read. The 24-gene run is the one that can support a
    # row for a Y-linked gene; the 17-gene run exists to show how much of the
    # enrichment the Y-linked module was carrying, and its pathways are a
    # subset of the question, not a different database.
    reac = (read("reactome_enrichment_geo_24_all_v1.csv")
            + read("reactome_enrichment_geo_17_nonY_v1.csv"))

    # ---- per-gene aggregation ------------------------------------------
    ot_total, ot_psy_n, ot_psy_best = defaultdict(int), defaultdict(int), {}
    for r in ot:
        ot_total[r["query_symbol"]] += 1
    for r in ot_psy:
        g = r["query_symbol"]
        ot_psy_n[g] += 1
        s = fnum(r["association_score_overall"])
        if g not in ot_psy_best or s > ot_psy_best[g][1]:
            ot_psy_best[g] = (r["disease_name"], s)

    gw_total, gw_psy_n, gw_psy_best, gw_min_exp = (defaultdict(int), defaultdict(int), {}, {})
    for r in gw:
        g = r["query"]
        gw_total[g] += 1
        e = r["p_value_exponent"]
        if str(e).lstrip("-").isdigit():
            gw_min_exp[g] = min(gw_min_exp.get(g, 0), int(e))
    for r in gw_psy:
        g = r["query"]
        gw_psy_n[g] += 1
        e = r["p_value_exponent"]
        cur = gw_psy_best.get(g)
        if str(e).lstrip("-").isdigit() and (cur is None or int(e) < cur[1]):
            gw_psy_best[g] = (r["trait_name"] or r["efo_trait_labels"], int(e))

    up_acc = {r["query_gene"]: r["accession"] for r in up_prot}
    up_fn = {r["query_gene"]: r["function_summary"] for r in up_prot}
    up_n, up_clin = defaultdict(int), defaultdict(int)
    for r in up_var:
        up_n[r["query_gene"]] += 1
        if r["clinical_significances"]:
            up_clin[r["query_gene"]] += 1
    up_freq_vars = defaultdict(set)
    for r in up_freq:
        up_freq_vars[r["query_gene"]].add(r["variant_id"])

    epmc_chem, epmc_psy = defaultdict(int), defaultdict(int)
    for r in epmc:
        cid = r["claim_id"]
        if cid.startswith("gene_chem::"):
            epmc_chem[cid.split("::")[1]] = inum(r["hit_count"])
        elif cid.startswith("gene_psych::"):
            epmc_psy[cid.split("::")[1]] = inum(r["hit_count"])

    aop_n, aop_names = defaultdict(int), defaultdict(set)
    for r in aop:
        g = r.get("gene_symbol", "")
        aop_n[g] += 1
        if r.get("aop_title"):
            aop_names[g].add(r["aop_title"])

    reac_n, reac_names = defaultdict(int), defaultdict(set)
    for r in reac:
        for g in (r.get("found_gene_symbols") or "").split(";"):
            g = g.strip()
            if g:
                reac_n[g] += 1
                if fnum(r.get("entities_fdr"), 1.0) < 0.25:
                    reac_names[g].add(r.get("pathway_name", ""))

    # ---- build rows ------------------------------------------------------
    rows = []
    for g in GEO_24:
        b = base.get(g, {})
        psy_disease, psy_score = ot_psy_best.get(g, ("", 0))
        psy_trait, psy_exp = gw_psy_best.get(g, ("", ""))
        rows.append({
            "symbol": g,
            "entrez_geneid": b.get("entrez_geneid", ""),
            "gene_type": b.get("gene_type", ""),
            "model_support": b.get("model_support", ""),
            "group_direction": b.get("group_direction", ""),
            "sex_linked_flag": "Y_linked" if g in Y_LINKED else "",
            # --- CTD (v2) ---
            "ctd_pyrethroid_chem_count": b.get("ctd_pyrethroid_chem_count", "0"),
            "ctd_pyrethroid_chems": b.get("ctd_pyrethroid_chems", ""),
            "ctd_pyrethroid_pmid_count": b.get("ctd_pyrethroid_pmid_count", "0"),
            "ctd_incb_chem_count": b.get("ctd_incb_chem_count", "0"),
            "ctd_incb_chems": b.get("ctd_incb_chems", ""),
            # --- STRING (v2) ---
            "string_full_degree": b.get("string_full_degree", "0"),
            "string_full_partners": b.get("string_full_partners", ""),
            "string_physical_degree": b.get("string_physical_degree", "0"),
            # --- KEGG (v2) ---
            "kegg_pathway_count": b.get("kegg_pathway_count", "0"),
            "kegg_pathways": b.get("kegg_pathways", ""),
            # --- Open Targets ---
            "opentargets_assoc_count": ot_total.get(g, 0),
            "opentargets_psych_count": ot_psy_n.get(g, 0),
            "opentargets_top_psych_disease": psy_disease,
            "opentargets_top_psych_score": f"{psy_score:.5f}" if psy_score else "",
            # --- GWAS Catalog ---
            "gwas_assoc_count": gw_total.get(g, 0),
            "gwas_psych_count": gw_psy_n.get(g, 0),
            "gwas_top_psych_trait": psy_trait,
            "gwas_top_psych_p_exponent": psy_exp,
            "gwas_min_p_exponent": gw_min_exp.get(g, ""),
            # --- UniProt ---
            "uniprot_accession": up_acc.get(g, ""),
            "uniprot_variant_count": up_n.get(g, 0),
            "uniprot_clinsig_variant_count": up_clin.get(g, 0),
            "uniprot_variants_with_frequency": len(up_freq_vars.get(g, ())),
            "uniprot_function_summary": (up_fn.get(g, "") or "")[:300],
            # --- Europe PMC ---
            "europepmc_pyrethroid_hits": epmc_chem.get(g, ""),
            "europepmc_depression_hits": epmc_psy.get(g, ""),
            # --- AOP-Wiki (Codex) ---
            "aopwiki_event_count": aop_n.get(g, 0),
            "aopwiki_aop_titles": "; ".join(sorted(aop_names.get(g, ()))[:3]),
            # --- Reactome (Codex) ---
            "reactome_pathway_count": reac_n.get(g, 0),
            "reactome_enriched_pathways": "; ".join(sorted(reac_names.get(g, ()))[:3]),
        })

    header = list(rows[0].keys())
    with open(os.path.join(DATA, "gene_evidence_table_v3.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)

    # ---- database coverage matrix ---------------------------------------
    DB_COLS = {
        "GEO (GSE251778)": ["model_support"],
        "CTD": ["ctd_pyrethroid_chem_count", "ctd_incb_chem_count"],
        "STRING": ["string_full_degree"],
        "KEGG": ["kegg_pathway_count"],
        "Open Targets": ["opentargets_assoc_count"],
        "GWAS Catalog": ["gwas_assoc_count"],
        "UniProt": ["uniprot_variant_count"],
        "Europe PMC": ["europepmc_pyrethroid_hits", "europepmc_depression_hits"],
        "AOP-Wiki": ["aopwiki_event_count"],
        "Reactome": ["reactome_pathway_count"],
    }
    # Databases that answer about compounds, not genes. They are in this
    # matrix as explicitly empty rows rather than left out: an empty row says
    # "asked, holds nothing at this level", and leaving them out would say
    # nothing at all. Their evidence is in the mechanism figures instead.
    COMPOUND_LEVEL = {
        "PubChem BioAssay": "assay records per compound",
        "CPIC": "allele frequencies for the clearance enzymes",
        "ClinicalTrials.gov": "registered trials per compound",
        "ClinPGx": "chemical records per compound",
    }
    cov_rows = []
    for r in rows:
        for db, what in COMPOUND_LEVEL.items():
            cov_rows.append({"symbol": r["symbol"],
                             "database": f"{db} (compound level)",
                             "has_evidence": "no",
                             "value": f"not asked per gene; holds {what}"})
        for db, cols in DB_COLS.items():
            has = any(str(r.get(c, "")).strip() not in ("", "0", "0.0") for c in cols)
            cov_rows.append({"symbol": r["symbol"], "database": db,
                             "has_evidence": "yes" if has else "no",
                             "value": "; ".join(str(r.get(c, "")) for c in cols)})
    with open(os.path.join(DATA, "gene_evidence_db_coverage_v3.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["symbol", "database", "has_evidence", "value"])
        w.writeheader()
        w.writerows(cov_rows)

    # ---- log --------------------------------------------------------------
    per_db = {db: sum(1 for c in cov_rows if c["database"] == db and c["has_evidence"] == "yes")
              for db in DB_COLS}
    with open(os.path.join(HERE, "gene_evidence_v3_log.md"), "w",
              encoding="utf-8") as f:
        f.write("# Gene evidence table v3 log\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- genes: {len(rows)} (the 24 differentially expressed genes from GSE251778)\n")
        f.write(f"- columns: {len(header)}\n\n")
        f.write("## Genes with evidence per database\n\n")
        f.write("| Database | Genes with evidence | of |\n|---|---|---|\n")
        for db, n in per_db.items():
            f.write(f"| {db} | {n} | {len(rows)} |\n")
        f.write("\n## Databases asked at compound level\n\n")
        f.write("These hold records about the five compounds, not about single "
                "genes. They are in the coverage matrix as rows that are empty "
                "on purpose: asked, holds nothing at gene level.\n\n")
        for db, what in COMPOUND_LEVEL.items():
            f.write(f"- {db} — {what}\n")
        f.write("\n## Sources not yet collected\n\n")
        if missing_sources:
            for m in sorted(set(missing_sources)):
                f.write(f"- `{m}` — the columns fed by this file are empty or zero\n")
        else:
            f.write("None; every source file was present.\n")
        f.write("\n## Self-check\n\n| Check | Result | Value |\n|---|---|---|\n")
        no_sym = [r for r in rows if not r["symbol"]]
        dup = len(rows) - len({r["symbol"] for r in rows})
        f.write(f"| one row per gene, no duplicates | {'PASS' if not dup else 'FAIL'} | "
                f"{len(rows)} rows, {dup} duplicates |\n")
        f.write(f"| every row has a symbol | {'PASS' if not no_sym else 'FAIL'} | "
                f"{len(no_sym)} missing |\n")
        expect_cov = len(rows) * (len(DB_COLS) + len(COMPOUND_LEVEL))
        f.write(f"| coverage rows = genes x (gene-level + compound-level databases) | "
                f"{'PASS' if len(cov_rows) == expect_cov else 'FAIL'} | "
                f"{len(cov_rows)} vs {expect_cov} |\n")

    print(f"genes={len(rows)} columns={len(header)} "
          f"missing_sources={len(set(missing_sources))}")
    for db, n in per_db.items():
        print(f"  {db}: {n}/{len(rows)}")


if __name__ == "__main__":
    main()
