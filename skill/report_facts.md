# Report facts

Generated 2026-12-20 by `skill/build_report_facts.py`.

**Every number in the report must come from this file.** If a number you want is not here, either it was not measured or the collection step that would produce it has not been run. Do not compute, estimate or round a value that is not listed. Do not carry a number from your own knowledge.

## Study design

| fact | value | source file | note |
|---|---|---|---|
| `geo_accession` | GSE251778 | `data/GSE251778_sample_columns.csv` | blood transcriptome, major depressive disorder |
| `n_de_genes` | 24 | `data/union_gene_ids_v1.csv` | differentially expressed genes carried through the whole analysis |
| `n_y_linked_genes` | 7 | `data/union_gene_ids_v1.csv` | of those, Y-linked: KDM5D, DDX3Y, ZFY, USP9Y, RPS4Y1, UTY, EIF1AY |
| `n_non_y_genes` | 17 | `data/union_gene_ids_v1.csv` |  |
| `n_pyrethroids` | 4 | `data/kegg_compound_ids_v2.csv` | permethrin, deltamethrin, bifenthrin, prallethrin |
| `synergist` | piperonyl butoxide | `data/kegg_compound_ids_v2.csv` | a synergist, not an insecticide |
| `deltamethrin_cas_canonical` | 52918-63-5 | `data/kegg_compound_ids_v2.csv` | the CAS this project treats as deltamethrin; PubChem CID 40585, InChIKey OWZREIFADZCYQD-NSHGMRRFSA-N, stereochemistry specified |
| `deltamethrin_cas_alternate` | 52820-00-5 | `experiment/search_log.md` | the CAS CTD carries under the name decamethrin; PubChem CID 2982, InChIKey OWZREIFADZCYQD-UHFFFAOYSA-N, stereochemistry NOT specified. The two records were merged because CTD, MeSH C017180 and PubChem treat them as the same entry, which is a statement about database curation and not a statement that the two are chemically identical. This project did not check whether the stereoisomers differ in activity |

## Databases used, and the count the report must state

This is the list Table 1 of the report is built from. The number of rows here is `n_databases`, and the title, the abstract and section 2 all take their count from it. A database appears only if its extract file is in `data/`.

| database | what was extracted | extract file |
|---|---|---|
| GEO (GSE251778) | differentially expressed genes from a major depressive disorder blood RNA-seq study | `data/gene_ids_v3.csv`, `data/GSE251778_sample_columns.csv` |
| CTD | curated chemical-gene interaction records for the five study compounds | `data/ctd_gene_chemical_v4.csv`, `data/ctd_chemical_first_v4.csv` |
| STRING v12.5 | protein interaction neighbourhoods of the seed genes | `data/string_ids_v1.csv` |
| KEGG | pathway membership for the panel genes | `data/kegg_gene_pathways_v1.csv` |
| Reactome | pathway membership and over-representation runs | `data/reactome_enrichment_geo_24_all_v1.csv`, `data/reactome_pathway_hierarchy_v1.csv` |
| Open Targets Platform | gene-disease association scores | `data/opentargets_gene_disease_v1.csv` |
| GWAS Catalog | reported gene-trait associations | `data/gwas_gene_associations_v1.csv` |
| UniProt Proteins API | natural variants and population frequencies for the clearance proteins | `data/uniprot_variants_v1.csv`, `data/uniprot_variant_frequencies_v1.csv` |
| ChEMBL | activity records, curated metabolism records and ATC class N drug-enzyme pairs | `data/chembl_pyrethroid_activities_v1.csv`, `data/chembl_cns_drug_cyp_v1.csv` |
| PubChem BioAssay | ADME assay records, classified by endpoint | `data/pubchem_assay_roles_v1.csv`, `data/pubchem_assaysummary_v1.csv` |
| Europe PMC | indexed article counts per claim, and the abstracts read for the substrate question | `data/europepmc_claim_hits_v1.csv`, `data/substrate_literature_v1.csv` |
| CPIC | gene-drug pairs, dosing recommendations by metaboliser group and allele frequencies by population group | `data/cpic_gene_drug_pairs_v1.csv`, `data/cpic_allele_frequency_v1.csv` |
| AOP-Wiki | adverse outcome pathways and their chemical stressors | `data/aopwiki_aops_v1.csv`, `data/aopwiki_stressors_v1.csv` |
| Enrichr / LINCS | enrichment of the differentially expressed gene set against chemical perturbation libraries | `data/enrichr_results_v2.csv` |
| ClinicalTrials.gov | registered human trials that name one of the five compounds as an intervention | `data/clinicaltrials_search_v1.csv`, `data/clinicaltrials_studies_v1.csv`, `data/clinicaltrials_product_studies_v1.csv` |
| ClinPGx | pharmacogenomic chemical records and the clinical annotations held for CYP3A4 | `data/clinpgx_chemical_search_v1.csv`, `data/clinpgx_evidence_v1.csv` |
| EPA CompTox / ToxCast (InvitroDB) | high-throughput screening endpoints for the five compounds, including the human PXR reporters and the CYP expression panels | `data/toxcast_search_v1.csv`, `data/toxcast_nr_cyp_v1.csv` |
| RCSB PDB | the two crystal structures the docking ran against, 3NXU (CYP3A4) and 4GQS (CYP2C19) | `data/docking_inputs_v1.csv` |

| fact | value | source file | note |
|---|---|---|---|
| `n_databases` | 18 | `this table` | the count the title, the abstract and section 2 must all use. Table 1 of the report has exactly this many rows |

## Database contents retrieved

| fact | value | source file | note |
|---|---|---|---|
| `n_opentargets_rows` | 18376 | `data/opentargets_gene_disease_v1.csv` |  |
| `n_opentargets_psychiatric_rows` | 1410 | `data/opentargets_psychiatric_v1.csv` |  |
| `n_gwas_rows` | 1707 | `data/gwas_gene_associations_v1.csv` |  |
| `n_gwas_psychiatric_rows` | 141 | `data/gwas_psychiatric_associations_v1.csv` |  |
| `n_gwas_genomewide_significant` | 1529 | `data/gwas_gene_associations_v1.csv` | p <= 1e-8 |
| `n_uniprot_proteins` | 36 | `data/uniprot_proteins_v1.csv` |  |
| `n_uniprot_variants` | 20963 | `data/uniprot_variants_v1.csv` |  |
| `n_uniprot_clinsig_variants` | 2657 | `data/uniprot_variants_v1.csv` |  |
| `n_uniprot_frequency_rows` | 11252 | `data/uniprot_variant_frequencies_v1.csv` | frequency ROWS, not variants: a variant carries one row per reference panel that reports it (1000 Genomes, ExAC, TOPMed, gnomAD), so this is larger than the count of variants |
| `n_uniprot_variants_with_frequency` | 8428 | `data/uniprot_variant_frequencies_v1.csv` | distinct VARIANTS that have at least one reported frequency. This is the number Figure 3 uses; the row count above is the same data counted per panel |
| `n_chembl_activity_rows` | 495 | `data/chembl_pyrethroid_activities_v1.csv` |  |
| `n_chembl_metabolism_rows` | 2147 | `data/chembl_metabolism_v1.csv` |  |
| `n_chembl_cyp_metabolism_rows` | 636 | `data/chembl_cyp_metabolism_v1.csv` |  |
| `n_ctd_gene_chemical_rows` | 4121 | `data/ctd_gene_chemical_v4.csv` |  |
| `n_ctd_pyrethroid_hits` | 28 | `data/ctd_pyrethroid_hits_v4.csv` |  |
| `n_ctd_incb_hits` | 102 | `data/ctd_incb_hits_v4.csv` |  |
| `n_kegg_gene_pathway_links` | 44 | `data/kegg_gene_pathways_v1.csv` |  |
| `n_europepmc_claims` | 122 | `data/europepmc_claim_hits_v1.csv` |  |
| `n_europepmc_articles` | 940 | `data/europepmc_articles_v1.csv` |  |
| `n_aop_gene_overlap_rows` | 1 | `data/aopwiki_geo_gene_overlap_v1.csv` | rows the gene match returned, over the whole study panel. SLC6A3 matched, by text in a key-event title |
| `n_aop_genes_in_the_24` | 0 | `data/aopwiki_geo_gene_overlap_v1.csv` | of those rows, how many are one of the 24 differentially expressed genes. This is the number section 2 and Table 1 must both use; AOP-Wiki holds no record for any of the 24, and its contribution is at the compound level instead |
| `n_cpic_gene_drug_pairs` | 218 | `data/cpic_gene_drug_pairs_v1.csv` |  |
| `n_reactome_significant_all_24_genes` | 49 | `data/reactome_enrichment_geo_24_all_v1.csv` | sex-confound check, not method 3: pathways at FDR < 0.05 when all 24 differentially expressed genes are submitted |
| `n_reactome_significant_17_non_y_genes` | 5 | `data/reactome_enrichment_geo_17_nonY_v1.csv` | the same check with the 7 Y-linked genes removed. The drop from the line above is the evidence that the enrichment was carried by sex-linked genes. Neither number is a shared-pathway count and neither may be used in the three-method comparison |
| `n_clinicaltrials_hits::permethrin` | 69 | `data/clinicaltrials_search_v1.csv` | studies the search returned for this compound. A search hit is not a trial of the compound: the API also matches the name anywhere in the record |
| `n_clinicaltrials_intervention_matches::permethrin` | 46 | `data/clinicaltrials_search_v1.csv` | of those, the ones whose own intervention list names the compound. This is the number to quote as trials of it |
| `n_clinicaltrials_text_only_matches::permethrin` | 23 | `data/clinicaltrials_search_v1.csv` | hits where the name appears only in the text, so they are excluded from the trial count |
| `n_clinicaltrials_hits::deltamethrin` | 13 | `data/clinicaltrials_search_v1.csv` | studies the search returned for this compound. A search hit is not a trial of the compound: the API also matches the name anywhere in the record |
| `n_clinicaltrials_intervention_matches::deltamethrin` | 3 | `data/clinicaltrials_search_v1.csv` | of those, the ones whose own intervention list names the compound. This is the number to quote as trials of it |
| `n_clinicaltrials_text_only_matches::deltamethrin` | 10 | `data/clinicaltrials_search_v1.csv` | hits where the name appears only in the text, so they are excluded from the trial count |
| `n_clinicaltrials_hits::bifenthrin` | 0 | `data/clinicaltrials_search_v1.csv` | studies the search returned for this compound. A search hit is not a trial of the compound: the API also matches the name anywhere in the record |
| `n_clinicaltrials_intervention_matches::bifenthrin` | 0 | `data/clinicaltrials_search_v1.csv` | of those, the ones whose own intervention list names the compound. This is the number to quote as trials of it |
| `n_clinicaltrials_text_only_matches::bifenthrin` | 0 | `data/clinicaltrials_search_v1.csv` | hits where the name appears only in the text, so they are excluded from the trial count |
| `n_clinicaltrials_hits::prallethrin` | 1 | `data/clinicaltrials_search_v1.csv` | studies the search returned for this compound. A search hit is not a trial of the compound: the API also matches the name anywhere in the record |
| `n_clinicaltrials_intervention_matches::prallethrin` | 0 | `data/clinicaltrials_search_v1.csv` | of those, the ones whose own intervention list names the compound. This is the number to quote as trials of it |
| `n_clinicaltrials_text_only_matches::prallethrin` | 1 | `data/clinicaltrials_search_v1.csv` | hits where the name appears only in the text, so they are excluded from the trial count |
| `n_clinicaltrials_hits::piperonyl_butoxide` | 12 | `data/clinicaltrials_search_v1.csv` | studies the search returned for this compound. A search hit is not a trial of the compound: the API also matches the name anywhere in the record |
| `n_clinicaltrials_intervention_matches::piperonyl_butoxide` | 5 | `data/clinicaltrials_search_v1.csv` | of those, the ones whose own intervention list names the compound. This is the number to quote as trials of it |
| `n_clinicaltrials_text_only_matches::piperonyl_butoxide` | 7 | `data/clinicaltrials_search_v1.csv` | hits where the name appears only in the text, so they are excluded from the trial count |
| `n_clinicaltrials_studies_retrieved` | 95 | `data/clinicaltrials_studies_v1.csv` | study records written, over all five compounds |
| `n_clinicaltrials_completed_studies` | 67 | `data/clinicaltrials_studies_v1.csv` |  |
| `n_clinicaltrials_completed_with_results` | 16 | `data/clinicaltrials_studies_v1.csv` | completed is a status, not a publication: this is how many of the completed studies have posted results |
| `n_human_co_exposure_studies_proposed_pair` | 3 | `data/clinicaltrials_product_studies_v1.csv` | registered studies whose own text says the product carries both permethrin and piperonyl butoxide. This is the human evidence that the proposed pair is used together |
| `n_human_co_exposure_studies_other_pyrethroid` | 2 | `data/clinicaltrials_product_studies_v1.csv` | the same for a pyrethroid other than permethrin. These are context, not candidate combinations: the pair this report proposes is chosen on mechanism, and a trial of another pair is not a reason to propose that pair |
| `co_exposure_trial_proposed_pair::nct_id` | NCT02288637 | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::title` | Evaluation of a Novel Long Lasting Insecticidal Net and Indoor Residual Spray Product | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::condition` | Malaria; Anaemia | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::study_type` | INTERVENTIONAL | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::allocation` | RANDOMIZED | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::design` | FACTORIAL | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::enrolment` | 3840 | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::primary_outcome` | Difference in prevalence of malaria infection in children 0.5-14 years between intervention arms; Difference in Entomological Inoculation Rate | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::overall_status` | COMPLETED | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::has_results` | false | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_proposed_pair::registry_sentence` | Olyset Plus is a LLIN containing the pyrethroid permethrin and the synergist piperonyl butoxide PBO as the active ingredients (AI).The LLIN can withstand repeated washing and retains efficacy over years of use | `data/clinicaltrials_product_studies_v1.csv` | the proposed pair's co-exposure trial, written out in full. Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing |
| `co_exposure_trial_other_pyrethroid::nct_id` | NCT04566510 | `data/clinicaltrials_product_studies_v1.csv` | named in one sentence as context only: trials of another pyrethroid with the same synergist exist. It must not be written as a candidate combination |
| `co_exposure_trial_other_pyrethroid::compounds` | deltamethrin, piperonyl butoxide | `data/clinicaltrials_product_studies_v1.csv` |  |
| `n_toxcast_endpoints::permethrin` | 1188 | `data/toxcast_search_v1.csv` | assay endpoints the dashboard holds for this compound. Panels differ in size between compounds, so hit totals are not comparable across compounds |
| `n_toxcast_active_endpoints::permethrin` | 135 | `data/toxcast_search_v1.csv` | endpoints that fired. The rest were run and did not fire, which is evidence against activity, not a missing value |
| `n_toxcast_endpoints::deltamethrin` | 948 | `data/toxcast_search_v1.csv` | assay endpoints the dashboard holds for this compound. Panels differ in size between compounds, so hit totals are not comparable across compounds |
| `n_toxcast_active_endpoints::deltamethrin` | 137 | `data/toxcast_search_v1.csv` | endpoints that fired. The rest were run and did not fire, which is evidence against activity, not a missing value |
| `n_toxcast_endpoints::bifenthrin` | 1139 | `data/toxcast_search_v1.csv` | assay endpoints the dashboard holds for this compound. Panels differ in size between compounds, so hit totals are not comparable across compounds |
| `n_toxcast_active_endpoints::bifenthrin` | 180 | `data/toxcast_search_v1.csv` | endpoints that fired. The rest were run and did not fire, which is evidence against activity, not a missing value |
| `n_toxcast_endpoints::prallethrin` | 824 | `data/toxcast_search_v1.csv` | assay endpoints the dashboard holds for this compound. Panels differ in size between compounds, so hit totals are not comparable across compounds |
| `n_toxcast_active_endpoints::prallethrin` | 226 | `data/toxcast_search_v1.csv` | endpoints that fired. The rest were run and did not fire, which is evidence against activity, not a missing value |
| `n_toxcast_endpoints::piperonyl_butoxide` | 1001 | `data/toxcast_search_v1.csv` | assay endpoints the dashboard holds for this compound. Panels differ in size between compounds, so hit totals are not comparable across compounds |
| `n_toxcast_active_endpoints::piperonyl_butoxide` | 142 | `data/toxcast_search_v1.csv` | endpoints that fired. The rest were run and did not fire, which is evidence against activity, not a missing value |
| `n_toxcast_endpoints_all_compounds` | 5100 | `data/toxcast_search_v1.csv` |  |
| `n_toxcast_compounds_active_at_human_pxr` | 5 | `data/toxcast_nr_cyp_v1.csv` | of the five. This is a measured record for every compound at one human receptor, in reporter assays run in a human cell line |
| `n_toxcast_human_pxr_active_records` | 18 | `data/toxcast_nr_cyp_v1.csv` |  |
| `n_toxcast_mouse_pxr_active_records` | 6 | `data/toxcast_nr_cyp_v1.csv` | kept apart: the dashboard's organism field names the cell, not the receptor construct, so these must not be read as human |
| `toxcast_human_pxr_ac50_range_micromolar::bifenthrin` | 2.31 to 10.7 | `data/toxcast_nr_cyp_v1.csv` | 3 active human PXR records. An AC50 here is a concentration in a well, not a dose in a person |
| `toxcast_human_pxr_ac50_range_micromolar::deltamethrin` | 0.166 to 6.83 | `data/toxcast_nr_cyp_v1.csv` | 4 active human PXR records. An AC50 here is a concentration in a well, not a dose in a person |
| `toxcast_human_pxr_ac50_range_micromolar::permethrin` | 7.62 to 20.2 | `data/toxcast_nr_cyp_v1.csv` | 4 active human PXR records. An AC50 here is a concentration in a well, not a dose in a person |
| `toxcast_human_pxr_ac50_range_micromolar::piperonyl_butoxide` | 2.21 to 16.9 | `data/toxcast_nr_cyp_v1.csv` | 4 active human PXR records. An AC50 here is a concentration in a well, not a dose in a person |
| `toxcast_human_pxr_ac50_range_micromolar::prallethrin` | 1.15 to 17.5 | `data/toxcast_nr_cyp_v1.csv` | 3 active human PXR records. An AC50 here is a concentration in a well, not a dose in a person |
| `n_toxcast_cyp3a4_active::bifenthrin` | 5 | `data/toxcast_nr_cyp_v1.csv` | of 6 CYP3A4 endpoints run. These panels read a change in how much enzyme the cell makes, so an active record is induction, not a measurement of the compound being a substrate of CYP3A4 |
| `toxcast_cyp3a4_ac50_range_micromolar::bifenthrin` | 3.99 to 53.9 | `data/toxcast_nr_cyp_v1.csv` |  |
| `n_toxcast_cyp3a4_active::deltamethrin` | 0 | `data/toxcast_nr_cyp_v1.csv` | of 2 CYP3A4 endpoints run. These panels read a change in how much enzyme the cell makes, so an active record is induction, not a measurement of the compound being a substrate of CYP3A4 |
| `n_toxcast_cyp3a4_active::permethrin` | 1 | `data/toxcast_nr_cyp_v1.csv` | of 6 CYP3A4 endpoints run. These panels read a change in how much enzyme the cell makes, so an active record is induction, not a measurement of the compound being a substrate of CYP3A4 |
| `toxcast_cyp3a4_ac50_range_micromolar::permethrin` | 22.6 to 22.6 | `data/toxcast_nr_cyp_v1.csv` |  |
| `n_toxcast_cyp3a4_active::piperonyl_butoxide` | 7 | `data/toxcast_nr_cyp_v1.csv` | of 7 CYP3A4 endpoints run. These panels read a change in how much enzyme the cell makes, so an active record is induction, not a measurement of the compound being a substrate of CYP3A4 |
| `toxcast_cyp3a4_ac50_range_micromolar::piperonyl_butoxide` | 0.111 to 6.74 | `data/toxcast_nr_cyp_v1.csv` |  |
| `n_toxcast_cyp3a4_active::prallethrin` | 3 | `data/toxcast_nr_cyp_v1.csv` | of 5 CYP3A4 endpoints run. These panels read a change in how much enzyme the cell makes, so an active record is induction, not a measurement of the compound being a substrate of CYP3A4 |
| `toxcast_cyp3a4_ac50_range_micromolar::prallethrin` | 4.67 to 15 | `data/toxcast_nr_cyp_v1.csv` |  |
| `n_clinpgx_compounds_with_a_record` | 1 | `data/clinpgx_chemical_search_v1.csv` | of the five compounds. bifenthrin, deltamethrin, piperonyl butoxide, prallethrin returned no entry. A chemical record means catalogued, not associated with an outcome |
| `n_clinpgx_cyp3a4_clinical_annotations` | 69 | `data/clinpgx_evidence_v1.csv` | clinical annotations ClinPGx holds for CYP3A4 (gene record PA130). One of them is kept in full as the evidence row: PA166209441, level 1A, for quetiapine. CPIC and ClinPGx are not independent sources: they share curators and primary literature |
| `n_pubchem_assay_records` | 9735 | `data/pubchem_assaysummary_v1.csv` | every assay record returned for the five compounds, before the ADME panel was selected from it |
| `n_aopwiki_aops` | 598 | `data/aopwiki_aops_v1.csv` | adverse outcome pathways retrieved |
| `n_aopwiki_stressors` | 884 | `data/aopwiki_stressors_v1.csv` | chemical stressors retrieved |
| `n_reactome_pathways_returned_all_24_genes` | 119 | `data/reactome_enrichment_geo_24_all_v1.csv` | pathways the over-representation run returned, significant or not. The FDR < 0.05 count is the line above, not this one |
| `n_reactome_pathways_returned_17_non_y_genes` | 101 | `data/reactome_enrichment_geo_17_nonY_v1.csv` | the same, with the 7 Y-linked genes removed |
| `n_reactome_pathways_mapped_to_top_level` | 174 | `data/reactome_pathway_hierarchy_v1.csv` | pathways with a top-level parent on record. Method 3 counts the top-level pathways, not these |
| `n_incb_substances_read` | 373 | `experiment/chembl_log_v1.md` | substances read from the two INCB lists. The link file carries 354 of them, which is the shortfall its own self-check reports |
| `n_incb_substances_with_a_chembl_metabolism_record` | 3 | `data/chembl_incb_metabolism_link_v1.csv` | the failed match that sent the drug panel to WHO ATC class N. State it with its denominator, never as a bare percentage |
| `string_interaction_score_threshold` | 0.700 | `experiment/query_string_kegg_v1.py` | required_score=700 on the STRING API, which is 0.700 on the scale STRING prints. The physical-subnetwork request used 0.400 |

## Database coverage of the differentially expressed genes

| database | genes with at least one record | of |
|---|---|---|
| PubChem BioAssay (compound level) | 0 | 24 |
| CPIC (compound level) | 0 | 24 |
| ClinicalTrials.gov (compound level) | 0 | 24 |
| ClinPGx (compound level) | 0 | 24 |
| GEO (GSE251778) | 24 | 24 |
| CTD | 15 | 24 |
| STRING | 12 | 24 |
| KEGG | 14 | 24 |
| Open Targets | 24 | 24 |
| GWAS Catalog | 21 | 24 |
| UniProt | 24 | 24 |
| Europe PMC | 24 | 24 |
| AOP-Wiki | 0 | 24 |
| Reactome | 12 | 24 |

Source: `data/gene_evidence_db_coverage_v3.csv`.

## Measured steps of the proposed mechanism

### PXR (NR1I2) activation, every record

| compound | assay species | measure | value (uM) |
|---|---|---|---|
| Deltamethrin | human | Potency | 11.2 |
| Deltamethrin | rat | Potency | 25.1 |
| Permethrin | human | AC50 | 30 |
| Permethrin | human | Potency | 7.94 |
| Permethrin | human | Potency | 39.8 |
| Permethrin | human | Potency | 44.7 |
| Permethrin | human | Potency | 50.1 |
| Permethrin | rat | Potency | 20 |
| Permethrin | rat | Potency | 39.8 |
| Permethrin | rat | Potency | 44.7 |
| Permethrin | rat | Potency | 44.7 |
| Piperonyl butoxide | human | Potency | 6.31 |
| Piperonyl butoxide | human | Potency | 44.7 |
| Piperonyl butoxide | rat | Potency | 44.7 |

Source: `data/chembl_pyrethroid_activities_v1.csv`.

### Activity on cytochrome P450, every record

| compound | enzyme | measure | value (uM) |
|---|---|---|---|
| Piperonyl butoxide | CYP3A4 | IC50 | 3 |
| Piperonyl butoxide | CYP3A4 | IC50 | 3 |
| Piperonyl butoxide | CYP3A4 | Potency | 0.501 |
| Piperonyl butoxide | CYP3A4 | Potency | 0.501 |

Source: `data/chembl_pyrethroid_activities_v1.csv`.

The two tables above hold `n_pxr_and_cyp3a4_measurement_records` = **18** records in total, which is every record Figure 5 draws.

### PubChem BioAssay records, split by what the assay measured

A record is **Active** against the question its own assay asked. An antagonist or inhibition assay scores Active when the compound **inhibited** the enzyme; a hepatocyte gene-expression assay scores Active when the compound changed how much enzyme the cell **made**. These are different claims and may not be added together. Pooling them is the mistake recorded as row 21 of `experiment/attempt_log.md`.

| compound | enzyme | what the assay measured | Active | Inactive | lowest active (uM) | highest active (uM) | readouts |
|---|---|---|---|---|---|---|---|
| bifenthrin | ABCB1 | enzyme induction gene expression | 2 | 2 | 28.3 | 29.9 | AC50 |
| bifenthrin | CYP1A2 | enzyme induction gene expression | 2 | 1 | 32.2 | 76.3 | AC50 |
| bifenthrin | CYP1A2 | enzyme or receptor inhibition | 1 | 3 | 56.4 | 56.4 | AC50 |
| bifenthrin | CYP2B6 | enzyme induction gene expression | 4 | 0 | 3.39 | 12.6 | AC50 |
| bifenthrin | CYP2C9 | enzyme induction gene expression | 0 | 3 | NA | NA | NA |
| bifenthrin | CYP2C9 | enzyme or receptor inhibition | 6 | 0 | 6.62 | 19.6 | AC50; Potency |
| bifenthrin | CYP2D6 | enzyme or receptor inhibition | 2 | 2 | 23.7 | 23.8 | AC50 |
| bifenthrin | CYP2E1 | enzyme induction gene expression | 1 | 0 | 48.2 | 48.2 | AC50 |
| bifenthrin | CYP3A4 | enzyme induction gene expression | 4 | 0 | 3.44 | 11.3 | AC50 |
| bifenthrin | CYP3A4 | enzyme or receptor inhibition | 1 | 2 | 56.9 | 56.9 | AC50 |
| bifenthrin | CYP3A5 | enzyme induction gene expression | 0 | 1 | NA | NA | NA |
| bifenthrin | NR1I2 | receptor agonism | 6 | 2 | 2 | 26.7 | AC50; Potency |
| bifenthrin | NR1I3 | enzyme or receptor inhibition | 0 | 2 | NA | NA | NA |
| bifenthrin | NR1I3 | receptor agonism | 1 | 3 | 11.4 | 11.4 | AC50 |
| deltamethrin | CYP1A2 | enzyme or receptor inhibition | 1 | 5 | 33.6 | 33.6 | AC50 |
| deltamethrin | CYP2C9 | enzyme or receptor inhibition | 6 | 0 | 1.86 | 4.22 | AC50; Potency |
| deltamethrin | CYP2D6 | enzyme activity inhibition | 1 | 0 | 2.27 | 2.27 | AC50 |
| deltamethrin | CYP2D6 | enzyme or receptor inhibition | 2 | 4 | 0.000147 | 59.4 | AC50 |
| deltamethrin | CYP3A4 | enzyme or receptor inhibition | 0 | 4 | NA | NA | NA |
| deltamethrin | NR1I2 | receptor agonism | 7 | 0 | 0.166 | 11.2 | AC50; Potency |
| deltamethrin | NR1I2 | receptor binding | 0 | 0 | NA | NA | NA |
| deltamethrin | NR1I3 | enzyme or receptor inhibition | 0 | 2 | NA | NA | NA |
| deltamethrin | NR1I3 | receptor agonism | 2 | 2 | 0.584 | 39.3 | AC50 |
| permethrin | ABCB1 | enzyme induction gene expression | 0 | 3 | NA | NA | NA |
| permethrin | ABCB1 | transporter cell viability | 0 | 2 | NA | NA | NA |
| permethrin | CYP1A2 | enzyme induction gene expression | 2 | 2 | 9.51 | 11 | AC50 |
| permethrin | CYP1A2 | enzyme or receptor inhibition | 2 | 0 | 31.4 | 33.5 | AC50 |
| permethrin | CYP2B6 | enzyme induction gene expression | 4 | 0 | 0.083 | 12 | AC50 |
| permethrin | CYP2C9 | enzyme induction gene expression | 0 | 4 | NA | NA | NA |
| permethrin | CYP2C9 | enzyme or receptor inhibition | 6 | 0 | 8.78 | 15.8 | AC50; Potency |
| permethrin | CYP2D6 | enzyme or receptor inhibition | 2 | 0 | 29.5 | 30.3 | AC50 |
| permethrin | CYP2E1 | enzyme induction gene expression | 1 | 0 | 26.2 | 26.2 | AC50 |
| permethrin | CYP3A4 | enzyme induction gene expression | 1 | 3 | 22.6 | 22.6 | AC50 |
| permethrin | CYP3A4 | enzyme induction via pxr | 0 | 1 | NA | NA | NA |
| permethrin | CYP3A4 | enzyme or receptor inhibition | 0 | 4 | NA | NA | NA |
| permethrin | CYP3A5 | enzyme induction gene expression | 0 | 1 | NA | NA | NA |
| permethrin | NR1I2 | receptor agonism | 7 | 1 | 1.73 | 24.2 | AC50; Potency |
| permethrin | NR1I2 | receptor binding | 0 | 0 | NA | NA | NA |
| permethrin | NR1I3 | enzyme or receptor inhibition | 0 | 1 | NA | NA | NA |
| permethrin | NR1I3 | receptor agonism | 2 | 2 | 4.9 | 5.73 | AC50 |
| piperonyl butoxide | ABCB1 | enzyme induction gene expression | 1 | 1 | 4.01 | 4.01 | AC50 |
| piperonyl butoxide | CYP1A2 | enzyme activity inhibition | 1 | 0 | 1.53 | 1.53 | AC50 |
| piperonyl butoxide | CYP1A2 | enzyme induction gene expression | 4 | 0 | 0.858 | 16.5 | AC50 |
| piperonyl butoxide | CYP1A2 | enzyme or receptor inhibition | 6 | 0 | 0.321 | 0.915 | AC50; Potency |
| piperonyl butoxide | CYP2B6 | enzyme activity inhibition | 1 | 0 | 10 | 10 | AC50 |
| piperonyl butoxide | CYP2B6 | enzyme induction gene expression | 4 | 0 | 0.83 | 2.28 | AC50 |
| piperonyl butoxide | CYP2C9 | enzyme activity inhibition | 1 | 0 | 4.31 | 4.31 | AC50 |
| piperonyl butoxide | CYP2C9 | enzyme induction gene expression | 1 | 1 | 3.39 | 3.39 | AC50 |
| piperonyl butoxide | CYP2C9 | enzyme or receptor inhibition | 8 | 0 | 0.123 | 0.682 | AC50; Potency |
| piperonyl butoxide | CYP2D6 | enzyme activity inhibition | 1 | 0 | 3.87 | 3.87 | AC50 |
| piperonyl butoxide | CYP2D6 | enzyme or receptor inhibition | 8 | 0 | 0.64 | 9.43 | AC50; Potency |
| piperonyl butoxide | CYP2E1 | enzyme induction gene expression | 1 | 0 | 14 | 14 | AC50 |
| piperonyl butoxide | CYP3A4 | enzyme activation | 0 | 1 | NA | NA | NA |
| piperonyl butoxide | CYP3A4 | enzyme activity inhibition | 1 | 0 | 0.85 | 0.85 | AC50 |
| piperonyl butoxide | CYP3A4 | enzyme induction gene expression | 4 | 0 | 2.09 | 3.66 | AC50 |
| piperonyl butoxide | CYP3A4 | enzyme induction via pxr | 0 | 1 | NA | NA | NA |
| piperonyl butoxide | CYP3A4 | enzyme inhibition or substrate turnover | 1 | 0 | 0.501 | 0.501 | Potency |
| piperonyl butoxide | CYP3A4 | enzyme or receptor inhibition | 7 | 0 | 0.0453 | 3 | AC50; IC50; Potency |
| piperonyl butoxide | CYP3A4 | unclassified | 1 | 0 | 3 | 3 | IC50 |
| piperonyl butoxide | CYP3A5 | enzyme induction gene expression | 0 | 1 | NA | NA | NA |
| piperonyl butoxide | NR1I2 | receptor agonism | 7 | 1 | 2.21 | 44.7 | AC50; Potency |
| piperonyl butoxide | NR1I3 | enzyme or receptor inhibition | 0 | 1 | NA | NA | NA |
| piperonyl butoxide | NR1I3 | receptor agonism | 3 | 1 | 8.08 | 19 | AC50 |
| prallethrin | ABCB1 | enzyme induction gene expression | 0 | 4 | NA | NA | NA |
| prallethrin | CYP1A2 | enzyme induction gene expression | 2 | 2 | 20 | 20 | AC50 |
| prallethrin | CYP1A2 | enzyme or receptor inhibition | 3 | 0 | 24.3 | 25 | AC50; Potency |
| prallethrin | CYP2B6 | enzyme induction gene expression | 4 | 0 | 1.08 | 12.1 | AC50 |
| prallethrin | CYP2C9 | enzyme activity inhibition | 1 | 0 | 7.23 | 7.23 | AC50 |
| prallethrin | CYP2C9 | enzyme induction gene expression | 0 | 3 | NA | NA | NA |
| prallethrin | CYP2C9 | enzyme or receptor inhibition | 3 | 0 | 12.5 | 12.6 | AC50; Potency |
| prallethrin | CYP2D6 | enzyme or receptor inhibition | 3 | 0 | 39.7 | 48.3 | AC50; Potency |
| prallethrin | CYP2E1 | enzyme induction gene expression | 1 | 0 | 73.3 | 73.3 | AC50 |
| prallethrin | CYP3A4 | enzyme induction gene expression | 3 | 1 | 2.84 | 14.1 | AC50 |
| prallethrin | CYP3A4 | enzyme or receptor inhibition | 3 | 0 | 7.6 | 8.88 | AC50; Potency |
| prallethrin | CYP3A5 | enzyme induction gene expression | 0 | 1 | NA | NA | NA |
| prallethrin | NR1I2 | receptor agonism | 6 | 0 | 0.32 | 15.5 | AC50; Potency |
| prallethrin | NR1I3 | enzyme or receptor inhibition | 0 | 1 | NA | NA | NA |
| prallethrin | NR1I3 | receptor agonism | 2 | 1 | 4.27 | 57.1 | AC50 |

Source: `data/pubchem_role_summary_v1.csv`, written by `experiment/classify_assay_roles_v1.py` from `data/pubchem_cyp_assays_v1.csv`. An **Inactive** row on an inhibition assay means the compound did **not inhibit** that enzyme. It does not mean the enzyme does not act on the compound: a substrate is expected to be Inactive on an inhibition screen. The two value columns bracket the Active records of that one endpoint and are not a single quantity, because the readouts behind them (Potency, AC50, IC50) differ.

**No assay in this project tests substrate status.** The only screen whose title mentions substrates reports one activity outcome and cannot be split into inhibition and substrate turnover. ChEMBL's curated metabolism tables hold no record for any of the five compounds. Whether a pyrethroid is cleared by CYP3A4 is therefore supported by **indexed literature only** and must be written as such.

## Literature behind the substrate leg of the combination

Substrate status is not measured anywhere in this project, so this leg rests on published work. These papers were read, not counted. **Do not write how many articles a search returns as if it were the strength of the claim** - that is a measure of how much has been published (SKILL.md section 5.1.1). Cite these by author, year, journal and PMID or DOI.

**Hedges L et al., 2019, Xenobiotica. PMID 29779438, DOI 10.1080/00498254.2018.1474283**

- Measured: Metabolism of deltamethrin and cis- and trans-permethrin by individually expressed human CYP and carboxylesterase enzymes, reported as apparent intrinsic clearance per enzyme.
- Supports: Human CYP3A4 is one of the enzymes that metabolises permethrin and deltamethrin, so the pyrethroid is on the substrate side of this enzyme.
- Caveat that must travel with it: CYP3A4 is a minor contributor in this paper. The highest intrinsic clearance was CYP2C19, and CYP2B6 and CYP2C19 carried most of the metabolism. A shared route through CYP3A4 is therefore not the main clearance route for permethrin.

**Lavado R et al., 2014, Toxicology Letters. PMID 24548679, DOI 10.1016/j.toxlet.2014.02.005**

- Measured: Biotransformation of the four permethrin enantiomers in human liver microsomes and with recombinant CYP3A4 and CYP2C19, with ketoconazole used as a CYP inhibitor.
- Supports: Recombinant human CYP3A4 catalyses permethrin biotransformation, and inhibiting CYP slows it - the step the synergist mechanism depends on.
- Caveat that must travel with it: The metabolites measured are oestrogenic, and the paper notes that ester cleavage detoxifies the acute neurological effect. Slower metabolism is therefore not a simple increase in one kind of harm.

**Scollon EJ et al., 2009, Drug Metabolism and Disposition. PMID 18948380, DOI 10.1124/dmd.108.022343**

- Measured: Intrinsic clearance of seven pyrethroids including bifenthrin and cis- and trans-permethrin in rat and human hepatic microsomes, separating oxidative from hydrolytic metabolism.
- Supports: Permethrin and bifenthrin are cleared oxidatively - that is, by CYP enzymes - in human hepatic microsomes.
- Caveat that must travel with it: Microsomes do not say which isoform. The paper also reports clearance 5 to 15 times faster in rat than in human for most pyrethroids, so rodent data must not be read as human.

**Yang D et al., 2009, Toxicology and Applied Pharmacology. PMID 19249324, DOI 10.1016/j.taap.2009.02.012**

- Measured: Hydrolysis of 11 pyrethroids in pooled human liver microsomes and CYP3A4 expression in primary human hepatocytes and three cell lines, with evidence for PXR involvement.
- Supports: Counter-evidence to the synergist argument, and it applies to both sides of this pair: all pyrethroids except tetramethrin significantly induced CYP3A4 in primary human hepatocytes, so permethrin induces the enzyme as well as piperonyl butoxide does. The paper also reports the size of the induction to be inversely correlated with the compound's hydrolysis rate and positively correlated with PXR activation, which is the mechanism this project's PXR records describe.
- Caveat that must travel with it: Induction and inhibition act in opposite directions on the same enzyme. This paper is evidence that the pyrethroid itself induces, so the net direction in a mixture cannot be read off either record alone.

**Hedges L et al., 2019, Xenobiotica. PMID 29537356, DOI 10.1080/00498254.2018.1451011**

- Measured: Metabolism of deltamethrin and cis- and trans-permethrin in liver microsomes, liver cytosol and plasma from rats of three ages and from adult humans, separating cytochrome P450 from carboxylesterase contributions.
- Supports: The strongest limitation on this combination. In human liver, deltamethrin and trans-permethrin are metabolised mainly by CES enzymes, and only cis-permethrin is metabolised by both CYP and CES. Inhibiting CYP3A4 therefore leaves a clearance route open, so the synergist effect on a shared CYP route may be limited in humans.
- Caveat that must travel with it: The route depends on the isomer, and this project's CTD and PubChem extracts do not distinguish cis- from trans-permethrin, so none of the measured records here can be assigned to one isomer. The paper also reports that human plasma CES does not metabolise these compounds although rat plasma does, and that clearance rises with age in rats; it adds that pyrethroid neurotoxicity is caused by the parent compound, which is the clearest published link between slower clearance and more neurotoxicity, but that conclusion is drawn about juvenile versus adult rats and not about a human mixture.

Source: `data/substrate_literature_v1.csv`; the queries that found them and the self-checks are in `experiment/substrate_literature_log_v1.md`. One of the four is counter-evidence and must be cited beside the other three.


## Nervous-system drugs that share a metabolising enzyme

| drug (ATC class N03/N05/N06/N07) | metabolising enzymes on record | shares one with this report's enzymes |
|---|---|---|
| Alprazolam | CYP3A4 | yes |
| Chlorpromazine | CYP1A2, CYP2D6 | yes |
| Dextromethorphan | CYP2D6, CYP3A4 | yes |
| Ethosuximide | CYP2E1, CYP3A | no |
| Haloperidol | CYP2D6, CYP3A4 | yes |
| Methadone | Cytochrome P450s | no - the record names no specific enzyme |
| Modafinil | CYP3A4 | yes |
| Nicotine | CYP2A13, CYP2A6, Cytochrome P450s | no |
| Olanzapine | CYP1A2, CYP2D6 | yes |
| Thioridazine | CYP1A2, CYP2D6, CYP3A4 | yes |
| Valproic Acid | CYP2A6, CYP2B6, CYP2C9 | yes |
| Vortioxetine | CYP2A6, CYP2C9, CYP2D6, CYP3A4/CYP3A5 | yes |


**"Cytochrome P450s" is a label, not an enzyme.** ChEMBL uses it where the curated record does not name the isoform, so a row carrying only that label names no enzyme at all and cannot be counted as a shared route. Methadone is such a row. Do not write that every drug in this table shares an enzyme with the panel: 9 of 12 do.

Source: `data/chembl_cns_drug_cyp_v1.csv` (WHO ATC classification as ChEMBL records it).
| `n_psychotropic_drugs_sharing_cyp` | 9 | `data/chembl_cns_drug_cyp_v1.csv` | of the nervous-system drugs in the table, how many have at least one of this report's enzymes named on their record. The rest are in the table because they are ATC class N drugs with a curated metabolism record, not because they share a route |

## Strongest psychiatric and neurological gene-disease associations

This is the table section 6 is built from: the ten highest Open Targets overall association scores among the differentially expressed genes, with the GWAS Catalog column saying whether the catalogue also holds a genome-wide significant (p <= 1e-8) psychiatric or neurological association for that gene. The score is Open Targets' own aggregate of its evidence types; it is not an effect size and not a probability. **This table and Figure 13 are two different cuts of the same extract and will not hold the same diseases.** The figure draws the fourteen disease names that occur most often across the gene set, so a rare disease with a very high score is not among its rows; this table takes the highest scores wherever they fall. Say that the table gives the strongest associations and the figure gives the most frequent diseases, rather than treating a disease in one and not the other as a discrepancy.

| gene | disease | Open Targets overall score | GWAS Catalog genome-wide significant | one PubMed ID |
|---|---|---|---|---|
| NR4A2 | intellectual developmental disorder with language impairment and early-onset DOPA-responsive dystonia-parkinsonism | 0.758 | yes | 35396580 |
| SLC12A5 | malignant migrating partial seizures of infancy | 0.704 | yes | 30718901 |
| SEMA6B | epilepsy, progressive myoclonic, 11 | 0.691 | no record | NA |
| SLC12A5 | idiopathic generalized epilepsy | 0.603 | yes | 30718901 |
| ZFY | neurodegenerative disease | 0.516 | no record | NA |
| FOSL1 | neurodegenerative disease | 0.516 | no record | NA |
| SLC12A5 | developmental and epileptic encephalopathy, 34 | 0.474 | yes | 30718901 |
| NR4A2 | neurodevelopmental disorder | 0.457 | yes | 35396580 |
| NR4A2 | Parkinson disease | 0.447 | yes | 35396580 |
| NR4A2 | complex neurodevelopmental disorder | 0.444 | yes | 35396580 |

Source: `data/opentargets_psychiatric_v1.csv`, `data/gwas_psychiatric_associations_v1.csv`.
| `n_genes_carrying_the_ten_strongest_associations` | 5 | `data/opentargets_psychiatric_v1.csv` | the ten strongest associations sit on this many genes, which is the clustering section 6 describes |
| `n_psychiatric_genes_with_a_genomewide_significant_gwas_hit` | 10 | `data/gwas_psychiatric_associations_v1.csv` | of the differentially expressed genes, how many the GWAS Catalog also links to a psychiatric or neurological trait at p <= 1e-8 |

## Interindividual variability of the clearance route

| protein | annotated variants | with clinical significance | with a reported frequency |
|---|---|---|---|
| CYP3A4 | 528 | 34 | 305 |
| CYP3A5 | 548 | 48 | 266 |
| CYP2B6 | 811 | 98 | 354 |
| CYP2C9 | 786 | 57 | 402 |
| CYP2C19 | 859 | 69 | 389 |
| CYP2D6 | 1,410 | 199 | 440 |
| CYP1A2 | 638 | 47 | 369 |
| CES1 | 323 | 25 | 84 |
| CES2 | 645 | 64 | 340 |
| ABCB1 | 2,238 | 242 | 733 |
| NR1I2 | 678 | 70 | 299 |

Source: `data/uniprot_variants_v1.csv`, `data/uniprot_variant_frequencies_v1.csv`.

CPIC allele-frequency rows available: 2,876 (`data/cpic_allele_frequency_v1.csv`).

### Share of catalogued alleles that are not *1, by population group

One minus the catalogued frequency of the reference allele *1. These are **allele** frequencies. Allele function was not joined, so no number here says what fraction of a population metabolises a drug slowly, and a non-*1 allele is not by itself a reduced-function allele. This is the table behind Figure 15.

| population group | CYP2C19 | CYP2D6 | CYP3A5 | CYP2C9 | CYP2B6 |
|---|---|---|---|---|---|
| African American/Afro-Caribbean | 0.453 | 0.789 | 0.547 | 0.129 | 0.587 |
| Sub-Saharan African | 0.448 | 0.843 | 0.521 | 0.274 | 0.685 |
| European | 0.375 | 0.715 | 0.926 | 0.207 | 0.509 |
| Near Eastern | 0.328 | 0.751 | 0.878 | 0.218 | 0.524 |
| Central/South Asian | 0.456 | 0.707 | 0.673 | 0.228 | 0.392 |
| East Asian | 0.404 | 0.746 | 0.746 | 0.085 | 0.360 |
| Latino | 0.283 | 0.635 | 0.827 | 0.138 | 0.503 |
| American | 0.208 | 0.484 | NA | 0.088 | NA |
| Oceanian | 0.813 | 0.383 | NA | 0.045 | 0.660 |

Source: `data/cpic_allele_frequency_v1.csv`. NA means CPIC holds no *1 frequency for that pair; CYP3A4 is absent from this table because CPIC holds no allele frequencies for it at all.
| `n_cpic_population_cells_with_a_frequency` | 42 | `data/cpic_allele_frequency_v1.csv` | of 45 enzyme-by-population cells, how many CPIC holds a *1 frequency for |

## Candidate combinations

Pairs evaluated: 58. Pairs supported by three or more independent evidence axes: 10.

| A | B | type | axes | shared CYP | shared genes, human Entrez join | shared genes, symbol join over the 45-gene panel, all species |
|---|---|---|---|---|---|---|
| bifenthrin | piperonyl butoxide | pyrethroid_synergist | 5/5 | ABCB1; CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 0 | 2 |
| prallethrin | piperonyl butoxide | pyrethroid_synergist | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 0 | 1 |
| permethrin | piperonyl butoxide | pyrethroid_synergist | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 2 | 7 |
| deltamethrin | piperonyl butoxide | pyrethroid_synergist | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP3A4 | 1 | 5 |
| bifenthrin | prallethrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 4 | 1 |
| permethrin | prallethrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 5 | 1 |
| deltamethrin | prallethrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP3A4 | 3 | 1 |
| permethrin | bifenthrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 17 | 4 |
| deltamethrin | bifenthrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 7 | 3 |
| permethrin | deltamethrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 22 | 14 |

Source: `data/combination_candidates_v1.csv` and `data/pair_shared_nodes_v1.csv`. The axis count says how many independent kinds of evidence exist, not how large the effect is.

**The two gene columns are not the same measurement and the smaller one is the human one.** The human column is the intersection of the two compounds' human CTD node sets, joined on Entrez GeneID (`data/pair_shared_nodes_v1.csv`, `shared_genes`); it is the number method 1 uses. The other column comes from `build_ctd_pair_shared_genes_v3.py`, which joins on gene **symbol** with no species filter and then keeps only the 45 genes this project studies. A symbol join pools species, which is the join this project's own rule forbids, so it is never put in a column called human. Say which join it is **once**, in that column's heading or in the table's caption, and leave the cells holding the number alone: a qualifier repeated down ten rows costs the column the width its words need, and the compound names in the first column are then broken across lines (attempt_log.md row 115).

### All ten pairs, shared genes on the human Entrez join

| A | B | shared human genes | the genes | resting on one PMID | symbol-join panel count, for contrast |
|---|---|---|---|---|---|
| deltamethrin | permethrin | 22 | ABCG2; AK1; ALDH1A1; ALDH1A2; AR; BCL2; CA3; CES1; CYP1A1; CYP2A6; CYP2B6; CYP2C19; CYP3A4; DDIT3; MAPK1; MAPK3; NANOG; NR1H4; NR1I2; PPARG; SLC6A3; TNFSF11 | 5 | 14 |
| bifenthrin | permethrin | 17 | ALPL; CAT; CES2; CPT1A; CYP3A4; ERBB2; ESR1; ESR2; FGFR2; MAPK1; MAPK3; NR1H4; NR1I2; NR3C2; PGR; PPARG; TFF1 | 2 | 4 |
| bifenthrin | deltamethrin | 7 | CYP3A4; MAPK1; MAPK3; NR1H4; NR1I2; PPARG; TNF | 1 | 3 |
| permethrin | prallethrin | 5 | AR; ESR1; ESR2; NR1I2; PPARG | 1 | 1 |
| bifenthrin | prallethrin | 4 | ESR1; ESR2; NR1I2; PPARG | 1 | 1 |
| deltamethrin | prallethrin | 3 | AR; NR1I2; PPARG | 0 | 1 |
| permethrin | piperonyl butoxide | 2 | CYP1A1; CYP1A2 | 1 | 7 |
| deltamethrin | piperonyl butoxide | 1 | CYP1A1 | 0 | 5 |
| bifenthrin | piperonyl butoxide | 0 | NA | 0 | 2 |
| piperonyl butoxide | prallethrin | 0 | NA | 0 | 1 |

There are **4** pyrethroid-synergist pairs, not five. On the human join the largest of them is permethrin + piperonyl butoxide with **2**, and that is still fewer than every pyrethroid-pyrethroid pair, the smallest of which has 3. The two joins do not even agree on order outside the synergist pairs: bifenthrin + permethrin has 17 genes on the human join and 4 on the symbol-joined panel count, because the panel keeps only the 45 genes this project studies.

For the proposed pair the human Entrez answer is **2** (CYP1A1; CYP1A2), of which 1 rests on a single PMID. The symbol-join panel count for the same pair is 7. A sentence that says seven shared human genes is wrong.

## The same question under three methods

Ten chemical pairs, one question - which pair is most likely to interact - answered three ways. Every rank column is NA: all three methods reach their nodes through CTD, so no ordering can be separated from CTD's coverage. The numbers below are positions, never ranks.

| A | B | shared genes | position | Jaccard | position | shared pathways (top level) | before collapsing | position |
|---|---|---|---|---|---|---|---|---|
| deltamethrin | permethrin | 22 | 1 | 0.05176 | 3 | 12 | 42 | 1 |
| bifenthrin | permethrin | 17 | 2 | 0.04057 | 5 | 5 | 21 | 2 |
| bifenthrin | deltamethrin | 7 | 3 | 0.06604 | 2 | 5 | 21 | 2 |
| permethrin | prallethrin | 5 | 4 | 0.01295 | 7 | 1 | 4 | 4 |
| bifenthrin | prallethrin | 4 | 5 | 0.07547 | 1 | 1 | 4 | 4 |
| deltamethrin | prallethrin | 3 | 6 | 0.04615 | 4 | 1 | 4 | 4 |
| permethrin | piperonyl butoxide | 2 | 7 | 0.00506 | 8 | 1 | 17 | 4 |
| deltamethrin | piperonyl butoxide | 1 | 8 | 0.0137 | 6 | 1 | 15 | 4 |
| bifenthrin | piperonyl butoxide | 0 | 9 | 0.0 | 9 | 1 | 11 | 4 |
| piperonyl butoxide | prallethrin | 0 | 9 | 0.0 | 9 | 0 | 0 | 10 |

| fact | value | source file | note |
|---|---|---|---|
| `max_position_change_across_methods` | 5 | `data/method_comparison_v1.csv` | the largest number of places a pair moves between the three methods; this is the evidence that the answer is method-dependent |
| `n_pairs_in_top_three_positions_under_all_methods` | 2 | `data/method_comparison_v1.csv` | pairs: deltamethrin + permethrin; bifenthrin + deltamethrin |

Source: `data/method_comparison_v1.csv`, written by `experiment/build_shared_nodes_v1.py`; the limitations of each method are in `experiment/method_notes_v1.md`. The 'before collapsing' column is what method 3 would have counted if nested Reactome pathways had each been counted as a separate shared pathway; it is shown so the correction is visible, and must not be reported as a result.


## Docking: two enzymes, the same procedure

**These are predicted values, not measured ones.** Everywhere else in this file a number is something somebody recorded from an experiment. These come out of a scoring function run against a rigid receptor, and the verb for them is *predicted*. A score from one enzyme may not be compared with a score from the other: different structures, different boxes, and AutoDock Vina's score is not calibrated across targets.

**Copy these digits.** Every docking value below is printed to two decimal places, which is the form the report uses. Do not re-round them, do not drop a trailing zero and do not take a value from `data/docking_summary_v1.csv` instead: the csv carries more decimals, and a number rounded a second time is a number that is not in this file, which is what the number check reports (attempt_log.md row 98).

### Re-docking check, by enzyme

| enzyme | PDB | seed | top pose RMSD (A) | closest pose RMSD (A) | rank of closest | top pose under 2 A |
|---|---|---|---|---|---|---|
| CYP3A4 | 3NXU | 1 | 5.81 | 1.77 | 8 | no |
| CYP3A4 | 3NXU | 2 | 5.79 | 1.78 | 5 | no |
| CYP3A4 | 3NXU | 3 | 5.79 | 1.05 | 8 | no |
| CYP2C19 | 4GQS | 1 | 0.69 | 0.69 | 1 | yes |
| CYP2C19 | 4GQS | 2 | 0.69 | 0.69 | 1 | yes |
| CYP2C19 | 4GQS | 3 | 0.69 | 0.69 | 1 | yes |

| fact | value | source file | note |
|---|---|---|---|
| `redock_top_pose_rmsd_max_a_2dp::CYP3A4` | 5.81 | `data/docking_redock_validation_v1.csv` | the worst run, to two decimals - the form the report uses |
| `redock_top_pose_rmsd_min_a_2dp::CYP3A4` | 5.79 | `data/docking_redock_validation_v1.csv` | the best run, to two decimals - the form the report uses |
| `redock_top_pose_rmsd_min_a::CYP3A4` | 5.79 | `data/docking_redock_validation_v1.csv` | best of the three runs |
| `redock_top_pose_rmsd_max_a::CYP3A4` | 5.81 | `data/docking_redock_validation_v1.csv` | worst of the three runs |
| `redock_runs_under_2a::CYP3A4` | 0 of 3 | `data/docking_redock_validation_v1.csv` | runs whose top-scored pose lands within 2 A of the crystal pose. Where this is 0 the scores at that enzyme are not interpreted at all, neither as a ranking nor as a screen |
| `redock_top_pose_rmsd_max_a_2dp::CYP2C19` | 0.69 | `data/docking_redock_validation_v1.csv` | the worst run, to two decimals - the form the report uses |
| `redock_top_pose_rmsd_min_a_2dp::CYP2C19` | 0.69 | `data/docking_redock_validation_v1.csv` | the best run, to two decimals - the form the report uses |
| `redock_top_pose_rmsd_min_a::CYP2C19` | 0.69 | `data/docking_redock_validation_v1.csv` | best of the three runs |
| `redock_top_pose_rmsd_max_a::CYP2C19` | 0.69 | `data/docking_redock_validation_v1.csv` | worst of the three runs |
| `redock_runs_under_2a::CYP2C19` | 3 of 3 | `data/docking_redock_validation_v1.csv` | runs whose top-scored pose lands within 2 A of the crystal pose. Where this is 0 the scores at that enzyme are not interpreted at all, neither as a ranking nor as a screen |

### Mean score per ligand, inside each enzyme

| enzyme | ligand | role | mean score (kcal/mol) | SD over 3 runs | spread |
|---|---|---|---|---|---|
| CYP3A4 | permethrin | study compound | -9.08 | 0.39 | 0.94 |
| CYP3A4 | deltamethrin | study compound | -9.03 | 0.03 | 0.08 |
| CYP3A4 | bifenthrin | study compound | -10.12 | 0.08 | 0.17 |
| CYP3A4 | piperonyl butoxide | study compound | -7.03 | 0.07 | 0.18 |
| CYP3A4 | prallethrin | study compound | -8.19 | 0.01 | 0.02 |
| CYP3A4 | ketoconazole | positive control | -10.45 | 0.05 | 0.13 |
| CYP3A4 | ticlopidine | positive control | -7.93 | 0.01 | 0.02 |
| CYP3A4 | D-glucose | negative control | -5.28 | 0.00 | 0.01 |
| CYP2C19 | permethrin | study compound | -10.12 | 0.01 | 0.03 |
| CYP2C19 | deltamethrin | study compound | -9.84 | 0.03 | 0.07 |
| CYP2C19 | bifenthrin | study compound | -10.32 | 0.01 | 0.02 |
| CYP2C19 | piperonyl butoxide | study compound | -6.93 | 0.04 | 0.11 |
| CYP2C19 | prallethrin | study compound | -8.67 | 0.01 | 0.03 |
| CYP2C19 | ketoconazole | positive control | -10.16 | 0.01 | 0.03 |
| CYP2C19 | ticlopidine | positive control | -7.85 | 0.01 | 0.03 |
| CYP2C19 | D-glucose | negative control | -5.31 | 0.15 | 0.33 |

| fact | value | source file | note |
|---|---|---|---|
| `docking_score_vs_heavy_atoms_r::CYP3A4` | -0.89 | `data/docking_summary_v1.csv, data/docking_inputs_v1.csv` | Pearson correlation between the mean score and the number of heavy atoms. A value near -1 means the score is largely molecular size, so a better score is not a prediction of stronger inhibition |
| `docking_place_of_positive_control::CYP3A4` | 1 of 8 | `data/docking_summary_v1.csv` | where the compound with measured inhibition of this enzyme lands among the eight ligands scored against it |
| `docking_score_vs_heavy_atoms_r::CYP2C19` | -0.84 | `data/docking_summary_v1.csv, data/docking_inputs_v1.csv` | Pearson correlation between the mean score and the number of heavy atoms. A value near -1 means the score is largely molecular size, so a better score is not a prediction of stronger inhibition |
| `docking_place_of_positive_control::CYP2C19` | 6 of 8 | `data/docking_summary_v1.csv` | where the compound with measured inhibition of this enzyme lands among the eight ligands scored against it |
| `docking_largest_spread_between_runs_kcal` | 0.94 | `data/docking_summary_v1.csv` | the widest gap between the three runs of one ligand in one enzyme. This measures the stochastic search, not an experimental error |
| `docking_control::ketoconazole` | positive control for CYP3A4 | `data/docking_inputs_v1.csv` | most potent inhibitor of midazolam alpha-hydroxylation in human liver microsomes, IC50 0.12 uM (PMID 10563513) |
| `docking_control::ticlopidine` | positive control for CYP2C19 | `data/docking_inputs_v1.csv` | potent inhibitor of CYP2C19 in human liver microsomes, Ki 3.7 uM; weak on CYP2C9, Ki 38.8 uM (PMID 9390115) |
| `docking_control::D-glucose` | negative control for both | `data/docking_inputs_v1.csv` | hydrophilic sugar with no reported inhibition of either enzyme; included as a floor for the score, not as a measured non-binder |

Source: `data/docking_summary_v1.csv` and `data/docking_redock_validation_v1.csv`, written by `experiment/run_docking_v1.py`; inputs and structure choice in `experiment/docking_inputs_log_v1.md`. CYP2C19 is the second target because Hedges et al., 2019 (Xenobiotica, PMID 29779438) measured the highest intrinsic clearance of permethrin and deltamethrin there rather than at CYP3A4.


## Sensitivity: the pair comparison without CTD

All three methods take the chemical-to-gene link from CTD. The link was rebuilt from PubChem BioAssay and the comparison run again, to measure how much of the answer one database is holding up.

| A | B | shared genes with CTD | without | position with CTD (m1) | without (m1) | position with CTD (m3) | without (m3) |
|---|---|---|---|---|---|---|---|
| bifenthrin | deltamethrin | 7 | 6 | 3 | 7 | 2 | 1 |
| bifenthrin | permethrin | 17 | 10 | 2 | 1 | 2 | 1 |
| bifenthrin | piperonyl butoxide | 0 | 10 | 9 | 1 | 4 | 1 |
| bifenthrin | prallethrin | 4 | 10 | 5 | 1 | 4 | 1 |
| deltamethrin | permethrin | 22 | 6 | 1 | 7 | 1 | 1 |
| deltamethrin | piperonyl butoxide | 1 | 6 | 8 | 7 | 4 | 1 |
| deltamethrin | prallethrin | 3 | 6 | 6 | 7 | 4 | 1 |
| permethrin | piperonyl butoxide | 2 | 10 | 7 | 1 | 4 | 1 |
| permethrin | prallethrin | 5 | 10 | 4 | 1 | 4 | 1 |
| piperonyl butoxide | prallethrin | 0 | 10 | 9 | 1 | 10 | 1 |

| fact | value | source file | note |
|---|---|---|---|
| `ctd_removed_pairs_that_move::m1` | 10 of 10 | `data/ctd_sensitivity_v1.csv` | method: shared gene count |
| `ctd_removed_largest_move_places::m1` | 8 | `data/ctd_sensitivity_v1.csv` | method: shared gene count |
| `ctd_removed_pairs_tied::m1` | 10 of 10 | `data/ctd_sensitivity_v1.csv` | pairs sharing a position with at least one other once CTD is removed; a tie is written as a tie and not put in an order |
| `ctd_removed_pairs_that_move::m2` | 9 of 10 | `data/ctd_sensitivity_v1.csv` | method: Jaccard similarity |
| `ctd_removed_largest_move_places::m2` | 8 | `data/ctd_sensitivity_v1.csv` | method: Jaccard similarity |
| `ctd_removed_pairs_tied::m2` | 10 of 10 | `data/ctd_sensitivity_v1.csv` | pairs sharing a position with at least one other once CTD is removed; a tie is written as a tie and not put in an order |
| `ctd_removed_pairs_that_move::m3` | 9 of 10 | `data/ctd_sensitivity_v1.csv` | method: shared pathway count |
| `ctd_removed_largest_move_places::m3` | 9 | `data/ctd_sensitivity_v1.csv` | method: shared pathway count |
| `ctd_removed_pairs_tied::m3` | 10 of 10 | `data/ctd_sensitivity_v1.csv` | pairs sharing a position with at least one other once CTD is removed; a tie is written as a tie and not put in an order |

Source: `data/ctd_sensitivity_v1.csv`, written by `experiment/build_ctd_sensitivity_v1.py`; the paragraph to paraphrase is the 'Sensitivity' block of `experiment/method_notes_v1.md`. The replacement node set is a PubChem set, not an everything-except-CTD set: ChEMBL names its human targets by protein preferred name with no gene identifier, and this project never built that crosswalk.


## Literature support

| claim group | claims | claims with at least one paper | total hits |
|---|---|---|---|
| gene psychiatric | 24 | 24 | 5,397 |
| gene pyrethroid | 24 | 15 | 80 |
| mixture toxicity | 2 | 2 | 3,512 |
| molecular initiating event | 2 | 2 | 1,757 |
| pharmacogenomic variability | 6 | 6 | 43,170 |
| pyrethroid CYP metabolism | 24 | 23 | 644 |
| pyrethroid outcome | 35 | 35 | 7,716 |
| pyrethroid synergist | 5 | 5 | 3,409 |

Claims with no indexed paper at all: 10 (prallethrin is metabolised by CYP2C9; TMEM132A expression responds to pyrethroid exposure; UTS2 expression responds to pyrethroid exposure; SCGB3A1 expression responds to pyrethroid exposure; ENTPD3 expression responds to pyrethroid exposure; KLRF2 expression responds to pyrethroid exposure; RPL3L expression responds to pyrethroid exposure; ZFY expression responds to pyrethroid exposure; RPS4Y1 expression responds to pyrethroid exposure; EIF1AY expression responds to pyrethroid exposure).

Source: `data/europepmc_claim_hits_v1.csv`. A hit count measures how much has been published, not whether the claim is correct.

### Hits per query, for the queries the figure draws

These counts are printed because Figure 4 draws them and a number read off a figure cannot be traced. Each row is a search string, not a finding of this project. **The mixture-toxicity row counts papers on an effect this report does not claim**, because no database used here holds the two compounds measured together: it may be cited only in a sentence that says so.

| claim group | query | hits |
|---|---|---|
| gene psychiatric | FOSB is implicated in depression | 1,444 |
| gene psychiatric | NR4A2 is implicated in depression | 798 |
| gene psychiatric | ID1 is implicated in depression | 688 |
| gene psychiatric | EGR3 is implicated in depression | 384 |
| gene psychiatric | SLC12A5 is implicated in depression | 250 |
| gene psychiatric | FOSL1 is implicated in depression | 247 |
| gene psychiatric | DDN is implicated in depression | 203 |
| gene psychiatric | UTY is implicated in depression | 177 |
| gene psychiatric | SCN3B is implicated in depression | 156 |
| gene psychiatric | KDM5D is implicated in depression | 148 |
| gene psychiatric | DDX3Y is implicated in depression | 140 |
| gene psychiatric | ZFY is implicated in depression | 128 |
| gene psychiatric | KCNJ1 is implicated in depression | 101 |
| gene psychiatric | G0S2 is implicated in depression | 98 |
| gene psychiatric | USP9Y is implicated in depression | 82 |
| gene psychiatric | RPS4Y1 is implicated in depression | 82 |
| gene psychiatric | EIF1AY is implicated in depression | 60 |
| gene psychiatric | SEMA6B is implicated in depression | 52 |
| gene psychiatric | UTS2 is implicated in depression | 38 |
| gene psychiatric | SCGB3A1 is implicated in depression | 36 |
| gene psychiatric | ENTPD3 is implicated in depression | 35 |
| gene psychiatric | RPL3L is implicated in depression | 27 |
| gene psychiatric | TMEM132A is implicated in depression | 21 |
| gene psychiatric | KLRF2 is implicated in depression | 2 |
| gene pyrethroid | NR4A2 expression responds to pyrethroid exposure | 25 |
| gene pyrethroid | ID1 expression responds to pyrethroid exposure | 11 |
| gene pyrethroid | DDN expression responds to pyrethroid exposure | 8 |
| gene pyrethroid | FOSB expression responds to pyrethroid exposure | 5 |
| gene pyrethroid | SCN3B expression responds to pyrethroid exposure | 5 |
| gene pyrethroid | EGR3 expression responds to pyrethroid exposure | 5 |
| gene pyrethroid | SLC12A5 expression responds to pyrethroid exposure | 3 |
| gene pyrethroid | FOSL1 expression responds to pyrethroid exposure | 3 |
| gene pyrethroid | KDM5D expression responds to pyrethroid exposure | 3 |
| gene pyrethroid | DDX3Y expression responds to pyrethroid exposure | 3 |
| gene pyrethroid | G0S2 expression responds to pyrethroid exposure | 2 |
| gene pyrethroid | KCNJ1 expression responds to pyrethroid exposure | 2 |
| gene pyrethroid | SEMA6B expression responds to pyrethroid exposure | 2 |
| gene pyrethroid | UTY expression responds to pyrethroid exposure | 2 |
| gene pyrethroid | USP9Y expression responds to pyrethroid exposure | 1 |
| gene pyrethroid | TMEM132A expression responds to pyrethroid exposure | 0 |
| gene pyrethroid | UTS2 expression responds to pyrethroid exposure | 0 |
| gene pyrethroid | SCGB3A1 expression responds to pyrethroid exposure | 0 |
| gene pyrethroid | ENTPD3 expression responds to pyrethroid exposure | 0 |
| gene pyrethroid | KLRF2 expression responds to pyrethroid exposure | 0 |
| gene pyrethroid | RPL3L expression responds to pyrethroid exposure | 0 |
| gene pyrethroid | ZFY expression responds to pyrethroid exposure | 0 |
| gene pyrethroid | RPS4Y1 expression responds to pyrethroid exposure | 0 |
| gene pyrethroid | EIF1AY expression responds to pyrethroid exposure | 0 |
| mixture toxicity | pyrethroid mixtures show greater than additive toxicity | 3,282 |
| mixture toxicity | pyrethroid exposure interacts with drug metabolism | 230 |
| molecular initiating event | pyrethroids act on voltage-gated sodium channels | 1,163 |
| molecular initiating event | SCN3B is a sodium channel beta subunit relevant to excitability | 594 |
| pharmacogenomic variability | CYP3A4 genotype changes drug response or adverse effects | 10,023 |
| pharmacogenomic variability | CYP2C19 genotype changes drug response or adverse effects | 8,919 |
| pharmacogenomic variability | CYP2D6 genotype changes drug response or adverse effects | 8,796 |
| pharmacogenomic variability | CYP2C9 genotype changes drug response or adverse effects | 7,104 |
| pharmacogenomic variability | CYP1A2 genotype changes drug response or adverse effects | 4,823 |
| pharmacogenomic variability | CYP2B6 genotype changes drug response or adverse effects | 3,505 |
| pyrethroid CYP metabolism | permethrin is metabolised by CYP3A4 | 115 |
| pyrethroid CYP metabolism | deltamethrin is metabolised by CYP3A4 | 82 |
| pyrethroid CYP metabolism | permethrin is metabolised by CYP1A2 | 51 |
| pyrethroid CYP metabolism | permethrin is metabolised by CYP2D6 | 46 |
| pyrethroid CYP metabolism | deltamethrin is metabolised by CYP1A2 | 46 |
| pyrethroid CYP metabolism | permethrin is metabolised by CYP2C9 | 45 |
| pyrethroid CYP metabolism | permethrin is metabolised by CYP2C19 | 39 |
| pyrethroid CYP metabolism | permethrin is metabolised by CYP2B6 | 35 |
| pyrethroid CYP metabolism | deltamethrin is metabolised by CYP2D6 | 34 |
| pyrethroid CYP metabolism | deltamethrin is metabolised by CYP2C19 | 33 |
| pyrethroid CYP metabolism | deltamethrin is metabolised by CYP2C9 | 31 |
| pyrethroid CYP metabolism | deltamethrin is metabolised by CYP2B6 | 22 |
| pyrethroid CYP metabolism | bifenthrin is metabolised by CYP3A4 | 17 |
| pyrethroid CYP metabolism | bifenthrin is metabolised by CYP2C19 | 10 |
| pyrethroid CYP metabolism | bifenthrin is metabolised by CYP1A2 | 9 |
| pyrethroid CYP metabolism | bifenthrin is metabolised by CYP2C9 | 8 |
| pyrethroid CYP metabolism | bifenthrin is metabolised by CYP2D6 | 8 |
| pyrethroid CYP metabolism | bifenthrin is metabolised by CYP2B6 | 6 |
| pyrethroid CYP metabolism | prallethrin is metabolised by CYP2B6 | 3 |
| pyrethroid CYP metabolism | prallethrin is metabolised by CYP3A4 | 1 |
| pyrethroid CYP metabolism | prallethrin is metabolised by CYP2C19 | 1 |
| pyrethroid CYP metabolism | prallethrin is metabolised by CYP2D6 | 1 |
| pyrethroid CYP metabolism | prallethrin is metabolised by CYP1A2 | 1 |
| pyrethroid CYP metabolism | prallethrin is metabolised by CYP2C9 | 0 |
| pyrethroid outcome | pyrethroid exposure is associated with neurotoxicity | 1,394 |
| pyrethroid outcome | pyrethroid exposure is associated with depression | 835 |
| pyrethroid outcome | deltamethrin exposure is associated with neurotoxicity | 736 |
| pyrethroid outcome | permethrin exposure is associated with neurotoxicity | 733 |
| pyrethroid outcome | permethrin exposure is associated with depression | 673 |
| pyrethroid outcome | pyrethroid exposure is associated with anxiety | 531 |
| pyrethroid outcome | permethrin exposure is associated with anxiety | 523 |
| pyrethroid outcome | deltamethrin exposure is associated with depression | 360 |
| pyrethroid outcome | bifenthrin exposure is associated with neurotoxicity | 279 |
| pyrethroid outcome | deltamethrin exposure is associated with anxiety | 243 |
| pyrethroid outcome | pyrethroid exposure is associated with cognitive impairment | 209 |
| pyrethroid outcome | permethrin exposure is associated with cognitive impairment | 176 |
| pyrethroid outcome | pyrethroid exposure is associated with schizophrenia | 147 |
| pyrethroid outcome | permethrin exposure is associated with schizophrenia | 127 |
| pyrethroid outcome | deltamethrin exposure is associated with cognitive impairment | 101 |
| pyrethroid outcome | bifenthrin exposure is associated with depression | 101 |
| pyrethroid outcome | pyrethroid exposure is associated with Parkinson disease | 96 |
| pyrethroid outcome | bifenthrin exposure is associated with anxiety | 74 |
| pyrethroid outcome | permethrin exposure is associated with Parkinson disease | 68 |
| pyrethroid outcome | deltamethrin exposure is associated with schizophrenia | 68 |
| pyrethroid outcome | deltamethrin exposure is associated with Parkinson disease | 38 |
| pyrethroid outcome | permethrin exposure is associated with major depressive disorder | 31 |
| pyrethroid outcome | pyrethroid exposure is associated with major depressive disorder | 30 |
| pyrethroid outcome | bifenthrin exposure is associated with cognitive impairment | 29 |
| pyrethroid outcome | prallethrin exposure is associated with neurotoxicity | 27 |
| pyrethroid outcome | deltamethrin exposure is associated with major depressive disorder | 24 |
| pyrethroid outcome | bifenthrin exposure is associated with schizophrenia | 15 |
| pyrethroid outcome | prallethrin exposure is associated with depression | 12 |
| pyrethroid outcome | prallethrin exposure is associated with anxiety | 10 |
| pyrethroid outcome | bifenthrin exposure is associated with Parkinson disease | 9 |
| pyrethroid outcome | prallethrin exposure is associated with schizophrenia | 6 |
| pyrethroid outcome | bifenthrin exposure is associated with major depressive disorder | 4 |
| pyrethroid outcome | prallethrin exposure is associated with Parkinson disease | 3 |
| pyrethroid outcome | prallethrin exposure is associated with major depressive disorder | 2 |
| pyrethroid outcome | prallethrin exposure is associated with cognitive impairment | 2 |
| pyrethroid synergist | piperonyl butoxide increases permethrin toxicity or exposure | 1,078 |
| pyrethroid synergist | piperonyl butoxide inhibits cytochrome P450 | 1,065 |
| pyrethroid synergist | piperonyl butoxide increases deltamethrin toxicity or exposure | 1,022 |
| pyrethroid synergist | piperonyl butoxide increases bifenthrin toxicity or exposure | 193 |
| pyrethroid synergist | piperonyl butoxide increases prallethrin toxicity or exposure | 51 |

## Counts the figures print

Every number that appears inside a figure, or in `experiment/figure_notes_v1.md`, is here too. **A figure is not a source**: take the value from this table. Each row was written by the script that drew the figure, so the two cannot drift apart.

| fact | value | source file | note |
|---|---|---|---|
| `n_assay_records_in_the_three_drawn_panels` | 276 | `data/pubchem_assay_roles_v1.csv` | the three endpoint classes this figure draws (fig_12_assay_roles_v1.png) |
| `n_assay_records_outside_the_three_panels` | 16 | `data/pubchem_assay_roles_v1.csv` | six smaller classes and one record that could not be classified (fig_12_assay_roles_v1.png) |
| `n_concentration_records_on_cyp3a4` | 20 | `data/chembl_pyrethroid_activities_v1.csv` | records on CYP3A4 (fig_15_pxr_cyp_measurements_v1.png) |
| `n_concentration_records_on_pxr` | 38 | `data/chembl_pyrethroid_activities_v1.csv` | records on the pregnane X receptor (NR1I2) (fig_15_pxr_cyp_measurements_v1.png) |
| `n_pxr_cyp3a4_concentration_records_chembl` | 18 | `data/chembl_pyrethroid_activities_v1.csv` | filled markers; never pooled with the ToxCast records (fig_15_pxr_cyp_measurements_v1.png) |
| `n_pxr_cyp3a4_concentration_records_total` | 58 | `data/chembl_pyrethroid_activities_v1.csv` | every concentration record this figure draws as a marker (fig_15_pxr_cyp_measurements_v1.png) |
| `n_pxr_cyp3a4_concentration_records_toxcast` | 40 | `data/toxcast_nr_cyp_v1.csv` | hollow markers (fig_15_pxr_cyp_measurements_v1.png) |
| `n_distinct_human_genes_over_the_five_compounds` | 469 | `data/ctd_chemical_first_v4.csv` | the union of the five compounds' human CTD gene sets, joined on Entrez GeneID - what this figure's set sizes add up to (fig_16_gene_set_overlap_v1.png) |
| `n_gene_set_combinations_present` | 14 | `data/ctd_chemical_first_v4.csv` | distinct exclusive combinations of compounds that hold at least one gene (fig_16_gene_set_overlap_v1.png) |


## Full citations - copy a reference from here, never a bare PMID

Every article the report cites, as Europe PMC holds it. A reference with only a PMID does not meet the brief's source requirement, so each entry here carries authors, year, journal and DOI. Fetched by `experiment/query_citations_v1.py`.

**These rows are pasted, character for character.** This is the one place in the whole report where copying is correct, because a reference is an address and not prose: `report/build_report.py` compares every reference that carries a PMID against its row here and stops the conversion on any difference. Do not normalise a journal name, do not put it in title case or capitals, do not expand or abbreviate it, do not re-order authors, do not change the punctuation and do not change the year - *Pharmacology & toxicology* stays exactly as written here. Seven references came back mismatched in one run for no other reason (attempt_log.md row 98).

| PMID | reference |
|---|---|
| 9390115 | Donahue SR, Flockhart DA, Abernethy DR, Ko JW. Ticlopidine inhibition of phenytoin metabolism mediated by potent inhibition of CYP2C19. Clinical pharmacology and therapeutics. 1997;62: 572-577. PMID 9390115. DOI 10.1016/s0009-9236(97)90054-0. |
| 10563513 | Wang JS, Wen X, Backman JT, Taavitsainen P, Neuvonen PJ, Kivistö KT. Midazolam alpha-hydroxylation by human liver microsomes in vitro: inhibition by calcium channel blockers, itraconazole and ketoconazole. Pharmacology & toxicology. 1999;85: 157-161. PMID 10563513. DOI 10.1111/j.1600-0773.1999.tb00085.x. |
| 18948380 | Scollon EJ, Starr JM, Godin SJ, DeVito MJ, Hughes MF. In vitro metabolism of pyrethroid pesticides by rat and human hepatic microsomes and cytochrome p450 isoforms. Drug metabolism and disposition: the biological fate of chemicals. 2009;37: 221-228. PMID 18948380. DOI 10.1124/dmd.108.022343. |
| 19249324 | Yang D, Wang X, Chen YT, Deng R, Yan B. Pyrethroid insecticides: isoform-dependent hydrolysis, induction of cytochrome P450 3A4 and evidence on the involvement of the pregnane X receptor. Toxicology and applied pharmacology. 2009;237: 49-58. PMID 19249324. DOI 10.1016/j.taap.2009.02.012. |
| 24548679 | Lavado R, Li J, Rimoldi JM, Schlenk D. Evaluation of the stereoselective biotransformation of permethrin in human liver microsomes: contributions of cytochrome P450 monooxygenases to the formation of estrogenic metabolites. Toxicology letters. 2014;226: 192-197. PMID 24548679. DOI 10.1016/j.toxlet.2014.02.005. |
| 29779438 | Hedges L, Brown S, MacLeod AK, Vardy A, Doyle E, Song G, Moreau M, Yoon M, Osimitz TG, Lake BG. Metabolism of deltamethrin and cis- and trans-permethrin by human expressed cytochrome P450 and carboxylesterase enzymes. Xenobiotica; the fate of foreign compounds in biological systems. 2019;49: 521-527. PMID 29779438. DOI 10.1080/00498254.2018.1474283. |
| 29537356 | Hedges L, Brown S, Vardy A, Doyle E, Yoon M, Osimitz TG, Lake BG. Metabolism of deltamethrin and cis- and trans-permethrin by rat and human liver microsomes, liver cytosol and plasma preparations. Xenobiotica; the fate of foreign compounds in biological systems. 2019;49: 388-396. PMID 29537356. DOI 10.1080/00498254.2018.1451011. |

`n_full_citations` = 7. A reference in the report that is not in this table has not been checked against Europe PMC and must not be cited.

## The reproduction run - the only numbers that may be stated

| fact | value | source file | note |
|---|---|---|---|
| `n_build_steps_rerun` | 18 | `experiment/reproduction_check.md` | build scripts the check reran |
| `n_build_steps_ok` | 18 | `experiment/reproduction_check.md` |  |
| `n_tracked_outputs_identical` | 29 | `experiment/reproduction_check.md` | outputs that came back byte for byte the same |
| `n_tracked_outputs_changed` | 0 | `experiment/reproduction_check.md` |  |

Docking is deliberately outside this check: it calls an external binary whose output depends on the build and the processor. The procedure is fixed and written down in `experiment/docking_log_v1.md`; the bytes are not promised. **No other QC identifier exists.** A sentence naming one, or giving any count other than the four above, is invented.

## Corrections that changed an answer

Section 8 and Table 6 are built from this list and from nothing else. One row each; do not add corrections of your own and do not leave one out because it is unflattering.

| what was tried | what came out | what changed because of it |
|---|---|---|
| Counting every PubChem record marked Active for a compound as one kind of evidence. | The same word covered inhibition of an enzyme, a change in how much enzyme a cell makes, and receptor activation. | The records were split by endpoint role and the proposed pair changed, because the pair that looked best had two inhibitors in it and no substrate. |
| Ranking the ten pairs by how much evidence each had. | All three methods route a compound to its genes through CTD alone, so all three measure CTD's coverage as much as the pair. | Every rank was withdrawn. The three methods are reported as positions, and the combination is chosen on mechanism instead. |
| Counting shared genes on gene symbols. | Symbols pool species, and the count for the proposed pair fell from 7 to 2 when the join was redone on human Entrez identifiers. | All ten pairs were recounted, and the shared-gene count moved from the evidence for the pair to the evidence against it. |
| Reading the enrichment of the differentially expressed genes as a result about depression. | Seven of the 24 genes are Y-linked, and the enrichment mostly disappeared when they were removed. | The Y-linked genes are reported separately throughout, as a marker of sex rather than of exposure. |
| Matching the INCB controlled-substance lists to the metabolism tables. | Three substances of 373 matched, because one list is narcotics and the other is approved medicines. | The drug panel was rebuilt from WHO ATC class N, and the failed match is reported rather than dropped. |
| Searching the trial registry for the compound names. | "permethrin" matched inside "alpha-cypermethrin", so nets carrying a different pyrethroid were counted as permethrin trials. | Compound matching is bounded on both sides, and the human co-exposure counts were recounted. |
| Treating a trial registry search as a search for the chemicals. | Nets are registered under a product name, with the chemicals inside the intervention description, so the proposed pair looked as though it had no human co-exposure record at all. | A second pass searches product names and quotes the registry's own sentence, and the proposed pair's co-exposure trials were found. |
| Scoring the docking of both enzymes. | Re-docking the crystal ligand reproduced the pose for CYP2C19 but not for CYP3A4. | The CYP3A4 scores were withdrawn from the argument and the failure is reported as a limit of the method. |
| Naming a file as the source of a table that the writing step is forbidden to read. | The model did not stop. It filled the table from what it could reach and the rows happened to be right, which is worse than wrong, because nothing checked them. | The rows were moved into this fact sheet, inside the reading list. A source a model cannot open is not a source: it is an invitation to invent, and the invention is fluent. |
| Reading PXR activation as support for the proposed pair. | Every one of the five compounds is active at the human PXR reporter. | The evidence is reported as measured rather than cited, and in the same breath as not telling the compounds apart. |


## Caveats that the report must state

1. The PXR activation records come from two species. Both human and rat PXR assays are on record; the counts per compound are in the PXR table above and must be reported as they are.
2. `Potency` from a qHTS screen and `IC50` from an enzyme assay are different measurements. Do not put them on one scale or compare them point for point.
3. PXR activation induces CYP3A4 while piperonyl butoxide inhibits it. The two effects act in opposite directions, so the net effect of a mixture depends on exposure order and ratio and is not predicted here.
4. GSE251778 is a blood transcriptome from people with major depressive disorder, not from people exposed to pyrethroids. The gene set marks a disease state; the chemical link is made through other databases, not through exposure measured in those samples.
5. Seven of the 24 genes are Y-linked and track sex rather than exposure. Results are reported with and without them.
6. The INCB controlled-substance lists and ChEMBL's curated metabolism table barely overlap, so the drug panel comes from the WHO ATC class N set instead. The attempted INCB match and its low rate are reported.
7. Association scores, hit counts and record counts are evidence of attention, not of causation.
8. In the combination table, the shared-CYP axis counts a link that rests either on an assay record or on at least three indexed Europe PMC articles for that compound-enzyme claim. Among the five study compounds only piperonyl butoxide has CYP assay records, so every pyrethroid-CYP link is from literature. Report such a link as reported in the literature, never as measured in this project, and never give an article count as if it were a kinetic value. The `shared_cyp_evidence_kind` column marks each link.
9. Two CTD counts must never be swapped. A **gene** is one distinct Entrez gene id; a **record** is one row of CTD's chemical-gene export, and one gene can carry several rows because CTD lists each interaction type and each supporting paper separately. For human records the two differ: permethrin has 385 genes behind 450 records, deltamethrin 62 behind 140, bifenthrin 51 behind 79, piperonyl butoxide 12 behind 16, prallethrin 6 behind 7. Every count this report calls a gene count means distinct Entrez ids. A record count measures how much has been written, not how many genes exist, and must be named as a record count wherever it appears.
10. CTD's export is cross-species. Of 14,234 rows only 692 are Homo sapiens; the rest are mostly mouse and rat. Every human claim uses the human subset, and a count that pools species is not a human result. Joining genes by symbol rather than by Entrez id merges human ABCB1 (5243) with mouse Abcb1b (18669), so genes are joined on identifier everywhere.
11. CTD coverage per compound is very uneven (deltamethrin 9,330 genes, prallethrin 15). A pair can reach a high axis count on a single shared gene. Always report the shared-gene count beside the axis count, and say that a low count for prallethrin reflects how little has been published on it rather than an absence of mechanism.
12. Reactome pathways nest inside one another, so method 3 counts each pair's shared pathways after collapsing every significant Reactome pathway to its top-level pathway. Across the five compounds this takes the pathway nodes from 153 to 35 and leaves six of the ten pairs at the same position, which must be reported as a tie rather than ordered. KEGG pathways are not collapsed because the KEGG extract carries no parent-child relation; say so as a limitation.
13. A PubChem **Active** record is Active against the question its own assay asked, and the questions differ: 126 of the 292 records come from inhibition assays, 88 from hepatocyte gene-expression assays that measure induction, 62 from receptor agonism assays. Never add them. The synergist argument needs two **different** roles - one compound inhibits the enzyme, the other is cleared by it - so a count that pools inhibition and induction cannot support it.
14. **Substrate status is not measured in this project.** No assay collected here tests it, and ChEMBL's curated metabolism tables hold no record for any of the five compounds. That a pyrethroid is cleared by CYP3A4 rests on indexed literature alone and must be written as literature. An Inactive record on an inhibition assay is not evidence against substrate status; a substrate is expected to be Inactive there.
15. **Piperonyl butoxide has induction records on the same enzyme it inhibits.** On CYP3A4 it is Active in 7 inhibition records (0.0453-3 uM) and Active in 4 hepatocyte gene-expression records (2.09-3.66 uM). Inhibition lowers enzyme activity and induction raises it, the concentration ranges overlap, and nothing in this project says which dominates. The published work points the same way: pyrethroids themselves induce CYP3A4 in primary human hepatocytes (PMID 19249324). This must be written beside the inhibition evidence, in the same section, not deferred to Limitations.
16. **CYP3A4 is not permethrin's main clearance route.** The paper that measures individual human enzymes puts the highest intrinsic clearance on CYP2C19, with CYP2B6 also ahead of CYP3A4 (PMID 29779438). The shared route the combination argues for is real but secondary, and saying so is part of the argument, not a hedge.
17. **Both sides of the proposed pair have induction records on CYP3A4, not only the synergist.** Permethrin is Active in 1 and Inactive in 3 hepatocyte gene-expression records; piperonyl butoxide is Active in 4. Yang 2009 (PMID 19249324) reports that every pyrethroid tested except tetramethrin significantly induced CYP3A4 in primary human hepatocytes, with the size of the induction inversely correlated with the compound's hydrolysis rate and positively correlated with PXR activation. Writing that only the synergist induces the enzyme is wrong.
18. **In humans the main clearance route may not be a CYP at all.** Hedges 2019 (PMID 29537356) reports that in human liver deltamethrin and trans-permethrin are metabolised mainly by carboxylesterase enzymes, and only cis-permethrin by both CYP and CES. Inhibiting CYP3A4 leaves that route open, which limits how much a synergist can do through the shared CYP route. The route also depends on the isomer, and this project's CTD and PubChem extracts do not distinguish cis- from trans-permethrin, so no measured record here can be assigned to one isomer. Both sentences belong in the section that proposes the combination.
19. **The docking scores are predicted, not measured.** They are the output of a scoring function run against a rigid receptor, with the ligand conformer built from a SMILES string rather than taken from a bound structure. They are not binding constants and not free energies, and the verb for them is *predicted*.
20. **The two docking targets are not comparable with each other.** CYP3A4 (PDB 3NXU, 2.00 A) and CYP2C19 (PDB 4GQS, 2.87 A) are different structures with different box volumes, and AutoDock Vina's score is not calibrated between targets. Compare compounds inside one enzyme and nowhere else.
21. **The haem iron is treated as an ordinary atom.** Azole inhibitors such as ketoconazole bind CYP3A4 by coordinating that iron, and this scoring function does not model the coordination, so the positive control is being scored for shape and contact rather than for the bond that makes it potent. Read its score with that in mind.
22. **Three runs measure the search, not the chemistry.** The spread between seeds says how stable the number is under a stochastic search. It is not an experimental error bar and no statistical test is run on it. One decoy, D-glucose, is a weak negative control, and the re-docking RMSD per enzyme says how far the procedure can be trusted at that enzyme.
23. **Removing CTD does not leave a second measurement of the same thing.** When the chemical-to-gene link is taken from PubChem BioAssay instead, every pair ties under all three methods and the gene counts collapse (permethrin from 385 genes to 10). The two node sets differ in size and in purpose, so this is a test of whether the ordering depends on one database, and the answer is that it does. A pair that rises to a shared first position has not been promoted.
24. **The INCB substance count (373) was read by hand, not extracted.** The Green and Yellow Lists are PDFs, and the substances were transcribed into the PubChem cross-table by a person; `experiment/chembl_log_v1.md` is the only record of the count. Every other number in this sheet is counted from a machine-readable file by `skill/build_report_facts.py`, so this one is weaker evidence than its neighbours and the report says so where it uses it.
25. **`experiment/figure_notes_v1.md` is wording, not data.** The sentence under each figure saying what the figure cannot show is taken from that file, which is the one file outside `skill/` the writing step may read. Any number in it is a repeat of a number in this sheet; if the two ever disagree, this sheet is right.
26. **A search hit is not a trial of the compound.** The ClinicalTrials.gov search matches the name anywhere in the record, so every hit was opened and split into trials whose own intervention list names the compound and trials where the name appears only in the text. Quote the intervention count, never the hit count.
27. **`COMPLETED` is a status, not a publication.** A completed study has reached its end date; whether any result exists is the separate `has_results` field, and most completed studies here have none.
28. **No registered trial is not no risk.** Three of the five compounds have no trial that names them as an intervention. They are pesticides, not medicines, so nobody would register a trial of them; absence here measures what is studied in people, not what is safe.
29. **CPIC and ClinPGx are not independent.** They share curators and primary literature, so agreement between them is not a second observation. Count them as one line of evidence even though they are two rows of Table 1.
30. **Two databases covered in the course were not used here.** Expression Atlas and TCGA/GDC/cBioPortal were read early in the project and dropped: Expression Atlas gives baseline tissue expression rather than a chemical link, and TCGA is tumour tissue, which does not speak to a blood transcriptome in depression. The report says they were not used; it does not claim they held nothing.
31. **ToxCast is cell-based high-throughput screening.** An AC50 from it is a concentration in a well, not a dose in a person, and it says nothing about how two people differ. Its CYP panels read how much enzyme a liver cell line makes, so an active CYP3A4 record there is **induction**, not evidence that the compound is a substrate of CYP3A4. The substrate question is still unmeasured in this project and still rests on indexed literature.
32. **ToxCast panel sizes differ between compounds.** Deltamethrin was run on 2 CYP3A4 endpoints and piperonyl butoxide on 7, so a larger count of active records can be a larger panel rather than more activity. Compare within an endpoint, never across totals.
33. **A treated net is not a dose.** The human co-exposure records are bed-net trials: contact with skin and airway while sleeping, with no dose to the person recorded anywhere in them. They are not oral and not systemic exposure, and they measure malaria, not the clearance enzymes. Write both of those in the same paragraph as the trial, not in the limitations section.
34. **A product name is not a composition.** A net is registered under its brand, so the chemicals were read out of the registry's own intervention description and the sentence is stored verbatim in `clinicaltrials_product_studies_v1.csv`. Quote that sentence; do not state a composition that the registry does not state. The product terms searched are a convenience sample of synergist nets, not a systematic search.
35. **`permethrin` is a substring of `alpha-cypermethrin`.** Every compound match in the trial searches is bounded on both sides for that reason. A count that looks like permethrin evidence but comes from a cypermethrin net is a wrong count, and this is how it was caught (attempt_log.md).
36. **PXR activation does not tell the five compounds apart.** Every one of them is active at the human PXR reporter, so "both activate PXR" is true of any pair that could be formed here and is not a reason to choose one. The induction evidence did get stronger - it is measured now rather than cited - and it lost its power to discriminate at the same time. Write both facts in the same paragraph. The combination is chosen on the split of roles (measured inhibitor against literature substrate) and on real human co-exposure, never on PXR.

**Table 7 carries the 12 caveats numbered 3, 5, 8, 9, 10, 11, 12, 13, 17, 20, 23 and 36.** Each of those is a caveat whose discovery changed an answer this project had already written down: the enrichment, a count, the meaning of an axis, the choice of the pair, or what a docking score may be used for. The other 24 are standing cautions that nothing in the report turns on. They are not dropped: the report names them in one sentence that points at this file and at `experiment/attempt_log.md`, and they stay here in full.

| fact | value | source file | note |
|---|---|---|---|
| `n_caveats_total` | 36 | `skill/build_report_facts.py` | caveats this file states |
| `n_caveats_in_table_7` | 12 | `skill/build_report_facts.py` | of those, the ones whose discovery changed an answer |

## Claims the report must make

Each row is a claim the report has to carry somewhere. The wording is yours; `report/build_report.py` only checks that the words in the middle column are present, so a claim cannot be lost to a rewrite or to a caption being shortened. Within a cell, alternatives separated by ` / ` count as one requirement met, and every requirement in the row has to be met.

| # | claim the report must make | words that must appear |
|---|---|---|
| M1 | Pairs with no shared human gene are a gap in the records, not a measured absence | `no shared gene / shares no gene / share no gene / no gene in common / without a shared gene / no shared human gene` + `gap / coverage / not a measured absence / absence of evidence` |
| M2 | Every study compound is Active at the human PXR reporter, so PXR cannot tell the pairs apart | `pxr` + `all five / all 5 / every compound / every one of the five / each of the five` |
| M3 | None of the three comparison methods carries an ordering; a pair has a position and not a rank | `position` + `no ranking / carries no order / carries no ranking / not a ranking / no order / none of them carries an ordering / no rank` |
| M4 | No database holds the compounds measured together, so nothing here is called additive, synergistic or potentiating | `additive` + `synerg` + `not measured / no database / measured together / no measurement` |
| M5 | Piperonyl butoxide is the measured inhibitor and permethrin has no measured inhibition at that enzyme | `piperonyl butoxide` + `permethrin` + `inhibit` |
| M6 | The human co-exposure trial measured malaria incidence and not enzyme activity | `malaria` + `not measured / no enzyme / did not measure` |
| M7 | The CYP3A4 re-docking did not reproduce the crystal pose, so those scores order nothing | `re-dock / redock` + `cyp3a4` + `fail / did not reproduce / orders nothing / order nothing / not used / cannot be used` |
| M8 | The step from shared clearance to a psychiatric effect is a hypothesis and was not measured here | `hypothes` + `clearance / metabolism / metabolis` |
| M9 | Expression Atlas and the cancer atlases were covered in the course and are not used here | `expression atlas` + `not used / unused / no use / left out` |

| fact | value | source file | note |
|---|---|---|---|
| `n_claims_the_report_must_make` | 9 | `skill/build_report_facts.py` | claims checked by report/build_report.py --check |
