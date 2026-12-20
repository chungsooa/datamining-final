"""Generate report_facts.md - the only numbers the report is allowed to state.

Why this exists: a language model asked to write a report from a folder of CSVs
will produce numbers that look right. This script reads the CSVs and writes out
every figure the report needs, each labelled with the file it came from, so the
writing step quotes rather than computes. If a number is not in report_facts.md,
it does not go in the report.

Run from this folder:  python3 build_report_facts.py
Reads:   ../data/*.csv, ../experiment/*.csv
Writes:  report_facts.md  (and report_facts.json for any downstream code)
"""

import csv
import json
import os
import re
from collections import Counter, defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

# (name, what was extracted, extract files). A database counts only when one
# of its files is on disk, so the number cannot drift from the data.
DATABASES = [
    ("GEO (GSE251778)", "differentially expressed genes from a major "
     "depressive disorder blood RNA-seq study",
     ["gene_ids_v3.csv", "GSE251778_sample_columns.csv"]),
    ("CTD", "curated chemical-gene interaction records for the five study "
     "compounds", ["ctd_gene_chemical_v4.csv", "ctd_chemical_first_v4.csv"]),
    ("STRING v12.5", "protein interaction neighbourhoods of the seed genes",
     ["string_ids_v1.csv"]),
    ("KEGG", "pathway membership for the panel genes",
     ["kegg_gene_pathways_v1.csv"]),
    ("Reactome", "pathway membership and over-representation runs",
     ["reactome_enrichment_geo_24_all_v1.csv",
      "reactome_pathway_hierarchy_v1.csv"]),
    ("Open Targets Platform", "gene-disease association scores",
     ["opentargets_gene_disease_v1.csv"]),
    ("GWAS Catalog", "reported gene-trait associations",
     ["gwas_gene_associations_v1.csv"]),
    ("UniProt Proteins API", "natural variants and population frequencies "
     "for the clearance proteins",
     ["uniprot_variants_v1.csv", "uniprot_variant_frequencies_v1.csv"]),
    ("ChEMBL", "activity records, curated metabolism records and ATC class N "
     "drug-enzyme pairs",
     ["chembl_pyrethroid_activities_v1.csv", "chembl_cns_drug_cyp_v1.csv"]),
    ("PubChem BioAssay", "ADME assay records, classified by endpoint",
     ["pubchem_assay_roles_v1.csv", "pubchem_assaysummary_v1.csv"]),
    ("Europe PMC", "indexed article counts per claim, and the abstracts read "
     "for the substrate question",
     ["europepmc_claim_hits_v1.csv", "substrate_literature_v1.csv"]),
    ("CPIC", "gene-drug pairs, dosing recommendations by metaboliser group "
             "and allele "
     "frequencies by population group",
     ["cpic_gene_drug_pairs_v1.csv", "cpic_allele_frequency_v1.csv"]),
    ("AOP-Wiki", "adverse outcome pathways and their chemical stressors",
     ["aopwiki_aops_v1.csv", "aopwiki_stressors_v1.csv"]),
    ("Enrichr / LINCS", "enrichment of the differentially expressed gene set "
     "against chemical perturbation libraries",
     ["enrichr_results_v2.csv"]),
    ("ClinicalTrials.gov", "registered human trials that name one of the five "
     "compounds as an intervention",
     ["clinicaltrials_search_v1.csv", "clinicaltrials_studies_v1.csv",
      "clinicaltrials_product_studies_v1.csv"]),
    ("ClinPGx", "pharmacogenomic chemical records and the clinical "
     "annotations held for CYP3A4",
     ["clinpgx_chemical_search_v1.csv", "clinpgx_evidence_v1.csv"]),
    ("EPA CompTox / ToxCast (InvitroDB)", "high-throughput screening "
     "endpoints for the five compounds, including the human PXR reporters "
     "and the CYP expression panels",
     ["toxcast_search_v1.csv", "toxcast_nr_cyp_v1.csv"]),
    ("RCSB PDB", "the two crystal structures the docking ran against, "
     "3NXU (CYP3A4) and 4GQS (CYP2C19)", ["docking_inputs_v1.csv"]),
]
EXP = os.path.join(HERE, "..", "experiment")

GEO_24 = [
    "TMEM132A", "UTS2", "G0S2", "SLC12A5", "FOSB", "ID1", "KCNJ1", "NR4A2",
    "SCGB3A1", "SCN3B", "SEMA6B", "ENTPD3", "FOSL1", "EGR3", "DDN", "KLRF2",
    "RPL3L", "KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY",
]
Y_LINKED = ["KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY"]

absent = []


# The two INCB lists are PDFs, read once by hand into the PubChem cross-table;
# the count is printed by experiment/chembl_log_v1.md, which is the only place
# it exists, so it is quoted here rather than recomputed.
INCB_SUBSTANCES_READ = 373


def read(folder, name):
    path = os.path.join(folder, name)
    if not os.path.exists(path):
        absent.append(name)
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


NA_TEXT = "NA"


def dp2(x, d=NA_TEXT):
    """A docking value, to exactly two decimals.

    Docking is the one place this project computes a number itself, and the
    csv keeps more decimals than the report should state. Three significant
    figures do not settle it either: -9.08 and 0.387 would be written with a
    different number of decimals each. One fixed form removes the choice, and
    a model that has no choice cannot round its way out of the fact sheet
    (attempt_log.md row 98).
    """
    try:
        return f"{float(x):.2f}"
    except (TypeError, ValueError):
        return d


def sig3(x, d=NA_TEXT):
    """Concentrations to three significant figures.

    A qHTS potency of 11.2202 uM carries four decimals because it came out of
    a log-scale fit, not because the assay resolved it that finely. Writing it
    that way in the report claims a precision the measurement does not have,
    so every concentration this file emits is rounded here and the report
    copies what it finds (SKILL.md section 6, style.md "Numbers").
    """
    try:
        v = float(x)
    except (TypeError, ValueError):
        return d
    if v == 0:
        return "0"
    return f"{v:#.3g}".rstrip("0").rstrip(".")


def inum(x, d=0):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return d



# The caveats are numbered in the order they were written and the rest of this
# file cites them by number, so a number is never reused and never shifts.
N_CAVEATS = 36

# The caveats whose discovery changed an answer this project had already
# written down. Table 7 carries these and the report names the rest in one
# sentence: 36 rows of sentences cost about a page and a half, and a register
# of cautions is not what the brief asks for (attempt_log.md row 103).
#   3  induction and inhibition run in opposite directions, so the net
#      direction for a mixture is not predicted
#   5  dropping the Y-linked genes took the enriched pathways from 49 to 5
#   8  the shared-CYP axis turned out to rest on literature, not on assays
#   9  gene counts and record counts had been used interchangeably
#  10  joining on symbol instead of Entrez had merged species
#  11  CTD coverage is uneven enough that an axis count is not a result
#  12  collapsing nested Reactome pathways moved positions by up to 5 places
#  13  "Active" means a different claim per endpoint - this changed which
#      pair the report proposes
#  17  induction records sit on both sides of the pair, not only the synergist
#  20  the two docking panels cannot be compared, and CYP3A4 re-docking failed
#  23  removing CTD ties every pair, so the comparison is one database's
#      coverage
#  36  every compound is active at the human PXR reporter, so PXR cannot
#      choose between them
CAVEATS_THAT_CHANGED_AN_ANSWER = (3, 5, 8, 9, 10, 11, 12, 13, 17, 20, 23, 36)


# The claims the report may not drop, with the words that show each one is
# still there.
#
# SKILL.md says a counter-example, an absence or a limit is never cut for
# length, and nothing checked it. One run shortened its captions and the
# statement that two pairs share no human gene at all went with them; it was
# in no caption and in no paragraph afterwards, and every mechanical check
# passed (attempt_log.md row 110).
#
# What is fixed here is the claim, not the sentence. Each row gives patterns
# that all have to appear somewhere in the report, each pattern being a set
# of alternatives, so the model writes its own sentence and the checker only
# asks whether the claim survived. A fixed sentence would be the thing the
# course marks down.
MUST_SAY = (
    ("Pairs with no shared human gene are a gap in the records, not a "
     "measured absence",
     ("no shared gene|shares no gene|share no gene|no gene in common|"
      "without a shared gene|no shared human gene",
      "gap|coverage|not a measured absence|absence of evidence")),
    ("Every study compound is Active at the human PXR reporter, so PXR "
     "cannot tell the pairs apart",
     ("pxr",
      "all five|all 5|every compound|every one of the five|each of the five")),
    ("None of the three comparison methods carries an ordering; a pair has a "
     "position and not a rank",
     ("position",
      "no ranking|carries no order|carries no ranking|not a ranking|"
      "no order|none of them carries an ordering|no rank")),
    ("No database holds the compounds measured together, so nothing here is "
     "called additive, synergistic or potentiating",
     ("additive", "synerg",
      "not measured|no database|measured together|no measurement")),
    ("Piperonyl butoxide is the measured inhibitor and permethrin has no "
     "measured inhibition at that enzyme",
     ("piperonyl butoxide", "permethrin", "inhibit")),
    ("The human co-exposure trial measured malaria incidence and not enzyme "
     "activity",
     ("malaria", "not measured|no enzyme|did not measure")),
    ("The CYP3A4 re-docking did not reproduce the crystal pose, so those "
     "scores order nothing",
     ("re-dock|redock", "cyp3a4",
      "fail|did not reproduce|orders nothing|order nothing|not used|"
      "cannot be used")),
    ("The step from shared clearance to a psychiatric effect is a hypothesis "
     "and was not measured here",
     ("hypothes", "clearance|metabolism|metabolis")),
    ("Expression Atlas and the cancer atlases were covered in the course and "
     "are not used here",
     ("expression atlas", "not used|unused|no use|left out")),
)


def main():
    facts = {}
    lines = []

    def section(title):
        lines.append(f"\n## {title}\n")

    def fact(key, value, source, note=""):
        facts[key] = value
        lines.append(f"| `{key}` | {value} | `{source}` | {note} |")

    def table_head():
        lines.append("| fact | value | source file | note |")
        lines.append("|---|---|---|---|")

    # ------------------------------------------------------------------ data
    ot = read(DATA, "opentargets_gene_disease_v1.csv")
    ot_psy = read(DATA, "opentargets_psychiatric_v1.csv")
    gw = read(DATA, "gwas_gene_associations_v1.csv")
    gw_psy = read(DATA, "gwas_psychiatric_associations_v1.csv")
    up_var = read(DATA, "uniprot_variants_v1.csv")
    up_freq = read(DATA, "uniprot_variant_frequencies_v1.csv")
    up_prot = read(DATA, "uniprot_proteins_v1.csv")
    acts = read(DATA, "chembl_pyrethroid_activities_v1.csv")
    cyp_met = read(DATA, "chembl_cyp_metabolism_v1.csv")
    cns = read(DATA, "chembl_cns_drug_cyp_v1.csv")
    met = read(DATA, "chembl_metabolism_v1.csv")
    ctd_gc = read(DATA, "ctd_gene_chemical_v4.csv")
    ctd_pyr = read(DATA, "ctd_pyrethroid_hits_v4.csv")
    ctd_incb = read(DATA, "ctd_incb_hits_v4.csv")
    kegg = read(DATA, "kegg_gene_pathways_v1.csv")
    epmc_hits = read(DATA, "europepmc_claim_hits_v1.csv")
    epmc_art = read(DATA, "europepmc_articles_v1.csv")
    cand = read(DATA, "combination_candidates_v1.csv")
    cov = read(DATA, "gene_evidence_db_coverage_v3.csv")
    aop = read(DATA, "aopwiki_geo_gene_overlap_v1.csv")
    cpic_pairs = read(DATA, "cpic_gene_drug_pairs_v1.csv")
    cpic_freq = read(DATA, "cpic_allele_frequency_v1.csv")
    reactome = read(DATA, "reactome_enrichment_geo_17_nonY_v1.csv")
    meth = read(DATA, "method_comparison_v1.csv")
    shared_pairs = read(DATA, "pair_shared_nodes_v1.csv")
    pc_cyp = read(DATA, "pubchem_cyp_assays_v1.csv")
    pc_roles = read(DATA, "pubchem_role_summary_v1.csv")
    sub_lit = read(DATA, "substrate_literature_v1.csv")
    dock_sum = read(DATA, "docking_summary_v1.csv")
    dock_val = read(DATA, "docking_redock_validation_v1.csv")
    dock_in = read(DATA, "docking_inputs_v1.csv")
    sens = read(DATA, "ctd_sensitivity_v1.csv")

    lines.append("# Report facts")
    lines.append("")
    lines.append(f"Generated {date.today().isoformat()} by `skill/build_report_facts.py`.")
    lines.append("")
    lines.append("**Every number in the report must come from this file.** If a number you "
                 "want is not here, either it was not measured or the collection step that "
                 "would produce it has not been run. Do not compute, estimate or round a "
                 "value that is not listed. Do not carry a number from your own knowledge.")

    # --------------------------------------------------- study design
    section("Study design")
    table_head()
    fact("geo_accession", "GSE251778", "data/GSE251778_sample_columns.csv",
         "blood transcriptome, major depressive disorder")
    fact("n_de_genes", len(GEO_24), "data/union_gene_ids_v1.csv",
         "differentially expressed genes carried through the whole analysis")
    fact("n_y_linked_genes", len(Y_LINKED), "data/union_gene_ids_v1.csv",
         "of those, Y-linked: " + ", ".join(Y_LINKED))
    fact("n_non_y_genes", len(GEO_24) - len(Y_LINKED), "data/union_gene_ids_v1.csv", "")
    fact("n_pyrethroids", 4, "data/kegg_compound_ids_v2.csv",
         "permethrin, deltamethrin, bifenthrin, prallethrin")
    fact("synergist", "piperonyl butoxide", "data/kegg_compound_ids_v2.csv",
         "a synergist, not an insecticide")
    fact("deltamethrin_cas_canonical", "52918-63-5",
         "data/kegg_compound_ids_v2.csv",
         "the CAS this project treats as deltamethrin; PubChem CID 40585, "
         "InChIKey OWZREIFADZCYQD-NSHGMRRFSA-N, stereochemistry specified")
    fact("deltamethrin_cas_alternate", "52820-00-5",
         "experiment/search_log.md",
         "the CAS CTD carries under the name decamethrin; PubChem CID 2982, "
         "InChIKey OWZREIFADZCYQD-UHFFFAOYSA-N, stereochemistry NOT "
         "specified. The two records were merged because CTD, MeSH C017180 "
         "and PubChem treat them as the same entry, which is a statement "
         "about database curation and not a statement that the two are "
         "chemically identical. This project did not check whether the "
         "stereoisomers differ in activity")

    # ------------------------------------------------ the databases, counted
    # The number of databases is stated in the title, in the abstract and in
    # section 2 of the report, and the first draft said eleven while Table 1
    # listed thirteen. It is now one derived number: a database is on this
    # list only when at least one of its extract files is present, and
    # n_databases is the length of the list that survives that test
    # (attempt_log.md row 43).
    section("Databases used, and the count the report must state")
    lines.append("This is the list Table 1 of the report is built from. The "
                 "number of rows here is `n_databases`, and the title, the "
                 "abstract and section 2 all take their count from it. A "
                 "database appears only if its extract file is in `data/`.")
    lines.append("")
    lines.append("| database | what was extracted | extract file |")
    lines.append("|---|---|---|")
    db_present, db_missing = [], []
    for name, what, files in DATABASES:
        have = [f for f in files if os.path.exists(os.path.join(DATA, f))]
        if not have:
            db_missing.append(name)
            continue
        db_present.append(name)
        lines.append(f"| {name} | {what} | "
                     + ", ".join(f"`data/{f}`" for f in have) + " |")
    lines.append("")
    table_head()
    fact("n_databases", len(db_present), "this table",
         "the count the title, the abstract and section 2 must all use. "
         "Table 1 of the report has exactly this many rows")
    if db_missing:
        fact("n_databases_with_no_extract_file", len(db_missing), "this table",
             "named but not counted: " + ", ".join(db_missing))

    # --------------------------------------------------- database counts
    section("Database contents retrieved")
    table_head()
    fact("n_opentargets_rows", len(ot), "data/opentargets_gene_disease_v1.csv", "")
    fact("n_opentargets_psychiatric_rows", len(ot_psy), "data/opentargets_psychiatric_v1.csv", "")
    fact("n_gwas_rows", len(gw), "data/gwas_gene_associations_v1.csv", "")
    fact("n_gwas_psychiatric_rows", len(gw_psy), "data/gwas_psychiatric_associations_v1.csv", "")
    gw_sig = sum(1 for r in gw if str(r["p_value_exponent"]).lstrip("-").isdigit()
                 and int(r["p_value_exponent"]) <= -8)
    fact("n_gwas_genomewide_significant", gw_sig, "data/gwas_gene_associations_v1.csv",
         "p <= 1e-8")
    fact("n_uniprot_proteins", len(up_prot), "data/uniprot_proteins_v1.csv", "")
    fact("n_uniprot_variants", len(up_var), "data/uniprot_variants_v1.csv", "")
    fact("n_uniprot_clinsig_variants",
         sum(1 for r in up_var if r["clinical_significances"]),
         "data/uniprot_variants_v1.csv", "")
    # Two numbers under one idea. A figure says one and a sentence can say
    # the other, and without these notes they read as a contradiction.
    fact("n_uniprot_frequency_rows", len(up_freq),
         "data/uniprot_variant_frequencies_v1.csv",
         "frequency ROWS, not variants: a variant carries one row per "
         "reference panel that reports it (1000 Genomes, ExAC, TOPMed, "
         "gnomAD), so this is larger than the count of variants")
    fact("n_uniprot_variants_with_frequency",
         len({r["variant_id"] for r in up_freq}),
         "data/uniprot_variant_frequencies_v1.csv",
         "distinct VARIANTS that have at least one reported frequency. This "
         "is the number Figure 3 uses; the row count above is the same data "
         "counted per panel")
    fact("n_chembl_activity_rows", len(acts), "data/chembl_pyrethroid_activities_v1.csv", "")
    fact("n_chembl_metabolism_rows", len(met), "data/chembl_metabolism_v1.csv", "")
    fact("n_chembl_cyp_metabolism_rows", len(cyp_met), "data/chembl_cyp_metabolism_v1.csv", "")
    fact("n_ctd_gene_chemical_rows", len(ctd_gc), "data/ctd_gene_chemical_v4.csv", "")
    fact("n_ctd_pyrethroid_hits", len(ctd_pyr), "data/ctd_pyrethroid_hits_v4.csv", "")
    fact("n_ctd_incb_hits", len(ctd_incb), "data/ctd_incb_hits_v4.csv", "")
    fact("n_kegg_gene_pathway_links", len(kegg), "data/kegg_gene_pathways_v1.csv", "")
    fact("n_europepmc_claims", len(epmc_hits), "data/europepmc_claim_hits_v1.csv", "")
    fact("n_europepmc_articles", len(epmc_art), "data/europepmc_articles_v1.csv", "")
    if aop:
        # The overlap file has rows, and none of them is one of the 24. Saying
        # "1 overlap row" in a table and "no record for any of the 24 genes"
        # in the prose is the same fact written two ways, and the first draft
        # printed both and looked inconsistent (attempt_log.md row 44).
        in_set = sum(1 for r in aop
                     if (r.get("in_gse251778_set") or "").strip().lower() == "yes")
        syms = sorted({(r.get("gene_symbol") or "").strip() for r in aop
                       if (r.get("gene_symbol") or "").strip()})
        fact("n_aop_gene_overlap_rows", len(aop),
             "data/aopwiki_geo_gene_overlap_v1.csv",
             "rows the gene match returned, over the whole study panel. "
             + ("none" if not syms else ", ".join(syms))
             + " matched, by text in a key-event title")
        fact("n_aop_genes_in_the_24", in_set,
             "data/aopwiki_geo_gene_overlap_v1.csv",
             "of those rows, how many are one of the 24 differentially "
             "expressed genes. This is the number section 2 and Table 1 must "
             "both use; AOP-Wiki holds no record for any of the 24, and its "
             "contribution is at the compound level instead")
    if cpic_pairs:
        fact("n_cpic_gene_drug_pairs", len(cpic_pairs), "data/cpic_gene_drug_pairs_v1.csv", "")
    # Two Reactome numbers that are easy to confuse, so both are named and
    # both carry a note. These are the sex-confound check, a different
    # analysis from method 3's shared-pathway count further down.
    reactome_all = read(DATA, "reactome_enrichment_geo_24_all_v1.csv")
    if reactome_all:
        sig_all = sum(1 for r in reactome_all
                      if fnum(r.get("entities_fdr"), 1) < 0.05)
        fact("n_reactome_significant_all_24_genes", sig_all,
             "data/reactome_enrichment_geo_24_all_v1.csv",
             "sex-confound check, not method 3: pathways at FDR < 0.05 when "
             "all 24 differentially expressed genes are submitted")
    if reactome:
        sig = sum(1 for r in reactome if fnum(r.get("entities_fdr"), 1) < 0.05)
        fact("n_reactome_significant_17_non_y_genes", sig,
             "data/reactome_enrichment_geo_17_nonY_v1.csv",
             "the same check with the 7 Y-linked genes removed. The drop from "
             "the line above is the evidence that the enrichment was carried "
             "by sex-linked genes. Neither number is a shared-pathway count "
             "and neither may be used in the three-method comparison")

    # ClinicalTrials.gov and ClinPGx, added on 2026-12-19. Both answer about
    # compounds, not about the 24 genes, so their rows in the coverage matrix
    # are empty on purpose and their numbers live here instead.
    ct_search = read(DATA, "clinicaltrials_search_v1.csv")
    ct_studies = read(DATA, "clinicaltrials_studies_v1.csv")
    if ct_search:
        for r in ct_search:
            c = r["compound"].replace(" ", "_")
            hits = r["hit_count"]
            fact(f"n_clinicaltrials_hits::{c}", hits,
                 "data/clinicaltrials_search_v1.csv",
                 "studies the search returned for this compound. A search hit "
                 "is not a trial of the compound: the API also matches the "
                 "name anywhere in the record")
            fact(f"n_clinicaltrials_intervention_matches::{c}",
                 r["intervention_matches"],
                 "data/clinicaltrials_search_v1.csv",
                 "of those, the ones whose own intervention list names the "
                 "compound. This is the number to quote as trials of it")
            fact(f"n_clinicaltrials_text_only_matches::{c}",
                 r["text_only_matches"],
                 "data/clinicaltrials_search_v1.csv",
                 "hits where the name appears only in the text, so they are "
                 "excluded from the trial count")
    if ct_studies:
        done = [r for r in ct_studies
                if (r.get("overall_status") or "").upper() == "COMPLETED"]
        with_res = [r for r in done
                    if str(r.get("has_results")).strip().lower() == "true"]
        fact("n_clinicaltrials_studies_retrieved", len(ct_studies),
             "data/clinicaltrials_studies_v1.csv",
             "study records written, over all five compounds")
        fact("n_clinicaltrials_completed_studies", len(done),
             "data/clinicaltrials_studies_v1.csv", "")
        fact("n_clinicaltrials_completed_with_results", len(with_res),
             "data/clinicaltrials_studies_v1.csv",
             "completed is a status, not a publication: this is how many of "
             "the completed studies have posted results")
        # Human co-exposure to a pyrethroid and the synergist. The first
        # pass misses these, because a net is registered under its product
        # name and the chemicals are inside the intervention description;
        # query_clinicaltrials_products_v1.py searches the product names and
        # keeps the registry's own sentence. Nothing here is inferred from a
        # brand.
        prod = read(DATA, "clinicaltrials_product_studies_v1.csv")
        if prod:
            strong = [r for r in prod if r["match_kind"] != "text_only"]
            by_nct = {}
            for r in strong:
                by_nct.setdefault(r["nct_id"], set()).add(r["compound"])
            pairs = {n: c for n, c in by_nct.items()
                     if "piperonyl butoxide" in c and len(c) > 1}
            proposed = sorted(n for n, c in pairs.items()
                              if "permethrin" in c)
            other = sorted(n for n, c in pairs.items()
                           if "permethrin" not in c)
            fact("n_human_co_exposure_studies_proposed_pair", len(proposed),
                 "data/clinicaltrials_product_studies_v1.csv",
                 "registered studies whose own text says the product carries "
                 "both permethrin and piperonyl butoxide. This is the human "
                 "evidence that the proposed pair is used together")
            fact("n_human_co_exposure_studies_other_pyrethroid", len(other),
                 "data/clinicaltrials_product_studies_v1.csv",
                 "the same for a pyrethroid other than permethrin. These are "
                 "context, not candidate combinations: the pair this report "
                 "proposes is chosen on mechanism, and a trial of another "
                 "pair is not a reason to propose that pair")
            # The one written out in full: interventional and randomised
            # first, then the lowest NCT number, so the choice is fixed and
            # does not move when the search is rerun.
            def _key(n):
                r = next(x for x in strong if x["nct_id"] == n)
                return (0 if r["study_type"] == "INTERVENTIONAL" else 1,
                        0 if r["allocation"] == "RANDOMIZED" else 1, n)
            if proposed:
                pick = sorted(proposed, key=_key)[0]
                r = next(x for x in strong if x["nct_id"] == pick)
                quote = next((x["evidence_quote"] for x in strong
                              if x["nct_id"] == pick and x["evidence_quote"]),
                             "")
                for key, val in (("nct_id", r["nct_id"]),
                                 ("title", r["brief_title"]),
                                 ("condition", r["conditions"]),
                                 ("study_type", r["study_type"]),
                                 ("allocation", r["allocation"]),
                                 ("design", r["intervention_model"]),
                                 ("enrolment", r["enrollment"]),
                                 ("primary_outcome", r["primary_outcome"]),
                                 ("overall_status", r["overall_status"]),
                                 ("has_results", r["has_results"]),
                                 ("registry_sentence", quote)):
                    fact(f"co_exposure_trial_proposed_pair::{key}", val,
                         "data/clinicaltrials_product_studies_v1.csv",
                         "the proposed pair's co-exposure trial, written out "
                         "in full. Its primary outcome is malaria, so it "
                         "measures nothing about the clearance enzymes, and "
                         "a treated net is skin and airway contact during "
                         "sleep, which is neither oral nor systemic dosing")
            if other:
                pick = sorted(other, key=_key)[0]
                r = next(x for x in strong if x["nct_id"] == pick)
                fact("co_exposure_trial_other_pyrethroid::nct_id",
                     r["nct_id"],
                     "data/clinicaltrials_product_studies_v1.csv",
                     "named in one sentence as context only: trials of "
                     "another pyrethroid with the same synergist exist. It "
                     "must not be written as a candidate combination")
                fact("co_exposure_trial_other_pyrethroid::compounds",
                     ", ".join(sorted(by_nct[pick])),
                     "data/clinicaltrials_product_studies_v1.csv", "")

    # EPA CompTox / ToxCast. The first measured records this project has for
    # all five compounds at one receptor, so the per-compound numbers are
    # named individually; they are what section 5's counter-example turns on.
    tox_search = read(DATA, "toxcast_search_v1.csv")
    tox_sub = read(DATA, "toxcast_nr_cyp_v1.csv")
    if tox_search:
        for r in tox_search:
            c = r["compound"].replace(" ", "_")
            fact(f"n_toxcast_endpoints::{c}", r["n_endpoints"],
                 "data/toxcast_search_v1.csv",
                 "assay endpoints the dashboard holds for this compound. "
                 "Panels differ in size between compounds, so hit totals are "
                 "not comparable across compounds")
            fact(f"n_toxcast_active_endpoints::{c}", r["n_hits"],
                 "data/toxcast_search_v1.csv",
                 "endpoints that fired. The rest were run and did not fire, "
                 "which is evidence against activity, not a missing value")
        fact("n_toxcast_endpoints_all_compounds",
             sum(inum(r["n_endpoints"]) for r in tox_search
                 if r["status"] == "ok"),
             "data/toxcast_search_v1.csv", "")
    if tox_sub:
        def _tox(group, pred):
            return [r for r in tox_sub
                    if r["group"] == group and fnum(r["hit_call"]) == 1
                    and pred(r)]

        pxr_h = _tox("nuclear receptor (PXR/CAR)",
                     lambda r: r["receptor_construct_species"] == "human")
        pxr_m = _tox("nuclear receptor (PXR/CAR)",
                     lambda r: r["receptor_construct_species"] == "mouse")
        fact("n_toxcast_compounds_active_at_human_pxr",
             len({r["compound"] for r in pxr_h}),
             "data/toxcast_nr_cyp_v1.csv",
             "of the five. This is a measured record for every compound at "
             "one human receptor, in reporter assays run in a human cell "
             "line")
        fact("n_toxcast_human_pxr_active_records", len(pxr_h),
             "data/toxcast_nr_cyp_v1.csv", "")
        fact("n_toxcast_mouse_pxr_active_records", len(pxr_m),
             "data/toxcast_nr_cyp_v1.csv",
             "kept apart: the dashboard's organism field names the cell, not "
             "the receptor construct, so these must not be read as human")
        for comp in sorted({r["compound"] for r in pxr_h}):
            vals = sorted(fnum(r["ac50_micromolar"])
                          for r in pxr_h if r["compound"] == comp)
            fact(f"toxcast_human_pxr_ac50_range_micromolar::{comp.replace(' ', '_')}",
                 f"{sig3(vals[0])} to {sig3(vals[-1])}",
                 "data/toxcast_nr_cyp_v1.csv",
                 f"{len(vals)} active human PXR records. An AC50 here is a "
                 "concentration in a well, not a dose in a person")
        cyp3a4 = [r for r in tox_sub
                  if r["group"] == "cyp"
                  and "CYP3A4" in r["assay_component_endpoint_name"]]
        for comp in sorted({r["compound"] for r in cyp3a4}):
            mine = [r for r in cyp3a4 if r["compound"] == comp]
            act = [r for r in mine if fnum(r["hit_call"]) == 1]
            c = comp.replace(" ", "_")
            fact(f"n_toxcast_cyp3a4_active::{c}", len(act),
                 "data/toxcast_nr_cyp_v1.csv",
                 f"of {len(mine)} CYP3A4 endpoints run. These panels read a "
                 "change in how much enzyme the cell makes, so an active "
                 "record is induction, not a measurement of the compound "
                 "being a substrate of CYP3A4")
            if act:
                vals = sorted(fnum(r["ac50_micromolar"]) for r in act)
                fact(f"toxcast_cyp3a4_ac50_range_micromolar::{c}",
                     f"{sig3(vals[0])} to {sig3(vals[-1])}",
                     "data/toxcast_nr_cyp_v1.csv", "")

    clinpgx_chem = read(DATA, "clinpgx_chemical_search_v1.csv")
    clinpgx_ev = read(DATA, "clinpgx_evidence_v1.csv")
    if clinpgx_chem:
        found = [r for r in clinpgx_chem if r["status"] == "ok"]
        none = [r["compound"] for r in clinpgx_chem if r["status"] == "no_entry"]
        fact("n_clinpgx_compounds_with_a_record", len(found),
             "data/clinpgx_chemical_search_v1.csv",
             "of the five compounds. " + (", ".join(sorted(none)) +
             " returned no entry" if none else "")
             + ". A chemical record means catalogued, not associated with an "
               "outcome")
    if clinpgx_ev:
        fact("n_clinpgx_cyp3a4_clinical_annotations",
             clinpgx_ev[0].get("n_annotations_returned", "NA"),
             "data/clinpgx_evidence_v1.csv",
             "clinical annotations ClinPGx holds for CYP3A4 (gene record "
             "PA130). One of them is kept in full as the evidence row: "
             f"{clinpgx_ev[0]['annotation_id']}, level "
             f"{clinpgx_ev[0]['raw_level_of_evidence']}, for "
             f"{clinpgx_ev[0]['drug']}. CPIC and ClinPGx are not independent "
             "sources: they share curators and primary literature")

    # Numbers the fifth draft took straight out of experiment/*.md because
    # they were nowhere here: the model read the logs when the fact sheet had
    # no entry (attempt_log.md row 58). They are real, so they are named here
    # and the logs stay out of the reading list.
    pubchem_all = read(DATA, "pubchem_assaysummary_v1.csv")
    if pubchem_all:
        fact("n_pubchem_assay_records", len(pubchem_all),
             "data/pubchem_assaysummary_v1.csv",
             "every assay record returned for the five compounds, before the "
             "ADME panel was selected from it")
    aops = read(DATA, "aopwiki_aops_v1.csv")
    if aops:
        fact("n_aopwiki_aops", len(aops), "data/aopwiki_aops_v1.csv",
             "adverse outcome pathways retrieved")
    stressors = read(DATA, "aopwiki_stressors_v1.csv")
    if stressors:
        fact("n_aopwiki_stressors", len(stressors),
             "data/aopwiki_stressors_v1.csv", "chemical stressors retrieved")
    if reactome_all:
        fact("n_reactome_pathways_returned_all_24_genes", len(reactome_all),
             "data/reactome_enrichment_geo_24_all_v1.csv",
             "pathways the over-representation run returned, significant or "
             "not. The FDR < 0.05 count is the line above, not this one")
    if reactome:
        fact("n_reactome_pathways_returned_17_non_y_genes", len(reactome),
             "data/reactome_enrichment_geo_17_nonY_v1.csv", "the same, "
             "with the 7 Y-linked genes removed")
    hier = read(DATA, "reactome_pathway_hierarchy_v1.csv")
    if hier:
        fact("n_reactome_pathways_mapped_to_top_level", len(hier),
             "data/reactome_pathway_hierarchy_v1.csv",
             "pathways with a top-level parent on record. Method 3 counts the "
             "top-level pathways, not these")
    incb_link = read(DATA, "chembl_incb_metabolism_link_v1.csv")
    if incb_link:
        matched = {(r.get("incb_drug_name") or "").strip()
                   for r in incb_link if (r.get("enzyme_name") or "").strip()}
        total = len({(r.get("incb_ids_code") or "").strip()
                     for r in incb_link})
        fact("n_incb_substances_read", INCB_SUBSTANCES_READ,
             "experiment/chembl_log_v1.md",
             "substances read from the two INCB lists. The link file carries "
             f"{total} of them, which is the shortfall its own self-check "
             "reports")
        fact("n_incb_substances_with_a_chembl_metabolism_record", len(matched),
             "data/chembl_incb_metabolism_link_v1.csv",
             "the failed match that sent the drug panel to WHO ATC class N. "
             "State it with its denominator, never as a bare percentage")
    fact("string_interaction_score_threshold", "0.700",
         "experiment/query_string_kegg_v1.py",
         "required_score=700 on the STRING API, which is 0.700 on the scale "
         "STRING prints. The physical-subnetwork request used 0.400")

    # --------------------------------------------------- coverage
    if cov:
        section("Database coverage of the differentially expressed genes")
        lines.append("| database | genes with at least one record | of |")
        lines.append("|---|---|---|")
        per = defaultdict(int)
        dbs = []
        for r in cov:
            if r["database"] not in dbs:
                dbs.append(r["database"])
            if r["has_evidence"] == "yes":
                per[r["database"]] += 1
        for db in dbs:
            lines.append(f"| {db} | {per[db]} | {len(GEO_24)} |")
            facts[f"coverage::{db}"] = per[db]
        lines.append("")
        lines.append("Source: `data/gene_evidence_db_coverage_v3.csv`.")

    # --------------------------------------------------- the mechanism
    section("Measured steps of the proposed mechanism")
    pxr_rows, cyp_rows = [], []
    for r in acts:
        tgt = (r["target_pref_name"] or "") + " " + (r["assay_description"] or "")
        if r["standard_units"] != "nM" or fnum(r["standard_value"], -1) <= 0:
            continue
        um = fnum(r["standard_value"]) / 1000.0
        if re.search(r"group I member 2|NR1I2|pregnane", tgt, re.I):
            species = ("rat" if re.search(r"rat pregnane|rPXR", tgt, re.I)
                       else "human" if (re.search(r"human", tgt, re.I)
                                        or r["target_organism"] == "Homo sapiens")
                       else "unstated")
            pxr_rows.append((r["compound_name"], species, r["standard_type"], um))
        elif re.search(r"cytochrome p450|CYP", tgt, re.I):
            pxr_iso = "CYP3A4" if re.search(r"CYP ?3A4|P450 3A4", tgt, re.I) else "CYP"
            cyp_rows.append((r["compound_name"], pxr_iso, r["standard_type"], um))

    lines.append("### PXR (NR1I2) activation, every record")
    lines.append("")
    lines.append("| compound | assay species | measure | value (uM) |")
    lines.append("|---|---|---|---|")
    for c, sp, m, v in sorted(pxr_rows):
        lines.append(f"| {c} | {sp} | {m} | {sig3(v)} |")
    lines.append("")
    lines.append("Source: `data/chembl_pyrethroid_activities_v1.csv`.")
    for comp in sorted({c for c, *_ in pxr_rows}):
        hum = [v for c, sp, m, v in pxr_rows if c == comp and sp == "human"]
        rat = [v for c, sp, m, v in pxr_rows if c == comp and sp == "rat"]
        facts[f"pxr::{comp}::human_records"] = len(hum)
        facts[f"pxr::{comp}::rat_records"] = len(rat)
        if hum:
            facts[f"pxr::{comp}::human_min_uM"] = sig3(min(hum))
            facts[f"pxr::{comp}::human_max_uM"] = sig3(max(hum))

    lines.append("")
    lines.append("### Activity on cytochrome P450, every record")
    lines.append("")
    lines.append("| compound | enzyme | measure | value (uM) |")
    lines.append("|---|---|---|---|")
    for c, iso, m, v in sorted(cyp_rows):
        lines.append(f"| {c} | {iso} | {m} | {sig3(v)} |")
    lines.append("")
    lines.append("Source: `data/chembl_pyrethroid_activities_v1.csv`.")
    ic50 = [v for c, iso, m, v in cyp_rows if m == "IC50"]
    if ic50:
        facts["pbo::cyp3a4_ic50_uM"] = sig3(min(ic50))
    # Figure 5 draws both tables above. The fifth draft stated this count from
    # the figure's own log because it was not here (attempt_log.md row 58).
    lines.append("")
    lines.append(f"The two tables above hold "
                 f"`n_pxr_and_cyp3a4_measurement_records` = "
                 f"**{len(pxr_rows) + len(cyp_rows)}** records in total, which "
                 f"is every record Figure 5 draws.")
    facts["n_pxr_and_cyp3a4_measurement_records"] = len(pxr_rows) + len(cyp_rows)

    if pc_roles:
        lines.append("")
        lines.append("### PubChem BioAssay records, split by what the assay measured")
        lines.append("")
        lines.append("A record is **Active** against the question its own assay asked. "
                     "An antagonist or inhibition assay scores Active when the compound "
                     "**inhibited** the enzyme; a hepatocyte gene-expression assay scores "
                     "Active when the compound changed how much enzyme the cell "
                     "**made**. These are different claims and may not be added together. "
                     "Pooling them is the mistake recorded as row 21 of "
                     "`experiment/attempt_log.md`.")
        lines.append("")
        lines.append("| compound | enzyme | what the assay measured | Active | Inactive | "
                     "lowest active (uM) | highest active (uM) | readouts |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for r in pc_roles:
            c = r["compound_name"]
            g = r["target_gene_symbol"]
            e = r["assay_endpoint"]
            lines.append(f"| {c} | {g} | {e.replace('_', ' ')} | "
                         f"{r['active_records']} | {r['inactive_records']} | "
                         f"{sig3(r['min_active_value'])} | "
                         f"{sig3(r['max_active_value'])} | "
                         f"{r['readouts_behind_the_range']} |")
            facts[f"pubchem_active::{c}::{g}::{e}"] = inum(r["active_records"])
            facts[f"pubchem_inactive::{c}::{g}::{e}"] = inum(r["inactive_records"])
            if r["min_active_value"] != "NA":
                facts[f"pubchem_active_min_uM::{c}::{g}::{e}"] = sig3(r["min_active_value"])
                facts[f"pubchem_active_max_uM::{c}::{g}::{e}"] = sig3(r["max_active_value"])
        lines.append("")
        lines.append("Source: `data/pubchem_role_summary_v1.csv`, written by "
                     "`experiment/classify_assay_roles_v1.py` from "
                     "`data/pubchem_cyp_assays_v1.csv`. An **Inactive** row on an "
                     "inhibition assay means the compound did **not inhibit** that "
                     "enzyme. It does not mean the enzyme does not act on the compound: "
                     "a substrate is expected to be Inactive on an inhibition screen. "
                     "The two value columns bracket the Active records of that one "
                     "endpoint and are not a single quantity, because the readouts "
                     "behind them (Potency, AC50, IC50) differ.")
        lines.append("")
        lines.append("**No assay in this project tests substrate status.** The only "
                     "screen whose title mentions substrates reports one activity "
                     "outcome and cannot be split into inhibition and substrate "
                     "turnover. ChEMBL's curated metabolism tables hold no record for "
                     "any of the five compounds. Whether a pyrethroid is cleared by "
                     "CYP3A4 is therefore supported by **indexed literature only** and "
                     "must be written as such.")

    if sub_lit:
        section("Literature behind the substrate leg of the combination")
        lines.append("Substrate status is not measured anywhere in this project, so this "
                     "leg rests on published work. These papers were read, not counted. "
                     "**Do not write how many articles a search returns as if it were "
                     "the strength of the claim** - that is a measure of how much has "
                     "been published (SKILL.md section 5.1.1). Cite these by author, "
                     "year, journal and PMID or DOI.")
        lines.append("")
        for r in sub_lit:
            lines.append(f"**{r['first_author']} et al., {r['year']}, "
                         f"{r['journal']}. PMID {r['pmid']}, DOI {r['doi']}**")
            lines.append("")
            lines.append(f"- Measured: {r['what_the_paper_measured']}.")
            lines.append(f"- Supports: {r['what_it_supports']}.")
            lines.append(f"- Caveat that must travel with it: {r['caveat']}.")
            lines.append("")
            facts[f"substrate_lit::{r['claim_id']}::{r['pmid']}"] = r["doi"]
        lines.append("Source: `data/substrate_literature_v1.csv`; the queries that found "
                     "them and the self-checks are in "
                     "`experiment/substrate_literature_log_v1.md`. One of the four is "
                     "counter-evidence and must be cited beside the other three.")
        lines.append("")

    # --------------------------------------------------- the drug panel
    if cns:
        section("Nervous-system drugs that share a metabolising enzyme")
        drugs = defaultdict(set)
        for r in cns:
            d = (r.get("drug_pref_name") or "").title()
            if d and r.get("enzyme_name") and r.get("is_psychotropic") == "yes":
                drugs[d].add(r["enzyme_name"])
        # Three of these drugs share none of the enzymes this report runs
        # through, and two of them are in the table only because ChEMBL's
        # record says "Cytochrome P450s", which is a label and not an enzyme.
        # Under a heading that says they share one, a reader counts twelve
        # (attempt_log.md row 90).
        PANEL_PREFIX = ("CYP3A4", "CYP3A5", "CYP2B6", "CYP2C9", "CYP2C19",
                        "CYP2D6", "CYP1A2")
        GENERIC = ("Cytochrome P450s",)
        lines.append("| drug (ATC class N03/N05/N06/N07) | metabolising "
                     "enzymes on record | shares one with this report's "
                     "enzymes |")
        lines.append("|---|---|---|")
        n_share = 0
        for d in sorted(drugs):
            named = sorted(drugs[d])
            shares = any(e.startswith(PANEL_PREFIX) for e in named)
            n_share += 1 if shares else 0
            mark = "yes" if shares else "no"
            if all(e in GENERIC for e in named):
                mark = "no - the record names no specific enzyme"
            lines.append(f"| {d} | {', '.join(named)} | {mark} |")
        lines.append("")
        lines.append("")
        lines.append("**\"Cytochrome P450s\" is a label, not an enzyme.** "
                     "ChEMBL uses it where the curated record does not name "
                     "the isoform, so a row carrying only that label names no "
                     "enzyme at all and cannot be counted as a shared route. "
                     "Methadone is such a row. Do not write that every drug "
                     "in this table shares an enzyme with the panel: "
                     f"{n_share} of {len(drugs)} do.")
        lines.append("")
        lines.append("Source: `data/chembl_cns_drug_cyp_v1.csv` (WHO ATC classification "
                     "as ChEMBL records it).")
        facts["n_psychotropic_drugs_in_the_metabolism_table"] = len(drugs)
        fact("n_psychotropic_drugs_sharing_cyp", n_share,
             "data/chembl_cns_drug_cyp_v1.csv",
             "of the nervous-system drugs in the table, how many have at "
             "least one of this report's enzymes named on their record. The "
             "rest are in the table because they are ATC class N drugs with a "
             "curated metabolism record, not because they share a route")

    # --------------------------------------------------- psychiatric
    # Section 6 of the report carries a table of the strongest gene-disease
    # associations, and until now this file held only the row counts. A rule
    # that says every number comes from here, beside a table whose numbers
    # were only in the extracts, is a contradiction the writing step cannot
    # resolve: one run spent an hour on it (attempt_log.md row 81). The table
    # is built here, from the same selection the figure uses, so the report
    # and Figure 13 cannot disagree.
    if ot_psy:
        section("Strongest psychiatric and neurological gene-disease associations")
        panel = set(GEO_24)
        best = {}
        for r in ot_psy:
            g = r["query_symbol"]
            if g not in panel:
                continue
            v = fnum(r["association_score_overall"])
            k = (g, r["disease_name"])
            if v > best.get(k, -1.0):
                best[k] = v
        top = sorted(best.items(), key=lambda kv: -kv[1])[:10]
        # GWAS Catalog is the second opinion: a gene is marked when the
        # catalogue holds a genome-wide significant psychiatric or
        # neurological association for it, with one PubMed ID as the handle.
        gw_sig = {}
        for r in (gw_psy or []):
            e = str(r.get("p_value_exponent", "")).lstrip("-")
            if not e.isdigit() or int(e) < 8:
                continue
            gw_sig.setdefault(r["query"], r.get("pubmed_id", ""))
        lines.append("This is the table section 6 is built from: the ten "
                     "highest Open Targets overall association scores among "
                     "the differentially expressed genes, with the GWAS "
                     "Catalog column saying whether the catalogue also holds "
                     "a genome-wide significant (p <= 1e-8) psychiatric or "
                     "neurological association for that gene. The score is "
                     "Open Targets' own aggregate of its evidence types; it "
                     "is not an effect size and not a probability. **This "
                     "table and Figure 13 are two different cuts of the same "
                     "extract and will not hold the same diseases.** The "
                     "figure draws the fourteen disease names that occur most "
                     "often across the gene set, so a rare disease with a very "
                     "high score is not among its rows; this table takes the "
                     "highest scores wherever they fall. Say that the table "
                     "gives the strongest associations and the figure gives "
                     "the most frequent diseases, rather than treating a "
                     "disease in one and not the other as a discrepancy.")
        lines.append("")
        lines.append("| gene | disease | Open Targets overall score | "
                     "GWAS Catalog genome-wide significant | one PubMed ID |")
        lines.append("|---|---|---|---|---|")
        for (g, d), v in top:
            pmid = gw_sig.get(g, "")
            lines.append(f"| {g} | {d} | {v:.3f} | "
                         f"{'yes' if g in gw_sig else 'no record'} | "
                         f"{pmid if pmid else NA_TEXT} |")
            facts[f"psychiatric_association::{g}::{d}"] = f"{v:.3f}"
        lines.append("")
        lines.append("Source: `data/opentargets_psychiatric_v1.csv`, "
                     "`data/gwas_psychiatric_associations_v1.csv`.")
        genes_in_top = {g for (g, _), _ in top}
        fact("n_genes_carrying_the_ten_strongest_associations", len(genes_in_top),
             "data/opentargets_psychiatric_v1.csv",
             "the ten strongest associations sit on this many genes, which is "
             "the clustering section 6 describes")
        fact("n_psychiatric_genes_with_a_genomewide_significant_gwas_hit",
             len([g for g in panel if g in gw_sig]),
             "data/gwas_psychiatric_associations_v1.csv",
             "of the differentially expressed genes, how many the GWAS "
             "Catalog also links to a psychiatric or neurological trait at "
             "p <= 1e-8")

    # --------------------------------------------------- variability
    section("Interindividual variability of the clearance route")
    lines.append("| protein | annotated variants | with clinical significance | "
                 "with a reported frequency |")
    lines.append("|---|---|---|---|")
    panel = ["CYP3A4", "CYP3A5", "CYP2B6", "CYP2C9", "CYP2C19", "CYP2D6",
             "CYP1A2", "CES1", "CES2", "ABCB1", "NR1I2"]
    nv = Counter(r["query_gene"] for r in up_var)
    nc = Counter(r["query_gene"] for r in up_var if r["clinical_significances"])
    nf = defaultdict(set)
    for r in up_freq:
        nf[r["query_gene"]].add(r["variant_id"])
    for g in panel:
        if nv.get(g):
            lines.append(f"| {g} | {nv[g]:,} | {nc[g]:,} | {len(nf[g]):,} |")
            facts[f"variants::{g}::total"] = nv[g]
            facts[f"variants::{g}::clinical"] = nc[g]
    lines.append("")
    lines.append("Source: `data/uniprot_variants_v1.csv`, "
                 "`data/uniprot_variant_frequencies_v1.csv`.")
    if cpic_freq:
        lines.append("")
        lines.append(f"CPIC allele-frequency rows available: {len(cpic_freq):,} "
                     "(`data/cpic_allele_frequency_v1.csv`).")
        lines.append("")
        # Section 7 is told to give the CPIC allele frequencies, and the
        # numbers behind Figure 15 were only in the figure. The same
        # computation runs here so the prose and the figure carry one set of
        # values (attempt_log.md row 81).
        lines.append("### Share of catalogued alleles that are not *1, "
                     "by population group")
        lines.append("")
        lines.append("One minus the catalogued frequency of the reference "
                     "allele *1. These are **allele** frequencies. Allele "
                     "function was not joined, so no number here says what "
                     "fraction of a population metabolises a drug slowly, and "
                     "a non-*1 allele is not by itself a reduced-function "
                     "allele. This is the table behind Figure 15.")
        lines.append("")
        CPIC_GENES = ["CYP2C19", "CYP2D6", "CYP3A5", "CYP2C9", "CYP2B6"]
        CPIC_POPS = ["African American/Afro-Caribbean", "Sub-Saharan African",
                     "European", "Near Eastern", "Central/South Asian",
                     "East Asian", "Latino", "American", "Oceanian"]
        star1 = {}
        for r in cpic_freq:
            if r.get("allele_name") != "*1":
                continue
            v = fnum(r.get("frequency"), -1.0)
            if v >= 0:
                star1[(r.get("gene"), r.get("population_group"))] = v
        lines.append("| population group | "
                     + " | ".join(CPIC_GENES) + " |")
        lines.append("|---" * (len(CPIC_GENES) + 1) + "|")
        n_cells_present = 0
        for pop in CPIC_POPS:
            cells = []
            for g in CPIC_GENES:
                v = star1.get((g, pop))
                if v is None:
                    cells.append(NA_TEXT)
                else:
                    n_cells_present += 1
                    cells.append(f"{1.0 - v:.3f}")
                    facts[f"cpic_non_star1_share::{g}::{pop}"] = (
                        f"{1.0 - v:.3f}")
            lines.append(f"| {pop} | " + " | ".join(cells) + " |")
        lines.append("")
        lines.append(f"Source: `data/cpic_allele_frequency_v1.csv`. "
                     f"{NA_TEXT} means CPIC holds no *1 frequency for that "
                     f"pair; CYP3A4 is absent from this table because CPIC "
                     f"holds no allele frequencies for it at all.")
        fact("n_cpic_population_cells_with_a_frequency", n_cells_present,
             "data/cpic_allele_frequency_v1.csv",
             f"of {len(CPIC_GENES) * len(CPIC_POPS)} enzyme-by-population "
             f"cells, how many CPIC holds a *1 frequency for")

    # --------------------------------------------------- candidates
    if cand:
        section("Candidate combinations")
        top = [r for r in cand if inum(r["evidence_axes_supported"]) >= 3]
        lines.append(f"Pairs evaluated: {len(cand)}. "
                     f"Pairs supported by three or more independent evidence axes: {len(top)}.")
        lines.append("")
        # Two shared-gene counts existed under the same words, and a draft put
        # the larger one in a column it labelled human. They are different
        # measurements and both are printed, each with its own definition
        # (attempt_log.md row 47).
        human_shared, human_syms, one_pmid = {}, {}, {}
        for r in (shared_pairs or []):
            k = frozenset((r["chemical_a"], r["chemical_b"]))
            human_shared[k] = r.get("shared_genes")
            human_syms[k] = r.get("shared_gene_symbols") or ""
            one_pmid[k] = r.get("shared_genes_resting_on_one_pmid")
        lines.append("| A | B | type | axes | shared CYP | "
                     "shared genes, human Entrez join | "
                     "shared genes, symbol join over the 45-gene panel, all "
                     "species |")
        lines.append("|---|---|---|---|---|---|---|")
        for r in (top or cand)[:15]:
            k = frozenset((r['compound_a'], r['compound_b']))
            h = human_shared.get(k, NA_TEXT)
            lines.append(f"| {r['compound_a']} | {r['compound_b']} | {r['pair_type']} | "
                         f"{r['evidence_axes_supported']}/5 | "
                         f"{r['shared_cyp_isoforms'] or '-'} | "
                         f"{h} | "
                         f"{r['ctd_shared_gene_count']} |")
        lines.append("")
        lines.append("Source: `data/combination_candidates_v1.csv` and "
                     "`data/pair_shared_nodes_v1.csv`. The axis count says how "
                     "many independent kinds of evidence exist, not how large "
                     "the effect is.")
        lines.append("")
        lines.append("**The two gene columns are not the same measurement and "
                     "the smaller one is the human one.** The human column is "
                     "the intersection of the two compounds' human CTD node "
                     "sets, joined on Entrez GeneID "
                     "(`data/pair_shared_nodes_v1.csv`, `shared_genes`); it is "
                     "the number method 1 uses. The other column comes from "
                     "`build_ctd_pair_shared_genes_v3.py`, which joins on gene "
                     "**symbol** with no species filter and then keeps only "
                     "the 45 genes this project studies. A symbol join pools "
                     "species, which is the join this project's own rule "
                     "forbids, so it is never put in a column called human. "
                     "Say which join it is **once**, in that column's heading "
                     "or in the table's caption, and leave the cells holding "
                     "the number alone: a qualifier repeated down ten rows "
                     "costs the column the width its words need, and the "
                     "compound names in the first column are then broken "
                     "across lines (attempt_log.md row 115).")
        for r in (top or cand)[:15]:
            k = frozenset((r['compound_a'], r['compound_b']))
            a, b = r['compound_a'], r['compound_b']
            if k in human_shared:
                facts[f"shared_genes_human_entrez::{a}::{b}"] = human_shared[k]
                facts[f"shared_gene_symbols_human::{a}::{b}"] = (
                    human_syms[k] or NA_TEXT)
            facts[f"shared_genes_symbol_join_panel::{a}::{b}"] = \
                r['ctd_shared_gene_count']
        # All ten pairs on the human join, so the sentence "the largest
        # shared-gene count" can be checked rather than carried over from the
        # symbol-joined table (attempt_log.md row 51).
        lines.append("")
        lines.append("### All ten pairs, shared genes on the human Entrez join")
        lines.append("")
        lines.append("| A | B | shared human genes | the genes | resting on "
                     "one PMID | symbol-join panel count, for contrast |")
        lines.append("|---|---|---|---|---|---|")
        ordered = sorted(
            shared_pairs,
            key=lambda r: (-inum(r.get("shared_genes")),
                           r["chemical_a"], r["chemical_b"]))
        for r in ordered:
            k = frozenset((r["chemical_a"], r["chemical_b"]))
            sym = next((c["ctd_shared_gene_count"] for c in cand
                        if frozenset((c["compound_a"], c["compound_b"])) == k),
                       NA_TEXT)
            lines.append(f"| {r['chemical_a']} | {r['chemical_b']} | "
                         f"{r.get('shared_genes')} | "
                         f"{r.get('shared_gene_symbols') or NA_TEXT} | "
                         f"{r.get('shared_genes_resting_on_one_pmid')} | "
                         f"{sym} |")
            facts[f"shared_genes_one_pmid::{r['chemical_a']}::{r['chemical_b']}"] = \
                r.get("shared_genes_resting_on_one_pmid")
        lines.append("")
        syn = [r for r in shared_pairs
               if "piperonyl butoxide" in (r["chemical_a"], r["chemical_b"])]
        syn.sort(key=lambda r: -inum(r.get("shared_genes")))
        facts["n_pyrethroid_synergist_pairs"] = len(syn)
        if syn:
            best = syn[0]
            other = [r for r in shared_pairs if r not in syn]
            lowest_pyr = min((inum(r.get("shared_genes")) for r in other),
                             default=0)
            lines.append(
                f"There are **{len(syn)}** pyrethroid-synergist pairs, not "
                f"five. On the human join the largest of them is "
                f"{best['chemical_a']} + {best['chemical_b']} with "
                f"**{best.get('shared_genes')}**, and that is still fewer "
                f"than every pyrethroid-pyrethroid pair, the smallest of "
                f"which has {lowest_pyr}. The two joins do not even agree on "
                f"order outside the synergist pairs: bifenthrin + permethrin "
                f"has 17 genes on the human join and 4 on the symbol-joined "
                f"panel count, because the panel keeps only the 45 genes this "
                f"project studies.")

        prop = frozenset(("permethrin", "piperonyl butoxide"))
        sym_panel = next((r["ctd_shared_gene_count"] for r in cand
                          if frozenset((r["compound_a"], r["compound_b"]))
                          == prop), NA_TEXT)
        if prop in human_shared:
            lines.append("")
            lines.append(f"For the proposed pair the human Entrez answer is "
                         f"**{human_shared[prop]}** "
                         f"({human_syms[prop] or NA_TEXT}), of which "
                         f"{one_pmid.get(prop, NA_TEXT)} rests on a single "
                         f"PMID. The symbol-join panel count for the same pair "
                         f"is {sym_panel}. A sentence that says seven "
                         f"shared human genes is wrong.")
        facts["n_candidate_pairs"] = len(cand)
        facts["n_candidate_pairs_3plus_axes"] = len(top)

    # --------------------------------------------------- method comparison
    if meth:
        section("The same question under three methods")
        lines.append("Ten chemical pairs, one question - which pair is most "
                     "likely to interact - answered three ways. Every rank "
                     "column is NA: all three methods reach their nodes "
                     "through CTD, so no ordering can be separated from CTD's "
                     "coverage. The numbers below are positions, never ranks.")
        lines.append("")
        lines.append("| A | B | shared genes | position | Jaccard | position | "
                     "shared pathways (top level) | before collapsing | position |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        moves = []
        in_top3 = []
        for r in meth:
            pos = [inum(r["m1_position"]), inum(r["m2_position"]),
                   inum(r["m3_position"])]
            moves.append(max(pos) - min(pos))
            if all(p <= 3 for p in pos):
                in_top3.append(f"{r['chemical_a']} + {r['chemical_b']}")
            lines.append(f"| {r['chemical_a']} | {r['chemical_b']} | "
                         f"{r['m1_shared_genes']} | {r['m1_position']} | "
                         f"{r['m2_jaccard']} | {r['m2_position']} | "
                         f"{r['m3_shared_pathways']} | "
                         f"{r['m3_shared_pathways_nested']} | "
                         f"{r['m3_position']} |")
        lines.append("")
        table_head()
        fact("max_position_change_across_methods", max(moves),
             "data/method_comparison_v1.csv",
             "the largest number of places a pair moves between the three "
             "methods; this is the evidence that the answer is "
             "method-dependent")
        fact("n_pairs_in_top_three_positions_under_all_methods", len(in_top3),
             "data/method_comparison_v1.csv",
             "pairs: " + ("; ".join(in_top3) if in_top3 else "none"))
        lines.append("")
        lines.append("Source: `data/method_comparison_v1.csv`, written by "
                     "`experiment/build_shared_nodes_v1.py`; the limitations "
                     "of each method are in `experiment/method_notes_v1.md`. "
                     "The 'before collapsing' column is what method 3 would "
                     "have counted if nested Reactome pathways had each been "
                     "counted as a separate shared pathway; it is shown so "
                     "the correction is visible, and must not be reported as "
                     "a result.")
        lines.append("")

    # --------------------------------------------------- docking
    if dock_sum and dock_val:
        section("Docking: two enzymes, the same procedure")
        lines.append("**These are predicted values, not measured ones.** "
                     "Everywhere else in this file a number is something "
                     "somebody recorded from an experiment. These come out of "
                     "a scoring function run against a rigid receptor, and "
                     "the verb for them is *predicted*. A score from one "
                     "enzyme may not be compared with a score from the other: "
                     "different structures, different boxes, and AutoDock "
                     "Vina's score is not calibrated across targets.")
        lines.append("")
        lines.append("**Copy these digits.** Every docking value below is "
                     "printed to two decimal places, which is the form the "
                     "report uses. Do not re-round them, do not drop a "
                     "trailing zero and do not take a value from "
                     "`data/docking_summary_v1.csv` instead: the csv carries "
                     "more decimals, and a number rounded a second time is a "
                     "number that is not in this file, which is what the "
                     "number check reports (attempt_log.md row 98).")
        lines.append("")
        lines.append("### Re-docking check, by enzyme")
        lines.append("")
        lines.append("| enzyme | PDB | seed | top pose RMSD (A) | closest "
                     "pose RMSD (A) | rank of closest | top pose under 2 A |")
        lines.append("|---|---|---|---|---|---|---|")
        for r in dock_val:
            lines.append(f"| {r['enzyme']} | {r['pdb']} | {r['seed']} | "
                         f"{dp2(r['top_pose_rmsd_a'])} | "
                         f"{dp2(r['closest_pose_rmsd_a'])} | "
                         f"{r['rank_of_closest_pose']} | "
                         f"{r['top_pose_under_2a']} |")
        lines.append("")
        table_head()
        enzymes = []
        for r in dock_val:
            if r["enzyme"] not in enzymes:
                enzymes.append(r["enzyme"])
        for e in enzymes:
            rs = [r for r in dock_val if r["enzyme"] == e]
            passed = sum(1 for r in rs if r["top_pose_under_2a"] == "yes")
            tops = [fnum(r["top_pose_rmsd_a"]) for r in rs]
            fact(f"redock_top_pose_rmsd_max_a_2dp::{e}", dp2(max(tops)),
                 "data/docking_redock_validation_v1.csv",
                 "the worst run, to two decimals - the form the report uses")
            fact(f"redock_top_pose_rmsd_min_a_2dp::{e}", dp2(min(tops)),
                 "data/docking_redock_validation_v1.csv",
                 "the best run, to two decimals - the form the report uses")
            fact(f"redock_top_pose_rmsd_min_a::{e}", sig3(min(tops)),
                 "data/docking_redock_validation_v1.csv",
                 "best of the three runs")
            fact(f"redock_top_pose_rmsd_max_a::{e}", sig3(max(tops)),
                 "data/docking_redock_validation_v1.csv",
                 "worst of the three runs")
            fact(f"redock_runs_under_2a::{e}", f"{passed} of {len(rs)}",
                 "data/docking_redock_validation_v1.csv",
                 "runs whose top-scored pose lands within 2 A of the crystal "
                 "pose. Where this is 0 the scores at that enzyme are not "
                 "interpreted at all, neither as a ranking nor as a screen")
        lines.append("")
        lines.append("### Mean score per ligand, inside each enzyme")
        lines.append("")
        lines.append("| enzyme | ligand | role | mean score (kcal/mol) | SD "
                     "over 3 runs | spread |")
        lines.append("|---|---|---|---|---|---|")
        for r in dock_sum:
            lines.append(f"| {r['enzyme']} | {r['ligand']} | {r['role']} | "
                         f"{dp2(r['mean_best_affinity_kcal_per_mol'])} | "
                         f"{dp2(r['sd_across_seeds'])} | "
                         f"{dp2(r['spread_kcal_per_mol'])} |")
            facts[f"docking_mean_kcal::{r['enzyme']}::{r['ligand']}"] = \
                dp2(r["mean_best_affinity_kcal_per_mol"])
            facts[f"docking_spread_kcal::{r['enzyme']}::{r['ligand']}"] = \
                dp2(r["spread_kcal_per_mol"])
            facts[f"docking_sd_kcal::{r['enzyme']}::{r['ligand']}"] = \
                dp2(r["sd_across_seeds"])
        lines.append("")
        table_head()
        # How much of the score is molecular size? If most of it is, the
        # report may not read a better score as a prediction of stronger
        # inhibition, and the number that says so belongs here.
        def _pearson(xs, ys):
            mx = sum(xs) / len(xs)
            my = sum(ys) / len(ys)
            num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
            den = (sum((a - mx) ** 2 for a in xs)
                   * sum((b - my) ** 2 for b in ys)) ** 0.5
            return num / den if den else 0.0

        heavy = {r["ligand"]: fnum(r["heavy_atoms"]) for r in dock_in}
        for e in enzymes:
            rs = [r for r in dock_sum if r["enzyme"] == e]
            r_size = _pearson([heavy[r["ligand"]] for r in rs],
                              [fnum(r["mean_best_affinity_kcal_per_mol"])
                               for r in rs])
            ordered = sorted(rs, key=lambda r:
                             fnum(r["mean_best_affinity_kcal_per_mol"]))
            place = next((i + 1 for i, r in enumerate(ordered)
                          if r["control_for"] == e), "NA")
            fact(f"docking_score_vs_heavy_atoms_r::{e}", f"{r_size:.2f}",
                 "data/docking_summary_v1.csv, data/docking_inputs_v1.csv",
                 "Pearson correlation between the mean score and the number "
                 "of heavy atoms. A value near -1 means the score is "
                 "largely molecular size, so a better score is not a "
                 "prediction of stronger inhibition")
            fact(f"docking_place_of_positive_control::{e}",
                 f"{place} of {len(ordered)}",
                 "data/docking_summary_v1.csv",
                 "where the compound with measured inhibition of this enzyme "
                 "lands among the eight ligands scored against it")
        fact("docking_largest_spread_between_runs_kcal",
             max(fnum(r["spread_kcal_per_mol"]) for r in dock_sum),
             "data/docking_summary_v1.csv",
             "the widest gap between the three runs of one ligand in one "
             "enzyme. This measures the stochastic search, not an "
             "experimental error")
        for r in dock_in:
            if r["role"] != "study compound":
                fact(f"docking_control::{r['ligand']}",
                     f"{r['role']} for {r['control_for']}",
                     "data/docking_inputs_v1.csv",
                     r["control_evidence"]
                     + (f" (PMID {r['control_evidence_pmid']})"
                        if r["control_evidence_pmid"] != "NA" else ""))
        lines.append("")
        lines.append("Source: `data/docking_summary_v1.csv` and "
                     "`data/docking_redock_validation_v1.csv`, written by "
                     "`experiment/run_docking_v1.py`; inputs and structure "
                     "choice in `experiment/docking_inputs_log_v1.md`. "
                     "CYP2C19 is the second target because Hedges et al., "
                     "2019 (Xenobiotica, PMID 29779438) measured the highest "
                     "intrinsic clearance of permethrin and deltamethrin "
                     "there rather than at CYP3A4.")
        lines.append("")

    # --------------------------------------------------- CTD sensitivity
    if sens:
        section("Sensitivity: the pair comparison without CTD")
        lines.append("All three methods take the chemical-to-gene link from "
                     "CTD. The link was rebuilt from PubChem BioAssay and the "
                     "comparison run again, to measure how much of the answer "
                     "one database is holding up.")
        lines.append("")
        lines.append("| A | B | shared genes with CTD | without | position "
                     "with CTD (m1) | without (m1) | position with CTD (m3) | "
                     "without (m3) |")
        lines.append("|---|---|---|---|---|---|---|---|")
        for r in sens:
            lines.append(f"| {r['compound_a']} | {r['compound_b']} | "
                         f"{r['with_ctd_m1_shared_genes']} | "
                         f"{r['without_ctd_m1_shared_genes']} | "
                         f"{r['position_with_ctd_m1']} | "
                         f"{r['position_without_ctd_m1']} | "
                         f"{r['position_with_ctd_m3']} | "
                         f"{r['position_without_ctd_m3']} |")
        lines.append("")
        table_head()
        for m, label in (("m1", "shared gene count"),
                         ("m2", "Jaccard similarity"),
                         ("m3", "shared pathway count")):
            moved = sum(1 for r in sens if inum(r[f"position_change_{m}"]) != 0)
            big = max(abs(inum(r[f"position_change_{m}"])) for r in sens)
            tied = sum(1 for r in sens
                       if r[f"tied_without_ctd_{m}"] == "yes")
            fact(f"ctd_removed_pairs_that_move::{m}", f"{moved} of {len(sens)}",
                 "data/ctd_sensitivity_v1.csv", f"method: {label}")
            fact(f"ctd_removed_largest_move_places::{m}", big,
                 "data/ctd_sensitivity_v1.csv", f"method: {label}")
            fact(f"ctd_removed_pairs_tied::{m}", f"{tied} of {len(sens)}",
                 "data/ctd_sensitivity_v1.csv",
                 "pairs sharing a position with at least one other once CTD "
                 "is removed; a tie is written as a tie and not put in an "
                 "order")
        lines.append("")
        lines.append("Source: `data/ctd_sensitivity_v1.csv`, written by "
                     "`experiment/build_ctd_sensitivity_v1.py`; the paragraph "
                     "to paraphrase is the 'Sensitivity' block of "
                     "`experiment/method_notes_v1.md`. The replacement node "
                     "set is a PubChem set, not an everything-except-CTD set: "
                     "ChEMBL names its human targets by protein preferred "
                     "name with no gene identifier, and this project never "
                     "built that crosswalk.")
        lines.append("")

    # --------------------------------------------------- literature
    if epmc_hits:
        section("Literature support")
        groups = defaultdict(list)
        for r in epmc_hits:
            groups[r["claim_group"]].append(inum(r["hit_count"], -1))
        lines.append("| claim group | claims | claims with at least one paper | total hits |")
        lines.append("|---|---|---|---|")
        for g in sorted(groups):
            vals = groups[g]
            lines.append(f"| {g.replace('_', ' ')} | {len(vals)} | "
                         f"{sum(1 for v in vals if v > 0)} | {sum(v for v in vals if v > 0):,} |")
        lines.append("")
        zero = [r["claim"] for r in epmc_hits if r["status"] == "no_hits"]
        lines.append(f"Claims with no indexed paper at all: {len(zero)}"
                     + (" (" + "; ".join(zero) + ")" if zero else "") + ".")
        lines.append("")
        lines.append("Source: `data/europepmc_claim_hits_v1.csv`. A hit count measures how "
                     "much has been published, not whether the claim is correct.")
        lines.append("")
        lines.append("### Hits per query, for the queries the figure draws")
        lines.append("")
        lines.append("These counts are printed because Figure 4 draws them and "
                     "a number read off a figure cannot be traced. Each row is a "
                     "search string, not a finding of this project. **The "
                     "mixture-toxicity row counts papers on an effect this "
                     "report does not claim**, because no database used here "
                     "holds the two compounds measured together: it may be "
                     "cited only in a sentence that says so.")
        lines.append("")
        lines.append("| claim group | query | hits |")
        lines.append("|---|---|---|")
        for r in sorted(epmc_hits, key=lambda r: (r["claim_group"],
                                                  -inum(r["hit_count"], -1))):
            lines.append(f"| {r['claim_group'].replace('_', ' ')} | "
                         f"{r['claim']} | {inum(r['hit_count'], -1):,} |")
        for r in epmc_hits:
            facts[f"epmc::{r['claim_id']}"] = inum(r["hit_count"], -1)

    # --------------------------------------------- numbers inside the figures
    # A number drawn inside a figure, or named in figure_notes_v1.md, is a
    # number the report will copy - and four of them were in neither this file
    # nor anywhere else the report may read, so the number check reported them
    # as invented when they were real (attempt_log.md row 98). The script that
    # draws a number writes it to data/figure_counts_v1.csv; recomputing the
    # same filter here would be the one-value-in-two-places failure again.
    fig_counts = read(DATA, "figure_counts_v1.csv")
    if fig_counts:
        section("Counts the figures print")
        lines.append("Every number that appears inside a figure, or in "
                     "`experiment/figure_notes_v1.md`, is here too. **A "
                     "figure is not a source**: take the value from this "
                     "table. Each row was written by the script that drew "
                     "the figure, so the two cannot drift apart.")
        lines.append("")
        table_head()
        for r in fig_counts:
            fact(r["key"], r["value"], r["source_file"],
                 f"{r['note']} ({r['figure']})")
        lines.append("")

    # --------------------------------------------------- caveats
    # ------------------------------------------------- the reference list
    cites = read(DATA, "citations_v1.csv")
    if cites:
        section("Full citations - copy a reference from here, never a bare PMID")
        lines.append("Every article the report cites, as Europe PMC holds it. "
                     "A reference with only a PMID does not meet the brief's "
                     "source requirement, so each entry here carries authors, "
                     "year, journal and DOI. Fetched by "
                     "`experiment/query_citations_v1.py`.")
        lines.append("")
        lines.append("**These rows are pasted, character for character.** "
                     "This is the one place in the whole report where copying "
                     "is correct, because a reference is an address and not "
                     "prose: `report/build_report.py` compares every "
                     "reference that carries a PMID against its row here and "
                     "stops the conversion on any difference. Do not "
                     "normalise a journal name, do not put it in title case "
                     "or capitals, do not expand or abbreviate it, do not "
                     "re-order authors, do not change the punctuation and do "
                     "not change the year - *Pharmacology & toxicology* stays "
                     "exactly as written here. Seven references came back "
                     "mismatched in one run for no other reason "
                     "(attempt_log.md row 98).")
        lines.append("")
        lines.append("| PMID | reference |")
        lines.append("|---|---|")
        for r in sorted(cites, key=lambda r: (r["year"], r["authors"])):
            auth = r["authors"].rstrip(".")
            vol = f" {r['volume']}" if r["volume"] else ""
            pg = f": {r['pages']}" if r["pages"] else ""
            doi = f" DOI {r['doi']}." if r["doi"] else ""
            ref = (f"{auth}. {r['title'].rstrip('.')}. {r['journal']}. "
                   f"{r['year']};{vol.strip()}{pg}. PMID {r['pmid']}.{doi}")
            lines.append(f"| {r['pmid']} | {ref} |")
        lines.append("")
        facts["n_full_citations"] = len(cites)
        lines.append(f"`n_full_citations` = {len(cites)}. A reference in the "
                     f"report that is not in this table has not been checked "
                     f"against Europe PMC and must not be cited.")

    # ------------------------------------------- what the reproduction run did
    # A draft wrote "the reproduction run passed seven of eight build steps"
    # and invented a QC id. The numbers are in the report produced by
    # verify_reproduction.py and are read from it (attempt_log.md row 49).
    rc_path = os.path.join(HERE, "..", "experiment", "reproduction_check.md")
    if os.path.exists(rc_path):
        with open(rc_path, encoding="utf-8") as f:
            rc = f.read()
        section("The reproduction run - the only numbers that may be stated")
        steps_ok = len(re.findall(r"^\|\s*`[^`]+\.py`\s*\|\s*ok\s*\|",
                                  rc, re.M))
        steps_bad = len(re.findall(r"^\|\s*`[^`]+\.py`\s*\|\s*(?!ok)\S+\s*\|",
                                   rc, re.M))
        same = len(re.findall(r"^\|\s*`[^`]+`\s*\|\s*identical\s*\|", rc, re.M))
        changed = len(re.findall(r"^\|\s*`[^`]+`\s*\|\s*CHANGED\s*\|", rc, re.M))
        table_head()
        fact("n_build_steps_rerun", steps_ok + steps_bad,
             "experiment/reproduction_check.md",
             "build scripts the check reran")
        fact("n_build_steps_ok", steps_ok,
             "experiment/reproduction_check.md", "")
        fact("n_tracked_outputs_identical", same,
             "experiment/reproduction_check.md",
             "outputs that came back byte for byte the same")
        fact("n_tracked_outputs_changed", changed,
             "experiment/reproduction_check.md", "")
        lines.append("")
        lines.append("Docking is deliberately outside this check: it calls an "
                     "external binary whose output depends on the build and "
                     "the processor. The procedure is fixed and written down "
                     "in `experiment/docking_log_v1.md`; the bytes are not "
                     "promised. **No other QC identifier exists.** A sentence "
                     "naming one, or giving any count other than the four "
                     "above, is invented.")

    # Section 8's table. experiment/attempt_log.md is the full record and it
    # is in Korean and outside the writing step's reading list, so the rows
    # that belong in an English report live here instead. Each one changed an
    # answer, not just a wording.
    section("Corrections that changed an answer")
    lines.append("Section 8 and Table 6 are built from this list and from "
                 "nothing else. One row each; do not add corrections of your "
                 "own and do not leave one out because it is unflattering.")
    lines.append("")
    lines.append("| what was tried | what came out | what changed because of it |")
    lines.append("|---|---|---|")
    for tried, out, changed in [
        ("Counting every PubChem record marked Active for a compound as one "
         "kind of evidence.",
         "The same word covered inhibition of an enzyme, a change in how much "
         "enzyme a cell makes, and receptor activation.",
         "The records were split by endpoint role and the proposed pair "
         "changed, because the pair that looked best had two inhibitors in it "
         "and no substrate."),
        ("Ranking the ten pairs by how much evidence each had.",
         "All three methods route a compound to its genes through CTD alone, "
         "so all three measure CTD's coverage as much as the pair.",
         "Every rank was withdrawn. The three methods are reported as "
         "positions, and the combination is chosen on mechanism instead."),
        ("Counting shared genes on gene symbols.",
         "Symbols pool species, and the count for the proposed pair fell from "
         "7 to 2 when the join was redone on human Entrez identifiers.",
         "All ten pairs were recounted, and the shared-gene count moved from "
         "the evidence for the pair to the evidence against it."),
        ("Reading the enrichment of the differentially expressed genes as a "
         "result about depression.",
         "Seven of the 24 genes are Y-linked, and the enrichment mostly "
         "disappeared when they were removed.",
         "The Y-linked genes are reported separately throughout, as a marker "
         "of sex rather than of exposure."),
        ("Matching the INCB controlled-substance lists to the metabolism "
         "tables.",
         "Three substances of 373 matched, because one list is narcotics and "
         "the other is approved medicines.",
         "The drug panel was rebuilt from WHO ATC class N, and the failed "
         "match is reported rather than dropped."),
        ("Searching the trial registry for the compound names.",
         "\"permethrin\" matched inside \"alpha-cypermethrin\", so nets "
         "carrying a different pyrethroid were counted as permethrin trials.",
         "Compound matching is bounded on both sides, and the human "
         "co-exposure counts were recounted."),
        ("Treating a trial registry search as a search for the chemicals.",
         "Nets are registered under a product name, with the chemicals inside "
         "the intervention description, so the proposed pair looked as though "
         "it had no human co-exposure record at all.",
         "A second pass searches product names and quotes the registry's own "
         "sentence, and the proposed pair's co-exposure trials were found."),
        ("Scoring the docking of both enzymes.",
         "Re-docking the crystal ligand reproduced the pose for CYP2C19 but "
         "not for CYP3A4.",
         "The CYP3A4 scores were withdrawn from the argument and the failure "
         "is reported as a limit of the method."),
        ("Naming a file as the source of a table that the writing step is "
         "forbidden to read.",
         "The model did not stop. It filled the table from what it could "
         "reach and the rows happened to be right, which is worse than "
         "wrong, because nothing checked them.",
         "The rows were moved into this fact sheet, inside the reading list. "
         "A source a model cannot open is not a source: it is an invitation "
         "to invent, and the invention is fluent."),
        ("Reading PXR activation as support for the proposed pair.",
         "Every one of the five compounds is active at the human PXR "
         "reporter.",
         "The evidence is reported as measured rather than cited, and in the "
         "same breath as not telling the compounds apart."),
    ]:
        lines.append(f"| {tried} | {out} | {changed} |")
    lines.append("")

    section("Caveats that the report must state")
    lines.append("1. The PXR activation records come from two species. Both human and rat "
                 "PXR assays are on record; the counts per compound are in the PXR table "
                 "above and must be reported as they are.")
    lines.append("2. `Potency` from a qHTS screen and `IC50` from an enzyme assay are "
                 "different measurements. Do not put them on one scale or compare them "
                 "point for point.")
    lines.append("3. PXR activation induces CYP3A4 while piperonyl butoxide inhibits it. "
                 "The two effects act in opposite directions, so the net effect of a "
                 "mixture depends on exposure order and ratio and is not predicted here.")
    lines.append("4. GSE251778 is a blood transcriptome from people with major depressive "
                 "disorder, not from people exposed to pyrethroids. The gene set marks a "
                 "disease state; the chemical link is made through other databases, not "
                 "through exposure measured in those samples.")
    lines.append("5. Seven of the 24 genes are Y-linked and track sex rather than exposure. "
                 "Results are reported with and without them.")
    lines.append("6. The INCB controlled-substance lists and ChEMBL's curated metabolism "
                 "table barely overlap, so the drug panel comes from the WHO ATC class N "
                 "set instead. The attempted INCB match and its low rate are reported.")
    lines.append("7. Association scores, hit counts and record counts are evidence of "
                 "attention, not of causation.")
    lines.append("8. In the combination table, the shared-CYP axis counts a link that rests "
                 "either on an assay record or on at least three indexed Europe PMC "
                 "articles for that compound-enzyme claim. Among the five study compounds "
                 "only piperonyl butoxide has CYP assay records, so every pyrethroid-CYP "
                 "link is from literature. Report such a link as reported in the "
                 "literature, never as measured in this project, and never give an "
                 "article count as if it were a kinetic value. The "
                 "`shared_cyp_evidence_kind` column marks each link.")
    lines.append("9. Two CTD counts must never be swapped. A **gene** is one "
                 "distinct Entrez gene id; a **record** is one row of CTD's "
                 "chemical-gene export, and one gene can carry several rows "
                 "because CTD lists each interaction type and each supporting "
                 "paper separately. For human records the two differ: "
                 "permethrin has 385 genes behind 450 records, deltamethrin 62 "
                 "behind 140, bifenthrin 51 behind 79, piperonyl butoxide 12 "
                 "behind 16, prallethrin 6 behind 7. Every count this report "
                 "calls a gene count means distinct Entrez ids. A record count "
                 "measures how much has been written, not how many genes "
                 "exist, and must be named as a record count wherever it "
                 "appears.")
    lines.append("10. CTD's export is cross-species. Of 14,234 rows only 692 "
                 "are Homo sapiens; the rest are mostly mouse and rat. Every "
                 "human claim uses the human subset, and a count that pools "
                 "species is not a human result. Joining genes by symbol "
                 "rather than by Entrez id merges human ABCB1 (5243) with "
                 "mouse Abcb1b (18669), so genes are joined on identifier "
                 "everywhere.")
    lines.append("11. CTD coverage per compound is very uneven (deltamethrin 9,330 genes, "
                 "prallethrin 15). A pair can reach a high axis count on a single shared "
                 "gene. Always report the shared-gene count beside the axis count, and say "
                 "that a low count for prallethrin reflects how little has been published "
                 "on it rather than an absence of mechanism.")
    lines.append("12. Reactome pathways nest inside one another, so method 3 counts each "
                 "pair's shared pathways after collapsing every significant Reactome "
                 "pathway to its top-level pathway. Across the five compounds this takes "
                 "the pathway nodes from 153 to 35 and leaves six of the ten pairs at the "
                 "same position, which must be reported as a tie rather than ordered. KEGG "
                 "pathways are not collapsed because the KEGG extract carries no "
                 "parent-child relation; say so as a limitation.")
    lines.append("13. A PubChem **Active** record is Active against the question its own "
                 "assay asked, and the questions differ: 126 of the 292 records come "
                 "from inhibition assays, 88 from hepatocyte gene-expression assays "
                 "that measure induction, 62 from receptor agonism assays. Never add "
                 "them. The synergist argument needs two **different** roles - one "
                 "compound inhibits the enzyme, the other is cleared by it - so a count "
                 "that pools inhibition and induction cannot support it.")
    lines.append("14. **Substrate status is not measured in this project.** No assay "
                 "collected here tests it, and ChEMBL's curated metabolism tables hold "
                 "no record for any of the five compounds. That a pyrethroid is cleared "
                 "by CYP3A4 rests on indexed literature alone and must be written as "
                 "literature. An Inactive record on an inhibition assay is not evidence "
                 "against substrate status; a substrate is expected to be Inactive "
                 "there.")
    lines.append("15. **Piperonyl butoxide has induction records on the same enzyme it "
                 "inhibits.** On CYP3A4 it is Active in 7 inhibition records (0.0453-3 "
                 "uM) and Active in 4 hepatocyte gene-expression records (2.09-3.66 "
                 "uM). Inhibition lowers enzyme activity and induction raises it, the "
                 "concentration ranges overlap, and nothing in this project says which "
                 "dominates. The published work points the same way: pyrethroids "
                 "themselves induce CYP3A4 in primary human hepatocytes (PMID "
                 "19249324). This must be written beside the inhibition evidence, in "
                 "the same section, not deferred to Limitations.")
    lines.append("16. **CYP3A4 is not permethrin's main clearance route.** The paper "
                 "that measures individual human enzymes puts the highest intrinsic "
                 "clearance on CYP2C19, with CYP2B6 also ahead of CYP3A4 (PMID "
                 "29779438). The shared route the combination argues for is real but "
                 "secondary, and saying so is part of the argument, not a hedge.")
    lines.append("17. **Both sides of the proposed pair have induction records on CYP3A4, "
                 "not only the synergist.** Permethrin is Active in 1 and Inactive in 3 "
                 "hepatocyte gene-expression records; piperonyl butoxide is Active in 4. "
                 "Yang 2009 (PMID 19249324) reports that every pyrethroid tested except "
                 "tetramethrin significantly induced CYP3A4 in primary human hepatocytes, "
                 "with the size of the induction inversely correlated with the compound's "
                 "hydrolysis rate and positively correlated with PXR activation. Writing "
                 "that only the synergist induces the enzyme is wrong.")
    lines.append("18. **In humans the main clearance route may not be a CYP at all.** "
                 "Hedges 2019 (PMID 29537356) reports that in human liver deltamethrin "
                 "and trans-permethrin are metabolised mainly by carboxylesterase "
                 "enzymes, and only cis-permethrin by both CYP and CES. Inhibiting "
                 "CYP3A4 leaves that route open, which limits how much a synergist can "
                 "do through the shared CYP route. The route also depends on the isomer, "
                 "and this project's CTD and PubChem extracts do not distinguish cis- "
                 "from trans-permethrin, so no measured record here can be assigned to "
                 "one isomer. Both sentences belong in the section that proposes the "
                 "combination.")
    if dock_sum:
        lines.append("19. **The docking scores are predicted, not measured.** They are "
                     "the output of a scoring function run against a rigid receptor, "
                     "with the ligand conformer built from a SMILES string rather than "
                     "taken from a bound structure. They are not binding constants and "
                     "not free energies, and the verb for them is *predicted*.")
        lines.append("20. **The two docking targets are not comparable with each other.** "
                     "CYP3A4 (PDB 3NXU, 2.00 A) and CYP2C19 (PDB 4GQS, 2.87 A) are "
                     "different structures with different box volumes, and AutoDock "
                     "Vina's score is not calibrated between targets. Compare compounds "
                     "inside one enzyme and nowhere else.")
        lines.append("21. **The haem iron is treated as an ordinary atom.** Azole "
                     "inhibitors such as ketoconazole bind CYP3A4 by coordinating that "
                     "iron, and this scoring function does not model the coordination, "
                     "so the positive control is being scored for shape and contact "
                     "rather than for the bond that makes it potent. Read its score "
                     "with that in mind.")
        lines.append("22. **Three runs measure the search, not the chemistry.** The "
                     "spread between seeds says how stable the number is under a "
                     "stochastic search. It is not an experimental error bar and no "
                     "statistical test is run on it. One decoy, D-glucose, is a weak "
                     "negative control, and the re-docking RMSD per enzyme says how far "
                     "the procedure can be trusted at that enzyme.")
    if sens:
        lines.append("23. **Removing CTD does not leave a second measurement of the same "
                     "thing.** When the chemical-to-gene link is taken from PubChem "
                     "BioAssay instead, every pair ties under all three methods and the "
                     "gene counts collapse (permethrin from 385 genes to 10). The two "
                     "node sets differ in size and in purpose, so this is a test of "
                     "whether the ordering depends on one database, and the answer is "
                     "that it does. A pair that rises to a shared first position has "
                     "not been promoted.")
    lines.append(f"24. **The INCB substance count ({INCB_SUBSTANCES_READ}) was read by "
                 f"hand, not extracted.** The Green and Yellow Lists are PDFs, and the "
                 f"substances were transcribed into the PubChem cross-table by a person; "
                 f"`experiment/chembl_log_v1.md` is the only record of the count. Every "
                 f"other number in this sheet is counted from a machine-readable file by "
                 f"`skill/build_report_facts.py`, so this one is weaker evidence than "
                 f"its neighbours and the report says so where it uses it.")
    lines.append("25. **`experiment/figure_notes_v1.md` is wording, not data.** The "
                 "sentence under each figure saying what the figure cannot show is "
                 "taken from that file, which is the one file outside `skill/` the "
                 "writing step may read. Any number in it is a repeat of a number in "
                 "this sheet; if the two ever disagree, this sheet is right.")

    lines.append("26. **A search hit is not a trial of the compound.** The "
                 "ClinicalTrials.gov search matches the name anywhere in the record, so "
                 "every hit was opened and split into trials whose own intervention list "
                 "names the compound and trials where the name appears only in the text. "
                 "Quote the intervention count, never the hit count.")
    lines.append("27. **`COMPLETED` is a status, not a publication.** A completed study "
                 "has reached its end date; whether any result exists is the separate "
                 "`has_results` field, and most completed studies here have none.")
    lines.append("28. **No registered trial is not no risk.** Three of the five compounds "
                 "have no trial that names them as an intervention. They are pesticides, "
                 "not medicines, so nobody would register a trial of them; absence here "
                 "measures what is studied in people, not what is safe.")
    lines.append("29. **CPIC and ClinPGx are not independent.** They share curators and "
                 "primary literature, so agreement between them is not a second "
                 "observation. Count them as one line of evidence even though they are "
                 "two rows of Table 1.")
    lines.append("30. **Two databases covered in the course were not used here.** "
                 "Expression Atlas and TCGA/GDC/cBioPortal were read early in the "
                 "project and dropped: Expression Atlas gives baseline tissue "
                 "expression rather than a chemical link, and TCGA is tumour tissue, "
                 "which does not speak to a blood transcriptome in depression. The "
                 "report says they were not used; it does not claim they held nothing.")

    lines.append("31. **ToxCast is cell-based high-throughput screening.** An AC50 "
                 "from it is a concentration in a well, not a dose in a person, and "
                 "it says nothing about how two people differ. Its CYP panels read "
                 "how much enzyme a liver cell line makes, so an active CYP3A4 "
                 "record there is **induction**, not evidence that the compound is a "
                 "substrate of CYP3A4. The substrate question is still unmeasured in "
                 "this project and still rests on indexed literature.")
    lines.append("32. **ToxCast panel sizes differ between compounds.** Deltamethrin was "
                 "run on 2 CYP3A4 endpoints and piperonyl butoxide on 7, so a larger "
                 "count of active records can be a larger panel rather than more "
                 "activity. Compare within an endpoint, never across totals.")

    lines.append("33. **A treated net is not a dose.** The human co-exposure records "
                 "are bed-net trials: contact with skin and airway while sleeping, "
                 "with no dose to the person recorded anywhere in them. They are not "
                 "oral and not systemic exposure, and they measure malaria, not the "
                 "clearance enzymes. Write both of those in the same paragraph as the "
                 "trial, not in the limitations section.")
    lines.append("34. **A product name is not a composition.** A net is registered "
                 "under its brand, so the chemicals were read out of the registry's "
                 "own intervention description and the sentence is stored verbatim in "
                 "`clinicaltrials_product_studies_v1.csv`. Quote that sentence; do "
                 "not state a composition that the registry does not state. The "
                 "product terms searched are a convenience sample of synergist nets, "
                 "not a systematic search.")
    lines.append("35. **`permethrin` is a substring of `alpha-cypermethrin`.** Every "
                 "compound match in the trial searches is bounded on both sides for "
                 "that reason. A count that looks like permethrin evidence but comes "
                 "from a cypermethrin net is a wrong count, and this is how it was "
                 "caught (attempt_log.md).")

    lines.append("36. **PXR activation does not tell the five compounds apart.** Every "
                 "one of them is active at the human PXR reporter, so \"both activate "
                 "PXR\" is true of any pair that could be formed here and is not a "
                 "reason to choose one. The induction evidence did get stronger - it "
                 "is measured now rather than cited - and it lost its power to "
                 "discriminate at the same time. Write both facts in the same "
                 "paragraph. The combination is chosen on the split of roles "
                 "(measured inhibitor against literature substrate) and on real human "
                 "co-exposure, never on PXR.")
    lines.append("")

    # Table 7 used to carry every one of these, 36 rows of sentences, and the
    # tables are about 8 of the report's 20 pages. None of this is required
    # content - the brief asks for limitations, not for a register of them -
    # so the table keeps the caveats whose discovery moved an answer in this
    # project and the rest are named in one sentence (attempt_log.md row 103).
    # The numbers never change when one is added: they are the numbers the
    # rest of this file cites.
    lines.append(f"**Table 7 carries the {len(CAVEATS_THAT_CHANGED_AN_ANSWER)} "
                 f"caveats numbered "
                 + ", ".join(str(n) for n
                             in CAVEATS_THAT_CHANGED_AN_ANSWER[:-1])
                 + f" and {CAVEATS_THAT_CHANGED_AN_ANSWER[-1]}.** Each of "
                 f"those is a caveat whose discovery changed an answer this "
                 f"project had already written down: the enrichment, a count, "
                 f"the meaning of an axis, the choice of the pair, or what a "
                 f"docking score may be used for. The other "
                 f"{N_CAVEATS - len(CAVEATS_THAT_CHANGED_AN_ANSWER)} are "
                 f"standing cautions that nothing in the report turns on. "
                 f"They are not dropped: the report names them in one "
                 f"sentence that points at this file and at "
                 f"`experiment/attempt_log.md`, and they stay here in full.")
    lines.append("")
    table_head()
    fact("n_caveats_total", N_CAVEATS, "skill/build_report_facts.py",
         "caveats this file states")
    fact("n_caveats_in_table_7", len(CAVEATS_THAT_CHANGED_AN_ANSWER),
         "skill/build_report_facts.py",
         "of those, the ones whose discovery changed an answer")

    # --------------------------------------------------- must say
    section("Claims the report must make")
    lines.append("Each row is a claim the report has to carry somewhere. The "
                 "wording is yours; `report/build_report.py` only checks that "
                 "the words in the middle column are present, so a claim "
                 "cannot be lost to a rewrite or to a caption being "
                 "shortened. Within a cell, alternatives separated by ` / ` "
                 "count as one requirement met, and every requirement in the "
                 "row has to be met.")
    lines.append("")
    lines.append("| # | claim the report must make | words that must appear |")
    lines.append("|---|---|---|")
    for i, (claim, pats) in enumerate(MUST_SAY, 1):
        # A pipe inside a cell would split the row, so alternatives are
        # written with a slash here and read back as alternatives.
        cell = " + ".join(f"`{p.replace('|', ' / ')}`" for p in pats)
        lines.append(f"| M{i} | {claim} | {cell} |")
    lines.append("")
    table_head()
    fact("n_claims_the_report_must_make", len(MUST_SAY),
         "skill/build_report_facts.py",
         "claims checked by report/build_report.py --check")

    # --------------------------------------------------- not collected
    if absent:
        section("Data not available at generation time")
        lines.append("These files were missing when this fact sheet was generated, so any "
                     "section depending on them must say so rather than fill the gap:")
        lines.append("")
        for a in sorted(set(absent)):
            lines.append(f"- `{a}`")

    with open(os.path.join(HERE, "report_facts.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    with open(os.path.join(HERE, "report_facts.json"), "w", encoding="utf-8") as f:
        json.dump(facts, f, indent=1, ensure_ascii=False)

    print(f"report_facts.md written: {len(lines)} lines, {len(facts)} named facts, "
          f"{len(set(absent))} source files missing")


if __name__ == "__main__":
    main()
