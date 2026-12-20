"""The five study compounds drawn as 2D structures, for the repository only.

This figure is **not** in the report and is not referenced by `skill/`. It is
reference material for a reader of the repository who wants to see what the
five compounds are, and it exists because one structural feature explains the
split this project kept running into: piperonyl butoxide carries a
methylenedioxyphenyl group and the four pyrethroids do not.

What the highlight means, and what it does not:

- The methylenedioxyphenyl (benzodioxole) group is the classic cytochrome
  P450 inhibition motif. Its methylene carbon is oxidised by the enzyme into
  a carbene that stays bound to the haem iron, which takes the enzyme out of
  service. That is textbook chemistry, cited below, not a result of this
  project.
- It is consistent with this project's own measurements: on CYP3A4
  inhibition endpoints, piperonyl butoxide is Active 7 of 7 times while
  permethrin is Active 0 of 4 (`data/pubchem_assay_roles_v1.csv`).
- It does NOT show that the four pyrethroids are substrates of CYP3A4.
  Nothing in this project measured that; the evidence for it is Europe PMC
  indexing, which counts papers, not experiments. A structure drawing cannot
  settle it either.

Input (../data): docking_inputs_v1.csv (the SMILES used for the docking)
Output (cwd): structures_2d_v1.png
"""

import csv
import io
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from rdkit import Chem
from rdkit.Chem import Draw, rdDepictor
from rdkit.Chem.Draw import rdMolDraw2D

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
OUT = "structures_2d_v1.png"

# the five study compounds, in the order the report names them
COMPOUNDS = ["permethrin", "deltamethrin", "bifenthrin", "prallethrin",
             "piperonyl butoxide"]

# the inhibition motif, as a substructure: a benzene ring fused to a
# five-membered ring of O-CH2-O
MDP = "c1cc2c(cc1)OCO2"

HIGHLIGHT = (0.96, 0.45, 0.19)        # the orange this project uses for CYP
SURFACE = "#ffffff"
TEXT_PRIMARY = "#191919"
TEXT_SECONDARY = "#6c6a68"
# a fixed constant: a date worked out at render time changes the bytes daily
RETRIEVED = "2026-12-19"
PANEL_W, PANEL_H = 420, 330


def read_smiles():
    out = {}
    path = os.path.join(DATA, "docking_inputs_v1.csv")
    with open(path, encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            out[row["ligand"]] = (row["smiles"], row["molecular_formula"],
                                  row["pubchem_cid"])
    return out


def draw():
    smiles = read_smiles()
    missing = [c for c in COMPOUNDS if c not in smiles]
    if missing:
        print(f"FAIL: no SMILES for {', '.join(missing)} in "
              f"data/docking_inputs_v1.csv")
        return 1

    pattern = Chem.MolFromSmarts(MDP)
    mols, legends, highlights = [], [], []
    found = []
    for name in COMPOUNDS:
        smi, formula, cid = smiles[name]
        mol = Chem.MolFromSmiles(smi)
        if mol is None:
            print(f"FAIL: RDKit could not read the SMILES for {name}")
            return 1
        # CoordGen gives the same drawing every run for a given RDKit, and
        # draws fused rings the way a chemist would
        rdDepictor.SetPreferCoordGen(True)
        rdDepictor.Compute2DCoords(mol)
        match = mol.GetSubstructMatch(pattern)
        mols.append(mol)
        highlights.append(list(match))
        if match:
            found.append(name)
        legends.append(f"{name}   {formula}   CID {cid}")
        print(f"  {name:<20} {formula:<14} "
              f"{'MDP group found' if match else 'no MDP group'}")

    drawer = rdMolDraw2D.MolDraw2DCairo(PANEL_W * 3, PANEL_H * 2,
                                        PANEL_W, PANEL_H)
    opts = drawer.drawOptions()
    opts.legendFontSize = 18
    opts.setHighlightColour(HIGHLIGHT)
    opts.highlightBondWidthMultiplier = 16
    drawer.DrawMolecules(mols, legends=legends, highlightAtoms=highlights)
    drawer.FinishDrawing()
    grid = plt.imread(io.BytesIO(drawer.GetDrawingText()), format="png")

    fig, ax = plt.subplots(figsize=(9.0, 5.6))
    fig.patch.set_facecolor(SURFACE)
    ax.imshow(grid)
    ax.set_axis_off()
    ax.set_title("The five study compounds, and the one group that is not "
                 "shared", fontsize=13, fontweight="bold", loc="left",
                 color=TEXT_PRIMARY, pad=12)
    names = " and ".join(found) if found else "none of them"
    caption = (
        f"The methylenedioxyphenyl group is picked out in orange, and it is "
        f"on {names}. That group is the classic cytochrome P450 inhibition "
        f"motif: the enzyme oxidises its methylene carbon into a carbene "
        f"that stays on the haem iron. The four pyrethroids carry an ester "
        f"instead. This drawing shows a difference in structure, not a "
        f"measurement: it does not show that the pyrethroids are substrates, "
        f"which nothing in this project measured. Not a report figure - "
        f"repository reference only. Source: the SMILES used for the "
        f"docking, data/docking_inputs_v1.csv, retrieved {RETRIEVED}.")
    fig.text(0.012, 0.145, caption, fontsize=7.6, color=TEXT_SECONDARY,
             wrap=True, ha="left", va="top")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.17)
    fig.savefig(OUT, dpi=200, facecolor=SURFACE, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {OUT}")
    return 0


def main():
    if os.path.exists(OUT) and "--overwrite" not in sys.argv:
        print(f"STOP: {OUT} already exists; refusing to overwrite.")
        return 0
    return draw()


if __name__ == "__main__":
    raise SystemExit(main())
