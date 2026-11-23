# Gene evidence table notes v1

## Inputs and row counts
- union_gene_ids_v1.csv: 77 rows
- ctd_pyrethroid_hits_v4.csv: 28 rows
- ctd_incb_hits_v4.csv: 102 rows
- string_network_full_v1.tsv: 25 rows
- string_network_physical_v1.tsv: 1 rows
- kegg_gene_pathways_v1.csv: 44 rows
- Output genes: 24; all 24 included: yes

## Merge rules
- CAS 52820-00-5 is grouped as deltamethrin with canonical_cas=52918-63-5 and alt_cas=52820-00-5.
- PMIDs were deduplicated within each gene and chemical group.
- STRING degree uses score ≥ 0.700.

## Genes with zero evidence
- CTD zero: UTS2, SCGB3A1, KLRF2, KDM5D, ZFY, USP9Y, RPS4Y1, RPL3L, UTY
- STRING zero: TMEM132A, UTS2, G0S2, SLC12A5, FOSB, ID1, KCNJ1, NR4A2, SCGB3A1, SCN3B, SEMA6B, ENTPD3, FOSL1, EGR3, DDN, KLRF2, KDM5D, DDX3Y, ZFY, USP9Y, RPS4Y1, RPL3L, UTY, EIF1AY
- KEGG zero: TMEM132A, SCGB3A1, DDN, KLRF2, KDM5D, DDX3Y, ZFY, USP9Y, UTY, EIF1AY
- All three zero: SCGB3A1, KLRF2, KDM5D, ZFY, USP9Y, UTY

## Uncertainty
- Sex-linked flags follow the requested explicit symbol list. RPL3L is explicitly marked not Y-linked; no additional uncertain classification was made.
