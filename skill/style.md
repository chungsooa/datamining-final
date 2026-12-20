# Style rules for the report

The report is read by someone who knows the field and has ten minutes. Write for
that reader. Every rule below exists because the first drafts broke it.

## The three habits that matter most

**Lead with the finding.** Put the result in the first sentence of a paragraph
and the support after it. Do not build up to a conclusion over four sentences.

**One idea per sentence.** If a sentence has two clauses joined by "and" or "as
well as", it is usually two sentences.

**Cut the sentence that says what you are about to say.** "In this section we
examine the relationship between X and Y" is not a sentence, it is a delay.

## Banned phrasings, with the rewrite

| do not write | write instead |
|---|---|
| It is important to note that the overlap was small. | The overlap was small. |
| This analysis aims to investigate whether... | This report asks whether... |
| A comprehensive and multifaceted approach was taken. | (name the databases, and give the count from `report_facts.md`) |
| The results clearly demonstrate a strong relationship. | Four databases report the same link. |
| Delve into / shed light on / underscore / highlight the importance of | examine / show / is / matters because |
| It should be emphasized that limitations exist. | Three limitations affect this result. |
| In conclusion, it can be said that... | (delete; just say it) |
| plays a crucial role in | (name what it does) |
| a wide range of / a variety of / numerous | (give the number) |
| robust, novel, cutting-edge, significant (when not statistical) | (delete, or give the measurement) |
| Furthermore, Moreover, Additionally (as a paragraph opener) | (delete, or join to the previous sentence) |
| This finding suggests the possibility that there may be a potential link. | The databases point the same way. Nothing was measured end to end. |
| a greater than additive effect is plausible | (say three things in your own words: the shared enzyme by name, that a combined exposure could change clearance through it, and that the direction and size were not measured here) |
| more than additive / supra-additive / sub-additive | (same rewrite; no mixture was measured, so no combined effect can be sized) |
| synergistic, synergism, synergise, synergize | (name the shared enzyme instead, then say the combined effect was not measured) |
| potentiate, potentiates, potentiation, enhances the effect of | inhibits the enzyme that clears it; what that does to the combined effect was not measured |
| acts in concert with / works together with | shares a clearance route with |

"Significant" is reserved for statistical significance with a p-value beside it.
Anywhere else, delete it.

## What to say instead of a synergy claim

The brief asks why synergy is plausible. No database in this project holds an
observation of the two compounds measured **together**, so the report explains a
shared route and stops there. Say these three things, in your own words, and
nothing stronger:

1. the two compounds act on the **same enzyme**, named;
2. a **combined exposure could change clearance** through that enzyme;
3. the **direction and size of that change were not measured** in this project.

Do not copy a sentence out of this file or out of `SKILL.md`. These instruction
files say what has to be said; the report says it in the report's own prose, and
an instruction's sentence pasted into a report reads as one.

The words in the table above are banned because each of them sizes an effect
that was never measured. "Greater than additive" is a classification, and
section 5.1 rule 2 of `SKILL.md` says this project does not classify. Naming the
shared enzyme is the whole of the claim.

A banned word is allowed in a sentence that denies it: "no additive, synergistic
or antagonistic classification was made" is required by section 5.1, and
`report/build_report.py` reads the negation and lets it through.

## Sentence and paragraph shape

- Sentences: 25 words or fewer. If one runs longer, split it.
- Paragraphs: 2 to 5 sentences. A one-sentence paragraph is allowed when the
  sentence is the point of the section.
- No sentence begins with "There is" or "There are" when a subject is available.
- Active voice by default. Passive is right when the actor does not matter:
  "FOSB was reported to increase" is fine; "it was decided to exclude" is not.
- No rhetorical questions.
- No em dashes. Use a comma, a full stop, or a colon.
- No bullet list where two sentences would do. Lists are for parallel items of
  the same kind, not for avoiding prose.

## Numbers

- Write a number once. If it is on a figure or in a table, do not repeat it in
  the prose unless the argument turns on it.
- Give units every time: uM, nM, not "a low concentration".
- Keep the precision of the source. If `report_facts.md` says 3 uM, write 3 uM,
  not "approximately 3 uM" and not "3.0 uM".
- **Concentrations: three significant figures, no more.** 0.0453 uM, 11.2 uM,
  3.66 uM. Not 0.045293 uM, not 11.2202 uM. The extra decimals come out of a
  log-scale curve fit, not out of the assay, and writing them claims a precision
  the measurement does not have. `report_facts.md` is already rounded this way,
  so copying what it says is enough; do not go back to a csv for more digits.
- **Every quantity is written as a digit, never as a word.** 11 samples, not
  eleven samples. 3 runs, not three runs. 10 pairs, not ten pairs. The example
  numbers here are not this project's values; take those from
  `report_facts.md`.
  **"one" and "two" stay words**, because they read as grammar rather than as
  measurements and the checker allows them: write "the two compounds", not
  "the 2 compounds", and "one of the pairs", not "1 of the pairs". A count that
  comes from the fact sheet is still a digit even when it is 1 or 2. This is
  not a matter of taste: every number in the report is checked against
  `report_facts.md`, and a number spelled as a word slips past that check,
  which is how two invented numbers reached an earlier draft.
  `report/build_report.py` refuses the words three to twenty, thirty, forty,
  fifty, sixty, seventy, eighty, ninety, hundred and thousand anywhere but the
  reference list and the headings. A number that opens a sentence is reworded
  so that it does not: "3 runs were made" becomes "the docking ran 3 times".
- Large counts take thousands separators: 20,963 not 20963.
- Percentages need their denominator: "3 of 373 (0.8 %)", not "0.8 %".

## Naming things

- First use: full name with the identifier. "Pregnane X receptor (PXR, gene
  NR1I2)". After that, the short form.
- Gene symbols in the standard form: FOSB, NR4A2, CYP3A4. Not Fosb, not cyp3a4.
- Database names as their owners write them: Open Targets, GWAS Catalog, Europe
  PMC, ChEMBL, UniProt, CTD, STRING, KEGG, Reactome, AOP-Wiki.
- "Piperonyl butoxide" on first use, "the synergist" or "PBO" after.
- Call the dataset by its accession, GSE251778, not "the GEO dataset".

## Hedging

Hedge once, in the right place, and then stop. A sentence that already says
"consistent with" does not also need "may", "could" and "potentially". Pick the
verb that matches the evidence (see rule 5 in `SKILL.md`) and let it carry the
uncertainty.

Wrong: *These results may potentially suggest a possible mechanism that could
conceivably contribute to increased risk.*

Right: *&lt;observation&gt; is consistent with &lt;the mechanism on record&gt;.
&lt;What was not measured&gt; was not measured.* Two short sentences: the claim at
the strength the evidence carries, then the limit. Fill the slots from the
report's own content; the shape is the instruction, not the wording.

## What a figure paragraph looks like

Three sentences, in this order, written from the report's own content:

1. **What to look at** - the compounds or genes the panel shows, the quantity on
   the axis, and the figure and panel number in brackets. Values come from
   `report_facts.md` only, and a range is written as its two ends.
2. **What it means** - the one step of the mechanism this panel supports, in a
   sentence that could be wrong if the panel said something else.
3. **The caveat** - what the panel cannot settle: a species difference, two
   kinds of measurement that are not comparable, a missing lane, or a count
   that reflects coverage rather than biology. `experiment/figure_notes_v1.md`
   has the caveat for each figure.

No worked example is given here on purpose. A model copying an example sentence
produces a report in the instruction file's voice, and the fixed numbers in an
example go stale the moment the data changes.

## The last pass

Before delivering, read each paragraph and ask: would deleting this sentence lose
a fact? If not, delete it. Then count the words against `outline.md`.
