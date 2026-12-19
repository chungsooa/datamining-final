# Docking: two enzymes, same procedure

Engine: AutoDock Vina v1.2.5. Exhaustiveness 16, 9 modes, seeds [1, 2, 3]. Receptor rigid, ligand flexible. Written by `experiment/run_docking_v1.py`.


## Re-docking check

| enzyme | PDB | seed | top pose RMSD (A) | closest pose RMSD (A) | rank of closest | top pose under 2 A |
|---|---|---|---|---|---|---|
| CYP3A4 | 3NXU | 1 | 5.81 | 1.77 | 8 | no |
| CYP3A4 | 3NXU | 2 | 5.79 | 1.78 | 5 | no |
| CYP3A4 | 3NXU | 3 | 5.79 | 1.05 | 8 | no |
| CYP2C19 | 4GQS | 1 | 0.69 | 0.69 | 1 | yes |
| CYP2C19 | 4GQS | 2 | 0.69 | 0.69 | 1 | yes |
| CYP2C19 | 4GQS | 3 | 0.69 | 0.69 | 1 | yes |

- **CYP3A4**: the top-scored pose is within 2 A of the crystal pose in 0 of 3 runs, and some pose in the returned set is within 2 A in 3 of 3.
- **CYP2C19**: the top-scored pose is within 2 A of the crystal pose in 3 of 3 runs, and some pose in the returned set is within 2 A in 3 of 3.

RMSD is computed over heavy atoms matched by file order, with no symmetry correction, so a ring flip that leaves the molecule in place still counts as a deviation. These values are an upper bound.

## Mean score per ligand, by enzyme

| enzyme | ligand | role | mean best affinity (kcal/mol) | SD across 3 seeds | spread |
|---|---|---|---|---|---|
| CYP3A4 | permethrin | study compound | -9.08 | 0.387 | 0.94 |
| CYP3A4 | deltamethrin | study compound | -9.03 | 0.031 | 0.08 |
| CYP3A4 | bifenthrin | study compound | -10.12 | 0.078 | 0.17 |
| CYP3A4 | piperonyl butoxide | study compound | -7.03 | 0.074 | 0.18 |
| CYP3A4 | prallethrin | study compound | -8.19 | 0.009 | 0.02 |
| CYP3A4 | ketoconazole | positive control | -10.45 | 0.054 | 0.13 |
| CYP3A4 | ticlopidine | positive control | -7.93 | 0.009 | 0.02 |
| CYP3A4 | D-glucose | negative control | -5.28 | 0.004 | 0.01 |
| CYP2C19 | permethrin | study compound | -10.12 | 0.012 | 0.03 |
| CYP2C19 | deltamethrin | study compound | -9.84 | 0.031 | 0.07 |
| CYP2C19 | bifenthrin | study compound | -10.32 | 0.009 | 0.02 |
| CYP2C19 | piperonyl butoxide | study compound | -6.93 | 0.044 | 0.11 |
| CYP2C19 | prallethrin | study compound | -8.67 | 0.013 | 0.03 |
| CYP2C19 | ketoconazole | positive control | -10.16 | 0.012 | 0.03 |
| CYP2C19 | ticlopidine | positive control | -7.85 | 0.014 | 0.03 |
| CYP2C19 | D-glucose | negative control | -5.31 | 0.146 | 0.33 |

## Self-check

| check | expected | found |
|---|---|---|
| production runs | 2 enzymes x 8 ligands x 3 seeds = 48 | 48 |
| re-docking runs | 6 | 6 |
| largest spread across seeds | under 1.0 kcal/mol is steady | 0.94 kcal/mol |
| CYP3A4: positive control scores below the negative control | yes | yes (-10.45 vs -5.28) |
| CYP2C19: positive control scores below the negative control | yes | yes (-7.85 vs -5.31) |

## Caveats that must reach the report

1. **The two enzymes may not be compared with each other.** Different structures, different box volumes, different resolutions. AutoDock Vina's score is not calibrated across targets, so the only comparison this run supports is between compounds inside one enzyme.
2. **A docking score is a prediction, not a measurement.** Everywhere else in this report, *measured* means a value somebody recorded from an experiment. These numbers are computed here, and the verb for them is *predicted*. They belong with the hypothesis, not with the evidence.
3. **Three seeds measure the search, not the chemistry.** The spread between seeds says how stable the number is under the stochastic search. It is not an experimental error bar and does not become one by being plotted as one.
4. **The receptor is rigid and the haem iron is an ordinary atom.** Azole inhibitors such as ketoconazole bind CYP3A4 by coordinating that iron, which this scoring function does not model, so the positive control is scored for shape and contact rather than for the bond that makes it potent.
5. **The permethrin entry carries no stereochemistry** (PubChem CID 40326), so these runs cannot distinguish cis- from trans-permethrin, which PMID 29537356 reports take different clearance routes in human liver.
6. **One decoy is a weak negative control.** D-glucose was not tested against either enzyme by anyone; it is included as a floor for the score.
