"""Turn the written report into the file the brief asks for, and refuse to do
it while the report breaks the rules in skill/evidence-report/SKILL.md.

The brief wants a docx or pdf of at most 20 pages. The model writes Markdown,
so this script does two jobs:

  --check    count words per section against the budget in SKILL.md §6 and
             run the mechanical checks that do not need judgement
  (default)  run the checks, then convert report.md to report.docx and
             report.pdf with the figures embedded

The checks are deliberately mechanical. They cannot tell whether a sentence
is true; they can tell whether a banned word was used, whether a section ran
over budget, and whether a number appears that is not in report_facts.md.

Usage:
    python3 report/build_report.py --check
    python3 report/build_report.py
"""

import argparse
import html
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKILL = os.path.join(ROOT, "skill")
# The report the grader reads. `--check` also accepts a path, and falls back
# to report_draft.md while the report is still being written: the checker was
# unusable from the command line while SRC was the only name it would open
# (attempt_log.md row 78).
SRC = os.path.join(HERE, "report.md")
DRAFT = os.path.join(HERE, "report_draft.md")


def pick_source(given=None):
    """The file to check: the one named, else report.md, else the draft."""
    if given:
        return os.path.abspath(given)
    if os.path.exists(SRC):
        return SRC
    if os.path.exists(DRAFT):
        return DRAFT
    return SRC

# SKILL.md section 6. Keys are matched against the heading text, lowercased.
#
# Redistributed on 2026-12-20 (attempt_log.md row 84). A writing run measured
# 4,039 words of prose against a total cap of 4,270 - the report fitted - and
# still failed, because the shortfall was all in two sections while six others
# were hundreds of words under. The total was never the constraint; the split
# was, and it had been guessed rather than measured.
#
# Every cap now sits at least 15 per cent above what that run actually wrote,
# measured section by section. Two caps raised a few hours earlier were still
# wrong by that rule: the abstract came in at 160 against 160 and section 7 at
# 320 against 320, exactly on the line. A cap a report lands on exactly is a
# cap it cannot aim at.
#
# The targets are the same measurement, not a wish: they sit at about what
# that run wrote, so report/estimate_pages.py measures the layout of a report
# that exists rather than one nobody has written.
#
# Cut again on 2026-12-21, this time against measured pages rather than
# against another word count. Converting the written cross-model report for
# the first time put it at 20 pages against a cap of 20, on 2,914 words of
# prose - 800 words under the target then in force, so a report written to
# that target would have been over the limit. The targets now total 2,500,
# distributed in the proportions that report actually used, and the caps sit
# 20 per cent above each target, which keeps every section that report wrote
# inside its cap and puts the total cap at about the 20-page mark
# (attempt_log.md row 103).
BUDGET = {
    # Cut on 2026-12-19 from a 4,250-word target to 2,980. The course marks a
    # shorter report higher at equal content, and the stand-in measured 19
    # pages against a cap of 20 with no room for the three databases still to
    # be added. Nothing was dropped to make room: the sections whose content
    # a table or a figure already carries were cut, and the counter-examples,
    # the absences and the limits were not touched.
    "abstract": (100, 120),
    "summary": (90, 110),
    # Table 1 already gives every database, what was taken from it and the
    # file. The prose here says how the extracts were chosen, not what is in
    # them, so it does not need to walk the table.
    # 2026-12-20: each target was cut by fifteen words per figure the section
    # carries. The limit a figure cannot settle now lives in the figure's
    # caption, which is not counted here, instead of being written twice
    # (attempt_log.md row 94).
    "databases": (275, 330),
    "link": (265, 320),
    # Section 4 was one section carrying the mechanism, the assay roles, two
    # docking figures, the three-method comparison, the sensitivity test, the
    # combination and the counter-examples. It ran over budget in every draft
    # (2,091 / 1,424 / 1,990 words against 1,400), so it was split in two
    # rather than squeezed a fourth time.
    "mechanism": (380, 455),
    # Not cut. This section carries the required content (3) and every
    # counter-example to it.
    "combination": (545, 655),
    # The figure and the table carry the numbers in both of these.
    "psychiatric": (95, 115),
    "variation": (175, 210),
    # Table 6 carries the attempts; the prose names the lesson of each.
    "attempt": (95, 115),
    # Limitations is 150 words of prose, not 600. The caveats go in a table,
    # which this script does not count, because 18 caveats written out as
    # sentences overran the old cap in every draft (SKILL.md section 6).
    "limitation": (95, 115),
    # The reference list is not prose, but it is text on the page and it has
    # to be checked like everything else: a section with no budget entry is a
    # section the checker never looks at (attempt_log.md row 33). 18 to 20
    # full citations run to about 400 words.
    "reference": (395, 475),
}

BANNED = ["proves", "proven", "demonstrates", "demonstrate", "confirms",
          "confirm", "establishes", "clearly shows", "safe", "dangerous",
          "causes", "caused by",
          # effect-size language: no database here holds an observation of the
          # two compounds measured together, so no combined effect can be
          # sized or classified (SKILL.md 5.1 rules 0.3 and 2). A negated use
          # is allowed and is in fact required, and NEGATED below lets it by.
          "greater than additive", "more than additive", "supra-additive",
          "sub-additive", "synergistic", "synergism", "synergise",
          "synergize", "potentiate", "potentiates", "potentiation",
          "enhances the effect of"]

# The section headings the report must carry, in this order and spelled this
# way. Without them the word budget below matches nothing and a report can run
# to any length unchecked, which is what happened to the first draft.
# Ranking language. All three methods route the chemical through CTD, so no
# ordering is endorsed (SKILL.md 5.2 rule 3) - but a caption is *required* to
# say that an order carries no ranking, and four runs in a row tripped on the
# wording of their own denial. The marking sheet asks for no such word, so
# this list warns rather than fails (attempt_log.md row 98).
RANK_WORDS = ["rank", "ranks", "ranked", "ranking", "top-ranked",
              "highest-ranked", "best candidate"]

# The section headings the report must carry.
HEADINGS = [
    "## Abstract",
    "## 1. Summary",
    "## 2. Databases and what was extracted",
    "## 3. How the data were linked",
    "## 4. Mechanism and measurements",
    "## 5. The proposed combination and its limits",
    "## 6. Psychiatric association",
    "## 7. Interindividual variation",
    "## 8. Attempts and corrections",
    "## 9. Limitations",
    "## 10. References",
]

# Claims the brief requires. Each is a pattern that must appear somewhere.
REQUIRED = [
    (r"method", "R3: the three-method comparison must be described"),
    (r"position", "R3: results must be described as positions, not ranks"),
    (r"decamethrin", "R1: say that decamethrin was merged into deltamethrin"),
    (r"cypermethrin", "R1: say why cypermethrin is not a study compound"),
    (r"additive|synergis|antagonis",
     "R3: must say that additive/synergistic/antagonistic was not classified"),
    (r"piperonyl butoxide", "R3: piperonyl butoxide and its counter-example"),
    (r"Entrez", "R2: the join identifier must be named"),
    (r"doi|DOI|PMID", "R4: external literature needs DOI or PMID"),
    # R3 must actually propose a combination. Withdrawing the ranking changed
    # how the combination is chosen, not whether one is given; a report that
    # only says no ordering is possible leaves a required item empty.
    (r"permethrin", "R3: the proposed combination is permethrin + piperonyl "
                    "butoxide and must be named (SKILL.md 5.1 rule 0.1)"),
    (r"inhibit", "R3: the roles must be separated - piperonyl butoxide is the "
                 "measured inhibitor (SKILL.md 5.1 rule 0.1)"),
    (r"substrate", "R3: the other role is substrate, and the report must say "
                   "that substrate status was not measured here"),
    (r"29779438|24548679",
     "R3: the substrate leg must be cited by PMID, from papers that were "
     "read, not by how many articles a search returns (SKILL.md 5.1.1)"),
    (r"induc",
     "R3: piperonyl butoxide has induction records on the enzyme it "
     "inhibits; that counter-evidence belongs in the same section"),
    (r"19249324",
     "R3: the paper reporting that pyrethroids themselves induce CYP3A4 is "
     "counter-evidence and must be cited beside the supporting papers"),
    (r"29537356",
     "R3: the paper reporting that human clearance of these pyrethroids runs "
     "mainly through carboxylesterases must be cited where the combination "
     "is proposed"),
    (r"carboxylesterase|\bCES\b",
     "R3: CYP3A4 is not the only human clearance route and the report must "
     "say so in the section that proposes the combination"),
    (r"cis-|trans-|isomer",
     "R3: the clearance route depends on the permethrin isomer, and this "
     "project's extracts do not distinguish them"),
    (r"propose|proposed|rationale",
     "R3: the combination must be proposed explicitly, on a mechanistic "
     "rationale rather than on an ordering"),
    (r"[Ii]nactive",
     "R3: the Inactive records are counter-evidence and must be reported "
     "beside the Active ones (SKILL.md 5.1 rule 3)"),
    (r"fig_16_gene_set_overlap_v1",
     "R3: the gene-set overlap figure carries the shared-gene counts, so the "
     "prose does not have to. It goes first in section 5, before the method "
     "comparison (SKILL.md section 3.1, Figure 10)"),
    (r"fig_08_method_comparison_v1",
     "R3: the three-method comparison figure is missing. It is half of the "
     "required content and belongs in section 5, right after the combination "
     "is proposed (SKILL.md section 3.1)"),
    (r"\b(five|5)\b[^.]{0,40}\bplaces?\b|\bplaces?\b[^.]{0,40}\b(five|5)\b",
     "R3: say that a pair's position changes by up to five places between the "
     "three methods (SKILL.md 5.1 rule 1)"),
    (r"\b(six|6)\b[^.]{0,40}\b(ten|10)\b|\b(six|6)\b[^.]{0,30}\b(pairs|ties?|tied)\b",
     "R3: say that six of the ten pairs tie under method 3, and write a tie "
     "as a tie (SKILL.md 5.1 rule 1)"),
    (r"fig_10_docking_two_enzymes_v1",
     "R3: the docking figure is missing. It is the only calculation this "
     "project ran itself and belongs in section 4 (SKILL.md 5.1.2)"),
    (r"fig_09_ctd_sensitivity_v1",
     "section 5: the sensitivity test that removes CTD has a figure and it "
     "belongs with the combination's limits (SKILL.md section 3.1, Figure 12)"),
    (r"fig_11_docking_score_vs_size_v1",
     "R3: the score-versus-size figure is the evidence that a docking score "
     "may not be used as an ordering, and it belongs right after the docking "
     "passage (SKILL.md section 3.1, Figure 9)"),
    (r"fig_12_assay_roles_v1",
     "R3: the assay-role figure has to come before any compound is called an "
     "inhibitor, because the same label Active means a different claim on an "
     "inhibition, a gene-expression and a receptor assay (SKILL.md 5.1)"),
    (r"fig_13_cpic_populations_v1",
     "section 7: the CPIC population figure is the extra-credit evidence for "
     "interindividual variation (SKILL.md section 3.1, Figure 15)"),
    (r"alphabetical",
     "Table 2 is sorted alphabetically and its caption has to say so, "
     "because a table sorted by assay coverage reads as a ranking and every "
     "ranking in this report was withdrawn (SKILL.md section 3.1.1)"),
    (r"fig_15_pxr_cyp_measurements_v1",
     "R3: the PXR and CYP3A4 concentrations belong in a figure, not in a "
     "sentence. Insert it where the mechanism is described and point to it "
     "in one line of your own, saying that the per-record species and kind "
     "of measurement are there too (SKILL.md 5.1.3)"),
    (r"fig_14_y_confound_v1",
     "section 2: the Y-linked confound check has a figure, and the reason the "
     "seven Y genes are set aside has to be shown, not asserted"),
    (r"49|forty-nine",
     "section 2: give both Reactome counts, 49 significant pathways on all 24 "
     "genes and 5 on the 17 that are not Y-linked"),
    (r"CYP2C19",
     "R3: the second docking target has to be named, with the reason it was "
     "added (SKILL.md 5.1.2 rule 6)"),
    (r"predicted",
     "R3: a docking score is predicted, not measured, and the report must "
     "use that verb for it (SKILL.md 5.1.2 rule 0)"),
    (r"re-dock|redock|RMSD",
     "R3: the re-docking check is what says how far the docking can be "
     "trusted, and it must be reported beside the scores"),
    (r"ketoconazole|ticlopidine",
     "R3: the positive controls and their measured evidence belong beside "
     "the compounds (SKILL.md 5.1.2 rule 3)"),
    (r"not .{0,40}compar|cannot .{0,40}compar|separately",
     "R3: the report must say that the two enzymes' scores are not "
     "comparable with each other (SKILL.md 5.1.2 rule 1)"),
    (r"52918-63-5", "R1: the canonical CAS behind the decamethrin merge"),
    (r"stereochem",
     "R1: the merge is a curation decision; the stereochemistry difference "
     "between the two CAS records must be stated"),
]


# The files that tell the model what to say. Anything in them is an
# instruction, never prose to lift. report_facts.md is deliberately absent:
# its citation strings are meant to be copied character for character.
INSTRUCTION_FILES = [
    os.path.join(SKILL, "evidence-report", "SKILL.md"),
    os.path.join(SKILL, "outline.md"),
    os.path.join(SKILL, "style.md"),
    os.path.join(SKILL, "prompt.md"),
]
SHINGLE = 10


def _shingles(words, n=SHINGLE):
    return {" ".join(words[i:i + n]) for i in range(len(words) - n + 1)}


def _english_words(text):
    """Lowercase word list of the prose alone.

    Code, headings, quotes, image lines, table rows and a table's own caption
    line are dropped on both sides of the comparison. A column heading that
    reads the same in the outline and in the report is the same table, not
    copied prose, and about half of one run's overlap findings were headings
    and separator rules (attempt_log.md row 112). Rows without outer pipes
    are dropped too, which the leading-pipe rule alone did not catch.
    """
    text = re.sub(r"`[^`]*`", " ", text)
    in_table = table_line_numbers(text)
    kept = []
    for i, line in enumerate(text.splitlines()):
        st = line.strip()
        if not st or st.startswith(("#", ">", "![")):
            continue
        if i in in_table or is_table_line(st):
            continue
        if TABLE_CAPTION.match(st.lstrip("*_ ")):
            continue
        kept.append(line)
    return re.findall(r"[a-z][a-z'-]*", "\n".join(kept).lower())


def copied_from_instructions(report_text):
    """Runs of SHINGLE words the report shares with an instruction file."""
    report = _english_words(report_text)
    if len(report) < SHINGLE:
        return []
    hits, covered = [], set()
    for path in INSTRUCTION_FILES:
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            src = _shingles(_english_words(fh.read()))
        i = 0
        while i <= len(report) - SHINGLE:
            if " ".join(report[i:i + SHINGLE]) not in src:
                i += 1
                continue
            # Grow the run as far as it still matches, then skip past it, so
            # one copied sentence is reported once and not ten times.
            end = i + SHINGLE
            while (end < len(report)
                   and " ".join(report[end - SHINGLE + 1:end + 1]) in src):
                end += 1
            if i not in covered:
                covered.update(range(i, end))
                hits.append((" ".join(report[i:end]),
                             os.path.relpath(path, ROOT)))
            i = end
    return hits


def sections(text):
    """Split on level-1 and level-2 headings, returning (heading, body)."""
    parts, cur, buf = [], "(before first heading)", []
    for line in text.splitlines():
        if re.match(r"^#{1,2}\s+\S", line):
            parts.append((cur, "\n".join(buf)))
            cur, buf = line.lstrip("# ").strip(), []
        else:
            buf.append(line)
    parts.append((cur, "\n".join(buf)))
    return [p for p in parts if p[1].strip() or p[0] != "(before first heading)"]


WORD = re.compile(r"[A-Za-z][A-Za-z'-]*")


def is_table_line(st):
    """True for a row of a table in any of the shapes pandoc accepts.

    The budget counts prose, so a caveats table is not a 700-word section.
    Only pipe tables were recognised at first, which made a section look
    enormous when the table came back in another shape (attempt_log.md
    row 42).
    """
    if st.startswith("|") or st.endswith("|"):
        return True
    if re.match(r"^[+|][-=+|: ]+[+|]$", st):      # grid table rule
        return True
    if re.match(r"^[-=]{3,}(\s+[-=]{3,})+$", st):  # simple table rule
        return True
    if st.count(" | ") >= 2:                      # a row that lost its edges
        return True
    if st.startswith("<t") or st.startswith("</t"):
        return True
    return False


# A table's own caption is part of the table, not prose the reader wades
# through, and the rules require one on every table. Counted as prose it made
# adding a table cost about twenty words before it saved any, which is the
# opposite of what "move prose into a table" promises (attempt_log.md row 83).
TABLE_CAPTION = re.compile(r"^(?:\*{0,2}|_{0,2})table\s+\d+[.:]", re.IGNORECASE)
# The line that separates a table's head from its body, in any shape pandoc
# accepts. A block holding one of these is a table, even where its rows carry
# no outer pipes - those rows were counted as prose until now.
TABLE_RULE = re.compile(r"^[+|]?[-=:][-=:+| ]*[-=:][+|]?$")


def table_line_numbers(body):
    """Line indices of every table row, found a block at a time.

    is_table_line reads one line on its own, so a borderless two-column row
    like "compound | value" looked like prose: it carries one separator and
    the shape test asks for two. A table is a block, so the block is what is
    tested - if any line in it is a head rule, every line in it is a row.
    """
    lines = body.splitlines()
    marked, block = set(), []
    def flush():
        if not block:
            return
        has_rule = any(TABLE_RULE.match(lines[i].strip())
                       and len(lines[i].strip()) >= 3 for i in block)
        has_bar = any("|" in lines[i] for i in block)
        if has_rule and has_bar:
            marked.update(block)
    for i, line in enumerate(lines):
        if not line.strip():
            flush()
            block = []
            continue
        block.append(i)
    flush()
    return marked


def words(body):
    """(prose words, all words, table rows) for one section.

    Both counts are returned and both are printed, so that a section which
    looks over budget can be told apart from a section whose table was
    counted as prose.
    """
    prose, allw, rows = [], [], 0
    in_table = table_line_numbers(body)
    for i, line in enumerate(body.splitlines()):
        st = line.strip()
        allw += WORD.findall(st)
        if is_table_line(st) or i in in_table:
            rows += 1
            continue
        if st.startswith("!["):
            continue
        if TABLE_CAPTION.match(st.lstrip("*_ ")):
            continue
        prose += WORD.findall(st)
    return len(prose), len(allw), rows


def facts_numbers():
    path = os.path.join(SKILL, "report_facts.md")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        raw = re.findall(r"\d[\d,.]*", f.read())
        # a number written 18,376 in the report is 18376 in report_facts, so
        # both sides are compared without thousands separators
        return {t for t in raw} | {t.replace(",", "") for t in raw}


def facts_value(key):
    """One named value out of report_facts.md, or None when it is not there."""
    path = os.path.join(SKILL, "report_facts.md")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        m = re.search(r"\|\s*`" + re.escape(key) + r"`\s*\|\s*([\d,]+)\s*\|",
                      f.read())
    return int(m.group(1).replace(",", "")) if m else None


def table_rows(text, label):
    """Data rows of the table whose caption names `label`, or None.

    A caption may sit above or below its table, so the search runs both ways
    from the caption line and takes whichever block it finds first.
    """
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if label.lower() not in line.lower():
            continue
        for rng in (range(i + 1, min(i + 60, len(lines))),
                    range(i - 1, max(i - 60, -1), -1)):
            rows, seen = 0, False
            for j in rng:
                st = lines[j].strip()
                if st.startswith("|"):
                    seen = True
                    if re.match(r"^\|[\s:+-]+\|$", st.replace("|", "|")):
                        continue
                    if set(st) <= set("|-: "):
                        continue
                    rows += 1
                elif seen:
                    break
            if seen and rows >= 2:
                return rows - 1          # the header row is not a data row
    return None


def facts_must_say():
    """[(claim, [pattern, ...])] from report_facts.md, or None if absent.

    The claims live in the fact sheet because that is the only file the
    report may take content from, and because one place per value is this
    project's standing rule. A pattern is a set of alternatives written with
    slashes in the table and read back as alternatives here.
    """
    path = os.path.join(SKILL, "report_facts.md")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.search(r"\| # \| claim the report must make \| words that must "
                  r"appear \|\n\|[-| ]+\|\n((?:\|.*\n)+)", text)
    if not m:
        return None
    out = []
    for row in m.group(1).strip().splitlines():
        cells = [c.strip() for c in row.strip("|").split("|")]
        if len(cells) < 3:
            continue
        pats = [c.strip("` ").replace(" / ", "|")
                for c in cells[2].split(" + ")]
        out.append((cells[1], [p for p in pats if p]))
    return out or None


def facts_citations():
    """{PMID: the one reference string report_facts.md allows}, or None.

    The report may not paraphrase a citation: Solar invented two journal names
    and reworded five titles in an earlier run, and a reader cannot tell an
    invented journal from a real one. The table in report_facts.md is fetched
    from Europe PMC, so it is the only legal wording.
    """
    path = os.path.join(SKILL, "report_facts.md")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        text = f.read()
    start = text.find("## Full citations")
    if start < 0:
        return None
    block = text[start:]
    end = block.find("\n## ", 4)
    if end > 0:
        block = block[:end]
    out = {}
    for m in re.finditer(r"^\|\s*(\d{7,8})\s*\|\s*(.+?)\s*\|\s*$",
                         block, re.MULTILINE):
        out[m.group(1)] = m.group(2)
    return out or None


def flat(s):
    """Lower case, no markdown emphasis, single spaces - for comparing text."""
    s = re.sub(r"[*_`]", "", s)
    s = s.replace("\u2013", "-").replace("\u2014", "-").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip().lower()


# Counted quantities are written as digits, so that the number-tracing check
# can see them. "eleven public databases" and "seven of eight build steps" both
# got through an earlier run because a word is not a digit.
NUMBER_WORDS = ("three", "four", "five", "six", "seven", "eight", "nine",
                "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
                "sixteen", "seventeen", "eighteen", "nineteen", "twenty",
                "thirty", "forty", "fifty", "sixty", "seventy", "eighty",
                "ninety", "hundred", "thousand")
WORD_NUM = re.compile(r"(?<![\w-])(" + "|".join(NUMBER_WORDS) + r")(?![\w-])",
                      re.IGNORECASE)


# The prompt asks the model to report its per-section word counts. Those
# counts are not facts about the subject and are not in report_facts.md, so
# every one of them was flagged by the number-tracing check and one run spent
# twenty minutes on a contradiction the instructions had created. The prompt
# now asks for the counts in the reply instead of in the file, and the checker
# drops the block if it arrives anyway (attempt_log.md row 79).
WORDCOUNT_BLOCK = re.compile(
    r"\n[ \t]*(?:\*{0,2}|#{1,6}[ \t]*)"
    r"(?:word[- ]counts?|words per section|section word counts?)\b.*\Z",
    re.IGNORECASE | re.DOTALL)


# Lines that belong to the instruction files and never to the report. The
# second cold run copied outline.md's length rule for section 2 into the body
# of section 2 and then repeated it until the run ended: three sections, 203
# words, no figures (attempt_log.md row 114). A word budget cannot see that
# failure, because 203 words is under every cap, and the professor's own list
# of faults has instruction text left in the report on it.
LEAKED = [
    (re.compile(r"write this section in", re.I),
     "outline.md's length rule for a section"),
    (re.compile(r"words of prose or fewer", re.I),
     "outline.md's length rule for a section"),
    (re.compile(r"this block is not part of the report", re.I),
     "the marker on an instruction block"),
    (re.compile(r"print the image lines below", re.I),
     "outline.md's figure-placement rule"),
    (re.compile(r"<!--"),
     "an HTML comment, which the instruction files use for what is not printed"),
]


def leaked_instructions(text):
    """(line number, matched text, what it is) for instruction text in the report."""
    out = []
    for i, raw in enumerate(text.splitlines(), 1):
        st = raw.strip()
        if not st or is_table_line(st):
            continue
        for pat, what in LEAKED:
            m = pat.search(st)
            if m:
                out.append((i, m.group(0), what))
                break
    return out


def repeated_lines(text):
    """Lines of prose the report states three or more times.

    A model that loses the thread repeats one line, and the repeat is the
    only visible sign: every other check still passes.
    """
    seen = {}
    for i, raw in enumerate(text.splitlines(), 1):
        st = raw.strip()
        if len(st) < 20 or st.startswith(("|", "!", "#", "<!--")):
            continue
        if is_table_line(st):
            continue
        seen.setdefault(st, []).append(i)
    return {st: ln for st, ln in seen.items() if len(ln) >= 3}


def strip_word_counts(text):
    """Remove a trailing per-section word-count block, if the model wrote one."""
    m = WORDCOUNT_BLOCK.search(text)
    if not m:
        return text
    # Never swallow report content: a real heading or figure after the match
    # means the phrase was prose, not the trailing block.
    tail = m.group(0)
    if "\n#" in tail or "![" in tail:
        return text
    return text[:m.start()] + "\n"


def check(text, strict):
    # Two levels, split on 2026-12-20. A FAIL is something the course's
    # marking sheet or the brief's required content would actually cost
    # marks for: a number that disagrees with report_facts.md, a second
    # proposed combination, a citation that does not match, Korean left in
    # an English report, a figure that is missing, a heading that is not
    # one of the eleven. A WARN is this project's own house style: it is
    # printed in full, and it does not stop the conversion, because a run
    # spent on house style is a run not spent on the report
    # (attempt_log.md row 96).
    problems, warnings, notes = [], [], []

    text = strip_word_counts(text)
    lines = text.splitlines()

    leaked = leaked_instructions(text)
    for line, hit, what in leaked[:6]:
        problems.append(
            f"line {line}: '{hit}' is {what}, not report text. The "
            f"instruction files are read, not copied: delete the line and "
            f"write the section")
    if len(leaked) > 6:
        problems.append(f"... and {len(leaked) - 6} more lines of instruction "
                        f"text left in the report")
    for st, where in sorted(repeated_lines(text).items(),
                            key=lambda kv: kv[1][0])[:6]:
        problems.append(
            f"line {where[0]}: this line is written {len(where)} times "
            f"(lines {', '.join(str(n) for n in where[:6])}): "
            f"'{st[:60]}'. A repeated line is a run that lost the thread")
    secs = sections(text)
    # A check that silently skips what it cannot match reports "no problem"
    # for a section it never looked at. That is how the first draft's section
    # 8 passed at six times its cap (attempt_log.md rows 3 and 33), so the
    # count of what was actually checked is printed beside the result.
    checked = 0
    for head, body in secs:
        low = head.lower()
        # Only a report section carries a budget. The title is a heading too,
        # and "A shared clearance route links ..." should not be read as the
        # linking section.
        if not (low.startswith("abstract") or low[:1].isdigit()):
            continue
        for key, (target, cap) in BUDGET.items():
            if key in low:
                n, n_all, rows = words(body)
                mark = "OVER" if n > cap else "ok"
                notes.append(f"  {mark:5} {head[:34]:36} {n:>5} prose "
                             f"({n_all:>5} with tables, {rows:>3} table rows) "
                             f"target {target}, cap {cap}")
                checked += 1
                if n > cap:
                    warnings.append(
                        f"section '{head}' is {n} words of prose, over its "
                        f"{cap} cap ({n_all} words including its {rows} table "
                        f"rows). The total and the page count are what is "
                        f"enforced; this is the hint about where the length "
                        f"is sitting.")
                break

    low_text = text.lower()
    # A banned word used to deny the thing is fine, and is in fact required:
    # the figure captions say "it is coverage, not a ranking". Only an
    # affirmative use is a problem.
    # "none of them carries a rank" and "the comparison carries no rank" are
    # the sentences this report is required to write, so the denial list has
    # to cover the words it actually uses, not only "not" (attempt_log row 57).
    NEGATED = re.compile(r"\b(not|never|no|none|nothing|without|neither|nor|"
                         r"rather than|instead of|cannot|can't|lacks?|lacking|"
                         r"free of|withdrew|withdrawn|no longer|"
                         r"does not|do not|is not|are not|was not|were not)\b"
                         r"\W+(\w+\W+){0,5}$")
    for w in BANNED + RANK_WORDS:
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", low_text):
            # 90 characters, not 60: "the order in this table carries no
            # ranking" puts six words between the denial and the word, and a
            # required sentence that the checker rejects is a trap.
            if NEGATED.search(low_text[max(0, m.start() - 90):m.start()]):
                continue
            line = text[:m.start()].count("\n") + 1
            if w in RANK_WORDS:
                warnings.append(
                    f"line {line}: '{w}'. Say position, not rank. If the "
                    f"sentence is denying an ordering, put the denial within "
                    f"a few words of it (SKILL.md 5.2 rule 3)")
            else:
                problems.append(f"line {line}: banned word '{w}' "
                                f"(SKILL.md section 6)")

    # A heading is the eleven fixed words. An earlier run pasted outline.md's
    # annotation line into the heading ("... (R1) + **Table 1** + ..."), which
    # made all eleven read as missing when every one of them was there. The
    # stem is what matters; anything after it is a warning, not a failure.
    heads_flat = [flat(h) for h, _ in secs]
    for h in HEADINGS:
        stem = flat(h.lstrip("# "))
        if h in text:
            continue
        near = [f for f in heads_flat if f.startswith(stem)]
        if near:
            warnings.append(
                f"heading '{h}' carries extra text: '{near[0]}'. The heading "
                f"is the stem alone; outline.md puts what the section holds "
                f"on the italic line under it, not in the heading")
            continue
        problems.append(f"missing section heading '{h}'. The headings are "
                        f"fixed so the word budget can be applied "
                        f"(SKILL.md section 6)")
    unbudgeted = [head for head, _ in secs
                  if head.startswith(tuple("123456789"))
                  and not any(k in head.lower() for k in BUDGET)]
    for head in unbudgeted:
        problems.append(f"section '{head}' matches no entry in the word "
                        f"budget, so its length was never checked. Use the "
                        f"headings in SKILL.md section 6.")

    # Section 5 opens with the verdict. A grader who reads three sentences
    # must still have the answer, so no hedge, counter-example or limitation
    # goes in front of it (SKILL.md 5.1 rule 0.0).
    for head, body in secs:
        if not head.lower().startswith("5."):
            continue
        paras = [p for p in re.split(r"\n\s*\n", body) if p.strip()
                 and not p.lstrip().startswith(("!", "|"))]
        first = paras[0] if paras else ""
        low = first.lower()
        # The synergist may be abbreviated here as long as the full name is
        # somewhere in the section: a run wrote "permethrin + PBO" in the
        # verdict and was told it had named neither (attempt_log.md row 98).
        has_perm = re.search(r"\bpermethrin\b", low) and not re.search(
            r"(?:cis|trans|alpha|cyper)-?\s*permethrin\b", low[:0] or "")
        has_pbo = ("piperonyl butoxide" in low or re.search(r"\bpbo\b", low))
        if not has_perm or not has_pbo:
            problems.append(
                "section 5's first paragraph does not name both permethrin "
                "and piperonyl butoxide. That paragraph is the verdict and "
                "comes before any qualification (SKILL.md 5.1 rule 0.0)")
        elif "piperonyl butoxide" not in body.lower():
            problems.append(
                "section 5 uses the abbreviation PBO without spelling "
                "piperonyl butoxide out anywhere in the section. Give the "
                "full name the first time (SKILL.md 5.1 rule 0.0)")
        elif re.match(r"\s*(however|although|though|while|but|it should|"
                      r"it must|before|despite|no single|none of|caution|"
                      r"this section)", low):
            problems.append(
                "section 5's first paragraph opens with a qualifier. State "
                "the combination and why first; the counter-examples start "
                "in the next paragraph (SKILL.md 5.1 rule 0.0)")

    # PXR activation is true of all five compounds, so it cannot be a reason
    # to choose a pair. Where the report uses it, it must say so in the same
    # breath (report_facts.md caveat 36).
    if re.search(r"\bPXR\b", text):
        # The digits rule bans quantities written as words, so this accepts
        # "all 5" as readily as "all five" - a rule that can only be met by
        # breaking another rule is a trap, not a rule.
        five = r"(all (five|5)|(five|5) compounds|(every one|each) of the (five|5))"
        if not re.search(r"PXR[^.]{0,400}?" + five + r"|"
                         + five + r"[^.]{0,400}?\bPXR\b",
                         text, re.IGNORECASE):
            problems.append(
                "the report uses PXR activation but never says that all five "
                "compounds carry it, so it reads as a reason to choose this "
                "pair. State in the same paragraph that the property does "
                "not tell the compounds apart (report_facts.md caveat 36)")

    # The brief asks for the report in English. A sentence of Korean in it
    # is the thinking left in the file - it has happened once, in a list of
    # Enrichr libraries - and the grader reads it as a draft. The check
    # covers the whole file, references included: a planted Korean paragraph
    # after section 10 passed every other check (attempt_log.md row 117).
    korean = [(i, ln.strip()) for i, ln in enumerate(text.splitlines(), 1)
              if HANGUL.search(ln)]
    for line, body in korean[:6]:
        problems.append(
            f"line {line}: Korean in an English report: \"{body[:60]}\". The "
            f"report is written in English (required content R5); the "
            f"instruction files are the Korean ones")
    if len(korean) > 6:
        problems.append(f"... and {len(korean) - 6} more lines with Korean "
                        f"in them")

    # An image line that points at a file which is not there converts to
    # nothing at all: pandoc warns and the figure is simply absent from the
    # pdf. One changed character is enough, and the caption numbering still
    # looks right, so nothing else here would notice.
    for line, rel in image_paths(text):
        # a path may be written from the repository root or from report/,
        # which is where the file itself sits; both convert
        if not any(os.path.exists(os.path.join(base, rel))
                   for base in (ROOT, HERE)):
            problems.append(
                f"line {line}: the image line points at {rel}, which is not "
                f"in the repository. The conversion drops a figure it cannot "
                f"find without failing, so the figure would be missing from "
                f"the pdf with nothing to show for it. The paths are in "
                f"outline.md and are not to be edited")

    for pat, why in REQUIRED:
        if not re.search(pat, text, re.IGNORECASE):
            problems.append(f"missing required content - {why}")

    # A sentence lifted out of the instruction files is a sentence the report
    # did not write. The instructions say what has to be said; the prose is
    # the report's own. Full citations are the one exception - they are copied
    # on purpose, from report_facts.md, which is not scanned here.
    for run, src in copied_from_instructions(text):
        warnings.append(
            f"copied from {src}: \"{run}\"")

    # Exactly one combination. A second candidate beside the first makes both
    # look weak and leaves the reader without an answer (SKILL.md 5.1 rule 0.2).
    second = re.compile(r"\b(deltamethrin|bifenthrin|prallethrin)\s+"
                        r"(?:plus|and|\+|with)\s+(?:piperonyl butoxide|PBO)\b",
                        re.IGNORECASE)
    # "bifenthrin, deltamethrin, permethrin, prallethrin and piperonyl
    # butoxide" is the list of the five study compounds, and its last two
    # items look exactly like a proposed pair. Four runs were told they had
    # proposed a second combination when they had named the study set
    # (attempt_log.md row 98). A comma-separated run of other compound names
    # immediately before the match is what tells the two apart.
    LIST_BEFORE = re.compile(
        r"(?:permethrin|deltamethrin|bifenthrin|prallethrin|"
        r"piperonyl butoxide)\s*,[^.]{0,80}$", re.IGNORECASE)
    # The pair is only a second proposal if the sentence proposes it. The same
    # two names also appear where the report has to name them: the registered
    # co-exposure trials are a deltamethrin and piperonyl butoxide net, the
    # method comparison lists every pair, and the counter-examples compare the
    # proposed pair against the others. Those sentences are required content,
    # and failing them sent a run looking for a violation that was not there
    # (attempt_log.md row 101).
    PROPOSING = re.compile(
        r"propos|candidat|recommend|we (?:select|choose|chose|put forward)|"
        r"combination of|as a combination|second combination|also combine",
        re.IGNORECASE)
    for m in second.finditer(text):
        line = text[:m.start()].count("\n") + 1
        if LIST_BEFORE.search(text[max(0, m.start() - 110):m.start()]):
            warnings.append(
                f"line {line}: "
                f"'{m.group(0)}' is the tail of a list of the study "
                f"compounds, so it is not read as a second combination - but "
                f"it still looks like one. Naming piperonyl butoxide first, "
                f"or ending the list on a pyrethroid, removes the ambiguity")
            continue
        # the sentence the match sits in
        start = max(text.rfind(".", 0, m.start()),
                    text.rfind("\n", 0, m.start())) + 1
        stop = text.find(".", m.end())
        sent = text[start:stop if stop != -1 else len(text)]
        if not PROPOSING.search(sent):
            warnings.append(
                f"line {line}: '{m.group(0)}' names a pair that is not the "
                f"proposed one. Nothing in the sentence proposes it, so it "
                f"reads as a record or a position and is left alone - check "
                f"once that it does, and that the proposed pair is not in "
                f"doubt anywhere near it")
            continue
        problems.append(
            f"line {line}: '{m.group(0)}' reads as a second proposed "
            f"combination. Exactly one is proposed, permethrin + piperonyl "
            f"butoxide (SKILL.md 5.1 rule 0.2). Another pair may appear only "
            f"in the method comparison, named as a position and not as a "
            f"candidate.")

    # The image lines are given complete in outline.md, with the word CAPTION
    # standing in for the caption. A line that still carries it was pasted and
    # not written (attempt_log.md row 100).
    for m in re.finditer(r"!\[[^\]]*\bCAPTION\b[^\]]*\]", text):
        line = text[:m.start()].count("\n") + 1
        problems.append(
            f"line {line}: an image line still says CAPTION. Replace that "
            f"word with the caption - what the figure shows, what to conclude "
            f"and what it cannot show (outline.md, figure placement rules)")

    # No run of values in the prose, of any kind: concentrations, docking
    # scores, counts. Two earlier versions of this check missed the real
    # drafts. The first required every value to be comma-separated, so
    # "7.94, 39.8, 44.7 and 50.1 uM" slipped through. The second still looked
    # for separators, so "bifenthrin -10.32 kcal/mol, ketoconazole -10.16
    # kcal/mol, ..." slipped through because a name sits between the values.
    # Counting instead of matching a shape catches both: four or more precise
    # values in one sentence is a list, however it is punctuated
    # (SKILL.md 5.1.3, attempt_log.md rows 41 and 49).
    PRECISE = re.compile(
        r"(?<![A-Za-z0-9.])[-\u2212\u2013]?\d+\.\d+(?![A-Za-z0-9])"
        r"|(?<![A-Za-z0-9.])[-\u2212\u2013]?\d+(?:\.\d+)?\s*"
        r"(?:uM|µM|nM|kcal/mol)")
    pos = 0
    for raw in lines:
        st = raw.strip()
        here, pos = pos, pos + len(raw) + 1
        if is_table_line(st) or st.startswith("!["):
            continue
        for sent in re.split(r"(?<=[.;])\s+", st):
            vals = PRECISE.findall(sent)
            if len(vals) < 4:
                continue
            line = text[:here].count("\n") + 1
            warnings.append(
                f"line {line}: this sentence states {len(vals)} values - "
                f"'{sent[:56]}...'. Four or more values in one sentence is a "
                f"list however it is punctuated; values live in a figure or a "
                f"table and the sentence says where to look. A value already "
                f"in a table is never repeated in the prose "
                f"(SKILL.md 5.1.3)")
            break

    # An internal quality-control identifier is a line out of this project's
    # own tooling, not a result. A draft put "QC-0001 retained: parser ok" in
    # the attempts table (attempt_log.md row 49).
    for m in re.finditer(r"\bQC-?\d{2,}\b", text):
        line = text[:m.start()].count("\n") + 1
        problems.append(
            f"line {line}: '{m.group(0)}' is an internal check identifier and "
            f"no such id exists in this project. The reproduction result is "
            f"four numbers in report_facts.md and belongs in section 9 "
            f"(SKILL.md section 3.1.5)")

    # The database count is stated three times - title, abstract, section 2 -
    # and the first draft said eleven while Table 1 listed thirteen. One
    # derived number settles it: report_facts.md's n_databases
    # (attempt_log.md row 43).
    n_db = facts_value("n_databases")
    WORDNUM = {"eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
               "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
               "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20}
    # The first version of this scan read "<number> databases" across line
    # breaks and across table-cell walls, so a heading numbered 2 whose text
    # began "Databases" and a table cell holding 10 beside a cell holding the
    # word both reported a count the report never states. One run chased those
    # two ghosts because the report does not contain either string
    # (attempt_log.md row 80). The scan now runs per line, with a heading's
    # own section number removed and each table cell read on its own, and it
    # never crosses a newline.
    DB_COUNT = re.compile(r"(?<![\w-])([a-z]+|\d{1,2})[ \t]+"
                          r"(?:public[ \t]+)?databases(?![\w-])",
                          re.IGNORECASE)
    # Where the count may be read from. The report states it in the title,
    # the abstract and section 2, and those are the three places that have to
    # agree with the fact sheet. A figure caption states the scope of its own
    # figure - Figure 1 covers the 10 databases that reach gene level, which
    # data_dictionary.md defines that way - and reading the caption as the
    # report's database count made a true sentence into a problem that
    # survived four repair rounds, because the only way to clear it was to
    # delete something true (attempt_log.md row 113).
    scan = []
    for i, (head, body) in enumerate(sections(text)):
        low = head.lower()
        # index 0 is the title and whatever precedes the first heading
        if i == 0 or low.startswith(("abstract", "2.", "2 ")):
            scan.append(head)
            scan.extend(body.splitlines())
    if not scan:
        scan = text.splitlines()

    said = set()
    for raw in scan:
        line = raw
        if IMG.search(line) or is_table_line(line.strip()):
            # a caption is the figure's own scope, not the report's count
            continue
        if line.lstrip().startswith("#"):
            # Drop the hash marks and the heading's own number: "## 2.
            # Databases and what was extracted" states no count.
            line = re.sub(r"^\s*#{1,6}\s*(?:\d+(?:\.\d+)*\.?\s*)?", "", line)
        pieces = line.split("|") if "|" in line else [line]
        for piece in pieces:
            for m in DB_COUNT.finditer(piece):
                tok = m.group(1).lower()
                v = WORDNUM.get(tok, int(tok) if tok.isdigit() else None)
                if v is not None:
                    said.add(v)
    if n_db is not None:
        if not said:
            problems.append(
                f"the report never states how many databases were used. The "
                f"title, the abstract and section 2 all state it, and the "
                f"number is report_facts.md's n_databases = {n_db} "
                f"(SKILL.md section 3.1.1)")
        for v in sorted(said - {n_db}):
            problems.append(
                f"the report says {v} databases but report_facts.md's "
                f"n_databases is {n_db}. The count is stated in the title, "
                f"the abstract and section 2 and all three take it from that "
                f"one fact (SKILL.md section 3.1.1)")
        t1 = table_rows(text, "Table 1")
        if t1 is not None and t1 != n_db:
            problems.append(
                f"Table 1 has {t1} data rows but n_databases is {n_db}. "
                f"Table 1 is built from the 'Databases used' table in "
                f"report_facts.md and has exactly as many rows "
                f"(SKILL.md section 3.1.1)")

    # CPIC gave allele frequencies. Allele function was never joined, so a
    # phenotype frequency is a claim this project cannot make, and the draft
    # made it two sentences after saying it could not (SKILL.md 3.1.2).
    for m in re.finditer(r"phenotype\s+frequenc", text, re.IGNORECASE):
        line = text[:m.start()].count("\n") + 1
        problems.append(
            f"line {line}: 'phenotype frequency' - CPIC gave allele "
            f"frequencies and allele function was not joined, so the "
            f"phenotype is not known. Write allele frequency "
            f"(SKILL.md section 3.1.2)")

    # A reference with a bare PMID does not meet the brief's source
    # requirement; the full records are in report_facts.md (SKILL.md 3.1.4).
    for head, body in secs:
        if not head.lower().startswith(("10.", "references")):
            continue
        for i, line in enumerate(body.splitlines()):
            if not re.search(r"PMID\s*\d{6,8}", line, re.IGNORECASE):
                continue
            if not re.search(r"\b(19|20)\d{2}\b", line):
                problems.append(
                    f"reference '{line.strip()[:60]}' has a PMID but no "
                    f"year. Copy the whole reference from the 'Full "
                    f"citations' table in report_facts.md "
                    f"(SKILL.md section 3.1.4)")

    # fig_07 pools inhibition records with gene-expression records in one
    # bar, which is the error attempt_log.md row 21 corrected. Using it as
    # evidence would put the report at odds with its own correction
    # (SKILL.md section 3.1).
    for m in re.finditer(r"fig_07_combination_axes", text):
        line = text[:m.start()].count("\n") + 1
        problems.append(
            f"line {line}: fig_07_combination_axes.png is not used in the "
            f"report. It counts inhibition records and gene-expression "
            f"records in one bar, which is the error corrected in "
            f"attempt_log.md row 21. The role split is "
            f"fig_12_assay_roles_v1.png (SKILL.md section 3.1)")

    # Caption numbers run in order of appearance (SKILL.md section 3.1).
    # Only the caption on the image line counts. A draft had [1, 1, 2, 2, ...]
    # because the sentence under each figure also opened with "Figure N.", and
    # the fix is on both sides: the prose writes "in Figure N" (SKILL.md
    # section 3.1) and the check reads the image lines alone.
    caps = [int(n) for n in re.findall(r"!\[\s*(?:\*\*)?Figure (\d+)\.", text)]
    if caps != sorted(set(caps)) or (caps and caps[0] != 1):
        problems.append(
            f"figure caption numbers are {caps}, which is not 1, 2, 3 ... in "
            f"order of appearance. Keep the file names and renumber the "
            f"captions (SKILL.md section 3.1)")

    # The caveats belong in a table, which is why the prose cap is short. The
    # table used to take every caveat the fact sheet states - 36 rows of
    # sentences, about a page and a half of a 20-page limit, for content the
    # brief does not ask for. It now takes the ones whose discovery changed an
    # answer, and the count comes from the fact sheet rather than from a
    # number written here (attempt_log.md row 103).
    allowed = facts_value("n_caveats_in_table_7")
    for head, body in secs:
        if "limitation" in head.lower():
            rows = [l for l in body.splitlines() if is_table_line(l.strip())]
            if not rows:
                problems.append(
                    "section 9 has no table. The caveats go in a table with "
                    "columns # / caveat / what it affects, and only the "
                    "reading of it is prose (SKILL.md section 6)")
            elif allowed is not None:
                # head row and the head/body rule are not caveats
                data = [l for l in rows
                        if not re.match(r"^\s*\|[\s:|-]+\|\s*$", l)]
                if len(data) - 1 > allowed:
                    problems.append(
                        f"Table 7 has {len(data) - 1} data rows and the fact "
                        f"sheet allows {allowed}: the table carries the "
                        f"caveats whose discovery changed an answer, which "
                        f"the sentence under the caveat list in "
                        f"report_facts.md names one by one. The rest are "
                        f"named in a sentence, not tabulated (outline.md "
                        f"section 9)")

    # every number in the report should trace to report_facts.md
    known = facts_numbers()
    if known is None:
        notes.append("  note  report_facts.md not found; number check skipped")
    else:
        unknown = []
        for m in re.finditer(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])", text):
            tok = m.group(0)
            if (tok in known or tok.replace(",", "") in known
                    or len(tok.replace(",", "")) <= 1):
                continue
            line_start = text.rfind("\n", 0, m.start()) + 1
            if text[line_start:line_start + 6].lstrip().startswith("#"):
                continue  # a heading number is not a claim
            # years and figure numbers are not claims
            if re.fullmatch(r"(19|20)\d\d", tok) or tok in {"0", "1", "2"}:
                continue
            # neither is an identifier: a PMID, a DOI, a CAS number, a
            # database accession or anything inside a URL points at a record,
            # it does not assert a quantity
            before = text[max(0, m.start() - 40):m.start()]
            after = text[m.end():m.end() + 2]
            if re.search(r"(pmid|pmcid|pmc|doi|cas|cid|sid|aid|r-hsa-|hsa|"
                         r"gse|chembl|efo|mondo|ensg|rs)[\s:.\-/]*$",
                         before, re.IGNORECASE):
                continue
            if re.search(r"https?://\S*$|\]\(\S*$", before):
                continue
            # part of a hyphenated identifier such as 52918-63-5
            if before.endswith(("-", "/", ".")) or after.startswith(("-", "/")):
                continue
            unknown.append((text[:m.start()].count("\n") + 1, tok))
        for line, tok in unknown[:40]:
            problems.append(f"line {line}: number '{tok}' is not in "
                            f"report_facts.md (SKILL.md section 2, G3)")
        if len(unknown) > 40:
            problems.append(f"... and {len(unknown) - 40} more numbers not in "
                            f"report_facts.md")

    report_sections = [h for h, _ in secs
                       if h.lower().startswith("abstract") or h[:1].isdigit()]
    notes.append(f"  budget applied to {checked} of {len(report_sections)} "
                 f"report sections (a section the budget cannot match is a "
                 f"section whose length was never checked)")
    counts = [words(b) for _, b in secs]
    total = sum(c[0] for c in counts)
    total_all = sum(c[1] for c in counts)
    total_rows = sum(c[2] for c in counts)
    target_total = sum(lo for lo, _ in BUDGET.values())
    cap_total = sum(hi for _, hi in BUDGET.values())
    notes.append(f"  total prose: {total} words "
                 f"(target about {target_total:,}; cap {cap_total:,})")
    notes.append(f"  total with tables: {total_all} words in "
                 f"{total_rows} table rows plus the prose - the cap is on "
                 f"the prose, because a table is the place content is "
                 f"supposed to go")
    if total > cap_total:
        over = []
        for head, body in secs:
            low = head.lower()
            if not (low.startswith("abstract") or low[:1].isdigit()):
                continue
            for key, (target, cap) in BUDGET.items():
                if key in low:
                    n = words(body)[0]
                    if n > target:
                        over.append((n - target, head, n, target))
                    break
        over.sort(reverse=True)
        where = "; ".join(f"{h} is {n} against a target of {tg}, so {d} over"
                          for d, h, n, tg in over[:4]) or "no single section"
        problems.append(
            f"total is {total} words of prose, over the {cap_total:,} cap by "
            f"{total - cap_total}. The target is {target_total:,}, and the "
            f"target is what to write to: a report at the cap converts to "
            f"more pages than the brief allows. Cut from the longest "
            f"sections first: {where}. Shorten the sentences; do not move "
            f"them into a table, which costs more paper than the sentence "
            f"did, and never delete a counter-example, an absence or a "
            f"limit.")

    # An image line has to start a line of its own with a blank line in
    # front of it. Markdown folds an image that follows text straight into
    # that paragraph, and the figure then renders inside the prose: it
    # happened to one figure in a generated report and only the person who
    # converted the file and looked at it caught it (attempt_log.md row 110).
    for i, line in enumerate(lines, 1):
        if not IMG.search(line):
            continue
        before = line[:IMG.search(line).start()].strip()
        if before:
            problems.append(
                f"line {i}: the image line for this figure is on the end of a "
                f"sentence ('...{before[-40:]}'). An image line starts its own "
                f"line, or the figure is rendered inside the paragraph "
                f"(outline.md, figure placement rules)")
        elif i > 1 and lines[i - 2].strip():
            problems.append(
                f"line {i}: the image line has text on the line above it "
                f"('{lines[i - 2].strip()[-40:]}'). Leave a blank line before "
                f"it, or Markdown folds the figure into that paragraph "
                f"(outline.md, figure placement rules)")
        elif i < len(lines) and lines[i].strip() and not IMG.search(lines[i]):
            warnings.append(
                f"line {i}: the line after this image line is not blank. "
                f"Leave one, so the sentence under the figure is its own "
                f"paragraph")

    # Every claim the fact sheet says the report has to carry. A rewrite or a
    # shortened caption can take a counter-example out, and nothing noticed
    # (attempt_log.md row 110).
    must = facts_must_say()
    if must is None:
        notes.append("  note  no claims table in report_facts.md; the "
                     "required-claim check was skipped")
    else:
        flat_low = flat(text).lower()
        missing = 0
        for claim, pats in must:
            absent = [p for p in pats
                      if not re.search(p, flat_low, re.IGNORECASE)]
            if not absent:
                continue
            missing += 1
            problems.append(
                f"the report does not say: {claim}. Nothing matching "
                + " or ".join(f"'{a}'" for a in absent[0].split("|")[:4])
                + " is anywhere in it. Write the claim in your own words - it "
                f"is a counter-example, an absence or a limit, and those are "
                f"never cut for length (report_facts.md, claims the report "
                f"must make)")
        notes.append(f"  claims the report must make: {len(must)} checked, "
                     f"{missing} missing")

    # Caption length. The caption is not in the section budget and was not
    # counted at all, which one run read as permission for 131-word captions
    # (attempt_log.md row 107). It is counted now, and an over-long caption
    # is a problem rather than a warning because it is what puts the report
    # over the page limit, and because the fix is mechanical.
    caps = captions(text)
    if caps:
        cap_total = sum(n for _, _, n in caps)
        longest = max(n for _, _, n in caps)
        notes.append(
            f"  captions: {len(caps)}, {cap_total} words in all, "
            f"{cap_total // len(caps)} on average, longest {longest} "
            f"(cap {CAPTION_WORDS} each)")
        over = [(label, n) for label, _body, n in caps if n > CAPTION_WORDS]
        for label, n in over[:6]:
            problems.append(
                f"the caption of {label} is {n} words, over the "
                f"{CAPTION_WORDS}-word cap. A caption is two sentences: what "
                f"the figure shows, and what it cannot show. Keep the second "
                f"one - it is the sentence from figure_notes_v1.md - and cut "
                f"what the prose beside the figure already says "
                f"(outline.md, figure placement rules)")
        if len(over) > 6:
            problems.append(f"... and {len(over) - 6} more captions over the "
                            f"{CAPTION_WORDS}-word cap")
        for label, body, n in caps:
            k = sentences(body)
            if n and k < 2:
                # A problem, not a warning. One run wrote all fifteen
                # captions as a single sentence and dropped every "cannot
                # show" sentence with them; the repair loop skipped it
                # because warnings are house style, and the sentence this
                # report is judged on was the one that went missing. A cap
                # that is exceeded is visible; a sentence that is absent is
                # not (attempt_log.md row 113).
                problems.append(
                    f"the caption of {label} is one sentence. A caption is "
                    f"two: what the figure shows, then what it cannot show. "
                    f"The second comes from the Cannot show entry for this "
                    f"figure in experiment/figure_notes_v1.md and is the one "
                    f"sentence a caption may never drop "
                    f"(outline.md, figure placement rules)")
            elif k > 2:
                warnings.append(
                    f"the caption of {label} runs to {k} sentences against "
                    f"two. What to conclude goes in the one sentence under "
                    f"the figure, not in the caption")

    # The page limit is the brief's, and a grader who does not convert the
    # report would otherwise never meet it. So it is estimated here too,
    # from the measured layout, and an estimate over the cap stops the run
    # (attempt_log.md row 106).
    est, parts = estimated_pages(text)
    notes.append(
        f"  estimated pages: about {est} (cap {PAGE_CAP}) - "
        f"{parts['prose words']} words of prose and "
        f"{parts['caption words']} of caption about "
        f"{parts['prose']:.1f}, {parts['figure count']} figures about "
        f"{parts['figures']:.1f}, {parts['table rows']} table rows about "
        f"{parts['tables']:.1f}. Estimated from a converted report, so it "
        f"is good to about a page; `python3 report/estimate_pages.py` "
        f"converts and counts")
    # What the prose may be, with this report's figures and tables already
    # on the paper. This is the number that binds, and it is usually well
    # under the sum of the section caps: a section cap says where length may
    # sit when the other sections are under, not what may all be spent.
    fits = int((PAGE_CAP - parts["figures"] - parts["tables"])
               * WORDS_PER_PAGE) - parts["caption words"]
    if est > PAGE_CAP:
        problems.append(
            f"the report is estimated at about {est} pages against a cap of "
            f"{PAGE_CAP}. The paper is sitting in: prose "
            f"{parts['prose']:.1f}, figures {parts['figures']:.1f}, tables "
            f"{parts['tables']:.1f} pages. With these "
            f"{parts['figure count']} figures, {parts['table rows']} "
            f"table rows and {parts['caption words']:,} words of caption, "
            f"about {fits:,} words of prose fit in "
            f"{PAGE_CAP} pages and the report has {parts['prose words']:,}, "
            f"so about {parts['prose words'] - fits:,} words have to go. "
            f"Write towards the {target_total:,}-word target, which is what "
            f"the targets were set from; do not shrink the figures or the "
            f"type, and do not move prose into a table, which takes more "
            f"paper than the sentence it replaces (SKILL.md section 6)")
    elif est == PAGE_CAP:
        warnings.append(
            f"the report is estimated at about {PAGE_CAP} pages, which is "
            f"the cap exactly. The estimate is good to about a page, so "
            f"this one may convert over it; writing to the "
            f"{target_total:,}-word target leaves the margin")

    # Each citation has to be the Europe PMC wording, character for character.
    cites = facts_citations()
    if cites is None:
        notes.append("  note  no Full citations table in report_facts.md; "
                     "citation check skipped")
    else:
        flat_text = flat(text)
        missing = 0
        for pmid, ref in sorted(cites.items()):
            if pmid not in text:
                continue
            if flat(ref) in flat_text:
                continue
            missing += 1
            # say which part is wrong, so the fix is one line
            journal = None
            jm = re.search(r"\.\s*([^.]+?)\.\s*(\d{4});", ref)
            if jm:
                journal = jm.group(1).strip()
            why = []
            if journal and flat(journal) not in flat_text:
                why.append(f"the journal is '{journal}'")
            ym = re.search(r"(\d{4});", ref)
            if ym and ym.group(1) not in text:
                why.append(f"the year is {ym.group(1)}")
            tail = (" - " + "; ".join(why)) if why else ""
            problems.append(
                f"the reference for PMID {pmid} does not match the Full "
                f"citations table in report_facts.md{tail}. Copy the row "
                f"verbatim: {ref} (SKILL.md section 3.1.4)")
        notes.append(f"  citations checked against report_facts.md: "
                     f"{len(cites)} known, {missing} mismatched")

    # The reproduction numbers are two, and only two. Digits alone do not
    # catch "7 of 8 build steps", because 7 and 8 are in report_facts.md for
    # other reasons, so the sentence that names the thing is checked instead.
    n_steps = facts_value("n_build_steps_rerun")
    n_same = facts_value("n_tracked_outputs_identical")
    # Only prose. A table row is not a sentence: splitting the whole document
    # on sentence punctuation cut Table 7's caveat rows at their cell walls,
    # so a row that named the build steps and a row that carried the number
    # became two "sentences" and the first was reported as missing the second
    # (attempt_log.md row 98).
    in_table = set()
    for i, ln in enumerate(lines):
        if is_table_line(ln.strip()):
            in_table.add(i)
    in_table |= table_line_numbers(text)
    prose_only = "\n".join("" if i in in_table or ln.strip().startswith("![")
                           else ln for i, ln in enumerate(lines))
    for sent in re.split(r"(?<=[.;])\s+", prose_only):
        low = sent.lower()
        if n_steps and "build step" in low and str(n_steps) not in sent:
            problems.append(
                f"a sentence names the build steps without the only number "
                f"the run produced ({n_steps}): \"{sent.strip()[:120]}\" "
                f"(SKILL.md section 3.1.5)")
        if (n_same and re.search(r"byte[- ]identical|identical output", low)
                and str(n_same) not in sent):
            problems.append(
                f"a sentence names the byte-identical outputs without the "
                f"only number the run produced ({n_same}): "
                f"\"{sent.strip()[:120]}\" (SKILL.md section 3.1.5)")

    # A run read another project's outline and style from a sibling folder on
    # the user's machine (a PARP1 virtual-screening study) alongside this
    # project's report_facts.md. Nothing of that project belongs here, and a
    # term from it in the report is the clearest sign the wrong files were
    # read (attempt_log.md row 53).
    FOREIGN = (r"PARP-?1?\b", r"olaparib", r"niraparib", r"talazoparib",
               r"rucaparib", r"veliparib", r"virtual screen", r"ZINC\d",
               r"Enamine", r"pharmacophore", r"homology model")
    for pat in FOREIGN:
        m = re.search(pat, text, re.IGNORECASE)
        if m:
            line = text[:m.start()].count("\n") + 1
            problems.append(
                f"line {line}: '{m.group(0)}' belongs to another project. This "
                f"report is about pyrethroid insecticides and CYP-mediated "
                f"clearance; if a term like this is in the text, the files "
                f"that were read were not all from this repository "
                f"(SKILL.md section 1 rule 0)")

    # A counted quantity written as a word cannot be traced, so it is banned.
    # The reference list is exempt: an article title is quoted, not asserted.
    in_refs = False
    for i, line in enumerate(lines, 1):
        st = line.strip()
        if st.startswith("#"):
            in_refs = "reference" in st.lower()
            continue
        if in_refs or not st or st.startswith((">", "![", "|")):
            continue
        for m in WORD_NUM.finditer(st):
            warnings.append(
                f"line {i}: '{m.group(1)}' is a quantity written as a word. "
                f"Write it as a digit, so that every number in the report can "
                f"be checked against report_facts.md (SKILL.md section 2, G3)")

    print("word budget")
    print("\n".join(notes))
    if warnings:
        # Printed in full, never truncated: the point of a warning is that a
        # person reads the list and decides which entries are worth the time.
        print(f"\n{len(warnings)} warning(s) - house style, not marked; "
              f"the conversion goes ahead:")
        for w in warnings:
            print("  ~ " + w)
    if problems:
        print(f"\n{len(problems)} problem(s):")
        for p in problems:
            print("  - " + p)
    else:
        print("\nno problems found by the mechanical checks"
              + (f" ({len(warnings)} warning(s) above)" if warnings else ""))
    return problems


# A figure at full body width eats most of a page, and the brief gives a
# tie-break to the shorter report, so every image is inserted at
# FIG_WIDTH_IN inches rather than at the body width of the A4 page.
#
# 4.5 inches, measured and not guessed. It was cut to 4.0 on 2026-12-20 to
# save paper on a Letter page; with the template on A4 the same report
# converts to the same page count at 4.0, 4.3 and 4.5 inches, and gains a
# page at 4.8. Readability is a graded item, so the width goes back to the
# widest one that costs nothing (attempt_log.md rows 94 and 109).
FIG_WIDTH_IN = 4.5
PAGE_CAP = 20

# The page count without converting anything.
#
# A grader who never runs pandoc never learns that the report is over the
# limit, and the limit is the brief's. So --check carries a model of the
# layout, fitted to the one report that has been converted on the project
# owner's machine with reference.docx applied: 21 pages at 2,715 words of
# prose, 15 figures and 101 table rows; 20 pages at 2,654 words, the same
# figures and tables. Removing the figures from that report left 16 pages
# and removing the tables left 16, which puts the figures at about 5 pages
# and the tables at about 5 of the 21 once the rest reflows.
#
# Solving those three measurements for the three parts gives the constants
# below. They are a straight line through measured points, so the estimate
# is good to about a page and is printed as a range, never as a fact; a
# converted page count always wins over it.
#
# Refitted on 2026-12-21 to count caption words, which the first fit left
# out: those two conversions carried 974 words of caption, and a third
# conversion of the same report with 1,973 words of caption came to 23
# pages. All three land where the constant below puts them - 20 at 3,628
# words of text, 21 at 3,689, 23 at 4,586 - which is the only check this
# model has had against a point it was not fitted to.
#
# Figure width is not in the model because it was measured not to matter
# over the range this report uses: 3.2, 3.4, 3.6, 4.0, 4.3 and 4.5 inches
# all converted to the same page count, and 4.8 cost a page
# (attempt_log.md rows 102, 106 and 109).
#
# The fit is deliberately the stricter of the two machines this template has
# been converted on. The project owner's Windows machine put the written
# report at 21 pages; this project's Linux container converts the
# cross-model report, which is longer, to 19. The difference is the
# machine - font substitution and paper size - not the content, and a
# grader converting on a machine with the real fonts is closer to the
# first. An estimate that runs a page or two pessimistic costs a writer
# some words; one that runs optimistic costs the submission its page
# limit.
# A4 holds about 5% more than the Letter page those conversions were made
# on: the same report came to one page less when the template moved to A4 on
# 2026-12-21, and one page in twenty is where that factor comes from. It is
# applied to all three parts rather than to the prose alone, because a taller
# page takes more table rows and more figures too (attempt_log.md row 108).
A4_OVER_LETTER = 1.05
WORDS_PER_PAGE = 365.0 * A4_OVER_LETTER        # prose and caption words
PAGES_PER_FIGURE = (1.0 / 3.0) / A4_OVER_LETTER
PAGES_PER_TABLE_ROW = 0.0495 / A4_OVER_LETTER


# A caption is two sentences and at most CAPTION_WORDS words of them. It was
# unbounded until 2026-12-21, and `--check` did not count caption words at
# all, which read as permission: one run wrote fifteen captions averaging 131
# words, 1,973 words in all, against 2,613 words of body prose. Most of it
# repeated a sentence the prose already carried, so cutting the captions back
# to 974 words lost nothing and took the report from 23 pages to 21
# (attempt_log.md row 107).
CAPTION_WORDS = 50


def captions(text):
    """[(figure label, caption text, word count)] for every image line."""
    out = []
    for m in IMG.finditer(text):
        alt = re.match(r"!\[([^\]]*)\]", m.group(1)).group(1)
        label = alt.split(".")[0].strip() if "." in alt else alt[:20]
        body = alt.split(".", 1)[1] if "." in alt else alt
        out.append((label, body.strip(), len(WORD.findall(body))))
    return out


def sentences(st):
    """Rough sentence count: enough to tell one sentence from four."""
    return len([p for p in re.split(r"(?<=[.!?])\s+", st.strip()) if p])


def estimated_pages(text):
    """(pages, parts) for a report, without converting it.

    pages is rounded up, as paper is. parts says where the paper goes, which
    is the part a writer can act on: the advice for a long report depends on
    whether the prose, the figures or the tables are carrying it.
    """
    prose = rows = figs = 0
    for _, body in sections(text):
        p, _all, r = words(body)
        prose += p
        rows += r
    caps = captions(text)
    cap_words = sum(n for _, _, n in caps)
    figs = len(caps)
    wide = sum(1 for line in text.splitlines()
               for name in WIDE_FIGURES if name in line and IMG.search(line))
    parts = {
        # Captions are set at 10 pt and are not in the section budget, but
        # they are on the paper: they were left out of this model until a
        # thousand words of them moved the report by two pages.
        "prose": (prose + cap_words) / WORDS_PER_PAGE,
        # A figure inserted at the full text width is 1.4 times as tall as
        # one at the common width, so it costs that much more paper.
        "figures": (figs + 0.4 * wide) * PAGES_PER_FIGURE,
        "tables": rows * PAGES_PER_TABLE_ROW,
    }
    parts["prose words"] = prose
    parts["caption words"] = cap_words
    parts["figure count"] = figs
    parts["table rows"] = rows
    total = parts["prose"] + parts["figures"] + parts["tables"]
    return math.ceil(total - 1e-9), parts


IMG = re.compile(r"(!\[[^\]]*\]\([^)]+\))(\{[^}]*\})?")
# Hangul syllables, plus the jamo blocks, so a stray single letter counts
HANGUL = re.compile(r"[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]")


def image_paths(text):
    """(line number, path as written) for every image line in the report."""
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        for m in IMG.finditer(line):
            # the path is the trailing ](...) - a caption has brackets of
            # its own, and the first pair in the line is usually in the text
            rel = re.search(r"\]\(([^)]+)\)$", m.group(1))
            if rel:
                out.append((i, rel.group(1).strip()))
    return out


# One figure is a list of 22 labelled lanes, so its labels are the smallest
# type on the page. At the common width they land at about 5 pt. It goes in
# at the full text width instead, where the same labels are about 7 pt, and
# it is the only figure that needs it (attempt_log.md row 115).
TEXT_WIDTH_IN = 6.3
WIDE_FIGURES = {"fig_15_pxr_cyp_measurements_v1.png": TEXT_WIDTH_IN}


def figure_width(path):
    for name, width in WIDE_FIGURES.items():
        if name in path:
            return width
    return FIG_WIDTH_IN


def size_images(text):
    """Give every image an explicit width, keeping one it already has."""
    n = [0]

    def sub(m):
        attr = m.group(2)
        if attr and "width" in attr:
            return m.group(0)
        n[0] += 1
        w = figure_width(m.group(0))
        if attr:
            return m.group(1) + attr[:-1] + f" width={w}in}}"
        return m.group(1) + f"{{width={w}in}}"

    out = IMG.sub(sub, text)
    return out, n[0]


def page_count(pdf):
    """Pages in a pdf, or None when pdfinfo is not installed."""
    if not shutil.which("pdfinfo"):
        return None
    r = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True)
    m = re.search(r"^Pages:\s+(\d+)", r.stdout, re.M)
    return int(m.group(1)) if m else None


# The Word template the conversion styles from. Without it pandoc uses its
# own, which sets the body to 12 pt and leaves the margins to whatever the
# reader's Word defaults to; readability is a graded item, so the sizes are
# fixed in a committed file (report/build_reference_docx.py writes it).
REFERENCE_DOCX = os.path.join(HERE, "reference.docx")


def reference_sizes():
    """The point sizes reference.docx sets, read straight out of its XML.

    Reading them needs no third-party package, so the conversion can report
    what the report is about to be typeset at even on a machine that cannot
    rebuild the template.
    """
    import zipfile
    try:
        with zipfile.ZipFile(REFERENCE_DOCX) as z:
            styles = z.read("word/styles.xml").decode("utf-8")
            document = z.read("word/document.xml").decode("utf-8")
    except (OSError, KeyError, zipfile.BadZipFile):
        return None
    out = {}
    for sid, label in (("Normal", "body"), ("Compact", "table text"),
                       ("Caption", "captions")):
        m = re.search(r'<w:style [^>]*w:styleId="%s"[ >].*?</w:style>' % sid,
                      styles, re.S)
        if m:
            half = re.search(r'<w:sz w:val="(\d+)"', m.group(0))
            if half:
                out[label] = int(half.group(1)) / 2
    page = xml_attrs(document, "w:pgSz")
    if "w:w" in page and "w:h" in page:
        w_cm = round(page["w:w"] / 567, 1)
        h_cm = round(page["w:h"] / 567, 1)
        name = {(21.0, 29.7): "A4", (21.6, 27.9): "Letter"}.get((w_cm, h_cm))
        out["paper"] = f"{w_cm} x {h_cm} cm" + (f" ({name})" if name else "")
    mar = xml_attrs(document, "w:pgMar")
    if "w:top" in mar:
        # a twip is a twentieth of a point, and a centimetre is 567 of them
        out["margin_cm"] = round(mar["w:top"] / 567, 1)
    m = re.search(r'<w:style [^>]*w:styleId="Normal"[ >].*?</w:style>',
                  styles, re.S)
    if m:
        line = re.search(r'w:line="(\d+)"', m.group(0))
        if line:
            out["line_spacing"] = round(int(line.group(1)) / 240, 2)
    return out


# A table that pandoc writes gets equal column widths, whatever is in the
# columns. With nine columns on A4 that is about 0.6 in each, and Word and
# LibreOffice then break words across lines in the middle: the submitted pdf
# read "bifenthri n" and "permet hrin". The report cannot be regenerated at
# every conversion, so the fit is done here, on the docx pandoc just wrote.
TABLE_PT = 10.0          # the table text size in reference.docx
MIN_TABLE_PT = 8.0       # how small a wide table may go before it is left wide
CELL_PAD_TWIPS = 240     # the cell's own left and right margins
# Character widths are in CHAR_EM below, measured one character at a time.


class TableFitError(Exception):
    """The table fit could not run, which is a failure and not a note."""


def xml_attrs(xml, tag):
    """The numeric attributes of the first <tag ...> in xml, by name.

    XML does not promise an attribute order, and two pandoc builds do not
    agree on one: the version here writes <w:pgSz w:h=".." w:w=".."> and the
    version on the author's machine writes w:w first, so a pattern that
    spells the order out silently matched nothing and every table was left
    as pandoc had it (attempt_log.md row 116).
    """
    m = re.search(rf"<{tag}\b[^>]*>", xml)
    if not m:
        return {}
    return {k: int(v)
            for k, v in re.findall(r'([\w:]+)="(\d+)"', m.group(0))}


def _cell_texts(tbl_xml):
    """[[cell text, ...] per row] for one <w:tbl> block."""
    rows = []
    for tr in re.findall(r"<w:tr[ >].*?</w:tr>", tbl_xml, re.S):
        cells = []
        for tc in re.findall(r"<w:tc>.*?</w:tc>", tr, re.S):
            # <w:t ...> only: <w:tcPr/> and <w:tbl> start with the same
            # three characters, and a regex that takes them reads XML as
            # content and sizes every column from it.
            runs = re.findall(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", tc, re.S)
            cells.append(html.unescape(" ".join(runs)))
        if cells:
            rows.append(cells)
    return rows


# The width of one character in em, measured from a converted pdf of this
# project's own reference.docx (pdftotext -bbox, one line per character,
# twenty of each). A flat 'characters times points' estimate was wrong by
# a third between 'species' and 'compound', which is why a column looked
# wide enough and LibreOffice broke the word anyway (attempt_log.md row
# 118). An unknown character is charged the widest letter.
CHAR_EM = {
    ' ': 0.25, '%': 0.89, '(': 0.382, ')': 0.382, '+': 0.554, ',': 0.205,
    '-': 0.33, '.': 0.25, '/': 0.49, '0': 0.517, '1': 0.362, '2': 0.472,
    '3': 0.461, '4': 0.492, '5': 0.475, '6': 0.47, '7': 0.47, '8': 0.485,
    '9': 0.478, ':': 0.264, ';': 0.264, 'A': 0.599, 'B': 0.579, 'C': 0.519,
    'D': 0.625, 'E': 0.54, 'F': 0.509, 'G': 0.539, 'H': 0.696, 'I': 0.343,
    'J': 0.304, 'K': 0.63, 'L': 0.501, 'M': 0.888, 'N': 0.693, 'O': 0.599,
    'P': 0.533, 'Q': 0.599, 'R': 0.613, 'S': 0.453, 'T': 0.557, 'U': 0.687,
    'V': 0.598, 'W': 0.889, 'X': 0.571, 'Y': 0.557, 'Z': 0.507, 'a': 0.47,
    'b': 0.52, 'c': 0.421, 'd': 0.52, 'e': 0.441, 'f': 0.313, 'g': 0.459,
    'h': 0.554, 'i': 0.277, 'j': 0.255, 'k': 0.525, 'l': 0.271, 'm': 0.813,
    'n': 0.558, 'o': 0.48, 'p': 0.52, 'q': 0.501, 'r': 0.396, 's': 0.392,
    't': 0.325, 'u': 0.546, 'v': 0.47, 'w': 0.72, 'x': 0.483, 'y': 0.482,
    'z': 0.428,
}
WIDEST_EM = 0.89
# Another machine may substitute the font, so leave a little room.
FONT_SAFETY = 1.05


def text_twips(text, pt):
    """How wide a piece of text is at pt, in twips."""
    em = sum(CHAR_EM.get(c, WIDEST_EM) for c in text)
    return int(em * pt * 20 * FONT_SAFETY)


def _tight_need(rows, i, pt):
    """The width one column's longest word actually takes, and no more.

    One number, used both to lay a column out and to say whether its word
    breaks. Two numbers was the mistake: the layout thought a column was
    wide enough and the test agreed, and LibreOffice broke the word anyway
    (attempt_log.md row 118).
    """
    texts = [r[i] for r in rows if i < len(r)]
    widest = max([text_twips(w, pt) for t in texts for w in t.split()]
                 or [text_twips("abc", pt)])
    return widest + CELL_PAD_TWIPS


def _column_widths(rows, available, pt, crowded=False):
    """Column widths in twips, or None if the longest words will not fit.

    A column has to be wide enough for its longest single word, or the word
    is broken in the middle. Whatever is left over after that is shared out
    in proportion to how much text each column actually carries.
    """
    n = max(len(r) for r in rows)
    need, want = [], []
    for i in range(n):
        texts = [r[i] for r in rows if i < len(r)]
        mean = (sum(text_twips(t, pt) for t in texts)
                / max(len(texts), 1))
        # comfortable: the longest word with a little air around it
        need.append(int(_tight_need(rows, i, pt) * 1.12))
        want.append(int(mean * 0.8) + CELL_PAD_TWIPS)
    if sum(need) > available:
        if not crowded:
            return None
        # The comfortable widths do not fit, so fall back to the tight ones:
        # exactly what each column's longest word measures, and nothing
        # spare. An unbroken word is worth more than a comfortable column,
        # and this is what was missing when "pathway s" and "symbo l" still
        # broke in a nine-column table (attempt_log.md row 118).
        tight = [_tight_need(rows, i, pt) for i in range(n)]
        if sum(tight) <= available:
            spare = available - sum(tight)
            weight = [max(w - t, 1) for w, t in zip(want, tight)]
            out = [t + int(spare * e / sum(weight))
                   for t, e in zip(tight, weight)]
        else:
            # Even the longest words cannot all fit. Share in proportion to
            # them, so what breaks is the column with the longest word.
            out = [max(int(available * t / sum(tight)), CELL_PAD_TWIPS)
                   for t in tight]
        out[-1] += available - sum(out)
        return out
    spare = available - sum(need)
    extra = [max(w - n_, 0) for w, n_ in zip(want, need)]
    total = sum(extra)
    if total <= 0:
        out = [n_ + spare // len(need) for n_ in need]
    else:
        out = [n_ + int(spare * e / total) for n_, e in zip(need, extra)]
    out[-1] += available - sum(out)
    return out


def _breaking_columns(rows, widths, pt):
    """Which columns are still too narrow for their longest word.

    The width used to lay a table out is deliberately generous, so that a
    column is comfortable rather than exact. This is the other measurement:
    the width a word actually takes, used only to say whether it breaks.
    """
    return [i + 1 for i, w in enumerate(widths)
            if _tight_need(rows, i, pt) > w]


def _shrink_runs(tbl_xml, pt):
    """Set every run in one table to pt, so a wide table can hold its words."""
    half = str(int(round(pt * 2)))
    def run(m):
        body = m.group(0)
        if "<w:rPr>" in body:
            body = re.sub(r"<w:sz w:val=\"\d+\" ?/>", "", body)
            body = re.sub(r"<w:szCs w:val=\"\d+\" ?/>", "", body)
            return body.replace(
                "<w:rPr>",
                f"<w:rPr><w:sz w:val=\"{half}\" /><w:szCs w:val=\"{half}\" />", 1)
        return body.replace(
            "<w:r>",
            f"<w:r><w:rPr><w:sz w:val=\"{half}\" /><w:szCs w:val=\"{half}\" /></w:rPr>",
            1)
    return re.sub(r"<w:r>.*?</w:r>", run, tbl_xml, flags=re.S)


def fit_tables(docx):
    """Give every table in the docx column widths its words fit in.

    Returns a list of lines describing what was changed, for the log.
    """
    import zipfile
    with zipfile.ZipFile(docx) as z:
        names = z.namelist()
        parts = {n: z.read(n) for n in names}
    xml = parts["word/document.xml"].decode("utf-8")
    page = xml_attrs(xml, "w:pgSz")
    mar = xml_attrs(xml, "w:pgMar")
    if "w:w" not in page or "w:left" not in mar or "w:right" not in mar:
        # Returning quietly here is how a report with broken words reached a
        # pdf: the fit did nothing and the log said so in one line among
        # twenty. This stops the conversion instead.
        raise TableFitError(
            "the page size or the margins are not in the docx, so no column "
            "width could be worked out and every table was left at pandoc's "
            "equal widths. The words in a wide table will break in the "
            "middle. Check <w:pgSz> and <w:pgMar> in word/document.xml")
    available = page["w:w"] - mar["w:left"] - mar["w:right"]
    notes, out, last = [], [], 0
    for m in re.finditer(r"<w:tbl>.*?</w:tbl>", xml, re.S):
        tbl = m.group(0)
        rows = _cell_texts(tbl)
        n = len(re.findall(r"<w:gridCol ", tbl))
        if not rows or not n:
            continue
        # Keep the type at its full size whenever the words still fit:
        # a table set two points smaller to buy a page is a table the
        # grader has to squint at, and readability is a marked item. The
        # size only comes down when a word would otherwise break.
        pt, widths, broken = TABLE_PT, None, None
        for trial in (TABLE_PT, 9.5, 9.0, 8.5, MIN_TABLE_PT):
            widths = (_column_widths(rows, available, trial)
                      or _column_widths(rows, available, trial, crowded=True)
                      or [])
            broken = _breaking_columns(rows, widths, trial) if widths else [1]
            pt = trial
            if not broken:
                break
        if broken:
            notes.append(
                f"a {n}-column table is too wide even at {MIN_TABLE_PT:g} pt: "
                f"column(s) {broken} will break a word in the middle. Drop a "
                f"column or shorten what is in it")
        if len(widths) == n:
            grid = "".join(f"<w:gridCol w:w=\"{w}\" />" for w in widths)
            tbl = re.sub(r"<w:tblGrid>.*?</w:tblGrid>",
                         f"<w:tblGrid>{grid}</w:tblGrid>", tbl, flags=re.S)
        if pt < TABLE_PT:
            tbl = _shrink_runs(tbl, pt)
            notes.append(f"a {n}-column table set in {pt:g} pt so its words "
                         f"fit the column")
        out.append(xml[last:m.start()])
        out.append(tbl)
        last = m.end()
    out.append(xml[last:])
    parts["word/document.xml"] = "".join(out).encode("utf-8")
    with zipfile.ZipFile(docx, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.writestr(n, parts[n])
    return notes


def convert(src=SRC, stem="report"):
    if not shutil.which("pandoc"):
        print("pandoc not found; cannot convert. Install pandoc or convert "
              "report.md by hand.")
        return 1
    sizes = reference_sizes()
    if sizes is None:
        print(f"FAIL: {os.path.relpath(REFERENCE_DOCX, ROOT)} is missing. "
              f"Without it pandoc styles the report from its own template, "
              f"the body comes out at 12 pt and the margins are left to the "
              f"reader's Word. Rebuild it with "
              f"report/build_reference_docx.py --overwrite.")
        return 1
    with open(src, encoding="utf-8") as f:
        sized, n_sized = size_images(f.read())
    tmp = os.path.join(HERE, f".{stem}.sized.md")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(sized)
    wide = ", ".join(f"{name} at {w} in" for name, w in WIDE_FIGURES.items())
    print(f"figures given an explicit width of {FIG_WIDTH_IN} in: {n_sized} "
          f"(except {wide})")

    docx = os.path.join(HERE, f"{stem}.docx")
    pdf = os.path.join(HERE, f"{stem}.pdf")
    base = ["pandoc", tmp, "--resource-path",
            os.pathsep.join([HERE, os.path.join(ROOT, "experiment")]),
            f"--reference-doc={REFERENCE_DOCX}"]
    # No table of contents. pandoc writes a field that Word fills in when the
    # reader updates it and LibreOffice leaves empty, so the pdf that gets
    # read carried a bare "Table of Contents" line with nothing under it - and
    # outline.md tells the report not to have one in the first place.
    subprocess.run(base + ["-o", docx], check=True, cwd=ROOT)
    # pandoc gives every column the same width; the fit is done here, on the
    # file it just wrote, so a report does not have to be regenerated to stop
    # its table breaking words in the middle (attempt_log.md row 115).
    try:
        for note in fit_tables(docx):
            print("  " + note)
    except TableFitError as exc:
        print(f"FAIL: table fit: {exc}")
        return 1
    print(f"wrote {os.path.relpath(docx, ROOT)}")
    print(f"styled from {os.path.relpath(REFERENCE_DOCX, ROOT)}: paper "
          f"{sizes.get('paper')}, body "
          f"{sizes.get('body')} pt, table text {sizes.get('table text')} pt, "
          f"captions {sizes.get('captions')} pt, line spacing "
          f"{sizes.get('line_spacing')}, margins {sizes.get('margin_cm')} cm")
    os.remove(tmp)
    # LibreOffice gives a pdf that matches the docx, which is what gets read
    if shutil.which("soffice"):
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf",
                        "--outdir", HERE, docx],
                       check=False, stdout=subprocess.DEVNULL)
        if os.path.exists(pdf):
            print(f"wrote {os.path.relpath(pdf, ROOT)}")
            pages = page_count(pdf)
            if pages is None:
                print("pdfinfo not installed; page count not measured")
            else:
                print(f"pages: {pages} (cap {PAGE_CAP})")
                if pages > PAGE_CAP:
                    # The brief gives a hard page limit, so this is a FAIL and
                    # not a note: the file exists, but it is not submittable
                    # at this length (attempt_log.md row 96).
                    # "Move prose into a table" was the advice here until
                    # the pages were measured by part: the tables are about
                    # 8 of this report's pages and the prose about 7, so
                    # moving a sentence into a table makes the report longer
                    # on paper while making it shorter by the word count
                    # (attempt_log.md row 102).
                    print(f"FAIL: the report is {pages - PAGE_CAP} page(s) "
                          f"over the cap of {PAGE_CAP}. Do not shrink the "
                          "figures or the type, and do not move prose into a "
                          "table - a table row costs more paper than the "
                          "sentence it replaces. Cut prose, starting with "
                          "the sections furthest over their target above, "
                          "and keep every counter-example, absence and "
                          "limit (SKILL.md section 6).")
                    return 1
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="run the checks and stop")
    ap.add_argument("--force", action="store_true",
                    help="convert even though checks failed")
    ap.add_argument("path", nargs="?",
                    help="the markdown file to check; defaults to "
                         "report/report.md, or report/report_draft.md while "
                         "the report is still being written")
    a = ap.parse_args()

    src = pick_source(a.path)
    if not os.path.exists(src):
        print(f"{os.path.relpath(src, ROOT)} does not exist yet. Solar Pro4 "
              f"writes it by following skill/evidence-report/SKILL.md. "
              f"A draft at {os.path.relpath(DRAFT, ROOT)} is checked too, and "
              f"`--check <path>` checks any file.")
        return 1
    print(f"checking {os.path.relpath(src, ROOT)}")
    with open(src, encoding="utf-8") as f:
        text = f.read()

    problems = check(text, strict=not a.check)
    if a.check:
        return 1 if problems else 0
    if problems and not a.force:
        print("\nnot converting while the checks fail. Fix the rules in "
              "skill/evidence-report/SKILL.md and regenerate the report; do "
              "not edit report.md by hand. Use --force only to see the "
              "layout.")
        return 1
    return convert(src=src, stem=os.path.splitext(os.path.basename(src))[0])


if __name__ == "__main__":
    sys.exit(main())
