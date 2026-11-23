import csv
import os
import traceback
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

PY_CAS = {"permethrin":"52645-53-1", "decamethrin":"52820-00-5", "bifenthrin":"82657-04-3"}
CORE_CAS = {"prallethrin":"23031-36-9", **PY_CAS, "piperonyl butoxide":"51-03-6"}
COLLAPSE = {"AR.L":"AR", "ESR1.L":"ESR1", "ESR2A":"ESR2", "ESR2B":"ESR2"}
Y = {"KDM5D","DDX3Y","ZFY","USP9Y","RPS4Y1","UTY","EIF1AY"}
OUT = ["fig_network_A_geo_genes_v3.png","fig_network_B_prallethrin_pair_v3.png","fig_matrix_C_evidence_v3.png","network_edges_used_v3.csv","network_notes_v3.md"]

def read(p):
    with open(p, encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))
def pmids(v): return {x.strip() for x in str(v or "").replace(";","|").split("|") if x.strip()}
def canonical(s): return COLLAPSE.get(str(s or "").strip(), str(s or "").strip())
def edge_width(n): return min(6, .8+.5*n)
def fill(d): return "#4daf4a" if "up" in str(d).lower() else "#377eb8" if "down" in str(d).lower() else "#bdbdbd"
def direction_symbol(ds):
    ds={x for x in ds if x in ("up","down")}
    return "↑" if ds=={"up"} else "↓" if ds=={"down"} else "±" if ds=={"up","down"} else "●"
def dirs(*vals):
    out=set()
    for v in vals:
        s=str(v or "").lower()
        if "up" in s: out.add("up")
        if "down" in s: out.add("down")
    return out
def action_dirs(v):
    s=str(v or "").lower()
    return {x for x in ("up" if "increases^" in s else "", "down" if "decreases^" in s else "") if x}

def main():
    existing=[x for x in OUT if os.path.exists(x)]
    if existing: raise FileExistsError("Refusing to overwrite: "+", ".join(existing))
    names=["ctd_pyrethroid_hits_v4.csv","ctd_incb_hits_v4.csv","ctd_chemical_first_v4.csv","ctd_pair_shared_genes_v2.csv","union_gene_ids_v1.csv"]
    py,incb,chem,pair,union=[read(x) for x in names]
    required={names[0]:["query_symbol","query_geneid","cas_rn","chemical_name","organism","pmids","group_direction","platform_direction"], names[1]:["query_symbol","query_geneid","cas_rn","chemical_name","organism","pmids","group_direction","platform_direction"], names[2]:["chemical_name","cas_rn","gene_symbol","gene_id","organism","interaction_actions","pmids"], names[4]:["symbol","entrez_geneid","gene_type","model_support","group_direction","platform_direction"]}
    missing=[]
    for n,cols in required.items():
        got=set((py if n==names[0] else incb if n==names[1] else chem if n==names[2] else union)[0]) if (py if n==names[0] else incb if n==names[1] else chem if n==names[2] else union) else set()
        missing += [n+":"+c for c in cols if c not in got]
    if missing: raise KeyError("Missing columns: "+", ".join(missing))
    umap={r["entrez_geneid"].strip():r for r in union if r.get("entrez_geneid","").strip()}
    prot={k:v for k,v in umap.items() if v.get("gene_type")=="protein-coding"}
    dir_by=defaultdict(set)
    for r in union: dir_by[canonical(r.get("symbol"))] |= dirs(r.get("group_direction"),r.get("platform_direction"))
    incb_cas={r.get("cas_rn","").strip() for r in incb if r.get("cas_rn","").strip()}
    A={}
    for r in py+incb:
        gid=r.get("query_geneid","").strip(); cas=r.get("cas_rn","").strip()
        if gid not in prot or (cas not in PY_CAS.values() and cas not in incb_cas): continue
        c=next((n for n,x in PY_CAS.items() if x==cas), r.get("chemical_name","").strip().lower())
        e=A.setdefault((c,gid),{"pmids":set(),"orgs":set(),"group":"pyrethroid" if cas in PY_CAS.values() else "INCB"})
        e["pmids"] |= pmids(r.get("pmids")); e["orgs"].add(r.get("organism",""))
    genes=sorted({g for c,g in A},key=lambda g:(-sum(len(e["pmids"]) for (c,x),e in A.items() if x==g),prot[g].get("symbol",g)))
    chems=sorted({c for c,g in A},key=lambda c:(0 if c in PY_CAS else 1,c)); top=[c for c in chems if c in PY_CAS]; bot=[c for c in chems if c not in PY_CAS]
    fig,ax=plt.subplots(figsize=(17,max(8,.3*len(genes)+4))); cp={c:(.12,.92-i*.07) for i,c in enumerate(top+bot)}; gp={g:(.84,1-(i+1)/(len(genes)+1)) for i,g in enumerate(genes)}
    for (c,g),e in A.items(): ax.plot([cp[c][0],gp[g][0]],[cp[c][1],gp[g][1]],color="#e67e22" if e["group"]=="pyrethroid" else "#636363",lw=edge_width(len(e["pmids"])),ls="-" if "Homo sapiens" in e["orgs"] else "--",alpha=.55)
    for c,p in cp.items(): ax.scatter(*p,s=220,color="#f4a261",edgecolor="black",zorder=3); ax.text(p[0]-.015,p[1],c,ha="right",va="center",fontsize=8)
    for g,p in gp.items():
        r=prot[g]; ax.scatter(*p,s=170,color="#bdbdbd" if r.get("symbol") in Y else fill(r.get("group_direction") or r.get("platform_direction")),edgecolor={"both":"black","group_only":"red","platform_only":"purple"}.get(r.get("model_support"),"black"),linewidth=2,zorder=3); ax.text(p[0]+.015,p[1],r.get("symbol",g),ha="left",va="center",fontsize=8)
    if top and bot: ax.axhline((cp[top[-1]][1]+cp[bot[0]][1])/2,color="black",lw=.6)
    if top: ax.text(.03,cp[top[0]][1]+.04,"Pyrethroids",transform=ax.transAxes,weight="bold")
    if bot: ax.text(.03,cp[bot[0]][1]-.04,"INCB-controlled substances",transform=ax.transAxes,weight="bold")
    ax.set_title("Figure A: CTD chemical-gene evidence network"); ax.text(.5,-.03,"Exploratory; CTD literature-curated reports; not proof of mixture effects.",transform=ax.transAxes,ha="center",fontsize=9); ax.axis("off")
    handles=[Line2D([0],[0],marker="o",color="w",label="up in MDD",markerfacecolor="#4daf4a",markersize=8),Line2D([0],[0],marker="o",color="w",label="down in MDD",markerfacecolor="#377eb8",markersize=8),Line2D([0],[0],marker="o",color="w",label="Y-linked possible sex confound",markerfacecolor="#bdbdbd",markersize=8),Line2D([0],[0],marker="o",color="black",label="both models",markerfacecolor="white"),Line2D([0],[0],marker="o",color="red",label="group_only",markerfacecolor="white"),Line2D([0],[0],marker="o",color="purple",label="platform_only",markerfacecolor="white"),Line2D([0],[0],color="#777",label="Homo sapiens evidence"),Line2D([0],[0],color="#777",ls="--",label="non-human only")]; ax.legend(handles=handles,loc="upper center",bbox_to_anchor=(.5,1.03),ncol=4,fontsize=8,frameon=False); fig.tight_layout(); fig.savefig(OUT[0],dpi=300,bbox_inches="tight"); plt.close(fig)
    B=defaultdict(lambda:defaultdict(lambda:{"pmids":set(),"orgs":set(),"orig":set(),"dirs":set()}))
    for r in chem:
        if r.get("cas_rn","").strip() not in CORE_CAS.values(): continue
        c=next(n for n,x in CORE_CAS.items() if x==r["cas_rn"].strip()); g=canonical(r.get("gene_symbol")); e=B[c][g]; e["pmids"]|=pmids(r.get("pmids")); e["orgs"].add(r.get("organism","")); e["orig"].add(r.get("gene_symbol","")); e["dirs"]|=action_dirs(r.get("interaction_actions"))
    bgenes=set(B["prallethrin"]) & (set(B["permethrin"])|set(B["piperonyl butoxide"])); b_edges={(c,g):B[c][g] for g in bgenes for c in ("prallethrin","permethrin","piperonyl butoxide") if g in B[c]}
    fig,ax=plt.subplots(figsize=(13,max(7,.4*len(bgenes)+3))); xp={"prallethrin":(.12,.7),"permethrin":(.12,.45),"piperonyl butoxide":(.12,.2)}; xg={g:(.82,1-(i+1)/(len(bgenes)+1)) for i,g in enumerate(sorted(bgenes))}
    for (c,g),e in b_edges.items(): ax.plot([xp[c][0],xg[g][0]],[xp[c][1],xg[g][1]],color="#e67e22",lw=edge_width(len(e["pmids"])))
    for c,p in xp.items(): ax.scatter(*p,s=300,color="#f4a261",edgecolor="black"); ax.text(p[0]-.02,p[1],c,ha="right",va="center")
    for g,p in xg.items():
        in_geo=any(canonical(r.get("symbol"))==g for r in union); single=len(B["prallethrin"][g]["pmids"])==1; ax.scatter(*p,s=200,color="#bdbdbd" if not in_geo else fill(next((r.get("group_direction") or r.get("platform_direction") for r in union if canonical(r.get("symbol"))==g),"")),edgecolor="grey" if not in_geo else "black",linewidth=2,linestyle=":" if single else "-"); ax.text(p[0]+.02,p[1],g,ha="left",va="center")
    h=[Line2D([0],[0],marker="o",color="w",label="up in MDD",markerfacecolor="#4daf4a",markersize=8),Line2D([0],[0],marker="o",color="w",label="down in MDD",markerfacecolor="#377eb8",markersize=8),Line2D([0],[0],marker="o",color="w",label="not a GEO DEG",markerfacecolor="#bdbdbd",markersize=8),Line2D([0],[0],color="black",label="edge width = distinct PMIDs"),Line2D([0],[0],marker="o",color="black",ls=":",label="dotted outline = prallethrin evidence from a single PMID",markerfacecolor="white")]; ax.legend(handles=h,loc="upper center",bbox_to_anchor=(.5,1.05),ncol=2,fontsize=8,frameon=False); ax.set_title("Figure B: prallethrin shared-gene network"); ax.text(.5,-.03,"Exploratory; shared CTD reports are not proof of synergy or causation.",transform=ax.transAxes,ha="center",fontsize=9); ax.axis("off"); fig.tight_layout(); fig.savefig(OUT[1],dpi=300,bbox_inches="tight"); plt.close(fig)
    incb_by={(r.get("cas_rn","").strip(),canonical(r.get("query_symbol"))):r for r in incb if r.get("cas_rn")}; incb_names={r.get("cas_rn","").strip():r.get("chemical_name","").strip().lower() for r in incb if r.get("cas_rn")}; cols=["prallethrin","permethrin","decamethrin","bifenthrin","piperonyl butoxide"]+list(dict.fromkeys(incb_names.values())); M=defaultdict(lambda:{"pmids":set(),"dirs":set(),"group":""})
    for r in chem:
        c=next((n for n,x in CORE_CAS.items() if x==r.get("cas_rn","").strip()),None)
        if c: e=M[(c,canonical(r.get("gene_symbol")))]; e["pmids"]|=pmids(r.get("pmids")); e["dirs"]|=action_dirs(r.get("interaction_actions")); e["group"]="pyrethroid"
    for r in incb:
        cas=r.get("cas_rn","").strip(); c=incb_names.get(cas)
        if c: e=M[(c,canonical(r.get("query_symbol")))]; e["pmids"]|=pmids(r.get("pmids")); e["group"]="INCB"
    rows=sorted({g for c,g in A}|bgenes); fig,ax=plt.subplots(figsize=(max(11,len(cols)*1.1),max(7,.35*len(rows)+3)))
    for yi,g in enumerate(rows):
        for xi,c in enumerate(cols):
            e=M.get((c,g)); n=len(e["pmids"]) if e else 0
            if n: ax.scatter(xi,yi,s=35+22*n,color="#e67e22" if e["group"]=="pyrethroid" else "#636363",alpha=.8); ax.text(xi,yi,direction_symbol(e["dirs"]),ha="center",va="center",fontsize=7)
    ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols,rotation=55,ha="right"); ax.set_yticks(range(len(rows))); ax.set_yticklabels(rows); ax.set_xlabel("Chemical"); ax.set_ylabel("Gene"); ax.set_title("Figure C: CTD evidence dot matrix"); ax.text(.5,-.16,"Dot size = distinct PMIDs; ↑/↓/±/● = interaction-action direction. Exploratory.",transform=ax.transAxes,ha="center",fontsize=9); fig.tight_layout(); fig.savefig(OUT[2],dpi=300,bbox_inches="tight"); plt.close(fig)
    out=[]
    for (c,g),e in A.items(): out.append({"figure":"A","source":c,"target":prot[g].get("symbol",g),"gene_id":g,"distinct_pmid_count":len(e["pmids"]),"edge_width":edge_width(len(e["pmids"])),"organisms":"|".join(sorted(e["orgs"])),"chemical_group":e["group"]})
    for (c,g),e in b_edges.items(): out.append({"figure":"B","source":c,"target":g,"gene_id":"","distinct_pmid_count":len(e["pmids"]),"edge_width":edge_width(len(e["pmids"])),"organisms":"|".join(sorted(e["orgs"])),"chemical_group":"pyrethroid","collapsed_flag":"yes" if any(x!=g for x in e["orig"]) else "no","collapse_note":"|".join(sorted(e["orig"]))})
    with open(OUT[3],"w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    all_ctd_ids={r.get("query_geneid","").strip() for r in py+incb if r.get("query_geneid","").strip()}|{r.get("gene_id","").strip() for r in chem if r.get("gene_id","").strip()}; zero=[r.get("symbol","") for r in union if r.get("entrez_geneid","").strip() and r.get("entrez_geneid","").strip() not in all_ctd_ids]
    no_edge = ", ".join(sorted(set(r.get("symbol", "") for r in union) - set(rows)))
    zero_text = ", ".join(zero) if zero else "none"
    with open(OUT[4],"w",encoding="utf-8") as f:
        f.write("# Network notes v3 (exploratory)\n\n")
        f.write(f"Figure A nodes: chemicals={len(chems)}, genes={len(genes)}, edges={len(A)}.\n")
        f.write(f"Figure B nodes: chemicals=3, genes={len(bgenes)}, unique gene-chemical edges={len(b_edges)}.\n")
        f.write(f"Figure C rows={len(rows)}, columns={len(cols)}.\n\n")
        f.write("Genes with no edge in this figure: " + no_edge + ".\n\n")
        f.write("Genes with truly 0 CTD records: " + zero_text + ".\n\n")
        f.write("Collapses: AR.L→AR, ESR1.L→ESR1, ESR2A→ESR2, ESR2B→ESR2; PMIDs and organisms were unioned.\n")
        f.write("Exclusions: exact CAS matching only; non-protein-coding or missing-GeneID records excluded from Figure A; non-target chemicals excluded from B/C.\n\n")
        f.write("All figures are exploratory and do not establish synergy or causation.\n")
    print("Figure A nodes/edges:",len(chems)+len(genes),len(A)); print("Figure B nodes/edges:",3+len(bgenes),len(b_edges)); print("Figure C nodes/edges:",len(rows),sum(1 for e in M.values() if e["pmids"])); print("Non-empty cells:", {c:sum(1 for g in rows if M.get((c,g),{}).get("pmids")) for c in cols}); print("Missing columns:",missing); print("Truly zero CTD records:",zero)

if __name__=="__main__":
    try: main()
    except Exception:
        traceback.print_exc(); raise
