"""How often the reference allele is not what a person carries, by population.

The shared-clearance argument only produces a shared problem in people whose
enzymes are already slow, and how common that is depends on where the
population came from. CPIC publishes allele frequencies by population group,
and this figure plots, per enzyme, the share of alleles that are something
other than the reference allele *1.

What it deliberately does not do: it does not say those alleles are slow.
CPIC's allele function is published per diplotype, and the mapping from an
allele to its function cannot be recovered from this project's extract
without guessing, so nothing here is labelled "no function" or "decreased
function". The figure says what it can defend: the reference allele is a
minority in some populations and a large majority in others.

Input (../data): cpic_allele_frequency_v1.csv
Output (cwd): fig_13_cpic_populations_v1.png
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
OUT = "fig_13_cpic_populations_v1.png"
RETRIEVED = "2026-12-17"

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b8b4b0"

# The enzymes this report's argument runs through, in the order section 4
# introduces them. CYP3A4 is absent from CPIC and that absence is drawn.
GENES = ["CYP2C19", "CYP2D6", "CYP3A5", "CYP2C9", "CYP2B6"]
POPULATIONS = ["African American/Afro-Caribbean", "Sub-Saharan African",
               "European", "Near Eastern", "Central/South Asian",
               "East Asian", "Latino", "American", "Oceanian"]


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
    with open(os.path.join(DATA, "cpic_allele_frequency_v1.csv"),
              encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    print(f"validation\n  frequency rows read        {len(rows)}")

    ref = {}
    subjects = {}
    for r in rows:
        if r["allele_name"] != "*1":
            continue
        try:
            ref[(r["gene"], r["population_group"])] = float(r["frequency"])
        except (TypeError, ValueError):
            continue
        try:
            subjects[(r["gene"], r["population_group"])] = int(
                float(r["subject_count"]))
        except (TypeError, ValueError):
            subjects[(r["gene"], r["population_group"])] = None
    print(f"  *1 frequencies found       {len(ref)}")
    missing = [(g, p) for g in GENES for p in POPULATIONS
               if (g, p) not in ref]
    print(f"  gene x population cells    {len(GENES) * len(POPULATIONS)}")
    print(f"  cells with no *1 record    {len(missing)}  {missing}")

    fig, axes = plt.subplots(1, len(GENES), figsize=(11.6, 4.2), sharey=True)
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(wspace=0.12)

    for ax, gene in zip(axes, GENES):
        ax.set_facecolor(SURFACE)
        for i, pop in enumerate(POPULATIONS):
            f1 = ref.get((gene, pop))
            if f1 is None:
                ax.text(0.03, i, "no record", va="center", fontsize=6.4,
                        style="italic", color=TEXT_SECONDARY)
                continue
            other = 1.0 - f1
            ax.barh([i], [other], height=0.62, color=SERIES[0],
                    edgecolor=SURFACE, linewidth=1.0, zorder=3)
            ax.text(min(other + 0.03, 0.97), i, f"{other:.2f}", va="center",
                    fontsize=6.4, color=TEXT_SECONDARY)
        ax.set_title(gene, loc="left", pad=8, fontsize=8.8,
                     color=TEXT_PRIMARY)
        ax.set_xlim(0, 1.0)
        ax.set_xticks([0, 0.5, 1.0])
        ax.set_xticklabels(["0", "0.5", "1"], fontsize=7.4)
        ax.set_yticks(range(len(POPULATIONS)))
        ax.set_yticklabels(POPULATIONS, fontsize=7.4)
        ax.set_ylim(len(POPULATIONS) - 0.5, -0.5)
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.grid(axis="x", color="#eeecea", zorder=0)

    axes[0].set_xlabel("share of alleles that are not the reference allele *1",
                       fontsize=7.6, color=TEXT_SECONDARY, loc="left")

    fig.suptitle("The clearance enzymes are not the same gene in everybody",
                 x=0.012, y=1.04, ha="left", fontsize=11.5,
                 fontweight="bold", color=TEXT_PRIMARY)

    # the spread sentence is computed, not typed, so it cannot drift from the
    # bars above it
    def spread(gene):
        vals = {p: 1 - ref[(gene, p)] for p in POPULATIONS if (gene, p) in ref}
        lo = min(vals, key=vals.get)
        hi = max(vals, key=vals.get)
        return (f"{gene} runs from {vals[lo]:.2f} in the {lo} group to "
                f"{vals[hi]:.2f} in the {hi} group")

    note = ("Each bar is one minus the published frequency of the reference allele "
            "*1 in that population, so it is the share of alleles that are something "
            f"else. {spread('CYP3A5')}, and {spread('CYP2D6')}: the same prescription "
            "meets a different enzyme population to population. "
            "These bars are not a count of slow metabolisers. CPIC publishes "
            "allele function per diplotype, and the allele-to-function mapping cannot "
            "be recovered from this project's extract without guessing, so no allele "
            "here is labelled no-function or decreased-function. A cell marked 'no "
            "record' has no published *1 frequency for that group, which is not the "
            "same as a frequency of zero. CYP3A4, the enzyme the rest of this report "
            "is built around, has no CPIC entry at all, which is itself a limit on "
            "how far the variability argument reaches. Reported frequencies, not "
            f"measurements made here. Source: CPIC. Retrieved {RETRIEVED}.")
    fig.text(0.012, -0.12, note, ha="left", va="top", fontsize=6.7,
             color=TEXT_SECONDARY, wrap=True)

    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"wrote {OUT}")

    write_note(OUT, [
        f"- {len(GENES)} enzymes x {len(POPULATIONS)} population groups, "
        f"{len(missing)} cells with no record; retrieved {RETRIEVED}",
        "- **Shows:** how much the share of non-reference alleles differs "
        "between population groups, for the enzymes this report's clearance "
        "argument runs through.",
        "- **Cannot show:** how many people are slow metabolisers. Allele "
        "function is not joined here, so a non-reference allele may be "
        "normal, decreased, increased or uncertain in function.",
        "- **Is not:** complete. CYP3A4 has no CPIC entry, and some "
        "population groups have no published frequency for some genes; those "
        "cells are marked rather than drawn as zero.",
    ])
    return 0


if __name__ == "__main__":
    sys.exit(main())
