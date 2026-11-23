import csv
import os
import traceback

OUT = ["gene_evidence_table_v1.csv", "gene_evidence_notes_v1.md"]
Y = {"KDM5D","DDX3Y","ZFY","USP9Y","RPS4Y1","UTY","EIF1AY"}

def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))
def pmids(v): return {x.strip() for x in str(v or "").replace(";", "|").split("|") if x.strip()}
def chem_group(r):
    cas=r.get("cas_rn","").strip()
    if cas == "52820-00-5": return "deltamethrin"
    return r.get("chemical_name","").strip().lower()

def string_partners(rows, symbols):
    out={s:{} for s in symbols}
    for r in rows:
        try: score=float(r.get("score", "0"))
        except ValueError: continue
        if score < .700: continue
        a=r.get("preferredName_A","").strip(); b=r.get("preferredName_B","").strip()
        if a in out and b: out[a][b]=score
        if b in out and a: out[b][a]=score
    return out

def main():
    existing=[x for x in OUT if os.path.exists(x)]
    if existing: raise FileExistsError("Refusing to run because output already exists: "+", ".join(existing))
    union=read("union_gene_ids_v1.csv")
    selected=[r for r in union if r.get("gene_type","")=="protein-coding" and r.get("entrez_geneid","").strip()]
    if len(selected)!=24: raise ValueError(f"Expected 24 genes; found {len(selected)}")
    symbols=[r["symbol"].strip() for r in selected]
    py=read("ctd_pyrethroid_hits_v4.csv"); incb=read("ctd_incb_hits_v4.csv")
    full=string_partners(read("string_network_full_v1.tsv"), symbols)
    physical=string_partners(read("string_network_physical_v1.tsv"), symbols)
    kegg=read("kegg_gene_pathways_v1.csv")
    ctd_by={s:{"py":{},"incb":{}} for s in symbols}
    for kind,rows in (("py",py),("incb",incb)):
        for r in rows:
            s=r.get("query_symbol","").strip()
            if s not in ctd_by: continue
            c=chem_group(r); ctd_by[s][kind].setdefault(c,set()).update(pmids(r.get("pmids")))
    kegg_by={s:set() for s in symbols}
    for r in kegg:
        s=r.get("symbol","").strip(); pid=r.get("pathway_id","").strip(); name=r.get("pathway_name","").strip()
        if s in kegg_by and pid: kegg_by[s].add(pid+" "+name if name else pid)
    rows=[]
    for r in selected:
        s=r["symbol"].strip(); p=ctd_by[s]["py"]; i=ctd_by[s]["incb"]; fp=full[s]; ph=physical[s]
        partners="; ".join(f"{x} ({v:.3f})" for x,v in sorted(fp.items()))
        pathways="; ".join(sorted(kegg_by[s]))
        rows.append({"symbol":s,"entrez_geneid":r.get("entrez_geneid",""),"gene_type":r.get("gene_type",""),"model_support":r.get("model_support",""),"group_direction":r.get("group_direction",""),"platform_direction":r.get("platform_direction",""),"sex_linked_flag":"Y-linked" if s in Y else "not Y-linked" if s=="RPL3L" else "","ctd_pyrethroid_chem_count":len(p),"ctd_pyrethroid_chems":"; ".join(sorted(p)),"ctd_pyrethroid_pmid_count":len(set().union(*p.values())) if p else 0,"ctd_incb_chem_count":len(i),"ctd_incb_chems":"; ".join(sorted(i)),"ctd_incb_pmid_count":len(set().union(*i.values())) if i else 0,"string_full_degree":len(fp),"string_full_partners":partners,"string_physical_degree":len(ph),"kegg_pathway_count":len(kegg_by[s]),"kegg_pathways":pathways})
    fields=list(rows[0])
    with open(OUT[0],"w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
    ctd0=[s for s in symbols if not ctd_by[s]["py"] and not ctd_by[s]["incb"]]
    string0=[s for s in symbols if not full[s] and not physical[s]]
    kegg0=[s for s in symbols if not kegg_by[s]]
    allzero=[s for s in symbols if s in ctd0 and s in string0 and s in kegg0]
    with open(OUT[1],"w",encoding="utf-8") as f:
        f.write("# Gene evidence table notes v1\n\n")
        f.write("## Inputs and row counts\n")
        for x,n in [("union_gene_ids_v1.csv",len(union)),("ctd_pyrethroid_hits_v4.csv",len(py)),("ctd_incb_hits_v4.csv",len(incb)),("string_network_full_v1.tsv",len(read("string_network_full_v1.tsv"))), ("string_network_physical_v1.tsv",len(read("string_network_physical_v1.tsv"))), ("kegg_gene_pathways_v1.csv",len(kegg))]: f.write(f"- {x}: {n} rows\n")
        f.write(f"- Output genes: {len(rows)}; all 24 included: {'yes' if len(rows)==24 else 'no'}\n\n")
        f.write("## Merge rules\n- CAS 52820-00-5 is grouped as deltamethrin with canonical_cas=52918-63-5 and alt_cas=52820-00-5.\n- PMIDs were deduplicated within each gene and chemical group.\n- STRING degree uses score ≥ 0.700.\n\n")
        f.write("## Genes with zero evidence\n")
        f.write("- CTD zero: "+(", ".join(ctd0) if ctd0 else "none")+"\n- STRING zero: "+(", ".join(string0) if string0 else "none")+"\n- KEGG zero: "+(", ".join(kegg0) if kegg0 else "none")+"\n- All three zero: "+(", ".join(allzero) if allzero else "none")+"\n\n")
        f.write("## Uncertainty\n- Sex-linked flags follow the requested explicit symbol list. RPL3L is explicitly marked not Y-linked; no additional uncertain classification was made.\n")
    print("rows:",len(rows),"all_24:",len(rows)==24)
    print("CTD pyrethroid genes:", [r["symbol"] for r in rows if int(r["ctd_pyrethroid_chem_count"])>0])
    print("all-zero genes:", allzero)

if __name__=="__main__":
    try: main()
    except Exception:
        traceback.print_exc(); raise
