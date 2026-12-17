# ChEMBL query log v1

- date: 2026-12-17
- endpoint: https://www.ebi.ac.uk/chembl/api/data

## Compound lookup

| Compound | ChEMBL | Exact name match |
|---|---|---|
| Prallethrin | not found | no |
| Permethrin | CHEMBL1525 | yes |
| Piperonyl butoxide | CHEMBL1201131 | yes |
| Deltamethrin | CHEMBL1593566 | yes |
| Bifenthrin | CHEMBL2227975 | yes |

## Activities

- rows: 495
- human-target rows: 103
- CYP/esterase-related rows: 10
- Permethrin (CHEMBL1525): 180
- Piperonyl butoxide (CHEMBL1201131): 54
- Deltamethrin (CHEMBL1593566): 160
- Bifenthrin (CHEMBL2227975): 101

## Curated metabolism

- total records: 2147
- CYP/esterase records: 636
- distinct enzymes: 33 (CES1, CYP1A, CYP1A1, CYP1A2, CYP1B1, CYP2A13, CYP2A6, CYP2B4, CYP2B6, CYP2C18, CYP2C19, CYP2C8, CYP2C9, CYP2D6, CYP2D7, CYP2E1, CYP2J2, CYP3A, CYP3A4, CYP3A4/3A5 ...)
- drug names resolved: 112/112

## Nervous-system drugs sharing a CYP isoform (WHO ATC class N)

- records: 69
- distinct ATC-N drugs: 14 (ACETAMINOPHEN, ALPRAZOLAM, ASPIRIN, CHLORPROMAZINE, DEXTROMETHORPHAN, ETHOSUXIMIDE, HALOPERIDOL, METHADONE, MODAFINIL, NICOTINE, OLANZAPINE, THIORIDAZINE, VALPROIC ACID, VORTIOXETINE)
- of those, psychotropic (ATC N03/N05/N06/N07): 12 (ALPRAZOLAM, CHLORPROMAZINE, DEXTROMETHORPHAN, ETHOSUXIMIDE, HALOPERIDOL, METHADONE, MODAFINIL, NICOTINE, OLANZAPINE, THIORIDAZINE, VALPROIC ACID, VORTIOXETINE)

## INCB overlap

- INCB substances read: 373
- matched to a ChEMBL CYP-metabolism record: 3 (0.8%)

The INCB lists cover substances controlled under the 1961 and 1971
conventions, which are mostly narcotics and novel psychoactive
substances rather than prescribed medicines. ChEMBL's curated
metabolism table covers approved medicines. The two therefore barely
overlap, and the drug-interaction panel above is taken from the ATC
class N set instead. The INCB link table is kept as the record of that
check, not as evidence.

## Self-check

| Check | Result | Value |
|---|---|---|
| every activity value has units | CHECK | 71 without units |
| CYP subset is a subset of metabolism table | PASS | 636 <= 2147 |
| link rows cover every INCB substance | CHECK | 354 vs 373 |
