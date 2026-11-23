import csv
import os
import traceback

OUT_CSV="gene_evidence_table_v2.csv"; OUT_MD="gene_evidence_notes_v2.md"
Y={"KDM5D","DDX3Y","ZFY","USP9Y","RPS4Y1","UTY","EIF1AY"}

def read(path, delimiter=","):
    with open(path,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f,delimiter=delimiter))
def pmids(v): return {x.strip() for x in str(v or "").replace(";","|").split("|") if x.strip()}
def group(r): return "deltamethrin" if r.get("cas_rn","").strip()=="52820-00-5" else r.get("chemical_name","").strip().lower()
def partners(rows,symbols,threshold=None):
    out={s:{} for s in symbols}; valid=0
    for r in rows:
        try: score=float(r.get("score",0))
        except ValueError: continue
        if threshold is not None and score < threshold: continue
        a=r.get("preferredName_A","").strip(); b=r.get("preferredName_B","").strip()
        if a in out and b in out:
            valid+=1; out[a][b]=score; out[b][a]=score
    return out,valid

def main():
    if os.path.exists(OUT_CSV) or os.path.exists(OUT_MD): raise FileExistsError("Refusing to run because v2 output already exists")
    union=read("union_gene_ids_v1.csv"); selected=[r for r in union if r.get("gene_type")=="protein-coding" and r.get("entrez_geneid","").strip()]
    if len(selected)!=24: raise ValueError(f"Expected 24 protein-coding genes; found {len(selected)}")
    symbols=[r["symbol"].strip() for r in selected]; symbolset=set(symbols)
    fullrows=read("string_network_full_v1.tsv", "\t"); physrows=read("string_network_physical_v1.tsv", "\t")
    required={"preferredName_A","preferredName_B","score"}
    checks=[]
    for name,rows in [("full",fullrows),("physical",physrows)]: checks.append((name+" required columns",required.issubset(set(rows[0]) if rows else set()),sorted(required-set(rows[0] if rows else set()))))
    full,full_both=partners(fullrows,symbols,.700); physical,physical_both=partners(physrows,symbols,None)
    full_degree=sum(len(x) for x in full.values()); physical_degree=sum(len(x) for x in physical.values())
    checks += [("full degree identity",full_degree==2*full_both,(full_degree,2*full_both)),("physical degree identity",physical_degree==2*physical_both,(physical_degree,2*physical_both))]
    py=read("ctd_pyrethroid_hits_v4.csv"); incb=read("ctd_incb_hits_v4.csv"); kegg=read("kegg_gene_pathways_v1.csv")
    ctd={s:{"py":{},"incb":{}} for s in symbols}
    for kind,rows in (("py",py),("incb",incb)):
        for r in rows:
            s=r.get("query_symbol","").strip()
            if s in ctd: ctd[s][kind].setdefault(group(r),set()).update(pmids(r.get("pmids")))
    kp={s:set() for s in symbols}
    for r in kegg:
        s=r.get("symbol","").strip(); pid=r.get("pathway_id","").strip(); name=r.get("pathway_name","").replace(" - Homo sapiens (human)","").strip()
        if s in kp and pid: kp[s].add(pid+" "+name if name else pid)
    rows=[]
    for r in selected:
        s=r["symbol"].strip(); p=ctd[s]["py"]; i=ctd[s]["incb"]
        rows.append({"symbol":s,"entrez_geneid":r.get("entrez_geneid",""),"gene_type":r.get("gene_type",""),"model_support":r.get("model_support",""),"group_direction":r.get("group_direction",""),"platform_direction":r.get("platform_direction",""),"sex_linked_flag":"Y-linked" if s in Y else "not Y-linked" if s=="RPL3L" else "","ctd_pyrethroid_chem_count":len(p),"ctd_pyrethroid_chems":"; ".join(sorted(p)),"ctd_pyrethroid_pmid_count":len(set().union(*p.values())) if p else 0,"ctd_incb_chem_count":len(i),"ctd_incb_chems":"; ".join(sorted(i)),"ctd_incb_pmid_count":len(set().union(*i.values())) if i else 0,"string_full_degree":len(full[s]),"string_full_partners":"; ".join(f"{x} ({v:.3f})" for x,v in sorted(full[s].items())),"string_physical_degree":len(physical[s]),"kegg_pathway_count":len(kp[s]),"kegg_pathways":"; ".join(sorted(kp[s]))})
    checks += [("24 output rows",len(rows)==24,len(rows)),("unique symbols",len({r["symbol"] for r in rows})==24,len({r["symbol"] for r in rows}))]
    failed=[x for x in checks if not x[1]]
    if failed: raise ValueError("Self-validation failed: "+repr(failed))
    ctd0=[s for s in symbols if not ctd[s]["py"] and not ctd[s]["incb"]]; string0=[s for s in symbols if not full[s] and not physical[s]]; kegg0=[s for s in symbols if not kp[s]]; all0=[s for s in symbols if s in ctd0 and s in string0 and s in kegg0]
    fields=list(rows[0])
    with open(OUT_CSV,"w",encoding="utf-8-sig",newline="") as f: w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    with open(OUT_MD,"w",encoding="utf-8") as f:
        f.write("# Gene evidence table v2\n\n## Self-validation\n\n| Check | Result | Value |\n|---|---|---|\n")
        for name,ok,val in checks: f.write(f"| {name} | {'PASS' if ok else 'FAIL'} | {val} |\n")
        f.write("\n## Inputs\n- union_gene_ids_v1.csv: 24 selected genes\n- ctd_pyrethroid_hits_v4.csv\n- ctd_incb_hits_v4.csv\n- string_network_full_v1.tsv (TSV)\n- string_network_physical_v1.tsv (TSV)\n- kegg_gene_pathways_v1.csv\n\n")
        f.write("## STRING-connected genes\n")
        for s in symbols:
            if full[s]: f.write(f"- {s} ({len(full[s])} neighbors): "+"; ".join(sorted(full[s]))+"\n")
        f.write("\n## Zero evidence\n- CTD: "+(", ".join(ctd0) if ctd0 else "none")+"\n- STRING: "+(", ".join(string0) if string0 else "none")+"\n- KEGG: "+(", ".join(kegg0) if kegg0 else "none")+"\n- All three: "+(", ".join(all0) if all0 else "none")+"\n\n")
        f.write("v1 notes의 STRING zero 목록은 TSV를 쉼표 구분자로 읽은 버그 때문에 틀렸다.\n")
    print("Self-validation: all PASS")
    for name,ok,val in checks: print(name, "PASS", val)
    print("STRING connected:", [(s,len(full[s])) for s in symbols if full[s]])
    print("All-three-zero:",all0)

if __name__=="__main__":
    try: main()
    except Exception: traceback.print_exc(); raise
