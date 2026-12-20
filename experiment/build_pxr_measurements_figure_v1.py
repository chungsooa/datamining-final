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

Two sources share the figure. ChEMBL records are drawn filled; EPA ToxCast
records are drawn hollow, in the same colour, so that the reader can see at a
glance which number came from which. ToxCast is high-throughput screening in
cells, and its CYP3A4 endpoints read how much enzyme the cell makes, so a
ToxCast CYP marker is induction and a ChEMBL CYP marker is inhibition of the
enzyme's activity. They are deliberately given different colours.

Inputs (../data): chembl_pyrethroid_activities_v1.csv, toxcast_nr_cyp_v1.csv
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
# -I (isolated mode) drops the script's own folder from sys.path, and
# verify_reproduction.py runs every build step that way, so the sibling
# import has to say where it is (attempt_log.md row 98).
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figure_counts_v1 import write_counts

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = "fig_15_pxr_cyp_measurements_v1.png"
RETRIEVED = "2026-12-17"
# the second source arrived later; both dates are fixed constants, because a
# date computed at render time changes the file bytes every day
TOXCAST_RETRIEVED = "2026-12-19"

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
    "pxr_toxcast": ("PXR reporter activation, AC50", SERIES[5]),
    "cyp_toxcast": ("CYP3A4 expression change, AC50", SERIES[7]),
}
KIND_ORDER = ["pxr_potency", "pxr_ac50", "pxr_toxcast",
              "cyp_ic50", "cyp_potency", "cyp_toxcast"]
# The lane label is read at a third of the size this figure is drawn at, so
# the axis carries the short form and the legend carries the full name of the
# same kind. Nothing is dropped: every long name is on the figure, once.
SHORT = {
    "pxr_potency": "PXR activation, qHTS",
    "pxr_ac50": "PXR binding, AC50",
    "cyp_ic50": "CYP3A4 inhibition, IC50",
    "cyp_potency": "CYP3A4 inhibition, qHTS",
    "pxr_toxcast": "PXR reporter, AC50",
    "cyp_toxcast": "CYP3A4 expression, AC50",
}
TOXCAST_KINDS = {"pxr_toxcast", "cyp_toxcast"}

SPECIES_MARKER = {"human": "o", "rat": "^", "mouse": "D",
                  "unstated": "s"}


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


def collect_toxcast(rows):
    """Active ToxCast records at human PXR and at CYP3A4.

    Only hits are drawn: an endpoint that was run and did not fire has no
    concentration to place. The count of those is in report_facts.md, where
    it is stated as evidence against activity rather than left out.
    """
    out = []
    for r in rows:
        if fnum(r["hit_call"], 0) != 1:
            continue
        um = fnum(r["ac50_micromolar"], -1)
        if um <= 0:
            continue
        comp = (r["compound"] or "").strip().lower()
        name = r["assay_component_endpoint_name"]
        if r["group"] == "nuclear receptor (PXR/CAR)":
            species = r["receptor_construct_species"] or "unstated"
            out.append((comp, species, "pxr_toxcast", "AC50", um))
        elif r["group"] == "cyp" and "CYP3A4" in name:
            out.append((comp, "human", "cyp_toxcast", "AC50", um))
    return out


def main():
    if os.path.exists(OUT) and "--overwrite" not in sys.argv:
        print(f"STOP: {OUT} already exists; refusing to overwrite.")
        return 1

    chembl_recs = collect(read("chembl_pyrethroid_activities_v1.csv"))
    tox_recs = collect_toxcast(read("toxcast_nr_cyp_v1.csv"))
    recs = chembl_recs + tox_recs
    print("validation")
    print(f"  records drawn                 {len(recs)}")
    print(f"    from ChEMBL                 {len(chembl_recs)}")
    print(f"    from EPA ToxCast            {len(tox_recs)}")
    for k in KIND_ORDER:
        print(f"  {KINDS[k][0]:<34} {sum(1 for r in recs if r[2] == k)}")
    for sp in ("human", "rat", "mouse", "unstated"):
        n = sum(1 for r in recs if r[1] == sp)
        if n:
            print(f"  species {sp:<22} {n}")
    missing = [c for c in COMPOUNDS if not any(r[0] == c for r in recs)]
    print(f"  compounds with no record      {len(missing)}"
          f"{' (' + ', '.join(missing) + ')' if missing else ''}")
    if not recs:
        print("FAIL: no records matched; not writing a figure")
        return 1

    # Drawn at about the size it is read at. The report inserts this figure
    # 4.5 in wide, so a figure 10.6 in across arrived with its lane labels
    # at about 3 pt (attempt_log.md rows 93 and 115). Same content, same
    # lanes, laid out for the page it lands on.
    fig, ax = plt.subplots(figsize=(5.9, 6.2))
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
            ax.text(0.33, y, "NA - no record in this source", fontsize=7.4,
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
            hollow = kind in TOXCAST_KINDS
            ax.plot([um], [y + off], marker=SPECIES_MARKER[species],
                    markersize=6.0,
                    markerfacecolor=SURFACE if hollow else colour,
                    markeredgecolor=colour if hollow else SURFACE,
                    markeredgewidth=1.8 if hollow else 1.6,
                    linestyle="none", zorder=3)

    ax.set_xscale("log")
    ax.set_xlim(0.3, 120)
    ax.set_ylim(-0.9, len(lanes) - 0.1)
    ax.set_yticks(range(len(lanes)))
    ax.set_yticklabels(
        [f"{c}\n{SHORT[k] if k else 'no record'}"
         for c, k in lanes], fontsize=7.4, color=TEXT_PRIMARY)
    ax.set_xticks([0.5, 1, 3, 10, 30, 100])
    ax.set_xticklabels(["0.5", "1", "3", "10", "30", "100"], fontsize=8,
                       color=TEXT_PRIMARY)
    ax.set_xlabel("concentration (uM), log scale - several different kinds of "
                  "measurement, not comparable with each other",
                  fontsize=8, color=TEXT_SECONDARY, labelpad=7)
    ax.tick_params(axis="both", length=0)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GREY)
    ax.grid(axis="x", color="#eeecea", linewidth=1, zorder=0)
    ax.set_axisbelow(True)

    ax.set_title("Every PXR and CYP3A4 concentration on record, one marker "
                 "each", fontsize=9.6, fontweight="bold",
                 color=TEXT_PRIMARY, loc="left", pad=16)

    handles = [Line2D([], [], marker="o", linestyle="none", markersize=9,
                      markerfacecolor=(SURFACE if k in TOXCAST_KINDS
                                       else KINDS[k][1]),
                      markeredgecolor=(KINDS[k][1] if k in TOXCAST_KINDS
                                       else SURFACE),
                      markeredgewidth=1.8 if k in TOXCAST_KINDS else 1.6,
                      label=SHORT[k] + (" (ToxCast, hollow)"
                                        if k in TOXCAST_KINDS
                                        else " (ChEMBL, filled)"))
               for k in KIND_ORDER if any(r[2] == k for r in recs)]
    handles += [Line2D([], [], marker=SPECIES_MARKER[sp], linestyle="none",
                       markersize=9, markerfacecolor=GREY,
                       markeredgecolor=SURFACE, markeredgewidth=1.6,
                       label=f"{sp} receptor")
                for sp in ("human", "rat", "mouse")
                if any(r[1] == sp for r in recs)]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(0, -0.165),
              ncol=2, frameon=False, fontsize=6.8, handletextpad=0.5,
              columnspacing=1.6, labelcolor=TEXT_PRIMARY)

    n_pxr = sum(1 for r in recs if r[2].startswith("pxr"))
    n_cyp = len(recs) - n_pxr
    write_counts("fig_15_pxr_cyp_measurements_v1.png", [
        ("n_pxr_cyp3a4_concentration_records_total", len(recs),
         "data/chembl_pyrethroid_activities_v1.csv",
         "every concentration record this figure draws as a marker"),
        ("n_pxr_cyp3a4_concentration_records_chembl", len(chembl_recs),
         "data/chembl_pyrethroid_activities_v1.csv",
         "filled markers; never pooled with the ToxCast records"),
        ("n_pxr_cyp3a4_concentration_records_toxcast", len(tox_recs),
         "data/toxcast_nr_cyp_v1.csv", "hollow markers"),
        ("n_concentration_records_on_pxr", n_pxr,
         "data/chembl_pyrethroid_activities_v1.csv",
         "records on the pregnane X receptor (NR1I2)"),
        ("n_concentration_records_on_cyp3a4", n_cyp,
         "data/chembl_pyrethroid_activities_v1.csv",
         "records on CYP3A4"),
    ])
    caption = (
        f"The ranges overlap and the two directions sit on one axis: a hollow "
        f"orange-red marker is induction of CYP3A4 while a filled orange marker "
        f"is inhibition of its activity. All {len(recs)} concentration records "
        f"held for these compounds in the two sources that measure them, "
        f"{n_pxr} on the pregnane X receptor (NR1I2) and {n_cyp} on CYP3A4; "
        f"filled markers are ChEMBL, hollow are EPA ToxCast "
        f"({len(tox_recs)} records), and the two are never pooled. Full reading "
        f"note in figure_notes_v1.md. Source: ChEMBL, "
        f"data/chembl_pyrethroid_activities_v1.csv, retrieved {RETRIEVED}; EPA "
        f"CompTox / ToxCast, data/toxcast_nr_cyp_v1.csv, retrieved "
        f"{TOXCAST_RETRIEVED}.")
    fig.text(0.013, -0.02, caption, fontsize=6.0, color=TEXT_SECONDARY,
             wrap=True, ha="left", va="top")

    fig.subplots_adjust(left=0.295, right=0.985, top=0.88, bottom=0.26)
    fig.savefig(OUT, dpi=200, bbox_inches="tight", facecolor=SURFACE)
    plt.close(fig)
    print(f"wrote {OUT}")

    write_note(OUT, [
        f"- {len(recs)} records ({len(chembl_recs)} ChEMBL, {len(tox_recs)} "
        f"EPA ToxCast), {len(COMPOUNDS) - len(missing)} of "
        f"{len(COMPOUNDS)} compounds; retrieved {RETRIEVED} and "
        f"{TOXCAST_RETRIEVED}",
        "- **Shows:** every concentration ChEMBL and EPA ToxCast hold for "
        "these compounds on PXR (NR1I2) and on CYP3A4, as one marker per "
        "record, with the species of the receptor in the marker shape, the "
        "kind of measurement in the colour and the source in whether the "
        "marker is filled or hollow.",
        "- **Cannot show:** which compound acts at a lower concentration than "
        "another. The three kinds of measurement on this axis are different "
        "experiments and are not calibrated against each other; the axis is "
        "shared for reading, not for ranking. It also cannot show potency in "
        "people: the rat records are rat, and a human qHTS potency is a cell "
        "assay, not a dose. It cannot show that a pyrethroid is a substrate "
        "of CYP3A4: the ToxCast CYP endpoints measure how much enzyme the "
        "cell makes, which is induction, and no assay in either source tests "
        "the compound as a substrate.",
        "- **Is not:** a dose-response curve. Each marker is one summary value "
        "already fitted by the depositor, so the spread inside a compound is "
        "between experiments, not inside one.",
        f"- **Reading it:** the x axis is shared so that the ranges can be seen at once, and that is all it licenses: a qHTS potency, a binding AC50, an enzyme IC50 and a reporter AC50 are different experiments, so a marker further left in one colour is not a stronger effect than a marker further right in another. Marker shape is the species whose receptor was used; rat records are shown because they exist, not because they transfer to people. ToxCast endpoints that were run and did not fire have no concentration and so are absent here; their counts are in the fact sheet and they are evidence against activity, not missing data. Every one of the five compounds has at least one record, so no lane is blank; a compound with none would be drawn as a lane marked NA. A compound with no lane for one kind of measurement was not measured that way in these two sources, which is also not a zero. Repeated values are fanned apart so that four records at one concentration do not look like one.",
    ])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
