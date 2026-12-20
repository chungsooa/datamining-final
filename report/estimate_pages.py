"""How many pages the report will run to, measured rather than guessed.

The report itself is written by Solar Pro4 and is not in the repository yet,
so this script builds a stand-in with the same shape: the ten fixed headings
from SKILL.md section 6, filler prose at the TARGET word count of each
section, the seven tables, and all fifteen figures at the caption numbers
SKILL.md section 3.1 fixes. It converts that with the same pandoc and
LibreOffice path as `build_report.py` and reports the page count.

The number is an estimate of the layout, not of the writing: filler words are
the same length on the page as real ones, and the figures and tables are the
real ones. If the stand-in fits, a report at the same budget fits.

Usage:
    python3 report/estimate_pages.py
"""

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import build_report as br          # noqa: E402  (same width and page rules)

# heading -> (budget key, figures that go in it, tables that go in it)
SECTIONS = [
    ("Abstract", "abstract", [], 0),
    ("1. Summary", "summary", [], 0),
    ("2. Databases and what was extracted", "databases",
     ["fig_01_db_coverage.png", "fig_14_y_confound_v1.png"], 2),
    ("3. How the data were linked", "link",
     ["fig_05_integration_map.png", "fig_06_literature_support.png"], 0),
    ("4. Mechanism and measurements", "mechanism",
     ["fig_15_pxr_cyp_measurements_v1.png", "fig_04_mechanism_chain.png",
      "fig_12_assay_roles_v1.png", "fig_10_docking_two_enzymes_v1.png",
      "fig_11_docking_score_vs_size_v1.png"], 1),
    ("5. The proposed combination and its limits", "combination",
     ["fig_16_gene_set_overlap_v1.png", "fig_08_method_comparison_v1.png",
      "fig_09_ctd_sensitivity_v1.png"], 1),
    ("6. Psychiatric association", "psychiatric",
     ["fig_02_psychiatric_landscape.png"], 1),
    ("7. Interindividual variation", "variation",
     ["fig_03_variability.png", "fig_13_cpic_populations_v1.png"], 1),
    ("8. Attempts and corrections", "attempt", [], 1),
    ("9. Limitations", "limitation", [], 1),
    ("10. References", None, [], 0),
]

# The shape of each table as (rows, columns, characters per row), measured
# off the one report that has been written and has passed the checks,
# experiment/crosscheck/report_claude_v1.md, in the order the tables appear.
# The stand-in used to put ten four-column rows of "a value" in every table,
# which is about a third of the text a real row carries, and it was reporting
# 17 pages for a report that converts to 26 (attempt_log.md row 102). A table
# whose cells wrap over three lines costs three times a table whose cells do
# not, and the tables are 8 of this report's pages.
# The last entry is Table 7. It was 36 rows in the written report and is 12
# now: the table keeps the caveats whose discovery changed an answer and the
# rest are named in a sentence (attempt_log.md row 103).
TABLES = [(18, 5, 151), (16, 5, 58), (10, 7, 115), (10, 3, 228),
          (6, 3, 68), (11, 4, 32), (9, 3, 241), (12, 3, 148)]
# One sentence of reading under each figure, measured off the written report.
UNDER_FIGURE_WORDS = 25
N_REFERENCES = 18
CROSSCHECK = os.path.join(ROOT, "experiment", "crosscheck",
                          "report_claude_v1.md")

FILLER = ("The measured records support this step and the counter-evidence "
          "beside it is reported in the same paragraph rather than deferred "
          "to the limitations section. ")


def words(n):
    out, c = [], 0
    while c < n:
        out.append(FILLER)
        c += len(FILLER.split())
    return " ".join(out)


def table(shape, lead="column"):
    """A table of that measured shape, cells padded to the measured width."""
    n_rows, n_cols, chars = shape
    per = max(7, chars // n_cols)
    cell = (FILLER * 4)[:per].strip()
    head = "| " + " | ".join(f"{lead} {i+1}" for i in range(n_cols)) + " |"
    rule = "|" + "---|" * n_cols
    body = ["| " + " | ".join(cell for _ in range(n_cols)) + " |"
            for _ in range(n_rows)]
    return "\n".join([head, rule] + body)


def current_caveat_rule(text):
    """The report with Table 7 cut to the caveats the fact sheet allows.

    The numbers come out of the sentence report_facts.md prints under the
    caveat list, so this follows the rule rather than keeping a second copy
    of which caveats are in the table (attempt_log.md row 103).
    """
    facts = os.path.join(ROOT, "skill", "report_facts.md")
    if not os.path.exists(facts):
        return text
    with open(facts, encoding="utf-8") as fh:
        m = re.search(r"\*\*Table 7 carries the \d+ caveats numbered "
                      r"([\d,\s]+(?:and\s*\d+))", fh.read())
    if not m:
        return text
    keep = {int(n) for n in re.findall(r"\d+", m.group(1))}
    out = []
    for line in text.splitlines():
        row = re.match(r"^\|\s*C(\d+)\s*\|", line)
        if row and int(row.group(1)) not in keep:
            continue
        out.append(line)
    return "\n".join(out)


def main():
    out = ["% Evidence integration across public databases",
           "% Generated stand-in for layout measurement", ""]
    fig_n = 0
    next_table = [0]
    for head, key, figs, n_tables in SECTIONS:
        out.append(f"## {head}" if head != "Abstract" else "## Abstract")
        out.append("")
        if key:
            lo, hi = br.BUDGET[key]
            # --cap measures the worst case: every section at its cap. The
            # caps were raised on 2026-12-20 and a cap that does not fit the
            # page limit is not a cap (attempt_log.md row 82).
            # The sentence under each figure is prose inside the section's
            # budget, so the filler is the budget minus what those sentences
            # take. Writing both in full made the stand-in carry about 380
            # words no report is allowed.
            budget = hi if "--cap" in sys.argv else lo
            out.append(words(max(40, budget - UNDER_FIGURE_WORDS * len(figs))))
            out.append("")
        for f in figs:
            fig_n += 1
            # The caption is written at its cap, not at a comfortable
            # length: a stand-in measures the shape being asked for, and a
            # caption is allowed br.CAPTION_WORDS words (attempt_log.md
            # row 107).
            filler = " ".join(words(br.CAPTION_WORDS).split()[:br.CAPTION_WORDS
                                                              - 2])
            out.append(f"![Figure {fig_n}. {filler}. It cannot be used to "
                       f"say.](experiment/{f})")
            out.append("")
            out.append(" ".join(FILLER.split()[:UNDER_FIGURE_WORDS]))
            out.append("")
        for _ in range(n_tables):
            out.append(table(TABLES[next_table[0]] if next_table[0]
                             < len(TABLES) else TABLES[-1]))
            next_table[0] += 1
            out.append("")
        if head.startswith("10."):
            for i in range(N_REFERENCES):
                out.append(f"{i+1}. Author A, Author B. A title of about "
                           f"twelve words that runs to a second line. "
                           f"Journal Name. 2019. PMID 00000000.")
            out.append("")

    src = os.path.join(HERE, "report_layout_sample.md")
    with open(src, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    n_words = sum(len(l.split()) for l in out if not l.startswith(("|", "!")))
    print(f"stand-in written: {os.path.relpath(src, ROOT)}")
    print(f"  prose words   {n_words}")
    print(f"  figures       {fig_n}")
    est, parts = br.estimated_pages("\n".join(out))
    print(f"  estimated     {est} pages before converting "
          f"(prose {parts['prose']:.1f} + figures {parts['figures']:.1f} + "
          f"tables {parts['tables']:.1f}); the conversion below is the "
          f"measurement, and this line is what `build_report.py --check` "
          f"prints when nobody converts anything")
    rc = br.convert(src=src, stem="report_layout_sample")
    os.remove(src)
    # the stand-in is a measuring stick, not a deliverable: nothing of it is
    # left in the repository for a reader to mistake for the report
    for ext in (".docx", ".pdf"):
        q = os.path.join(HERE, "report_layout_sample" + ext)
        if os.path.exists(q):
            os.remove(q)

    # The estimate is fitted to the project owner's own conversion of the
    # written report, which runs a page or two longer than this container's,
    # so the estimate printed above a conversion done here will read high.
    # That is the intended direction: the machine a grader converts on has
    # the real fonts (attempt_log.md row 106).
    #
    # A stand-in is filler at the right word count; a written report also
    # carries three-sentence captions, a sentence under every figure and
    # reference lines of real length. The cross-model report is the only
    # report that exists and has passed the checks, so it is measured too,
    # and it is the number to trust: the stand-in read 17 pages while that
    # report converted to 26 (attempt_log.md row 102).
    if os.path.exists(CROSSCHECK):
        print()
        print(f"the written cross-model report, measured the same way "
              f"({os.path.relpath(CROSSCHECK, ROOT)}), with its section 9 "
              f"brought to the rule that holds now. It was generated on "
              f"2026-12-20, when Table 7 took every caveat, and it is kept "
              f"exactly as generated; the rows the current rule drops are "
              f"left out here so that what is measured is the shape being "
              f"asked for:")
        src2 = os.path.join(HERE, "report_crosscheck_sample.md")
        with open(src2, "w", encoding="utf-8") as fh:
            fh.write(current_caveat_rule(
                open(CROSSCHECK, encoding="utf-8").read()))
        est2, parts2 = br.estimated_pages(
            current_caveat_rule(open(CROSSCHECK, encoding="utf-8").read()))
        print(f"  estimated     {est2} pages before converting "
              f"(prose {parts2['prose']:.1f} + figures "
              f"{parts2['figures']:.1f} + tables {parts2['tables']:.1f})")
        rc2 = br.convert(src=src2, stem="report_crosscheck_sample")
        os.remove(src2)
        for ext in (".docx", ".pdf"):
            q = os.path.join(HERE, "report_crosscheck_sample" + ext)
            if os.path.exists(q):
                os.remove(q)
        rc = rc or rc2
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
