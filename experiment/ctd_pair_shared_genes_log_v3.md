# CTD pair shared genes log v3

- date: 2026-12-20
- source: `ctd_chemical_first_v4.csv` (14234 rows)
- pairs: 10  |  pair x shared panel gene rows: 39
- study panel size: 45 genes; GSE251778 DE genes: 59

## CTD genes per compound

| Compound | CTD genes | In study panel |
|---|---|---|
| permethrin | 2264 | 18 |
| deltamethrin | 9330 | 28 |
| bifenthrin | 207 | 4 |
| prallethrin | 15 | 1 |
| piperonyl butoxide | 470 | 7 |

## Shared genes per pair

| A | B | All | Panel | GSE251778 | Psychiatric |
|---|---|---|---|---|---|
| permethrin | deltamethrin | 1296 | 14 | 2 | 14 |
| permethrin | piperonyl butoxide | 124 | 7 | 0 | 7 |
| deltamethrin | piperonyl butoxide | 290 | 5 | 0 | 5 |
| permethrin | bifenthrin | 89 | 4 | 1 | 4 |
| deltamethrin | bifenthrin | 132 | 3 | 1 | 3 |
| bifenthrin | piperonyl butoxide | 33 | 2 | 0 | 2 |
| permethrin | prallethrin | 13 | 1 | 0 | 1 |
| deltamethrin | prallethrin | 6 | 1 | 0 | 1 |
| bifenthrin | prallethrin | 9 | 1 | 0 | 1 |
| prallethrin | piperonyl butoxide | 4 | 1 | 0 | 1 |

## Checks

| Check | Result |
|---|---|
| all five compounds present in CTD export | PASS |
| every pair has a row | PASS |
| shared count never exceeds either compound's gene count | PASS |
| CTD chemical names outside the five | none |

## Caveats that must reach the report

- A shared CTD gene means both compounds have a curated interaction with that gene somewhere in the literature. It does not mean the two were tested together, and it does not mean the interactions point the same way. `actions_a` and `actions_b` in the long table hold the direction CTD recorded for each side.
- CTD coverage is very uneven: deltamethrin has 9330 genes and prallethrin has 15. A pair involving prallethrin therefore shares few genes because prallethrin is under-studied, not because the compounds are unrelated. Shared-gene counts must not be read as a measure of mechanistic similarity.
- 26 of 39 pair-gene rows rest on a single PubMed ID on at least one side. Those are single reports.
- Rows include non-human organisms. CTD's `organism` field is kept in the source export and the species must be checked before any human claim.
