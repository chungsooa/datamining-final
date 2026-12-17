import csv,json,os,re,time,traceback
from datetime import date
from urllib.parse import quote
from urllib.request import Request,urlopen
from urllib.error import HTTPError
UA="Mozilla/5.0 (compatible; reactome-query/1.0)";last=0.;logs=[];errs=[]
OUT=["reactome_enrichment_17_v2.csv","reactome_compare_24_vs_17_v2.csv","reactome_compound_search_v2.csv","reactome_summary_v2.md","reactome_log_v2.md"]
def req(url,method="GET",data=None,ctype=None):
 global last
 wait=1-(time.monotonic()-last)
 if wait>0:time.sleep(wait)
 for attempt in (1,2):
  try:
   h={"User-Agent":UA};
   if ctype:h["Content-Type"]=ctype
   with urlopen(Request(url,data=data,method=method,headers=h),timeout=90) as r:body=r.read().decode("utf-8",errors="replace");status=r.status
   last=time.monotonic();logs.append((method,url,status,len(body),"ok"));return body,status,"ok"
  except HTTPError as e:
   last=time.monotonic();body=e.read().decode("utf-8",errors="replace") if e.fp else ""
   if e.code==404:logs.append((method,url,404,len(body),"no_entry"));return body,404,"no_entry"
   if attempt==1:time.sleep(3);continue
   logs.append((method,url,e.code,len(body),"error"));errs.append(f"{method} {url}\nHTTPError {e.code}: {e.reason}");return body,e.code,"error"
  except Exception as e:
   last=time.monotonic();
   if attempt==1:time.sleep(3);continue
   msg=f"{type(e).__name__}: {e}";logs.append((method,url,0,0,"error"));errs.append(f"{method} {url}\n{msg}");return "",0,"error"
def main():
 old=[x for x in OUT if os.path.exists(x)]
 if old:raise FileExistsError("Refusing to run because output exists: "+", ".join(old))
 with open("enrichr_input_genes_v2.txt",encoding="utf-8") as f:syms=[x.strip() for x in f if x.strip()]
 if len(syms)!=17:raise ValueError(f"Expected 17 genes; found {len(syms)}")
 vtxt,vstatus,vstate=req("https://reactome.org/ContentService/data/database/version")
 if vstate!="ok" or not re.fullmatch(r"\s*\d+(?:\.\d+)?\s*",vtxt):raise ValueError("Reactome release is not numeric: "+repr(vtxt[:200]))
 release=vtxt.strip();body,statecode,state=req("https://reactome.org/AnalysisService/identifiers/projection","POST",("\n".join(syms)+"\n").encode(),"text/plain")
 if state!="ok":raise RuntimeError("Reactome enrichment request failed: "+state)
 try:obj=json.loads(body)
 except Exception as e:raise ValueError("Unexpected Reactome response; first 1000 chars: "+body[:1000]) from e
 paths=obj.get("pathways") if isinstance(obj,dict) else None
 if not isinstance(paths,list):raise ValueError("Unexpected Reactome response; first 1000 chars: "+body[:1000])
 token=obj.get("token","") if isinstance(obj,dict) else "";notfound=obj.get("identifiersNotFound",[]) if isinstance(obj,dict) else []
 enr=[];selected=[]
 for p in paths:
  if not isinstance(p,dict):continue
  e=p.get("entities",{});fdr=e.get("fdr")
  if fdr is None:continue
  fdr=float(fdr)
  if not 0<=fdr<=1:raise ValueError("FDR outside 0..1: "+repr(p))
  selected.append((p,fdr));enr.append({"pathway_name":p.get("name",""),"stId":p.get("stId",""),"p_value":e.get("pValue",""),"FDR":fdr,"found_genes":e.get("found",""),"total_genes":e.get("total",""),"found_symbols":"","note":""})
 top={x[0].get("stId") for x in sorted(selected,key=lambda x:x[1])[:20]};need={x[0].get("stId") for x in selected if x[1]<.05}|top
 for row,pair in zip(enr,selected):
  p,fdr=pair
  if p.get("stId") not in need or not p.get("entities",{}).get("found"):continue
  if not token:row["note"]="token unavailable";continue
  u="https://reactome.org/AnalysisService/token/"+quote(token)+"/found/entities/"+quote(p.get("stId",""))+"?resource=TOTAL";txt,code,st=req(u)
  if st!="ok":row["note"]="found entity request status="+st;continue
  try:
   q=json.loads(txt);arr=q if isinstance(q,list) else q.get("entities",[]) if isinstance(q,dict) else []
   vals=[]
   for x in arr:
    if isinstance(x,str):vals.append(x)
    elif isinstance(x,dict):vals.append(x.get("name") or x.get("displayName") or x.get("geneName") or x.get("identifier") or "")
   row["found_symbols"]="; ".join(x for x in vals if x)
  except Exception as e:row["note"]="could not parse found entities: "+str(e)
 with open("reactome_enrichment_v1.csv",encoding="utf-8-sig",newline="") as f:oldrows=list(csv.DictReader(f))
 oldsig={r["stId"]:float(r["FDR"]) for r in oldrows if r.get("FDR") and float(r["FDR"])<.05};newmap={r["stId"]:r for r in enr};allids=set(oldsig)|{r["stId"] for r in enr if r["FDR"]<.05};comp=[]
 for sid in sorted(allids):
  a=oldsig.get(sid);b=newmap.get(sid);bf=b["FDR"] if b else None;status="both_sig" if a is not None and bf is not None and bf<.05 else "only_24" if a is not None else "only_17";comp.append({"stId":sid,"pathway_name":b["pathway_name"] if b else next((r.get("pathway_name","") for r in oldrows if r.get("stId")==sid),""),"fdr_24":a if a is not None else "NA","fdr_17":bf if bf is not None else "NA","status":status})
 if sum(x["status"] in ("both_sig","only_24") for x in comp)!=49:raise ValueError("Comparison validation failed against 49 significant 24-gene pathways")
 compounds=[]
 for kw in ["permethrin","deltamethrin","decamethrin","bifenthrin","cypermethrin","prallethrin","piperonyl butoxide"]:
  u="https://reactome.org/ContentService/search/query?query="+quote(kw)+"&species=Homo%20sapiens";txt,code,st=req(u);hits=[]
  if st=="ok":
   try:
    q=json.loads(txt);hits=q.get("results",[]) if isinstance(q,dict) else q;hits=hits if isinstance(hits,list) else []
   except Exception:st="error";errs.append(u+"\nInvalid JSON response")
  compounds.append({"keyword":kw,"hit_count":len(hits),"top_names":"; ".join((x.get("name","") if isinstance(x,dict) else str(x)) for x in hits[:5]),"status":"no_entry" if len(hits)==0 and st=="ok" else st,"date":date.today().isoformat()})
 with open(OUT[0],"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(enr[0]));w.writeheader();w.writerows(sorted(enr,key=lambda x:x["FDR"]))
 with open(OUT[1],"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(comp[0]));w.writeheader();w.writerows(comp)
 with open(OUT[2],"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(compounds[0]));w.writeheader();w.writerows(compounds)
 sig17=[r for r in enr if r["FDR"]<.05];cnt={x["status"]:sum(y["status"]==x["status"] for y in comp) for x in comp}
 with open(OUT[3],"w",encoding="utf-8") as f:
  f.write(f"# Reactome v2\n\nRelease: {release}\nDate: {date.today().isoformat()}\nUnmapped symbols: {', '.join(notfound) if notfound else 'none'}\n\n17-gene FDR<0.05 pathways: {len(sig17)}\n");[f.write(f"- {r['pathway_name']} — FDR {r['FDR']} — {r['found_symbols']}\n") for r in sorted(sig17,key=lambda x:x['FDR'])];f.write(f"\nComparison counts: both_sig={cnt.get('both_sig',0)}, only_24={cnt.get('only_24',0)}, only_17={cnt.get('only_17',0)}\n\nOnly-24 top 10:\n");[f.write("- "+x["pathway_name"]+"\n") for x in [z for z in comp if z["status"]=="only_24"][:10]];f.write("\n## Compound search\n");[f.write(f"- {x['keyword']}: {x['status']}, hits={x['hit_count']}, {x['top_names']}\n") for x in compounds]
 with open(OUT[4],"w",encoding="utf-8") as f:f.write("# Reactome query log\n\n"+"\n".join(f"{m} {u} response={c} bytes={n} status={s}" for m,u,c,n,s in logs)+"\n\nErrors/no-entry:\n"+"\n".join(errs)+"\n")
 print("release:",release);print("17 significant:",len(sig17));print("comparison:",cnt);print("compound statuses:",[(x["keyword"],x["status"],x["hit_count"]) for x in compounds]);print("no_entry/error:",sum(x["status"]=="no_entry" for x in compounds),sum(x["status"]=="error" for x in compounds))
if __name__=="__main__":
 try:main()
 except Exception:print(traceback.format_exc(),end="");raise
