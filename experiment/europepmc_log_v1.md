# Europe PMC literature evidence log v1

- date: 2026-12-17
- endpoint: https://www.ebi.ac.uk/europepmc/webservices/rest/search
- claims tested: 122
- answers served from `europepmc_cache_v1.json` rather than re-queried: 88
- claims with at least one indexed paper: 112
- claims with zero hits: 10
- articles kept (top 10 per claim by citation count): 940

## By claim group

| Group | Claims | With hits | Total hits |
|---|---|---|---|
| pyrethroid_CYP_metabolism | 24 | 23 | 644 |
| pyrethroid_synergist | 5 | 5 | 3409 |
| mixture_toxicity | 2 | 2 | 3512 |
| pyrethroid_outcome | 35 | 35 | 7716 |
| gene_pyrethroid | 24 | 15 | 80 |
| gene_psychiatric | 24 | 24 | 5397 |
| pharmacogenomic_variability | 6 | 6 | 43170 |
| molecular_initiating_event | 2 | 2 | 1757 |

## Claims with zero hits

- prallethrin is metabolised by CYP2C9
- TMEM132A expression responds to pyrethroid exposure
- UTS2 expression responds to pyrethroid exposure
- SCGB3A1 expression responds to pyrethroid exposure
- ENTPD3 expression responds to pyrethroid exposure
- KLRF2 expression responds to pyrethroid exposure
- RPL3L expression responds to pyrethroid exposure
- ZFY expression responds to pyrethroid exposure
- RPS4Y1 expression responds to pyrethroid exposure
- EIF1AY expression responds to pyrethroid exposure

## Self-check

| Check | Result | Value |
|---|---|---|
| all requests succeeded | PASS | 0 failed |
| every article has an identifier | PASS | 0 without pmid/pmcid/doi |
| articles_kept <= 10 per claim | PASS | ok |
