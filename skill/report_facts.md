# Report facts

Generated 2026-12-18 by `skill/build_report_facts.py`.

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
| `n_uniprot_frequency_rows` | 11252 | `data/uniprot_variant_frequencies_v1.csv` |  |
| `n_uniprot_variants_with_frequency` | 8428 | `data/uniprot_variant_frequencies_v1.csv` |  |
| `n_chembl_activity_rows` | 495 | `data/chembl_pyrethroid_activities_v1.csv` |  |
| `n_chembl_metabolism_rows` | 2147 | `data/chembl_metabolism_v1.csv` |  |
| `n_chembl_cyp_metabolism_rows` | 636 | `data/chembl_cyp_metabolism_v1.csv` |  |
| `n_ctd_gene_chemical_rows` | 4121 | `data/ctd_gene_chemical_v4.csv` |  |
| `n_ctd_pyrethroid_hits` | 28 | `data/ctd_pyrethroid_hits_v4.csv` |  |
| `n_ctd_incb_hits` | 102 | `data/ctd_incb_hits_v4.csv` |  |
| `n_kegg_gene_pathway_links` | 44 | `data/kegg_gene_pathways_v1.csv` |  |
| `n_europepmc_claims` | 122 | `data/europepmc_claim_hits_v1.csv` |  |
| `n_europepmc_articles` | 940 | `data/europepmc_articles_v1.csv` |  |
| `n_aop_gene_overlap_rows` | 1 | `data/aopwiki_geo_gene_overlap_v1.csv` |  |
| `n_cpic_gene_drug_pairs` | 218 | `data/cpic_gene_drug_pairs_v1.csv` |  |
| `n_reactome_pathways_fdr005` | 5 | `data/reactome_enrichment_geo_17_nonY_v1.csv` |  |

## Database coverage of the differentially expressed genes

| database | genes with at least one record | of |
|---|---|---|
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
| Deltamethrin | human | Potency | 11.2202 |
| Deltamethrin | rat | Potency | 25.1189 |
| Permethrin | human | AC50 | 30 |
| Permethrin | human | Potency | 7.9433 |
| Permethrin | human | Potency | 39.8107 |
| Permethrin | human | Potency | 44.6684 |
| Permethrin | human | Potency | 50.1187 |
| Permethrin | rat | Potency | 19.9526 |
| Permethrin | rat | Potency | 39.8107 |
| Permethrin | rat | Potency | 44.6684 |
| Permethrin | rat | Potency | 44.6684 |
| Piperonyl butoxide | human | Potency | 6.3096 |
| Piperonyl butoxide | human | Potency | 44.6684 |
| Piperonyl butoxide | rat | Potency | 44.6684 |

Source: `data/chembl_pyrethroid_activities_v1.csv`.

### Activity on cytochrome P450, every record

| compound | enzyme | measure | value (uM) |
|---|---|---|---|
| Piperonyl butoxide | CYP3A4 | IC50 | 3 |
| Piperonyl butoxide | CYP3A4 | IC50 | 3 |
| Piperonyl butoxide | CYP3A4 | Potency | 0.5012 |
| Piperonyl butoxide | CYP3A4 | Potency | 0.5012 |

Source: `data/chembl_pyrethroid_activities_v1.csv`.

## Nervous-system drugs that share a metabolising enzyme

| drug (ATC class N03/N05/N06/N07) | metabolising enzymes on record |
|---|---|
| Alprazolam | CYP3A4 |
| Chlorpromazine | CYP1A2, CYP2D6 |
| Dextromethorphan | CYP2D6, CYP3A4 |
| Ethosuximide | CYP2E1, CYP3A |
| Haloperidol | CYP2D6, CYP3A4 |
| Methadone | Cytochrome P450s |
| Modafinil | CYP3A4 |
| Nicotine | CYP2A13, CYP2A6, Cytochrome P450s |
| Olanzapine | CYP1A2, CYP2D6 |
| Thioridazine | CYP1A2, CYP2D6, CYP3A4 |
| Valproic Acid | CYP2A6, CYP2B6, CYP2C9 |
| Vortioxetine | CYP2A6, CYP2C9, CYP2D6, CYP3A4/CYP3A5 |

Source: `data/chembl_cns_drug_cyp_v1.csv` (WHO ATC classification as ChEMBL records it).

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

## Candidate combinations

Pairs evaluated: 58. Pairs supported by three or more independent evidence axes: 10.

| A | B | type | axes | shared CYP | shared genes (CTD) |
|---|---|---|---|---|---|
| bifenthrin | piperonyl butoxide | pyrethroid_synergist | 5/5 | ABCB1; CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 2 |
| prallethrin | piperonyl butoxide | pyrethroid_synergist | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 1 |
| permethrin | piperonyl butoxide | pyrethroid_synergist | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 7 |
| deltamethrin | piperonyl butoxide | pyrethroid_synergist | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP3A4 | 5 |
| bifenthrin | prallethrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 1 |
| permethrin | prallethrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 1 |
| deltamethrin | prallethrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP3A4 | 1 |
| permethrin | bifenthrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 4 |
| deltamethrin | bifenthrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 3 |
| permethrin | deltamethrin | pyrethroid_pyrethroid | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 14 |

Source: `data/combination_candidates_v1.csv`. The axis count says how many independent kinds of evidence exist, not how large the effect is.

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
