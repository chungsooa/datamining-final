# Report outline and word budget

Total target: **about 3,970 words of prose**, 15 figures, 7 tables. Measured
with `report/estimate_pages.py`, that lands at **18 pages**. The cap is 20, and
being well under it is worth marks, so treat the targets as ceilings and not as
quotas to fill. The target was cut from 3,950 on 2026-12-19: every section whose
content a table or a figure already carries was shortened, and the combination
section and the limitations were not. **A counter-example, an absence or a
limit is never cut for length.**

Words in a table cell and words in a figure do not count against the budget, and
`report/build_report.py --check` does not count them. When a section runs long,
the fix is to move prose into a table, never to delete a table and keep prose.

**The headings below are fixed.** Use them exactly, in this order, spelled this
way. They are what the word budget is keyed on, and a heading that does not
match leaves its section unchecked. Do not add sections, a table of contents, a
list of abbreviations, or acknowledgements.

| heading | target | cap |
|---|---|---|
| `## Abstract` | 150 | 190 |
| `## 1. Summary` | 70 | 120 |
| `## 2. Databases and what was extracted` | 400 | 470 |
| `## 3. How the data were linked` | 375 | 440 |
| `## 4. Mechanism and measurements` | 760 | 890 |
| `## 5. The proposed combination and its limits` | 1170 | 1370 |
| `## 6. Psychiatric association` | 165 | 220 |
| `## 7. Interindividual variation` | 310 | 370 |
| `## 8. Attempts and corrections` | 175 | 240 |
| `## 9. Limitations` | 135 | 170 |
| `## 10. References` | 260 | 600 |

These are the caps `report/build_report.py` enforces, and that script is the
authority: if this table and the script ever disagree, the script wins and this
table is the stale one.

---

## Title

One line, stating the finding rather than the topic. Not "An analysis of...".

Suggested form, adapt it: *A shared clearance route links pyrethroid
insecticides to psychotropic drug metabolism: an integration of
`n_databases` public databases.* Put the figure from `report_facts.md` where
that key stands - the number is not written out here, because a number written
into an example goes stale the next time a database is added, and the title is
the line most likely to be copied word for word (attempt_log.md rows 73 and 91).

## Abstract

Four sentences. What was asked, what was integrated, what was found, what it does
not show. No citations, no figure references. State the number of databases and
the number of genes once each.

## 1. Summary

Why pyrethroids and psychotropic substances are worth looking at together: both
reach the nervous system, both are cleared by the same enzyme family, and people
differ in that family. Name the five study compounds here. State the question in
one sentence at the end of the section. Do not review the literature here.

## 2. Databases and what was extracted (R1) + **Table 1** + **Figure 1** + **Figure 2**

**Table 1**: one row per database, columns: database, what was extracted, number
of records, identifier used, access route. Build it from the **"Databases used"**
table in `report_facts.md`, which is the one place the list lives. Table 1 has
exactly as many rows as that table, and the count stated in the title, in the
abstract and here is `n_databases` from the same file - one number, written in
three places, taken from one source. `report/build_report.py` compares all three
and refuses the conversion if they disagree.

The AOP-Wiki row says the same thing the prose says: the gene match returned one
row, that gene is **not** one of the 24 differentially expressed genes, and
AOP-Wiki therefore holds no record for any of the 24. Its contribution is at the
compound level, as a stressor listing. Writing "1 gene overlap row" in the table
and "no record for any of the 24 genes" in the prose makes the report look as if
it disagrees with itself.

**Figure 1** is `fig_01_db_coverage.png`: which databases hold records for which
genes. Say which genes are well covered and which are nearly invisible, and that
a blank cell is "no record", not zero. Flag the seven Y-linked genes here and say
they are kept separate from this point on.

**Figure 2** is `fig_14_y_confound_v1.png`: the same Reactome over-representation
run twice, once on all 24 differentially expressed genes and once on the 17 that
are not Y-linked. The significant pathway count falls from 49 to 5. Say which
pathways survive (the immediate-early ones carried by EGR3, FOSB, FOSL1, ID1,
which get stronger) and which collapse (translation and ribosome pathways carried
by EIF1AY and RPS4Y1). One sentence on what this licenses: the Y-linked genes
separate men from women, not cases from controls, so they are excluded from every
later step. A pathway marked "not returned" is absent from the second run's
output, which is not the same as a non-significant FDR.

Prose: name what each database contributed that no other one could. One sentence
each for the ones that carry the argument (GEO, CTD, ChEMBL, PubChem, Open
Targets, UniProt, Europe PMC); group the rest. This section also carries the two
curation statements required by `SKILL.md` section 3.0: the decamethrin merge,
with both CAS numbers and the stereochemistry difference, and why cypermethrin is
not a study compound (`no_entry` in one place, `NA` in the others). End with the
access constraint: part of the collection ran on a machine whose network allowed
only EBI-hosted services, and the rest was collected separately.

## 3. How the data were linked (R2) + **Figure 3** + **Figure 4**

This section is worth as much as the results. Be concrete.

**Figure 3** is `fig_05_integration_map.png`: the join map, solid and dotted
edges distinguished. **Figure 4** is `fig_06_literature_support.png`: how much
indexed work stands behind each claim group. Say in one sentence that a hit count
measures attention, not truth, and that no number in this report leans on one.

Cover: the identifier used at each join (Entrez GeneID, Ensembl gene, UniProt
accession, CAS number, PMID), what was done when identifiers disagreed, and why
the blood transcriptome is the hub rather than the chemicals. Name one join that
was hard and say how it was resolved: the deltamethrin CAS discrepancy in
`experiment/search_log.md`.

State the one join that failed: INCB controlled substances against ChEMBL's
curated metabolism table. Give the rate from `report_facts.md` and say why the
two sets barely overlap.

## 4. Mechanism and measurements (R3) + **Figure 5** to **Figure 9** + **Table 3**

The measurements the combination is chosen from. The combination itself is
section 5. These two were one section until the fourth draft, and it ran over
its word cap every time (2,091 / 1,424 / 1,990 against 1,400), so the
measurements and the argument now have a section each. Read `SKILL.md` section
5.1 in full before writing either. The order below is the order the rules
require.

**The mechanism first.** Three measured steps: the compounds activate PXR
(NR1I2), with the per-compound human and rat record counts from
`report_facts.md`; PXR induces CYP3A4, CYP2B6, CYP2C9 and ABCB1, a step that is
**reported** from the STRING neighbourhood and the literature and not measured
here; piperonyl butoxide inhibits CYP3A4, and psychotropic drugs are cleared by
the same isoform. Then the tension, in its own short paragraph: induction raises
CYP3A4 and inhibition lowers it, the concentration ranges overlap, and the net
direction of a mixture is not predicted by this analysis. Do not smooth this
over.

**The concentrations for the first two steps go in Figure 5**,
`fig_15_pxr_cyp_measurements_v1.png`, not in the sentences. Every PXR and CYP3A4 record ChEMBL holds for these
compounds is a marker there, with the species in the marker shape and the kind
of measurement in the colour. The prose says one line - the individual
concentrations, with the species and the kind of measurement for each record,
are in Figure 5 - and then says only what the figure cannot: a qHTS potency, a
binding AC50 and an enzyme IC50 are three different experiments on one axis, so
a value further left is not a stronger effect than a value further right in
another colour. Four or more values in a row, separated by commas, are refused
by `report/build_report.py`; a range may be given as its two end values and a
single decisive number may be stated (SKILL.md 5.1.3). Two compounds have no
record in this source and their lanes are marked NA, which is not zero.

**Figure 6** is `fig_04_mechanism_chain.png`, the last step of the chain: which
ATC class N drugs ChEMBL records as cleared by the enzymes the argument runs
through, and how many enzymes each drug has on record. One sentence below it,
and the second half of that sentence is the limit: the bar counts curated
metabolism records, so a longer bar means the drug has been studied against
more enzymes, not that it is more affected. This figure used to carry the PXR
and CYP3A4 concentrations as two summary panels; they were removed because
Figure 5 now holds the same records in full.

Figure 7 comes next, and with it the roles behind the word "Active"
(`fig_12_assay_roles_v1.png`). Before any compound is called an inhibitor, show
that the 292 PubChem ADME records split by endpoint into 126 inhibition, 88
gene-expression and 62 receptor records, and that the same label "Active" means a
different claim in each. Two sentences: piperonyl butoxide is Active in 7 of 7
inhibition records against CYP3A4 and permethrin in 0 of 4, which is what makes
their roles different; bifenthrin's CYP3A4 Actives are mostly induction, not
inhibition. Say in the caption sentence that the panels pool all target genes, so
a bar is larger than the CYP3A4-only count quoted in the prose.

Figure 8 carries the docking experiment
(`fig_10_docking_two_enzymes_v1.png`). This is the one calculation this
project ran itself, so say what it is before saying what it found: eight
ligands, the five study compounds and three controls, docked into human
CYP3A4 (PDB 3NXU) and human CYP2C19 (PDB 4GQS) by the same procedure, three
runs each. Read `SKILL.md` 5.1.2 before writing a word of this, and take every
number from `docking_summary_v1.csv` and
`docking_redock_validation_v1.csv`.

Four things are required in this passage and a fifth is required in the
caption:

1. why CYP2C19 is here at all: Hedges et al., 2019 (Xenobiotica, PMID
   29779438) measured the highest intrinsic clearance of permethrin and
   deltamethrin at CYP2C19, not at CYP3A4, so the enzyme this report is built
   around is not the one the literature calls the main route;
2. the re-docking result for each enzyme, in angstroms, and what it licenses:
   CYP2C19 passed (0.69 A, 3 of 3) and CYP3A4 failed (5.79-5.81 A, 0 of 3).
   At CYP3A4 the scores are not interpreted at all - not as a ranking, not as
   a screen - and that failure is itself the result reported for that enzyme.
   Any statement about a compound entering an active site is made for CYP2C19
   only, and goes no further than a shape that can enter the active site in
   this structure with these settings;
3. the positive and negative controls with their scores, and the measured
   evidence that makes them controls (ketoconazole, IC50 0.12 uM, PMID
   10563513; ticlopidine, Ki 3.7 uM, PMID 9390115);
4. the verb: these values are *predicted*, not *measured*. Nowhere else in
   this report does a number come out of a calculation, and the reader has to
   be told that this one does.

In the caption, and again in the prose: **the two panels may not be compared
with each other.** Different structures, different boxes, uncalibrated score.
Compare compounds inside one enzyme and stop there.

**Figure 9** is `fig_11_docking_score_vs_size_v1.png`, and it belongs
immediately after the docking passage because it is the evidence for the limit
just stated: the docking score tracks the number of heavy atoms (r = -0.89 at
CYP3A4, r = -0.84 at CYP2C19), and the three compounds with measured inhibition
data - ketoconazole, ticlopidine, piperonyl butoxide - do not sit where their
measured potency would put them. Two sentences below it, and the second one is
the rule: where a measured assay and a docking score disagree, the measurement
wins. The trend line is a trend line and not a prediction; say so in the caption.

**Table 3**: the docking summary, from `docking_summary_v1.csv`. Columns:
enzyme, ligand, role, mean score over three runs, spread between runs. Give
the re-docking RMSD per enzyme in the table caption, not in a second table.

## 5. The proposed combination and its limits (R3) + **Figure 10** to **Figure 12** + **Table 2**

**The first paragraph of this section is the verdict, and it is written before
anything is qualified.** A reader who stops after three sentences must still
have the answer. Open with these three statements, in this order and in your
own prose:

1. the proposed combination is permethrin + piperonyl butoxide;
2. piperonyl butoxide is a measured inhibitor of CYP3A4 (active on every
   inhibition endpoint tested, over the concentration range the fact sheet
   gives) and permethrin has no inhibition record at that enzyme, which puts
   it on the substrate side, where the measured biotransformation work places
   it as well;
3. the two are used on people together, in registered trials, so the shared
   enzyme is not only a shared route on paper;

and then, in one sentence, that a combined exposure through that shared
enzyme could therefore change clearance, with the direction and size not
measured here. Different roles plus real co-exposure is the whole answer to
"why synergy is plausible"; that is what the course asks for in required
content 3.

No hedge, no counter-example and no limitation goes in front of those three.
They start in the paragraph that follows, in this order, and **none of them is
shortened or softened** - only moved: the two shared human genes, the
combination's position under all three methods, PXR activation not telling the
five compounds apart, the enzymes being unmeasured in the trials, net exposure
being skin contact, the carboxylesterase route, and induction records on both
sides. `report/build_report.py` refuses a section 5 whose first paragraph
does not name both compounds.

This section chooses, from the measurements in section 4, and then says what
the choice does not rest on. Nothing new is measured here: a number already
given in section 4 is not repeated, and the figures there are referred to by
their caption numbers.

The combination comes first, and there is exactly one (`SKILL.md` 5.1 rules
0.1 and 0.2): permethrin + piperonyl butoxide. Write it as a finding, not as a
step in a procedure - a sentence like "Then the combination, exactly one" or
"The four rationale points are given in order" is an instruction to the writer
and has no place in the report; `report/build_report.py` refuses those
phrasings. Write the rationale points in the order
given there, all of them, on the separation of roles, and do not name a second candidate pair
anywhere in this paragraph. Where the shared enzyme is named, use the sentence
`SKILL.md` 5.1 rule 0.3 fixes, not an effect-size claim.

`fig_07_combination_axes.png` is **not used**. It counts inhibition records
and gene-expression records in one bar, and "do not pool records that make
different claims" is the error this project caught in `attempt_log.md` row 21.
Using that figure as evidence would put the report at odds with its own
correction, and a caveat in the caption does not fix it. The role split is
Figure 7's job. The file stays in `experiment/`; it does not go in the report.

**Figure 10** is `fig_16_gene_set_overlap_v1.png`, the overlap of the five
compounds' human gene sets, and it comes first of the three figures here,
before the method comparison. It carries the shared-gene counts, so the prose
does not: write one sentence saying the sets overlap very little and that the
proposed pair's own column is among the smallest, one sentence saying what the
figure cannot show - set size follows CTD's coverage, so an intersection size
is not the strength of a relationship, and the two pairs with no shared gene
are a gap in the records - and no numbers at all. The exact counts are in the
figure and in Table 2.

Figure 11 is `fig_08_method_comparison_v1.png`, and it goes immediately after the
combination paragraph and before the counter-examples. Three sentences of prose
go with it and all three facts are required:

1. the three methods are shared gene count, Jaccard similarity and shared pathway
   count, and all three route the chemical to its nodes through CTD alone, so
   none of them carries a rank;
2. a pair's **position changes by up to five places** between the three methods;
3. under method 3, **six of the ten pairs tie**, because the Reactome pathways
   were collapsed to their top-level pathways; a tie is written as a tie and not
   put in an order.

Give the proposed pair's own three positions (7 / 8 / 4) here, and say that it is
in no method's top three positions.

**Table 2**: the pairs and their evidence, from `report_facts.md`. Columns:
compound A, compound B, evidence axes (n/5), shared CYP isoform, shared genes
(human Entrez join), assay coverage, position under each of the three methods.
Every column the prose mentions has to be in the table: a sentence about "the
all-five axis count" with no axis column leaves the reader looking for it.

**There are two shared-gene counts and they are not interchangeable.** The
column above is the human one, `shared_genes_human_entrez` in
`report_facts.md`, which is the intersection of the two compounds' human CTD
node sets joined on Entrez GeneID, and it is the number method 1 uses - **2**
for the proposed pair, CYP1A1 and CYP1A2, one of them resting on a single PMID.
The larger count in the candidates table, **7** for the same pair, comes from a
join on gene **symbol** with no species filter, restricted afterwards to the
45-gene study panel. That is the join this report says it does not use. Report
the human number as the human number; if the panel count is given at all, name
the join and the species pooling in the same sentence.

**The shared-gene count is a counter-example here, not support.** Recounted on
the human Entrez join, every pyrethroid-pyrethroid pair has more shared genes
than the proposed pair (22, 17, 7, 5, 4 and 3 against 2). There are **four**
pyrethroid-synergist pairs, not five, and the proposed pair is the largest of
those four at 2. Do not write that seven is the largest shared-gene count among
the five pyrethroid-synergist pairs: the count, the number of pairs and the
direction of the evidence are all wrong. Write instead that the proposed pair
shares two human genes, CYP1A1 and CYP1A2, one of them resting on a single
PMID, and that this is fewer than any pyrethroid-pyrethroid pair. The pair was
chosen on mechanism, not on this count, and the section has to say so.

**Sort Table 2 alphabetically by compound A, then compound B.** Sorting it by
assay coverage makes it read as a ranking, and this report withdrew every
ranking. The caption's first sentence says so: *Pairs are listed
alphabetically; the order carries no ranking.* Put **only** the proposed pair's
row in bold, and say in the caption that the bold marks the pair the section
proposes on mechanistic grounds, not a first place.

**Figure 12** is `fig_09_ctd_sensitivity_v1.png`, and it closes this section
because it is the limit under all three methods at once: every method takes its
chemical-to-gene link from CTD, so the link was rebuilt from PubChem BioAssay
and the comparison run again. Take the numbers from `data/ctd_sensitivity_v1.csv`
and the wording from the "Sensitivity" block of
`experiment/method_notes_v1.md`. Three facts are required: the gene counts
collapse (permethrin 385 genes to 10), every pair ends up tied under all three
methods, and the proposed pair's rise to a shared first position is not a
promotion because nine other pairs share it. Say what the result means: the
comparison is a property of one database's coverage, which is why no method
here carries a rank.

The counter-examples follow in the same section, from `SKILL.md` 5.1, all of
them. Do not state how many there are - the list changes, and a count written
out as a word goes stale without anyone noticing. Give them as findings, not as
a numbered announcement:
substrate status not measured; two shared human CTD genes, fewer than any
pyrethroid-pyrethroid pair; no method's top three
positions; induction records on **both** sides; carboxylesterase may be the main
human route, with the cis/trans caveat. Close with the two sentences `SKILL.md`
5.1 requires on PK versus neurotoxicity and on why no additive, synergistic or
antagonistic classification was made.

## 6. Psychiatric association (extra) + **Figure 13** + **Table 4**

**Figure 13** is `fig_02_psychiatric_landscape.png`. **Table 4** is the
"Strongest psychiatric and neurological gene-disease associations" table of
`report_facts.md`, copied row for row with its five columns and none of your
own: gene, disease, Open Targets overall score, whether the GWAS Catalog holds
a genome-wide significant association for that gene, and the one PubMed ID.
Every number in it comes from that table, which is the only place they exist;
the extract files are not in the reading list. **Table 4 and Figure 13 are two
cuts of the same extract and do not hold the same diseases** - the figure draws
the fourteen disease names that occur most often, the table takes the highest
scores wherever they fall. Say which is which rather than presenting the
difference as a discrepancy.

Prose: the associations cluster on a few genes rather than spreading across the
set - `n_genes_carrying_the_ten_strongest_associations` says how few. Note
where GWAS Catalog agrees with Open Targets and where it does not, using the
"no record" rows. The score is Open Targets' aggregate of its own evidence
types: it is not an effect size and not a probability, and the report says so
once.

## 7. Interindividual variation (extra) + **Figure 14** + **Figure 15** + **Table 5**

The word in every sentence of this section is **allele**. CPIC gave allele
frequencies; allele function was not joined, so what fraction of people are slow
metabolisers is not known here and no frequency in this report describes a
metaboliser group. `report/build_report.py` refuses the other word beside
"frequency", and this instruction does not spell the wrong sentence out, because
four drafts in a row copied the example instead of the rule.

**Figure 14** is `fig_03_variability.png`. **Figure 15** is `fig_13_cpic_populations_v1.png`:
for five CYP enzymes, the share of CPIC-catalogued alleles that are not *1 in each
of nine population groups. Say that allele function could not be joined (the CPIC
export pairs function labels with diplotypes ambiguously), so the figure counts
non-*1 alleles and not reduced-function ones, and that three cells have no record
and are marked as such. **Table 5**: per enzyme, annotated
variants / clinically significant variants / variants with a reported frequency,
from `report_facts.md`.

Prose: the clearance route is not the same in everybody. Give the variant load
for the isoforms that matter most, say what fraction carries a clinical
significance, and connect it back: a shared route only produces a shared problem
in people whose enzymes are already slow. Give the CPIC allele frequencies from
the "Share of catalogued alleles that are not *1, by population group" table of
`report_facts.md` - that table is where those numbers live, and quote at most
four cells from it rather than repeating the figure.

## 8. Attempts and corrections + **Table 6**

**Table 6**: from the "Corrections that changed an answer" section of
`report_facts.md`. Columns: what was tried, what came out, what changed because
of it. One row per correction listed there, and none of your own.
(`experiment/attempt_log.md` is the full record, in Korean, and it is outside
the reading list: the English rows you need were moved into the fact sheet.)

Prose: name the corrections that changed an answer - the assay-role split, the
withdrawal of the ranking, the recount of the shared genes on the human join -
and say what each of them changed. The CTD sensitivity test belongs to section
5, where it limits the comparison; name it here only as one of the checks that
were run, without its numbers. This section is evidence that the analysis was
checked, so write it as a record and not as an apology.

## 9. Limitations + **Table 7**

**Table 7 carries the caveats, and the prose is capped at 170 words.** Columns:
`#`, `caveat`, `what it affects`. Take every caveat from the end of
`report_facts.md`, cut it to one sentence, and do not soften it. **Write the
number in the `#` column as `C1`, `C2` and so on, not bare.** A bare integer in
that column is read as a quantity by the number check, and the caveat numbers
are not values in the fact sheet, so the conversion stops.
The `what it affects` cell names the section or claim it shakes.

Under the table: two or three sentences reading the table, and one sentence on
what would settle the question, a concentration-response experiment on human
hepatocytes with the mixture and genotyped donors. Nothing else. Everything that
wants more room goes in the table.

## 10. References

Numbered, in the order first cited. Databases cited with their name, version or
access date from `experiment/search_log.md`, and URL. Articles cited with authors,
title, journal, year, PMID and DOI, **copied whole from the "Full citations"
table in `report_facts.md`** - that table was fetched from Europe PMC and is the
only source for a reference. A bare PMID is not a reference and does not meet the
brief's source requirement; `report/build_report.py` refuses a reference line
that carries a PMID and no year, and it compares every reference that carries a
PMID against its row in that table **character for character**, so a reworded
title or a changed journal name stops the conversion. An article that is not in
that table was not checked and is not cited. Between 12 and 20 references, 250 to 600 words. No
reference that is not cited in the text.

---

## Numbers are written as digits

Never a quantity as a word: **11 samples**, not *eleven samples*. The number in
that example is not one of this project's: the database count, the build-step
count and the byte-identical output count all come from `report_facts.md`
(`n_databases`, `n_build_steps_rerun`, `n_tracked_outputs_identical`). Copying a
number out of an instruction file is how a stale value reaches a report. Every number
in the report is checked against `report_facts.md`, and a number written as a
word slips past that check - which is how two invented numbers reached an
earlier draft. `build_report.py` stops the conversion on three to twenty,
thirty, forty, fifty, sixty, seventy, eighty, ninety, hundred and thousand
anywhere but the reference list and the headings.

The reproduction numbers are `n_build_steps_rerun` build steps re-run and
`n_tracked_outputs_identical` tracked outputs byte-identical, both taken from
`report_facts.md`, and they appear only in section 9. A sentence that names
build steps or byte-identical outputs without the fact sheet's value stops the
conversion.

---

## Figure placement rules

- **Caption numbers run in order of appearance, Figure 1 to Figure 15.** The
  number in the file name is the order the figures were built, not the order they
  are read. Keep the file names; number the captions as above. Refer to a figure
  in the text by its caption number.
- Every figure is referenced in the text before it appears, and no figure appears
  without being discussed. **In the text a figure is called "in Figure N", never
  "Figure N." at the start of a sentence**: the caption and the sentence under it
  then both look like captions, and a draft came out numbered 1, 1, 2, 2.
- Caption format: **Figure N.** One sentence saying what the figure shows, then
  one sentence saying what to conclude. The longer explanatory caption burned
  into the image stays as it is; do not repeat it.
- The sentence under each figure that says what the figure **cannot** show is
  taken from `experiment/figure_notes_v1.md`, not invented.
- Source and retrieval date are already inside the image. Do not repeat them.

## Length check before you finish

Run `python3 report/build_report.py --check <your file>`. With no path it checks `report/report.md`, and `report/report_draft.md` while the report is still being written, so a draft under any other name is given to it as an argument. It counts prose per section
against the table above, refuses a section over its cap, refuses a missing
heading, and refuses a report that does not reference
`fig_08_method_comparison_v1.png`, `fig_09_ctd_sensitivity_v1.png`,
`fig_10_docking_two_enzymes_v1.png`, `fig_11_docking_score_vs_size_v1.png`,
`fig_12_assay_roles_v1.png`, `fig_13_cpic_populations_v1.png`,
`fig_14_y_confound_v1.png` and `fig_15_pxr_cyp_measurements_v1.png`. It also
refuses a run of four or more values written out in prose. Fix what it reports
before delivering.

The conversion step inserts every figure at 4.5 inches wide, about three
quarters of the body width, so that one figure does not take a whole page, and
it prints the measured page count of the pdf. The target is 15 pages. If that
count is over 20, do not shrink the figures or the type: move prose into the
section's table first, and only then look for two figures that make the same
comparison and say which one you would drop.
