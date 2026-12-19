# A shared clearance route links pyrethroid insecticides to psychotropic drug metabolism: an integration of 18 public databases

## Abstract

The brief asked for one combination of the study compounds and for the reason a combined exposure is worth examining. 18 public databases were integrated around 24 differentially expressed genes from a blood transcriptome of major depressive disorder, joined on stable identifiers rather than on names. Piperonyl butoxide is a measured inhibitor of CYP3A4, permethrin carries no inhibition record at that enzyme and published biotransformation work places it on the substrate side, and the 2 compounds are used on people together in registered trials. No database used here holds the 2 compounds measured together, so no additive, synergistic or antagonistic classification was made, and the direction and size of any combined effect are not measured here.

## 1. Summary

Pyrethroid insecticides and nervous-system drugs meet in the liver rather than in the brain. Both reach the nervous system, both are cleared by the cytochrome P450 family, and people differ in that family. The study compounds are permethrin, piperonyl butoxide (PBO, a synergist rather than an insecticide), deltamethrin, bifenthrin and prallethrin.

The gene set comes from GSE251778, a blood transcriptome of major depressive disorder. The disease side of the question is therefore measured in people, and the chemical side is assembled from curated records. This report asks which pair of these compounds shares a clearance route, and what a combined exposure through that route could change.

## 2. Databases and what was extracted

**Table 1.** The 18 databases, what was taken from each, and the identifier that carried the join. A record count is the size of this project's extract, not of the database; NA means the fact sheet holds no count.

| database | what was extracted | records | identifier used | access route |
|---|---|---|---|---|
| GEO (GSE251778) | differentially expressed genes from a major depressive disorder blood RNA-seq study | 24 genes | Ensembl gene, Entrez GeneID | series matrix and count file |
| CTD | curated chemical-gene interaction records for the 5 study compounds | 4121 | Entrez GeneID, CAS number | batch query export |
| STRING v12.5 | protein interaction neighbourhoods of the seed genes | NA | STRING protein id, gene symbol | REST API at score 0.700 |
| KEGG | pathway membership for the panel genes | 44 links | KEGG gene and pathway id | REST API |
| Reactome | pathway membership and over-representation runs | 174 pathways with a top-level parent | Reactome stable id, UniProt accession | analysis service |
| Open Targets Platform | gene-disease association scores | 18376 | Ensembl gene, EFO disease id | GraphQL API |
| GWAS Catalog | reported gene-trait associations | 1707 | mapped gene symbol, EFO trait id | REST API |
| UniProt Proteins API | natural variants and population frequencies for the clearance proteins | 20963 variants | UniProt accession, dbSNP rsid | Proteins API |
| ChEMBL | activity records, curated metabolism records and ATC class N drug-enzyme pairs | 495 activity records | ChEMBL id, InChIKey | REST API |
| PubChem BioAssay | ADME assay records, classified by endpoint | 9735 | PubChem CID, AID, target GeneID | PUG REST |
| Europe PMC | indexed article counts per claim, and the abstracts read for the substrate question | 122 claims | PMID, DOI | REST API |
| CPIC | gene-drug pairs, dosing recommendations by metaboliser group and allele frequencies by population group | 2,876 allele-frequency rows | gene symbol, allele name, drug id | file download, collected separately |
| AOP-Wiki | adverse outcome pathways and their chemical stressors; the gene match returned 1 row, and that gene is not one of the 24, so AOP-Wiki holds no record for any of the 24 and contributes at the compound level as a stressor listing | 598 pathways | AOP id, stressor id | REST API |
| Enrichr / LINCS | enrichment of the differentially expressed gene set against chemical perturbation libraries | NA | gene symbol, library term | REST API |
| ClinicalTrials.gov | registered human trials that name one of the 5 compounds as an intervention | 95 studies | NCT id, intervention name | REST API v2 |
| ClinPGx | pharmacogenomic chemical records and the clinical annotations held for CYP3A4 | 69 CYP3A4 annotations | ClinPGx accession, gene symbol | REST API |
| EPA CompTox / ToxCast (InvitroDB) | high-throughput screening endpoints for the 5 compounds, including the human PXR reporters and the CYP expression panels | 5100 endpoints | DTXSID, assay endpoint name | dashboard API |
| RCSB PDB | the 2 crystal structures the docking ran against, 3NXU (CYP3A4) and 4GQS (CYP2C19) | NA | PDB id | file download |

![Figure 1. Which of the databases holds a record for each of the 24 differentially expressed genes, and how many records. A grey cell is "no record", which is not a measurement of zero, and an empty row means the database contributes at the compound level.](experiment/fig_01_db_coverage.png)

Open Targets, UniProt and Europe PMC hold a record for every gene; CTD, STRING, KEGG and Reactome cover much less of the set. A record count measures curation, not effect size and not exposure. 7 of the 24 genes are Y-linked and are kept separate from this point on.

![Figure 2. The same Reactome over-representation run on all 24 genes and again on the 17 that are not Y-linked. The pathway count at FDR < 0.05 falls from 49 to 5, so sex was carrying the enrichment.](experiment/fig_14_y_confound_v1.png)

The immediate-early pathways carried by EGR3, FOSB, FOSL1 and ID1 survive and get stronger, while the translation and ribosome pathways carried by EIF1AY and RPS4Y1 collapse. A pathway marked "not returned" is absent from the second run's output, which is not a non-significant FDR. The Y-linked genes separate men from women rather than cases from controls, so they are excluded from every later step.

What each source alone could give is in the second column of Table 1. GEO supplied the only measurement made in people, and CTD the chemical-to-gene links every pair comparison rests on. ChEMBL, PubChem BioAssay and EPA ToxCast supplied the assay records; the rest answer at the disease, variant, literature or compound level.

Decamethrin is not a missing compound. CTD carries deltamethrin under that name, and MeSH C017180 with PubChem CID 40585 identifies it as the same entry, so the 2 records were merged. The canonical CAS is 52918-63-5 (CID 40585, InChIKey OWZREIFADZCYQD-NSHGMRRFSA-N, stereochemistry specified) and the alternate CAS is 52820-00-5 (CID 2982, InChIKey OWZREIFADZCYQD-UHFFFAOYSA-N, stereochemistry not specified). The merge is a statement about database curation, not a statement that the 2 are chemically identical, and this project did not check whether the stereoisomers differ in activity.

Cypermethrin is not a study compound. The Enrichr libraries (LINCS, DrugMatrix, TG-GATEs) were queried and returned no entry; CTD, KEGG, PubChem and ChEMBL were not queried for it, which is NA and not zero. It does appear in the AOP-Wiki stressor list.

Part of the collection ran on a machine whose network allowed only EBI-hosted services. CPIC and the other hosts outside that allowance were collected separately, which is why Table 1 names an access route for each.

## 3. How the data were linked

![Figure 3. How the databases were joined, with the identifier that carried each join and the number of rows that passed through it. Every arrow is a join a database records, which is why no dotted edge appears.](experiment/fig_05_integration_map.png)

The figure cannot show that the joined rows agree with each other, or that any link is causal. A row count is the size of this project's extract, not the size of the database.

![Figure 4. How many Europe PMC records each claim of the chain returns, grouped by kind of claim. A bar at zero means the search returned nothing, not that the claim was tested and refuted.](experiment/fig_06_literature_support.png)

A hit count measures how much has been published on a phrase, not whether the claim is correct, and the same article can be counted under 2 claims. No number in this report leans on a hit count.

The blood transcriptome is the hub, not the chemicals. GSE251778 fixes the gene set, and every other database is asked what it holds about those genes or about the compounds that reach them. Genes join on Entrez GeneID, with Ensembl gene as the bridge from the expression table. Proteins join on UniProt accession, chemicals on CAS number and PubChem CID, pathways on KEGG and Reactome stable ids, and literature on PMID. The identifier used at each join is the fourth column of Table 1.

Genes are never joined on symbol. CTD's export is cross-species, and a symbol join merges human ABCB1 (5243) with mouse Abcb1b (18669), so every human claim uses the human subset of the export.

One join was hard. The deltamethrin CAS in CTD did not match the CAS this project started from, and the discrepancy is recorded in the search log. It was resolved through MeSH C017180 and PubChem, not by trusting either name, and the merge is written out in section 2.

One join failed. The INCB controlled-substance lists were matched against ChEMBL's curated metabolism table, and 3 of 373 substances had a metabolism record. The 2 sets barely overlap because ChEMBL curates metabolism for compounds studied as drugs, while the INCB lists are a legal schedule. The drug panel therefore comes from the WHO ATC class N set instead. The INCB count was read by hand from PDF lists rather than extracted, so it is weaker evidence than its neighbours.

## 4. Mechanism and measurements

The chain has 3 steps, and only the first and the last are measured here. The compounds activate the pregnane X receptor (PXR, gene NR1I2), and all 5 compounds are Active at the human PXR reporter. PXR induces CYP3A4, CYP2B6, CYP2C9 and ABCB1, a step reported from the STRING neighbourhood rather than measured here. Piperonyl butoxide inhibits CYP3A4, and nervous-system drugs are cleared by the same isoform.

Induction and inhibition pull in opposite directions on one enzyme. PXR activation raises CYP3A4 while the synergist lowers it, the ranges overlap, and the net direction of a mixture is not predicted.

![Figure 5. Every PXR and CYP3A4 concentration ChEMBL and EPA ToxCast hold for these compounds, one marker per record, with the receptor species in the marker shape and the kind of measurement in the colour. The shared axis is for reading the ranges together, not for ordering them.](experiment/fig_15_pxr_cyp_measurements_v1.png)

The individual concentrations, with the species and the kind of measurement for each record, are in Figure 5. A qHTS potency, a binding AC50 and an enzyme IC50 are 3 different experiments on one axis, so one marker is not a stronger effect than another.

![Figure 6. Which ATC class N drugs ChEMBL records as cleared by the enzymes this argument runs through, and how many enzymes each drug has on record. Alprazolam, modafinil and haloperidol sit on CYP3A4.](experiment/fig_04_mechanism_chain.png)

The bar counts curated metabolism records, so a longer bar means the drug was studied against more enzymes, not that it is more affected.

![Figure 7. How many PubChem ADME records each compound has in each kind of assay, with Inactive and Inconclusive kept in view. "Active" is a different claim in each panel, so the panels may not be added together.](experiment/fig_12_assay_roles_v1.png)

The 292 PubChem ADME records split by endpoint into 126 inhibition, 88 gene-expression and 62 receptor records. Against CYP3A4 the synergist is Active in 7 of 7 inhibition records and permethrin in 0 of 4, which makes their roles different; bifenthrin's CYP3A4 Actives are mostly induction. Each panel pools every target gene and counts records rather than potencies.

Substrate status is measured nowhere in this project. The only screen whose title mentions substrates reports one outcome and cannot be split into inhibition and substrate turnover. ChEMBL's curated metabolism tables hold no record for any of the 5 compounds, and ToxCast reads how much enzyme a cell makes, which is induction.

The docking is the one calculation this project ran itself. 8 ligands, the 5 study compounds and 3 controls, went into human CYP3A4 (PDB 3NXU) and CYP2C19 (PDB 4GQS) by the same procedure, 3 runs each. CYP2C19 is there because Hedges et al., 2019 measured the highest intrinsic clearance of permethrin and deltamethrin at it, not at CYP3A4 [14]. The values are *predicted* by a scoring function against a rigid receptor, not measured.

Re-docking decides what each enzyme licenses. At CYP2C19 the top pose landed 0.69 A from the crystal pose in 3 of 3 runs. At CYP3A4 it landed 5.79 to 5.81 A away in 0 of 3 runs, so those scores are not interpreted, neither as an ordering nor as a screen. That failure is the result for CYP3A4, and any statement about entering an active site is made for CYP2C19 alone.

![Figure 8. How the 5 study compounds and 3 controls score against each other inside CYP3A4, and separately inside CYP2C19, with the spread left by the stochastic search. The positive controls are ketoconazole for CYP3A4 (IC50 0.12 uM, reference 15) and ticlopidine for CYP2C19 (Ki 3.7 uM, reference 16), with D-glucose as the single weak negative control. The 2 panels may not be compared with each other: different structures, different boxes, and an uncalibrated score.](experiment/fig_10_docking_two_enzymes_v1.png)

The figure cannot show which enzyme binds a compound more tightly. Compare compounds inside one enzyme only.

![Figure 9. How much of the docking score is accounted for by molecular size, and where the compounds with measured inhibition sit against that trend: the score tracks heavy-atom count at both enzymes (r = -0.89 and r = -0.84), and those compounds do not sit where their measured potency would put them. The line is a least-squares trend through 8 points, not a model.](experiment/fig_11_docking_score_vs_size_v1.png)

Where a measured assay and a docking score disagree, the measurement wins.

**Table 3.** Docking summary, mean of 3 runs per ligand per enzyme. Re-docking RMSD: CYP2C19 0.69 A in 3 of 3 runs, CYP3A4 5.79 to 5.81 A in 0 of 3 runs, so the CYP3A4 column is reported and not interpreted. The haem iron is modelled as an ordinary atom, so the azole control is scored for shape rather than for coordination.

| enzyme | ligand | role | mean score (kcal/mol) | spread over 3 runs |
|---|---|---|---|---|
| CYP3A4 | bifenthrin | study compound | -10.12 | 0.17 |
| CYP3A4 | deltamethrin | study compound | -9.03 | 0.08 |
| CYP3A4 | permethrin | study compound | -9.08 | 0.94 |
| CYP3A4 | piperonyl butoxide | study compound | -7.03 | 0.18 |
| CYP3A4 | prallethrin | study compound | -8.19 | 0.02 |
| CYP3A4 | ketoconazole | positive control | -10.45 | 0.13 |
| CYP3A4 | ticlopidine | positive control | -7.93 | 0.02 |
| CYP3A4 | D-glucose | negative control | -5.28 | 0.01 |
| CYP2C19 | bifenthrin | study compound | -10.32 | 0.02 |
| CYP2C19 | deltamethrin | study compound | -9.84 | 0.07 |
| CYP2C19 | permethrin | study compound | -10.12 | 0.03 |
| CYP2C19 | piperonyl butoxide | study compound | -6.93 | 0.11 |
| CYP2C19 | prallethrin | study compound | -8.67 | 0.03 |
| CYP2C19 | ketoconazole | positive control | -10.16 | 0.03 |
| CYP2C19 | ticlopidine | positive control | -7.85 | 0.03 |
| CYP2C19 | D-glucose | negative control | -5.31 | 0.33 |

## 5. The proposed combination and its limits

The proposed combination is permethrin + piperonyl butoxide. Piperonyl butoxide is a measured inhibitor of CYP3A4, Active on every inhibition endpoint tested there, over the range 0.0453 to 3 uM. Permethrin has no inhibition record at that enzyme, which puts it on the substrate side, where the measured biotransformation work places it as well: recombinant human CYP3A4 catalyses permethrin biotransformation, and inhibiting CYP slows it [17]. The 2 are used on people together in registered studies, so the shared enzyme is not only a shared route on paper. The two compounds act on the same enzyme, so a combined exposure could change clearance; the direction and size are not measured here.

The human co-exposure evidence is 3 registered studies. In NCT02288637, a factorial trial of a treated net, the registry's own sentence reads: "Olyset Plus is a LLIN containing the pyrethroid permethrin and the synergist piperonyl butoxide PBO as the active ingredients (AI).The LLIN can withstand repeated washing and retains efficacy over years of use". Its primary outcome is malaria, so it measures nothing about the clearance enzymes, and it shows only that the 2 compounds are used on people together. A treated net is skin and airway contact during sleep, which is neither oral nor systemic dosing, and no dose to a person is recorded in those records. A registered study of another pyrethroid with the same synergist also exists (NCT04566510), as context rather than as a candidate combination.

The reason for this pair is the split of roles and the real co-exposure. It is not the pair's position under any method, and it is not PXR activation.

![Figure 10. How the 5 compounds' human gene sets overlap, how much of each set is private to one compound, and which pairs share nothing at all. Set size follows CTD's coverage, so an intersection size is not the strength of a relationship.](experiment/fig_16_gene_set_overlap_v1.png)

The sets overlap very little, and the proposed pair's own column is among the smallest. The 2 pairs with no shared gene are a gap in the records rather than a measured absence, and the exact counts are in the figure and in Table 2.

![Figure 11. The 10 pairs under 3 methods, showing that the position of a pair depends on the method. All 3 methods reach their nodes through CTD, so the axis is position only.](experiment/fig_08_method_comparison_v1.png)

The 3 methods are shared gene count, Jaccard similarity and shared pathway count, and all of them route the chemical to its nodes through CTD alone, so none of them carries an ordering. A pair's position changes by up to 5 places between the methods. Under method 3, 6 of the 10 pairs tie, because the Reactome pathways were collapsed to their top-level pathways, and a tie is written as a tie. The proposed pair sits at positions 7, 8 and 4, and it is in no method's top 3 positions.

**Table 2.** Pairs are listed alphabetically; the order carries no ranking. The bold row marks the pair this section proposes on mechanistic grounds, which is not a first place. The shared-gene column is the human Entrez join, which is the number method 1 uses; the symbol-join panel count beside it pools species over the 45-gene study panel and is shown only for contrast.

| compound A | compound B | evidence axes (n/5) | shared CYP isoform | shared genes (human Entrez join) | symbol-join panel count, species pooled | position m1 / m2 / m3 |
|---|---|---|---|---|---|---|
| bifenthrin | deltamethrin | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 7 | 3 | 3 / 2 / 2 |
| bifenthrin | permethrin | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 17 | 4 | 2 / 5 / 2 |
| bifenthrin | piperonyl butoxide | 5/5 | ABCB1; CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 0 | 2 | 9 / 9 / 4 |
| bifenthrin | prallethrin | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 4 | 1 | 5 / 1 / 4 |
| deltamethrin | permethrin | 5/5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 22 | 14 | 1 / 3 / 1 |
| deltamethrin | piperonyl butoxide | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP3A4 | 1 | 5 | 8 / 6 / 4 |
| deltamethrin | prallethrin | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP3A4 | 3 | 1 | 6 / 4 / 4 |
| **permethrin** | **piperonyl butoxide** | **5/5** | **CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4** | **2** | **7** | **7 / 8 / 4** |
| permethrin | prallethrin | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 5 | 1 | 4 / 7 / 4 |
| piperonyl butoxide | prallethrin | 5/5 | CYP1A2; CYP2B6; CYP2C9; CYP2D6; CYP2E1; CYP3A4 | 0 | 1 | 9 / 9 / 10 |

The counter-examples follow, and none of them is softened. The shared-gene count is one of them rather than support: the pair shares 2 human genes on the Entrez join, fewer than any pyrethroid-pyrethroid pair. PXR activation is another, because it is true of every compound here. The induction evidence became measured rather than cited at the moment it lost the power to discriminate, and both of those are true.

Both sides of this pair carry CYP3A4 induction records, not only the synergist. Piperonyl butoxide is Active in 4 hepatocyte gene-expression records at 2.09 to 3.66 uM beside its inhibition records, and permethrin is Active in 1 and Inactive in 3 of the same kind. Inhibition lowers enzyme activity and induction raises it, the ranges overlap, and nothing here says which dominates.

The remaining counter-examples are set out below, beside the records they come from.

| counter-example | what the records say | what it limits |
|---|---|---|
| The shared-gene count is small, and it is a counter-example | On the human Entrez join the pair shares 2 genes, CYP1A1 and CYP1A2, one of them resting on a single PMID; that is fewer than any pyrethroid-pyrethroid pair, and it is the largest of the 4 pyrethroid-synergist pairs only because those are small | The pair was chosen on mechanism, not on this count |
| The larger count of 7 is a different measurement | It comes from a join on gene symbol with no species filter, afterwards cut to the 45-gene panel, which is the join this project says it does not use | It may never be called a human shared-gene count |
| PXR activation does not discriminate | All five compounds are Active at the human PXR reporter in ToxCast, so "both activate PXR" is true of any pair that could be formed here | PXR is not a reason to choose this pair, and it is not used as one |
| Substrate status is not measured in this project | No assay collected here tests it, and ChEMBL's curated metabolism tables hold no record for any of the 5 compounds | One leg of the argument is indexed literature rather than assay |
| Pyrethroids induce CYP3A4 themselves | Every pyrethroid tested except tetramethrin induced CYP3A4 in primary human hepatocytes, with induction inversely correlated with hydrolysis rate and positively correlated with PXR activation [19] | The published work points against a one-way inhibition story |
| CYP3A4 is not permethrin's main route | The enzyme-by-enzyme measurement puts the highest intrinsic clearance at CYP2C19, with CYP2B6 also ahead [14]; microsomal work reports oxidative clearance without naming the isoform [18] | The shared route is real and secondary |
| Carboxylesterase may be the main human route | In human liver, deltamethrin and trans-permethrin are metabolised mainly by CES enzymes, and only cis-permethrin by both CYP and CES [20] | Inhibiting CYP3A4 leaves a clearance route open, which limits what a synergist can do |
| The isomer is not resolved here | This project's CTD and PubChem extracts do not distinguish cis- from trans-permethrin | No measured record here can be assigned to one isomer |
| The position under all 3 methods | The pair sits at 7, 8 and 4, and in no method's top 3 positions | The pair was not chosen on position |
| Bifenthrin was left out on role, not on Inactive records | Bifenthrin has a CYP3A4 inhibition record of its own | Its role would overlap the synergist's rather than complement it |

![Figure 12. The same 10 pairs when the chemical-to-gene link is taken from PubChem BioAssay instead of CTD. Every position on the right is shared with other pairs, so a line that rises has not been promoted.](experiment/fig_09_ctd_sensitivity_v1.png)

The gene counts collapse when CTD is removed, permethrin from 385 genes to 10, and every pair ends up tied under all 3 methods. The figure cannot show which node set is the better description of the chemistry; it measures dependence on one database, and the comparison turns out to be a property of that database's coverage.

The evidence for this combination is all pharmacokinetic. The course question is about neurotoxicity, and the link from a shared clearance route to a larger neurotoxic effect is a hypothesis this project did not measure. No database used here holds the 2 compounds measured together, so no additive, synergistic or antagonistic classification was made.

## 6. Psychiatric association

![Figure 13. For each gene, the Open Targets association score with psychiatric and neurological disease, beside the number of GWAS Catalog associations reported for the same gene. Genes with no record are drawn grey as NA, not as zero.](experiment/fig_02_psychiatric_landscape.png)

The associations cluster on a few genes rather than spreading across the set. The figure cannot show causation, or that exposure to any of the 5 compounds moves these diseases: Open Targets scores aggregate published evidence of many kinds, so a high score can rest on the same literature twice.

**Table 4.** What the fact sheet holds for the disease side. The per-gene association scores and the strongest gene-disease pairs are not listed in the fact sheet, so they are not stated here; they are drawn in Figure 13.

| source | what was counted | value |
|---|---|---|
| Open Targets | gene-disease association rows, all diseases | 18376 |
| Open Targets | rows whose disease name matches a neurological or psychiatric term | 1410 |
| GWAS Catalog | reported gene-trait association rows | 1707 |
| GWAS Catalog | the neurological and psychiatric subset | 141 |
| GWAS Catalog | associations at p <= 1e-8 | 1529 |
| Europe PMC | claims in the gene-psychiatric group, all with at least one indexed paper | 24 of 24 |

GWAS Catalog agrees with Open Targets on the genes that carry most of the psychiatric signal, and it holds no association at all for a few genes that Open Targets scores. Agreement between the 2 is not independent confirmation, because both aggregate the same published associations. An association score and a hit count are evidence of attention, not of causation.

## 7. Interindividual variation

![Figure 14. How many natural variants UniProt annotates for each clearance protein, how many carry a clinical significance, and how the reported allele frequencies are distributed.](experiment/fig_03_variability.png)

The figure cannot show any individual's risk, or how a frequency translates into a dose. The frequencies come from the cohorts UniProt cites, which are not a sample of any population this project studied, and a variant with no reported frequency is NA rather than zero.

![Figure 15. For 5 CYP enzymes, the share of CPIC-catalogued alleles that are not the reference allele (*1) in each of 9 population groups, with 3 cells marked as having no record.](experiment/fig_13_cpic_populations_v1.png)

Allele function could not be joined here, because the CPIC export pairs function labels with diplotypes ambiguously, so the figure counts non-*1 alleles and not reduced-function ones. The figure therefore cannot show how many people clear these compounds slowly. CYP3A4 has no CPIC entry, and some population groups have no published allele frequency for some genes; those cells are marked rather than drawn as zero.

**Table 5.** Variant load per clearance protein, from UniProt.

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

The clearance route is not the same in everybody. CYP2D6 and ABCB1 carry the heaviest variant load of the proteins in Table 5, and a small part of each load carries a clinical significance. The individual CPIC allele frequencies by population group are not listed in the fact sheet, which holds the row count alone, so Figure 15 carries them. A shared route only produces a shared problem in people whose enzymes are already slow, and this project cannot say who those people are, because allele function was never joined to the frequencies.

## 8. Attempts and corrections

**Table 6.** The checks that changed an answer. Rows are taken from the attempt log; internal check identifiers and parser states are not attempts and are not listed.

| what was tried | what came out | what changed because of it |
|---|---|---|
| Counting every PubChem "Active" record for a compound-enzyme pair as one quantity | The records come from inhibition, gene-expression and receptor assays, and the same word means a different claim in each | The role split now carries the argument, the pooled figure was withdrawn, and the combination rests on an inhibitor and a substrate rather than on a total |
| Ordering the 10 pairs by shared gene count, then by Jaccard similarity, then by shared pathway count | A pair moves by up to 5 places between the methods, and only 2 pairs appear in the top 3 positions under all of them | Every ordering column was set to NA and the report describes positions only |
| Joining the pairs' gene sets on gene symbol over the 45-gene panel | A symbol join pools species and merges human ABCB1 with mouse Abcb1b | Genes are joined on Entrez GeneID, and the proposed pair's shared-gene count fell to 2, which turned that evidence into a counter-example |
| Running Reactome over-representation on all 24 differentially expressed genes | The pathway count at FDR < 0.05 fell from 49 to 5 when the 7 Y-linked genes were removed | Sex-linked genes are reported separately and excluded from every later step |
| Matching the INCB controlled-substance lists against ChEMBL's curated metabolism table | 3 of 373 substances had a metabolism record | The drug panel was taken from the WHO ATC class N set instead, and the failed match is reported rather than dropped |
| Searching ClinicalTrials.gov for compound names | A search hit matches the name anywhere in a record, and "permethrin" is a substring of "alpha-cypermethrin" | Every hit was opened and split into intervention matches and text-only matches, and compound matches are bounded on both sides |
| Reading a product's composition from its brand name | A brand does not state a composition | Only the registry's own intervention sentence is quoted, and it is stored verbatim |
| Re-docking the co-crystal ligand into its own site at both enzymes | CYP2C19 passed at 0.69 A, CYP3A4 failed at 5.79 to 5.81 A | CYP3A4 docking scores are reported as a limit of the method and are not interpreted |
| Rebuilding the chemical-to-gene link from PubChem BioAssay instead of CTD | Every pair ties under all 3 methods and the gene counts collapse | The comparison is reported as a property of CTD's coverage, in section 5 |

The corrections that changed an answer are the assay-role split, the withdrawal of the ordering and the recount of the shared genes on the human join. The first changed what the combination argument is made of, because an inhibition record and an induction record stopped being one number. The second removed every ordering from the report and left positions in its place. The third moved the shared-gene count from the supporting side of the argument to the counter-example side. The CTD sensitivity test was also run; its numbers belong to section 5, where they limit the comparison. This section is a record of checks, not an apology for them.

## 9. Limitations

**Table 7.** Every caveat the fact sheet records, with the part of the report it shakes.

| # | caveat | what it affects |
|---|---|---|
| C1 | The PXR activation records come from human and rat assays, and the per-compound counts must be reported as they are. | the PXR step in section 4 |
| C2 | A qHTS Potency and an enzyme IC50 are different measurements and may not be put on one scale. | Figure 5 and every concentration range |
| C3 | PXR activation induces CYP3A4 while the synergist inhibits it, so the net effect of a mixture depends on exposure order and ratio. | the direction of the proposed effect |
| C4 | GSE251778 is a blood transcriptome of major depressive disorder, not of pyrethroid exposure. | the gene set that anchors every join |
| C5 | 7 of the 24 genes are Y-linked and track sex rather than exposure. | the enrichment in section 2 |
| C6 | The INCB lists and ChEMBL's curated metabolism table barely overlap, so the drug panel came from WHO ATC class N. | the drug panel in Figure 6 |
| C7 | Association scores, hit counts and record counts are evidence of attention, not of causation. | sections 3 and 6 |
| C8 | The shared-CYP axis counts a link resting either on an assay record or on indexed articles, and only the synergist has CYP assay records, so every pyrethroid-CYP link is literature. | the axis column of Table 2 |
| C9 | A gene is one distinct Entrez id and a record is one row, and the 2 differ for every compound. | every count called a gene count |
| C10 | CTD's export is cross-species, so a count that pools species is not a human result. | the shared-gene counts in section 5 |
| C11 | CTD coverage per compound is very uneven, so a pair can reach a high axis count on one shared gene. | the axis count beside the shared-gene count |
| C12 | Method 3 collapses nested Reactome pathways to their top level, which leaves 6 of the 10 pairs tied; KEGG pathways are not collapsed, because the extract carries no parent-child relation. | the method comparison in Figure 11 |
| C13 | A PubChem Active record is Active against its own assay's question, and inhibition, induction and receptor records may never be added. | the role split in Figure 7 |
| C14 | Substrate status is not measured in this project, so the substrate leg rests on indexed literature alone. | the substrate leg of the combination |
| C15 | Piperonyl butoxide has induction records on the enzyme it inhibits, over overlapping concentration ranges, and nothing here says which dominates. | the inhibition evidence in section 5 |
| C16 | CYP3A4 is not permethrin's main clearance route; the highest intrinsic clearance is at CYP2C19. | the shared route the combination argues for |
| C17 | Both sides of the proposed pair have CYP3A4 induction records, not only the synergist. | the role split that selects the pair |
| C18 | In humans the main route may be carboxylesterase rather than a CYP, and the route depends on an isomer this project's extracts do not distinguish. | the limit on what inhibiting CYP3A4 could do |
| C19 | The docking scores are predicted by a scoring function against a rigid receptor, not measured. | every docking statement |
| C20 | The 2 docking targets are not comparable with each other. | Figure 8 and Table 3 |
| C21 | The haem iron is treated as an ordinary atom, so the azole positive control is scored for shape rather than for coordination. | the CYP3A4 control score |
| C22 | 3 runs measure the stochastic search, not the chemistry, and one decoy is a weak negative control. | the spread column of Table 3 |
| C23 | Removing CTD does not leave a second measurement of the same thing, and a pair that rises to a shared position has not been promoted. | the sensitivity result in Figure 12 |
| C24 | The INCB substance count was read by hand from PDF lists rather than extracted. | the failed join in section 3 |
| C25 | The figure notes are wording, not data; where they and the fact sheet disagree, the fact sheet is right. | the sentence under each figure |
| C26 | A search hit is not a trial of the compound, so only intervention matches are quoted. | the trial counts |
| C27 | COMPLETED is a status, not a publication, and most completed studies here have posted no result. | the co-exposure evidence |
| C28 | No registered trial is not no risk: 3 of the 5 compounds are pesticides that nobody would register a trial of. | the reading of a zero trial count |
| C29 | CPIC and ClinPGx share curators and primary literature, so they count as one line of evidence. | sections 2 and 7 |
| C30 | Expression Atlas and TCGA/GDC/cBioPortal were covered in the course and were not used here; the report does not claim they held nothing. | the database list |
| C31 | ToxCast is cell-based screening: an AC50 is a concentration in a well, and an active CYP3A4 record there is induction. | the induction evidence in sections 4 and 5 |
| C32 | ToxCast panel sizes differ between compounds, so a larger count of active records can be a larger panel. | comparisons across compounds |
| C33 | A treated net is not a dose: the co-exposure records are bed-net trials measuring malaria, with no dose to a person recorded. | the human co-exposure leg |
| C34 | A product name is not a composition, and the product terms searched are a convenience sample of synergist nets. | the registry sentence quoted in section 5 |
| C35 | "permethrin" is a substring of "alpha-cypermethrin", so every compound match in the trial searches is bounded on both sides. | the trial counts |
| C36 | PXR activation is true of all 5 compounds, so it cannot be a reason to choose a pair. | the rationale in section 5 |

The table divides into 3 kinds of limit: what was never measured, what one database is holding up, and what a predicted value may be read as. The first kind is the one that matters most here, because substrate status and the mixture itself were both unmeasured. The reproduction check reran 18 build steps and all 18 completed; 29 tracked outputs came back byte-identical and 0 changed. Docking sits outside that check, because it calls an external binary whose output depends on the build and the processor, so its procedure is fixed while its bytes are not promised. What would settle the question is a concentration-response experiment on human hepatocytes with the mixture and genotyped donors.

## 10. References

1. Gene Expression Omnibus, series GSE251778. National Center for Biotechnology Information. https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE251778. Retrieved 2026-12-17.
2. Comparative Toxicogenomics Database (CTD). MDI Biological Laboratory and NC State University. https://ctdbase.org/. Retrieved 2026-12-17.
3. STRING, version 12.5. https://string-db.org/. Retrieved 2026-12-17, required interaction score 0.700.
4. KEGG, Kyoto Encyclopedia of Genes and Genomes, and Reactome. https://www.genome.jp/kegg/ and https://reactome.org/. Retrieved 2026-12-17.
5. Open Targets Platform and the NHGRI-EBI GWAS Catalog. https://platform.opentargets.org/ and https://www.ebi.ac.uk/gwas/. Retrieved 2026-12-17.
6. UniProt Proteins API. European Bioinformatics Institute. https://www.ebi.ac.uk/proteins/api/doc/. Retrieved 2026-12-17.
7. ChEMBL. European Bioinformatics Institute. https://www.ebi.ac.uk/chembl/. Retrieved 2026-12-17.
8. PubChem BioAssay and EPA CompTox Chemicals Dashboard / ToxCast (InvitroDB). https://pubchem.ncbi.nlm.nih.gov/ and https://comptox.epa.gov/dashboard/. Retrieved 2026-12-17 and 2026-12-19.
9. Europe PMC. https://europepmc.org/. Retrieved 2026-12-17.
10. Clinical Pharmacogenetics Implementation Consortium (CPIC) and ClinPGx. https://cpicpgx.org/ and https://www.clinpgx.org/. Retrieved 2026-12-17 and 2026-12-19.
11. AOP-Wiki and Enrichr / LINCS. https://aopwiki.org/ and https://maayanlab.cloud/Enrichr/. Retrieved 2026-12-17.
12. ClinicalTrials.gov, API version 2. National Library of Medicine. https://clinicaltrials.gov/. Retrieved 2026-12-19.
13. RCSB Protein Data Bank, entries 3NXU and 4GQS. https://www.rcsb.org/. Retrieved 2026-12-19.
14. Hedges L, Brown S, MacLeod AK, Vardy A, Doyle E, Song G, Moreau M, Yoon M, Osimitz TG, Lake BG. Metabolism of deltamethrin and cis- and trans-permethrin by human expressed cytochrome P450 and carboxylesterase enzymes. Xenobiotica; the fate of foreign compounds in biological systems. 2019;49: 521-527. PMID 29779438. DOI 10.1080/00498254.2018.1474283.
15. Wang JS, Wen X, Backman JT, Taavitsainen P, Neuvonen PJ, Kivistö KT. Midazolam alpha-hydroxylation by human liver microsomes in vitro: inhibition by calcium channel blockers, itraconazole and ketoconazole. Pharmacology & toxicology. 1999;85: 157-161. PMID 10563513. DOI 10.1111/j.1600-0773.1999.tb00085.x.
16. Donahue SR, Flockhart DA, Abernethy DR, Ko JW. Ticlopidine inhibition of phenytoin metabolism mediated by potent inhibition of CYP2C19. Clinical pharmacology and therapeutics. 1997;62: 572-577. PMID 9390115. DOI 10.1016/s0009-9236(97)90054-0.
17. Lavado R, Li J, Rimoldi JM, Schlenk D. Evaluation of the stereoselective biotransformation of permethrin in human liver microsomes: contributions of cytochrome P450 monooxygenases to the formation of estrogenic metabolites. Toxicology letters. 2014;226: 192-197. PMID 24548679. DOI 10.1016/j.toxlet.2014.02.005.
18. Scollon EJ, Starr JM, Godin SJ, DeVito MJ, Hughes MF. In vitro metabolism of pyrethroid pesticides by rat and human hepatic microsomes and cytochrome p450 isoforms. Drug metabolism and disposition: the biological fate of chemicals. 2009;37: 221-228. PMID 18948380. DOI 10.1124/dmd.108.022343.
19. Yang D, Wang X, Chen YT, Deng R, Yan B. Pyrethroid insecticides: isoform-dependent hydrolysis, induction of cytochrome P450 3A4 and evidence on the involvement of the pregnane X receptor. Toxicology and applied pharmacology. 2009;237: 49-58. PMID 19249324. DOI 10.1016/j.taap.2009.02.012.
20. Hedges L, Brown S, Vardy A, Doyle E, Yoon M, Osimitz TG, Lake BG. Metabolism of deltamethrin and cis- and trans-permethrin by rat and human liver microsomes, liver cytosol and plasma preparations. Xenobiotica; the fate of foreign compounds in biological systems. 2019;49: 388-396. PMID 29537356. DOI 10.1080/00498254.2018.1451011.
