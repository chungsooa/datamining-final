import csv, json, os, re, time, traceback
from datetime import date
from urllib.parse import quote
from urllib.request import Request, urlopen

UA="Mozilla/5.0 (compatible; uniprot-reactome-query/1.0)"; last=0.; log=[]; errors=[]
OUT=["uniprot_genes_v1.csv","reactome_enrichment_v1.csv","reactome_gene_pathways_v1.csv","uniprot_reactome_summary_v1.md","uniprot_reactome_log_v1.md"]
def request(url,method="GET",data=None,ctype=None):
 global last
 wait=1-(time.monotonic()-last)
 if wait>0:time.sleep(wait)
 for attempt in (1,2):
  try:
   h={"User-Agent":UA};
   if ctype:h["Content-Type"]=ctype
   with urlopen(Request(url,data=data,method=method,headers=h),timeout=90) as r:body=r.read().decode("utf-8",errors="replace");status=r.status
   last=time.monotonic();log.append((method,url,status,len(body)));return body
  except Exception as e:
   last=time.monotonic();msg=f"{type(e).__name__}: {e}"
   if attempt==1:time.sleep(3);continue
   errors.append(f"{method} {url}\n{msg}");raise RuntimeError(f"Request failed after retry: {method} {url}\n{msg}") from e
def trunc(x):return str(x or "").replace("\n"," ").strip()[:150]
def vals(x,n=3):return "; ".join(str(x or "").split("; ")[:n])
def main():
 old=[x for x in OUT if os.path.exists(x)]
 if old:raise FileExistsError("Refusing to run because output exists: "+", ".join(old))
 with open("gene_evidence_table_v2.csv",encoding="utf-8-sig",newline="") as f:rows=list(csv.DictReader(f))
 symbols=[r.get("symbol","").strip() for r in rows]
 if len(symbols)!=24 or len(set(symbols))!=24:raise ValueError(f"Expected 24 unique genes; found {len(symbols)}")
 uni=[];failed=[];accessions={}
 for sym in symbols:
  url="https://rest.uniprot.org/uniprotkb/search?query=gene_exact:"+quote(sym)+"%20AND%20organism_id:9606%20AND%20reviewed:true&fields=accession,gene_primary,protein_name,cc_function,cc_subcellular_location,cc_tissue_specificity,go_p,go_c&format=tsv&size=1"
  try:
   text=request(url);lines=text.splitlines()
   if len(lines)<2:failed.append(sym);continue
   head=lines[0].split("\t");data=lines[1].split("\t");row=dict(zip(head,data));acc=row.get("Entry","")
   if not acc:failed.append(sym);continue
   accessions[sym]=acc;uni.append({"symbol":sym,"accession":acc,"protein_name":row.get("Protein names","").strip(),"function":trunc(row.get("Function [CC]")),"subcellular_location":trunc(row.get("Subcellular location [CC]")),"tissue_specificity":trunc(row.get("Tissue specificity [CC]")),"go_p":vals(row.get("Gene Ontology (biological process)")),"go_c":vals(row.get("Gene Ontology (cellular component)"))})
  except Exception as e:failed.append(sym);errors.append(f"{sym}: {type(e).__name__}: {e}")
 if not uni:raise ValueError("No UniProt records succeeded")
 body="\n".join(symbols)+"\n";rtext=request("https://reactome.org/AnalysisService/identifiers/projection","POST",body.encode(),"text/plain")
 try:robj=json.loads(rtext)
 except Exception as e:raise ValueError("Reactome response was not JSON; first 1000 chars: "+rtext[:1000]) from e
 pathways=robj.get("pathways") if isinstance(robj,dict) else None
 if not isinstance(pathways,list):raise ValueError("Unexpected Reactome response structure; first 1000 chars: "+rtext[:1000])
 enrichment=[]
 for p in pathways:
  ent=p.get("entities",{}) if isinstance(p,dict) else {}
  try:fdr=float(ent.get("fdr"))
  except Exception:continue
  if not 0<=fdr<=1:raise ValueError("Reactome FDR outside 0..1: "+repr(p))
  enrichment.append({"pathway_name":p.get("name",""),"stId":p.get("stId","") ,"p_value":ent.get("pValue",""),"FDR":fdr,"found_genes":ent.get("found",""),"total_genes":ent.get("total","")})
 if not enrichment:raise ValueError("Reactome pathways response was empty")
 gene_paths=[]
 for sym in symbols:
  acc=accessions.get(sym,"");count=0;names=[]
  if acc:
   url="https://reactome.org/ContentService/data/mapping/UniProt/"+quote(acc)+"/pathways?species=9606"
   try:
    obj=json.loads(request(url));arr=obj if isinstance(obj,list) else obj.get("pathways",[]) if isinstance(obj,dict) else []
    names=[(x.get("displayName") or x.get("name") or "") for x in arr if isinstance(x,dict) and (x.get("displayName") or x.get("name"))];count=len(names)
   except Exception as e:errors.append(f"{sym}: {type(e).__name__}: {e}")
  gene_paths.append({"symbol":sym,"accession":acc,"pathway_count":count,"top_pathways":"; ".join(names[:5])})
 with open(OUT[0],"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(uni[0]));w.writeheader();w.writerows(uni)
 with open(OUT[1],"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(enrichment[0]));w.writeheader();w.writerows(sorted(enrichment,key=lambda x:x["FDR"]))
 with open(OUT[2],"w",encoding="utf-8-sig",newline="") as f:w=csv.DictWriter(f,fieldnames=list(gene_paths[0]));w.writeheader();w.writerows(gene_paths)
 sig=[x for x in enrichment if x["FDR"]<.05]
 with open(OUT[3],"w",encoding="utf-8") as f:
  f.write("# UniProt and Reactome summary v1\n\nDate: "+date.today().isoformat()+f"\nUniProt success: {len(uni)}; failed: {len(failed)}; failed symbols: {', '.join(failed) if failed else 'none'}\n\nReactome pathways with FDR < 0.05: {len(sig)}\n")
  for x in sorted(sig,key=lambda x:x["FDR"]):f.write(f"- {x['pathway_name']} ({x['stId']}) — FDR {x['FDR']}\n")
  f.write("\n## Gene pathway counts\n| Symbol | Accession | Pathway count | Top pathways |\n|---|---|---:|---|\n");[f.write(f"| {x['symbol']} | {x['accession']} | {x['pathway_count']} | {x['top_pathways']} |\n") for x in gene_paths]
 with open(OUT[4],"w",encoding="utf-8") as f:f.write("# UniProt/Reactome query log\n\n"+"\n".join(f"{m} {u} response={s} bytes={n}" for m,u,s,n in log)+"\n\nErrors:\n"+"\n".join(errors)+"\n")
 if len(uni)+len(failed)!=24:raise ValueError("UniProt output plus failed count is not 24")
 print("UniProt success/failed:",len(uni),len(failed));print("Reactome significant:",len(sig));print("zero pathway genes:",[x["symbol"] for x in gene_paths if x["pathway_count"]==0])
if __name__=="__main__":
 try:main()
 except Exception:print(traceback.format_exc(),end="");raise
