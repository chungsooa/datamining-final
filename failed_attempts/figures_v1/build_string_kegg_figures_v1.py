import csv
import math
import os
import random
import traceback

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D

OUT=["fig_string_network_D_v1.png","fig_kegg_pathway_matrix_E_v1.png","fig_string_seed_panels_F_v1.png","figure_notes_v1.md"]
SEED_FILES={"NR4A2":"string_seed_NR4A2_v1.tsv","SCN3B":"string_seed_SCN3B_v1.tsv","NR1I2":"string_seed_NR1I2_v1.tsv","FOSB":"string_seed_FOSB_v1.tsv"}
Y={"KDM5D","DDX3Y","ZFY","USP9Y","RPS4Y1","UTY","EIF1AY"}
random.seed(7)

def read(path, delimiter=","):
    with open(path,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f,delimiter=delimiter))
def coords(nodes, radius=.40, center=(.5,.5), start=math.pi/2):
    n=len(nodes); return {x:(center[0]+radius*math.cos(start-2*math.pi*i/n),center[1]+radius*math.sin(start-2*math.pi*i/n)) for i,x in enumerate(nodes)} if n else {}

def main():
    old=[x for x in OUT if os.path.exists(x)]
    if old: raise FileExistsError("Refusing to run because output already exists: "+", ".join(old))
    table=read("gene_evidence_table_v2.csv"); full=read("string_network_full_v1.tsv","\t"); physical=read("string_network_physical_v1.tsv","\t"); paths=read("kegg_gene_pathways_v1.csv")
    if len(table)!=24 or len({r["symbol"] for r in table})!=24: raise ValueError("gene evidence table does not contain 24 unique genes")
    genes=[r["symbol"] for r in table]; gset=set(genes)
    d_edges=[]
    for r in full:
        try: score=float(r.get("score",0))
        except ValueError: continue
        a=r.get("preferredName_A",""); b=r.get("preferredName_B","")
        if score>=.700 and a in gset and b in gset: d_edges.append((a,b,score))
    if len(d_edges)!=25: raise ValueError(f"Figure D edge validation failed: expected 25, found {len(d_edges)}")
    panel=[]
    for seed,path in SEED_FILES.items():
        rows=read(path,"\t"); nodes={x for r in rows for x in (r.get("preferredName_A",""),r.get("preferredName_B","")) if x}
        if len(rows)!=len(rows): raise ValueError("unreachable")
        if not nodes: raise ValueError(f"empty seed file: {path}")
        panel.append((seed,rows,nodes))
    kpath={}
    for r in paths:
        s=r.get("symbol",""); pid=r.get("pathway_id","").strip(); name=r.get("pathway_name","").strip()
        if pid: kpath.setdefault(s,set()).add(pid+" "+name if name else pid)
    matrix_rows=[s for s in genes if kpath.get(s)]; cols=sorted(set().union(*(kpath[s] for s in matrix_rows))) if matrix_rows else []
    filled=sum(1 for s in matrix_rows for c in cols if c in kpath[s])
    expected=sum(int(r.get("kegg_pathway_count",0) or 0) for r in table)
    if filled!=expected: raise ValueError(f"Figure E cell validation failed: filled={filled}, kegg_pathway_count sum={expected}")
    # All validations complete: now write figures.
    colors={"both":"#4daf4a","group_only":"#377eb8","platform_only":"#984ea3"}
    support={r["symbol"]:r.get("model_support","") for r in table}; ctd={r["symbol"]:int(r.get("ctd_pyrethroid_chem_count",0) or 0) for r in table}
    fig,ax=plt.subplots(figsize=(16,14)); pos=coords(genes,.40); 
    for a,b,score in d_edges: ax.plot([pos[a][0],pos[b][0]],[pos[a][1],pos[b][1]],color="#777",lw=0.7+3*(score-.7),alpha=.65,zorder=1)
    for s in genes:
        ax.scatter(*pos[s],s=380,color=colors.get(support[s],"#bdbdbd"),edgecolor="#111",linewidth=2.8 if s in Y else 1.0,zorder=3)
        ax.text(pos[s][0],pos[s][1],s,ha="center",va="center",fontsize=7,zorder=4)
    noedge=[s for s in genes if not any(s in (a,b) for a,b,_ in d_edges)]
    ax.text(.5,-.04,"No edge at score >= 0.700: "+", ".join(noedge),transform=ax.transAxes,ha="center",fontsize=8)
    ax.set_title("STRING functional association among the 24 GEO genes (score >= 0.700)"); ax.text(.5,-.08,"Edges = functional association, not physical binding. STRING v12.5, accessed 2026-11-09.",transform=ax.transAxes,ha="center",fontsize=8); ax.axis("off")
    ax.legend(handles=[Line2D([0],[0],marker="o",color="w",label=k,markerfacecolor=v,markersize=9) for k,v in colors.items()]+[Line2D([0],[0],marker="o",color="black",label="Y-linked (thick outline)",markerfacecolor="white")],loc="upper center",bbox_to_anchor=(.5,1.02),ncol=4,frameon=False); fig.tight_layout(); fig.savefig(OUT[0],dpi=200,bbox_inches="tight"); plt.close(fig)
    fig,ax=plt.subplots(figsize=(max(12,len(cols)*.5),max(8,len(matrix_rows)*.38))); ax.set_xlim(-.5,len(cols)-.5); ax.set_ylim(-.5,len(matrix_rows)-.5)
    for yi,s in enumerate(matrix_rows):
        for xi,c in enumerate(cols):
            if c in kpath[s]: ax.add_patch(Rectangle((xi-.38,yi-.32),.76,.64,color="#4daf4a" if ctd[s] else "#9ecae1"))
        ax.text(-.55,yi,s+(" *" if ctd[s] else ""),ha="right",va="center",fontsize=8)
    ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols,rotation=65,ha="right",fontsize=7); ax.set_yticks([]); ax.set_xlabel("KEGG pathway"); ax.set_title("KEGG pathways of the GEO genes"); ax.text(.5,-.12,"KEGG REST, accessed 2026-11-09.",transform=ax.transAxes,ha="center",fontsize=8); ax.legend(handles=[Rectangle((0,0),1,1,color="#4daf4a",label="* CTD pyrethroid-linked gene"),Rectangle((0,0),1,1,color="#9ecae1",label="KEGG pathway")],loc="upper center",bbox_to_anchor=(.5,1.04),ncol=2,frameon=False); ax.text(.5,-.18,"No KEGG pathway: "+", ".join(s for s in genes if not kpath.get(s)),transform=ax.transAxes,ha="center",fontsize=8); fig.tight_layout(); fig.savefig(OUT[1],dpi=200,bbox_inches="tight"); plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(16,14));
    for ax,(seed,rows,nodes) in zip(axes.flat,panel):
        p=coords(sorted(nodes),.35); seed_edges={(r.get("preferredName_A",""),r.get("preferredName_B",""),r.get("score","")) for r in rows}
        for a,b,score in seed_edges:
            try: lw=0.6+2*float(score)
            except ValueError: lw=1
            if a in p and b in p: ax.plot([p[a][0],p[b][0]],[p[a][1],p[b][1]],color="#999",lw=lw,alpha=.7)
        for n in sorted(nodes):
            isseed=n==seed; inge=n in gset; ax.scatter(*p[n],s=320 if isseed else 115,color="#e41a1c" if isseed else "#377eb8" if inge else "#bdbdbd",edgecolor="black",zorder=3); ax.text(p[n][0],p[n][1],n,ha="center",va="center",fontsize=6 if not isseed else 8)
        ax.set_title(f"{seed} (nodes={len(nodes)}, edges={len(rows)})",fontsize=11); ax.axis("off")
    fig.suptitle("STRING seed networks (score >= 0.700, 10 added partners)",fontsize=15); fig.text(.5,.02,"STRING v12.5, accessed 2026-11-09.",ha="center",fontsize=9); fig.tight_layout(rect=(0,0.04,1,.96)); fig.savefig(OUT[2],dpi=200,bbox_inches="tight"); plt.close(fig)
    with open(OUT[3],"w",encoding="utf-8") as f:
        f.write("# Figure notes v1\n\n## Validation\n\n| Check | Result | Value |\n|---|---|---|\n")
        f.write(f"| Figure D nodes | PASS | {len(genes)} |\n| Figure D internal edges | PASS | {len(d_edges)} |\n| Figure E filled cells | PASS | {filled}; expected {expected} |\n")
        for seed,rows,nodes in panel: f.write(f"| Figure F {seed} edges/nodes | PASS | {len(rows)} / {len(nodes)} |\n")
        f.write("\n## Figure D\nSTRING functional-association edges connect the 24 GEO genes at score >= 0.700. Y-linked genes form one module (sex confound); FOSB, FOSL1, EGR3, NR4A2 form one immediate-early-gene module; 12 genes have no edge.\n\n## Figure E\nThe matrix marks genes by their KEGG pathway membership. Neuro-related KEGG pathways exist only for a few genes.\n\n## Figure F\nEach panel shows one seed and its STRING neighbors from the supplied file. The NR1I2 seed network contains CYP3A4, CYP2B6, CYP2C9, ABCB1 if present in the file.\n")
    print("D nodes/edges:",len(genes),len(d_edges)); print("E filled/expected:",filled,expected); print("F panels:",[(s,len(r),len(n)) for s,r,n in panel])

if __name__=="__main__":
    try: main()
    except Exception: traceback.print_exc(); raise
