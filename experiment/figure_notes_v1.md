# Figure notes v1

One entry per figure: what comparison it shows, and what it cannot be used to say.

## fig_01_db_coverage.png

- **Shows:** which of the ten databases holds a record for each of the 24 differentially expressed genes, and how many records.
- **Cannot show:** that a gene matters. A record count is a measure of how much a database has been curated for that gene, not of effect size or of exposure. A grey cell means no record, which is not evidence of no relationship, and an empty row means the database contributes at the compound level rather than the gene level.

## fig_02_psychiatric_landscape.png

- **Shows:** for each gene, the Open Targets association score with psychiatric and neurological disease, beside the number of GWAS Catalog associations reported for the same gene.
- **Cannot show:** causation, or that exposure to any of the five compounds moves these diseases. Open Targets scores aggregate published evidence of many kinds, so a high score can rest on the same literature twice; genes with no record are drawn grey as NA, not as zero.

## fig_03_variability.png

- **Shows:** how many natural variants UniProt annotates for each clearance protein, how many carry a clinical significance, and how the reported allele frequencies are distributed.
- **Cannot show:** any individual's risk, or how a frequency translates into a dose. The frequencies come from the cohorts UniProt cites, which are not a sample of this project's population, and a variant with no reported frequency is NA, never zero.

## fig_04_mechanism_chain.png

- **Shows:** the measured activity records behind each link of the proposed chain - compound on PXR (NR1I2), PBO on CYP3A4, and the ATC class N drugs that ChEMBL records as cleared by the same enzyme.
- **Is not:** a prediction of the mixture's net direction. PXR activation raises CYP3A4 and PBO inhibits it, and nothing here measures the two together.
- **Cannot show:** neurotoxicity. Every value in this figure is a metabolism (PK) measurement. qHTS potency and IC50 are kept in separate panels because they are not the same quantity and must not be compared along one axis.

## fig_05_integration_map.png

- **Shows:** how the databases were joined - which identifier carried each join, and how many rows passed through it.
- **Cannot show:** that the joined rows agree with each other, or that any link is causal. A row count is the size of this project's extract, not the size of the database. Every arrow drawn here is a join a database records; no relation proposed by this analysis is drawn in this figure, which is why no dotted edge appears.

## fig_06_literature_support.png

- **Shows:** how many Europe PMC records each claim of the chain returns, grouped by claim.
- **Cannot show:** that a claim is true, or how strong it is. A hit count measures how much has been published on a phrase, and a bar at zero means the search returned nothing rather than that the claim was tested and refuted. The same article can be counted under two claims.

## fig_07_combination_axes.png

- **Shows:** how many distinct PubChem assays measured the clearance route each pair shares, with the pairs in alphabetical order.
- **Is not:** a ranking. The count comes from PubChem alone, so it cannot be separated from PubChem's coverage; attempt_log.md records the earlier ranked version as withdrawn.
- **Cannot show:** that any pair interacts, that the two compounds stand in the inhibitor-and-substrate relation the synergist mechanism needs, or whether a joint effect would be additive, synergistic or antagonistic. The bar pools inhibition records with gene-expression records, which are different claims; the split is in pubchem_role_summary_v1.csv. No mixture of these compounds was measured in any database used here.

## fig_08_method_comparison_v1.png

- 10 pairs plotted; retrieved 2026-12-17
- **Shows:** whether the ten chemical pairs keep the same position when the question is answered by shared gene count, by Jaccard similarity and by shared pathway count.
- **Is not:** a ranking. All three methods route the chemical-to-node link through CTD, so every rank column in method_comparison_v1.csv is NA and the axis is labelled position, not rank.
- **Cannot show:** which method is right, or that any pair interacts. Position is relative to the other nine pairs and carries no effect size. The largest change in position across methods is 5 places, which means the answer is method-dependent and must not be reported as a single ranking.

## fig_09_ctd_sensitivity_v1.png

- 10 pairs plotted; retrieved 2026-12-17
- **Shows:** whether a pair keeps its position when the chemical-to-gene link is taken from PubChem BioAssay instead of CTD.
- **Cannot show:** which of the two node sets is the better description of the chemistry. They differ in size and in what they were built to measure, so the figure measures dependence on one database and nothing else.
- **Is not:** a re-ranking. Every position on the right is shared with other pairs, and a line that rises has not been promoted.

## fig_10_docking_two_enzymes_v1.png

- 8 ligands in 2 enzymes, 3 runs each; retrieved 2026-12-19
- **Shows:** how the five study compounds and three controls score against each other inside CYP3A4, and separately inside CYP2C19, together with the spread left by the stochastic search.
- **Cannot show:** which enzyme binds a compound more tightly. The two panels come from different structures and boxes and the score is not calibrated across targets, so no comparison runs between them.
- **Also shows:** that the score is largely a function of molecular size (CYP3A4 r = -0.89; CYP2C19 r = -0.84), so a better score is not a prediction of stronger inhibition.
- **Is not:** a measurement. Every number here is computed by a scoring function against a rigid receptor; the verb for it is *predicted*, and the re-docking result in the panel title says how far the procedure can be trusted at that enzyme.
