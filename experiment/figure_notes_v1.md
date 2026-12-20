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

- **Shows:** which ATC class N drugs ChEMBL records as cleared by the enzymes this report's clearance argument runs through, and how many enzymes each drug has on record.
- **Cannot show:** neurotoxicity, or that any of these drugs is affected by the compounds studied here. The bar is a count of curated metabolism records, so a longer bar means more study, not more exposure and not a larger effect.
- **Is not:** the whole chain any more. The two earlier steps, the compounds on PXR and the synergist on CYP3A4, were summary panels here and are now plotted record by record in fig_15_pxr_cyp_measurements_v1.png; they were taken out so that the same measurements are not shown twice.

## fig_05_integration_map.png

- **Shows:** how the databases were joined - which identifier carried each join, and how many rows passed through it.
- **Cannot show:** that the joined rows agree with each other, or that any link is causal. A row count is the size of this project's extract, not the size of the database. Every arrow drawn here is a join a database records; no relation proposed by this analysis is drawn in this figure, which is why no dotted edge appears.

## fig_06_literature_support.png

- **Shows:** how many Europe PMC records each claim of the chain returns, grouped by claim.
- **Cannot show:** that a claim is true, or how strong it is. A hit count measures how much has been published on a phrase, and a bar at zero means the search returned nothing rather than that the claim was tested and refuted. The same article can be counted under two claims.

## fig_07_combination_axes.png

- **Not used in the report.** The bar pools inhibition records with gene-expression records, and pooling records that make different claims is the error corrected in attempt_log.md row 21. The role split is fig_12_assay_roles_v1.png. This figure and its script stay here as the record of a step that was taken and then withdrawn.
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
- **Not used to compare compounds at CYP3A4:** re-docking failed there in 3 of 3 runs, so that panel's scores are drawn to show what the check caught and are not used to order, filter or screen the compounds anywhere in the report.

## fig_11_docking_score_vs_size_v1.png

- 8 ligands per enzyme, mean of 3 runs each; retrieved 2026-12-19
- **Shows:** how much of the docking score is accounted for by the size of the molecule, and where the compounds with measured inhibition sit relative to that trend.
- **Cannot show:** that a larger molecule binds more tightly. The relation here is a property of the scoring function over this set of eight ligands, not a chemical fact.
- **Is not:** a model. The line is a least-squares trend through eight points, and nothing may be read off it or extrapolated from it.

## fig_12_assay_roles_v1.png

- 292 records, 10 endpoint classes; retrieved 2026-12-17
- **Shows:** how many records each compound has in each kind of assay, and how those records came out, with Inactive and Inconclusive kept in view.
- **Cannot show:** how strongly a compound acts. These are counts of records, not potencies; the concentrations are in report_facts.md.
- **Is not:** addable across panels. Active means inhibited in the first panel and made more enzyme in the second, and the two point in opposite directions.

## fig_13_cpic_populations_v1.png

- 5 enzymes x 9 population groups, 3 cells with no record; retrieved 2026-12-17
- **Shows:** how much the share of non-reference alleles differs between population groups, for the enzymes this report's clearance argument runs through.
- **Cannot show:** how many people are slow metabolisers. Allele function is not joined here, so a non-reference allele may be normal, decreased, increased or uncertain in function.
- **Is not:** complete. CYP3A4 has no CPIC entry, and some population groups have no published frequency for some genes; those cells are marked rather than drawn as zero.

## fig_14_y_confound_v1.png

- top 14 pathways of 49 significant; retrieved 2026-12-17
- **Shows:** which enriched pathways depend on the seven Y-linked genes and which do not, by rerunning the same test without them.
- **Cannot show:** that the surviving pathways are caused by depression. Over-representation is a statement about the gene list, and GSE251778 measured no chemical exposure.
- **Is not:** a comparison of effect sizes. The axis is an FDR, so a line that moves right became more surprising, not larger.

## fig_15_pxr_cyp_measurements_v1.png

- 58 records (18 ChEMBL, 40 EPA ToxCast), 5 of 5 compounds; retrieved 2026-12-17 and 2026-12-19
- **Shows:** every concentration ChEMBL and EPA ToxCast hold for these compounds on PXR (NR1I2) and on CYP3A4, as one marker per record, with the species of the receptor in the marker shape, the kind of measurement in the colour and the source in whether the marker is filled or hollow.
- **Cannot show:** which compound acts at a lower concentration than another. The three kinds of measurement on this axis are different experiments and are not calibrated against each other; the axis is shared for reading, not for ranking. It also cannot show potency in people: the rat records are rat, and a human qHTS potency is a cell assay, not a dose. It cannot show that a pyrethroid is a substrate of CYP3A4: the ToxCast CYP endpoints measure how much enzyme the cell makes, which is induction, and no assay in either source tests the compound as a substrate.
- **Is not:** a dose-response curve. Each marker is one summary value already fitted by the depositor, so the spread inside a compound is between experiments, not inside one.

## fig_16_gene_set_overlap_v1.png

- 14 combinations present, largest 14 drawn; 469 distinct human genes over the five compounds; retrieved 2026-12-17
- **Shows:** how the five compounds' human gene sets overlap, how much of each set is private to one compound, and which pairs share nothing at all.
- **Cannot show:** that a larger intersection is a stronger relationship. Set size follows CTD's coverage of each compound, and the smallest set here has 6 genes against the largest 385.
- **Is not:** a count of records. One shared gene can rest on a single publication; `shared_genes_resting_on_one_pmid` in pair_shared_nodes_v1.csv carries that, and this figure does not.
