"""Report figures, built from the collected tables only.

Every figure is a static PNG for an English report, so there is no hover layer
and no dark mode; axis and direct labels stand in for a table view.

Colour follows the job, not taste:
  * magnitude  -> one blue hue, light to dark (sequential)
  * identity   -> the first categorical slots, in fixed order, never cycled
  * no dual axes anywhere; measures with different units get separate panels

Figures produced (../data is read, figures are written next to this script):
  fig_01_db_coverage.png        24 genes x 10 databases - what each database saw
  fig_02_psychiatric_landscape.png  gene x neuro/psychiatric disease association
  fig_03_variability.png        variant load and population frequency per enzyme
  fig_04_mechanism_chain.png    the measured steps of the proposed mechanism
  fig_05_integration_map.png    how the databases are joined, with real counts
  fig_06_literature_support.png Europe PMC support per claim group
  fig_07_combination_axes.png   candidate pairs x independent evidence axes
Log: report_figures_log_v1.md
"""

import csv
import io
import os
import re
import textwrap
from collections import defaultdict, Counter
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

# --- design parameters (see the data-viz reference palette) ----------------
SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#666666"
GRID = "#e4e4e4"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac",
          "#008a17", "#6a4ce2", "#ec4647"]
# sequential blue ramp, steps 100 -> 700 of the reference ramp
# the ramp starts at a faint blue, not white, so that "a very small value" and
# "no record at all" (the grey fill) can never be mistaken for one another
BLUE_STEPS = ["#eaf2fd", "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced",
              "#2370cd", "#1757ac", "#0e3d7e"]
BLUE_CMAP = LinearSegmentedColormap.from_list("seq_blue", BLUE_STEPS)
EMPTY_FILL = "#ebe9e6"   # warm grey: reads as "no record", not as "low value"

plt.rcParams.update({
    "figure.facecolor": SURFACE,
    "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE,
    "font.family": "sans-serif",
    "font.sans-serif": ["Inter", "DejaVu Sans", "Carlito"],
    "font.size": 8,
    "axes.labelsize": 8,
    "axes.titlesize": 9.5,
    "axes.titleweight": "semibold",
    "axes.labelcolor": TEXT_PRIMARY,
    "axes.edgecolor": "#c9c9c9",
    "axes.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.axisbelow": True,
    "xtick.color": TEXT_SECONDARY,
    "ytick.color": TEXT_SECONDARY,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.frameon": False,
    "legend.fontsize": 7.5,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "figure.dpi": 200,
})

GEO_24 = [
    "TMEM132A", "UTS2", "G0S2", "SLC12A5", "FOSB", "ID1", "KCNJ1", "NR4A2",
    "SCGB3A1", "SCN3B", "SEMA6B", "ENTPD3", "FOSL1", "EGR3", "DDN", "KLRF2",
    "RPL3L", "KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY",
]
Y_LINKED = {"KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY"}

built, skipped = [], []


def read(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_exp(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def fnum(x, d=0.0):
    try:
        return float(x)
    except (TypeError, ValueError):
        return d


def inum(x, d=0):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return d


# The date the underlying extracts were pulled. It is a constant, not
# date.today(), because a figure that carries today's date changes its bytes
# every day and the reproduction check would read that as a silent change.
RETRIEVED = "2026-12-17"


def _sig3(v):
    """Three significant figures. A potency of 11.2202 uM carries four
    decimals from a log-scale fit, not from the assay (style.md, Numbers)."""
    return f"{float(v):#.3g}".rstrip("0").rstrip(".")

# Which databases each figure is drawn from. Printed under the figure so that
# the report never has to assert a provenance the figure itself does not carry.
SOURCES = {
    "fig_01_db_coverage.png":
        "GEO GSE251778, CTD, STRING v12.5, KEGG, Open Targets, GWAS Catalog, "
        "UniProt, Europe PMC, AOP-Wiki, Reactome.",
    "fig_02_psychiatric_landscape.png":
        "Open Targets Platform, GWAS Catalog.",
    "fig_03_variability.png":
        "UniProt Proteins API (natural variants and population frequencies).",
    "fig_04_mechanism_chain.png":
        "ChEMBL curated activities and metabolism records; drug class from WHO "
        "ATC class N.",
    "fig_05_integration_map.png":
        "ChEMBL, CTD, STRING v12.5, KEGG, Open Targets, GWAS Catalog, UniProt, "
        "Europe PMC.",
    "fig_06_literature_support.png":
        "Europe PMC search index.",
    "fig_07_combination_axes.png":
        "PubChem BioAssay, CTD, ChEMBL.",
}

# Set by caption() so that save() can place the source line underneath it.
_caption_box = None

# What each figure may and may not be used to say. The "cannot show" line is
# the one that matters: it is there so that a sentence in the report cannot
# quietly claim more than the figure measured.
NOTES = {
    "fig_01_db_coverage.png": [
        "- **Shows:** which of the ten databases holds a record for each of the "
        "24 differentially expressed genes, and how many records.",
        "- **Cannot show:** that a gene matters. A record count is a measure of "
        "how much a database has been curated for that gene, not of effect "
        "size or of exposure. A grey cell means no record, which is not "
        "evidence of no relationship, and an empty row means the database "
        "contributes at the compound level rather than the gene level.",
    ],
    "fig_02_psychiatric_landscape.png": [
        "- **Shows:** for each gene, the Open Targets association score with "
        "psychiatric and neurological disease, beside the number of GWAS "
        "Catalog associations reported for the same gene.",
        "- **Cannot show:** causation, or that exposure to any of the five "
        "compounds moves these diseases. Open Targets scores aggregate "
        "published evidence of many kinds, so a high score can rest on the "
        "same literature twice; genes with no record are drawn grey as NA, "
        "not as zero.",
    ],
    "fig_03_variability.png": [
        "- **Shows:** how many natural variants UniProt annotates for each "
        "clearance protein, how many carry a clinical significance, and how "
        "the reported allele frequencies are distributed.",
        "- **Cannot show:** any individual's risk, or how a frequency "
        "translates into a dose. The frequencies come from the cohorts "
        "UniProt cites, which are not a sample of this project's population, "
        "and a variant with no reported frequency is NA, never zero.",
    ],
    "fig_04_mechanism_chain.png": [
        "- **Shows:** the measured activity records behind each link of the "
        "proposed chain - compound on PXR (NR1I2), PBO on CYP3A4, and the "
        "ATC class N drugs that ChEMBL records as cleared by the same enzyme.",
        "- **Is not:** a prediction of the mixture's net direction. PXR "
        "activation raises CYP3A4 and PBO inhibits it, and nothing here "
        "measures the two together.",
        "- **Cannot show:** neurotoxicity. Every value in this figure is a "
        "metabolism (PK) measurement. qHTS potency and IC50 are kept in "
        "separate panels because they are not the same quantity and must not "
        "be compared along one axis.",
    ],
    "fig_05_integration_map.png": [
        "- **Shows:** how the databases were joined - which identifier carried "
        "each join, and how many rows passed through it.",
        "- **Cannot show:** that the joined rows agree with each other, or "
        "that any link is causal. A row count is the size of this project's "
        "extract, not the size of the database. Every arrow drawn here is a "
        "join a database records; no relation proposed by this analysis is "
        "drawn in this figure, which is why no dotted edge appears.",
    ],
    "fig_06_literature_support.png": [
        "- **Shows:** how many Europe PMC records each claim of the chain "
        "returns, grouped by claim.",
        "- **Cannot show:** that a claim is true, or how strong it is. A hit "
        "count measures how much has been published on a phrase, and a bar at "
        "zero means the search returned nothing rather than that the claim was "
        "tested and refuted. The same article can be counted under two claims.",
    ],
    "fig_07_combination_axes.png": [
        "- **Shows:** how many distinct PubChem assays measured the clearance "
        "route each pair shares, with the pairs in alphabetical order.",
        "- **Is not:** a ranking. The count comes from PubChem alone, so it "
        "cannot be separated from PubChem's coverage; attempt_log.md records "
        "the earlier ranked version as withdrawn.",
        "- **Cannot show:** that any pair interacts, that the two compounds "
        "stand in the inhibitor-and-substrate relation the synergist "
        "mechanism needs, or whether a joint effect would be additive, "
        "synergistic or antagonistic. The bar pools inhibition records with "
        "gene-expression records, which are different claims; the split is "
        "in pubchem_role_summary_v1.csv. No mixture of these compounds was "
        "measured in any database used here.",
    ],
}



def write_note(name, lines):
    """Put this figure's note in figure_notes_v1.md, replacing any earlier one.

    Appending would duplicate every block each time the script runs, and
    verify_reproduction.py runs it again on every check. Blocks written by the
    method-comparison script are left in place.
    """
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


def save(fig, name):
    """Write the figure, add its source line, and record its note."""
    global _caption_box
    src = SOURCES.get(name)
    if src:
        y, nlines = _caption_box if _caption_box else (-0.015, 0)
        # one 6.8 pt line, 1.45 line spacing, expressed as a figure fraction
        lh = (6.8 * 1.45 / 72) / fig.get_size_inches()[1]
        fig.text(0.02, y - (nlines + 0.7) * lh,
                 f"Source: {src} Retrieved {RETRIEVED}.", ha="left", va="top",
                 fontsize=6.4, style="italic", color=TEXT_SECONDARY)
    _caption_box = None
    path = os.path.join(HERE, name)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.12)
    plt.close(fig)
    built.append(name)
    if name in NOTES:
        write_note(name, NOTES[name])
    print(f"wrote {name}")


def caption(fig, text, y=-0.015):
    """Captions sit below the axes; y is lowered when x tick labels are tall.

    The text is wrapped here rather than with matplotlib's `wrap=True`, which
    wraps at the figure edge and leaves no right margin.
    """
    global _caption_box
    # ~15 characters per inch at 6.8 pt, less a margin on each side
    width = max(60, int(fig.get_size_inches()[0] * 15) - 4)
    wrapped = textwrap.wrap(text, width)
    _caption_box = (y, len(wrapped))
    fig.text(0.02, y, "\n".join(wrapped), ha="left",
             va="top", fontsize=6.8, color=TEXT_SECONDARY)


# ---------------------------------------------------------------- figure 1
def fig_db_coverage():
    cov = read("gene_evidence_db_coverage_v3.csv")
    if not cov:
        skipped.append(("fig_01_db_coverage.png", "gene_evidence_db_coverage_v3.csv"))
        return
    dbs = list(dict.fromkeys(r["database"] for r in cov))
    genes = [g for g in GEO_24 if any(r["symbol"] == g for r in cov)]
    val = {(r["symbol"], r["database"]): r for r in cov}

    # cell shade carries the amount of evidence, not just its presence
    mat = np.zeros((len(dbs), len(genes)))
    txt = {}
    for i, db in enumerate(dbs):
        raw = []
        for j, g in enumerate(genes):
            r = val.get((g, db))
            n = 0
            if r and r["has_evidence"] == "yes":
                nums = [inum(p) for p in re.split(r"[;\s]+", r["value"]) if inum(p, -1) >= 0]
                n = max(nums) if nums else 1
            raw.append(n)
            txt[(i, j)] = n
        m = max(raw) or 1
        for j, n in enumerate(raw):
            mat[i, j] = (n / m) if n else np.nan

    fig, ax = plt.subplots(figsize=(10.2, 3.9))
    masked = np.ma.masked_invalid(mat)
    cmap = BLUE_CMAP.copy()
    cmap.set_bad(EMPTY_FILL)
    ax.imshow(masked, cmap=cmap, vmin=0, vmax=1, aspect="auto")

    for i in range(len(dbs)):
        for j in range(len(genes)):
            n = txt[(i, j)]
            if n:
                ax.text(j, i, str(n), ha="center", va="center", fontsize=6,
                        color="#ffffff" if mat[i, j] > 0.55 else TEXT_PRIMARY)
    ax.set_xticks(range(len(genes)))
    ax.set_xticklabels(genes, rotation=90)
    for k, lbl in enumerate(ax.get_xticklabels()):
        if genes[k] in Y_LINKED:
            lbl.set_color(SERIES[1])
    ax.set_yticks(range(len(dbs)))
    ax.set_yticklabels(dbs)
    ax.set_xticks(np.arange(-0.5, len(genes), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(dbs), 1), minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=1.6)
    ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Which database holds evidence for which differentially expressed gene",
                 loc="left", pad=10)
    caption(fig, y=-0.17, text=
            "Cell shows the count of records that database holds for that gene; shading is "
            "scaled within each row, grey means no record. Gene names in orange are "
            "Y-linked and are reported separately because they track sex, not exposure. "
            "This figure asks one question of every database \u2014 what does it hold about "
            "this gene \u2014 so a database that contributes at another level has an empty "
            "row here and is not thereby unused. AOP-Wiki names eight of this project's "
            "compounds as stressors but carries no gene field, so its contribution is to "
            "the compound side of the argument. CPIC and PubChem are absent from this "
            "figure for the same reason: CPIC covers the clearance enzymes rather than "
            "these 24 genes, and PubChem covers compounds. Their evidence is in the "
            "mechanism and variability figures.")
    save(fig, "fig_01_db_coverage.png")


# ---------------------------------------------------------------- figure 2
def fig_psychiatric_landscape():
    ot = read("opentargets_psychiatric_v1.csv")
    gw = read("gwas_psychiatric_associations_v1.csv")
    if not ot:
        skipped.append(("fig_02_psychiatric_landscape.png", "opentargets_psychiatric_v1.csv"))
        return
    rows = [r for r in ot if r["query_symbol"] in set(GEO_24)]
    counts = Counter(r["disease_name"] for r in rows)
    diseases = [d for d, _ in counts.most_common(14)]
    best = defaultdict(float)
    for r in rows:
        if r["disease_name"] in diseases:
            k = (r["query_symbol"], r["disease_name"])
            best[k] = max(best[k], fnum(r["association_score_overall"]))
    genes = [g for g in GEO_24 if any((g, d) in best for d in diseases)]

    gw_genes = set()
    for r in (gw or []):
        if str(r["p_value_exponent"]).lstrip("-").isdigit() and int(r["p_value_exponent"]) <= -8:
            gw_genes.add(r["query"])

    mat = np.full((len(diseases), len(genes)), np.nan)
    for i, d in enumerate(diseases):
        for j, g in enumerate(genes):
            if (g, d) in best:
                mat[i, j] = best[(g, d)]

    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    cmap = BLUE_CMAP.copy()
    cmap.set_bad(EMPTY_FILL)
    im = ax.imshow(np.ma.masked_invalid(mat), cmap=cmap, vmin=0, vmax=0.8, aspect="auto")
    for i in range(len(diseases)):
        for j in range(len(genes)):
            v = mat[i, j]
            if not np.isnan(v) and v >= 0.25:
                ax.text(j, i, f"{v:.2f}", ha="center", va="center", fontsize=5.8,
                        color="#ffffff" if v > 0.45 else TEXT_PRIMARY)
    ax.set_xticks(range(len(genes)))
    ax.set_xticklabels([g + (" *" if g in gw_genes else "") for g in genes], rotation=90)
    ax.set_yticks(range(len(diseases)))
    ax.set_yticklabels([d if len(d) < 42 else d[:40] + "..." for d in diseases])
    ax.set_xticks(np.arange(-0.5, len(genes), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(diseases), 1), minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=1.6)
    ax.tick_params(which="minor", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.022, pad=0.015)
    cb.set_label("Open Targets overall association score", fontsize=7)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=6.5, width=0.5)
    ax.set_title("Neurological and psychiatric disease associations of the "
                 "differentially expressed genes", loc="left", pad=10)
    caption(fig, y=-0.12, text="Scores above 0.25 are printed; grey means Open Targets records no "
                 "association for that pair. An asterisk marks a gene that also carries a "
                 "genome-wide significant GWAS Catalog association (p <= 1e-8) to a "
                 "neurological or psychiatric trait.")
    save(fig, "fig_02_psychiatric_landscape.png")


# ---------------------------------------------------------------- figure 3
def fig_variability():
    var = read("uniprot_variants_v1.csv")
    frq = read("uniprot_variant_frequencies_v1.csv")
    if not var or not frq:
        skipped.append(("fig_03_variability.png", "uniprot_variants_v1.csv"))
        return
    panel = ["CYP3A4", "CYP3A5", "CYP2B6", "CYP2C9", "CYP2C19", "CYP2D6",
             "CYP1A2", "CES1", "CES2", "ABCB1", "NR1I2"]
    total = Counter(r["query_gene"] for r in var)
    clin = Counter(r["query_gene"] for r in var if r["clinical_significances"])
    panel = [g for g in panel if total.get(g)]

    freqs = defaultdict(list)
    for r in frq:
        if r["query_gene"] in panel:
            f = fnum(r["frequency"], -1)
            if f > 0:
                freqs[r["query_gene"]].append(f)

    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.6),
                             gridspec_kw={"width_ratios": [1.05, 1]})

    ax = axes[0]
    y = np.arange(len(panel))
    all_n = [total[g] for g in panel]
    clin_n = [clin[g] for g in panel]
    ax.barh(y, all_n, height=0.6, color="#cce3fd", label="all annotated variants")
    ax.barh(y, clin_n, height=0.6, color=SERIES[0], label="with a clinical significance")
    for i, (a, c) in enumerate(zip(all_n, clin_n)):
        ax.text(a + max(all_n) * 0.055, i, f"{a:,}", va="center", fontsize=6.5,
                color=TEXT_SECONDARY)
        if c:
            # a short dark bar cannot hold a white number, so the count moves out
            if c / max(all_n) > 0.08:
                ax.text(c / 2, i, f"{c}", va="center", ha="center", fontsize=6,
                        color="#ffffff")
            else:
                ax.text(c + max(all_n) * 0.012, i, f"{c}", va="center", fontsize=6,
                        color=SERIES[0])
    ax.set_yticks(y)
    ax.set_yticklabels(panel)
    ax.invert_yaxis()
    ax.set_xlabel("annotated natural variants (UniProt)")
    ax.grid(axis="x")
    ax.set_xlim(0, max(all_n) * 1.2)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, -0.19), ncol=2,
              columnspacing=1.2)
    ax.set_title("Variant load per enzyme and transporter", loc="left", pad=8)

    ax = axes[1]
    data = [freqs[g] for g in panel]
    bp = ax.boxplot(data, vert=False, widths=0.55, patch_artist=True,
                    flierprops=dict(marker="o", markersize=1.6,
                                    markerfacecolor=TEXT_SECONDARY,
                                    markeredgecolor="none", alpha=0.5),
                    medianprops=dict(color=SERIES[1], linewidth=1.4),
                    whiskerprops=dict(color="#9c9c9c", linewidth=0.7),
                    capprops=dict(color="#9c9c9c", linewidth=0.7))
    for b in bp["boxes"]:
        b.set(facecolor="#e8f1fd", edgecolor="#9dc8f7", linewidth=0.7)
    ax.set_xscale("log")
    ax.set_yticks(range(1, len(panel) + 1))
    ax.set_yticklabels(panel)
    ax.invert_yaxis()
    ax.set_xlabel("reported allele frequency (log scale)")
    ax.grid(axis="x")
    for i, g in enumerate(panel, start=1):
        n = len(freqs[g])
        ax.text(1.0, i, f" n={n}", transform=ax.get_yaxis_transform(),
                va="center", fontsize=6.2, color=TEXT_SECONDARY)
    ax.set_title("Where those variants sit in the population", loc="left", pad=8)

    caption(fig, y=-0.13, text="Left: every natural variant UniProt annotates for the protein, with the "
                 "subset carrying a clinical significance. Right: the reported allele "
                 "frequencies of those variants, pooled across 1000 Genomes, ExAC, TOPMed "
                 "and gnomAD as UniProt cites them; n is the number of variants with a "
                 "frequency on record. Frequencies from different reference panels are "
                 "pooled, so the spread, not any single value, is the point.")
    save(fig, "fig_03_variability.png")


# ---------------------------------------------------------------- figure 4
def fig_mechanism_chain():
    acts = read("chembl_pyrethroid_activities_v1.csv")
    cns = read("chembl_cns_drug_cyp_v1.csv")
    if not acts:
        skipped.append(("fig_04_mechanism_chain.png", "chembl_pyrethroid_activities_v1.csv"))
        return

    # Every assay record is kept as its own point. Averaging them would hide that
    # the same compound was measured several times, in two species, by two
    # different kinds of assay.
    pxr, cyp = [], []
    for r in acts:
        tgt = (r["target_pref_name"] or "") + " " + (r["assay_description"] or "")
        val, unit = fnum(r["standard_value"], -1), r["standard_units"]
        if val <= 0 or unit != "nM":
            continue
        um = val / 1000.0
        if re.search(r"group I member 2|NR1I2|pregnane", tgt, re.I):
            if re.search(r"rat pregnane|rPXR", tgt, re.I):
                species = "rat"
            elif re.search(r"human", tgt, re.I) or r["target_organism"] == "Homo sapiens":
                species = "human"
            else:
                species = "unstated"
            pxr.append((r["compound_name"], um, r["standard_type"], species))
        elif re.search(r"cytochrome p450|CYP", tgt, re.I):
            iso = "CYP3A4" if re.search(r"CYP ?3A4|P450 3A4", tgt, re.I) else "CYP"
            cyp.append((r["compound_name"], um, r["standard_type"], iso))

    fig, axes = plt.subplots(1, 3, figsize=(11.0, 3.4),
                             gridspec_kw={"width_ratios": [1.05, 0.85, 1.25]})

    SPECIES_STYLE = {"human": (SERIES[0], "o", "human PXR / NR1I2"),
                     "rat": ("#9dc8f7", "o", "rat PXR screen"),
                     "unstated": ("#c9c9c9", "o", "species not stated")}
    MEASURE_MARK = {"AC50": "D", "IC50": "s", "Potency": "o"}

    # panel 1 - PXR activation, one point per assay record
    ax = axes[0]
    comps = sorted({c for c, *_ in pxr})
    for i, c in enumerate(comps):
        pts = [p for p in pxr if p[0] == c]
        for _, um, measure, species in pts:
            colour, _, _ = SPECIES_STYLE[species]
            ax.plot(um, i, MEASURE_MARK.get(measure, "o"), markersize=5.2,
                    color=colour, markeredgecolor=SURFACE, markeredgewidth=0.7,
                    zorder=3)
        lo, hi = min(p[1] for p in pts), max(p[1] for p in pts)
        ax.plot([lo, hi], [i, i], color="#dcdcdc", linewidth=1.4, zorder=1)
        ax.text(hi * 1.18, i, f"n={len(pts)}", va="center", fontsize=6.2,
                color=TEXT_SECONDARY)
    ax.set_yticks(range(len(comps)))
    ax.set_yticklabels(comps)
    ax.set_ylim(-0.6, len(comps) - 0.4)
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlim(3, 160)
    ax.set_xlabel("activating concentration (uM, log)")
    ax.grid(axis="x")
    ax.set_title("1. Pyrethroids activate PXR", loc="left", pad=8)
    handles = [plt.Line2D([], [], marker="o", linestyle="", markersize=5,
                          color=SPECIES_STYLE[k][0], label=SPECIES_STYLE[k][2])
               for k in ("human", "rat", "unstated")
               if any(p[3] == k for p in pxr)]
    handles += [plt.Line2D([], [], marker=MEASURE_MARK[m], linestyle="", markersize=5,
                           color=TEXT_SECONDARY, label=m)
                for m in ("Potency", "AC50", "IC50")
                if any(p[2] == m for p in pxr)]
    ax.legend(handles=handles, loc="upper left", fontsize=6.2, handletextpad=0.4,
              bbox_to_anchor=(0.0, -0.22), ncol=2, columnspacing=1.0)

    # panel 2 - what the synergist does to CYP3A4
    ax = axes[1]
    keys = sorted({(c, m) for c, _, m, _ in cyp})
    for i, (c, m) in enumerate(keys):
        pts = [p for p in cyp if p[0] == c and p[2] == m]
        for _, um, _, _ in pts:
            ax.plot(um, i, MEASURE_MARK.get(m, "o"), markersize=5.6,
                    color=SERIES[1], markeredgecolor=SURFACE, markeredgewidth=0.7,
                    zorder=3)
        v = pts[0][1]
        ax.text(v * 1.25, i, f"{_sig3(v)} uM, n={len(pts)}", va="center", fontsize=6.3,
                color=TEXT_SECONDARY)
    ax.set_yticks(range(len(keys)))
    ax.set_yticklabels([f"{c}\n{m}" for c, m in keys])
    ax.set_ylim(-0.6, len(keys) - 0.4)
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlim(0.25, 16)
    ax.set_xlabel("concentration (uM, log)")
    ax.grid(axis="x")
    ax.set_title("2. The synergist acts on CYP3A4", loc="left", pad=8)

    # panel 3 - the psychotropic drugs that share those enzymes
    ax = axes[2]
    drugs = defaultdict(set)
    for r in (cns or []):
        d = (r.get("drug_pref_name") or "").title()
        iso = r.get("enzyme_name") or ""
        if d and iso and r.get("is_psychotropic") == "yes":
            drugs[d].add(iso)
    items = sorted(drugs.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:12]
    if items:
        ax.barh(range(len(items)), [len(v) for _, v in items], height=0.6,
                color=SERIES[2])
        for i, (d, v) in enumerate(items):
            txt = ", ".join(sorted(v))
            if len(txt) > 30:
                txt = txt[:28].rsplit(",", 1)[0] + ", ..."
            ax.text(len(v) + 0.12, i, txt, va="center", fontsize=6.2,
                    color=TEXT_SECONDARY)
        ax.set_yticks(range(len(items)))
        ax.set_yticklabels([d for d, _ in items])
        ax.invert_yaxis()
        ax.set_xlim(0, max(len(v) for _, v in items) + 4.2)
        ax.set_xlabel("metabolising enzymes on record")
    ax.grid(axis="x")
    ax.set_title("3. Psychotropic drugs on the same route", loc="left", pad=8)

    caption(fig, y=-0.20, text=
            "Each panel is one measured step of the proposed mechanism, on its own axis "
            "because the measures differ. Panels 1 and 2 plot every ChEMBL activity record "
            "as a point rather than an average, so repeat measurements and the spread "
            "between them stay visible; marker shape gives the kind of measurement and the "
            "two kinds are not comparable point for point. Panel 1 separates human from rat "
            "PXR assays: both species are on record for permethrin, deltamethrin and the "
            "synergist. Panel 3 counts curated metabolism records, not concentrations.")
    save(fig, "fig_04_mechanism_chain.png")


# ---------------------------------------------------------------- figure 5
def fig_integration_map():
    def n(name):
        rows = read(name)
        return len(rows) if rows else 0

    n_assay = n("chembl_pyrethroid_activities_v1.csv")
    n_ctd = n("ctd_gene_chemical_v4.csv")
    n_string = n("string_network_full_v1.tsv")
    n_kegg = n("kegg_gene_pathways_v1.csv")
    n_ot = n("opentargets_gene_disease_v1.csv")
    n_gwas = n("gwas_gene_associations_v1.csv")
    n_var = n("uniprot_variants_v1.csv")
    n_freq = len({r["variant_id"] for r in (read("uniprot_variant_frequencies_v1.csv") or [])})
    n_lit = n("europepmc_articles_v1.csv")

    # four columns, left to right; arrows only ever go to the next column, so
    # labels can sit in the gap between columns and cannot land on a box
    COLX = [0.075, 0.345, 0.620, 0.900]
    nodes = {
        "chem":   (0, 0.50, "Chemicals", "4 pyrethroids + 1 synergist", "INCB lists, KEGG, PubChem"),
        "assay":  (1, 0.80, "Assay activity", f"{n_assay:,} records", "ChEMBL"),
        "ctd":    (1, 0.46, "Chemical-gene interactions", f"{n_ctd:,} records", "CTD"),
        "lit":    (1, 0.12, "Published evidence", f"{n_lit:,} articles", "Europe PMC"),
        "geo":    (2, 0.80, "Blood transcriptome", "24 genes in MDD", "GEO GSE251778"),
        "string": (2, 0.46, "Protein network", f"{n_string:,} edges", "STRING v12.5"),
        "kegg":   (2, 0.12, "Pathways", f"{n_kegg:,} gene-pathway links", "KEGG, Reactome"),
        "ot":     (3, 0.86, "Disease association", f"{n_ot:,} records", "Open Targets"),
        "gwas":   (3, 0.57, "Trait association", f"{n_gwas:,} records", "GWAS Catalog"),
        "var":    (3, 0.24, "Variants", f"{n_var:,}, {n_freq:,} with frequency", "UniProt"),
    }
    edges = [
        ("chem", "assay", "compound\nid"),
        ("chem", "ctd", "CAS\nnumber"),
        ("chem", "lit", "compound\nname"),
        ("assay", "geo", "target\ngene"),
        ("ctd", "geo", "Entrez\nGeneID"),
        ("ctd", "string", "Entrez\nGeneID"),
        ("lit", "kegg", "PMID"),
        ("geo", "ot", "Ensembl\ngene ID"),
        ("geo", "gwas", "gene\nsymbol"),
        ("geo", "var", "UniProt\naccession"),
    ]

    W, H = 0.180, 0.175
    fig, ax = plt.subplots(figsize=(10.6, 4.9))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    pos = {}
    for key, (col, y, title, count, src) in nodes.items():
        x = COLX[col]
        hub = key == "geo"
        ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H,
                                    boxstyle="round,pad=0.006,rounding_size=0.014",
                                    linewidth=1.0,
                                    edgecolor=SERIES[0] if hub else "#ccdcef",
                                    facecolor="#e8f1fd" if hub else SURFACE, zorder=3))
        ax.text(x, y + 0.042, title, ha="center", va="center", fontsize=7.4,
                color=TEXT_PRIMARY, zorder=4,
                fontweight="semibold" if hub else "normal")
        ax.text(x, y + 0.008, count, ha="center", va="center", fontsize=7.0,
                color=TEXT_PRIMARY, zorder=4)
        ax.text(x, y - 0.045, src, ha="center", va="center", fontsize=6.3,
                color=SERIES[0] if hub else TEXT_SECONDARY, style="italic", zorder=4)
        pos[key] = (x, y)

    for a, b, key in edges:
        xa, ya = pos[a]
        xb, yb = pos[b]
        x0, x1 = xa + W / 2, xb - W / 2
        ax.add_patch(FancyArrowPatch((x0, ya), (x1, yb), arrowstyle="-|>",
                                     mutation_scale=8, linewidth=0.85,
                                     color="#bdbdbd", shrinkA=1, shrinkB=1,
                                     connectionstyle="arc3,rad=0.04", zorder=2))
        xm = (x0 + x1) / 2
        ym = ya + (yb - ya) * 0.5
        ax.text(xm, ym, key, ha="center", va="center", fontsize=5.9,
                color=TEXT_SECONDARY, zorder=5,
                bbox=dict(boxstyle="round,pad=0.16", facecolor=SURFACE, edgecolor="none"))

    for col, label in enumerate(["chemical layer", "exposure evidence",
                                 "molecular layer", "outcome and variability"]):
        ax.text(COLX[col], 0.985, " ".join(label.upper()), ha="center", va="center",
                fontsize=6.4, color=TEXT_SECONDARY)

    ax.set_title("How the databases are joined, and on which identifier",
                 loc="left", pad=6, fontsize=9.5, fontweight="semibold")
    caption(fig, y=0.02, text=
            "Each arrow is a join actually performed in this project, labelled with the "
            "identifier it was made on. Counts are the rows retrieved here, not the size of "
            "the source database. The blood transcriptome is the hub: every outcome layer "
            "hangs off it rather than off the chemicals, which is why the identifier used "
            "at each step matters.")
    save(fig, "fig_05_integration_map.png")


# ---------------------------------------------------------------- figure 6
def fig_literature_support():
    hits = read("europepmc_claim_hits_v1.csv")
    if not hits:
        skipped.append(("fig_06_literature_support.png", "europepmc_claim_hits_v1.csv"))
        return
    groups = defaultdict(list)
    for r in hits:
        groups[r["claim_group"]].append((r["claim"], inum(r["hit_count"], -1)))

    order = sorted(groups, key=lambda g: -max((v for _, v in groups[g]), default=0))
    fig, ax = plt.subplots(figsize=(8.8, max(3.2, 0.19 * sum(len(groups[g]) for g in order))))

    ypos, labels, vals, colors, seps = [], [], [], [], []
    y = 0
    for gi, g in enumerate(order):
        items = sorted(groups[g], key=lambda t: -t[1])
        for claim, v in items:
            ypos.append(y)
            labels.append(claim if len(claim) < 66 else claim[:64] + "...")
            vals.append(max(v, 0))
            colors.append(SERIES[gi % len(SERIES)])
            y += 1
        seps.append((y - 0.5, g))
        y += 0.8

    ax.barh(ypos, [max(v, 0.6) for v in vals], height=0.62, color=colors)
    for yy, v in zip(ypos, vals):
        ax.text(max(v, 0.6) * 1.15, yy, "0" if v == 0 else f"{v:,}", va="center",
                fontsize=6.2, color=TEXT_SECONDARY)
    ax.set_yticks(ypos)
    ax.set_yticklabels(labels, fontsize=6.3)
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlabel("indexed articles in Europe PMC (log scale)")
    ax.grid(axis="x")
    for yy, g in seps[:-1]:
        ax.axhline(yy + 0.4, color=GRID, linewidth=0.7)
    handles = [plt.Line2D([], [], color=SERIES[i % len(SERIES)], linewidth=5,
                          label=g.replace("_", " "))
               for i, g in enumerate(order)]
    ax.legend(handles=handles, loc="lower right", ncol=2)
    ax.set_title("How much published work stands behind each claim the report makes",
                 loc="left", pad=8)
    caption(fig, "One bar per claim, grouped by the kind of claim. A bar at zero means "
                 "Europe PMC indexes no article for that query, which is reported rather "
                 "than hidden. Hit counts measure how much has been written, not whether "
                 "the claim is true.")
    save(fig, "fig_06_literature_support.png")


# ---------------------------------------------------------------- figure 7
def fig_combination_axes():
    """How much measurement exists for each pair's shared clearance route.

    This figure has been wrong twice. It began as a matrix of five evidence
    axes, which went blank once PubChem gave every pair all five. It then
    became a bar ranked by the number of distinct assays, which contradicted
    the project's own rule: that count comes from PubChem alone, so it cannot
    be separated from PubChem's coverage, and attempt_log.md records the
    ranking as withdrawn.

    It now reports assay *coverage* and nothing else. Pairs are in
    alphabetical order so that no reading order implies a rank, and the bar
    length is what was measured, not how likely an interaction is.
    """
    cand = read("combination_candidates_v1.csv")
    if not cand:
        skipped.append(("fig_07_combination_axes.png", "combination_candidates_v1.csv"))
        return
    top = [r for r in cand
           if r["pair_type"] in ("pyrethroid_pyrethroid", "pyrethroid_synergist")]
    drug_pairs = [r for r in cand if r["pair_type"] == "pyrethroid_cns_drug"
                  and inum(r["evidence_axes_supported"]) >= 2]
    # alphabetical, reversed so the first pair sits at the top of the axis
    top.sort(key=lambda r: (r["compound_a"], r["compound_b"]), reverse=True)

    labels = [f"{r['compound_a']} + {r['compound_b']}" for r in top]
    vals = [inum(r["shared_cyp_distinct_assays"]) for r in top]
    is_syn = [r["pair_type"] == "pyrethroid_synergist" for r in top]
    colours = [SERIES[1] if syn else SERIES[0] for syn in is_syn]

    fig, ax = plt.subplots(figsize=(7.8, 0.34 * len(top) + 3.1))
    y = np.arange(len(top))
    ax.barh(y, vals, height=0.62, color=colours, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("distinct assays on a CYP isoform both partners have a "
                  "record on (endpoints pooled)")
    ax.set_xlim(0, max(vals) * 1.30 if vals else 1)
    ax.grid(axis="x", zorder=0)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)

    for i, r in enumerate(top):
        kind = ("literature" if "literature" in
                (r.get("shared_cyp_evidence_kind") or "") else "assay")
        ax.text(vals[i] + max(vals) * 0.02, i,
                f"{vals[i]}   CYP link: {kind}",
                va="center", fontsize=6.4, color=TEXT_PRIMARY)

    handles = [Patch(facecolor=SERIES[1], label="pyrethroid + synergist (piperonyl butoxide)"),
               Patch(facecolor=SERIES[0], label="pyrethroid + pyrethroid")]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.15),
              ncol=2, frameon=False, fontsize=7)

    ax.set_title("Assay coverage of each pair's shared clearance route",
                 loc="left", pad=10)
    lit_cells = sum(1 for r in top
                    if "literature" in (r.get("shared_cyp_evidence_kind") or ""))
    caption(fig, y=-0.055, text=
            "Pairs are in alphabetical order. This is a measure of coverage, not a "
            "ranking: the bar counts how many distinct assays happen to have measured "
            "a CYP isoform both partners have a record on, and that count comes from "
            "PubChem and ChEMBL alone, so it cannot be separated from what those two "
            "have tested. An earlier version of this figure ordered the pairs by this "
            "count; that ordering was withdrawn and is recorded in attempt_log.md. A "
            "longer bar means more has been measured, never that an interaction is "
            "more likely. The bar also pools endpoints: an inhibition record and a "
            "gene-expression record both count here, although they are different "
            "claims, so this figure cannot show that two compounds stand in the "
            "inhibitor-and-substrate relation the combination argument needs. For "
            "that split see pubchem_role_summary_v1.csv. For 5 of the 10 pairs the "
            "CYP link rests on indexed articles rather than an assay record, which is "
            "marked on the row. For the question of which pair is most likely to "
            f"interact, see the three-method comparison, where the answer is "
            f"method-dependent. A further {len(drug_pairs)} pyrethroid\u2013drug pairs "
            "each reach two axes and are listed in combination_candidates_v1.csv.")
    save(fig, "fig_07_combination_axes.png")


def main():
    fig_db_coverage()
    fig_psychiatric_landscape()
    fig_variability()
    fig_mechanism_chain()
    fig_integration_map()
    fig_literature_support()
    fig_combination_axes()

    with open("report_figures_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# Report figures log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- matplotlib: {matplotlib.__version__}\n")
        f.write(f"- figures built: {len(built)}\n\n")
        f.write("## Built\n\n")
        for b in built:
            f.write(f"- `{b}`\n")
        f.write("\n## Skipped, input not collected yet\n\n")
        if skipped:
            for name, src in skipped:
                f.write(f"- `{name}` needs `{src}`\n")
        else:
            f.write("None.\n")
        f.write("\n## Design rules applied\n\n")
        f.write("- Magnitude is encoded with one blue hue, light to dark; identity uses the "
                "categorical slots in fixed order.\n")
        f.write("- No figure carries two y-scales. Measures with different units are put in "
                "separate panels (figure 4).\n")
        f.write("- Absence is drawn, not dropped: a grey cell means the database holds no "
                "record, and a zero bar stays in figure 6.\n")
        f.write("- Every figure is a static PNG for print, so there is no hover layer and "
                "one colour mode; axis and direct labels stand in for a table view.\n")

    print(f"\nbuilt={len(built)} skipped={len(skipped)}")


if __name__ == "__main__":
    main()
