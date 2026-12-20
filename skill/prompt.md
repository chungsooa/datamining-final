# Solar Pro4 prompt

Two ways to run this. Both produce the same report; use whichever you have.

---

## A. By hand (no API key)

Open Solar Pro4 in the Upstage console or playground. Attach or paste, in this order:

1. `skill/SKILL.md`
2. `skill/outline.md`
3. `skill/report_facts.md`
4. `skill/style.md`
5. `skill/data_dictionary.md`

Then paste the block between the lines below as your message.

If the context window will not hold all five, drop `data_dictionary.md` first —
it is reference, not instruction. Never drop `report_facts.md`.

If the model's context still will not hold it, write the report in two passes:
ask for sections 1 to 5 in the first message and sections 6 to 10 in the second,
pasting the first pass back in as context. Say which pass you are on in the first
line of the message.

---

## B. Through the API

`run_solar.py` in this folder does the same thing. It needs `UPSTAGE_API_KEY` in
the environment and nothing else:

```bash
export UPSTAGE_API_KEY=...        # do not commit this
cd skill
python3 run_solar.py              # writes ../report/report_draft.md
python3 run_solar.py --rounds 6   # the same, with more repair rounds
python3 run_solar.py --check      # word counts per section against outline.md
```

The script sends exactly the prompt below with the same five files attached, so
the two routes are interchangeable.

It also runs the loop for you: it writes the draft, runs
`report/build_report.py --check` on it, sends the problems back to the model,
and repeats until the checker reports none or the round limit is reached
(4 by default). Route A is the same loop done by hand, and it is not optional
in either route - the one run that passed took four rounds.

---

## The prompt

Paste everything between the two rules.

---

You are writing the final report for a data-mining project. The report is in
English, at most 20 pages, and will be graded on how well its figures and tables
carry the argument, how clearly it explains the way separate databases were
joined, and whether it stays short.

Follow `SKILL.md` as your instructions and `outline.md` as your structure.
**Each section of `outline.md` opens with the number of words of prose it gets.
Write to that number.** Keeping the whole report short is worth marks, and a
section written up to its cap takes the room another section needs.

**Read only these files: `skill/SKILL.md`, `skill/outline.md`,
`skill/report_facts.md`, `skill/style.md`, `skill/data_dictionary.md` and
`experiment/figure_notes_v1.md`.** The figure images themselves are not read
and are not opened: `outline.md` writes out the image line for every figure,
with the path and the number already in it, and `figure_notes_v1.md` says what
each one shows, concludes and cannot show. `figure_notes_v1.md` is there for one purpose: the sentence in each
figure's caption saying what the figure cannot show is taken from it, not
invented. It goes in the caption, never also in the prose under the figure,
which is one sentence long. Take wording from it and numbers from `report_facts.md`. The logs under `experiment/`
are not a source for the report: the fifth draft read `attempt_log.md`,
`docking_log_v1.md`, `search_log.md` and `method_notes_v1.md` and took numbers
out of them that the fact sheet had never checked. Every number the report may
state is in `report_facts.md`; if one you want is missing, say in one sentence
that it is not available and go on.

**Read only the files inside this repository folder** - `data/`, `experiment/`,
`skill/`, `report/` and the files beside them. Nothing from a parent folder,
a home directory or another project. If you find a second `skill/`, a second
`outline.md`, a second `style.md` or a second `report_facts.md` anywhere, stop
and report every path you found instead of choosing between them: a run in
December 2026 read another project's outline and style (a PARP1 virtual
screening study) alongside this project's `report_facts.md`. This report is
about pyrethroid insecticides and CYP-mediated clearance; a file about another
target or another technique is not this project's.

These rules override anything else:

1. **Every number you write must appear in `report_facts.md`.** Do not compute,
   estimate, round or recall any other number. If a number you need is not there,
   write one sentence saying it is not available and continue.
2. **Match the verb to the evidence.** Use *measured* only for an assay value,
   *reported* for a curated database or a paper, and *consistent with* for a
   pattern across databases that was not measured end to end. Never write that
   this analysis proves, demonstrates, confirms or establishes anything.
3. **The last table of `report_facts.md` lists the claims the report must
   make**, each with the words that show it is still there. They are the
   counter-examples, the absences and the limits. Write each one in your own
   sentence; the checker tests only whether the claim is present, and it
   refuses a report that has lost one. An image line goes on a line of its
   own with a blank line before it, or the figure renders inside the
   paragraph and the checker refuses that too.
4. **Report what is absent.** Zero hits, failed matches and empty databases go in
   the report. Every caveat in the last section of `report_facts.md` has to
   appear in section 9, as a row of the caveats table. Section 9's prose cap
   is small - the table in `SKILL.md` section 6 gives the figure, and
   `report/build_report.py` is what enforces it - so the table carries the
   caveats, not the sentences.
5. **Follow `style.md`.** No banned phrasings, sentences of 25 words or fewer, no
   em dashes, numbers stated once.

6. **Propose exactly one combination**, the one `SKILL.md` section 5.1 fixes,
   and do not name a second candidate pair. Do not write that an effect is
   greater than additive, synergistic, or that one compound potentiates
   another: no database here holds the two compounds measured together.
   `SKILL.md` 5.1 rule 0.3 names the three things to say instead, in your own
   sentence.
7. **Write every sentence yourself.** `SKILL.md`, `outline.md`, `style.md` and
   this prompt say *what* has to appear in each section; they are not prose to
   lift. `report/build_report.py` compares the report against those four files
   and refuses any run of ten or more words that appears in both, so a
   paraphrase is not optional. The one exception is the reference list: a
   citation is copied character for character from the "Full citations" table
   of `report_facts.md`, because there accuracy beats voice.
8. **Concentrations carry three significant figures**, exactly as
   `report_facts.md` prints them. 0.0453 uM, not 0.045293 uM.

Write the complete report in Markdown, using the headings in `outline.md`
exactly as they are spelled there and in that order, and a numbered reference
list at the end.

**A caption is two sentences and at most 50 words.** The first says what the
figure shows; the second says what it cannot show and is taken from
`experiment/figure_notes_v1.md`, which is the one sentence a caption may never
drop. What to conclude goes in the single sentence under the figure. Do not
repeat in a caption what the prose beside it already says: the checker counts
caption words, refuses one over 50, and counts them towards the page estimate,
because a caption is on the paper even though it is outside the section
budget. A run that was not told this wrote fifteen captions averaging 131
words, almost all of it the neighbouring sentences again.

**The figures are inserted by the image lines `outline.md` prints inside each
section.** Reproduce each line where its section discusses the figure, and
replace the word CAPTION with the caption you write. Do not shorten a path, do
not renumber a figure, and do not work a file name out from a description: all
15 lines are given, and a run that guessed left 9 figures out of the report. A
figure with no image line counts as missing and the conversion stops.

**The checker reports at two levels, and only one of them stops you.** A
**problem** is something the course marks on: a number that disagrees with
`report_facts.md`, a second proposed combination, a citation that does not
match, Korean left in the text, a missing figure, a heading that is not one of
the eleven, a caption of a single sentence, a line of the instruction files
copied into the report, a line written three times over, a sentence of Korean,
an image line pointing at a file that is not in the repository, the total word
cap, the page cap.
Fix every one of those. A
**warning** is this project's own house style - a quantity written as a word, a
section over its own target, four values in one sentence, a phrase that matches
the instruction files. Warnings are printed in full and do not stop the
conversion: read them, fix what is quick, and do not spend the run on them.

**Run the checker, fix, and run it again, until it reports no problems.** One
pass is not the job. After writing the report, run

```bash
python3 report/build_report.py --check report/report.md
```

read the problem list, fix every problem, and run the same command again on
the file you just fixed. That command also prints an **estimated page count**,
worked out from the words, the figures and the table rows without converting
anything, so the page limit is visible in the same run as everything else; an
estimate over the limit is a problem like any other. Repeat until the line "no problems found by the
mechanical checks" is printed. A fix can introduce a problem of its own - a
sentence rewritten to drop a number can take the section over its length, and
a figure moved can put the caption numbers out of order - so the only
evidence that the report is finished is a clean run, not a round of edits. Four
rounds is a normal number. If a problem survives three rounds because the
instruction and the checker contradict each other, stop and report that
problem with both quotes rather than editing the report further: the
contradiction is in this folder and cannot be written around.

**The cap is not the goal - the target is.** Each section of `outline.md`
opens with an HTML comment holding its target, and the checker prints the target beside the cap. A
section written up to its cap is not a section that passed; the caps cannot
all be spent at once, because the report at the sum of the caps runs over the
page limit. Writing to the targets is what leaves the report inside it.

**If a section will not fit its cap, stop and say so.** Do not shave single
words to get under a cap: deleting an article or a connective makes the writing
worse and uses the whole run. If the problem is the **word** count, move what
the sentences carry into a table or a figure first - table cells are not
counted, and a table's caption line is not counted either. If the problem is
the **page** count, do the opposite: shorten the sentences and leave the
tables where they are. Converted and measured by part, this report's table
rows take about as much paper as all fifteen figures do, so a sentence moved
into a table comes off the word count and goes onto the page count. Shrinking
the figures does nothing at all - the same report converted to the same page
count at two widths. If the section is still over, report which section is
over by how many words and what it is carrying, and stop there. Never delete a
counter-example, an absence or a limit to fit. The caps are measured from what
a report actually wrote, so a cap that cannot be met is more likely to be the
thing that is wrong than the report is.

Before the report, output nothing. The file holds the report and nothing else:
no word counts, no notes to the reader, no commentary. Every `<!-- ... -->`
block in `outline.md` is a rule addressed to you and is never printed: write
the section it governs, not the block. A length rule copied into the body of a
section is a problem the checker stops the conversion for, and in one run the
model that copied it then wrote the same line over and over until the report
was three sections long. If you want to report
the per-section word counts so the caps can be checked, say them in your reply
after the file is written, never inside it - they are not facts from
`report_facts.md`, so written into the file they are flagged by the number
check and cannot be made to pass. Do not output your reasoning,
your drafts, or any commentary on the task before or after the report.

---

## What to do when the output is wrong

Do not edit the report. Change this folder and run again. `SKILL.md` has the
table of which file to change for which problem. The report is defined as the
output of this prompt against this folder, and that is the thing being graded.
