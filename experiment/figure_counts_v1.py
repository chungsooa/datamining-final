"""One place for the counts that figures print, so the fact sheet can hold them.

A number drawn inside a figure, or named in `figure_notes_v1.md`, is a number
the report will copy. Four of them - the records in the three assay panels,
the distinct human genes over the five compounds, and the two halves of the
concentration-record count - existed only inside a figure script, so the
report's number check reported them as invented when they were real
(attempt_log.md row 98).

Recomputing them in `skill/build_report_facts.py` would be a second
implementation of the same filter, and this project has been bitten three
times by one value written in two places. So the script that draws the number
writes it here, and the fact sheet reads this file.

Each figure owns its rows and replaces them when it runs, the same way
`write_note` replaces a figure's block in `figure_notes_v1.md`.
"""

import csv
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "data", "figure_counts_v1.csv")
FIELDS = ["figure", "key", "value", "source_file", "note"]


def write_counts(figure, rows):
    """Replace this figure's rows. `rows` is (key, value, source_file, note)."""
    kept = []
    if os.path.exists(OUT):
        with io.open(OUT, encoding="utf-8-sig", newline="") as f:
            kept = [r for r in csv.DictReader(f) if r["figure"] != figure]
    kept.extend({"figure": figure, "key": k, "value": str(v),
                 "source_file": s, "note": n} for k, v, s, n in rows)
    kept.sort(key=lambda r: (r["figure"], r["key"]))
    with io.open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(kept)
    print(f"  figure counts written to data/figure_counts_v1.csv "
          f"({len(rows)} for {figure})")
