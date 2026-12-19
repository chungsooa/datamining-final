# ClinPGx query log

Access date: 2026-12-19. ClinPGx is the database formerly called PharmGKB; `api.pharmgkb.org` no longer answers. One request at a time against `api.clinpgx.org`.

## Chemical lookups

| compound | status | hits | ClinPGx id |
|---|---|---|---|
| permethrin | ok | 1 | PA164743137 |
| deltamethrin | no_entry | NA | NA |
| bifenthrin | no_entry | NA | NA |
| prallethrin | no_entry | NA | NA |
| piperonyl butoxide | no_entry | NA | NA |

## The gene record

| gene | id | clinical annotations | kept as evidence rows |
|---|---|---|---|
| CYP3A4 | PA130 | 69 | 1 |

## Self-check

| check | result | value |
|---|---|---|
| all five compounds asked for | OK | 5 |
| compounds with a ClinPGx record | - | permethrin |
| gene id matches the expected accession | OK | PA130 vs PA130 |
| evidence row has a PMID | FAIL | NA |

## Caveats that must reach the report

- A chemical record in ClinPGx means the compound is catalogued, not that a pharmacogenomic association exists for it. Permethrin is there as a drug, because it is a licensed scabicide.
- The four compounds with no record are `no_entry`: ClinPGx was asked and holds nothing. That is a coverage gap, not evidence that genotype does not matter for them.
- The CYP3A4 annotations are about medicines cleared by the enzyme, not about the pesticides. They are evidence that variation in this enzyme changes drug exposure in people, which is the step the interindividual-variation section needs; they are not evidence about any of the five compounds.
- CPIC and ClinPGx are not independent sources. CPIC guidelines are built from the same curated literature and are published through ClinPGx, so a claim supported by both has one evidence base.
