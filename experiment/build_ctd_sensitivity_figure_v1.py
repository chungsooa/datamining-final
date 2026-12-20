"""What the pair comparison looks like with CTD and without it.

Three panels, one per method, the same ten pairs in each. The left point of a
line is the pair's position when the chemical-to-gene link comes from CTD, the
right point its position when that link comes from PubChem BioAssay instead.

A flat line would mean the pair's standing does not depend on CTD. Nothing in
this figure is flat, and on the right every line has arrived at a position it
shares with others, which is the finding: the ordering is a property of a
database's coverage, not of the chemistry.

Input (../data): ctd_sensitivity_v1.csv
Output (cwd): fig_09_ctd_sensitivity_v1.png
Notes (cwd): figure_notes_v1.md
"""

import csv
import io
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = "fig_09_ctd_sensitivity_v1.png"

# Fixed, not date.today(): a figure carrying today's date changes its bytes
# every day and verify_reproduction.py would read that as a silent change.
RETRIEVED = "2026-12-17"

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b8b4b0"

PROPOSED = {"permethrin", "piperonyl butoxide"}
METHODS = [("m1", "Method 1\nshared genes (count)"),
           ("m2", "Method 2\nJaccard similarity"),
           ("m3", "Method 3\nshared pathways (count)")]


def write_note(name, lines):
    """Replace this figure's block in figure_notes_v1.md rather than append."""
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
    with open(os.path.join(DATA, "ctd_sensitivity_v1.csv"),
              encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    n = len(rows)
    print(f"validation\n  rows read from ctd_sensitivity_v1.csv   {n}")

    labels = [f"{r['compound_a']} + {r['compound_b']}" for r in rows]
    short = [lab.replace("piperonyl butoxide", "PBO") for lab in labels]
    proposed = [i for i, r in enumerate(rows)
                if {r["compound_a"], r["compound_b"]} == PROPOSED]
    print(f"  proposed pair found at row index         {proposed}")

    fig, axes = plt.subplots(1, 3, figsize=(10.4, 5.0), sharey=True)
    fig.patch.set_facecolor(SURFACE)

    for ax, (m, title) in zip(axes, METHODS):
        ax.set_facecolor(SURFACE)
        left = [int(r[f"position_with_ctd_{m}"]) for r in rows]
        right = [int(r[f"position_without_ctd_{m}"]) for r in rows]

        # Pairs that land on the same position would print on top of one
        # another, so members of a tie are spread around it. The spread is a
        # drawing device: the position is the same number for all of them.
        def offsets(vals):
            groups = {}
            for i, v in enumerate(vals):
                groups.setdefault(v, []).append(i)
            off = {}
            for v, members in groups.items():
                k = len(members)
                for rank, i in enumerate(sorted(members,
                                                key=lambda i: labels[i])):
                    off[i] = (rank - (k - 1) / 2) * 0.30 if k > 1 else 0.0
            return off, {v: len(ms) for v, ms in groups.items()}

        off_l, _ = offsets(left)
        off_r, sizes_r = offsets(right)

        for i in range(n):
            is_prop = i in proposed
            c = SERIES[0] if is_prop else GREY
            ax.plot([0, 1], [left[i] + off_l[i], right[i] + off_r[i]],
                    color=c, linewidth=2.2 if is_prop else 1.1,
                    zorder=4 if is_prop else 2, marker="o",
                    markersize=6.0 if is_prop else 4.6,
                    markeredgecolor=SURFACE, markeredgewidth=1.5)

        # label the shared positions on the right, where the lines pile up
        for v, k in sorted(sizes_r.items()):
            if k > 1:
                ax.text(1.12, v, f"{k} pairs tied", ha="left", va="center",
                        fontsize=6.6, color=TEXT_SECONDARY)

        ax.set_title(title, loc="left", pad=10, fontsize=9,
                     color=TEXT_PRIMARY)
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["with CTD", "without CTD"], fontsize=8)
        ax.set_xlim(-0.25, 1.75)
        ax.set_ylim(n + 0.9, 0.1)
        ax.set_yticks(range(1, n + 1))
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.grid(axis="y", color="#eeecea", zorder=0)

    axes[0].set_ylabel("position (1 = highest value of that method)")

    # one line of identity for the highlighted pair, so colour is not the only
    # thing carrying it
    axes[0].text(-0.02, 0.5 + int(rows[proposed[0]]["position_with_ctd_m1"]),
                 short[proposed[0]], ha="left", va="center", fontsize=7.2,
                 color=SERIES[0], fontweight="bold")

    fig.suptitle("Remove CTD and the pair comparison does not hold",
                 x=0.012, y=1.02, ha="left", fontsize=11.5,
                 fontweight="bold", color=TEXT_PRIMARY)

    note = ("The ordering is a property of one database coverage, which is why "
            "no method here carries a rank: rebuild the chemical-to-gene link "
            "from PubChem BioAssay instead of CTD and the positions collapse "
            "into ties. Each line is one of the ten pairs; the highlighted line "
            "is the combination this report proposes, chosen on a mechanism and "
            "not on any of these orderings. Full reading note in "
            "figure_notes_v1.md. Human records only, genes joined on Entrez id. "
            "Sources: CTD chemical-gene records, PubChem BioAssay, KEGG, "
            f"Reactome (FDR < 0.05). Retrieved {RETRIEVED}.")
    fig.text(0.012, -0.02, note, ha="left", va="top", fontsize=6.8,
             color=TEXT_SECONDARY, wrap=True)

    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"  pairs plotted                            {n}")
    print(f"wrote {OUT}")

    write_note(OUT, [
        f"- {n} pairs plotted; retrieved {RETRIEVED}",
        "- **Shows:** whether a pair keeps its position when the "
        "chemical-to-gene link is taken from PubChem BioAssay instead of CTD.",
        "- **Cannot show:** which of the two node sets is the better "
        "description of the chemistry. They differ in size and in what they "
        "were built to measure, so the figure measures dependence on one "
        "database and nothing else.",
        "- **Is not:** a re-ranking. Every position on the right is shared "
        "with other pairs, and a line that rises has not been promoted.",
        f"- **Reading it:** on the left the chemical reaches its genes through CTD; on the right through PubChem BioAssay, which screened the five compounds against ten ADME genes. The right-hand positions are shared: under method 3 all ten pairs hold the same three pathways, and under method 1 only two values occur, which track how many of the ten genes each compound was screened against rather than anything about the pair. A position on the right is therefore not a result about chemistry, and a line that rises is not a promotion. The two node sets differ in size and in purpose, so this is a test of whether the ordering depends on one database, not a second measurement of the same thing.",
    ])
    return 0


if __name__ == "__main__":
    sys.exit(main())
