import csv
import json
import os
import re
import time
import traceback
import uuid
from datetime import date
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE="https://maayanlab.cloud/Enrichr"; UA="Mozilla/5.0 (compatible; enrichr-query/1.0)"
OUT=["enrichr_input_genes_v1.txt","enrichr_library_names_v1.txt","enrichr_results_v1.csv","enrichr_summary_v1.md","enrichr_gene_hits_v1.csv","enrichr_log_v1.md"]
KEYWORDS=["ClinVar","OMIM","DisGeNET","GWAS_Catalog","PhenGenI","TG_GATES","DrugMatrix","LINCS_L1000_Chem_Pert","ARCHS4_IDG","KEGG","Reactome"]
DISEASE={"ClinVar","OMIM","DisGeNET","GWAS_Catalog","PhenGenI"}; last=0.0; requests=[]; errors=[]

def call(url,method="GET",data=None,content_type=None):
    global last
    wait=1-(time.monotonic()-last)
    if wait>0:time.sleep(wait)
    for attempt in (1,2):
        try:
            req=Request(url,data=data,method=method,headers={"User-Agent":UA,**({"Content-Type":content_type} if content_type else {})})
            with urlopen(req,timeout=90) as r:
                body=r.read().decode("utf-8",errors="replace"); status=r.status
            last=time.monotonic(); requests.append((method,url,status,len(body))); return body
        except Exception as e:
            last=time.monotonic(); msg=f"{type(e).__name__}: {e}"
            if attempt==1:time.sleep(3);continue
            errors.append(f"{method} {url}\n{msg}\n"); raise RuntimeError(f"Request failed after retry: {method} {url}\n{msg}") from e

def multipart(fields):
    boundary="----enrichr"+uuid.uuid4().hex; chunks=[]
    for k,v in fields.items():chunks += [f"--{boundary}\r\n".encode(),f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode(),str(v).encode(),b"\r\n"]
    chunks += [f"--{boundary}--\r\n".encode()];return b"".join(chunks),"multipart/form-data; boundary="+boundary
def stats_items(obj):
    if isinstance(obj,dict):
        if isinstance(obj.get("statistics"),dict):obj=obj["statistics"]
        return [(str(k),v if isinstance(v,dict) else {"value":v}) for k,v in obj.items()]
    if isinstance(obj,list):
        out=[]
        for x in obj:
            if isinstance(x,dict):
                n=x.get("libraryName") or x.get("library") or x.get("name") or x.get("dataset")
                if n:out.append((str(n),x))
        return out
    return []
def overlap(x):
    if isinstance(x,list):return [str(y) for y in x]
    return [y.strip() for y in re.split(r"[;,]",str(x or "")) if y.strip()]
def short_term(s):
    s=re.sub(r"\s*\([^)]*(?:mg|kg|µg|ug|nM|uM|µM|mM|mol)[^)]*\)","",s,flags=re.I)
    return re.sub(r"\s+\d+(?:\.\d+)?\s*(?:mg/kg|mg|µM|uM|nM|mM)\b.*$","",s,flags=re.I).strip()
def main():
    global errors
    old=[x for x in OUT if os.path.exists(x)]
    if old:raise FileExistsError("Refusing to run because output exists: "+", ".join(old))
    with open("gene_evidence_table_v2.csv",encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    genes=[r["symbol"].strip() for r in rows if r.get("sex_linked_flag")!="Y-linked"]
    if len(genes)!=17:raise ValueError(f"Expected 17 non-Y genes; found {len(genes)}")
    gene_text="\n".join(genes)+"\n"; add_data,ctype=multipart({"list":gene_text,"description":"GEO non-Y genes v1"}); add=json.loads(call(BASE+"/addList","POST",add_data,ctype)); user=add.get("userListId")
    if not isinstance(user,int):raise ValueError("userListId is not numeric: "+repr(user))
    stats=json.loads(call(BASE+"/datasetStatistics")); items=stats_items(stats); selected=[];notfound=[]
    for key in KEYWORDS:
        hits=[(n,v) for n,v in items if key.lower() in n.lower()]
        if not hits:notfound.append(key)
        selected += hits
    seen=set(); selected=[x for x in selected if not (x[0] in seen or seen.add(x[0]))]
    if not selected:raise ValueError("No matching Enrichr libraries found")
    with open("enrichr_input_genes_v1.txt","w",encoding="utf-8") as f:f.write(gene_text)
    with open("enrichr_library_names_v1.txt","w",encoding="utf-8") as f:
        for n,v in selected:f.write(n+"\n")
    allrows={};
    for lib,_ in selected:
        obj=json.loads(call(BASE+"/enrich?"+urlencode({"userListId":user,"backgroundType":lib}))); data=obj.get(lib) if isinstance(obj,dict) else obj
        if not isinstance(data,list) or not data:raise ValueError("Empty Enrichr response for "+lib)
        parsed=[]
        for row in data:
            if not isinstance(row,list) or len(row)!=9:raise ValueError("Unexpected row shape for "+lib+": "+repr(row))
            try:adj=float(row[6])
            except Exception:raise ValueError("Non-numeric adjusted p for "+lib+": "+repr(row))
            if not 0<=adj<=1:raise ValueError("Adjusted p outside 0..1 for "+lib)
            parsed.append(row)
        allrows[lib]=parsed
    result=[]
    for lib,data in allrows.items():
        for r in sorted(data,key=lambda x:float(x[6]))[:20]:result.append({"library":lib,"rank":r[0],"term":r[1],"p_value":r[2],"adj_p_value":r[6],"z_score":r[3],"combined_score":r[4],"overlap_genes":";".join(overlap(r[5]))})
    hitcount={g:{"count":0,"libs":set()} for g in genes}
    for lib,data in allrows.items():
        if any(k.lower() in lib.lower() for k in DISEASE):
            for r in data:
                if float(r[6])<.05:
                    for g in overlap(r[5]):
                        if g in hitcount:hitcount[g]["count"]+=1;hitcount[g]["libs"].add(lib)
    with open("enrichr_results_v1.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(result[0]));w.writeheader();w.writerows(result)
    with open("enrichr_gene_hits_v1.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["gene","hit_count","libraries"]);w.writeheader();w.writerows({"gene":g,"hit_count":v["count"],"libraries":";".join(sorted(v["libs"]))} for g,v in hitcount.items() if v["count"])
    with open("enrichr_summary_v1.md","w",encoding="utf-8") as f:
        f.write("# Enrichr summary v1\n\nDate: "+date.today().isoformat()+"\n\nGenes: "+", ".join(genes)+f"\n\nuserListId: {user}\n\nLibraries: "+", ".join(x[0] for x in selected)+"\n\n")
        for lib,data in allrows.items():
            sig=[r for r in data if float(r[6])<.05];f.write("## "+lib+f"\nSignificant terms (adj p < 0.05): {len(sig)}\n\n")
            if not sig:f.write("no term with adj p < 0.05\n\n");continue
            f.write("| Term | Adjusted p | Overlap genes |\n|---|---:|---|\n")
            for r in sorted(sig,key=lambda x:float(x[6]))[:5]:f.write(f"| {short_term(str(r[1]))} | {r[6]} | {'; '.join(overlap(r[5]))} |\n")
            f.write("\n")
    with open("enrichr_log_v1.md","w",encoding="utf-8") as f:
        f.write("# Enrichr request log\n\n"+"\n".join(f"{m} {u} response={s} items={n}" for m,u,s,n in requests)+"\n\nNot found keywords: "+(", ".join(notfound) if notfound else "none")+"\n")
    print("userListId:",user);print("libraries:",len(allrows));print("significant:",{k:sum(float(r[6])<.05 for r in v) for k,v in allrows.items()})
if __name__=="__main__":
    try:main()
    except Exception:
        err=traceback.format_exc();open("enrichr_log_v1.md","w",encoding="utf-8").write(err);print(err,end="");raise
