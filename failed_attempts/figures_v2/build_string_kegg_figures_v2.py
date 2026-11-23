import csv
import math
import os
import traceback

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

OUT=["fig_string_network_D_v2.png","fig_kegg_pathway_matrix_E_v2.png","fig_string_seed_panels_F_v2.png","figure_notes_v2.md"]
SEEDS={"NR4A2":"string_seed_NR4A2_v1.tsv","SCN3B":"string_seed_SCN3B_v1.tsv","NR1I2":"string_seed_NR1I2_v1.tsv","FOSB":"string_seed_FOSB_v1.tsv"}
Y=["KDM5D","DDX3Y","ZFY","USP9Y","RPS4Y1","UTY","EIF1AY"]; IEG=["FOSB","FOSL1","EGR3","NR4A2"]
KEYWORDS=["Neuroactive","GABAergic","Axon guidance","addiction","Alcoholism","Dopaminergic","Serotonergic","Glutamatergic","Cholinergic","synap"]

def read(path,delim=","):
    with open(path,encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f,delimiter=delim))
def radial(nodes,c=(.5,.5),r=.3,start=math.pi/2):
    return {n:(c[0]+r*math.cos(start-2*math.pi*i/len(nodes)),c[1]+r*math.sin(start-2*math.pi*i/len(nodes))) for i,n in enumerate(nodes)}
def label(ax,name,p,center,fontsize=9):
    dx=p[0]-center[0]; dy=p[1]-center[1]; norm=max((dx*dx+dy*dy)**.5,1e-9); q=(p[0]+.075*dx/norm,p[1]+.075*dy/norm); ha="left" if dx>=0 else "right"; va="bottom" if dy>=0 else "top"; ax.text(q[0],q[1],name,ha=ha,va=va,fontsize=fontsize,zorder=5)
def main():
    old=[x for x in OUT if os.path.exists(x)]
    if old: raise FileExistsError("Refusing to run because output already exists: "+", ".join(old))
    table=read("gene_evidence_table_v2.csv"); full=read("string_network_full_v1.tsv","\t"); paths=read("kegg_gene_pathways_v1.csv")
    if len(table)!=24 or len({r["symbol"] for r in table})!=24: raise ValueError("gene table is not 24 unique genes")
    genes=[r["symbol"] for r in table]; gset=set(genes); support={r["symbol"]:r.get("model_support","") for r in table}; py={r["symbol"]:int(r.get("ctd_pyrethroid_chem_count",0) or 0)>0 for r in table}
    d=[]
    for r in full:
        try: score=float(r.get("score",0))
        except ValueError: continue
        a=r.get("preferredName_A",""); b=r.get("preferredName_B","")
        if score>=.7 and a in gset and b in gset:d.append((a,b,score))
    if len(d)!=25: raise ValueError(f"Figure D validation failed: expected 25 edges, found {len(d)}")
    noedge=[s for s in genes if not any(s in (a,b) for a,b,_ in d)]
    ymod=[s for s in Y if s in gset]; yedges=[e for e in d if e[0] in ymod and e[1] in ymod]; ieg=[s for s in IEG if s in gset]; ieg_edges=[e for e in d if e[0] in ieg and e[1] in ieg]
    kp={}
    for r in paths:
        s=r.get("symbol",""); pid=r.get("pathway_id","").strip(); name=r.get("pathway_name","").replace(" - Homo sapiens (human)","").strip()
        if pid:kp.setdefault(s,set()).add(pid+" "+name if name else pid)
    erows=[s for s in genes if kp.get(s)]; cols=sorted(set().union(*(kp[s] for s in erows))); filled=sum(c in kp[s] for s in erows for c in cols); expected=sum(int(r.get("kegg_pathway_count",0) or 0) for r in table)
    if filled!=expected: raise ValueError(f"Figure E validation failed: {filled} != {expected}")
    panels=[]
    for seed,path in SEEDS.items():
        rows=read(path,"\t"); edges=[]; seen=set()
        for r in rows:
            try: score=float(r.get("score",0))
            except ValueError: raise ValueError(f"{path}: nonnumeric score")
            if score<.7: raise ValueError(f"{path}: score below 0.700")
            a=r.get("preferredName_A","");b=r.get("preferredName_B",""); key=tuple(sorted((a,b)))
            if key not in seen: seen.add(key);edges.append((a,b,score))
        nodes={x for e in edges for x in e[:2]}
        if seed not in nodes or len(nodes)!=11: raise ValueError(f"{path}: seed/nodes validation failed ({seed in nodes}, {len(nodes)})")
        if len(edges)!=len(rows): raise ValueError(f"{path}: duplicate edge rows or edge count mismatch ({len(edges)} vs {len(rows)})")
        panels.append((seed,edges,nodes))
    # D
    colors={"both":"#4daf4a","group_only":"#377eb8","platform_only":"#984ea3"}; fig,ax=plt.subplots(figsize=(17,14)); ax.set_xlim(0,1);ax.set_ylim(0,1)
    yp=radial(ymod,(.24,.77),.15); ip=radial(ieg,(.67,.77),.13)
    if "RPL3L" in gset and "RPS4Y1" in yp: yp["RPL3L"]=(yp["RPS4Y1"][0]+.07,yp["RPS4Y1"][1]-.02)
    free=[s for s in noedge]; fp={s:(.18+(i%4)*.22,.28-(i//4)*.12) for i,s in enumerate(free)}; pos={**yp,**ip,**fp}; center_y=(.24,.77); center_i=(.67,.77)
    for a,b,score in d: ax.plot([pos[a][0],pos[b][0]],[pos[a][1],pos[b][1]],color="#777",lw=.8+2.5*(score-.7),alpha=.65,zorder=1)
    for s,p in pos.items(): ax.scatter(*p,s=190,color=colors.get(support.get(s),"#bdbdbd"),edgecolor="black",linewidth=3 if s in Y else 1,zorder=3); label(ax,s,p,center_y if s in ymod else center_i if s in ieg else p,9)
    ax.text(.24,.98,"Y-linked module (sex confound)",ha="center",weight="bold",fontsize=11);ax.text(.67,.98,"Immediate-early-gene module",ha="center",weight="bold",fontsize=11); ax.text(.5,.39,"No edge at score >= 0.700",ha="center",bbox=dict(boxstyle="round",fc="white",ec="#777"),fontsize=10); ax.set_title("STRING functional association among the 24 GEO genes (score >= 0.700)",pad=18); ax.axis("off")
    handles=[Line2D([0],[0],marker="o",color="w",label=k,markerfacecolor=v,markersize=9) for k,v in colors.items()]+[Line2D([0],[0],marker="o",color="black",label="Y-linked (thick outline)",markerfacecolor="white")]; fig.legend(handles=handles,loc="lower center",ncol=4,frameon=False); fig.text(.5,.035,"Edges = functional association, not physical binding. STRING v12.5, accessed 2026-11-09.",ha="center",fontsize=8); fig.subplots_adjust(top=.9,bottom=.12,left=.04,right=.96); fig.savefig(OUT[0],dpi=200); plt.close(fig)
    # E
    fig,ax=plt.subplots(figsize=(max(13,len(erows)*.7),max(9,len(cols)*.35))); ax.set_xlim(-.5,len(erows)-.5);ax.set_ylim(-.5,len(cols)-.5)
    for xi,s in enumerate(erows):
        ax.text(xi,-.25,s+"*" if py[s] else s,rotation=60,ha="right",va="top",fontsize=9)
        for yi,c in enumerate(cols):
            if c in kp[s]: ax.add_patch(Rectangle((xi-.35,yi-.35),.7,.7,color="#4daf4a" if py[s] else "#9ecae1"))
    bold={i for i,c in enumerate(cols) if any(k.lower() in c.lower() for k in KEYWORDS)}; ax.set_xticks(range(len(erows)));ax.set_xticklabels([]);ax.set_yticks(range(len(cols)));ax.set_yticklabels(cols,fontsize=8); 
    for i,t in enumerate(ax.get_yticklabels()): t.set_fontweight("bold" if i in bold else "normal")
    ax.set_xlabel("GEO gene (asterisk = CTD pyrethroid-linked)");ax.set_ylabel("KEGG pathway");ax.set_title("KEGG pathways of the GEO genes",pad=18); fig.legend(handles=[Rectangle((0,0),1,1,color="#4daf4a",label="CTD pyrethroid-linked"),Rectangle((0,0),1,1,color="#9ecae1",label="KEGG pathway"),Line2D([],[],color="none",label="Bold = name contains: "+", ".join(KEYWORDS))],loc="lower center",frameon=False,ncol=2);fig.text(.5,.045,"KEGG REST, accessed 2026-11-09.",ha="center",fontsize=8);fig.text(.5,.018,"No KEGG pathway: "+", ".join(s for s in genes if not kp.get(s)),ha="center",fontsize=8);fig.subplots_adjust(top=.9,bottom=.20,left=.28,right=.98);fig.savefig(OUT[1],dpi=200);plt.close(fig)
    # F
    fig,axes=plt.subplots(2,2,figsize=(17,15));
    for ax,(seed,edges,nodes) in zip(axes.flat,panels):
        p=radial(sorted(nodes),(.5,.5),.32); 
        for a,b,score in edges: ax.plot([p[a][0],p[b][0]],[p[a][1],p[b][1]],color="#999",lw=.7+1.5*score,alpha=.7)
        for n in sorted(nodes): ax.scatter(*p[n],s=250 if n==seed else 100,color="#e41a1c" if n==seed else "#377eb8" if n in gset else "#bdbdbd",edgecolor="black",zorder=3); label(ax,n,p[n],(.5,.5),9)
        ax.set_title(f"{seed} (nodes=11, edges={len(edges)})",fontsize=11,pad=12);ax.axis("off")
    fig.suptitle("STRING seed networks (score >= 0.700, 10 added partners)",fontsize=15);fig.legend(handles=[Line2D([0],[0],marker="o",color="w",label="seed",markerfacecolor="#e41a1c",markersize=9),Line2D([0],[0],marker="o",color="w",label="one of the 24 GEO genes",markerfacecolor="#377eb8",markersize=9),Line2D([0],[0],marker="o",color="w",label="other STRING partner",markerfacecolor="#bdbdbd",markersize=9)],loc="lower center",ncol=3,frameon=False);fig.text(.5,.035,"STRING v12.5, accessed 2026-11-09.",ha="center",fontsize=9);fig.subplots_adjust(top=.91,bottom=.11,hspace=.25,wspace=.15);fig.savefig(OUT[2],dpi=200);plt.close(fig)
    for p in OUT[:3]:
        if not os.path.exists(p) or os.path.getsize(p)<=0: raise ValueError(f"saved figure is empty: {p}")
    with open(OUT[3],"w",encoding="utf-8") as f:
        f.write("# Figure notes v2\n\n## Validation\n\n| Check | Result | Value |\n|---|---|---|\n"); f.write(f"| Figure D nodes | PASS | 24 |\n| Figure D edges | PASS | 25 |\n| Figure E filled cells | PASS | {filled} = {expected} |\n");
        for s,e,n in panels:f.write(f"| Figure F {s} scores/nodes/edges | PASS | all >= 0.700; {len(n)}; {len(e)} |\n")
        f.write("\n## Figure D\n");f.write(f"The Y-linked module contains {len(ymod)} genes and {len(yedges)} internal connections. The immediate-early-gene module contains: {', '.join(ieg)}. Genes with no edge: {', '.join(noedge)}.\n\n## Figure E\n"); pairs=[f"{s} — {c}" for s in erows for c in sorted(kp[s]) if any(k.lower() in c.lower() for k in KEYWORDS)];f.write("Keyword-matched gene/pathway pairs: "+("; ".join(pairs) if pairs else "none")+".\n\n## Figure F\n");
        for s,e,n in panels:
            neigh=sorted(n-{s});geo=sorted((n-{s})&gset);f.write(f"{s} neighbors (10): {', '.join(neigh)}. GEO genes among neighbors: {', '.join(geo) if geo else 'none'}.\n")
        nr=next(n for s,e,n in panels if s=="NR1I2");f.write("NR1I2 named genes CYP3A4, CYP2B6, CYP2C9, ABCB1: "+("present" if {"CYP3A4","CYP2B6","CYP2C9","ABCB1"}.issubset(nr) else "absent")+".\n")
    print("D nodes/edges:",24,25);print("E filled/expected:",filled,expected);print("F:",[(s,len(n),len(e)) for s,e,n in panels])

if __name__=="__main__":
    try:main()
    except Exception:traceback.print_exc();raise
