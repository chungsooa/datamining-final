"""What each PubChem assay actually asked, drawn per compound.

The combination argument turns on this split. A record marked Active means
"inhibited the enzyme" on an inhibition assay and "changed how much enzyme the
cell made" on a gene-expression assay. Adding the two gives a number that
means nothing, and reading one as the other is the mistake recorded as row 21
of attempt_log.md. This figure is that correction made visible.

Inactive and Inconclusive are drawn, not dropped. An Inactive record on an
inhibition screen is a result: the compound was tested and did not inhibit.

Input (../data): pubchem_assay_roles_v1.csv
Output (cwd): fig_12_assay_roles_v1.png
Notes (cwd): figure_notes_v1.md
"""

import csv
import io
import os
import sys
from collections import Counter, defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
# -I (isolated mode) drops the script's own folder from sys.path, and
# verify_reproduction.py runs every build step that way, so the sibling
# import has to say where it is (attempt_log.md row 98).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figure_counts_v1 import write_counts

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = "fig_12_assay_roles_v1.png"
RETRIEVED = "2026-12-17"

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b8b4b0"

PANELS = [("enzyme_or_receptor_inhibition",
           "Inhibition assays", "Active = the compound inhibited the enzyme"),
          ("enzyme_induction_gene_expression",
           "Gene-expression assays",
           "Active = the cell made more or less enzyme"),
          ("receptor_agonism",
           "Receptor assays", "Active = the compound activated the receptor")]
OUTCOMES = [("Active", SERIES[0]), ("Inactive", SERIES[1]),
            ("Inconclusive", GREY)]
COMPOUNDS = ["bifenthrin", "deltamethrin", "permethrin",
             "piperonyl butoxide", "prallethrin"]


def write_note(name, lines):
    path = os.path.join(HERE, "figure_notes_v1.md")
    order, blocks = [], {}
    if os.path.exists(path):
        cur = None
        for line in io.open(path, encoding="utf-8"):
            if line.startswith("## "):
                cur = line[3:].strip()
                if cur not in blocks:
                    order.append(cur)
                blocks[cur] = []
            elif cur is not None:
                blocks[cur].append(line)
    if name not in blocks:
        order.append(name)
    blocks[name] = [l + "\n" for l in lines]
    with io.open(path, "w", encoding="utf-8") as f:
        f.write("# Figure notes v1\n\n")
        f.write("One entry per figure: what comparison it shows, and what it "
                "cannot be used to say.\n")
        for k in order:
            f.write(f"\n## {k}\n\n")
            f.write("".join(blocks[k]).strip() + "\n")


def main():
    if os.path.exists(OUT) and "--overwrite" not in sys.argv:
        print(f"STOP: {OUT} already exists; refusing to overwrite.")
        return 1
    with open(os.path.join(DATA, "pubchem_assay_roles_v1.csv"),
              encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"validation\n  records read                 {len(rows)}")
    by_endpoint = Counter(r["assay_endpoint"] for r in rows)
    drawn = sum(by_endpoint[e] for e, _, _ in PANELS)
    print(f"  endpoints in the file        {len(by_endpoint)}")
    print(f"  records in the three panels  {drawn}")
    print(f"  records in smaller classes   {len(rows) - drawn}")
    write_counts("fig_12_assay_roles_v1.png", [
        ("n_assay_records_in_the_three_drawn_panels", drawn,
         "data/pubchem_assay_roles_v1.csv",
         "the three endpoint classes this figure draws"),
        ("n_assay_records_outside_the_three_panels", len(rows) - drawn,
         "data/pubchem_assay_roles_v1.csv",
         "six smaller classes and one record that could not be classified"),
    ])

    counts = defaultdict(Counter)
    for r in rows:
        counts[(r["assay_endpoint"], r["compound_name"])][
            r["activity_outcome"]] += 1

    fig, axes = plt.subplots(1, 3, figsize=(11.0, 4.0), sharey=True)
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(wspace=0.10)

    height = 0.26
    for ax, (endpoint, title, meaning) in zip(axes, PANELS):
        ax.set_facecolor(SURFACE)
        for k, (outcome, colour) in enumerate(OUTCOMES):
            ys, vs = [], []
            for i, c in enumerate(COMPOUNDS):
                ys.append(i + (k - 1) * height)
                vs.append(counts[(endpoint, c)][outcome])
            ax.barh(ys, vs, height=height * 0.92, color=colour,
                    edgecolor=SURFACE, linewidth=1.2, zorder=3,
                    label=outcome if ax is axes[0] else None)
            for y, v in zip(ys, vs):
                if v:
                    ax.text(v + 0.5, y, str(v), va="center", fontsize=6.4,
                            color=TEXT_SECONDARY)
        # a compound with no record in this class is marked, not left blank:
        # a gap in a chart reads as zero and this one means "not tested here"
        for i, c in enumerate(COMPOUNDS):
            if sum(counts[(endpoint, c)].values()) == 0:
                ax.text(0.4, i, "no record in this class", va="center",
                        fontsize=6.6, style="italic", color=TEXT_SECONDARY)
        ax.set_title(f"{title}\n{meaning}", loc="left", pad=10, fontsize=8.2,
                     color=TEXT_PRIMARY)
        ax.set_xlabel(f"records ({by_endpoint[endpoint]} in this class)",
                      fontsize=7.6, color=TEXT_SECONDARY)
        ax.set_yticks(range(len(COMPOUNDS)))
        ax.set_yticklabels([c.replace("piperonyl butoxide", "piperonyl\nbutoxide")
                            for c in COMPOUNDS], fontsize=7.6)
        ax.set_ylim(len(COMPOUNDS) - 0.5, -0.5)
        ax.tick_params(length=0, labelsize=7.6)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.grid(axis="x", color="#eeecea", zorder=0)

    axes[0].legend(loc="upper left", bbox_to_anchor=(0.0, -0.30), ncol=3,
                   frameon=False, fontsize=7.4, handlelength=1.2,
                   handletextpad=0.5, columnspacing=1.6)

    fig.suptitle("The same word, three different claims: what each assay asked",
                 x=0.012, y=1.05, ha="left", fontsize=11.5,
                 fontweight="bold", color=TEXT_PRIMARY)

    note = (f"The same word Active means a different claim in each panel, so the "
            f"counts may not be added across them: inhibiting an enzyme and "
            f"raising how much of it a cell makes point in opposite directions. "
            f"All {len(rows)} PubChem BioAssay records for the five compounds, "
            f"sorted by what the assay measured. Full reading note in "
            f"figure_notes_v1.md. Source: PubChem BioAssay, classified by "
            f"experiment/classify_assay_roles_v1.py. Retrieved {RETRIEVED}.")
    fig.text(0.012, -0.24, note, ha="left", va="top", fontsize=6.7,
             color=TEXT_SECONDARY, wrap=True)

    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"wrote {OUT}")

    write_note(OUT, [
        f"- {len(rows)} records, {len(by_endpoint)} endpoint classes; "
        f"retrieved {RETRIEVED}",
        "- **Shows:** how many records each compound has in each kind of "
        "assay, and how those records came out, with Inactive and "
        "Inconclusive kept in view.",
        "- **Cannot show:** how strongly a compound acts. These are counts of "
        "records, not potencies; the concentrations are in report_facts.md.",
        "- **Is not:** addable across panels. Active means inhibited in the "
        "first panel and made more enzyme in the second, and the two point in "
        "opposite directions.",
        f"- **Reading it:** the three panels drawn here hold {drawn} of the records; the rest are spread over six smaller classes and one record that could not be classified, all listed in data/pubchem_assay_roles_v1.csv. Inactive and Inconclusive are drawn rather than dropped, because an Inactive record on an inhibition screen is a result: the compound was tested and did not inhibit, which is what a substrate is expected to do. Every target gene is pooled in each bar, so these counts are larger than the per-enzyme counts the argument uses - piperonyl butoxide has 29 inhibition records across all targets and 7 against CYP3A4 alone, and the per-enzyme table is in report_facts.md. These are reported records, not measurements made here.",
    ])
    return 0


if __name__ == "__main__":
    sys.exit(main())
