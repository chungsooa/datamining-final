import gzip, csv
with gzip.open('CTD_chem_gene_ixns.csv.gz','rt',encoding='utf-8-sig') as f:
    r=csv.reader(f,delimiter='\t')
    for i,row in zip(range(35),r): print(i,row[:15])
