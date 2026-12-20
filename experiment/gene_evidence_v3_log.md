# Gene evidence table v3 log

- date: 2026-12-20
- genes: 24 (the 24 differentially expressed genes from GSE251778)
- columns: 36

## Genes with evidence per database

| Database | Genes with evidence | of |
|---|---|---|
| GEO (GSE251778) | 24 | 24 |
| CTD | 15 | 24 |
| STRING | 12 | 24 |
| KEGG | 14 | 24 |
| Open Targets | 24 | 24 |
| GWAS Catalog | 21 | 24 |
| UniProt | 24 | 24 |
| Europe PMC | 24 | 24 |
| AOP-Wiki | 0 | 24 |
| Reactome | 12 | 24 |

## Databases asked at compound level

These hold records about the five compounds, not about single genes. They are in the coverage matrix as rows that are empty on purpose: asked, holds nothing at gene level.

- PubChem BioAssay — assay records per compound
- CPIC — allele frequencies for the clearance enzymes
- ClinicalTrials.gov — registered trials per compound
- ClinPGx — chemical records per compound

## Sources not yet collected

None; every source file was present.

## Self-check

| Check | Result | Value |
|---|---|---|
| one row per gene, no duplicates | PASS | 24 rows, 0 duplicates |
| every row has a symbol | PASS | 0 missing |
| coverage rows = genes x (gene-level + compound-level databases) | PASS | 336 vs 336 |
