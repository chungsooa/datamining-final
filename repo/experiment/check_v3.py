import csv
from collections import Counter
with open('gene_ids_v3.csv', encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
print('total',len(rows))
print(Counter(x['failure_type'] for x in rows))
