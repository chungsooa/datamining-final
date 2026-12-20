# Data dictionary

Generated 2026-12-20 by `skill/build_data_dictionary.py`.

Every table the report can draw on. Row counts are what is committed in this repository. A file listed as *not collected* means the step that produces it has not been run; say so in the report rather than working around it.


## `data/` tables

| file | rows | description | columns |
|---|---|---|---|
| `data/GSE251778_sample_columns.csv` | 169 | The sample columns of the GEO series, used to check group sizes before any differential expression number is quoted. | column_order, sample_column_name, group_in_count_file, platform_in_count_file, GEO_GSM_mapping_status |
| `data/aopwiki_aops_v1.csv` | 598 | Every adverse outcome pathway in AOP-Wiki, with the ones touching the nervous system marked. | aop_id, title, short_name, oecd_status_id, saaop_status_id, abstract |
| `data/aopwiki_geo_gene_overlap_v1.csv` | 1 | Overlap between those genes and the 24 differentially expressed genes. | gene_symbol, symbol, in_gse251778_set, event_id, aop_title, event_title, biological_organization, match_method |
| `data/aopwiki_key_events_v1.csv` | 155 | Key events of those pathways with their level of biological organisation. | event_id, title, short_name, biological_organization, matched_terms, description |
| `data/aopwiki_neurotox_aops_v1.csv` | 189 | AOP-Wiki adverse outcome pathways matching neurotoxicity terms. | aop_id, title, short_name, oecd_status_id, saaop_status_id, abstract, matched_terms, matched_term_count |
| `data/aopwiki_pyrethroid_match_v1.csv` | 8 | Which of the five compounds AOP-Wiki lists as a stressor. Gene mapping is by text match, not curated annotation, so it is near zero and must be reported as a limitation. | stressor_id, name, description, matched_compound, match_method |
| `data/aopwiki_stressors_v1.csv` | 884 | AOP-Wiki stressors; eight of this project's compounds appear here. | stressor_id, name, description |
| `data/chembl_cns_drug_cyp_v1.csv` | 69 | The further subset for WHO ATC class N drugs. This is the drug-interaction panel used in the report. | met_id, drug_chembl_id, substrate_chembl_id, substrate_name, metabolite_chembl_id, metabolite_name, enzyme_name, target_chembl_id, met_conversion, met_comment ... |
| `data/chembl_compound_map_v1.csv` | 13 | The five chemicals looked up in ChEMBL, with whether the preferred name matched exactly. Prallethrin was not found. | kegg_compound_id, name, cas, chembl_id, chembl_pref_name, inchikey, max_phase, match_rank, found |
| `data/chembl_cyp_metabolism_v1.csv` | 636 | The subset of that table where the enzyme is a cytochrome P450 or a carboxylesterase, with drug name, ATC codes and a psychotropic flag. | met_id, drug_chembl_id, substrate_chembl_id, substrate_name, metabolite_chembl_id, metabolite_name, enzyme_name, target_chembl_id, met_conversion, met_comment ... |
| `data/chembl_incb_metabolism_link_v1.csv` | 382 | The attempted match between INCB substances and ChEMBL metabolism records. Mostly unmatched, and kept as the record of that check. | incb_ids_code, incb_schedule, incb_drug_name, incb_other_name, incb_cas, incb_cid, incb_inchikey, incb_list, match_method, enzyme_name ... |
| `data/chembl_metabolism_v1.csv` | 2147 | ChEMBL's full curated drug-metabolism table: substrate, metabolite, enzyme, references. | met_id, drug_chembl_id, substrate_chembl_id, substrate_name, metabolite_chembl_id, metabolite_name, enzyme_name, target_chembl_id, met_conversion, met_comment ... |
| `data/chembl_pyrethroid_activities_v1.csv` | 495 | Every ChEMBL activity record for the matched compounds: target, assay description, measurement type, value and units. This is the assay evidence. | compound_name, molecule_chembl_id, assay_chembl_id, assay_description, assay_type, target_chembl_id, target_pref_name, target_organism, standard_type, standard_relation ... |
| `data/chemical_node_sets_v1.csv` | 551 | One row per chemical and node. Gene nodes are distinct human Entrez ids from CTD; pathway nodes are KEGG pathways plus Reactome pathways collapsed to their top level. Carries the PMIDs behind each gene so a single-paper link can be seen. | chemical, node_type, node_id, node_label, node_sources, species, supporting_pmids, pmid_count |
| `data/citations_v1.csv` | 7 | Full bibliographic records for every PMID the report cites, fetched from Europe PMC by experiment/query_citations_v1.py. The reference list is copied from here, never written from memory. | pmid, authors, title, journal, year, volume, pages, doi |
| `data/clinicaltrials_product_search_v1.csv` | 5 | ClinicalTrials.gov second pass, searching net product names rather than chemicals: hits per term and how many studies name one of the five compounds. The terms are a convenience sample of synergist nets. | product_term, status, hit_count, studies_retrieved, studies_with_a_compound, co_exposure_studies, query_url, retrieved |
| `data/clinicaltrials_product_studies_v1.csv` | 16 | One row per study and compound from that pass, with how the compound was found (intervention name, intervention description, or text only) and the registry's own sentence verbatim in evidence_quote. A product's composition is never inferred from its brand. | compound, product_term, nct_id, brief_title, match_kind, matched_in, evidence_quote, conditions, intervention_names, study_type ... |
| `data/clinicaltrials_search_v1.csv` | 5 | ClinicalTrials.gov search result per compound: hits returned, and the split into trials whose own intervention list names the compound and trials matched on text alone. Quote the intervention count, not the hit count. | compound, hit_count, studies_retrieved, intervention_matches, text_only_matches, status, query_url, retrieved |
| `data/clinicaltrials_studies_v1.csv` | 95 | One row per study returned, with design, condition, primary outcome, status and whether results are posted. why_not_intervention says where the name was found when the study is text-only. | compound, nct_id, brief_title, match_kind, why_not_intervention, conditions, interventions, study_type, phases, allocation ... |
| `data/clinpgx_chemical_search_v1.csv` | 5 | ClinPGx chemical lookup for the five compounds. A record means catalogued, not associated with an outcome; no_entry means asked and not found. | compound, status, hit_count, clinpgx_id, types, record_url, query_url, retrieved |
| `data/clinpgx_evidence_v1.csv` | 1 | The CYP3A4 gene record (PA130) with one clinical annotation kept in full, and the number of annotations the query returned. | gene_pa, gene_symbol, variant_pa_or_rs, drug, annotation_id, raw_level_of_evidence, pmid, record_url, n_annotations_returned, query_url ... |
| `data/combination_candidates_v1.csv` | 58 | Candidate chemical pairs with the five independent evidence axes and the rationale text for each. | compound_a, compound_b, pair_type, axis_A_shared_pxr, axis_B_shared_cyp, shared_cyp_isoforms, shared_cyp_evidence_kind, compound_a_cyp, compound_a_cyp_assay, compound_b_cyp ... |
| `data/compound_enzyme_links_v1.csv` | 274 | Compound to receptor or enzyme links assembled from the assay and metabolism tables, with the source and measurement behind each one. | compound, partner_type, partner, evidence_source, measure, relation, value, units, assay, organism_note |
| `data/cpic_allele_frequency_v1.csv` | 2876 | CPIC allele frequencies by biogeographical group. | gene, allele_name, population_group, ethnicity, frequency, frequency_unweighted_mean, frequency_min, frequency_max, subject_count, pmid |
| `data/cpic_diplotype_phenotype_v1.csv` | 21549 | CPIC diplotype to metabolic phenotype assignments for the clearance genes. | gene, diplotype, generesult, activity_score, function_allele_1, function_allele_2, lookupkey, description |
| `data/cpic_gene_drug_pairs_v1.csv` | 218 | CPIC gene-drug pairs with CPIC level and guideline. Collected separately because the host is unreachable from the analysis machine. | gene, drug, drug_id, atc_codes, cpic_level, pgx_on_fda_label, clinpgx_level, guideline_id, guideline_name, guideline_url ... |
| `data/cpic_phenotype_recommendation_v1.csv` | 1691 | CPIC prescribing recommendations by metaboliser phenotype. | gene, drug, phenotypes, allele_status, activity_score, implications, drug_recommendation, classification, population, comments ... |
| `data/cpic_psychotropic_pairs_v1.csv` | 116 | CPIC gene-drug pairs restricted to WHO ATC class N (nervous system) drugs. | gene, drug, drug_id, atc_codes, cpic_level, pgx_on_fda_label, clinpgx_level, guideline_id, guideline_name, guideline_url ... |
| `data/ctd_chemical_first_v4.csv` | 14234 | CTD interactions retrieved chemical-first for the five chemicals. Larger and less specific than the gene-first table. | chemical_name, cas_rn, gene_symbol, gene_id, organism, interaction_text, interaction_actions, pmids |
| `data/ctd_gene_chemical_v4.csv` | 4121 | CTD chemical-gene interactions retrieved gene-first for the 24 genes. | query_symbol, query_geneid, ctd_gene_symbol, chemical_name, chemical_id, cas_rn, interaction_text, interaction_actions, organism, pmids ... |
| `data/ctd_incb_hits_v4.csv` | 102 | The subset of CTD records linking an INCB controlled substance to one of the 24 genes. | query_symbol, query_geneid, ctd_gene_symbol, chemical_name, chemical_id, cas_rn, interaction_text, interaction_actions, organism, pmids ... |
| `data/ctd_pair_shared_genes_long_v3.csv` | 39 | The same shared genes, one row per pair and gene, with the interaction records behind each. | compound_a, compound_b, symbol, in_geo24, psychiatric_association, actions_a, actions_b, pmid_count_a, pmid_count_b |
| `data/ctd_pair_shared_genes_v3.csv` | 10 | Shared CTD target genes for all ten chemical pairs, restricted to the 45-gene research panel. Supersedes the v2 table, which held only four pairs. | compound_a, compound_b, ctd_genes_a, ctd_genes_b, shared_genes_all, shared_genes_panel, shared_panel_genes, shared_genes_geo24, shared_geo24_genes, shared_genes_psychiatric ... |
| `data/ctd_pyrethroid_hits_v4.csv` | 28 | The subset of CTD records linking a pyrethroid to one of the 24 genes, with PMIDs and interaction type. | query_symbol, query_geneid, ctd_gene_symbol, chemical_name, chemical_id, cas_rn, interaction_text, interaction_actions, organism, pmids ... |
| `data/ctd_sensitivity_v1.csv` | 10 | The three methods run twice: once with the chemical-to-gene link taken from CTD and once with it taken from PubChem BioAssay. Shows how much of the pair comparison rests on one database. Positions, never ranks. | compound_a, compound_b, with_ctd_m1_shared_genes, without_ctd_m1_shared_genes, with_ctd_m2_jaccard, without_ctd_m2_jaccard, with_ctd_m3_shared_pathways, without_ctd_m3_shared_pathways, position_with_ctd_m1, position_without_ctd_m1 ... |
| `data/docking_inputs_v1.csv` | 8 | The eight ligands docked: five study compounds and three controls, with the PubChem CID, the SMILES the 3D conformer was built from, and, for a control, the measured evidence and PMID that make it one. | ligand, pubchem_cid, molecular_formula, smiles, heavy_atoms, rotatable_bonds, role, control_for, control_evidence, control_evidence_pmid ... |
| `data/docking_redock_validation_v1.csv` | 6 | The re-docking check: the co-crystal ligand docked back into its own site, and how far the result sits from the crystal pose. This is what says how far the docking can be trusted at each enzyme. | enzyme, pdb, reference_ligand, heavy_atoms, seed, exhaustiveness, top_pose_affinity_kcal_per_mol, top_pose_rmsd_a, closest_pose_rmsd_a, rank_of_closest_pose ... |
| `data/docking_results_v1.csv` | 48 | One row per docking run: two enzymes x eight ligands x three seeds. The scores are predicted by AutoDock Vina, not measured, and scores from different enzymes are not comparable with each other. | enzyme, pdb, ligand, pubchem_cid, role, control_for, heavy_atoms, rotatable_bonds, seed, exhaustiveness ... |
| `data/docking_summary_v1.csv` | 16 | The mean, SD and spread of the three runs per ligand per enzyme. The spread measures the stochastic search, not experimental error. | enzyme, pdb, ligand, role, control_for, runs, mean_best_affinity_kcal_per_mol, sd_across_seeds, min_kcal_per_mol, max_kcal_per_mol ... |
| `data/enrichr_gene_hits_v2.csv` | 5 | _(undescribed; inspect before using)_ | gene, hit_count, libraries |
| `data/enrichr_lincs_gene_freq_v1.csv` | 17 | _(undescribed; inspect before using)_ | gene, count, fraction_of_significant_terms, significant_term_count |
| `data/enrichr_results_v2.csv` | 354 | _(undescribed; inspect before using)_ | library, rank, term, p_value, adj_p_value, z_score, combined_score, overlap_genes |
| `data/enrichr_targeted_coverage_v1.csv` | 105 | _(undescribed; inspect before using)_ | keyword, library, hit_count, min_adj_p_value |
| `data/enrichr_targeted_hits_v1.csv` | 155 | _(undescribed; inspect before using)_ | library, keyword, term_short, rank_in_library, adj_p_value, combined_score, overlap_genes |
| `data/europepmc_articles_v1.csv` | 940 | The most-cited articles per claim, with PMID, DOI, journal, year and citation count. Cite from here. | claim_id, claim_group, pmid, pmcid, doi, title, journal, year, cited_by_count, is_open_access ... |
| `data/europepmc_claim_hits_v1.csv` | 122 | One row per claim the report makes, with the Europe PMC query and how many indexed articles it returns. Zero-hit claims are kept. | claim_id, claim_group, claim, query, hit_count, articles_kept, status |
| `data/figure_counts_v1.csv` | 9 | _(undescribed; inspect before using)_ | figure, key, value, source_file, note |
| `data/gene_annotation.csv` | 52237 | _(undescribed; inspect before using)_ | gene_id, gene_symbol, gene_name, gene_function_summary, annotation_source, annotation_date, annotation_match |
| `data/gene_evidence_db_coverage_v3.csv` | 336 | Long form of the same thing: gene by database, with whether evidence exists. Drives the coverage figure. | symbol, database, has_evidence, value |
| `data/gene_evidence_table_v3.csv` | 24 | One row per gene, one column group per database. The integration result at gene level. | symbol, entrez_geneid, gene_type, model_support, group_direction, sex_linked_flag, ctd_pyrethroid_chem_count, ctd_pyrethroid_chems, ctd_pyrethroid_pmid_count, ctd_incb_chem_count ... |
| `data/gene_ids_v3.csv` | 35 | Gene symbol to Ensembl and Entrez identifier mapping, with the failures recorded rather than dropped. | symbol, ensembl_id, entrez_geneid, species, source, lookup_date, failure_reason, failure_type, gene_type |
| `data/gwas_gene_associations_v1.csv` | 1707 | GWAS Catalog associations mapped to the same genes, with p value split into mantissa and exponent. | query, query_type, gene_group, accession_id, pubmed_id, author, publication_date, trait_name, efo_trait_ids, efo_trait_labels ... |
| `data/gwas_psychiatric_associations_v1.csv` | 141 | The neurological and psychiatric subset of those associations. | query, query_type, gene_group, accession_id, pubmed_id, author, publication_date, trait_name, efo_trait_ids, efo_trait_labels ... |
| `data/kegg_compound_ids_v2.csv` | 5 | The five chemicals with KEGG compound id, CAS number and a check that the CAS matched the expected value. | compound_id, kegg_names, cas_kegg, pubchem_sid, chebi, cas_expected, cas_match |
| `data/kegg_gene_entry_pathways_v1.csv` | 9 | _(undescribed; inspect before using)_ | symbol, entrez, pathway_id, pathway_name |
| `data/kegg_gene_pathways_v1.csv` | 44 | KEGG pathways for the 24 genes. | symbol, entrez, pathway_id, pathway_name |
| `data/method_comparison_v1.csv` | 10 | The same question - which pair is most likely to interact - answered by shared gene count, Jaccard similarity and shared pathway count. Every rank column is NA because all three methods reach their nodes through CTD; the position columns are what the report may cite. | chemical_a, chemical_b, m1_shared_genes, m1_position, m1_rank, m1_tied, m2_jaccard, m2_position, m2_rank, m2_tied ... |
| `data/opentargets_gene_disease_v1.csv` | 18376 | Open Targets gene-disease associations with overall scores, for the 24 genes plus the ADME panel and STRING neighbours. | query_symbol, gene_group, target_id, disease_id, disease_name, association_score_overall |
| `data/opentargets_psychiatric_v1.csv` | 1410 | The subset whose disease name matches a neurological or psychiatric term. | query_symbol, gene_group, target_id, disease_id, disease_name, association_score_overall |
| `data/pair_shared_nodes_v1.csv` | 10 | One row per chemical pair: shared genes, shared pathways, Jaccard similarity, and how many shared genes rest on a single PubMed id. `shared_pathways_nested` is the count before nested Reactome pathways were collapsed and is kept only to show the correction. | chemical_a, chemical_b, shared_genes, shared_pathways, shared_pathways_nested, shared_total, node_sources, genes_a, genes_b, ctd_records_a ... |
| `data/pubchem_activity_summary_v1.csv` | 46 | Per compound and gene: how many assays were Active, how many Inactive. An Inactive record is evidence that the compound was tested and did not act, not a missing value. | compound_name, target_gene_symbol, records, active_records, inactive_records, records_with_a_value, min_activity_um, median_activity_um, max_activity_um, activity_names ... |
| `data/pubchem_assay_roles_v1.csv` | 292 | Every PubChem record with what its assay actually measured: inhibition, induction by gene expression, receptor agonism, binding. An Active record means something different in each, so the endpoint must be read with the count. | compound_name, target_gene_symbol, activity_outcome, assay_endpoint, active_means, tests_substrate_status, activity_name, activity_value, activity_units, aid ... |
| `data/pubchem_assaysummary_v1.csv` | 9735 | PubChem BioAssay summaries for the five chemicals. | compound_name, cid, aid, sid, activity_outcome, target_accession, target_geneid, activity_value_um, activity_name, assay_name ... |
| `data/pubchem_cid_map_v1.csv` | 5 | The five chemicals resolved to PubChem compound ids by name, with the name PubChem matched recorded. | compound_name, cid, resolved_by, candidate_count, note |
| `data/pubchem_cyp_assays_v1.csv` | 292 | The CYP-related subset of those assays. | compound_name, target_gene_symbol, target_geneid, activity_outcome, activity_name, activity_value, activity_units, assay_name, assay_type, aid ... |
| `data/pubchem_human_targets_v1.csv` | 5578 | PubChem BioAssay records for the five chemicals against human gene targets, with the activity outcome kept as PubChem reports it. | compound_name, cid, aid, sid, activity_outcome, target_accession, target_geneid, activity_value_um, activity_name, assay_name ... |
| `data/pubchem_role_summary_v1.csv` | 78 | The same records counted per compound, enzyme and endpoint. This is the table the combination argument is built on; the undifferentiated summary beside it must not be used for that. | compound_name, target_gene_symbol, assay_endpoint, active_records, inactive_records, other_outcome_records, min_active_value, max_active_value, value_units, readouts_behind_the_range ... |
| `data/reactome_enrichment_adme_panel_v1.csv` | 51 | The same for the drug-metabolism panel. | gene_set, pathway_stid, pathway_name, entities_found, entities_total, entities_ratio, p_value, fdr, significant_fdr_0_05, reactions_found ... |
| `data/reactome_enrichment_geo_17_nonY_v1.csv` | 101 | Reactome over-representation result for the 17 non-Y genes, with FDR. | gene_set, pathway_stid, pathway_name, entities_found, entities_total, entities_ratio, p_value, fdr, significant_fdr_0_05, reactions_found ... |
| `data/reactome_enrichment_geo_24_all_v1.csv` | 119 | The same for all 24 genes, so the effect of the Y-linked genes can be seen. | gene_set, pathway_stid, pathway_name, entities_found, entities_total, entities_ratio, p_value, fdr, significant_fdr_0_05, reactions_found ... |
| `data/reactome_enrichment_string_neighbour_v1.csv` | 146 | Reactome over-representation for the STRING neighbours of the seed genes. | gene_set, pathway_stid, pathway_name, entities_found, entities_total, entities_ratio, p_value, fdr, significant_fdr_0_05, reactions_found ... |
| `data/reactome_pathway_hierarchy_v1.csv` | 174 | Each significant Reactome pathway with the top-level pathway that contains it. Used to stop a pathway and the pathway containing it being counted as two independent facts. | pathway_stid, pathway_name, gene_set, top_level_pathway, fdr |
| `data/string_ids_v1.csv` | 24 | STRING protein identifiers for the 24 genes. | query_symbol, string_id, preferred_name, query_match, preferred_name_differs |
| `data/string_network_full_v1.tsv` | 25 | STRING functional interactions among the 24 genes at confidence 0.700 and above. | stringId_A, stringId_B, preferredName_A, preferredName_B, ncbiTaxonId, score, nscore, fscore, pscore, ascore ... |
| `data/string_network_physical_v1.tsv` | 1 | The physical-interaction subset of the same network. | stringId_A, stringId_B, preferredName_A, preferredName_B, ncbiTaxonId, score, nscore, fscore, pscore, ascore ... |
| `data/string_seed_FOSB_v1.tsv` | 48 | STRING neighbourhood of FOSB. AP-1 family. | stringId_A, stringId_B, preferredName_A, preferredName_B, ncbiTaxonId, score, nscore, fscore, pscore, ascore ... |
| `data/string_seed_NR1I2_v1.tsv` | 28 | STRING neighbourhood of NR1I2 (PXR). Contains CYP3A4, CYP2B6, CYP2C9 and ABCB1. | stringId_A, stringId_B, preferredName_A, preferredName_B, ncbiTaxonId, score, nscore, fscore, pscore, ascore ... |
| `data/string_seed_NR4A2_v1.tsv` | 16 | STRING neighbourhood of NR4A2. Contains dopaminergic genes TH, SLC6A3 and PITX3. | stringId_A, stringId_B, preferredName_A, preferredName_B, ncbiTaxonId, score, nscore, fscore, pscore, ascore ... |
| `data/string_seed_SCN3B_v1.tsv` | 55 | STRING neighbourhood of SCN3B. Sodium channel subunits only. | stringId_A, stringId_B, preferredName_A, preferredName_B, ncbiTaxonId, score, nscore, fscore, pscore, ascore ... |
| `data/substrate_literature_v1.csv` | 5 | The four papers read for the substrate leg of the combination, with what each measured, what it supports and the caveat that travels with it. Assembled by reading abstracts, not by counting search hits; one of the four is counter-evidence. | claim_id, compound, enzyme, pmid, doi, year, journal, first_author, what_the_paper_measured, what_it_supports ... |
| `data/toxcast_endpoints_v1.csv` | 5100 | One row per ToxCast assay endpoint for the five compounds, with hit call, AC50 and ACC in micromolar, target family, cell line and flags. hit_call 0 means run and did not fire. | compound, dtxsid, assay_component_endpoint_name, assay_source, assay_name, intended_target_family, intended_target_type, gene_symbol, hit_call, hitcall_continuous ... |
| `data/toxcast_nr_cyp_v1.csv` | 1088 | The nuclear-receptor and CYP subset of the above, with a group column and receptor_construct_species. The species is read from the endpoint name because the organism field names the cell line, not the receptor construct. | compound, dtxsid, assay_component_endpoint_name, assay_source, assay_name, intended_target_family, intended_target_type, gene_symbol, hit_call, hitcall_continuous ... |
| `data/toxcast_search_v1.csv` | 5 | EPA CompTox / ToxCast per compound: the DTXSID resolved by name, and how many assay endpoints, active endpoints, nuclear-receptor endpoints and CYP endpoints it holds. Panel sizes differ, so totals are not comparable across compounds. | compound, status, dtxsid, n_endpoints, n_hits, n_nuclear_receptor, n_cyp, record_url, query_url, retrieved |
| `data/union_gene_ids_v1.csv` | 77 | The differentially expressed genes from GSE251778 with fold change, adjusted p and which model found them. The starting point of everything else. | ensembl_id, symbol, entrez_geneid, gene_type, model_support, group_log2FC, group_padj, group_direction, platform_log2FC, platform_padj ... |
| `data/uniprot_proteins_v1.csv` | 36 | Reviewed human UniProt entry for each gene, with a function summary. | query_gene, gene_group, accession, entry_name, uniprot_gene_names, protein_name, sequence_length, function_summary, exact_gene_match |
| `data/uniprot_variant_frequencies_v1.csv` | 11252 | Reported allele frequencies for those variants, by population and source panel. The quantitative basis for interindividual variability. | query_gene, accession, variant_id, rsids, protein_change, population_name, frequency, source |
| `data/uniprot_variants_v1.csv` | 20963 | Every annotated natural variant of those proteins, with consequence, clinical significance and dbSNP identifiers. | query_gene, gene_group, accession, variant_id, ft_id, rsids, position, wild_type, mutated_type, protein_change ... |

## `experiment/` tables

| file | rows | description | columns |
|---|---|---|---|
| `experiment/candidate_experiments.csv` | 1 | _(undescribed; inspect before using)_ | accession, title, species, type, treatment_control, relevance_to_prallethrin_pbo, source_url, access_date, verification_note |
| `experiment/common_35_annotated.csv` | 35 | _(undescribed; inspect before using)_ | gene_id, symbol, name, group_log2FC, group_padj, group_direction, platform_group_log2FC, platform_group_padj, platform_group_direction, annotation_source |
| `experiment/ctd_overlap_stats_v2.csv` | 20 | _(undescribed; inspect before using)_ | universe, test_set, chemical, universe_size, chemical_gene_set_size_before_intersection, chemical_gene_set_size, test_set_size_before_intersection, test_set_size, test_genes_not_in_universe, overlap_k ... |
| `experiment/ctd_pair_shared_genes_v2.csv` | 32 | _(undescribed; inspect before using)_ | chemical_a, chemical_b, gene_id, symbol, prallethrin_distinct_pmid_count, other_distinct_pmid_count, prallethrin_distinct_organism_count, other_distinct_organism_count, single_pmid_prallethrin_side |
| `experiment/gene_evidence_table_v2.csv` | 24 | _(undescribed; inspect before using)_ | symbol, entrez_geneid, gene_type, model_support, group_direction, platform_direction, sex_linked_flag, ctd_pyrethroid_chem_count, ctd_pyrethroid_chems, ctd_pyrethroid_pmid_count ... |
| `experiment/geo_comparison.csv` | 2 | _(undescribed; inspect before using)_ | accession, title, organism, tissue_or_source, assay, group_sample_counts, GEO_record_files_or_downloads, source_url |
| `experiment/group_platform_crosstab.csv` | 3 | _(undescribed; inspect before using)_ | group, GPL20301, GPL24676 |
| `experiment/model_selection_comparison.csv` | 3 | _(undescribed; inspect before using)_ | model, selected_total, up_in_MDD, down_in_MDD |
| `experiment/network_edges_used_v3.csv` | 75 | _(undescribed; inspect before using)_ | figure, source, target, distinct_pmid_count, edge_width, organisms, line_style, direction_symbol, collapsed_from |
| `experiment/results_group_only_all.csv` | 52237 | _(undescribed; inspect before using)_ | gene_id, baseMean, log2FoldChange, lfcSE, stat, pvalue, padj |
| `experiment/results_group_only_all_annotated.csv` | 52237 | _(undescribed; inspect before using)_ | gene_id, baseMean, log2FoldChange, lfcSE, stat, pvalue, padj, gene_symbol, gene_name, gene_function_summary ... |
| `experiment/results_group_only_selected.csv` | 59 | _(undescribed; inspect before using)_ | gene_id, baseMean, log2FoldChange, lfcSE, stat, pvalue, padj, direction |
| `experiment/results_group_only_selected_annotated.csv` | 59 | _(undescribed; inspect before using)_ | gene_id, baseMean, log2FoldChange, lfcSE, stat, pvalue, padj, direction, gene_symbol, gene_name ... |
| `experiment/results_platform_group_all.csv` | 52237 | _(undescribed; inspect before using)_ | gene_id, baseMean, log2FoldChange, lfcSE, stat, pvalue, padj |
| `experiment/results_platform_group_all_annotated.csv` | 52237 | _(undescribed; inspect before using)_ | gene_id, baseMean, log2FoldChange, lfcSE, stat, pvalue, padj, gene_symbol, gene_name, gene_function_summary ... |
| `experiment/results_platform_group_selected.csv` | 53 | _(undescribed; inspect before using)_ | gene_id, baseMean, log2FoldChange, lfcSE, stat, pvalue, padj, direction |
| `experiment/results_platform_group_selected_annotated.csv` | 53 | _(undescribed; inspect before using)_ | gene_id, baseMean, log2FoldChange, lfcSE, stat, pvalue, padj, direction, gene_symbol, gene_name ... |
| `experiment/sample_map.csv` | 169 | _(undescribed; inspect before using)_ | count_column_name, GSM, title, group(MDD/control), platform(GPL), 원문 characteristics |
| `experiment/sample_map_random10.csv` | 10 | _(undescribed; inspect before using)_ | count_column_name, GSM, title, group, platform |
| `experiment/selected_failed_annotation_ensembl_retry.csv` | 47 | _(undescribed; inspect before using)_ | gene_symbol, gene_name, gene_function_summary, annotation_source, annotation_date, annotation_match, gene_id |
| `experiment/structured_group_comparison.csv` | 169 | _(undescribed; inspect before using)_ | count_column_name, GSM, old_group, structured_characteristics_group, different |

## Figures

| file | what it shows |
|---|---|
| `experiment/fig_01_db_coverage.png` | 24 genes by the 10 databases that hold gene-level records (of the project's n_databases in total; the compound-level sources are the grey rows at the foot): which database holds a record for which gene, and how many. |
| `experiment/fig_02_psychiatric_landscape.png` | Gene by neurological or psychiatric disease, shaded by Open Targets association score, with GWAS agreement marked. |
| `experiment/fig_03_variability.png` | Variant load per clearance enzyme, and where those variants sit in the population. |
| `experiment/fig_04_mechanism_chain.png` | The three measured steps of the proposed mechanism, each on its own axis. |
| `experiment/fig_05_integration_map.png` | How the databases were joined and on which identifier. |
| `experiment/fig_06_literature_support.png` | Europe PMC article counts for every claim the report makes, grouped by kind of claim. |
| `experiment/fig_07_combination_axes.png` | How many distinct assays measured the clearance route each pair shares. Alphabetical order; it is coverage, not a ranking. |
| `experiment/fig_08_method_comparison_v1.png` | The ten pairs under three methods, showing that the position of a pair depends on the method. The evidence for reporting no ranking. |

## Logs worth reading before writing

| file | what it records |
|---|---|
| `experiment/search_log.md` | Dated running log of every lookup, including the ones that failed and how they were resolved. The deltamethrin CAS discrepancy is recorded here. |
| `experiment/figure_notes_v5.md` | Validation results for the earlier STRING and KEGG figures. |
| `experiment/figure_notes_v1.md` | One entry per report figure: what it shows and, more importantly, what it cannot be used to say. The source of the sentence under each figure. |
| `experiment/method_notes_v1.md` | The three-method comparison: definitions, what each method assumes, its limitation, and why no method is ranked. |
| `experiment/attempt_log.md` | Every attempt, what went wrong, what it taught, and whether the fix is done or still pending. |
| `experiment/reproduction_check.md` | The result of rebuilding every output from the committed data and comparing bytes. |
| `experiment/assay_roles_log_v1.md` | How each PubChem assay was classified by endpoint, and why substrate status is not measured anywhere in this project. |
| `experiment/substrate_literature_log_v1.md` | The Europe PMC queries behind the substrate papers, why a citation-ranked pool was not used, and the caveats each paper carries. |
| `experiment/chembl_log_v1.md` | ChEMBL collection log, including the INCB match rate and why it is low. |
| `experiment/gwas_catalog_log_v1.md` | GWAS Catalog collection log, including why the trait-side pass was dropped. |
| `experiment/uniprot_variation_log_v1.md` | UniProt collection log with self-checks. |
| `experiment/opentargets_log_v1.md` | Open Targets collection log with self-checks. |
| `experiment/europepmc_log_v1.md` | Europe PMC log: claims tested, zero-hit claims, failures. |
| `experiment/combination_candidates_log_v1.md` | How the candidate pairs were scored, and the caveats that must reach the report. |
| `experiment/gene_evidence_v3_log.md` | Coverage per database and which sources were missing when the table was built. |
| `experiment/report_figures_log_v1.md` | Which figures were built, which were skipped, and the design rules applied. |

## Not collected

These tables are described above but are not in the repository yet:

- `aopwiki_event_gene_map_v1.csv`
- `id_crosswalk_v1.csv`
- `pharmgkb_clinical_annotations_v1.csv`
