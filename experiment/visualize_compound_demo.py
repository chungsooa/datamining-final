"""Create illustrative neurotoxicity exposure-analysis plots.

The bundled demo data are synthetic and only show how to read the plots.
For real analysis, place the input CSVs described in
compound_neurotoxicity_analysis.py under data/ and run that analysis script.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch
import numpy as np


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "visualization_examples"
OUT.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 10, "figure.dpi": 130, "savefig.dpi": 180})


def paired_change_bubble():
    # Synthetic mean after-before changes and paired sample counts.
    features = ["MAPK1 activity", "BDNF expression", "CASP3 activity",
                "TNF expression", "GSK3B activity", "SYN1 expression"]
    exposure = ["Compound A", "Compound A", "Compound A", "Mixture A+B", "Mixture A+B", "Mixture A+B"]
    change = [0.82, -0.64, 0.48, 0.71, 0.35, -0.52]
    n = [8, 8, 7, 9, 9, 8]
    y = np.arange(len(features))
    colors = ["#2878B5" if x == "Compound A" else "#D9534F" for x in exposure]
    sizes = np.array(n) * 35
    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.axvline(0, color="#555555", lw=1, ls="--")
    ax.scatter(change, y, s=sizes, c=colors, edgecolor="black", linewidth=.6, alpha=.85)
    for x, yy, nn in zip(change, y, n):
        ax.annotate(f"n={nn}", (x, yy), xytext=(0, 12), textcoords="offset points",
                    ha="center", fontsize=8)
    ax.set_yticks(y, features)
    ax.invert_yaxis()
    ax.set_xlabel("Mean paired change (after − before; example assay scale)")
    ax.set_title("Example: molecular changes after compound exposure")
    ax.grid(axis="x", alpha=.2)
    ax.legend(handles=[Line2D([0], [0], marker="o", color="w", label="Compound A",
                              markerfacecolor="#2878B5", markeredgecolor="black", markersize=9),
                       Line2D([0], [0], marker="o", color="w", label="Mixture A+B",
                              markerfacecolor="#D9534F", markeredgecolor="black", markersize=9)],
              title="Exposure", loc="lower right")
    fig.text(.01, .01, "Bubble area indicates paired sample count. Synthetic illustration, not experimental data.",
             color="#555555", fontsize=8)
    fig.tight_layout(rect=(0, .04, 1, 1))
    fig.savefig(OUT / "01_paired_change_bubble.png", bbox_inches="tight")
    plt.close(fig)


def assay_status_bubble():
    chemicals = ["Compound A", "Compound B", "Mixture component C"]
    targets = ["MAPK1", "GSK3B", "ACHE", "DRD2", "CASP3", "BDNF pathway target"]
    # Status matrix is categorical; confidence controls bubble size. None=missing.
    matrix = [
        [("Active", .92), ("Active", .80), ("Inactive", .85), ("Inconclusive", .42), (None, 0), ("Active", .62)],
        [("Active", .72), ("Inactive", .88), (None, 0), ("Active", .66), ("Inconclusive", .35), (None, 0)],
        [("Inconclusive", .40), ("Active", .74), ("Inactive", .91), (None, 0), ("Active", .81), ("Inconclusive", .48)],
    ]
    palette = {"Active": "#D9534F", "Inactive": "#4C9F70",
               "Inconclusive": "#E5A823", "Missing": "#B8BEC5"}
    fig, ax = plt.subplots(figsize=(9.3, 5.3))
    for ci, chem in enumerate(chemicals):
        for ti, target in enumerate(targets):
            status, confidence = matrix[ci][ti]
            status = status or "Missing"
            if status == "Missing":
                # A faint x marks missing assay coverage; it is not an inactive result.
                ax.scatter(ci, ti, marker="x", s=36, c=palette[status], linewidth=1.4)
            else:
                ax.scatter(ci, ti, s=35 + confidence * 350, c=palette[status],
                           edgecolor="black", linewidth=.5, alpha=.88)
                ax.annotate(f"{confidence:.2f}", (ci, ti), ha="center", va="center",
                            fontsize=7, color="white" if confidence > .55 else "black")
    ax.set_xticks(range(len(chemicals)), chemicals, rotation=18, ha="right")
    ax.set_yticks(range(len(targets)), targets)
    ax.invert_yaxis()
    ax.set_xlim(-.5, len(chemicals) - .5)
    ax.set_ylim(len(targets) - .5, -.5)
    ax.set_title("Example: assay status and evidence confidence")
    ax.set_xlabel("Chemical (bubble size = confidence; label = confidence score)")
    ax.grid(alpha=.16)
    handles = [Line2D([0], [0], marker="o", color="w", label=label,
                      markerfacecolor=color, markeredgecolor="black", markersize=9)
               for label, color in palette.items() if label != "Missing"]
    handles.append(Line2D([0], [0], marker="x", color=palette["Missing"],
                          label="Missing / not tested", linestyle="None", markersize=8))
    ax.legend(handles=handles, title="Assay status", bbox_to_anchor=(1.02, 1), loc="upper left")
    fig.text(.01, .01, "Missing means no result was available; it must not be read as inactive. Synthetic illustration.",
             color="#555555", fontsize=8)
    fig.tight_layout(rect=(0, .04, .83, 1))
    fig.savefig(OUT / "02_assay_status_confidence.png", bbox_inches="tight")
    plt.close(fig)


def network_diagram():
    # Manually arranged illustrative network. Arrows encode direction only when
    # the edge label is specified by the evidence table.
    nodes = {
        "E1\nExposure": (0.05, .58, "#666666"),
        "Compound A": (.22, .78, "#E69F00"), "Compound B": (.22, .35, "#E69F00"),
        "MAPK1": (.43, .82, "#56B4E9"), "GSK3B": (.43, .57, "#56B4E9"),
        "ACHE": (.43, .28, "#56B4E9"),
        "MAPK signaling": (.66, .78, "#009E73"), "Synaptic function": (.66, .42, "#009E73"),
        "AOP: neuronal\ncell injury": (.89, .66, "#CC79A7"),
        "AOP: impaired\nneurotransmission": (.89, .30, "#CC79A7"),
    }
    edges = [
        ("E1\nExposure", "Compound A", "contains"), ("E1\nExposure", "Compound B", "contains"),
        ("Compound A", "MAPK1", "active evidence"), ("Compound A", "GSK3B", "active evidence"),
        ("Compound B", "GSK3B", "inconclusive"), ("Compound B", "ACHE", "active evidence"),
        ("MAPK1", "MAPK signaling", "activates"), ("GSK3B", "MAPK signaling", "modulates"),
        ("GSK3B", "Synaptic function", "inhibits"), ("ACHE", "Synaptic function", "inhibits"),
        ("MAPK signaling", "AOP: neuronal\ncell injury", "supports AOP link"),
        ("Synaptic function", "AOP: impaired\nneurotransmission", "supports AOP link"),
    ]
    fig, ax = plt.subplots(figsize=(13, 6.7))
    for source, target, label in edges:
        x1, y1, _ = nodes[source]; x2, y2, _ = nodes[target]
        arrow = FancyArrowPatch((x1 + .055, y1), (x2 - .065, y2), arrowstyle="-|>",
                                mutation_scale=12, color="#737373", linewidth=1.25,
                                connectionstyle="arc3,rad=0.04", zorder=1)
        ax.add_patch(arrow)
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 + .025
        ax.text(mx, my, label, fontsize=7, color="#444444", ha="center",
                bbox={"facecolor": "white", "edgecolor": "none", "alpha": .8, "pad": 1}, zorder=3)
    for label, (x, y, color) in nodes.items():
        ax.text(x, y, label, ha="center", va="center", fontsize=9,
                bbox={"boxstyle": "round,pad=.55", "facecolor": color,
                      "edgecolor": "#333333", "linewidth": .8, "alpha": .95}, zorder=2,
                color="white" if color in {"#666666", "#009E73"} else "black")
    ax.text(.05, .98, "EXPOSURE", ha="center", weight="bold", color="#555555")
    ax.text(.22, .98, "MIXTURE COMPONENTS", ha="center", weight="bold", color="#555555")
    ax.text(.43, .98, "MOLECULAR TARGETS", ha="center", weight="bold", color="#555555")
    ax.text(.66, .98, "PATHWAYS", ha="center", weight="bold", color="#555555")
    ax.text(.89, .98, "ADVERSE OUTCOMES / AOP", ha="center", weight="bold", color="#555555")
    ax.set_title("Example relationship map: mixture → targets → pathways → neurotoxicity AOP", pad=24)
    ax.set_xlim(-.05, 1.02); ax.set_ylim(.12, 1.03); ax.axis("off")
    fig.text(.01, .01, "Illustrative edges only. In a real graph, labels and confidence must come from cited source records.",
             color="#555555", fontsize=8)
    fig.tight_layout(rect=(0, .04, 1, .97))
    fig.savefig(OUT / "03_mixture_target_pathway_aop_network.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    paired_change_bubble()
    assay_status_bubble()
    network_diagram()
    print(f"Synthetic visualization examples saved in: {OUT}")
