"""The PXR and CYP numbers as a figure, so the prose does not list them.

Section 4.3 of the first generated report read "11.2 uM, 7.94, 39.8, 44.7,
50.1 ..." - a string of values a reader cannot hold. The same records are
drawn here instead.

Every record is one marker. The marker shape says which species' receptor was
used, the colour says what kind of measurement it is, and the x position is
the concentration on a log axis. The three kinds of measurement share one
axis because they are all concentrations in micromolar, NOT because they are
comparable: a qHTS potency, a binding AC50 and an enzyme IC50 answer three
different questions. That warning is on the legend and in the caption.

A compound with no record of a kind is drawn as a blank lane marked NA, not
as a zero.

Inputs (../data): chembl_pyrethroid_activities_v1.csv
Output (cwd): fig_15_pxr_cyp_measurements_v1.png
Notes (cwd): figure_notes_v1.md
"""

import csv
import io
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = "fig_15_pxr_cyp_measurements_v1.png"
RETRIEVED = "2026-12-17"

SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
GREY = "#b8b4b0"

# the five study compounds, so a compound with no record is still a lane
COMPOUNDS = ["permethrin", "deltamethrin", "bifenthrin",
             "piperonyl butoxide", "prallethrin"]

# measurement kind -> (label, colour)
KINDS = {
    "pxr_potency": ("PXR activation, qHTS potency", SERIES[0]),
    "pxr_ac50": ("PXR binding, AC50", SERIES[6]),
    "cyp_ic50": ("CYP3A4 inhibition, enzyme IC50", SERIES[1]),
    "cyp_potency": ("CYP3A4 inhibition, qHTS potency", SERIES[3]),
}
KIND_ORDER = ["pxr_potency", "pxr_ac50", "cyp_ic50", "cyp_potency"]

SPECIES_MARKER = {"human": "o", "rat": "^", "unstated": "s"}


def fnum(s, default=0.0):
    try:
        return float(s)
    except (TypeError, ValueError):
        return default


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


def collect(acts):
    """Same filter as skill/build_report_facts.py, kept in step with it."""
    out = []
    for r in acts:
        tgt = (r["target_pref_name"] or "") + " " + (r["assay_description"] or "")
        if r["standard_units"] != "nM" or fnum(r["standard_value"], -1) <= 0:
            continue
        um = fnum(r["standard_value"]) / 1000.0
        comp = (r["compound_name"] or "").strip().lower()
        meas = (r["standard_type"] or "").strip()
        if re.search(r"group I member 2|NR1I2|pregnane", tgt, re.I):
            species = ("rat" if re.search(r"rat pregnane|rPXR", tgt, re.I)
                       else "human" if (re.search(r"human", tgt, re.I)
                                        or r["target_organism"] == "Homo sapiens")
                       else "unstated")
            kind = "pxr_ac50" if meas.upper() == "AC50" else "pxr_potency"
        elif re.search(r"cytochrome p450|CYP", tgt, re.I):
            species = "human"
            kind = "cyp_ic50" if meas.upper() == "IC50" else "cyp_potency"
        else:
            continue
        out.append((comp, species, kind, meas, um))
    return out


def main():
    if os.path.exists(OUT) and "--overwrite" not in sys.argv:
        print(f"STOP: {OUT} already exists; refusing to overwrite.")
        return 1

    recs = collect(read("chembl_pyrethroid_activities_v1.csv"))
    print("validation")
    print(f"  records drawn                 {len(recs)}")
    for k in KIND_ORDER:
        print(f"  {KINDS[k][0]:<34} {sum(1 for r in recs if r[2] == k)}")
    for sp in ("human", "rat", "unstated"):
        n = sum(1 for r in recs if r[1] == sp)
        if n:
            print(f"  species {sp:<22} {n}")
    missing = [c for c in COMPOUNDS if not any(r[0] == c for r in recs)]
    print(f"  compounds with no record      {len(missing)}"
          f"{' (' + ', '.join(missing) + ')' if missing else ''}")
    if not recs:
        print("FAIL: no records matched; not writing a figure")
        return 1

    fig, ax = plt.subplots(figsize=(10.6, 5.8))
    fig.patch.set_facecolor(SURFACE)
    ax.set_facecolor(SURFACE)

    # one lane per compound; inside a lane, one sub-lane per measurement kind
    # so that two different measurements never sit on the same line
    lanes = []
    for comp in COMPOUNDS:
        for k in KIND_ORDER:
            if any(r[0] == comp and r[2] == k for r in recs):
                lanes.append((comp, k))
        if not any(r[0] == comp for r in recs):
            lanes.append((comp, None))
    lanes.reverse()                       # first compound at the top

    ypos = {lane: i for i, lane in enumerate(lanes)}

    for comp, kind in lanes:
        y = ypos[(comp, kind)]
        ax.axhline(y, color="#eeecea", linewidth=1, zorder=0)
        if kind is None:
            ax.text(0.33, y, "NA - no record in this source", fontsize=9.5,
                    color=TEXT_SECONDARY, style="italic",
                    va="center", ha="left")
            continue
        label, colour = KINDS[kind]
        group = [r for r in recs if r[0] == comp and r[2] == kind]
        # duplicates at the same concentration: fan them out a little so that
        # four records never look like one
        seen = {}
        for _, species, _, meas, um in sorted(group, key=lambda r: r[4]):
            n = seen.get(round(um, 4), 0)
            seen[round(um, 4)] = n + 1
            off = 0.0 if n == 0 else (0.16 * ((n + 1) // 2) *
                                      (1 if n % 2 else -1))
            ax.plot([um], [y + off], marker=SPECIES_MARKER[species],
                    markersize=9, markerfacecolor=colour,
                    markeredgecolor=SURFACE, markeredgewidth=1.6,
                    linestyle="none", zorder=3)

    ax.set_xscale("log")
    ax.set_xlim(0.3, 120)
    ax.set_ylim(-0.9, len(lanes) - 0.1)
    ax.set_yticks(range(len(lanes)))
    ax.set_yticklabels(
        [f"{c}\n{KINDS[k][0].split(', ')[1] if k else 'no record'}"
         for c, k in lanes], fontsize=9.5, color=TEXT_PRIMARY)
    ax.set_xticks([0.5, 1, 3, 10, 30, 100])
    ax.set_xticklabels(["0.5", "1", "3", "10", "30", "100"], fontsize=10,
                       color=TEXT_PRIMARY)
    ax.set_xlabel("concentration (uM), log scale - three different kinds of "
                  "measurement, not comparable with each other",
                  fontsize=10.5, color=TEXT_SECONDARY, labelpad=9)
    ax.tick_params(axis="both", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GREY)
    ax.grid(axis="x", color="#eeecea", linewidth=1, zorder=0)
    ax.set_axisbelow(True)

    ax.set_title("Every PXR and CYP3A4 concentration on record, one marker "
                 "each", fontsize=14, fontweight="bold",
                 color=TEXT_PRIMARY, loc="left", pad=16)

    handles = [Line2D([], [], marker="o", linestyle="none", markersize=9,
                      markerfacecolor=KINDS[k][1], markeredgecolor=SURFACE,
                      markeredgewidth=1.6, label=KINDS[k][0])
               for k in KIND_ORDER]
    handles += [Line2D([], [], marker=SPECIES_MARKER[sp], linestyle="none",
                       markersize=9, markerfacecolor=GREY,
                       markeredgecolor=SURFACE, markeredgewidth=1.6,
                       label=f"{sp} receptor")
                for sp in ("human", "rat")
                if any(r[1] == sp for r in recs)]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0, -0.235),
              ncol=3, frameon=False, fontsize=10, handletextpad=0.5,
              columnspacing=1.6, labelcolor=TEXT_PRIMARY)

    n_pxr = sum(1 for r in recs if r[2].startswith("pxr"))
    n_cyp = len(recs) - n_pxr
    caption = (
        f"All {len(recs)} concentration records held for these compounds in "
        f"ChEMBL: {n_pxr} on the pregnane X receptor (NR1I2) and {n_cyp} on "
        "CYP3A4. The x axis is shared so that the ranges can be seen at once, "
        "and that is all it licenses: a qHTS potency, a binding AC50 and an "
        "enzyme IC50 are three different experiments, so a marker further left "
        "in one colour is not a stronger effect than a marker further right "
        "in another. Marker shape is the species whose receptor was used; rat "
        "records are shown because they exist, not because they transfer to "
        "people. A compound with no record in this source is drawn as a blank "
        "lane marked NA, which means no measurement was found, not a "
        "measurement of zero. Repeated values are fanned apart so that four "
        "records at 44.7 uM do not look like one. "
        "Source: ChEMBL, data/chembl_pyrethroid_activities_v1.csv. "
        f"Retrieved {RETRIEVED}.")
    fig.text(0.013, -0.02, caption, fontsize=9, color=TEXT_SECONDARY,
             wrap=True, ha="left", va="top")

    fig.subplots_adjust(left=0.27, right=0.985, top=0.88, bottom=0.26)
    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"wrote {OUT}")

    write_note(OUT, [
        f"- {len(recs)} records, {len(COMPOUNDS) - len(missing)} of "
        f"{len(COMPOUNDS)} compounds; retrieved {RETRIEVED}",
        "- **Shows:** every concentration ChEMBL holds for these compounds on "
        "PXR (NR1I2) and on CYP3A4, as one marker per record, with the "
        "species of the receptor in the marker shape and the kind of "
        "measurement in the colour.",
        "- **Cannot show:** which compound acts at a lower concentration than "
        "another. The three kinds of measurement on this axis are different "
        "experiments and are not calibrated against each other; the axis is "
        "shared for reading, not for ranking. It also cannot show potency in "
        "people: the rat records are rat, and a human qHTS potency is a cell "
        "assay, not a dose.",
        "- **Is not:** a dose-response curve. Each marker is one summary value "
        "already fitted by the depositor, so the spread inside a compound is "
        "between experiments, not inside one.",
    ])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
