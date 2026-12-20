"""Generate data_dictionary.md from the files that actually exist.

A hand-written data dictionary goes stale the moment a column changes. This one
reads `data/` and `experiment/`, records each table's shape and columns, and
attaches a one-line description from the DESCRIPTIONS map below. A file with no
description is still listed, marked as undescribed, so nothing is silently
hidden from the writing model.

Run from this folder:  python3 build_data_dictionary.py
"""

import csv
import os
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
EXP = os.path.join(HERE, "..", "experiment")

DESCRIPTIONS = {
    "citations_v1.csv":
        "Full bibliographic records for every PMID the report cites, fetched "
        "from Europe PMC by experiment/query_citations_v1.py. The reference "
        "list is copied from here, never written from memory.",
    "ctd_sensitivity_v1.csv":
        "The three methods run twice: once with the chemical-to-gene link "
        "taken from CTD and once with it taken from PubChem BioAssay. Shows "
        "how much of the pair comparison rests on one database. Positions, "
        "never ranks.",
    "docking_inputs_v1.csv":
        "The eight ligands docked: five study compounds and three controls, "
        "with the PubChem CID, the SMILES the 3D conformer was built from, "
        "and, for a control, the measured evidence and PMID that make it one.",
    "docking_results_v1.csv":
        "One row per docking run: two enzymes x eight ligands x three seeds. "
        "The scores are predicted by AutoDock Vina, not measured, and scores "
        "from different enzymes are not comparable with each other.",
    "docking_summary_v1.csv":
        "The mean, SD and spread of the three runs per ligand per enzyme. The "
        "spread measures the stochastic search, not experimental error.",
    "docking_redock_validation_v1.csv":
        "The re-docking check: the co-crystal ligand docked back into its own "
        "site, and how far the result sits from the crystal pose. This is "
        "what says how far the docking can be trusted at each enzyme.",
    "substrate_literature_v1.csv": "The four papers read for the substrate leg of the combination, with what each measured, what it supports and the caveat that travels with it. Assembled by reading abstracts, not by counting search hits; one of the four is counter-evidence.",
    "pubchem_assay_roles_v1.csv": "Every PubChem record with what its assay actually measured: inhibition, induction by gene expression, receptor agonism, binding. An Active record means something different in each, so the endpoint must be read with the count.",
    "pubchem_role_summary_v1.csv": "The same records counted per compound, enzyme and endpoint. This is the table the combination argument is built on; the undifferentiated summary beside it must not be used for that.",
    # --- the three-method comparison (used by report section R3)
    "chemical_node_sets_v1.csv": "One row per chemical and node. Gene nodes are distinct human Entrez ids from CTD; pathway nodes are KEGG pathways plus Reactome pathways collapsed to their top level. Carries the PMIDs behind each gene so a single-paper link can be seen.",
    "pair_shared_nodes_v1.csv": "One row per chemical pair: shared genes, shared pathways, Jaccard similarity, and how many shared genes rest on a single PubMed id. `shared_pathways_nested` is the count before nested Reactome pathways were collapsed and is kept only to show the correction.",
    "method_comparison_v1.csv": "The same question - which pair is most likely to interact - answered by shared gene count, Jaccard similarity and shared pathway count. Every rank column is NA because all three methods reach their nodes through CTD; the position columns are what the report may cite.",
    "reactome_pathway_hierarchy_v1.csv": "Each significant Reactome pathway with the top-level pathway that contains it. Used to stop a pathway and the pathway containing it being counted as two independent facts.",
    "ctd_pair_shared_genes_v3.csv": "Shared CTD target genes for all ten chemical pairs, restricted to the 45-gene research panel. Supersedes the v2 table, which held only four pairs.",
    "ctd_pair_shared_genes_long_v3.csv": "The same shared genes, one row per pair and gene, with the interaction records behind each.",
    # --- PubChem and CPIC
    "pubchem_cid_map_v1.csv": "The five chemicals resolved to PubChem compound ids by name, with the name PubChem matched recorded.",
    "pubchem_human_targets_v1.csv": "PubChem BioAssay records for the five chemicals against human gene targets, with the activity outcome kept as PubChem reports it.",
    "pubchem_activity_summary_v1.csv": "Per compound and gene: how many assays were Active, how many Inactive. An Inactive record is evidence that the compound was tested and did not act, not a missing value.",
    "cpic_diplotype_phenotype_v1.csv": "CPIC diplotype to metabolic phenotype assignments for the clearance genes.",
    "cpic_psychotropic_pairs_v1.csv": "CPIC gene-drug pairs restricted to WHO ATC class N (nervous system) drugs.",
    # --- AOP-Wiki
    "aopwiki_aops_v1.csv": "Every adverse outcome pathway in AOP-Wiki, with the ones touching the nervous system marked.",
    "aopwiki_key_events_v1.csv": "Key events of those pathways with their level of biological organisation.",
    "clinicaltrials_search_v1.csv": "ClinicalTrials.gov search result per compound: hits returned, and the split into trials whose own intervention list names the compound and trials matched on text alone. Quote the intervention count, not the hit count.",
    "clinicaltrials_studies_v1.csv": "One row per study returned, with design, condition, primary outcome, status and whether results are posted. why_not_intervention says where the name was found when the study is text-only.",
    "clinpgx_chemical_search_v1.csv": "ClinPGx chemical lookup for the five compounds. A record means catalogued, not associated with an outcome; no_entry means asked and not found.",
    "clinpgx_evidence_v1.csv": "The CYP3A4 gene record (PA130) with one clinical annotation kept in full, and the number of annotations the query returned.",
    "clinicaltrials_product_search_v1.csv": "ClinicalTrials.gov second pass, searching net product names rather than chemicals: hits per term and how many studies name one of the five compounds. The terms are a convenience sample of synergist nets.",
    "clinicaltrials_product_studies_v1.csv": "One row per study and compound from that pass, with how the compound was found (intervention name, intervention description, or text only) and the registry's own sentence verbatim in evidence_quote. A product's composition is never inferred from its brand.",
    "toxcast_search_v1.csv": "EPA CompTox / ToxCast per compound: the DTXSID resolved by name, and how many assay endpoints, active endpoints, nuclear-receptor endpoints and CYP endpoints it holds. Panel sizes differ, so totals are not comparable across compounds.",
    "toxcast_endpoints_v1.csv": "One row per ToxCast assay endpoint for the five compounds, with hit call, AC50 and ACC in micromolar, target family, cell line and flags. hit_call 0 means run and did not fire.",
    "toxcast_nr_cyp_v1.csv": "The nuclear-receptor and CYP subset of the above, with a group column and receptor_construct_species. The species is read from the endpoint name because the organism field names the cell line, not the receptor construct.",
    "aopwiki_stressors_v1.csv": "AOP-Wiki stressors; eight of this project's compounds appear here.",
    "aopwiki_pyrethroid_match_v1.csv": "Which of the five compounds AOP-Wiki lists as a stressor. Gene mapping is by text match, not curated annotation, so it is near zero and must be reported as a limitation.",
    "reactome_enrichment_string_neighbour_v1.csv": "Reactome over-representation for the STRING neighbours of the seed genes.",
    "GSE251778_sample_columns.csv": "The sample columns of the GEO series, used to check group sizes before any differential expression number is quoted.",
    # --- source lists and identifiers
    "union_gene_ids_v1.csv": "The differentially expressed genes from GSE251778 with fold change, adjusted p and which model found them. The starting point of everything else.",
    "gene_ids_v3.csv": "Gene symbol to Ensembl and Entrez identifier mapping, with the failures recorded rather than dropped.",
    "kegg_compound_ids_v2.csv": "The five chemicals with KEGG compound id, CAS number and a check that the CAS matched the expected value.",
    "INCB_PubChem_대조표.xlsx": "INCB controlled substances (Yellow and Green lists) matched to PubChem identifiers. 373 substances.",
    "id_crosswalk_v1.csv": "Cross-database identifier table built when the same entity carried different ids.",
    # --- chemical to gene
    "ctd_gene_chemical_v4.csv": "CTD chemical-gene interactions retrieved gene-first for the 24 genes.",
    "ctd_chemical_first_v4.csv": "CTD interactions retrieved chemical-first for the five chemicals. Larger and less specific than the gene-first table.",
    "ctd_pyrethroid_hits_v4.csv": "The subset of CTD records linking a pyrethroid to one of the 24 genes, with PMIDs and interaction type.",
    "ctd_incb_hits_v4.csv": "The subset of CTD records linking an INCB controlled substance to one of the 24 genes.",
    # --- assay and metabolism
    "chembl_compound_map_v1.csv": "The five chemicals looked up in ChEMBL, with whether the preferred name matched exactly. Prallethrin was not found.",
    "chembl_pyrethroid_activities_v1.csv": "Every ChEMBL activity record for the matched compounds: target, assay description, measurement type, value and units. This is the assay evidence.",
    "chembl_metabolism_v1.csv": "ChEMBL's full curated drug-metabolism table: substrate, metabolite, enzyme, references.",
    "chembl_cyp_metabolism_v1.csv": "The subset of that table where the enzyme is a cytochrome P450 or a carboxylesterase, with drug name, ATC codes and a psychotropic flag.",
    "chembl_cns_drug_cyp_v1.csv": "The further subset for WHO ATC class N drugs. This is the drug-interaction panel used in the report.",
    "chembl_incb_metabolism_link_v1.csv": "The attempted match between INCB substances and ChEMBL metabolism records. Mostly unmatched, and kept as the record of that check.",
    "compound_enzyme_links_v1.csv": "Compound to receptor or enzyme links assembled from the assay and metabolism tables, with the source and measurement behind each one.",
    # --- network and pathway
    "string_ids_v1.csv": "STRING protein identifiers for the 24 genes.",
    "string_network_full_v1.tsv": "STRING functional interactions among the 24 genes at confidence 0.700 and above.",
    "string_network_physical_v1.tsv": "The physical-interaction subset of the same network.",
    "string_seed_NR1I2_v1.tsv": "STRING neighbourhood of NR1I2 (PXR). Contains CYP3A4, CYP2B6, CYP2C9 and ABCB1.",
    "string_seed_NR4A2_v1.tsv": "STRING neighbourhood of NR4A2. Contains dopaminergic genes TH, SLC6A3 and PITX3.",
    "string_seed_FOSB_v1.tsv": "STRING neighbourhood of FOSB. AP-1 family.",
    "string_seed_SCN3B_v1.tsv": "STRING neighbourhood of SCN3B. Sodium channel subunits only.",
    "kegg_gene_pathways_v1.csv": "KEGG pathways for the 24 genes.",
    # --- disease, trait, variant
    "opentargets_gene_disease_v1.csv": "Open Targets gene-disease associations with overall scores, for the 24 genes plus the ADME panel and STRING neighbours.",
    "opentargets_psychiatric_v1.csv": "The subset whose disease name matches a neurological or psychiatric term.",
    "gwas_gene_associations_v1.csv": "GWAS Catalog associations mapped to the same genes, with p value split into mantissa and exponent.",
    "gwas_psychiatric_associations_v1.csv": "The neurological and psychiatric subset of those associations.",
    "uniprot_proteins_v1.csv": "Reviewed human UniProt entry for each gene, with a function summary.",
    "uniprot_variants_v1.csv": "Every annotated natural variant of those proteins, with consequence, clinical significance and dbSNP identifiers.",
    "uniprot_variant_frequencies_v1.csv": "Reported allele frequencies for those variants, by population and source panel. The quantitative basis for interindividual variability.",
    # --- literature
    "europepmc_claim_hits_v1.csv": "One row per claim the report makes, with the Europe PMC query and how many indexed articles it returns. Zero-hit claims are kept.",
    "europepmc_articles_v1.csv": "The most-cited articles per claim, with PMID, DOI, journal, year and citation count. Cite from here.",
    # --- integrated tables
    "gene_evidence_table_v3.csv": "One row per gene, one column group per database. The integration result at gene level.",
    "gene_evidence_db_coverage_v3.csv": "Long form of the same thing: gene by database, with whether evidence exists. Drives the coverage figure.",
    "combination_candidates_v1.csv": "Candidate chemical pairs with the five independent evidence axes and the rationale text for each.",
    # --- Codex-collected (may be absent)
    "cpic_gene_drug_pairs_v1.csv": "CPIC gene-drug pairs with CPIC level and guideline. Collected separately because the host is unreachable from the analysis machine.",
    "cpic_allele_frequency_v1.csv": "CPIC allele frequencies by biogeographical group.",
    "cpic_phenotype_recommendation_v1.csv": "CPIC prescribing recommendations by metaboliser phenotype.",
    "pharmgkb_clinical_annotations_v1.csv": "PharmGKB clinical annotations with level of evidence.",
    "pubchem_assaysummary_v1.csv": "PubChem BioAssay summaries for the five chemicals.",
    "pubchem_cyp_assays_v1.csv": "The CYP-related subset of those assays.",
    "aopwiki_neurotox_aops_v1.csv": "AOP-Wiki adverse outcome pathways matching neurotoxicity terms.",
    "aopwiki_event_gene_map_v1.csv": "Genes and proteins annotated to AOP key events.",
    "aopwiki_geo_gene_overlap_v1.csv": "Overlap between those genes and the 24 differentially expressed genes.",
    "reactome_enrichment_geo_17_nonY_v1.csv": "Reactome over-representation result for the 17 non-Y genes, with FDR.",
    "reactome_enrichment_geo_24_all_v1.csv": "The same for all 24 genes, so the effect of the Y-linked genes can be seen.",
    "reactome_enrichment_adme_panel_v1.csv": "The same for the drug-metabolism panel.",
}

FIGURES = {
    # "10 databases" is this figure's own scope - the ones that hold records
    # at gene level - and not the project's database count, which is
    # n_databases in report_facts.md. Said plainly here because a caption
    # written from this line was read as the report's count
    # (attempt_log.md row 113).
    "fig_01_db_coverage.png": "24 genes by the 10 databases that hold gene-level records (of the project's n_databases in total; the compound-level sources are the grey rows at the foot): which database holds a record for which gene, and how many.",
    "fig_02_psychiatric_landscape.png": "Gene by neurological or psychiatric disease, shaded by Open Targets association score, with GWAS agreement marked.",
    "fig_03_variability.png": "Variant load per clearance enzyme, and where those variants sit in the population.",
    "fig_04_mechanism_chain.png": "The three measured steps of the proposed mechanism, each on its own axis.",
    "fig_05_integration_map.png": "How the databases were joined and on which identifier.",
    "fig_06_literature_support.png": "Europe PMC article counts for every claim the report makes, grouped by kind of claim.",
    "fig_07_combination_axes.png": "How many distinct assays measured the clearance route each pair shares. Alphabetical order; it is coverage, not a ranking.",
    "fig_08_method_comparison_v1.png": "The ten pairs under three methods, showing that the position of a pair depends on the method. The evidence for reporting no ranking.",
}

LOGS = {
    "search_log.md": "Dated running log of every lookup, including the ones that failed and how they were resolved. The deltamethrin CAS discrepancy is recorded here.",
    "figure_notes_v5.md": "Validation results for the earlier STRING and KEGG figures.",
    "figure_notes_v1.md": "One entry per report figure: what it shows and, more importantly, what it cannot be used to say. The source of the sentence under each figure.",
    "method_notes_v1.md": "The three-method comparison: definitions, what each method assumes, its limitation, and why no method is ranked.",
    "attempt_log.md": "Every attempt, what went wrong, what it taught, and whether the fix is done or still pending.",
    "reproduction_check.md": "The result of rebuilding every output from the committed data and comparing bytes.",
    "assay_roles_log_v1.md": "How each PubChem assay was classified by endpoint, and why substrate status is not measured anywhere in this project.",
    "substrate_literature_log_v1.md": "The Europe PMC queries behind the substrate papers, why a citation-ranked pool was not used, and the caveats each paper carries.",
    "chembl_log_v1.md": "ChEMBL collection log, including the INCB match rate and why it is low.",
    "gwas_catalog_log_v1.md": "GWAS Catalog collection log, including why the trait-side pass was dropped.",
    "uniprot_variation_log_v1.md": "UniProt collection log with self-checks.",
    "opentargets_log_v1.md": "Open Targets collection log with self-checks.",
    "europepmc_log_v1.md": "Europe PMC log: claims tested, zero-hit claims, failures.",
    "combination_candidates_log_v1.md": "How the candidate pairs were scored, and the caveats that must reach the report.",
    "gene_evidence_v3_log.md": "Coverage per database and which sources were missing when the table was built.",
    "report_figures_log_v1.md": "Which figures were built, which were skipped, and the design rules applied.",
}


def describe(folder, name):
    path = os.path.join(folder, name)
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            sample = f.read(4096)
            f.seek(0)
            delim = "\t" if name.endswith(".tsv") else ","
            reader = csv.reader(f, delimiter=delim)
            header = next(reader, [])
            rows = sum(1 for _ in reader)
        return rows, header
    except Exception:
        return None, None


def main():
    lines = ["# Data dictionary", "",
             f"Generated {date.today().isoformat()} by `skill/build_data_dictionary.py`.",
             "",
             "Every table the report can draw on. Row counts are what is committed in this "
             "repository. A file listed as *not collected* means the step that produces it "
             "has not been run; say so in the report rather than working around it.",
             ""]

    for folder, label in ((DATA, "data"), (EXP, "experiment")):
        tables = sorted(n for n in os.listdir(folder)
                        if n.endswith((".csv", ".tsv")))
        lines.append(f"\n## `{label}/` tables\n")
        lines.append("| file | rows | description | columns |")
        lines.append("|---|---|---|---|")
        for name in tables:
            rows, header = describe(folder, name)
            desc = DESCRIPTIONS.get(name, "_(undescribed; inspect before using)_")
            cols = ", ".join(header[:10]) + (" ..." if header and len(header) > 10 else "")
            lines.append(f"| `{label}/{name}` | {rows if rows is not None else '?'} | "
                         f"{desc} | {cols} |")

    lines.append("\n## Figures\n")
    lines.append("| file | what it shows |")
    lines.append("|---|---|")
    for name, desc in FIGURES.items():
        exists = os.path.exists(os.path.join(EXP, name))
        lines.append(f"| `experiment/{name}` | {desc}"
                     f"{'' if exists else '  **(not built)**'} |")

    lines.append("\n## Logs worth reading before writing\n")
    lines.append("| file | what it records |")
    lines.append("|---|---|")
    for name, desc in LOGS.items():
        exists = os.path.exists(os.path.join(EXP, name))
        lines.append(f"| `experiment/{name}` | {desc}"
                     f"{'' if exists else '  **(absent)**'} |")

    missing = [n for n in DESCRIPTIONS
               if not os.path.exists(os.path.join(DATA, n))
               and not os.path.exists(os.path.join(EXP, n))]
    if missing:
        lines.append("\n## Not collected\n")
        lines.append("These tables are described above but are not in the repository yet:")
        lines.append("")
        for n in sorted(missing):
            lines.append(f"- `{n}`")

    with open(os.path.join(HERE, "data_dictionary.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"data_dictionary.md written; {len(missing)} described files not yet collected")


if __name__ == "__main__":
    main()
