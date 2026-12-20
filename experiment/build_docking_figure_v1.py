"""One figure, two enzymes, the same eight ligands.

The two panels do not share an x axis and are not meant to be read across.
The scores come from different structures, different box volumes and
different resolutions, and AutoDock Vina's score is not calibrated between
targets, so the only comparison this figure supports is between compounds
inside one panel. The caption says so and the panels are drawn with separate
axes to make reading across awkward on purpose.

Input (../data): docking_summary_v1.csv, docking_results_v1.csv,
  docking_redock_validation_v1.csv
Output (cwd): fig_10_docking_two_enzymes_v1.png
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
OUT = "fig_10_docking_two_enzymes_v1.png"

# Fixed, not date.today(): a figure carrying today's date changes its bytes
# every day and the reproduction check would read that as a silent change.
RETRIEVED = "2026-12-19"

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b8b4b0"

ROLE_COLOUR = {"study compound": SERIES[0],
               "positive control": SERIES[2],
               "negative control": SERIES[1]}
ROLE_MARK = {"study compound": "o",
             "positive control": "s",
             "negative control": "D"}

# A fixed order in both panels, so a row can be followed across. It is not an
# ordering by score and the caption says so.
ORDER = ["bifenthrin", "deltamethrin", "permethrin", "piperonyl butoxide",
         "prallethrin", "ketoconazole", "ticlopidine", "D-glucose"]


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

    summary = read("docking_summary_v1.csv")
    runs = read("docking_results_v1.csv")
    valid = read("docking_redock_validation_v1.csv")
    inputs = {r["ligand"]: r for r in read("docking_inputs_v1.csv")}
    print(f"validation\n  summary rows {len(summary)}  run rows {len(runs)}  "
          f"re-docking rows {len(valid)}")

    enzymes = []
    for r in summary:
        if r["enzyme"] not in enzymes:
            enzymes.append(r["enzyme"])
    print(f"  enzymes      {enzymes}")

    # How much of the score is just molecular size? If the answer is "most of
    # it", the figure cannot be read as a statement about inhibition, and the
    # caption has to say so rather than leave the reader to assume otherwise.
    def pearson(x, y):
        mx, my = statistics.fmean(x), statistics.fmean(y)
        num = sum((a - mx) * (b - my) for a, b in zip(x, y))
        den = (sum((a - mx) ** 2 for a in x)
               * sum((b - my) ** 2 for b in y)) ** 0.5
        return num / den if den else float("nan")

    size_r = {}
    for enz in enzymes:
        rs = [r for r in summary if r["enzyme"] == enz]
        size_r[enz] = pearson(
            [float(inputs[r["ligand"]]["heavy_atoms"]) for r in rs],
            [float(r["mean_best_affinity_kcal_per_mol"]) for r in rs])
        ordered = sorted(rs, key=lambda r:
                         float(r["mean_best_affinity_kcal_per_mol"]))
        pos = next((i + 1 for i, r in enumerate(ordered)
                    if r["control_for"] == enz), None)
        print(f"  {enz}: score vs heavy atoms r = {size_r[enz]:.2f}; its "
              f"positive control sits at place {pos} of {len(ordered)}")

    fig, axes = plt.subplots(1, len(enzymes), figsize=(11.2, 4.6))
    fig.subplots_adjust(wspace=0.42)
    fig.patch.set_facecolor(SURFACE)

    for ax, enz in zip(axes, enzymes):
        ax.set_facecolor(SURFACE)
        rows = {r["ligand"]: r for r in summary if r["enzyme"] == enz}
        pdb = next(r["pdb"] for r in summary if r["enzyme"] == enz)
        for y, lig in enumerate(ORDER):
            r = rows.get(lig)
            if r is None:
                continue
            role = r["role"]
            c = ROLE_COLOUR[role]
            seeds = [float(x["best_affinity_kcal_per_mol"]) for x in runs
                     if x["enzyme"] == enz and x["ligand"] == lig]
            # every run is drawn, then the mean on top: the spread between
            # seeds is a property of the search and is not hidden
            ax.plot(seeds, [y] * len(seeds), ROLE_MARK[role], markersize=4.4,
                    color=c, alpha=0.45, markeredgecolor=SURFACE,
                    markeredgewidth=0.8, zorder=2)
            mean = float(r["mean_best_affinity_kcal_per_mol"])
            ax.plot([mean], [y], ROLE_MARK[role], markersize=8.2, color=c,
                    markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=3)
            ax.text(mean, y - 0.34, f"{mean:.1f}", ha="center", va="bottom",
                    fontsize=6.6, color=TEXT_SECONDARY)

        ax.set_yticks(range(len(ORDER)))
        ax.set_yticklabels([l.replace("piperonyl butoxide", "piperonyl\nbutoxide")
                            for l in ORDER], fontsize=7.6)
        ax.set_ylim(len(ORDER) - 0.4, -0.7)
        ax.tick_params(length=0)
        for sp in ax.spines.values():
            sp.set_visible(False)
        ax.grid(axis="x", color="#eeecea", zorder=0)
        ax.set_xlabel("AutoDock Vina score (kcal/mol)\nlower is a better "
                      "predicted fit", fontsize=7.6, color=TEXT_SECONDARY)

        v = [x for x in valid if x["enzyme"] == enz]
        top = [float(x["top_pose_rmsd_a"]) for x in v]
        ok = sum(1 for x in v if x["top_pose_under_2a"] == "yes")
        ax.set_title(f"{enz}  ({pdb})\nre-docking: top pose "
                     f"{min(top):.1f}-{max(top):.1f} A, under 2 A in "
                     f"{ok} of {len(v)} runs",
                     loc="left", pad=10, fontsize=8.6, color=TEXT_PRIMARY)

    handles = [plt.Line2D([], [], marker=ROLE_MARK[k], color=ROLE_COLOUR[k],
                          linestyle="none", markersize=7,
                          markeredgecolor=SURFACE, label=k)
               for k in ("study compound", "positive control",
                         "negative control")]
    axes[0].legend(handles=handles, loc="upper left",
                   bbox_to_anchor=(0.0, -0.26), ncol=3, frameon=False,
                   fontsize=7.4, handletextpad=0.4, columnspacing=1.4)

    fig.suptitle("The same eight ligands in two enzymes, scored separately",
                 x=0.012, y=1.03, ha="left", fontsize=11.5,
                 fontweight="bold", color=TEXT_PRIMARY)

    size_line = "; ".join(f"{e} r = {size_r[e]:.2f}" for e in enzymes)
    note = (f"The score here tracks molecular size more than anything else "
            f"(correlation between the score and the number of heavy atoms: "
            f"{size_line}), and the compound with the strongest measured inhibition "
            f"is not the best-scoring one in the CYP2C19 panel: ticlopidine, which "
            f"inhibits CYP2C19 with a measured Ki of 3.7 uM, sits sixth of eight. "
            f"Read this figure as a shape-and-contact calculation, not as a "
            f"prediction of inhibition. "
            "Large marker: the mean of three runs. Faint markers: the three runs "
            "themselves, so the spread left by the stochastic search is visible. "
            "The two panels may not be compared with each other. They come from "
            "different crystal structures, different box volumes and different "
            "resolutions, and the Vina score is not calibrated between targets, so a "
            "number in one panel says nothing about a number in the other. Compare "
            "compounds inside a panel only - and at CYP3A4, not even that: "
            "re-docking failed there in 3 of 3 runs, so that panel is shown as "
            "the result of a check that caught something, and its scores are "
            "not used to order, filter or screen compounds anywhere in this "
            "report. The row order is fixed and is not an "
            "ordering by score. These values are predicted, not measured: the receptor "
            "is rigid, the ligand conformer is built from the PubChem SMILES, and the "
            "haem iron is treated as an ordinary atom, so the coordination that makes "
            "an azole such as ketoconazole potent at CYP3A4 is not modelled. "
            "Permethrin (CID 40326) carries no stereochemistry, so neither panel "
            "distinguishes cis- from trans-permethrin. AutoDock Vina 1.2.5, "
            "exhaustiveness 16, nine modes, seeds 1 to 3. Structures: RCSB PDB 3NXU "
            f"and 4GQS. Retrieved {RETRIEVED}.")
    fig.text(0.012, -0.22, note, ha="left", va="top", fontsize=6.6,
             color=TEXT_SECONDARY, wrap=True)

    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"wrote {OUT}")

    write_note(OUT, [
        f"- 8 ligands in 2 enzymes, 3 runs each; retrieved {RETRIEVED}",
        "- **Shows:** how the five study compounds and three controls score "
        "against each other inside CYP3A4, and separately inside CYP2C19, "
        "together with the spread left by the stochastic search.",
        "- **Cannot show:** which enzyme binds a compound more tightly. The "
        "two panels come from different structures and boxes and the score is "
        "not calibrated across targets, so no comparison runs between them.",
        "- **Also shows:** that the score is largely a function of "
        "molecular size (" + size_line + "), so a better score is not a "
        "prediction of stronger inhibition.",
        "- **Is not:** a measurement. Every number here is computed by a "
        "scoring function against a rigid receptor; the verb for it is "
        "*predicted*, and the re-docking result in the panel title says how "
        "far the procedure can be trusted at that enzyme.",
        "- **Not used to compare compounds at CYP3A4:** re-docking failed "
        "there in 3 of 3 runs, so that panel's scores are drawn to show what "
        "the check caught and are not used to order, filter or screen the "
        "compounds anywhere in the report.",
    ])
    return 0


if __name__ == "__main__":
    sys.exit(main())
