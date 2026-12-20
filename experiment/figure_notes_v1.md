# Figure notes v1

One entry per figure: what comparison it shows, and what it cannot be used to say.

## fig_01_db_coverage.png

- **Shows:** which of the databases drawn here holds a record for each of the 24 differentially expressed genes, and how many records. The rows of this figure are not the project's database count: it draws the ones that were asked at gene level, and the number of databases the report states comes from n_databases in report_facts.md and from nowhere else.
- **Cannot show:** that a gene matters. A record count is a measure of how much a database has been curated for that gene, not of effect size or of exposure. A grey cell means no record, which is not evidence of no relationship, and an empty row means the database contributes at the compound level rather than the gene level.
- **Reading it:** the figure asks one question of every database - what does it hold about this gene - so a database that contributes at another level has an empty row and is not thereby unused. The four rows in grey type were asked at compound level: PubChem BioAssay, ClinicalTrials.gov and ClinPGx hold records about the five compounds, and CPIC covers the clearance enzymes rather than these 24 genes. AOP-Wiki names eight of this project's compounds as stressors but carries no gene field. Their evidence is in the mechanism and variability figures.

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
- **Reading it:** nicotine and ethosuximide share none of this report's enzymes, and methadone's record names only "Cytochrome P450s", which is ChEMBL's label for an unidentified isoform and not an enzyme, so its bar counts a label. Those three are drawn in grey. The bar counts records, never concentrations or doses.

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
- **Reading it:** method 3 adds KEGG and Reactome only to name the pathways a CTD gene belongs to, so it does not add a second route from the chemical to its nodes.

## fig_09_ctd_sensitivity_v1.png

- 10 pairs plotted; retrieved 2026-12-17
- **Shows:** whether a pair keeps its position when the chemical-to-gene link is taken from PubChem BioAssay instead of CTD.
- **Cannot show:** which of the two node sets is the better description of the chemistry. They differ in size and in what they were built to measure, so the figure measures dependence on one database and nothing else.
- **Is not:** a re-ranking. Every position on the right is shared with other pairs, and a line that rises has not been promoted.
- **Reading it:** on the left the chemical reaches its genes through CTD; on the right through PubChem BioAssay, which screened the five compounds against ten ADME genes. The right-hand positions are shared: under method 3 all ten pairs hold the same three pathways, and under method 1 only two values occur, which track how many of the ten genes each compound was screened against rather than anything about the pair. A position on the right is therefore not a result about chemistry, and a line that rises is not a promotion. The two node sets differ in size and in purpose, so this is a test of whether the ordering depends on one database, not a second measurement of the same thing.

## fig_10_docking_two_enzymes_v1.png

- 8 ligands in 2 enzymes, 3 runs each; retrieved 2026-12-19
- **Shows:** how the five study compounds and three controls score against each other inside CYP3A4, and separately inside CYP2C19, together with the spread left by the stochastic search.
- **Cannot show:** which enzyme binds a compound more tightly. The two panels come from different structures and boxes and the score is not calibrated across targets, so no comparison runs between them.
- **Also shows:** that the score is largely a function of molecular size (CYP3A4 r = -0.89; CYP2C19 r = -0.84), so a better score is not a prediction of stronger inhibition.
- **Is not:** a measurement. Every number here is computed by a scoring function against a rigid receptor; the verb for it is *predicted*, and the re-docking result in the panel title says how far the procedure can be trusted at that enzyme.
- **Not used to compare compounds at CYP3A4:** re-docking failed there in 3 of 3 runs, so that panel's scores are drawn to show what the check caught and are not used to order, filter or screen the compounds anywhere in the report.
- **Reading it:** the compound with the strongest measured inhibition is not the best-scoring one: ticlopidine, which inhibits CYP2C19 with a measured Ki of 3.7 uM, sits sixth of eight. Read the figure as a shape-and-contact calculation, not as a prediction of inhibition. Large marker: the mean of three runs; faint markers: the runs themselves, so the spread left by the stochastic search is visible. The row order is fixed and is not an ordering by score. The two panels come from different crystal structures, box volumes and resolutions, and the Vina score is not calibrated between targets, so a number in one panel says nothing about a number in the other. The receptor is rigid, the ligand conformer is built from the PubChem SMILES, and the haem iron is treated as an ordinary atom, so the coordination that makes an azole such as ketoconazole potent at CYP3A4 is not modelled. Permethrin (CID 40326) carries no stereochemistry, so neither panel distinguishes cis- from trans-permethrin.

## fig_11_docking_score_vs_size_v1.png

- 8 ligands per enzyme, mean of 3 runs each; retrieved 2026-12-19
- **Shows:** how much of the docking score is accounted for by the size of the molecule, and where the compounds with measured inhibition sit relative to that trend.
- **Cannot show:** that a larger molecule binds more tightly. The relation here is a property of the scoring function over this set of eight ligands, not a chemical fact.
- **Is not:** a model. The line is a least-squares trend through eight points, and nothing may be read off it or extrapolated from it.
- **Reading it:** each point is one ligand, scored three times and averaged. The grey line is a least-squares fit through the eight points of that panel: a trend through this set, not a model and not a prediction, and no value should be read off it. Ticlopidine inhibits CYP2C19 with a Ki of 3.7 uM (PMID 9390115) and scores sixth of eight there; piperonyl butoxide, the strongest measured CYP3A4 inhibitor of the study compounds by two orders of magnitude, scores last of the five. Prallethrin and bifenthrin carry Active CYP3A4 inhibition records too, at much higher concentrations, and are marked as measured rather than untested; the per-compound counts and ranges are in the fact sheet. The two panels have their own structures and boxes and are not comparable with each other.

## fig_12_assay_roles_v1.png

- 292 records, 10 endpoint classes; retrieved 2026-12-17
- **Shows:** how many records each compound has in each kind of assay, and how those records came out, with Inactive and Inconclusive kept in view.
- **Cannot show:** how strongly a compound acts. These are counts of records, not potencies; the concentrations are in report_facts.md.
- **Is not:** addable across panels. Active means inhibited in the first panel and made more enzyme in the second, and the two point in opposite directions.
- **Reading it:** the three panels drawn here hold 276 of the records; the rest are spread over six smaller classes and one record that could not be classified, all listed in data/pubchem_assay_roles_v1.csv. Inactive and Inconclusive are drawn rather than dropped, because an Inactive record on an inhibition screen is a result: the compound was tested and did not inhibit, which is what a substrate is expected to do. Every target gene is pooled in each bar, so these counts are larger than the per-enzyme counts the argument uses - piperonyl butoxide has 29 inhibition records across all targets and 7 against CYP3A4 alone, and the per-enzyme table is in report_facts.md. These are reported records, not measurements made here.

## fig_13_cpic_populations_v1.png

- 5 enzymes x 9 population groups, 3 cells with no record; retrieved 2026-12-17
- **Shows:** how much the share of non-reference alleles differs between population groups, for the enzymes this report's clearance argument runs through.
- **Cannot show:** how many people are slow metabolisers. Allele function is not joined here, so a non-reference allele may be normal, decreased, increased or uncertain in function.
- **Is not:** complete. CYP3A4 has no CPIC entry, and some population groups have no published frequency for some genes; those cells are marked rather than drawn as zero.
- **Reading it:** CPIC publishes allele function per diplotype, and the allele-to-function mapping cannot be recovered from this project extract without guessing, so no allele here is labelled no-function or decreased-function. A cell marked 'no record' has no published *1 frequency for that group, which is not the same as a frequency of zero. CYP3A4, the enzyme the rest of this report is built around, has no CPIC entry at all, which is itself a limit on how far the variability argument reaches. Reported frequencies, not measurements made here.

## fig_14_y_confound_v1.png

- top 14 pathways of 49 significant; retrieved 2026-12-17
- **Shows:** which enriched pathways depend on the seven Y-linked genes and which do not, by rerunning the same test without them.
- **Cannot show:** that the surviving pathways are caused by depression. Over-representation is a statement about the gene list, and GSE251778 measured no chemical exposure.
- **Is not:** a comparison of effect sizes. The axis is an FDR, so a line that moves right became more surprising, not larger.
- **Reading it:** the split is clean: the pathways that survive are carried by EGR3, FOSB, FOSL1 and ID1, the immediate-early genes, and they get stronger without the Y genes; the ones that collapse are translation and ribosome pathways carried by EIF1AY and RPS4Y1, which are on the Y chromosome. The gene symbols beside each line are the ones Reactome matched in the 24-gene run. A pathway marked 'not returned' was not in the second run output at all, which is not the same as a non-significant FDR, and is drawn at the left edge rather than given a number. These are reported enrichment statistics, not measurements made here, and an over-representation p-value is a statement about a gene list, not about causation.

## fig_15_pxr_cyp_measurements_v1.png

- 58 records (18 ChEMBL, 40 EPA ToxCast), 5 of 5 compounds; retrieved 2026-12-17 and 2026-12-19
- **Shows:** every concentration ChEMBL and EPA ToxCast hold for these compounds on PXR (NR1I2) and on CYP3A4, as one marker per record, with the species of the receptor in the marker shape, the kind of measurement in the colour and the source in whether the marker is filled or hollow.
- **Cannot show:** which compound acts at a lower concentration than another. The three kinds of measurement on this axis are different experiments and are not calibrated against each other; the axis is shared for reading, not for ranking. It also cannot show potency in people: the rat records are rat, and a human qHTS potency is a cell assay, not a dose. It cannot show that a pyrethroid is a substrate of CYP3A4: the ToxCast CYP endpoints measure how much enzyme the cell makes, which is induction, and no assay in either source tests the compound as a substrate.
- **Is not:** a dose-response curve. Each marker is one summary value already fitted by the depositor, so the spread inside a compound is between experiments, not inside one.
- **Reading it:** the x axis is shared so that the ranges can be seen at once, and that is all it licenses: a qHTS potency, a binding AC50, an enzyme IC50 and a reporter AC50 are different experiments, so a marker further left in one colour is not a stronger effect than a marker further right in another. Marker shape is the species whose receptor was used; rat records are shown because they exist, not because they transfer to people. ToxCast endpoints that were run and did not fire have no concentration and so are absent here; their counts are in the fact sheet and they are evidence against activity, not missing data. Every one of the five compounds has at least one record, so no lane is blank; a compound with none would be drawn as a lane marked NA. A compound with no lane for one kind of measurement was not measured that way in these two sources, which is also not a zero. Repeated values are fanned apart so that four records at one concentration do not look like one.

## fig_16_gene_set_overlap_v1.png

- 14 combinations present, largest 14 drawn; 469 distinct human genes over the five compounds; retrieved 2026-12-17
- **Shows:** how the five compounds' human gene sets overlap, how much of each set is private to one compound, and which pairs share nothing at all.
- **Cannot show:** that a larger intersection is a stronger relationship. Set size follows CTD's coverage of each compound, and the smallest set here has 6 genes against the largest 385.
- **Is not:** a count of records. One shared gene can rest on a single publication; `shared_genes_resting_on_one_pmid` in pair_shared_nodes_v1.csv carries that, and this figure does not.
- **Reading it:** columns are exclusive, so the proposed pair own column holds the genes that only those two compounds have: that is why it reads 1 here while Table 2 gives 2 shared genes for the same pair, the second of which permethrin and piperonyl butoxide also share with deltamethrin. A compound with few records cannot share many genes with anything, whatever is true of it. Two pairs share no human gene at all, which is a gap in the records and not evidence of independence. A gene is in a set because one curated record links it to the compound; the number of records behind each link is in Table 2 and is not shown here.
