"""Does the answer change when the method changes?

One figure, three methods, the same ten chemical pairs. A line that stays flat
means the two methods agree about where that pair sits; a line that crosses
others means the answer depends on the method.

The figure deliberately plots *position under each method*, not a ranking this
project endorses. Methods 1 and 2 draw their nodes from CTD alone, so their
order cannot be separated from CTD's coverage and `method_comparison_v1.csv`
leaves their rank column as NA. The instability this figure shows is the
evidence for that refusal, not a contradiction of it.

Input (../data): method_comparison_v1.csv
Output (cwd): fig_08_method_comparison_v1.png
Notes (cwd): figure_notes_v1.md
"""

import csv
import os
import sys
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = "fig_08_method_comparison_v1.png"

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b8b4b0"

METHODS = [("m1_shared_genes", "Method 1\nshared genes (count)"),
           ("m2_jaccard", "Method 2\nJaccard similarity"),
           ("m3_shared_pathways", "Method 3\nshared pathways (count)")]


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def main():
    if os.path.exists(OUT) and "--overwrite" not in sys.argv:
        print(f"STOP: {OUT} already exists; refusing to overwrite.")
        return 1
    path = os.path.join(DATA, "method_comparison_v1.csv")
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"validation\n  rows read from method_comparison_v1.csv  {len(rows)}")

    labels = [f"{r['chemical_a']} + {r['chemical_b']}" for r in rows]
    n = len(rows)

    # position under each method: 1 is the highest value. Ties share a position.
    positions, tie_flags = [], []
    for col, _ in METHODS:
        vals = [fnum(r[col]) for r in rows]
        order = sorted(range(n), key=lambda i: -(vals[i] if vals[i] is not None
                                                 else -1))
        pos = [0] * n
        tied = [False] * n
        i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
                j += 1
            for k in order[i:j + 1]:
                pos[k] = i + 1
                tied[k] = j > i
            i = j + 1
        positions.append(pos)
        tie_flags.append(tied)

    # colour the pairs that move most, grey the rest, so the eye follows the
    # instability rather than ten competing lines
    movement = [max(positions[m][i] for m in range(3))
                - min(positions[m][i] for m in range(3)) for i in range(n)]
    highlight = sorted(range(n), key=lambda i: -movement[i])[:5]
    colour = {i: SERIES[k % len(SERIES)] for k, i in enumerate(highlight)}

    # Tied pairs share a y position, so their edge labels would print on top
    # of one another. Spread them around the shared position instead of
    # letting one hide the others.
    def label_offsets(side):
        m = 0 if side == "left" else 2
        groups = {}
        for i in range(n):
            groups.setdefault(positions[m][i], []).append(i)
        off = {}
        for pos, members in groups.items():
            k = len(members)
            for rank, i in enumerate(sorted(members, key=lambda i: labels[i])):
                off[i] = (rank - (k - 1) / 2) * 0.34 if k > 1 else 0.0
        return off

    off_l, off_r = label_offsets("left"), label_offsets("right")

    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)
    x = [0, 1, 2]
    for i in range(n):
        y = [positions[m][i] for m in range(3)]
        c = colour.get(i, GREY)
        lw = 2.0 if i in colour else 1.2
        z = 3 if i in colour else 2
        ax.plot(x, y, color=c, linewidth=lw, zorder=z,
                marker="o", markersize=5.5, markeredgecolor=SURFACE,
                markeredgewidth=1.6)
        ax.text(-0.06, y[0] + off_l[i], labels[i], ha="right", va="center",
                fontsize=7,
                color=TEXT_PRIMARY if i in colour else TEXT_SECONDARY)
        ax.text(2.06, y[2] + off_r[i], labels[i], ha="left", va="center",
                fontsize=7,
                color=TEXT_PRIMARY if i in colour else TEXT_SECONDARY)
        # a tie is a fact about the data, so it is marked rather than hidden
        for m in range(3):
            if tie_flags[m][i]:
                ax.text(x[m], y[m] - 0.30, "tie", ha="center", va="center",
                        fontsize=5.6, color=TEXT_SECONDARY)

    ax.set_xticks(x)
    ax.set_xticklabels([lbl for _, lbl in METHODS], fontsize=8)
    ax.set_xlim(-1.15, 3.15)
    ax.set_ylim(n + 1.1, -0.1)
    ax.set_ylabel("position under each method (1 = highest value)")
    ax.set_yticks(range(1, n + 1))
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.grid(axis="y", color="#eeecea", zorder=0)
    ax.set_title("The same question, three methods: does the answer hold?",
                 loc="left", pad=12, fontsize=11, fontweight="bold",
                 color=TEXT_PRIMARY)

    note = ("Position, not an endorsed ranking. Methods 1 and 2 draw their nodes from CTD "
            "alone, so method_comparison_v1.csv leaves their rank column NA; the crossing "
            "lines here are why. Human (Homo sapiens) CTD records only, joined on Entrez "
            "gene id. Sources: CTD chemical-gene records, KEGG pathways, Reactome "
            f"over-representation (FDR < 0.05). Retrieved {date.today().isoformat()}.")
    fig.text(0.02, -0.02, note, ha="left", va="top", fontsize=6.8,
             color=TEXT_SECONDARY, wrap=True)
    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"  pairs plotted                            {n}")
    print(f"  largest change in position across methods {max(movement)}")
    print(f"wrote {OUT}")

    with open("figure_notes_v1.md", "a", encoding="utf-8") as f:
        f.write(f"\n## {OUT}\n\n")
        f.write(f"- generated {date.today().isoformat()}; {n} pairs plotted\n")
        f.write("- **Shows:** whether the ten chemical pairs keep the same "
                "position when the question is answered by shared gene count, "
                "by Jaccard similarity and by shared pathway count.\n")
        f.write("- **Cannot show:** which method is right, or that any pair "
                "interacts. Position is relative to the other nine pairs and "
                "carries no effect size. The largest change in position across "
                f"methods is {max(movement)} places, which means the answer is "
                "method-dependent and must not be reported as a single "
                "ranking.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
