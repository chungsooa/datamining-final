import csv,gzip,hashlib
from collections import Counter
from datetime import date

TODAY=date.today().isoformat(); CTD='CTD_chem_gene_ixns.csv.gz'
targets={'prallethrin':'23031-36-9','permethrin':'52645-53-1','piperonyl butoxide':'51-03-6','deltamethrin':'52918-63-5','decamethrin':'52820-00-5','bifenthrin':'82657-04-3'}
with open('ctd_gene_chemical_v4.csv',encoding='utf-8-sig',newline='') as f: gene=list(csv.DictReader(f))
with open('ctd_chemical_first_v4.csv',encoding='utf-8-sig',newline='') as f: chem=list(csv.DictReader(f))
with open('union_gene_ids_v1.csv',encoding='utf-8-sig',newline='') as f: union=list(csv.DictReader(f))
def sha(path):
 h=hashlib.sha256();
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
 return h.hexdigest()
counts=Counter(r['query_symbol'] for r in gene); org=Counter(r['organism'] or 'unspecified' for r in gene)
with open('ctd_summary_v4.md','w',encoding='utf-8') as o:
 o.write(f'# CTD v4 gene-first and chemical-first query\n\nAccess date: {TODAY}\n\nCTD SHA-256: `{sha(CTD)}`\n\n## Records per gene\n\n| gene | records |\n|---|---:|\n')
 for g,n in sorted(counts.items()): o.write(f'| {g} | {n} |\n')
 o.write('\n## Records per organism\n\n| organism | records |\n|---|---:|\n')
 for g,n in org.most_common(): o.write(f'| {g} | {n} |\n')
 o.write('\n## Target chemical counts\n\n| target | name records | CAS records | total records | distinct PMIDs |\n|---|---:|---:|---:|---:|\n')
 for name,cas in targets.items():
  nm=[r for r in chem if r['chemical_name'].strip().lower()==name]; cr=[r for r in chem if r['cas_rn'].strip()==cas]; allr=[r for r in chem if r['chemical_name'].strip().lower()==name or r['cas_rn'].strip()==cas]; pm={p.strip() for r in allr for p in r['pmids'].split('|') if p.strip()}; o.write(f'| {name} | {len(nm)} | {len(cr)} | {len(allr)} | {len(pm)} |\n')
 ids={r['entrez_geneid'].strip() for r in union if r.get('entrez_geneid','').strip()}
 ov={r['gene_id']:r for r in chem if r['gene_id'] in ids}
 o.write('\n## Chemical-first overlap with Entrez-resolved union genes\n\n| gene_id | gene_symbol | model_support | group_direction | platform_direction |\n|---|---|---|---|---|\n')
 for gid,r in sorted(ov.items()):
  q=next((x for x in union if x.get('entrez_geneid','').strip()==gid),{}); o.write(f"| {gid} | {r['gene_symbol']} | {q.get('model_support','')} | {q.get('group_direction','')} | {q.get('platform_direction','')} |\n")
 o.write(f'\nChemical-first rows: {len(chem)}\nDistinct overlapping genes: {len(ov)}\n\nEmpty organism values are shown as `unspecified` here only; CSV values preserve CTD values.\n')
print('records per gene:',dict(counts)); print('ctd_gene_chemical_v4 rows:',len(gene)); print('ctd_pyrethroid_hits_v4 rows:',sum(1 for r in gene if any(r['chemical_name'].strip().lower()==n or r['cas_rn'].strip()==c for n,c in targets.items()))); print('ctd_incb_hits_v4 rows:',sum(1 for _ in csv.DictReader(open('ctd_incb_hits_v4.csv',encoding='utf-8-sig')))); print('ctd_chemical_first_v4 rows:',len(chem)); print('distinct genes per chemical:',{n:len({r['gene_id'] for r in chem if r['chemical_name'].strip().lower()==n or r['cas_rn'].strip()==c}) for n,c in targets.items()}); print('overlap gene list:',sorted(ov))
