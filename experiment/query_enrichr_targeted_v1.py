import csv, json, os, re, time, traceback, uuid
from datetime import date
from urllib.parse import urlencode
from urllib.request import Request, urlopen

BASE="https://maayanlab.cloud/Enrichr";UA="Mozilla/5.0 (compatible; enrichr-query/1.0)";LIBS=["LINCS_L1000_Chem_Pert_Consensus_Sigs","DrugMatrix","TG_GATES_2020"]
KEYWORDS=["permethrin","deltamethrin","decamethrin","bifenthrin","prallethrin","cypermethrin","piperonyl","diazepam","lorazepam","alprazolam","clonazepam","amphetamine","methamphetamine","cocaine","morphine","heroin","codeine","fentanyl","ketamine","phencyclidine","nicotine","haloperidol","clozapine","olanzapine","risperidone","citalopram","escitalopram","fluoxetine","sertraline","paroxetine","venlafaxine","lithium","valpro","phenobarbital","methylphenidate"]
OUT=["enrichr_targeted_hits_v1.csv","enrichr_targeted_coverage_v1.csv","enrichr_lincs_gene_freq_v1.csv","enrichr_targeted_summary_v1.md","enrichr_targeted_log_v1.md"];last=0.;log=[];errs=[]
def call(url,method="GET",data=None,ctype=None):
 global last
 w=1-(time.monotonic()-last)
 if w>0:time.sleep(w)
 for attempt in (1,2):
  try:
   h={"User-Agent":UA};
   if ctype:h["Content-Type"]=ctype
   with urlopen(Request(url,data=data,method=method,headers=h),timeout=90) as r:body=r.read().decode("utf-8",errors="replace");status=r.status
   last=time.monotonic();log.append((method,url,status,len(body)));return body
  except Exception as e:
   last=time.monotonic();msg=f"{type(e).__name__}: {e}"
   if attempt==1:time.sleep(3);continue
   errs.append(f"{method} {url}\n{msg}\n");raise RuntimeError(f"Request failed after retry: {method} {url}\n{msg}") from e
def multipart(fields):
 b="----enrichr"+uuid.uuid4().hex;z=[]
 for k,v in fields.items():z += [f"--{b}\r\n".encode(),f'Content-Disposition: form-data; name="{k}"\r\n\r\n'.encode(),str(v).encode(),b"\r\n"]
 return b"".join(z+[f"--{b}--\r\n".encode()]),"multipart/form-data; boundary="+b
def genes(x):return [str(y) for y in x] if isinstance(x,list) else [y.strip() for y in re.split(r"[;,]",str(x or "")) if y.strip()]
def short(s):return re.sub(r"\s+\d+(?:\.\d+)?\s*(?:mg/kg|mg|µM|uM|nM|mM)\b.*$","",re.sub(r"\s*\([^)]*(?:mg|kg|µg|ug|nM|uM|µM|mM|mol)[^)]*\)","",s,flags=re.I),flags=re.I).strip()
def main():
 old=[x for x in OUT if os.path.exists(x)]
 if old:raise FileExistsError("Refusing to run because output exists: "+", ".join(old))
 with open("enrichr_input_genes_v2.txt",encoding="utf-8") as f:gl=[x.strip() for x in f if x.strip()]
 if len(gl)!=17:raise ValueError(f"Expected 17 genes; found {len(gl)}")
 with open("enrichr_datasetStatistics_v2.json",encoding="utf-8") as f:st=json.load(f)
 names={x.get("libraryName") for x in st.get("statistics",[]) if isinstance(x,dict)}
 missing=[x for x in LIBS if x not in names]
 if missing:raise ValueError("Required library missing: "+", ".join(missing))
 text="\n".join(gl)+"\n";body,ct=multipart({"list":text,"description":"GEO non-Y genes targeted v1"});add=json.loads(call(BASE+"/addList","POST",body,ct));uid=add.get("userListId")
 if not str(uid).isdigit():raise ValueError("userListId is not numeric: "+repr(uid))
 uid=int(uid);allres={}
 for lib in LIBS:
  obj=json.loads(call(BASE+"/enrich?"+urlencode({"userListId":uid,"backgroundType":lib})));data=obj.get(lib) if isinstance(obj,dict) else obj
  if not isinstance(data,list) or not data:raise ValueError("Empty response for "+lib)
  for row in data:
   if not isinstance(row,list) or len(row)!=9:raise ValueError("Unexpected response row for "+lib+": "+repr(row))
   p=float(row[6])
   if not 0<=p<=1:raise ValueError("Adjusted p outside 0..1 for "+lib)
  allres[lib]=data
 hits=[];coverage=[]
 for lib,data in allres.items():
  ranked=sorted(data,key=lambda r:float(r[6]));rank={id(r):i+1 for i,r in enumerate(ranked)}
  for kw in KEYWORDS:
   m=[r for r in data if kw.lower() in str(r[1]).lower()];coverage.append({"keyword":kw,"library":lib,"hit_count":len(m),"min_adj_p_value":min((float(r[6]) for r in m),default=0)})
   for r in m:hits.append({"library":lib,"keyword":kw,"term_short":short(str(r[1])),"rank_in_library":rank[id(r)],"adj_p_value":r[6],"combined_score":r[4],"overlap_genes":";".join(genes(r[5]))})
 if len(hits)!=sum(int(x["hit_count"]) for x in coverage):raise ValueError("hits/coverage count mismatch")
 sig=[r for r in allres[LIBS[0]] if float(r[6])<.05];freq={g:sum(g in genes(r[5]) for r in sig) for g in gl};frac={g:(freq[g]/len(sig) if sig else 0) for g in gl}
 with open(OUT[0],"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(hits[0]));w.writeheader();w.writerows(hits)
 with open(OUT[1],"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(coverage[0]));w.writeheader();w.writerows(coverage)
 with open(OUT[2],"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=["gene","count","fraction_of_significant_terms","significant_term_count"]);w.writeheader();w.writerows({"gene":g,"count":freq[g],"fraction_of_significant_terms":frac[g],"significant_term_count":len(sig)} for g in gl)
 with open(OUT[3],"w",encoding="utf-8") as f:
  f.write("# Enrichr targeted summary v1\n\nDate: "+date.today().isoformat()+f"\nuserListId: {uid}\n\n")
  for lib,data in allres.items():f.write(f"## {lib}\nTotal terms: {len(data)}\nSignificant terms (adj p < 0.05): {sum(float(r[6])<.05 for r in data)}\n\n")
  for kw in KEYWORDS:
   cc=[x for x in coverage if x["keyword"]==kw];m=[x for x in cc if x["hit_count"]];f.write(f"### {kw}\nHits: {sum(x['hit_count'] for x in cc)}; minimum adj p: {min((x['min_adj_p_value'] for x in m),default=0)}; libraries: {', '.join(x['library'] for x in m) if m else 'not covered in this library'}\n\n")
  f.write("## LINCS significant-term gene frequency (top 6)\n\n| gene | count | fraction |\n|---|---:|---:|\n");[f.write(f"| {g} | {freq[g]} | {frac[g]:.6f} |\n") for g in sorted(gl,key=lambda x:(-freq[x],x))[:6]]
 with open(OUT[4],"w",encoding="utf-8") as f:f.write("# Enrichr targeted log v1\n\n"+"\n".join(f"{m} {u} response={s} bytes={n}" for m,u,s,n in log)+"\n")
 print("userListId:",uid);print("hits:",len(hits));print("significant LINCS terms:",len(sig));print("top LINCS genes:",sorted(gl,key=lambda x:(-freq[x],x))[:6])
if __name__=="__main__":
 try:main()
 except Exception:print(traceback.format_exc(),end="");raise
