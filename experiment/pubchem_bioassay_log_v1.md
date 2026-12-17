# PubChem BioAssay collection log v1

- date: 2026-12-17
- endpoints: `https://pubchem.ncbi.nlm.nih.gov/rest/pug/`, `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/`
- failed requests: 0

## Gene identifiers resolved through E-utilities

| Symbol | Entrez GeneID |
|---|---|
| ABCB1 | 5243 |
| CES1 | 1066 |
| CYP1A2 | 1544 |
| CYP2B6 | 1555 |
| CYP2C9 | 1559 |
| CYP2D6 | 1565 |
| CYP2E1 | 1571 |
| CYP3A4 | 1576 |
| CYP3A5 | 1577 |
| NR1I2 | 8856 |
| NR1I3 | 9970 |

**Not resolved to exactly one id** (left out of the panel join rather than guessed):

- CYP2C19: ['1557', '1563']
- CES2: ['8824', '1067']

## Compounds and record counts

| Compound | CID | Assay records | ADME-panel records | Panel targets hit |
|---|---|---|---|---|
| permethrin | 40326 | 2777 | 70 | ABCB1, CYP1A2, CYP2B6, CYP2C9, CYP2D6, CYP2E1, CYP3A4, CYP3A5, NR1I2, NR1I3 |
| deltamethrin | 40585 | 1756 | 39 | CYP1A2, CYP2C9, CYP2D6, CYP3A4, NR1I2, NR1I3 |
| bifenthrin | 6442842 | 1845 | 61 | ABCB1, CYP1A2, CYP2B6, CYP2C9, CYP2D6, CYP2E1, CYP3A4, CYP3A5, NR1I2, NR1I3 |
| prallethrin | 9839306 | 1148 | 46 | ABCB1, CYP1A2, CYP2B6, CYP2C9, CYP2D6, CYP2E1, CYP3A4, CYP3A5, NR1I2, NR1I3 |
| piperonyl butoxide | 5794 | 2209 | 76 | ABCB1, CYP1A2, CYP2B6, CYP2C9, CYP2D6, CYP2E1, CYP3A4, CYP3A5, NR1I2, NR1I3 |

## Rows written

| File | Rows |
|---|---|
| `pubchem_assaysummary_v1.csv` | 9735 |
| `pubchem_human_targets_v1.csv` | 5578 |
| `pubchem_cyp_assays_v1.csv` | 292 |
| `pubchem_activity_summary_v1.csv` | 46 |

## Checks

| Check | Result |
|---|---|
| every compound resolved to a CID | PASS |
| every panel row carries a resolved gene symbol | PASS |
| no request failed | PASS |
| compounds with no ADME-panel record | none |

## Caveats that must reach the report

- 292 panel records were found and 168 of them are scored Active. An `Inactive` record is a result, not a missing one: it says the compound was tested against that target and did not act at the concentrations used. Report both counts; quoting only the actives would overstate the link.
- `Activity Value [uM]` collapses several kinds of measurement (IC50, EC50, AC50, Potency) into one column. The `activity_name` column says which, and values of different kinds must not be averaged or plotted on one scale.
- A PubChem assay record is a screening result deposited by a laboratory, not a curated conclusion. Several records for one compound and target can disagree. Report the spread in `pubchem_activity_summary_v1.csv`, not a single number.
- Where a name search returned more than one CID, the first was used. `pubchem_cid_map_v1.csv` records how many there were, because stereoisomers of a pyrethroid differ in potency.
- Many assays are run in a cell line or with recombinant enzyme. That is not the same as a measurement in a person, and the report must not read a screening concentration as an exposure level.
