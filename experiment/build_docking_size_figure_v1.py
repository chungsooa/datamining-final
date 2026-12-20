"""What the docking score is actually a function of.

One scatter per enzyme: the number of heavy atoms against the mean docking
score. If the points fall on a line, the score is mostly telling us how big
the molecule is, and an ordering built on it is an ordering by size.

The three compounds with measured inhibition of one of these enzymes are
drawn with their own marker, so the reader can see where the measurement sits
relative to the prediction. Ketoconazole inhibits CYP3A4 (IC50 0.12 uM, PMID
10563513), ticlopidine inhibits CYP2C19 (Ki 3.7 uM, PMID 9390115), and
piperonyl butoxide inhibits CYP3A4 in this project's own PubChem extract
(inhibition assays, 7 Active and 0 Inactive, 0.0453 to 3 uM).

The line is a least-squares fit through the eight points. It is a trend
through this set, not a model and not a prediction, and the caption says so.

Inputs (../data): docking_summary_v1.csv, docking_inputs_v1.csv
Output (cwd): fig_11_docking_score_vs_size_v1.png
Notes (cwd): figure_notes_v1.md
"""

import csv
import io
import os
import statistics
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = "fig_11_docking_score_vs_size_v1.png"

RETRIEVED = "2026-12-19"

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b8b4b0"

# Compounds with a measured inhibition value against one of the two enzymes.
# The value is what makes the point worth marking, so it travels with it.
#
# The two controls are literature values and stay hard-coded with their
# citation. The study compounds are NOT: this map was written by hand and said
# piperonyl butoxide was the only study compound with measured CYP3A4
# inhibition, while the assay table holds Active inhibition records for
# prallethrin and bifenthrin as well (attempt_log.md row 86). Marking a point
# "no measured inhibition" when the project's own extract holds one is the
# worst kind of error here, because the figure's whole argument is that the
# assay outranks the prediction. It is read from the data now.
CONTROLS = {
    "ketoconazole": "CYP3A4, IC50 0.12 uM",
    "ticlopidine": "CYP2C19, Ki 3.7 uM",
}
INHIBITION_CLASSES = ("enzyme_or_receptor_inhibition",
                      "enzyme_activity_inhibition",
                      "enzyme_inhibition_or_substrate_turnover")


def measured_inhibitors(enzyme):
    """{compound: 'n inhibition records, lo-hi uM'} read from the assay table.

    Active records only, in an assay class that asked about inhibition. An
    Inactive record is a result, but it is not a measured inhibition value.
    """
    out = {}
    for r in read("pubchem_assay_roles_v1.csv"):
        if (r["target_gene_symbol"] != enzyme
                or r["assay_endpoint"] not in INHIBITION_CLASSES
                or r["activity_outcome"] != "Active"):
            continue
        try:
            v = float(r["activity_value"])
        except (TypeError, ValueError):
            continue
        out.setdefault(r["compound_name"], []).append(v)
    labels = {}
    for comp, vals in out.items():
        lo, hi = min(vals), max(vals)
        n = len(vals)
        span = f"{sig3(lo)}" if lo == hi else f"{sig3(lo)}-{sig3(hi)}"
        labels[comp] = (f"{enzyme}, {n} inhibition record"
                        f"{'' if n == 1 else 's'}, {span} uM")
    return labels


def sig3(v):
    """Three significant figures, with no trailing zeros (style.md)."""
    if v == 0:
        return "0"
    from decimal import Decimal
    d = f"{v:.3g}"
    return str(Decimal(d).normalize()).lower().replace("e+0", "e")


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


def fit(xs, ys):
    mx, my = statistics.fmean(xs), statistics.fmean(ys)
    sxx = sum((a - mx) ** 2 for a in xs)
    sxy = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    syy = sum((b - my) ** 2 for b in ys)
    slope = sxy / sxx if sxx else 0.0
    return slope, my - slope * mx, (sxy / (sxx * syy) ** 0.5) if sxx and syy else 0.0


def main():
    if os.path.exists(OUT) and "--overwrite" not in sys.argv:
        print(f"STOP: {OUT} already exists; refusing to overwrite.")
        return 1

    summary = read("docking_summary_v1.csv")
    inputs = {r["ligand"]: r for r in read("docking_inputs_v1.csv")}
    print(f"validation\n  summary rows {len(summary)}  "
          f"ligands {len(inputs)}")

    enzymes = []
    for r in summary:
        if r["enzyme"] not in enzymes:
            enzymes.append(r["enzyme"])

    fig, axes = plt.subplots(1, len(enzymes), figsize=(10.0, 4.4),
                             sharey=True)
    fig.patch.set_facecolor(SURFACE)
    fig.subplots_adjust(wspace=0.12)

    measured_by_enzyme = {e: measured_inhibitors(e) for e in enzymes}
    for e in enzymes:
        found = measured_by_enzyme[e]
        print(f"  {e}: compounds with a measured inhibition value "
              f"{len(found) + sum(1 for c, lab in CONTROLS.items() if lab.startswith(e))}"
              f" ({', '.join(sorted(found)) or 'none in the assay table'})")

    for ax, enz in zip(axes, enzymes):
        ax.set_facecolor(SURFACE)
        MEASURED = dict(measured_by_enzyme[enz])
        for comp, lab in CONTROLS.items():
            if lab.startswith(enz):
                MEASURED[comp] = lab
        rows = [r for r in summary if r["enzyme"] == enz]
        xs = [float(inputs[r["ligand"]]["heavy_atoms"]) for r in rows]
        ys = [float(r["mean_best_affinity_kcal_per_mol"]) for r in rows]
        slope, intercept, r_val = fit(xs, ys)
        print(f"  {enz}: n {len(rows)}, r {r_val:.2f}, slope "
              f"{slope:.3f} kcal/mol per heavy atom")

        lo, hi = min(xs) - 2, max(xs) + 2
        ax.plot([lo, hi], [slope * lo + intercept, slope * hi + intercept],
                color=GREY, linewidth=1.4, zorder=1)

        # Labels go above the point unless a label is already there: two
        # names printed on top of each other is a figure that cannot be read.
        placed = []
        for r, x, y in sorted(zip(rows, xs, ys), key=lambda t: t[1]):
            lig = r["ligand"]
            measured = lig in MEASURED
            ax.plot(x, y, "D" if measured else "o",
                    markersize=8.0 if measured else 6.2,
                    color=SERIES[1] if measured else SERIES[0],
                    markeredgecolor=SURFACE, markeredgewidth=1.4, zorder=3)
            above = not any(abs(x - px) < 4.0 and abs(y - py) < 0.55
                            and pa for px, py, pa in placed)
            placed.append((x, y, above))
            label = lig.replace("piperonyl butoxide", "PBO")
            ax.annotate(label, (x, y), textcoords="offset points",
                        xytext=(0, 9 if above else -15), ha="center",
                        fontsize=6.8,
                        color=TEXT_PRIMARY if measured else TEXT_SECONDARY)

        ax.text(0.98, 0.06, f"r = {r_val:.2f}", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=10, fontweight="bold",
                color=TEXT_PRIMARY)
        ax.set_title(enz, loc="left", pad=10, fontsize=9.5,
                     color=TEXT_PRIMARY)
        ax.set_xlabel("heavy atoms in the ligand", fontsize=8,
                      color=TEXT_SECONDARY)
        ax.set_xlim(lo, hi)
        ax.tick_params(length=0, labelsize=8)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.grid(color="#eeecea", zorder=0)

    axes[0].set_ylabel("mean AutoDock Vina score (kcal/mol)\nlower is a "
                       "better predicted fit", fontsize=8,
                       color=TEXT_SECONDARY)

    handles = [
        plt.Line2D([], [], marker="o", color=SERIES[0], linestyle="none",
                   markersize=7, markeredgecolor=SURFACE,
                   label="no measured inhibition of this enzyme"),
        plt.Line2D([], [], marker="D", color=SERIES[1], linestyle="none",
                   markersize=7, markeredgecolor=SURFACE,
                   label="measured inhibitor of this enzyme "
                         "(an Active inhibition record on file)"),
    ]
    axes[0].legend(handles=handles, loc="upper left",
                   bbox_to_anchor=(0.0, -0.26), ncol=2, frameon=False,
                   fontsize=7.4, handletextpad=0.4, columnspacing=1.6)

    fig.suptitle("The docking score is mostly a measure of molecular size",
                 x=0.012, y=1.03, ha="left", fontsize=11.5,
                 fontweight="bold", color=TEXT_PRIMARY)

    note = ("Each point is one ligand, scored three times and averaged. The grey "
            "line is a least-squares fit through the eight points of that panel: it "
            "is a trend through this set, not a model and not a prediction, and no "
            "value should be read off it. What the panels show is that most of the "
            "variation in the score is accounted for by how many atoms the molecule "
            "has, which means an ordering built on these scores is largely an "
            "ordering by size. The diamonds are the compounds with a measured "
            "inhibition value against the enzyme of their panel, read from the "
            "PubChem assay table, and they do not sit at the bottom of the plots: "
            "ticlopidine inhibits CYP2C19 with a Ki of 3.7 uM (PMID 9390115) and "
            "scores sixth of eight there, and piperonyl butoxide, the strongest "
            "measured CYP3A4 inhibitor of the study compounds by two orders of "
            "magnitude, scores last of the five. Prallethrin and bifenthrin carry "
            "Active CYP3A4 inhibition records too, at much higher concentrations, "
            "and are marked here as measured rather than as untested: the per "
            "compound counts and ranges are in the fact sheet. Where a prediction "
            "and an assay disagree, the assay is the measurement. The two panels have their own structures and boxes and are "
            "not comparable with each other. AutoDock Vina 1.2.5, exhaustiveness 16, "
            f"seeds 1 to 3. Retrieved {RETRIEVED}.")
    fig.text(0.012, -0.22, note, ha="left", va="top", fontsize=6.7,
             color=TEXT_SECONDARY, wrap=True)

    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"wrote {OUT}")

    write_note(OUT, [
        f"- 8 ligands per enzyme, mean of 3 runs each; retrieved {RETRIEVED}",
        "- **Shows:** how much of the docking score is accounted for by the "
        "size of the molecule, and where the compounds with measured "
        "inhibition sit relative to that trend.",
        "- **Cannot show:** that a larger molecule binds more tightly. The "
        "relation here is a property of the scoring function over this set of "
        "eight ligands, not a chemical fact.",
        "- **Is not:** a model. The line is a least-squares trend through "
        "eight points, and nothing may be read off it or extrapolated from "
        "it.",
    ])
    return 0


if __name__ == "__main__":
    sys.exit(main())
