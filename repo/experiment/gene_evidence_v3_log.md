# Gene evidence table v3 log

- date: 2026-12-17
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
| Reactome | 0 | 24 |

## Sources not yet collected

- `aopwiki_geo_gene_overlap_v1.csv` — the columns fed by this file are empty or zero
- `reactome_enrichment_geo_17_nonY_v1.csv` — the columns fed by this file are empty or zero

## Self-check

| Check | Result | Value |
|---|---|---|
| one row per gene, no duplicates | PASS | 24 rows, 0 duplicates |
| every row has a symbol | PASS | 0 missing |
| coverage rows = genes x databases | PASS | 240 vs 240 |
