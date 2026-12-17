# Report outline and word budget

Total target: **2,600 words of body text**, 7 figures, 3 tables.
That lands at roughly 12 pages. The cap is 20 pages; being well under it is worth
marks, so treat 2,600 as a ceiling and not a target to reach.

Do not add sections. Do not add a table of contents, a list of abbreviations, or
an acknowledgements section. Every word in the report has to earn its place.

---

## Title

One line, stating the finding rather than the topic. Not "An analysis of...".

Suggested form, adapt it: *A shared clearance route links pyrethroid insecticides
to psychotropic drug metabolism: an integration of eleven public databases.*

## Abstract — 130 words

Four sentences. What was asked, what was integrated, what was found, what it does
not show. No citations, no figure references. State the number of databases and
the number of genes once each.

## 1. Introduction — 220 words

Why pyrethroids and psychotropic substances are worth looking at together: both
reach the nervous system, both are cleared by the same enzyme family, and people
differ in that family. State the question in one sentence at the end of the
section. Do not review the literature here; section 6 does that.

## 2. Data sources — 280 words + **Table 1**

**Table 1**: one row per database, columns: database, what was extracted, number
of records, identifier used, access route. Build it from the "Database contents
retrieved" section of `report_facts.md`.

Prose: name what each database contributed that no other one could. One sentence
each for the ones that carry the argument (GEO, CTD, ChEMBL, Open Targets,
UniProt, Europe PMC); group the rest. End with the access constraint: part of the
collection ran on a machine whose network allowed only EBI-hosted services, and
the rest was collected separately — say this plainly, it explains the file layout.

## 3. How the databases were joined — 300 words + **Figure: `fig_05_integration_map.png`**

This section is worth as much as the results. Be concrete.

Cover: the identifier used at each join (Entrez GeneID, Ensembl gene, UniProt
accession, CAS number, PMID), what was done when identifiers disagreed, and why
the blood transcriptome is the hub rather than the chemicals. Name one join that
was hard and say how it was resolved — the deltamethrin CAS number discrepancy in
`experiment/search_log.md` is the example to use.

State the one join that failed: INCB controlled substances against ChEMBL's
curated metabolism table. Give the rate from `report_facts.md` and say why the
two sets barely overlap.

## 4. What each layer shows — 900 words total

### 4.1 Gene-level evidence — 200 words + **Figure: `fig_01_db_coverage.png`**

What the coverage matrix shows: which databases hold records for which genes, and
that coverage is uneven. Say which genes are well covered and which are nearly
invisible. Flag the seven Y-linked genes here and say that they are kept separate
from this point on.

### 4.2 Neurological and psychiatric association — 250 words + **Figure: `fig_02_psychiatric_landscape.png`**

The strongest gene-disease associations and what they are. Make the point that
the associations cluster on a few genes rather than spreading across the set.
Note where GWAS Catalog agrees with Open Targets and where it does not.

### 4.3 The mechanism — 450 words + **Figure: `fig_04_mechanism_chain.png`**

The core of the report. Three measured steps, in order:

1. pyrethroids and the synergist activate PXR (NR1I2), with the per-compound
   human and rat record counts from `report_facts.md`;
2. PXR induces CYP3A4, CYP2B6, CYP2C9 and ABCB1 — this step is **reported**, from
   the STRING neighbourhood and the literature, not measured here;
3. piperonyl butoxide inhibits CYP3A4, and psychotropic drugs are cleared by the
   same isoform.

Then state the tension, in its own short paragraph: induction raises CYP3A4 and
inhibition lowers it, so the net direction of a mixture is not predicted by this
analysis. Do not smooth this over. It is the most honest paragraph in the report
and the most interesting one.

## 5. Candidate combinations — 350 words + **Figure: `fig_07_combination_axes.png`** + **Table 2**

**Table 2**: the pairs supported by three or more evidence axes, from
`report_facts.md`. Columns: compound A, compound B, type, axes supported, shared
CYP isoform, shared target genes.

Prose: explain what an evidence axis is, in one sentence. Then take the top two
or three pairs and say, for each, why a greater than additive effect is plausible
— naming the shared enzyme and the shared genes. End by saying what the axis
count is not: it is not an effect size and no synergy was measured here.

## 6. Interindividual variability — 300 words + **Figure: `fig_03_variability.png`** + **Table 3**

**Table 3**: per enzyme, annotated variants / clinically significant variants /
variants with a reported frequency, from `report_facts.md`.

Prose: the clearance route is not the same in everybody. Give the variant load
for the isoforms that matter most, say what fraction carries a clinical
significance, and connect it back: a shared route only produces a shared problem
in people whose enzymes are already slow. If CPIC data is present, give the
phenotype frequencies; if not, say that this is the step the analysis is missing.

## 7. What the literature adds — 220 words + **Figure: `fig_06_literature_support.png`**

How much published work stands behind each claim, by claim group. Name the
best-supported claim and the claims with no indexed paper at all. Cite between
five and eight specific articles by PMID from `data/europepmc_articles_v1.csv`,
chosen for the claims that carry the argument. Say in one sentence that a hit
count measures attention, not truth.

## 8. Limitations — 250 words

Work through the caveat list at the end of `report_facts.md` in your own words.
Do not soften any of them. Add one sentence on what would settle the question: a
concentration-response experiment on human hepatocytes with the mixture, with
genotyped donors.

## 9. Conclusion — 150 words

What was found, at the strength the evidence supports. One sentence on what the
integration method itself contributes. No new facts, no new numbers.

## References

Numbered, in the order first cited. Databases cited with their name, version or
access date from `experiment/search_log.md`, and URL. Articles cited with authors,
title, journal, year, PMID. Between 12 and 20 references. No references that are
not cited in the text.

---

## Figure placement rules

- Every figure is referenced in the text before it appears.
- Caption format: **Figure N.** One sentence saying what the figure shows, then
  one sentence saying what to conclude. The longer explanatory caption burned
  into the image stays as it is; do not repeat it.
- No figure appears without being discussed.

## Length check before you finish

Count the words in each section. Write the counts at the end of your draft as a
single line, then delete that line from the final text. If any section is over
its cap, cut it before delivering.
