# Combination candidates log v1

- date: 2026-12-17
- pairs evaluated: 58
- compounds activating PXR in a ChEMBL assay: deltamethrin, permethrin, piperonyl butoxide
- compounds with a CYP/esterase assay link: piperonyl butoxide
- compounds with a CYP link from indexed literature only (>= 3 articles): bifenthrin, deltamethrin, permethrin, prallethrin
- nervous-system drugs with a curated CYP record: 12

## Pairs by number of supported evidence axes

| Axes | Pairs |
|---|---|
| 5 | 3 |
| 4 | 6 |
| 3 | 1 |
| 2 | 28 |
| 1 | 20 |

## Top candidates

| A | B | Type | Axes | Shared CYP | Shared genes |
|---|---|---|---|---|---|
| permethrin | deltamethrin | pyrethroid_pyrethroid | 5 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 14 |
| deltamethrin | piperonyl butoxide | pyrethroid_synergist | 5 | CYP3A4 | 5 |
| permethrin | piperonyl butoxide | pyrethroid_synergist | 5 | CYP3A4 | 7 |
| bifenthrin | prallethrin | pyrethroid_pyrethroid | 4 | CYP2B6 | 1 |
| deltamethrin | bifenthrin | pyrethroid_pyrethroid | 4 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 3 |
| deltamethrin | prallethrin | pyrethroid_pyrethroid | 4 | CYP2B6 | 1 |
| permethrin | bifenthrin | pyrethroid_pyrethroid | 4 | CYP1A2; CYP2B6; CYP2C19; CYP2C9; CYP2D6; CYP3A4 | 4 |
| permethrin | prallethrin | pyrethroid_pyrethroid | 4 | CYP2B6 | 1 |
| bifenthrin | piperonyl butoxide | pyrethroid_synergist | 4 | CYP3A4 | 2 |
| prallethrin | piperonyl butoxide | pyrethroid_synergist | 3 | - | 1 |

## Caveats that must reach the report

- PXR activation records exist against human PXR for all three activators (permethrin 4 records, piperonyl butoxide 2, deltamethrin 1), plus a human NR1I2 binding AC50 for permethrin. Separate rat PXR records also exist. The `organism_note` column in `compound_enzyme_links_v1.csv` says which is which, and a rat record must not be reported as a human one.
- Axis B counts a shared CYP isoform from either an assay record or at least 3 indexed Europe PMC articles for the compound-isoform claim. Among these five compounds only piperonyl butoxide has CYP assay records, so the pyrethroid side of axis B is literature. An article count is a measure of how much has been published, not of how fast an enzyme turns a compound over. The `shared_cyp_evidence_kind` column marks each link, and a link marked `literature` must be reported as reported, never as measured here.
- qHTS `Potency` and enzyme-assay `IC50` are different measures. They are kept in separate columns and must not be plotted on one axis.
- PXR activation raises CYP3A4 while piperonyl butoxide inhibits it. The two effects oppose each other, so the net direction of a mixture depends on exposure order and ratio. The table scores shared mechanism, not direction.
- CTD coverage per compound is very uneven (deltamethrin 9,330 genes, prallethrin 15). A prallethrin pair can reach four axes on a single shared gene. Read `ctd_shared_gene_count` alongside the axis count, never the axis count alone.
- Pairs are scored by how many independent evidence axes exist, not by effect size. A high count means several databases point at the same mechanism, not that synergy has been measured.

## Sources not yet collected

- `pubchem_cyp_assays_v1.csv`
