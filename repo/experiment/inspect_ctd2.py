import gzip,csv
with gzip.open('CTD_chem_gene_ixns.csv.gz','rt',encoding='utf-8-sig') as f:
 r=csv.reader(f)
 for row in r:
  if row and not row[0].startswith('#'):
   print(len(row),row[:12]); break
