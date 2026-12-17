# GWAS Catalog query log v1

- date: 2026-12-17
- endpoint: https://www.ebi.ac.uk/gwas/api/v2
- genes queried: 45
- gene-side rows: 1707
- psychiatric/neuro rows: 141 over 27 genes (ABCB1, CES2, CYP1A2, CYP2B6, CYP2C19, CYP2C9, CYP2D6, DDN, DDX3Y, EGR1, EGR3, EIF1AY, ENTPD3, FOS, JUN, KDM5D, KLRF2, NR4A2, PITX3, SCN2A, SCN3B, SCN9A, SEMA6B, SLC12A5, SLC6A3, UTS2, UTY)
- genome-wide significant rows (p exponent <= -8): 1529
- trait-side pass: not run. GWAS Catalog API v2 has no working free-text trait search (/search 404, /efotraits 404, /efotraits/{id}/associations 500, /studies?query= ignored). Drug-response pharmacogenomics comes from CPIC/PharmGKB instead.

## Self-check

| Check | Result | Value |
|---|---|---|
| accession id present | PASS | 0 missing |
| p exponent integer | PASS | 0 bad |
| genes with >=1 row | CHECK | 42/45 |

## Rows per gene

| Gene | Rows |
|---|---|
| TMEM132A | 28 |
| UTS2 | 30 |
| G0S2 | 1 |
| SLC12A5 | 65 |
| FOSB | 6 |
| ID1 | 14 |
| KCNJ1 | 37 |
| NR4A2 | 8 |
| SCGB3A1 | 10 |
| SCN3B | 11 |
| SEMA6B | 29 |
| ENTPD3 | 36 |
| FOSL1 | 45 |
| EGR3 | 45 |
| DDN | 115 |
| KLRF2 | 6 |
| RPL3L | 28 |
| KDM5D | 1 |
| DDX3Y | 1 |
| ZFY | 0 |
| USP9Y | 0 |
| RPS4Y1 | 0 |
| UTY | 1 |
| EIF1AY | 2 |
| NR1I2 | 83 |
| NR1I3 | 20 |
| CYP3A4 | 178 |
| CYP3A5 | 42 |
| CYP2B6 | 22 |
| CYP2C9 | 113 |
| CYP2C19 | 37 |
| CYP2D6 | 13 |
| CYP1A2 | 186 |
| CES1 | 23 |
| CES2 | 35 |
| ABCB1 | 71 |
| TH | 33 |
| SLC6A3 | 16 |
| PITX3 | 26 |
| JUN | 167 |
| JUNB | 1 |
| EGR1 | 16 |
| FOS | 22 |
| SCN2A | 76 |
| SCN9A | 8 |
