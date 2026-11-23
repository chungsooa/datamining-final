# Network notes v3 (exploratory)

- Figure A: 12 chemical nodes, 15 gene nodes, 53 edges.
- Figure B: 9 shared gene nodes, 22 edges (deduplicated).
- Figure C: 24 rows x 14 columns; non-empty cells per chemical: {'prallethrin': 9, 'permethrin': 12, 'piperonyl butoxide': 4, 'decamethrin': 18, 'bifenthrin': 7, 'methamphetamine': 10, 'phenobarbital': 3, 'cocaine': 7, 'morphine': 3, 'amphetamine': 8, 'dextroamphetamine': 2, 'methylphenidate': 1, 'phencyclidine': 2, 'diazepam': 1}.

Genes with no edge in Figure A (not the same as zero CTD records): KDM5D, KLRF2, RPL3L, RPS4Y1, SCGB3A1, USP9Y, UTS2, UTY, ZFY

Genes with truly 0 CTD records (from ctd_gene_chemical_v4.csv, column query_geneid): KLRF2

Collapses: AR.L->AR, ESR1.L->ESR1, ESR2A/ESR2B->ESR2; PMIDs and organisms were unioned. Chemical identity by exact CAS.
Direction symbols are parsed from CTD interaction_actions and can be mixed across studies.
All figures are exploratory and do not establish synergy or causation.
