import requests
for q in ['ENSG00000049247','UTS2']:
    r=requests.get('https://mygene.info/v3/query',params={'q':q,'species':'human','fields':'symbol,entrezgene,ensembl.gene','size':3},timeout=30)
    print(q,r.status_code,r.text[:1000])
