# CTD gene-first chemical-gene query

Access date: 2026-11-02

## Method

- Official CTD bulk download: `https://ctdbase.org/reports/CTD_chem_gene_ixns.csv.gz`
- Local file SHA-256: `eb4f3f90bad431e87c891f23e4e52d0dc4686108ac2c114789bafeef29a1057b`
- Method: downloaded official CTD chemical-gene interaction file; skipped CTD comment/header lines; filtered exact `GeneID` values. No non-official scraping used.

## Records per query gene

| gene | GeneID | records |
|---|---:|---:|
| UTS2 | 10911 | 48 |
| G0S2 | 50486 | 414 |
| FOSB | 2354 | 466 |
| ID1 | 3397 | 532 |
| KCNJ1 | 3758 | 83 |
| NR4A2 | 4929 | 480 |
| FOSL1 | 8061 | 635 |
| EGR3 | 1961 | 140 |

## Records per organism

| organism | records |
|---|---:|
| Homo sapiens | 1167 |
| Mus musculus | 858 |
| Rattus norvegicus | 596 |
| Danio rerio | 69 |
|  | 24 |
| Cavia | 12 |
| Gallus gallus | 9 |
| Macaca fascicularis | 8 |
| Sus scrofa | 8 |
| Cavia porcellus | 7 |
| Macaca mulatta | 5 |
| Primates | 4 |
| Xenopus tropicalis | 4 |
| Oryctolagus cuniculus | 4 |
| Bos taurus | 3 |
| Boreogadus saida | 3 |
| Pimephales promelas | 3 |
| Oryzias latipes | 2 |
| Ovis aries | 2 |
| Cyprinus carpio | 2 |
| Canis lupus familiaris | 2 |
| Physeteridae | 2 |
| Oncorhynchus mykiss | 1 |
| Rattus | 1 |
| Platichthys flesus | 1 |
| Aquarana catesbeiana | 1 |

## Chemical flags

Flag only; not a conclusion. Name-only matches require identity review.

| query gene | target chemical | CTD name match | CTD CAS match | flag |
|---|---|---|---|---|
| all queried genes | prallethrin | no | yes | match |
| all queried genes | permethrin | yes | yes | match |
| all queried genes | piperonyl butoxide | no | yes | match |
| all queried genes | deltamethrin | no | yes | match |
| all queried genes | decamethrin | yes | yes | match |

Workbook chemical-name/CAS flags were generated from local `.xlsx` files; no workbook record was used to invent CTD interactions.

## Genes with zero records


Zero records are not interpreted as no effect.
