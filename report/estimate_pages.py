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
     ["fig_01_db_coverage.png", "fig_14_y_confound_v1.png"], 1),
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

TABLE_ROWS = {1: 10, 2: 12}        # rows a table of that index tends to have
N_REFERENCES = 18

FILLER = ("The measured records support this step and the counter-evidence "
          "beside it is reported in the same paragraph rather than deferred "
          "to the limitations section. ")


def words(n):
    out, c = [], 0
    while c < n:
        out.append(FILLER)
        c += len(FILLER.split())
    return " ".join(out)


def table(n_rows, n_cols=4, lead="column"):
    head = "| " + " | ".join(f"{lead} {i+1}" for i in range(n_cols)) + " |"
    rule = "|" + "---|" * n_cols
    body = ["| " + " | ".join("a value" for _ in range(n_cols)) + " |"
            for _ in range(n_rows)]
    return "\n".join([head, rule] + body)


def main():
    out = ["% Evidence integration across public databases",
           "% Generated stand-in for layout measurement", ""]
    fig_n = 0
    for head, key, figs, n_tables in SECTIONS:
        out.append(f"## {head}" if head != "Abstract" else "## Abstract")
        out.append("")
        if key:
            lo, hi = br.BUDGET[key]
            # --cap measures the worst case: every section at its cap. The
            # caps were raised on 2026-12-20 and a cap that does not fit the
            # page limit is not a cap (attempt_log.md row 82).
            out.append(words(hi if "--cap" in sys.argv else lo))
            out.append("")
        for f in figs:
            fig_n += 1
            out.append(f"![Figure {fig_n}. One sentence saying what this "
                       f"figure shows, and a second saying what it cannot be "
                       f"used to say.](experiment/{f})")
            out.append("")
            out.append("One sentence of interpretation under the figure, and "
                       "a second naming the limit it carries.")
            out.append("")
        for i in range(n_tables):
            out.append(table(TABLE_ROWS.get(i + 1, 10)))
            out.append("")
        if head.startswith("9."):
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
    rc = br.convert(src=src, stem="report_layout_sample")
    os.remove(src)
    # the stand-in is a measuring stick, not a deliverable: nothing of it is
    # left in the repository for a reader to mistake for the report
    for ext in (".docx", ".pdf"):
        q = os.path.join(HERE, "report_layout_sample" + ext)
        if os.path.exists(q):
            os.remove(q)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
