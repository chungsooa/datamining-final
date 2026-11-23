# STRING and KEGG query log

Access date: 2026-11-09

Requests used one request per second with a generic User-Agent.

## STRING
Species: 9606
Network settings: full required_score=700 add_nodes=0; physical required_score=400 network_type=physical; seeds required_score=700 add_nodes=10

## URLs
https://string-db.org/api/tsv/get_string_ids?identifiers=TMEM132A&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=UTS2&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=G0S2&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=SLC12A5&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=FOSB&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=ID1&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=KCNJ1&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=NR4A2&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=SCGB3A1&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=SCN3B&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=SEMA6B&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=ENTPD3&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=FOSL1&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=EGR3&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=DDN&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=KLRF2&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=KDM5D&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=DDX3Y&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=ZFY&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=USP9Y&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=RPS4Y1&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=RPL3L&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=UTY&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/get_string_ids?identifiers=EIF1AY&species=9606&limit=1&echo_query=1
https://string-db.org/api/tsv/network?identifiers=TMEM132A%0dUTS2%0dG0S2%0dSLC12A5%0dFOSB%0dID1%0dKCNJ1%0dNR4A2%0dSCGB3A1%0dSCN3B%0dSEMA6B%0dENTPD3%0dFOSL1%0dEGR3%0dDDN%0dKLRF2%0dKDM5D%0dDDX3Y%0dZFY%0dUSP9Y%0dRPS4Y1%0dRPL3L%0dUTY%0dEIF1AY&species=9606&required_score=700&add_nodes=0
https://string-db.org/api/tsv/network?identifiers=TMEM132A%0dUTS2%0dG0S2%0dSLC12A5%0dFOSB%0dID1%0dKCNJ1%0dNR4A2%0dSCGB3A1%0dSCN3B%0dSEMA6B%0dENTPD3%0dFOSL1%0dEGR3%0dDDN%0dKLRF2%0dKDM5D%0dDDX3Y%0dZFY%0dUSP9Y%0dRPS4Y1%0dRPL3L%0dUTY%0dEIF1AY&species=9606&required_score=400&network_type=physical
https://string-db.org/api/tsv/network?identifiers=NR4A2&species=9606&required_score=700&add_nodes=10
https://string-db.org/api/tsv/network?identifiers=SCN3B&species=9606&required_score=700&add_nodes=10
https://string-db.org/api/tsv/network?identifiers=NR1I2&species=9606&required_score=700&add_nodes=10
https://string-db.org/api/tsv/network?identifiers=FOSB&species=9606&required_score=700&add_nodes=10
https://rest.kegg.jp/list/pathway/hsa
https://rest.kegg.jp/link/pathway/hsa:<entrez_id>
https://rest.kegg.jp/find/compound/<query>
https://rest.kegg.jp/link/pathway/<compound_id>

## Output row counts
string_ids_v1.csv: 24
kegg_gene_pathways_v1.csv: 44
kegg_compounds_v1.csv: 9
string_network_full_v1.tsv: written
string_network_physical_v1.tsv: written
string_seed_*_v1.tsv: 4 files

## HTTP errors
none
