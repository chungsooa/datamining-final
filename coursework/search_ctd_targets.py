import gzip,csv
targets={'10911','50486','2354','3397','3758','4929','8061','1961'}
counts={x:0 for x in targets}
with gzip.open('CTD_chem_gene_ixns.csv.gz','rt',encoding='utf-8-sig') as f:
 for row in csv.reader(f):
  if row and not row[0].startswith('#') and len(row)>4 and row[4] in counts: counts[row[4]]+=1
print(counts)
