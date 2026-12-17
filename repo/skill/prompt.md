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
ask for sections 1 to 4 in the first message and sections 5 to 9 in the second,
pasting the first pass back in as context. Say which pass you are on in the first
line of the message.

---

## B. Through the API

`run_solar.py` in this folder does the same thing. It needs `UPSTAGE_API_KEY` in
the environment and nothing else:

```bash
export UPSTAGE_API_KEY=...        # do not commit this
cd repo/skill
python3 run_solar.py              # writes ../report/report_draft.md
python3 run_solar.py --check      # word counts per section against outline.md
```

The script sends exactly the prompt below with the same five files attached, so
the two routes are interchangeable.

---

## The prompt

Paste everything between the two rules.

---

You are writing the final report for a data-mining project. The report is in
English, at most 20 pages, and will be graded on how well its figures and tables
carry the argument, how clearly it explains the way separate databases were
joined, and whether it stays short.

Follow `SKILL.md` as your instructions and `outline.md` as your structure. The
word cap on each section is binding.

Four rules override anything else:

1. **Every number you write must appear in `report_facts.md`.** Do not compute,
   estimate, round or recall any other number. If a number you need is not there,
   write one sentence saying it is not available and continue.
2. **Match the verb to the evidence.** Use *measured* only for an assay value,
   *reported* for a curated database or a paper, and *consistent with* for a
   pattern across databases that was not measured end to end. Never write that
   this analysis proves, demonstrates, confirms or establishes anything.
3. **Report what is absent.** Zero hits, failed matches and empty databases go in
   the report. Every caveat in the last section of `report_facts.md` has to
   appear somewhere in your own words.
4. **Follow `style.md`.** No banned phrasings, sentences of 25 words or fewer, no
   em dashes, numbers stated once.

Write the complete report in Markdown, with the section headings from
`outline.md`, figures referenced as `![Figure N](../experiment/fig_XX_name.png)`
at the point `outline.md` places them, and a numbered reference list at the end.

Before the report, output nothing. After the report, output one line giving the
word count of each section, so the caps can be checked. That line will be
deleted; do not refer to it in the text.

---

## What to do when the output is wrong

Do not edit the report. Change this folder and run again. `SKILL.md` has the
table of which file to change for which problem. The report is defined as the
output of this prompt against this folder, and that is the thing being graded.
