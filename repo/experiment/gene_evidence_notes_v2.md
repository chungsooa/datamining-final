# Gene evidence table v2

## Self-validation

| Check | Result | Value |
|---|---|---|
| full required columns | PASS | [] |
| physical required columns | PASS | [] |
| full degree identity | PASS | (50, 50) |
| physical degree identity | PASS | (2, 2) |
| 24 output rows | PASS | 24 |
| unique symbols | PASS | 24 |

## Inputs
- union_gene_ids_v1.csv: 24 selected genes
- ctd_pyrethroid_hits_v4.csv
- ctd_incb_hits_v4.csv
- string_network_full_v1.tsv (TSV)
- string_network_physical_v1.tsv (TSV)
- kegg_gene_pathways_v1.csv

## STRING-connected genes
- FOSB (3 neighbors): EGR3; FOSL1; NR4A2
- NR4A2 (1 neighbors): FOSB
- FOSL1 (1 neighbors): FOSB
- EGR3 (1 neighbors): FOSB
- KDM5D (6 neighbors): DDX3Y; EIF1AY; RPS4Y1; USP9Y; UTY; ZFY
- DDX3Y (6 neighbors): EIF1AY; KDM5D; RPS4Y1; USP9Y; UTY; ZFY
- ZFY (6 neighbors): DDX3Y; EIF1AY; KDM5D; RPS4Y1; USP9Y; UTY
- USP9Y (6 neighbors): DDX3Y; EIF1AY; KDM5D; RPS4Y1; UTY; ZFY
- RPS4Y1 (7 neighbors): DDX3Y; EIF1AY; KDM5D; RPL3L; USP9Y; UTY; ZFY
- RPL3L (1 neighbors): RPS4Y1
- UTY (6 neighbors): DDX3Y; EIF1AY; KDM5D; RPS4Y1; USP9Y; ZFY
- EIF1AY (6 neighbors): DDX3Y; KDM5D; RPS4Y1; USP9Y; UTY; ZFY

## Zero evidence
- CTD: UTS2, SCGB3A1, KLRF2, KDM5D, ZFY, USP9Y, RPS4Y1, RPL3L, UTY
- STRING: TMEM132A, UTS2, G0S2, SLC12A5, ID1, KCNJ1, SCGB3A1, SCN3B, SEMA6B, ENTPD3, DDN, KLRF2
- KEGG: TMEM132A, SCGB3A1, DDN, KLRF2, KDM5D, DDX3Y, ZFY, USP9Y, UTY, EIF1AY
- All three: SCGB3A1, KLRF2

v1 notes의 STRING zero 목록은 TSV를 쉼표 구분자로 읽은 버그 때문에 틀렸다.
