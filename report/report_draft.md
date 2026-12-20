# A shared clearance route links pyrethroid insecticides to psychotropic drug metabolism: an integration of 18 public databases

## Abstract

This report asked whether 4 pyrethroid insecticides together with piperonyl butoxide share a clearance route with psychotropic drugs. It integrated 18 public databases across gene, compound, assay and literature layers, using a blood transcriptome of 24 differentially expressed genes from GSE251778 as the hub. The coverage was uneven, and 7 of the 24 genes are Y-linked and track sex rather than exposure. The evidence that both compound classes pass through the same cytochrome P450 enzymes is real but comes mostly from curated records and indexed literature, not from a measurement of the two together. No database here holds the two compounds measured together, so no additive, synergistic or antagonistic classification was made.

## 1. Summary

Pyrethroids act at voltage-gated sodium channels and psychotropic drugs act on the nervous system, so both touch the same organ. The cytochrome P450 family clears both: CYP3A4, CYP2C19, CYP2B6 and CYP2C9 appear in the curated metabolism records for ATC class N drugs, and the same enzymes carry assay records for the 5 study compounds. People differ in that family: UniProt annotates thousands of natural variants across the clearance proteins and CPIC publishes allele frequencies by population group, but allele function was not joined here, so the fraction of slow metabolisers is not known. The 5 study compounds are piperonyl butoxide, permethrin, deltamethrin, bifenthrin and prallethrin. The question is whether a shared clearance route makes a combined exposure worth asking about.

## 2. Databases and what was extracted

Table 1 lists the 18 databases whose extract files sit in `data/`. That one count comes from that table alone and is the one used in the title, the abstract and this section. Table 1 is built row for row from the "Databases used" table of `report_facts.md`.

**Table 1: databases used.** One row per database with an extract file in `data/`. The 18 rows are the `n_databases` value used everywhere else.

| database | what was extracted | records | identifier used | access route |
|---|---|---|---|---|
| GEO (GSE251778) | differentially expressed genes from a major depressive disorder blood RNA-seq study | 24 genes | Ensembl / Entrez | query by accession |
| CTD | curated chemical-gene interaction records for the 5 study compounds | 4,121 rows | gene symbol, Entrez gene id, CAS | gene-first and chemical-first queries |
| STRING v12.5 | protein interaction neighbourhoods of the seed genes | 24 proteins | STRING id | API at required_score 0.700 |
| KEGG | pathway membership for the panel genes | 44 gene-pathway links | Entrez gene id, pathway id | KEGG REST |
| Reactome | pathway membership and over-representation runs | 119 pathways returned for all 24 genes, 49 at FDR < 0.05 | Reactome stable id | over-representation API |
| Open Targets Platform | gene-disease association scores | 18,376 rows | Ensembl gene id | Open Targets API |
| GWAS Catalog | reported gene-trait associations | 1,707 rows, 1,529 at p <= 1e-8 | gene, PubMed id | GWAS Catalog REST |
| UniProt Proteins API | natural variants and population frequencies for the clearance proteins | 20,963 variants, 11,252 frequency rows | UniProt accession | UniProt API |
| ChEMBL | activity records, curated metabolism records and ATC class N drug-enzyme pairs | 495 activity rows, 2,147 metabolism rows, 636 CYP metabolism rows | ChEMBL molecule id, enzyme name | ChEMBL REST |
| PubChem BioAssay | ADME assay records, classified by endpoint | 9,735 summary rows, 292 CYP-assay rows | PubChem AID, target geneid | PubChem REST |
| Europe PMC | indexed article counts per claim, and the abstracts read for the substrate question | 940 articles, 122 claim queries | PubMed id | Europe PMC REST |
| CPIC | gene-drug pairs, dosing recommendations by metaboliser group and allele frequencies by population group | 2,876 allele-frequency rows | gene, allele, population group | CPIC export |
| AOP-Wiki | adverse outcome pathways and their chemical stressors | 598 AOPs, 884 stressors | AOP id, stressor id | AOP-Wiki dump |
| Enrichr / LINCS | enrichment of the differentially expressed gene set against chemical perturbation libraries | 354 result rows | library, term | Enrichr API |
| ClinicalTrials.gov | registered human trials that name one of the 5 compounds as an intervention | 95 study records retrieved, 67 completed, 16 with results | NCT id | ClinicalTrials.gov API |
| ClinPGx | pharmacogenomic chemical records and the clinical annotations held for CYP3A4 | 1 compound with a record, 69 CYP3A4 clinical annotations | clinpgx id, gene PA | ClinPGx REST |
| EPA CompTox / ToxCast (InvitroDB) | high-throughput screening endpoints for the 5 compounds, including the human PXR reporters and the CYP expression panels | 5,100 endpoints across the 5 compounds | DTXSID | EPA CompTox REST |
| RCSB PDB | the two crystal structures the docking ran against, 3NXU (CYP3A4) and 4GQS (CYP2C19) | 2 structures | PDB id | RCSB PDB download |

![Figure 1. The figure shows which databases hold a record for each of the 24 differentially expressed genes. It cannot show that a gene matters: a record count measures how much a database has been curated for that gene, not effect size or exposure, and a grey cell is no record.](experiment/fig_01_db_coverage.png)

Figure 1 shows which databases hold records for which genes. GEO, Open Targets, UniProt, Europe PMC, the GWAS Catalog and Reactome cover all 24. CTD covers 15, STRING and KEGG cover 12 and 14, and AOP-Wiki holds nothing at gene level by design. The compound-level rows - PubChem BioAssay, ClinicalTrials.gov and ClinPGx - and CPIC hold records about the 5 compounds or the clearance enzymes rather than these 24 genes, and a grey cell is "no record", not zero.

![Figure 2. The figure shows the same Reactome over-representation run twice, on all 24 genes and on the 17 that are not Y-linked. It cannot show that the surviving pathways are driven by depression: over-representation is a statement about the gene list, and GSE251778 measured no chemical exposure.](experiment/fig_14_y_confound_v1.png)

The 5 study compounds are permethrin, deltamethrin, bifenthrin and prallethrin, with piperonyl butoxide as the synergist, not an insecticide. Decamethrin is not missing; it is the name CTD carries for deltamethrin, and the two were merged because CTD, MeSH C017180 and PubChem treat them as the same entry. The canonical CAS is 52918-63-5 (PubChem CID 40585, InChIKey OWZREIFADZCYQD-NSHGMRRFSA-N, stereochemistry specified) and the alternate CAS is 52820-00-5 (PubChem CID 2982, InChIKey OWZREIFADZCYQD-UHFFFAOYSA-N, stereochemistry not specified); the two were merged to match the database's curation unit, and the stereoisomers may differ in activity, which this project did not check. Cypermethrin is not a study compound: Enrichr libraries (LINCS, DrugMatrix, TG-GATEs) returned no_entry, which is a real result, not a missing value, while CTD, KEGG, PubChem and ChEMBL did not query it, so that is NA, not 0, and AOP-Wiki's cypermethrin entry is compound-level, not gene-level. GEO held the transcriptome; CTD the chemical-gene interactions; ChEMBL the activity and metabolism records; PubChem BioAssay the ADME assay records; Open Targets and GWAS Catalog the psychiatric and neurological association scores; UniProt the variant and frequency data; Europe PMC the indexed article counts and the substrate abstracts. Access ran on two machines; one machine's network reached only the EBI-hosted services, so the rest of the collection ran elsewhere.

## 3. How the data were linked

![Figure 3. The figure shows the join map between the databases: which identifier carried each join. It cannot show that the joined rows agree with each other or that any link is causal: a row count is this project's extract, not the size of the database.](experiment/fig_05_integration_map.png)

Figure 3 is the join map. The blood transcriptome from GSE251778 is the hub rather than the chemicals, because it is the one layer where every gene in the set was measured under one protocol, and the chemical links were built outward from it. The identifier used at each join is named, and where identifiers disagreed the record was kept with its failure reason rather than dropped: Entrez gene id joins the gene set to CTD, KEGG, Reactome, STRING and the psychiatric association tables; Ensembl gene id is the GEO annotation key; UniProt accession joins the protein and variant tables; CAS number joins the chemical identity across CTD and PubChem; PubMed id joins the literature claims; and the gene annotation table records the Ensembl-to-Entrez lookups that failed. The hard join was the deltamethrin CAS discrepancy: CTD carried deltamethrin under the name decamethrin with CAS 52820-00-5, while the canonical CAS for the study compound is 52918-63-5; the two were merged because CTD, MeSH C017180 and PubChem treat them as the same entry; the stereochemistry differs between the two records and this project did not check whether the stereoisomers differ in activity. The failed join was the INCB controlled-substance lists against ChEMBL's curated metabolism table: of 373 substances read from the two INCB lists, only 3 matched a ChEMBL metabolism record, because one list is narcotics and the other is approved medicines; that low rate, 3 of 373, sent the drug panel to WHO ATC class N instead, and the failed match is reported rather than dropped.

![Figure 4. The figure shows how many Europe PMC records each claim group returns. It cannot show that a claim is true or how strong it is: a hit count measures how much has been published on a phrase, and no database here holds the two compounds measured together.](experiment/fig_06_literature_support.png)

Figure 4 is per-query, not per-claim-strength. Each row is a search string the project ran, and a hit count measures attention, not truth. No number in this report leans on one. The mixture-toxicity query returned 3,282 papers, and that bar is a measure of published work on an effect the report does not claim, not evidence for it; the report cites it only to say that the claim is not made here.

## 4. Mechanism and measurements

The mechanism has 3 steps. First, the 5 compounds activate PXR (NR1I2); ChEMBL and EPA ToxCast hold every PXR and CYP3A4 record they carry for these compounds, one marker per record, with species in the shape and kind of measurement in the colour (Figure 5). Second, the downstream targets are from STRING neighbourhood and literature, not from a measurement here: CYP3A4, CYP2B6, CYP2C9 and the transporter ABCB1 sit downstream of PXR. Third, piperonyl butoxide inhibits CYP3A4 on 7 of 7 CYP3A4 inhibition endpoints at 0.0453 to 3 uM, and permethrin is Active on 0 of 4 inhibition endpoints, which is what a substrate does on an inhibition screen (Figure 7). The tension is its own sentence: induction raises the amount of enzyme the cell makes, inhibition lowers its activity, the two move in opposite directions, and piperonyl butoxide's CYP3A4 induction records sit at 2.09 to 3.66 uM while its inhibition records sit at 0.0453 to 3 uM, so this analysis does not predict the net direction for a mixture. The prose also names what it cannot settle: a qHTS potency, a binding AC50, an enzyme IC50 and a reporter AC50 are different experiments and are not calibrated against each other, so position along the axis does not compare across colours; ranges are given as their two end values; bifenthrin and prallethrin have no record in this source for the inhibition step and their lanes are marked NA, which is not zero.

![Figure 5. The figure shows every concentration ChEMBL and EPA ToxCast hold for these compounds on PXR (NR1I2) and CYP3A4, one marker per record. It cannot show which compound acts at a lower concentration than another: the 3 kinds of measurement are different experiments and are not calibrated against each other.](experiment/fig_15_pxr_cyp_measurements_v1.png)

![Figure 6. The figure shows which ATC class N drugs ChEMBL lists as cleared by the clearance enzymes. It cannot show neurotoxicity or these drugs' exposure to the compounds studied here: the bar is a count of curated metabolism records, so a longer bar means more study, not a larger effect.](experiment/fig_04_mechanism_chain.png)

![Figure 7. The figure shows how many records each compound has in each kind of assay, and how those records came out, with Inactive and Inconclusive kept in view. It cannot show how strongly a compound acts: these are counts of records, not potencies; the concentrations are in the fact sheet.](experiment/fig_12_assay_roles_v1.png)

![Figure 8. The figure shows how the 5 study compounds and 3 controls score against each other inside CYP3A4, and separately inside CYP2C19. It cannot show which enzyme binds a compound more tightly: the two panels come from different structures and boxes and the score is not calibrated across targets.](experiment/fig_10_docking_two_enzymes_v1.png)

![Figure 9. The figure shows how much of the docking score is accounted for by the size of the molecule. It cannot show that a larger molecule binds more tightly: the relation here is a property of the scoring function over this set of 8 ligands, not a chemical fact.](experiment/fig_11_docking_score_vs_size_v1.png)

The docking scores are predicted, not measured, and the two panels cannot be compared against each other: different structures, different search boxes, and an uncalibrated score. The comparison that is allowed is between compounds inside one enzyme. Figure 9 belongs immediately after this passage because it is the evidence for that limit: the docking score tracks the number of heavy atoms, with r = -0.89 at CYP3A4 and r = -0.84 at CYP2C19, and the 3 compounds with measured inhibition data, ketoconazole, ticlopidine and piperonyl butoxide, sit away from where their measured potency would place them; the trend line is a trend line and not a prediction. A measured assay settles a disagreement between a measured assay and a docking score: ticlopidine inhibits CYP2C19 with a measured Ki of 3.7 uM and scores sixth of 8 there, so the measured value, not the score, is the one to trust.

**Table 3: docking summary.** Mean score, SD and spread per ligand per enzyme, from `docking_summary_v1.csv`. The re-docking RMSD per enzyme is in the caption: CYP2C19 passed at 0.69 A in 3 of 3 runs, and CYP3A4 failed at 5.79 to 5.81 A in 0 of 3 runs.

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

## 5. The proposed combination and its limits

The proposed combination is permethrin and piperonyl butoxide. Piperonyl butoxide is Active on 7 of 7 CYP3A4 inhibition endpoints at 0.0453 to 3 uM, so it sits on the inhibitor side; permethrin is Active on 0 of 4 CYP3A4 inhibition endpoints, so it sits on the other side, and the measured biotransformation literature puts it there too (Hedges et al., 2019, Xenobiotica, PMID 29779438, found CYP3A4 metabolises permethrin as a minor contributor, CYP2C19 and CYP2B6 clearing it fastest; Lavado et al., 2014, Toxicology Letters, PMID 24548679, found recombinant human CYP3A4 catalyses permethrin biotransformation and inhibiting CYP slows it, with the caveat that the metabolites are oestrogenic and ester cleavage detoxifies the acute neurological effect, so slower metabolism is not a simple increase in one kind of harm). The two are used on people together: 3 studies whose text says the product carries both, the registry's own sentence calling Olyset Plus "a LLIN containing the pyrethroid permethrin and the synergist piperonyl butoxide PBO as the active ingredients," registered as NCT02288637, a randomized factorial trial of 3,840 children with a primary outcome of malaria prevalence. Two limits sit with that sentence: the trial's primary outcome is malaria, so it measures nothing about the clearance enzymes, and a treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing and records no dose to the person. Different roles plus real co-exposure is the whole answer; the shared enzyme is CYP3A4, a combined exposure through it could change clearance, and the direction and size were not measured here.

The counter-examples follow, none shortened. Substrate status is not measured in this project: no assay here tests it, the screen whose title mentions substrates reports one activity outcome and cannot be split into inhibition and substrate turnover, and ChEMBL's curated metabolism tables hold no record for any of the 5 compounds, so the substrate leg rests on indexed literature alone. The two shared human CTD genes are CYP1A1 and CYP1A2, fewer than any pyrethroid-pyrethroid pair on the human Entrez join, where the smallest has 3 shared genes. Two pairs have no shared gene at all, and that is a gap in the records, not evidence that the two compounds are independent. The symbol-join panel count for the same pair, 7, comes from a join on gene symbol with no species filter restricted afterwards to the 45-gene study panel, the join this report does not use. The proposed pair is in no method's top 3 positions: 7 under shared gene count, 8 under Jaccard similarity, 4 under shared pathway count. PXR activation does not tell the 5 compounds apart: all 5 study compounds are Active at the human PXR reporter, so "both activate PXR" is true of any pair here. The induction evidence got stronger because it is now measured rather than cited, and lost its power to discriminate at the same time: both sides of the proposed pair have induction records on CYP3A4; piperonyl butoxide is Active in 4 CYP3A4 hepatocyte gene-expression records at 2.09 to 3.66 uM, and permethrin is Active in 1 and Inactive in 3. Yang et al., 2009 (Toxicology and Applied Pharmacology, PMID 19249324) reports every pyrethroid tested except tetramethrin significantly induced CYP3A4 in primary human hepatocytes, so the pyrethroid itself induces the enzyme as well as piperonyl butoxide, and induction and inhibition act in opposite directions, so the net direction in a mixture cannot be read off either record alone. In humans the main clearance route may not be a CYP at all: Hedges et al., 2019 (Xenobiotica, PMID 29537356) reports deltamethrin and trans-permethrin are metabolised mainly by carboxylesterase enzymes in human liver, and only cis-permethrin is metabolised by both CYP and CES, so inhibiting CYP3A4 leaves a clearance route open and limits the synergist effect on a shared CYP route. The combination's basis is entirely pharmacokinetic; the course question is neurotoxicity synergy; a shared clearance route could raise the body concentration, and a raised concentration could raise neurotoxicity, but that link is a hypothesis this project did not measure, and no database here holds the two compounds measured together, so no additive, synergistic or antagonistic classification was made.

![Figure 10. The figure shows the overlap of the human gene sets as an UpSet plot. It cannot show that a larger intersection is a stronger relationship: set size follows CTD's coverage of each compound, and the smallest set here has 6 genes against the largest 385.](experiment/fig_16_gene_set_overlap_v1.png)

![Figure 11. The figure shows the 10 pairs under 3 methods. It cannot show which method is right or that any pair interacts: position is relative to the other 9 pairs and carries no effect size, and the largest position change across methods is 5 places.](experiment/fig_08_method_comparison_v1.png)

**Table 2: candidate pairs and their evidence.** Pairs are listed alphabetically; the order carries no ranking. Compound A, compound B, evidence axes (n/5), shared CYP isoform, shared genes (human Entrez join), shared genes (symbol join over the 45-gene panel, all species), and position under each of the 3 methods. The proposed pair's row is in bold, and the bold marks the pair the section proposes on mechanistic grounds, not a first place.

| compound A | compound B | axes | shared CYP isoform | shared genes, human Entrez join | shared genes, symbol join over the 45-gene panel, all species | position by shared genes | position by Jaccard | position by shared pathways |
|---|---|---|---|---|---|---|---|---|
| bifenthrin | piperonyl butoxide | 5/5 | ABCB1; CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 0 | 2 (symbol join, species pooled) | 9 | 9 | 4 |
| prallethrin | piperonyl butoxide | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 0 | 1 (symbol join, species pooled) | 9 | 9 | 10 |
| **permethrin** | **piperonyl butoxide** | **5/5** | **CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4** | **2** | **7 (symbol join, species pooled)** | **7** | **8** | **4** |
| deltamethrin | piperonyl butoxide | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2C9; CYP2C19; CYP2D6; CYP2E1; CYP3A4 | 1 | 5 (symbol join, species pooled) | 8 | 6 | 4 |
| bifenthrin | prallethrin | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 4 | 1 (symbol join, species pooled) | 5 | 1 | 4 |
| permethrin | prallethrin | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 5 | 1 (symbol join, species pooled) | 4 | 7 | 4 |
| deltamethrin | prallethrin | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP3A4 | 3 | 1 (symbol join, species pooled) | 6 | 4 | 4 |
| permethrin | bifenthrin | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 17 | 4 (symbol join, species pooled) | 2 | 5 | 2 |
| deltamethrin | bifenthrin | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 7 | 3 (symbol join, species pooled) | 3 | 2 | 2 |
| permethrin | deltamethrin | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP2C19; CYP3A4 | 22 | 14 (symbol join, species pooled) | 1 | 3 | 1 |

![Figure 12. The figure shows whether a pair keeps its position when the link is taken from PubChem BioAssay instead of CTD. It cannot show which node set better describes the chemistry: they differ in size and in what they were built to measure, so the figure measures dependence on one database.](experiment/fig_09_ctd_sensitivity_v1.png)

## 6. Psychiatric association

The associations are concentrated rather than spread. The 10 strongest Open Targets associations sit on 5 genes, which is the clustering this section describes. Where GWAS Catalog agrees with Open Targets, it marks a genome-wide significant psychiatric or neurological hit at p <= 1e-8; where it does not, the row is marked no record. Of the differentially expressed genes, 10 carry a genome-wide significant GWAS hit. The score is Open Targets' own aggregate of its evidence types; it is not an effect size and not a probability, and the report says so once.

![Figure 13. The figure shows Open Targets psychiatric and neurological association scores beside the GWAS Catalog association count per gene. It cannot show causation or that exposure to any of the 5 compounds moves disease: Open Targets scores aggregate published evidence; genes with no record are drawn grey as NA, not zero.](experiment/fig_02_psychiatric_landscape.png)

**Table 4: strongest psychiatric and neurological gene-disease associations.** Copied row for row from `report_facts.md`. Gene, disease, Open Targets overall score, whether the GWAS Catalog holds a genome-wide significant association for that gene, and one PubMed ID. The table gives the strongest associations; Figure 13 gives the most frequent diseases; the two are different cuts of the same extract and do not hold the same diseases.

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

## 7. Interindividual variation

![Figure 14. The figure shows how many natural variants UniProt annotates for each protein, and how many carry a clinical significance. It cannot show any individual's risk or how a frequency translates into a dose: the frequencies come from the cohorts UniProt cites, which are not a sample of this project's population.](experiment/fig_03_variability.png)

![Figure 15. The figure shows the share of non-reference CPIC alleles for 5 CYP enzymes across 9 population groups. It cannot show how many people are slow metabolisers: allele function was not joined here, so a non-reference allele may be normal, decreased, increased or uncertain in function.](experiment/fig_13_cpic_populations_v1.png)

**Table 5: clearance protein variation.** Per enzyme, annotated variants, clinically significant variants, and variants with a reported frequency, from `report_facts.md`.

| enzyme | annotated variants | clinically significant | with a reported frequency |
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

## 8. Attempts and corrections

**Table 6: corrections that changed an answer.** One row per correction from `report_facts.md`, columns: what was tried, what came out, what changed because of it. No row of the model's own.

| what was tried | what came out | what changed because of it |
|---|---|---|
| Counting every PubChem record marked Active for a compound as one kind of evidence. | The same word covered inhibition of an enzyme, a change in how much enzyme a cell makes, and receptor activation. | The records were split by endpoint role and the proposed pair changed, because the pair that looked best had two inhibitors in it and no substrate. |
| Ranking the 10 pairs by how much evidence each had. | All 3 methods route a compound to its genes through CTD alone, so all 3 measure CTD's coverage as much as the pair. | Every rank was withdrawn. The 3 methods are reported as positions, and the combination is chosen on mechanism instead. |
| Counting shared genes on gene symbols. | Symbols pool species, and the count for the proposed pair fell from 7 to 2 when the join was redone on human Entrez identifiers. | All 10 pairs were recounted, and the shared-gene count moved from the evidence for the pair to the evidence against it. |
| Reading the enrichment of the differentially expressed genes as a result about depression. | 7 of the 24 genes are Y-linked, and the enrichment mostly disappeared when they were removed. | The Y-linked genes are reported separately throughout, as a marker of sex rather than of exposure. |
| Matching the INCB controlled-substance lists to the metabolism tables. | 3 substances of 373 matched, because one list is narcotics and the other is approved medicines. | The drug panel was rebuilt from WHO ATC class N, and the failed match is reported rather than dropped. |
| Searching the trial registry for the compound names. | "permethrin" matched inside "alpha-cypermethrin", so nets carrying a different pyrethroid were counted as permethrin trials. | Compound matching is bounded on both sides, and the human co-exposure counts were recounted. |
| Treating a trial registry search as a search for the chemicals. | Nets are registered under a product name, with the chemicals inside the intervention description, so the proposed pair looked as though it had no human co-exposure record at all. | A second pass searches product names and quotes the registry's own sentence, and the proposed pair's co-exposure trials were found. |
| Scoring the docking of both enzymes. | Re-docking the crystal ligand reproduced the pose for CYP2C19 but not for CYP3A4. | The CYP3A4 scores were withdrawn from the argument and the failure is reported as a limit of the method. |
| Naming a file as the source of a table that the writing step is forbidden to read. | The model did not stop. It filled the table from what it could reach and the rows happened to be right, which is worse than wrong, because nothing checked them. | The rows were moved into this fact sheet, inside the reading list. A source a model cannot open is not a source: it is an invitation to invent, and the invention is fluent. |
| Reading PXR activation as support for the proposed pair. | Every one of the 5 compounds is active at the human PXR reporter. | The evidence is reported as measured rather than cited, and in the same breath as not telling the compounds apart. |

The corrections that changed an answer are the assay-role split, the withdrawal of the ranking, and the shared genes being recounted on the human join. For each, what changed is stated: the pair that looked best had two inhibitors and no substrate, so the split changed the proposed pair; all 3 methods route through CTD, so every rank was withdrawn and the combination is chosen on mechanism; the shared-gene count for the proposed pair fell from 7 to 2 on the human Entrez join, so the count moved from support to counter-evidence. The CTD sensitivity test belongs to section 5, where it limits the comparison; it is named here only as one of the checks that were run, without its numbers.

## 9. Limitations

**Table 7: caveats that changed an answer.** One row per caveat from `report_facts.md`, columns: `#`, caveat, what it affects. The number in the `#` column is written as C1, C2 and so on, keeping the number the fact sheet gives it. Cut each to one sentence.

| # | caveat | what it affects |
|---|---|---|
| C3 | PXR activation induces CYP3A4 while piperonyl butoxide inhibits it; the two act in opposite directions, so the net effect of a mixture depends on exposure order and ratio and is not predicted here. | section 4 and section 5 |
| C5 | 7 of the 24 genes are Y-linked and track sex rather than exposure; results are reported with and without them. | section 2 and section 6 |
| C8 | In the combination table, the shared-CYP axis counts a link that rests either on an assay record or on at least 3 indexed Europe PMC articles; among the 5 study compounds only piperonyl butoxide has CYP assay records, so every pyrethroid-CYP link is from literature. | section 4 and section 5 |
| C9 | Two CTD counts must never be swapped: a gene is one distinct Entrez gene id, and a record is one row of CTD's export; for human records the two differ, for example permethrin 385 genes behind 450 records. | section 2 and section 5 |
| C10 | CTD's export is cross-species; of 14,234 rows only 692 are Homo sapiens; joining genes by symbol rather than by Entrez id merges human ABCB1 with mouse Abcb1b, so genes are joined on identifier everywhere. | section 3 and section 5 |
| C11 | CTD coverage per compound is very uneven; a pair can reach a high axis count on a single shared gene, so the shared-gene count is always reported beside the axis count. | section 5 |
| C12 | Reactome pathways nest inside one another, so method 3 counts shared pathways after collapsing every significant Reactome pathway to its top-level pathway; that leaves 6 of the 10 pairs at the same position, reported as a tie, and KEGG pathways are not collapsed because the KEGG extract carries no parent-child relation. | section 4 and section 5 |
| C13 | A PubChem Active record is Active against the question its own assay asked; 126 of 292 records come from inhibition assays, 88 from hepatocyte gene-expression assays, 62 from receptor agonism assays; never add them. | section 4 and section 5 |
| C17 | Both sides of the proposed pair have induction records on CYP3A4, not only the synergist; permethrin is Active in 1 and Inactive in 3, and piperonyl butoxide is Active in 4. | section 5 |
| C20 | The two docking targets are not comparable with each other; CYP3A4 (PDB 3NXU, 2.00 A) and CYP2C19 (PDB 4GQS, 2.87 A) are different structures with different box volumes, and AutoDock Vina's score is not calibrated between targets. | section 4 |
| C23 | Removing CTD does not leave a second measurement of the same thing; every pair ties under all 3 methods and the gene counts collapse, so the comparison is a property of one database's coverage. | section 5 |
| C36 | PXR activation does not tell the 5 compounds apart; every one of them is active at the human PXR reporter, so "both activate PXR" is true of any pair here and is not a reason to choose one. | section 4 and section 5 |

What would settle the question is an experiment with 3 features: a concentration-response design, human hepatocytes dosed with the mixture, and genotyped donors. That would measure the direction and size this project could not, and would join the allele frequencies to function. The build ran 18 steps and 18 came back ok. Of the tracked outputs, 29 came back byte-identical and 0 changed. Docking is deliberately outside this check: it calls an external binary whose output depends on the build and the processor, so the procedure is fixed and written down in `experiment/docking_log_v1.md` but the bytes are not promised. Expression Atlas and the cancer atlases (TCGA/GDC/cBioPortal) were covered in the course and are not used here. Each of the 7 cited papers was read including the result it is cited for; Europe PMC returned 940 articles across 122 queries, and those hit counts are reported as published attention and not as support, because a citation count is not evidence strength.

## 10. References

1. Wang JS, Wen X, Backman JT, Taavitsainen P, Neuvonen PJ, Kivistö KT. Midazolam alpha-hydroxylation by human liver microsomes in vitro: inhibition by calcium channel blockers, itraconazole and ketoconazole. Pharmacology & toxicology. 1999;85: 157-161. PMID 10563513. DOI 10.1111/j.1600-0773.1999.tb00085.x.
2. Donahue SR, Flockhart DA, Abernethy DR, Ko JW. Ticlopidine inhibition of phenytoin metabolism mediated by potent inhibition of CYP2C19. Clinical pharmacology and therapeutics. 1997;62: 572-577. PMID 9390115. DOI 10.1016/s0009-9236(97)90054-0.
3. Scollon EJ, Starr JM, Godin SJ, DeVito MJ, Hughes MF. In vitro metabolism of pyrethroid pesticides by rat and human hepatic microsomes and cytochrome p450 isoforms. Drug metabolism and disposition: the biological fate of chemicals. 2009;37: 221-228. PMID 18948380. DOI 10.1124/dmd.108.022343.
4. Yang D, Wang X, Chen YT, Deng R, Yan B. Pyrethroid insecticides: isoform-dependent hydrolysis, induction of cytochrome P450 3A4 and evidence on the involvement of the pregnane X receptor. Toxicology and applied pharmacology. 2009;237: 49-58. PMID 19249324. DOI 10.1016/j.taap.2009.02.012.
5. Lavado R, Li J, Rimoldi JM, Schlenk D. Evaluation of the stereoselective biotransformation of permethrin in human liver microsomes: contributions of cytochrome P450 monooxygenases to the formation of estrogenic metabolites. Toxicology letters. 2014;226: 192-197. PMID 24548679. DOI 10.1016/j.toxlet.2014.02.005.
6. Hedges L, Brown S, MacLeod AK, Vardy A, Doyle E, Song G, Moreau M, Yoon M, Osimitz TG, Lake BG. Metabolism of deltamethrin and cis- and trans-permethrin by human expressed cytochrome P450 and carboxylesterase enzymes. Xenobiotica; the fate of foreign compounds in biological systems. 2019;49: 521-527. PMID 29779438. DOI 10.1080/00498254.2018.1474283.
7. Hedges L, Brown S, Vardy A, Doyle E, Yoon M, Osimitz TG, Lake BG. Metabolism of deltamethrin and cis- and trans-permethrin by rat and human liver microsomes, liver cytosol and plasma preparations. Xenobiotica; the fate of foreign compounds in biological systems. 2019;49: 388-396. PMID 29537356. DOI 10.1080/00498254.2018.1451011.
