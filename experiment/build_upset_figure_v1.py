"""How the five compounds' human gene sets overlap, as an UpSet plot.

Every method in this report compares two compounds by the genes they share,
and every shared-gene count is an intersection of two of these five sets. The
counts were only ever in a table, so the shape of the overlap - which sets are
large, which intersections are empty, and how much of each set is private to
one compound - was never visible.

The plot is built from the same human Entrez node sets the three methods use:
the top bars are intersection sizes, the dot matrix below says which sets each
intersection belongs to, and the bars on the left are the sets' own sizes. An
intersection here is exclusive: a gene is counted in exactly one column, the
column of the exact combination of compounds that hold it.

Inputs (../data): chemical_node_sets_v1.csv, pair_shared_nodes_v1.csv
Output (cwd): fig_16_gene_set_overlap_v1.png
Notes (cwd): figure_notes_v1.md
"""

import csv
import io
import os
import sys
from itertools import combinations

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
OUT = "fig_16_gene_set_overlap_v1.png"
RETRIEVED = "2026-12-17"

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b8b4b0"
GRID = "#eeecea"

HUMAN = "Homo sapiens"
PROPOSED = ("permethrin", "piperonyl butoxide")
TOP = 14                     # intersections to draw, largest first


def read(name):
    with open(os.path.join(DATA, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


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


def short(name):
    return {"piperonyl butoxide": "piperonyl butoxide"}.get(name, name)


def main():
    if os.path.exists(OUT) and "--overwrite" not in sys.argv:
        print(f"STOP: {OUT} already exists; refusing to overwrite.")
        return 1

    rows = read("chemical_node_sets_v1.csv")
    sets = {}
    for r in rows:
        if r["node_type"] != "gene" or r["species"] != HUMAN:
            continue
        sets.setdefault(r["chemical"], set()).add(r["node_id"])

    names = sorted(sets, key=lambda c: -len(sets[c]))
    print("validation")
    for c in names:
        print(f"  {c:<20} {len(sets[c])} human genes")

    # Cross-check every pair against the file the three methods read, so the
    # figure and the methods cannot drift apart.
    pairs = {(r["chemical_a"], r["chemical_b"]): int(r["shared_genes"])
             for r in read("pair_shared_nodes_v1.csv")}
    bad = 0
    for a, b in combinations(sorted(sets), 2):
        here = len(sets[a] & sets[b])
        there = pairs.get((a, b), pairs.get((b, a)))
        if there is not None and there != here:
            print(f"  MISMATCH {a} + {b}: figure {here}, "
                  f"pair_shared_nodes {there}")
            bad += 1
    print(f"  pairwise intersections checked against pair_shared_nodes: "
          f"{len(pairs)}, mismatches {bad}")
    if bad:
        print("STOP: the figure and pair_shared_nodes_v1.csv disagree.")
        return 1

    # Exclusive intersections: each gene belongs to exactly one combination.
    members = {}
    for c in names:
        for g in sets[c]:
            members.setdefault(g, set()).add(c)
    combos = {}
    for g, holders in members.items():
        combos.setdefault(frozenset(holders), []).append(g)

    order = sorted(combos, key=lambda k: (-len(combos[k]), len(k),
                                          sorted(k)))
    drawn = order[:TOP]
    print(f"  distinct combinations present    {len(order)}")
    print(f"  combinations drawn               {len(drawn)}")
    genes_total = len(members)
    write_counts("fig_16_gene_set_overlap_v1.png", [
        ("n_distinct_human_genes_over_the_five_compounds", genes_total,
         "data/ctd_chemical_first_v4.csv",
         "the union of the five compounds' human CTD gene sets, joined on "
         "Entrez GeneID - what this figure's set sizes add up to"),
        ("n_gene_set_combinations_present", len(order),
         "data/ctd_chemical_first_v4.csv",
         "distinct exclusive combinations of compounds that hold at least "
         "one gene"),
    ])
    print(f"  distinct human genes over all 5  {genes_total}")
    for k in drawn:
        print(f"    {len(combos[k]):>4}  {' + '.join(sorted(k))}")
    empty = [f"{a} + {b}" for a, b in combinations(sorted(sets), 2)
             if not (sets[a] & sets[b])]
    print(f"  pairs with no shared human gene  {len(empty)}"
          + (": " + "; ".join(empty) if empty else ""))

    prop = frozenset(PROPOSED)
    prop_shared = len(sets[PROPOSED[0]] & sets[PROPOSED[1]])
    print(f"  proposed pair, genes in common   {prop_shared}")

    # ---------------------------------------------------------------- layout
    fig = plt.figure(figsize=(9.6, 5.9))
    fig.patch.set_facecolor(SURFACE)
    gs = fig.add_gridspec(
        2, 2, width_ratios=[1.0, 3.2], height_ratios=[1.45, 1.0],
        wspace=0.30, hspace=0.07)
    ax_bar = fig.add_subplot(gs[0, 1])
    ax_dot = fig.add_subplot(gs[1, 1], sharex=ax_bar)
    ax_set = fig.add_subplot(gs[1, 0], sharey=ax_dot)
    fig.add_subplot(gs[0, 0]).axis("off")

    x = range(len(drawn))
    heights = [len(combos[k]) for k in drawn]
    # Every column that holds a gene of the proposed pair is highlighted, not
    # only the column that is exactly the pair: the pair's 2 shared genes sit
    # in 2 different columns, and a reader comparing the figure with Table 2
    # would otherwise read 1 against 2 as a contradiction.
    holds_pair = [k for k in drawn if prop <= k]
    colours = [SERIES[1] if prop <= k else SERIES[0] for k in drawn]
    for xi, h, col in zip(x, heights, colours):
        ax_bar.bar(xi, h, width=0.62, color=col, zorder=3)
        ax_bar.text(xi, h + max(heights) * 0.025, str(h), ha="center",
                    va="bottom", fontsize=7.0,
                    color=TEXT_PRIMARY if col == SERIES[1]
                    else TEXT_SECONDARY)
    ax_bar.set_ylim(0, max(heights) * 1.26)
    if holds_pair:
        xs = [i for i, k in enumerate(drawn) if prop <= k]
        n_pair = sum(len(combos[k]) for k in holds_pair)
        ax_bar.annotate(
            f"permethrin + piperonyl butoxide: {n_pair} genes, split across "
            f"{len(holds_pair)} bars",
            xy=(sum(xs) / len(xs), max(heights) * 0.21),
            xytext=(len(drawn) * 0.46, max(heights) * 0.34),
            fontsize=7.2, color=SERIES[1], ha="left", va="bottom",
            arrowprops=dict(arrowstyle="-", color=SERIES[1], linewidth=1.0,
                            shrinkA=2, shrinkB=2))
    ax_bar.set_ylabel("genes in this combination\nand no other", fontsize=7.6,
                      color=TEXT_SECONDARY)
    ax_bar.tick_params(length=0, labelsize=7.2, labelbottom=False)
    ax_bar.grid(axis="y", color=GRID, zorder=0)
    for sp in ax_bar.spines.values():
        sp.set_visible(False)

    rows_y = {c: i for i, c in enumerate(names)}
    for i, c in enumerate(names):
        if i % 2 == 0:
            ax_dot.axhspan(i - 0.5, i + 0.5, color="#f7f6f5", zorder=0)
    for xi, k in zip(x, drawn):
        ys = sorted(rows_y[c] for c in k)
        col = SERIES[1] if prop <= k else SERIES[0]
        if len(ys) > 1:
            ax_dot.plot([xi, xi], [min(ys), max(ys)], color=col,
                        linewidth=1.8, zorder=2)
        for c in names:
            ax_dot.plot(xi, rows_y[c], "o", markersize=7.4,
                        color=col if c in k else "#dedbd8",
                        markeredgecolor=SURFACE, markeredgewidth=1.0,
                        zorder=3)
    ax_dot.set_ylim(len(names) - 0.5, -0.5)
    ax_dot.set_yticks(range(len(names)))
    ax_dot.set_yticklabels([short(c) for c in names], fontsize=7.6)
    ax_dot.tick_params(axis="y", pad=4)
    ax_dot.set_xticks(list(x))
    ax_dot.set_xticklabels([])
    ax_dot.tick_params(length=0, labelsize=7.6)
    for sp in ax_dot.spines.values():
        sp.set_visible(False)

    widest = max(len(sets[n]) for n in names)
    for i, c in enumerate(names):
        ax_set.barh(i, len(sets[c]), height=0.55, color=GREY, zorder=3)
        # The values sit in one column at the far left, not at the end of each
        # bar: a short bar ends beside the compound names and the number
        # landed on top of them.
        ax_set.text(widest * 1.12, i, str(len(sets[c])), va="center",
                    ha="left", fontsize=7.0, color=TEXT_SECONDARY)
    ax_set.set_xlim(widest * 1.18, 0)
    ax_set.set_xlabel("genes in the set", fontsize=7.6, color=TEXT_SECONDARY)
    ax_set.tick_params(length=0, labelsize=7.2, labelleft=False)
    ax_set.grid(axis="x", color=GRID, zorder=0)
    for sp in ax_set.spines.values():
        sp.set_visible(False)

    handles = [
        plt.Line2D([], [], marker="s", color=SERIES[0], linestyle="none",
                   markersize=7, label="combination of compounds"),
        plt.Line2D([], [], marker="s", color=SERIES[1], linestyle="none",
                   markersize=7,
                   label="holds a gene of the proposed pair"),
        plt.Line2D([], [], marker="s", color=GREY, linestyle="none",
                   markersize=7, label="size of one compound's own set"),
    ]
    ax_dot.legend(handles=handles, loc="upper left",
                  bbox_to_anchor=(0.0, -0.06), ncol=3, frameon=False,
                  fontsize=7.2, handletextpad=0.4, columnspacing=1.6)

    fig.suptitle("The gene sets barely overlap, and the sets themselves are "
                 "very different sizes", x=0.012, y=0.985, ha="left",
                 fontsize=11.5, fontweight="bold", color=TEXT_PRIMARY)

    note = (
        f"The sets overlap very little, and set size follows how much CTD holds "
        f"on each compound, so an intersection size is not the strength of a "
        f"relationship. Top bars: how many genes belong to exactly that "
        f"combination of compounds and to no other, largest {len(drawn)} of "
        f"{len(order)} present. Dot matrix: which compounds each combination is "
        f"made of. Left bars: each compound own set. Full reading note in "
        f"figure_notes_v1.md. Source: CTD chemical-gene interactions, human "
        f"records only. Retrieved {RETRIEVED}.")
    fig.text(0.012, -0.045, note, ha="left", va="top", fontsize=6.7,
             color=TEXT_SECONDARY, wrap=True)

    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"wrote {OUT}")

    write_note(OUT, [
        f"- {len(order)} combinations present, largest {len(drawn)} drawn; "
        f"{genes_total} distinct human genes over the five compounds; "
        f"retrieved {RETRIEVED}",
        "- **Shows:** how the five compounds' human gene sets overlap, how "
        "much of each set is private to one compound, and which pairs share "
        "nothing at all.",
        "- **Cannot show:** that a larger intersection is a stronger "
        "relationship. Set size follows CTD's coverage of each compound, and "
        "the smallest set here has 6 genes against the largest 385.",
        "- **Is not:** a count of records. One shared gene can rest on a "
        "single publication; `shared_genes_resting_on_one_pmid` in "
        "pair_shared_nodes_v1.csv carries that, and this figure does not.",
        f"- **Reading it:** columns are exclusive, so the proposed pair own column holds the genes that only those two compounds have: that is why it reads {len(combos[prop])} here while Table 2 gives {prop_shared} shared genes for the same pair, the second of which permethrin and piperonyl butoxide also share with deltamethrin. A compound with few records cannot share many genes with anything, whatever is true of it. Two pairs share no human gene at all, which is a gap in the records and not evidence of independence. A gene is in a set because one curated record links it to the compound; the number of records behind each link is in Table 2 and is not shown here.",
    ])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
