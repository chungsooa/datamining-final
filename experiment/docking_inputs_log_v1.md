# Docking inputs

Written by `experiment/prepare_docking_inputs_v1.py`.

## Structures

| enzyme | PDB | resolution (A) | co-crystal ligand | receptor atoms | ligand atoms | box centre (x, y, z) | box edge (A) |
|---|---|---|---|---|---|---|---|
| CYP3A4 | 3NXU | 2.00 | RIT (ritonavir) | 3721 | 50 | 36.686, -15.694, 29.691 | 24 |
| CYP2C19 | 4GQS | 2.87 | 0XV ((2-methyl-1-benzofuran-3-yl)(4-hydroxy-3,5-dimethylphenyl)methanone) | 3778 | 21 | -80.543, 22.473, -43.355 | 22 |

Chain A in both. Waters, DMSO and glycerol removed; the haem kept, because it forms the floor of the active site and a box without it is not the site. Polar hydrogens added at pH 7.4 by Open Babel.

## Why two enzymes

CYP3A4 is the enzyme the rest of this report is built around. CYP2C19 is here because Hedges et al., 2019 (Xenobiotica, PMID 29779438) measured the highest intrinsic clearance of permethrin and deltamethrin at CYP2C19 rather than CYP3A4. If the pattern across compounds only appears at the enzyme this project chose first, that is worth knowing.

## Controls

| ligand | role | for | evidence | PMID |
|---|---|---|---|---|
| ketoconazole | positive control | CYP3A4 | most potent inhibitor of midazolam alpha-hydroxylation in human liver microsomes, IC50 0.12 uM | 10563513 |
| ticlopidine | positive control | CYP2C19 | potent inhibitor of CYP2C19 in human liver microsomes, Ki 3.7 uM; weak on CYP2C9, Ki 38.8 uM | 9390115 |
| D-glucose | negative control | both | hydrophilic sugar with no reported inhibition of either enzyme; included as a floor for the score, not as a measured non-binder | NA |

The negative control is a floor, not a measured non-binder: no assay in this project tested D-glucose against either enzyme. One decoy is a weak negative control and the report says so.

## Caveats that must reach the report

1. The PubChem entry for permethrin (CID 40326) carries no stereochemistry, so the docked molecule is not cis- or trans-permethrin. PMID 29537356 reports that the human clearance route differs between the two isomers, so this run cannot speak to that difference.
2. A conformer built from SMILES is one low-energy structure, not the bound conformation, and the receptor is held rigid. Both approximations favour ligands that fit the crystal conformation of the site.
3. The haem iron is treated as an ordinary atom type by AutoDock Vina. Coordination to the iron, which is how azole inhibitors such as ketoconazole actually bind CYP3A4, is not modelled.
