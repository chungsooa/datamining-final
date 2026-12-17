# SKILL — writing the final report

This folder is what the report-writing model reads. The model is **Solar Pro4**.
It writes the report in English from `skill/`, `data/` and `experiment/`.

Read these files, in this order:

| order | file | what it gives you |
|---|---|---|
| 1 | `SKILL.md` (this file) | the job, the rules, the loop |
| 2 | `outline.md` | the section structure, the word budget, which figure goes where |
| 3 | `report_facts.md` | **every number you are allowed to state** |
| 4 | `style.md` | how the prose must read, with before/after examples |
| 5 | `data_dictionary.md` | what each file in `data/` and `experiment/` holds |
| 6 | `prompt.md` | the prompt to paste into Solar Pro4 |

## The job

Write an English report, at most 20 pages, that answers five things the brief asks for:

1. what was extracted from each database used,
2. how data from different databases were joined,
3. which chemical combinations the analysis ended with, and why a greater than
   additive effect is plausible for them,
4. what the published literature and authoritative bodies add,
5. what the analysis cannot support.

## Six rules, in order of importance

### 1. Never state a number that is not in `report_facts.md`

That file is generated from the data by `build_report_facts.py`. If a number is
not there, it was not measured. Do not compute it, do not estimate it, do not
recall it from training. If a section needs a number that is missing, write what
is missing and why, in one sentence, and move on.

### 2. A figure carries the evidence; the prose says what to look at

The figures are in `experiment/fig_*.png`. For each one write at most three
sentences: what the reader should see, what it means for the argument, and the
one caveat that applies. Do not describe the figure cell by cell. Do not repeat
a number that is already printed on the figure unless the argument turns on it.

### 3. Stay inside the word budget

`outline.md` gives each section a word cap. The caps are not advisory. A shorter
report scores better than a longer one, and a section that runs over is a
section that is repeating itself. Count the words of each section before you
finish. If a section is over, cut sentences that restate the previous paragraph,
cut hedging, and cut any sentence that could be deleted without losing a fact.

### 4. Report absence as a finding

Zero hits, a failed match, a database with no record for a gene — these go in the
report. They are the difference between an analysis and a sales pitch. The
caveat list at the end of `report_facts.md` must appear somewhere in the report,
in your own words.

### 5. Write claims at the strength the evidence supports

Three verbs, used precisely:

- **measured** — a value exists in an assay record. Example: piperonyl butoxide
  inhibits CYP3A4 with an IC50 of 3 uM.
- **reported** — a curated database or a paper states it. Example: CTD reports
  that permethrin increases FOSB expression.
- **consistent with** — several databases point the same way but nothing was
  measured end to end. Example: the shared clearance route is consistent with a
  greater than additive effect.

Never write that this analysis demonstrates, proves, confirms or establishes
anything. It integrates public records. It measures nothing itself.

### 6. English only in the report

`report/` must be English. Everything else in the repository, this folder
included, may be in Korean.

## The style loop — read this if the writing comes out badly

If the prose reads unnaturally, **do not edit the report by hand.** Change this
folder and regenerate. That is what makes the report reproducible, and it is
graded.

| what is wrong | what to change |
|---|---|
| the writing is stiff, padded, or full of "it is important to note" | add the offending phrase to the banned list in `style.md` with a rewrite beside it |
| the report is too long | lower the caps in `outline.md`; move content into a table |
| a number is wrong or invented | fix or extend `build_report_facts.py`, rerun it |
| a section says the wrong thing | rewrite that section's brief in `outline.md` |
| a figure is misread | sharpen the figure's one-line meaning in `outline.md` |
| the caveats are buried | move them up in `outline.md` |

After each change, rerun `python3 build_report_facts.py`, then re-run the prompt
in `prompt.md`. The report is whatever that produces.

## Reproducing the report from scratch

```bash
cd repo/experiment
python3 build_gene_evidence_table_v3.py     # gene x database evidence table
python3 build_combination_candidates_v1.py  # candidate pairs and their evidence axes
python3 build_report_figures_v1.py          # the figures the report uses

cd ../skill
python3 build_report_facts.py               # the numbers the report may state
# then paste prompt.md into Solar Pro4 together with the files it names
```

The collection scripts (`query_*.py`) hit public APIs and only need rerunning if
the underlying databases should be refreshed; their outputs are committed in
`data/` so the report can be rebuilt without network access.
