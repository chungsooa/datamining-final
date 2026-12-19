"""Which enrichments are about depression and which are about sex.

Seven of the 24 differentially expressed genes are Y-linked, so they separate
men from women rather than cases from controls. Running the Reactome
over-representation twice, once with all 24 genes and once with the 17
non-Y genes, says which pathways were being carried by that confound.

Each pathway is drawn twice and the two points joined. A line that moves
left past the significance threshold was a sex signal. A line that stays, or
strengthens, was not.

Inputs (../data): reactome_enrichment_geo_24_all_v1.csv,
  reactome_enrichment_geo_17_nonY_v1.csv
Output (cwd): fig_14_y_confound_v1.png
Notes (cwd): figure_notes_v1.md
"""

import csv
import io
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = "fig_14_y_confound_v1.png"
RETRIEVED = "2026-12-17"

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b8b4b0"

TOP = 14                      # pathways to draw, by FDR in the 24-gene run
THRESHOLD = 0.05
FLOOR = 1.0                   # where a pathway the second run did not return
                              # is drawn, marked as such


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


def main():
    if os.path.exists(OUT) and "--overwrite" not in sys.argv:
        print(f"STOP: {OUT} already exists; refusing to overwrite.")
        return 1
    all24 = read("reactome_enrichment_geo_24_all_v1.csv")
    non_y = {r["pathway_stid"]: r
             for r in read("reactome_enrichment_geo_17_nonY_v1.csv")}

    sig24 = [r for r in all24 if r["significant_fdr_0_05"] == "yes"]
    sig17 = [r for r in non_y.values() if r["significant_fdr_0_05"] == "yes"]
    print(f"validation\n  pathways returned, 24 genes   {len(all24)}")
    print(f"  significant, 24 genes         {len(sig24)}")
    print(f"  pathways returned, 17 genes   {len(non_y)}")
    print(f"  significant, 17 genes         {len(sig17)}")

    sig24.sort(key=lambda r: float(r["fdr"]))
    rows = sig24[:TOP]
    survived = sum(1 for r in rows
                   if non_y.get(r["pathway_stid"], {}).get(
                       "significant_fdr_0_05") == "yes")
    print(f"  of the top {TOP} drawn, still significant without the Y genes: "
          f"{survived}")

    fig, ax = plt.subplots(figsize=(9.6, 5.6))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)

    ax.axvline(-math.log10(THRESHOLD), color=GREY, linewidth=1.2,
               linestyle=(0, (4, 3)), zorder=1)
    ax.text(-math.log10(THRESHOLD) + 0.06, -0.85, "FDR 0.05", fontsize=6.8,
            color=TEXT_SECONDARY, va="center")

    labels = []
    for i, r in enumerate(rows):
        name = r["pathway_name"]
        labels.append(name if len(name) <= 46 else name[:44] + "...")
        x_all = -math.log10(float(r["fdr"]))
        other = non_y.get(r["pathway_stid"])
        returned = other is not None
        x_non = (-math.log10(float(other["fdr"])) if returned else FLOOR)
        kept = returned and other["significant_fdr_0_05"] == "yes"
        colour = SERIES[2] if kept else SERIES[1]

        ax.plot([x_all, x_non], [i, i], color=colour, linewidth=1.8,
                alpha=0.55, zorder=2)
        ax.plot(x_all, i, "o", markersize=7.0, color=GREY,
                markeredgecolor=SURFACE, markeredgewidth=1.4, zorder=3)
        ax.plot(x_non, i, "o" if returned else "X", markersize=7.6,
                color=colour, markeredgecolor=SURFACE, markeredgewidth=1.4,
                zorder=4)
        if not returned:
            ax.text(x_non - 0.12, i, "not returned", ha="right", va="center",
                    fontsize=6.3, style="italic", color=TEXT_SECONDARY)
        genes = r["found_gene_symbols"].replace("; ", ", ")
        ax.text(max(x_all, x_non) + 0.16, i, genes, va="center",
                fontsize=6.3, color=TEXT_SECONDARY)

    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(labels, fontsize=7.4)
    ax.set_ylim(len(rows) - 0.4, -1.3)
    ax.set_xlabel("-log10(FDR) from Reactome over-representation; further "
                  "right is stronger", fontsize=7.8, color=TEXT_SECONDARY)
    ax.set_xlim(0, max(-math.log10(float(r["fdr"])) for r in rows) + 3.4)
    ax.tick_params(length=0, labelsize=7.4)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.grid(axis="x", color="#eeecea", zorder=0)

    handles = [
        plt.Line2D([], [], marker="o", color=GREY, linestyle="none",
                   markersize=7, markeredgecolor=SURFACE,
                   label="all 24 genes"),
        plt.Line2D([], [], marker="o", color=SERIES[2], linestyle="none",
                   markersize=7, markeredgecolor=SURFACE,
                   label="17 non-Y genes, still significant"),
        plt.Line2D([], [], marker="o", color=SERIES[1], linestyle="none",
                   markersize=7, markeredgecolor=SURFACE,
                   label="17 non-Y genes, no longer significant"),
        plt.Line2D([], [], marker="X", color=SERIES[1], linestyle="none",
                   markersize=7, markeredgecolor=SURFACE,
                   label="not returned by the second run"),
    ]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.0, -0.13),
              ncol=2, frameon=False, fontsize=7.2, handletextpad=0.4,
              columnspacing=1.6)

    fig.suptitle("Take out the Y-linked genes and most of the enrichment goes "
                 "with them", x=0.012, y=1.0, ha="left", fontsize=11.5,
                 fontweight="bold", color=TEXT_PRIMARY)

    note = (f"The {TOP} strongest pathways from the run on all 24 differentially "
            f"expressed genes, each drawn again from the run on the 17 genes that are "
            f"not Y-linked. Across the whole result the count falls from "
            f"{len(sig24)} significant pathways to {len(sig17)}. The split is clean: "
            f"the pathways that survive are carried by EGR3, FOSB, FOSL1 and ID1, the "
            f"immediate-early genes, and they get stronger without the Y genes; the "
            f"ones that collapse are translation and ribosome pathways carried by "
            f"EIF1AY and RPS4Y1, which are on the Y chromosome and so separate men "
            f"from women rather than cases from controls. The gene symbols beside "
            f"each line are the ones Reactome matched in the 24-gene run. A pathway "
            f"marked 'not returned' was not in the second run's output at all, which "
            f"is not the same as a non-significant FDR and is drawn at the left edge "
            f"rather than given a number. These are reported enrichment statistics, "
            f"not measurements made here, and an over-representation p-value is a "
            f"statement about a gene list, not about causation. Source: Reactome "
            f"over-representation on GSE251778 differentially expressed genes. "
            f"Retrieved {RETRIEVED}.")
    fig.text(0.012, -0.21, note, ha="left", va="top", fontsize=6.7,
             color=TEXT_SECONDARY, wrap=True)

    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"wrote {OUT}")

    write_note(OUT, [
        f"- top {TOP} pathways of {len(sig24)} significant; retrieved "
        f"{RETRIEVED}",
        "- **Shows:** which enriched pathways depend on the seven Y-linked "
        "genes and which do not, by rerunning the same test without them.",
        "- **Cannot show:** that the surviving pathways are caused by "
        "depression. Over-representation is a statement about the gene list, "
        "and GSE251778 measured no chemical exposure.",
        "- **Is not:** a comparison of effect sizes. The axis is an FDR, so a "
        "line that moves right became more surprising, not larger.",
    ])
    return 0


if __name__ == "__main__":
    sys.exit(main())
