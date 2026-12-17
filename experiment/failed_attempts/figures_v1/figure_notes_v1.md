# Figure notes v1

## Validation

| Check | Result | Value |
|---|---|---|
| Figure D nodes | PASS | 24 |
| Figure D internal edges | PASS | 25 |
| Figure E filled cells | PASS | 34; expected 34 |
| Figure F NR4A2 edges/nodes | PASS | 16 / 11 |
| Figure F SCN3B edges/nodes | PASS | 55 / 11 |
| Figure F NR1I2 edges/nodes | PASS | 28 / 11 |
| Figure F FOSB edges/nodes | PASS | 48 / 11 |

## Figure D
STRING functional-association edges connect the 24 GEO genes at score >= 0.700. Y-linked genes form one module (sex confound); FOSB, FOSL1, EGR3, NR4A2 form one immediate-early-gene module; 12 genes have no edge.

## Figure E
The matrix marks genes by their KEGG pathway membership. Neuro-related KEGG pathways exist only for a few genes.

## Figure F
Each panel shows one seed and its STRING neighbors from the supplied file. The NR1I2 seed network contains CYP3A4, CYP2B6, CYP2C9, ABCB1 if present in the file.
