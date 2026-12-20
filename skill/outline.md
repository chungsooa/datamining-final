# Report outline and word budget

Total target: **about 2,510 words of prose**, 15 figures, 7 tables. The cap is
20 pages, and being well under it is worth marks, so treat the targets as
ceilings and not as quotas to fill. `report/estimate_pages.py` prints the
measured page count and is the only place to read it from; a page count
written into this file goes stale the next time a figure, a table or the
template changes, and one did (attempt_log.md row 102). The target was cut from 3,950 on 2026-12-19: every section whose
content a table or a figure already carries was shortened, and the combination
section and the limitations were not. **A counter-example, an absence or a
limit is never cut for length.**

Words in a table cell and words in a figure do not count against the budget, and
`report/build_report.py --check` does not count them. When a section runs long
in **words**, the fix is to move prose into a table, never to delete a table and
keep prose.

**That is the fix for a word count and not for a page count, and the two pull
in opposite directions.** Converted and measured by part, the tables are about
7 of this report's pages, the figures about 7, and the prose with its captions
about 9, so a sentence moved into a table takes more paper than it did as a
sentence. `--check` prints an estimated page count without converting
anything; when it is at or over the limit, shorten sentences and do not move
them. Shrinking the figures is not a lever either: the same report converted
to the same page count at 3.4, 4.0 and 4.5 inches, and gained a page
only at 4.8.

**Write to the target, not to the cap.** Every section at its cap comes to a
report the page limit cannot hold; the targets are what was measured against
the paper. A section under its target is not a section that failed to fill a
quota.

**This file says what each section has to contain, not how to word it.** Every
sentence of the report is written by the model. `report/build_report.py` reads
`SKILL.md`, this file, `style.md` and `prompt.md`, and refuses the conversion
if any run of ten or more words appears both in one of them and in the report:
an instruction pasted into a report reads as an instruction, and that costs
marks. The reference list is the one exception - a citation is copied
character for character from the "Full citations" table of `report_facts.md`,
because that is an accuracy requirement, not a stylistic one.

**The headings below are fixed.** Use them exactly, in this order, spelled this
way, and copy them from the table below rather than from the section titles
further down this file: those carry an italic annotation line underneath saying
which tables and figures the section holds, and an earlier run pasted that
annotation into the heading, which left every section unmatched by the budget. They are what the word budget is keyed on, and a heading that does not
match leaves its section unchecked. Do not add sections, a table of contents, a
list of abbreviations, or acknowledgements.

| heading | target | cap |
|---|---|---|
| `## Abstract` | 100 | 120 |
| `## 1. Summary` | 90 | 110 |
| `## 2. Databases and what was extracted` | 275 | 330 |
| `## 3. How the data were linked` | 265 | 320 |
| `## 4. Mechanism and measurements` | 380 | 455 |
| `## 5. The proposed combination and its limits` | 545 | 655 |
| `## 6. Psychiatric association` | 95 | 115 |
| `## 7. Interindividual variation` | 175 | 210 |
| `## 8. Attempts and corrections` | 95 | 115 |
| `## 9. Limitations` | 95 | 115 |
| `## 10. References` | 395 | 475 |

These are the caps `report/build_report.py` enforces, and that script is the
authority: if this table and the script ever disagree, the script wins and this
table is the stale one.

**The target is repeated as the first line of every section below, as an
instruction with the number in it.** Write to that number. The cap is the point
at which the conversion starts reporting the section, and the total of the caps
is refused outright, so a section written to its cap leaves nothing for the one
that needs the room. Four runs in a row came out between 1,900 and 5,800 words
because the targets were given only in this table and read as background
(attempt_log.md row 100).

**Every figure is inserted by an image line that this file writes out in full,
in the section it belongs to.** Reproduce the line; write the caption. Which
file holds which figure is not something to work out from a description, and a
run that had to guess a file name left 9 of the 15 figures out of the report.
Do not open the image files themselves - they are not in the reading list, and
nothing in a caption depends on seeing the pixels: what each figure shows,
concludes and cannot show is in `experiment/figure_notes_v1.md`.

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

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 100 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

Four sentences. What was asked, what was integrated, what was found, what it does
not show. No citations, no figure references. State the number of databases and
the number of genes once each.

## 1. Summary

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 90 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

Why pyrethroids and psychotropic substances are worth looking at together.
Three points, each in your own sentence: where both act, which enzyme family
clears both, and the fact that people differ in that family. Name the five
study compounds here, and **put piperonyl butoxide first in that list**. A
list that ends "... prallethrin and piperonyl butoxide" has a pyrethroid and
the synergist joined by *and* in its last two places, which is the shape of a
proposed pair; naming the synergist first removes the ambiguity without
changing a fact. State the question in
one sentence at the end of the section. Do not review the literature here.

## 2. Databases and what was extracted

*Required content R1. Carries Table 1, Figure 1 and Figure 2. This annotation is not part of the heading.*

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 275 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

**Print the image lines below exactly as written, each on a line of its own,
at the point in this section where the figure is discussed.** The path and the
figure number are layout and are not yours to change or to guess; replace only
the word CAPTION with the caption you write, following the caption rules at
the end of this file. A figure whose image line is absent is a missing figure
and stops the conversion.

`![Figure 1. CAPTION](experiment/fig_01_db_coverage.png)`
`![Figure 2. CAPTION](experiment/fig_14_y_confound_v1.png)`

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
are not Y-linked. The significant pathway count falls from 49 to 5. Name which
pathways survive (the immediate-early ones; the genes carrying them are EGR3,
FOSB, FOSL1 and ID1) and which collapse (the translation and ribosome ones,
carried by EIF1AY and RPS4Y1). Then one sentence of your own on what this
licenses - what the Y-linked genes separate, what they do not separate, and
that they are therefore set aside from here on. Also state what a "not
returned" marking means, and how it differs from an FDR that was tested and
came out non-significant.

Prose: name what each database contributed that no other one could. One sentence
each for the ones that carry the argument (GEO, CTD, ChEMBL, PubChem, Open
Targets, UniProt, Europe PMC); group the rest. This section also carries the two
curation statements required by `SKILL.md` section 3.0: the decamethrin merge,
with both CAS numbers and the stereochemistry difference, and why cypermethrin is
not a study compound (`no_entry` in one place, `NA` in the others). End with the access constraint. Two facts
belong in it and the sentence is yours: which services the container's network
reached before 2026-12-17 (the EBI-hosted ones), and that the host list was
widened on that date so every database was collected in the same container.
Do not write that part of the collection ran on another machine - a plan for
that exists in `experiment/codex_prompts/` and was never carried out.

## 3. How the data were linked

*Required content R2. Carries Figure 3 and Figure 4. This annotation is not part of the heading.*

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 265 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

**Print the image lines below exactly as written, each on a line of its own,
at the point in this section where the figure is discussed.** The path and the
figure number are layout and are not yours to change or to guess; replace only
the word CAPTION with the caption you write, following the caption rules at
the end of this file. A figure whose image line is absent is a missing figure
and stops the conversion.

`![Figure 3. CAPTION](experiment/fig_05_integration_map.png)`
`![Figure 4. CAPTION](experiment/fig_06_literature_support.png)`

This section is worth as much as the results. Be concrete.

**Figure 3** is `fig_05_integration_map.png`: the join map, solid and dotted
edges distinguished. **Figure 4** is `fig_06_literature_support.png`: how much
indexed work stands behind each claim group. In one sentence, say what a hit count
measures and what it does not, and that no number in this report rests on one.

Cover: the identifier used at each join (Entrez GeneID, Ensembl gene, UniProt
accession, CAS number, PMID), what was done when identifiers disagreed, and why
the blood transcriptome is the hub rather than the chemicals. Name one join that
was hard and say how it was resolved: the deltamethrin CAS discrepancy in
`experiment/search_log.md`.

State the one join that failed: INCB controlled substances against ChEMBL's
curated metabolism table. Give the rate from `report_facts.md` and say why the
two sets barely overlap.

## 4. Mechanism and measurements

*Required content R3. Carries Figure 5 to Figure 9 and Table 3. This annotation is not part of the heading.*

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 380 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

**Print the image lines below exactly as written, each on a line of its own,
at the point in this section where the figure is discussed.** The path and the
figure number are layout and are not yours to change or to guess; replace only
the word CAPTION with the caption you write, following the caption rules at
the end of this file. A figure whose image line is absent is a missing figure
and stops the conversion.

`![Figure 5. CAPTION](experiment/fig_15_pxr_cyp_measurements_v1.png)`
`![Figure 6. CAPTION](experiment/fig_04_mechanism_chain.png)`
`![Figure 7. CAPTION](experiment/fig_12_assay_roles_v1.png)`
`![Figure 8. CAPTION](experiment/fig_10_docking_two_enzymes_v1.png)`
`![Figure 9. CAPTION](experiment/fig_11_docking_score_vs_size_v1.png)`

The measurements the combination is chosen from. The combination itself is
section 5. These two were one section until the fourth draft, and it ran over
its word cap every time (2,091 / 1,424 / 1,990 against 1,400), so the
measurements and the argument now have a section each. Read `SKILL.md` section
5.1 in full before writing either. The order below is the order the rules
require.

**The mechanism first.** Three steps, each written as your own sentence:

1. the compounds activate PXR (NR1I2) - per-compound human and rat record
   counts from `report_facts.md`;
2. what PXR induces - three enzymes and one transporter: CYP3A4, CYP2B6,
   CYP2C9, ABCB1. Mark this step as **reported** (STRING neighbourhood and
   literature), not measured here;
3. piperonyl butoxide inhibits CYP3A4, the same isoform that clears the
   psychotropic drugs.

Then the tension, in its own short paragraph. Put three things in it and word
them yourself:

- the direction induction moves the enzyme;
- the direction inhibition moves it;
- that the ranges overlap, and what follows for a mixture's net direction.

Do not smooth this over.

**The concentrations for the first two steps go in Figure 5**,
`fig_15_pxr_cyp_measurements_v1.png`, not in the sentences. Every PXR and CYP3A4 record ChEMBL holds for these
compounds is a marker there; marker shape encodes the species and colour the
kind of measurement. The prose gives one line of its own that points the
reader to Figure 5 for the individual concentrations and says that species and
kind of measurement are recorded there per record. Then have it say only what the figure
cannot settle: name the three kinds of experiment sharing the one axis (a qHTS
potency, a binding AC50, an enzyme IC50) and what that forbids when reading
positions across colours. Four or more values in a row, separated by commas, are refused
by `report/build_report.py`; a range may be given as its two end values and a
single decisive number may be stated (SKILL.md 5.1.3). Two compounds have no record in this source:
say what their NA lanes mean, and that it is not a zero.

**Figure 6** is `fig_04_mechanism_chain.png`, the last step of the chain. It
draws the ATC class N drugs that ChEMBL records as cleared by this argument's
enzymes, and the number of enzymes on each drug's record. One sentence below
it, whose second half carries the limit: say what the bar actually counts
(curated metabolism records) and therefore what a long bar does and does not
mean about the drug. This figure used to carry the PXR
and CYP3A4 concentrations as two summary panels; they were removed because
Figure 5 now holds the same records in full.

Figure 7 comes next, and with it the roles behind the word "Active"
(`fig_12_assay_roles_v1.png`). Before any compound is called an inhibitor, give the split of the 292 PubChem
ADME records by endpoint (126 inhibition, 88 gene-expression, 62 receptor) and
say what that does to the word "Active" - one label, a different claim under
each endpoint. Then two sentences of your own: the CYP3A4 inhibition tallies
for piperonyl butoxide (7 of 7 Active) and permethrin (0 of 4), and what that
difference means for their roles; and which endpoint bifenthrin's CYP3A4
Actives mostly come from. Say in the caption sentence that the panels pool all target genes, so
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

1. why CYP2C19 is here at all. Cite Hedges et al., 2019 (Xenobiotica, PMID
   29779438) and say what it measured, at which enzyme, and what that implies
   for an argument built on CYP3A4 - the consequence is the point, so write it
   yourself rather than lifting a clause from this file;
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

In the caption, and again in the prose, rule out comparing the two panels
against each other, and give the reason: different structures, different search
boxes, a score that is not calibrated. Then name the comparison that is
allowed - compounds within one enzyme - in a sentence of your own.

**Figure 9** is `fig_11_docking_score_vs_size_v1.png`. Place it immediately
after the docking passage: it carries the evidence for the limit just stated.
Write two sentences below it, both yours. In the first, report what the score
tracks (the heavy-atom count, with both correlation values from the fact
sheet) and where the three compounds that have measured inhibition data sit
against that trend. In the second, say which kind of evidence decides when a
measured assay and a docking score disagree. In the caption, say what the
trend line is not.

**Table 3**: the docking summary, from `docking_summary_v1.csv`. Columns:
enzyme, ligand, role, mean score over three runs, spread between runs. Give
the re-docking RMSD per enzyme in the table caption, not in a second table.

## 5. The proposed combination and its limits

*Required content R3. Carries Figure 10 to Figure 12 and Table 2. This annotation is not part of the heading.*

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 545 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

**Print the image lines below exactly as written, each on a line of its own,
at the point in this section where the figure is discussed.** The path and the
figure number are layout and are not yours to change or to guess; replace only
the word CAPTION with the caption you write, following the caption rules at
the end of this file. A figure whose image line is absent is a missing figure
and stops the conversion.

`![Figure 10. CAPTION](experiment/fig_16_gene_set_overlap_v1.png)`
`![Figure 11. CAPTION](experiment/fig_08_method_comparison_v1.png)`
`![Figure 12. CAPTION](experiment/fig_09_ctd_sensitivity_v1.png)`

**The first paragraph of this section is the verdict, and it is written before
anything is qualified.** A reader who stops after three sentences must still
have the answer. Open with these three statements, in this order and in your
own prose:

1. which combination is proposed - permethrin and piperonyl butoxide, both
   named;
2. the role each one holds at CYP3A4, and the measurement behind it: for
   piperonyl butoxide, Active on every inhibition endpoint tested, over the
   concentration range the fact sheet gives; for permethrin, no inhibition
   record at that enzyme. Say which side that puts it on, and that the
   measured biotransformation literature puts it on the same side;
3. that the two are used on people together in registered trials, and what
   that adds to a shared enzyme that only a paper route would not have;

and then, in one sentence of your own, the consequence: a combined exposure
through that shared enzyme could change clearance, with direction and size not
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
anywhere in this paragraph. Where the shared enzyme is named, say what
`SKILL.md` 5.1 rule 0.3 requires - the shared enzyme, the possible change in
clearance, and the fact that direction and size were not measured - in your own
sentence, never an effect-size claim.

`fig_07_combination_axes.png` is **not used**. It counts inhibition records
and gene-expression records in one bar, and "do not pool records that make
different claims" is the error this project caught in `attempt_log.md` row 21.
Using that figure as evidence would put the report at odds with its own
correction, and a caveat in the caption does not fix it. The role split is
Figure 7's job. The file stays in `experiment/`; it does not go in the report.

**Figure 10** is `fig_16_gene_set_overlap_v1.png`, the overlap of the five
compounds' human gene sets, and it comes first of the three figures here,
before the method comparison. It carries the shared-gene counts, so the prose
does not: write one sentence saying how little the sets overlap and where the
proposed pair's own column falls among them, and one sentence saying what the
figure cannot show. That second sentence carries two things: what set size
actually follows (CTD's coverage, so an intersection is not a relationship's
strength), and how to read the two pairs with no shared gene. No numbers in
either sentence - the counts are in the figure and in Table 2.

Figure 11 is `fig_08_method_comparison_v1.png`, and it goes immediately after the
combination paragraph and before the counter-examples. Three sentences of prose
go with it and all three facts are required:

1. name the three methods (shared gene count, Jaccard similarity, shared
   pathway count), say what they have in common - every one of them reaches
   the genes through CTD and nothing else - and draw the consequence for a
   rank;
2. how far a pair's **position** moves between the three methods (**up to five
   places**);
3. how many of the ten pairs **tie** under method 3 (**six**) and why (the
   Reactome pathways were collapsed to their top-level pathways). Write a tie
   as a tie, not as an order.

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

## 6. Psychiatric association

*Extra credit. Carries Figure 13 and Table 4. This annotation is not part of the heading.*

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 95 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

**Print the image line below exactly as written, each on a line of its own, at
the point in this section where the figure is discussed.** The path and the
figure number are layout and are not yours to change or to guess; replace only
the word CAPTION with the caption you write, following the caption rules at
the end of this file. A figure whose image line is absent is a missing figure
and stops the conversion.

`![Figure 13. CAPTION](experiment/fig_02_psychiatric_landscape.png)`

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

Prose: say how the associations are distributed over the gene set - whether
they concentrate or spread - and give the figure for it from
`n_genes_carrying_the_ten_strongest_associations`. Note
where GWAS Catalog agrees with Open Targets and where it does not, using the
"no record" rows. The score is Open Targets' aggregate of its own evidence
types: it is not an effect size and not a probability, and the report says so
once.

## 7. Interindividual variation

*Extra credit. Carries Figure 14, Figure 15 and Table 5. This annotation is not part of the heading.*

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 175 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

**Print the image lines below exactly as written, each on a line of its own,
at the point in this section where the figure is discussed.** The path and the
figure number are layout and are not yours to change or to guess; replace only
the word CAPTION with the caption you write, following the caption rules at
the end of this file. A figure whose image line is absent is a missing figure
and stops the conversion.

`![Figure 14. CAPTION](experiment/fig_03_variability.png)`
`![Figure 15. CAPTION](experiment/fig_13_cpic_populations_v1.png)`

The word in every sentence of this section is **allele**. CPIC gave allele
frequencies; allele function was not joined, so what fraction of people are slow
metabolisers is not known here and no frequency in this report describes a
metaboliser group. `report/build_report.py` refuses the other word beside
"frequency", and this instruction does not spell the wrong sentence out, because
four drafts in a row copied the example instead of the rule.

**Figure 14** is `fig_03_variability.png`. **Figure 15** is
`fig_13_cpic_populations_v1.png`, which draws, for five CYP enzymes across nine
population groups, the share of CPIC-catalogued alleles that are not *1. Say
three things in your own words: that allele function could not be joined, and
why (the CPIC export pairs function labels with diplotypes ambiguously); what
the figure therefore counts, and what it does not; and that three cells carry
no record and are marked as such. **Table 5**: per enzyme, annotated
variants / clinically significant variants / variants with a reported frequency,
from `report_facts.md`.

Prose: that the clearance route is not the same in everybody. Give the variant
load for the isoforms that matter most, say what fraction carries a clinical
significance, and then connect it back to section 5 in a sentence of your own -
the point to make is that a shared route matters most where an enzyme is
already slow. Give the CPIC allele frequencies from
the "Share of catalogued alleles that are not *1, by population group" table of
`report_facts.md` - that table is where those numbers live, and quote at most
four cells from it rather than repeating the figure.

## 8. Attempts and corrections

*Carries Table 6. This annotation is not part of the heading.*

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 95 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

**Table 6**: from the "Corrections that changed an answer" section of
`report_facts.md`. Columns: what was tried, what came out, what changed because
of it. One row per correction listed there, and none of your own.
(`experiment/attempt_log.md` is the full record, in Korean, and it is outside
the reading list: the English rows you need were moved into the fact sheet.)

Prose: name the corrections that changed an answer - the assay-role split, the
withdrawal of the ranking, and the shared genes being recounted on the human
join - and say, for each, what changed because of it. Name the CTD sensitivity test here only as one
of the checks that were run, without its numbers: it does its work in
section 5. This section is evidence that the analysis was
checked, so write it as a record and not as an apology.

## 9. Limitations

*Carries Table 7. This annotation is not part of the heading.*

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 95 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

**Table 7 carries the caveats that changed an answer, and the word limit above
is all the prose this section gets.** Columns: `#`, `caveat`, `what it
affects`. One row for each caveat the sentence under the caveat list in
`report_facts.md` names, and no others - those are the ones whose discovery
moved an answer this project had already written down. Cut each to one
sentence and do not soften it. **Write the number in the `#` column as `C1`,
`C2` and so on, keeping the number the fact sheet gives it, not bare and not
renumbered from one.** A bare integer in that column is read as a quantity by
the number check, and the caveat numbers are not values in the fact sheet, so
the conversion stops. The `what it affects` cell names the section or claim it
shakes.

**The rest of the caveats are not dropped and not tabulated.** Write one
sentence saying how many caveats the project records in all, that the table
holds the ones that changed an answer, and that the others are standing
cautions kept in `skill/report_facts.md` and `experiment/attempt_log.md`. Both
counts come from the fact sheet. Every caveat was in this table until
2026-12-21: 36 rows of sentences, which is not required content and cost about
a page and a half of a 20-page limit.

Under the table: two or three sentences reading the table, and one sentence on
what would settle the question. That experiment has three features to name -
a concentration-response design, human hepatocytes dosed with the mixture, and
genotyped donors - and you write the sentence. Nothing else. Everything that
wants more room goes in the table.

## 10. References

<!-- LENGTH RULE FOR THIS SECTION - THIS BLOCK IS NOT PART OF THE REPORT.
Do not print it, do not paraphrase it, do not state the number anywhere in
the report.
Write this section in 395 words of prose or fewer. Words inside a table cell
and words inside a figure caption are not counted against that number.
A caption has its own limit instead: two sentences and at most 50 words
(figure placement rules at the end of this file).
-->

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

## Table rules

- **Keep a table to six columns or fewer.** A4 holds about six columns of
  readable text. A nine-column table was submitted once and the converter
  broke the compound names across lines, so the page read "bifenthri n" and
  "permet hrin". Split a wide table into two, or move a column into the
  caption.
- **Say a qualifier once, in the column heading or in the caption, never in
  every cell.** A cell holds the value. Ten rows each ending "(symbol join,
  species pooled)" widen that column by the width of those words and take
  the width from the columns that carry the names.
- **The caption carries what the column heading cannot fit**, under the same
  two-sentence rule as a figure caption.

## Figure placement rules

- **An image line stands on a line of its own, with a blank line before it
  and a blank line after it.** Markdown folds an image that follows text
  straight into that paragraph, and the figure is then rendered inside the
  prose; it happened to one figure in a generated report and the checker
  refuses it now.
- **The image line is given in full in each section above. Reproduce it and
  write the caption into it.** Nothing in the line changes: not the path, not
  the figure number, not the order the lines are given in. The word CAPTION is
  the only part that is replaced, and a line still carrying it stops the
  conversion.
- **Caption numbers run in order of appearance, Figure 1 to Figure 15.** The
  number in the file name is the order the figures were built, not the order they
  are read, which is why the two disagree; the numbering above is already correct
  and is not recalculated. Refer to a figure in the text by its caption number.
- Every figure is referenced in the text before it appears, and no figure appears
  without being discussed. **In the text a figure is called "in Figure N", never
  "Figure N." at the start of a sentence**: the caption and the sentence under it
  then both look like captions, and a draft came out numbered 1, 1, 2, 2.
- **Caption format: two sentences, 50 words at the most.** **Figure N.** then
  one sentence saying what the figure shows, then one saying what the figure
  **cannot** show. The second comes from `experiment/figure_notes_v1.md`, is
  not invented, and is the one sentence a caption may not drop. What to
  conclude goes in the single sentence under the figure, not in the caption.
- **Do not repeat in a caption what the prose beside the figure already
  says.** A caption that restates the paragraph costs paper twice and tells
  the reader nothing new. One run wrote captions averaging 131 words,
  1,973 words over the fifteen figures against 2,613 words of body prose,
  almost all of it the neighbouring sentences again; cutting them to 974 words
  removed no content and took two pages off the converted report.
- **The limit goes in the caption, and nowhere else.** The caption is where a
  reader meets the figure. Under the figure, write **one** sentence - the
  reading - and do not restate the limit the caption already carries. Writing
  it twice was costing about fifteen words a figure in a report that is trying
  to be short.
- `report/build_report.py --check` counts caption words, refuses a caption
  over 50, and counts them towards the estimated page count: they are not in
  the section budget, but they are on the paper.
- The explanatory block inside the image is a headline now: the figure's
  conclusion and its sharpest limit, two or three lines. Everything that used
  to sit there is in `figure_notes_v1.md`. Do not repeat the headline.
- Source and retrieval date are already inside the image. Do not repeat them.

## Length check before you finish

**The claims in the last table of `report_facts.md` have to survive.** That
table lists what the report may not lose - the counter-examples, the absences
and the limits - with the words that show each one is still there. Write each
claim in your own words; the checker asks only whether the claim is somewhere
in the report, because one run shortened its captions and a counter-example
went with them.

Run `python3 report/build_report.py --check <your file>`. With no path it checks `report/report.md`, and `report/report_draft.md` while the report is still being written, so a draft under any other name is given to it as an argument. It counts prose per section
against the table above, refuses a section over its cap, refuses a missing
heading, and refuses a report that does not reference
`fig_08_method_comparison_v1.png`, `fig_09_ctd_sensitivity_v1.png`,
`fig_10_docking_two_enzymes_v1.png`, `fig_11_docking_score_vs_size_v1.png`,
`fig_12_assay_roles_v1.png`, `fig_13_cpic_populations_v1.png`,
`fig_14_y_confound_v1.png` and `fig_15_pxr_cyp_measurements_v1.png`. It also
refuses a run of four or more values written out in prose. Fix what it reports
before delivering.

The conversion step inserts every figure at 4.5 inches wide, about three quarters
of the body width, so that one figure does not take a whole page, and
it prints the measured page count of the pdf. The cap is 20. If the count is
over it, do not shrink the figures or the type and do not move prose into a
table: cut prose, starting with the sections the same output shows furthest
over their target, and keep every counter-example, absence and limit.
