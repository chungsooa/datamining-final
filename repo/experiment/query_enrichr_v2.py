import csv, json, os, re, time, traceback, uuid
from datetime import date
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE="https://maayanlab.cloud/Enrichr"; UA="Mozilla/5.0 (compatible; enrichr-query/1.0)"
OUT=["enrichr_input_genes_v2.txt","enrichr_datasetStatistics_v2.json","enrichr_library_names_v2.txt","enrichr_results_v2.csv","enrichr_summary_v2.md","enrichr_gene_hits_v2.csv","enrichr_log_v2.md"]
KEY=["ClinVar","OMIM","DisGeNET","GWAS_Catalog","PhenGenI","TG_GATES","DrugMatrix","LINCS_L1000_Chem_Pert","ARCHS4_IDG","KEGG","Reactome"]; DISEASE={"ClinVar","OMIM","DisGeNET","GWAS_Catalog","PhenGenI"}; last=0.; reqlog=[]; errs=[]
def call(url,method="GET",data=None,ctype=None):
    global last
    wait=1-(time.monotonic()-last)
    if wait>0:time.sleep(wait)
    for attempt in (1,2):
        try:
            h={"User-Agent":UA};
            if ctype:h["Content-Type"]=ctype
            with urlopen(Request(url,data=data,method=method,headers=h),timeout=90) as r: body=r.read().decode("utf-8",errors="replace");status=r.status
            last=time.monotonic();reqlog.append((method,url,status,len(body)));return body
        except Exception as e:
            last=time.monotonic();msg=f"{type(e).__name__}: {e}"
            if attempt==1:time.sleep(3);continue
            errs.append(f"{method} {url}\n{msg}\n");raise RuntimeError(f"Request failed after retry: {method} {url}\n{msg}") from e
def multipart(fields):
    b="----enrichr"+uuid.uuid4().hex;z=[]
    for k,v in fields.items():z += [f"--{b}\r\n".encode(),f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode(),str(v).encode(),b"\r\n"]
    return b"".join(z+[f"--{b}--\r\n".encode()]),"multipart/form-data; boundary="+b
def genes_from(x):return [str(y) for y in x] if isinstance(x,list) else [y.strip() for y in re.split(r"[;,]",str(x or "")) if y.strip()]
def short(s):return re.sub(r"\s+\d+(?:\.\d+)?\s*(?:mg/kg|mg|µM|uM|nM|mM)\b.*$","",re.sub(r"\s*\([^)]*(?:mg|kg|µg|ug|nM|uM|µM|mM|mol)[^)]*\)","",s,flags=re.I),flags=re.I).strip()
def main():
    old=[x for x in OUT if os.path.exists(x)]
    if old:raise FileExistsError("Refusing to run because output exists: "+", ".join(old))
    with open("gene_evidence_table_v2.csv",encoding="utf-8-sig",newline="") as f:rows=list(csv.DictReader(f))
    genes=[r["symbol"].strip() for r in rows if r.get("sex_linked_flag")!="Y-linked"]
    if len(genes)!=17:raise ValueError(f"Expected 17 non-Y genes; found {len(genes)}")
    text="\n".join(genes)+"\n";body,ct=multipart({"list":text,"description":"GEO non-Y genes v1"});add=json.loads(call(BASE+"/addList","POST",body,ct));uid=add.get("userListId")
    if not str(uid).isdigit():raise ValueError("userListId is not numeric: "+repr(uid))
    uid=int(uid);statbody=call(BASE+"/datasetStatistics");open("enrichr_datasetStatistics_v2.json","w",encoding="utf-8").write(statbody);stat=json.loads(statbody)
    if "statistics" not in stat or not isinstance(stat["statistics"],list) or any(not isinstance(x,dict) or not x.get("libraryName") for x in stat["statistics"]):
        first=stat.get("statistics",[{}])[0] if isinstance(stat.get("statistics"),list) and stat.get("statistics") else {};raise ValueError("Invalid datasetStatistics structure; top-level keys="+repr(list(stat.keys()))+"; first element keys="+repr(list(first.keys()) if isinstance(first,dict) else None))
    libs=[(x["libraryName"],x.get("numTerms")) for x in stat["statistics"]];chosen=[];notfound=[]
    for k in KEY:
        hit=[x for x in libs if k.lower() in x[0].lower()]
        if not hit:notfound.append(k);continue
        if k in {"ClinVar","DisGeNET","GWAS_Catalog","PhenGenI","TG_GATES","KEGG","Reactome"}:
            years=[(int(re.search(r"\b(19|20)\d{2}\b",n).group()),n,v) for n,v in hit if re.search(r"\b(19|20)\d{2}\b",n)]
            hit=[max(years)[1:]] if years else hit
        elif k=="LINCS_L1000_Chem_Pert":
            c=[x for x in hit if "consensus" in x[0].lower()];hit=c or hit
        chosen += hit
    seen=set();chosen=[x for x in chosen if not (x[0] in seen or seen.add(x[0]))]
    print("Selected libraries:");[print(n,"numTerms=",v) for n,v in chosen]
    if not chosen:raise ValueError("No matching Enrichr libraries found")
    open("enrichr_input_genes_v2.txt","w",encoding="utf-8").write(text);open("enrichr_library_names_v2.txt","w",encoding="utf-8").write("\n".join(f"{n}\t{v}" for n,v in chosen)+"\n")
    data_by={}
    for lib,_ in chosen:
        obj=json.loads(call(BASE+"/enrich?"+urlencode({"userListId":uid,"backgroundType":lib})));data=obj.get(lib) if isinstance(obj,dict) else obj
        if not isinstance(data,list) or not data:raise ValueError("Empty Enrichr response for "+lib)
        for row in data:
            if not isinstance(row,list) or len(row)!=9:raise ValueError("Unexpected response row for "+lib+": "+repr(row))
            try:p=float(row[6])
            except:raise ValueError("Non-numeric adjusted p for "+lib+": "+repr(row))
            if not 0<=p<=1:raise ValueError("Adjusted p outside 0..1 for "+lib)
        data_by[lib]=data
    out=[]
    for lib,data in data_by.items():
        for r in sorted(data,key=lambda x:float(x[6]))[:20]:out.append({"library":lib,"rank":r[0],"term":r[1],"p_value":r[2],"adj_p_value":r[6],"z_score":r[3],"combined_score":r[4],"overlap_genes":";".join(genes_from(r[5]))})
    with open("enrichr_results_v2.csv","w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
    hits={g:{"n":0,"libs":set()} for g in genes}
    for lib,data in data_by.items():
        if any(k.lower() in lib.lower() for k in DISEASE):
            for r in data:
                if float(r[6])<.05:
                    for g in genes_from(r[5]):
                        if g in hits:hits[g]["n"]+=1;hits[g]["libs"].add(lib)
    with open("enrichr_gene_hits_v2.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["gene","hit_count","libraries"]);w.writeheader();w.writerows({"gene":g,"hit_count":v["n"],"libraries":";".join(sorted(v["libs"]))} for g,v in hits.items() if v["n"])
    with open("enrichr_summary_v2.md","w",encoding="utf-8") as f:
        f.write("# Enrichr summary v2\n\nDate: "+date.today().isoformat()+"\n\nGenes: "+", ".join(genes)+f"\n\nuserListId: {uid}\n\nLibraries: "+", ".join(n for n,v in chosen)+"\n\n")
        for lib,data in data_by.items():
            sig=[r for r in data if float(r[6])<.05];f.write(f"## {lib}\nSignificant terms (adj p < 0.05): {len(sig)}\n\n")
            if not sig:f.write("no term with adj p < 0.05\n\n");continue
            f.write("| Term | Adjusted p | Overlap genes |\n|---|---:|---|\n");[f.write(f"| {short(str(r[1]))} | {r[6]} | {'; '.join(genes_from(r[5]))} |\n") for r in sorted(sig,key=lambda x:float(x[6]))[:5]];f.write("\n")
    with open("enrichr_log_v2.md","w",encoding="utf-8") as f:f.write("# Enrichr request log\n\n"+"\n".join(f"{m} {u} response={s} items={n}" for m,u,s,n in reqlog)+"\n\nNot found keywords: "+(", ".join(notfound) if notfound else "none")+"\n")
    print("userListId:",uid);print("significant:",{k:sum(float(r[6])<.05 for r in v) for k,v in data_by.items()})
if __name__=="__main__":
    try:main()
    except Exception:
        print(traceback.format_exc(),end="");raise
