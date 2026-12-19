import gzip,csv
with gzip.open('CTD_chem_gene_ixns.csv.gz','rt',encoding='utf-8-sig') as f:
 for row in csv.reader(f):
  if row and row[0].startswith('# ChemicalName,'):
   print(row[0][2:].split(',')); break
