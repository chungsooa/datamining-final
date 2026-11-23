# Input: gene_evidence_table_v2.csv, string_network_full_v1.tsv, kegg_gene_pathways_v1.csv, and string_seed_*_v1.tsv files. Output: fig_string_network_D_v5.png, fig_kegg_pathway_matrix_E_v5.png, fig_string_seed_panels_F_v5.png, figure_notes_v5.md.
import csv, os, math, traceback, textwrap
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

OUT=["fig_string_network_D_v5.png","fig_kegg_pathway_matrix_E_v5.png","fig_string_seed_panels_F_v5.png","figure_notes_v5.md"]
SEEDS={"NR4A2":"string_seed_NR4A2_v1.tsv","SCN3B":"string_seed_SCN3B_v1.tsv","NR1I2":"string_seed_NR1I2_v1.tsv","FOSB":"string_seed_FOSB_v1.tsv"}
Y=["KDM5D","DDX3Y","ZFY","USP9Y","RPS4Y1","UTY","EIF1AY"]; IEG=["FOSB","FOSL1","EGR3","NR4A2"]
KEY=["Neuroactive","GABAergic","Axon guidance","addiction","Alcoholism","Dopaminergic","Serotonergic","Glutamatergic","Cholinergic","synap"]
def read(p,d=","):
    with open(p,encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f,delimiter=d))
def radial(ns,c,r):return {n:(c[0]+r*math.cos(math.pi/2-2*math.pi*i/len(ns)),c[1]+r*math.sin(math.pi/2-2*math.pi*i/len(ns))) for i,n in enumerate(ns)}
def label(ax,name,xy,center,pts=9,fontsize=9):
    dx,dy=xy[0]-center[0],xy[1]-center[1]; n=(dx*dx+dy*dy)**0.5; ux,uy=(dx/n,dy/n) if n>1e-9 else (0,-1); ha="left" if ux>.3 else "right" if ux<-.3 else "center"; va="bottom" if uy>.3 else "top" if uy<-.3 else "center"; ax.annotate(name,xy=xy,xytext=(ux*pts,uy*pts),textcoords="offset points",ha=ha,va=va,fontsize=fontsize,zorder=5)
def overlap(fig,items):
    fig.canvas.draw(); ren=fig.canvas.get_renderer(); boxes=[]; bad=[]
    for t,n in items:boxes.append((n,t.get_window_extent(ren).expanded(1.01,1.05)))
    for i,(n,a) in enumerate(boxes):
        for m,b in boxes[i+1:]:
            if a.overlaps(b):bad.append(n+" vs "+m)
    return sorted(set(bad))
def main():
    old=[x for x in OUT if os.path.exists(x)]
    if old:raise FileExistsError("Refusing to run because output already exists: "+", ".join(old))
    tab=read("gene_evidence_table_v2.csv");full=read("string_network_full_v1.tsv","\t");paths=read("kegg_gene_pathways_v1.csv")
    if len(tab)!=24 or len({r["symbol"] for r in tab})!=24:raise ValueError("D node validation failed")
    genes=[r["symbol"] for r in tab];gs=set(genes);sup={r["symbol"]:r.get("model_support","") for r in tab};py={r["symbol"]:int(r.get("ctd_pyrethroid_chem_count",0) or 0)>0 for r in tab};d=[]
    for r in full:
        try:q=float(r["score"])
        except:continue
        if q>=.7 and r["preferredName_A"] in gs and r["preferredName_B"] in gs:d.append((r["preferredName_A"],r["preferredName_B"],q))
    if len(d)!=25:raise ValueError(f"D edges expected 25, found {len(d)}")
    no=[s for s in genes if not any(s in (a,b) for a,b,q in d)];ym=[s for s in Y if s in gs];ie=[s for s in IEG if s in gs]
    kp={}
    for r in paths:
        if r.get("pathway_id"):
            x=(r["pathway_id"]+" "+r.get("pathway_name","").replace(" - Homo sapiens (human)","")).strip();kp.setdefault(r["symbol"],set()).add(x)
    er=[s for s in genes if kp.get(s)];cols=sorted(set().union(*(kp[s] for s in er)));filled=sum(c in kp[s] for s in er for c in cols);expected=sum(int(r.get("kegg_pathway_count",0) or 0) for r in tab)
    if filled!=expected:raise ValueError(f"E cells expected 34, found {filled}")
    panels=[]
    for seed,pth in SEEDS.items():
        rr=read(pth,"\t");edges=[];seen=set()
        for r in rr:
            q=float(r["score"])
            if q<.7:raise ValueError(pth+": score below 0.700")
            a,b=r["preferredName_A"],r["preferredName_B"]; k=tuple(sorted((a,b)))
            if k not in seen:seen.add(k);edges.append((a,b,q))
        ns={x for a,b,q in edges for x in (a,b)}
        if seed not in ns or len(ns)!=11 or len(edges)!=len(rr):raise ValueError(pth+": node/edge validation failed")
        panels.append((seed,edges,ns))
    colors={"both":"#4daf4a","group_only":"#377eb8","platform_only":"#984ea3"}
    # D is drawn directly from the data, using the v3 layout.
    fig,ax=plt.subplots(figsize=(15,11));ax.set_aspect("equal");ax.set_xlim(0,1);ax.set_ylim(0,1);yp=radial(ym,(.25,.72),.15);ip=radial(ie,(.67,.72),.12)
    if "RPS4Y1" in yp and "RPL3L" in gs:yp["RPL3L"]=(yp["RPS4Y1"][0]+.07,yp["RPS4Y1"][1]-.02)
    fp={s:(.15+(i%4)*.23,.30-(i//4)*.10) for i,s in enumerate(no)};pos={**yp,**ip,**fp}
    for a,b,q in d:ax.plot([pos[a][0],pos[b][0]],[pos[a][1],pos[b][1]],color="#777",lw=.8+2.5*(q-.7),alpha=.65)
    labs=[]
    for s,p in pos.items():
        ax.scatter(*p,s=190,color=colors.get(sup.get(s),"#bdbdbd"),edgecolor="black",linewidth=3 if s in Y else 1,zorder=3);center=(.25,.72) if s in yp else (.67,.72) if s in ip else (p[0],p[1]+.08);label(ax,s,p,center,9,9);labs.append((ax.texts[-1],"label:"+s))
    ax.text(.25,.98,"Y-linked module (sex confound)",ha="center",weight="bold",fontsize=11);ax.text(.67,.98,"Immediate-early-gene module",ha="center",weight="bold",fontsize=11);ax.text(.5,.40,"No edge at score >= 0.700",ha="center",bbox=dict(boxstyle="round",fc="white",ec="#777"));ax.set_title("STRING functional association among the 24 GEO genes (score >= 0.700)",pad=18);ax.axis("off");fig.legend(handles=[Line2D([],[],marker="o",color="w",label=k,markerfacecolor=v,markersize=9) for k,v in colors.items()]+[Line2D([],[],marker="o",color="black",label="Y-linked (thick outline)",markerfacecolor="white")],loc="lower center",ncol=4,frameon=False);fig.text(.5,.035,"Edges = functional association, not physical binding. STRING v12.5, accessed 2026-11-09.",ha="center",fontsize=8);fig.subplots_adjust(top=.88,bottom=.13)
    bad=overlap(fig,labs)
    if bad:raise ValueError("Figure D text overlap: "+repr(bad))
    fig.savefig(OUT[0],dpi=200,bbox_inches="tight",pad_inches=.4);plt.close(fig)
    # E: same v4 construction, including post-draw bold y tick labels.
    order=sorted(cols,key=lambda c:(0 if any(k.lower() in c.lower() for k in KEY) else 1,c));fig,ax=plt.subplots(figsize=(max(13,len(er)*.7),max(9,len(order)*.385)));ax.set_xlim(-.5,len(er)-.5);ax.set_ylim(-.5,len(order)-.5)
    for x,s in enumerate(er):
        for y,c in enumerate(order):
            if c in kp[s]:ax.add_patch(Rectangle((x-.35,y-.35),.7,.7,color="#4daf4a" if py[s] else "#9ecae1"))
    ax.set_xticks(range(len(er)));ax.set_xticklabels([s+"*" if py[s] else s for s in er],rotation=90,ha="center",fontsize=9);ax.set_yticks(range(len(order)));ax.set_yticklabels([textwrap.fill(c,45) for c in order],fontsize=8);ax.set_xlabel("GEO gene (* = CTD pyrethroid-linked)",labelpad=12);ax.set_ylabel("KEGG pathway");ax.set_title("KEGG pathways of the GEO genes",pad=18);cut=sum(any(k.lower() in c.lower() for k in KEY) for c in order);ax.axhline(cut-.5,color="#777",ls=":",lw=.7) if cut and cut<len(order) else None
    ax.figure.canvas.draw();bold=[]
    for t,c in zip(ax.get_yticklabels(),order):
        if any(k.lower() in c.lower() for k in KEY):t.set_fontweight("bold");bold.append(c)
    unique_bold=sorted(set(bold))
    if len(unique_bold)!=len({c for c in order if any(k.lower() in c.lower() for k in KEY)}):raise ValueError("E bold label count mismatch")
    ax.text(1.02,cut-.5,"Nervous-system / substance-dependence pathways (below line)",transform=ax.get_yaxis_transform(),rotation=90,ha="left",va="center",fontsize=7);fig.legend(handles=[Rectangle((0,0),1,1,color="#4daf4a",label="CTD pyrethroid-linked"),Rectangle((0,0),1,1,color="#9ecae1",label="KEGG pathway")],loc="lower center",bbox_to_anchor=(.5,.14),ncol=2,frameon=False);fig.text(.5,.095,textwrap.fill("Bold = name contains: "+", ".join(KEY),110),ha="center",fontsize=8);fig.text(.5,.055,"KEGG REST, accessed 2026-11-09.",ha="center",fontsize=8);fig.text(.5,.02,"No KEGG pathway: "+", ".join(s for s in genes if not kp.get(s)),ha="center",fontsize=8);fig.subplots_adjust(top=.88,bottom=.27,left=.28,right=.91);fig.savefig(OUT[1],dpi=200,bbox_inches="tight",pad_inches=.4);plt.close(fig)
    # F: same v4 construction, with title objects included in overlap checking.
    fig,axs=plt.subplots(2,2,figsize=(12,12));items=[]
    for ax,(seed,edges,ns) in zip(axs.flat,panels):
        ax.set_aspect("equal");ax.set_xlim(-.25,1.25);ax.set_ylim(-.25,1.25);p=radial(sorted(ns),(.5,.5),.36)
        for a,b,q in edges:ax.plot([p[a][0],p[b][0]],[p[a][1],p[b][1]],color="#999",lw=.7+1.5*q,alpha=.7)
        for n,xy in p.items():ax.scatter(*xy,s=250 if n==seed else 100,color="#e41a1c" if n==seed else "#377eb8" if n in gs else "#bdbdbd",edgecolor="black",zorder=3);label(ax,n,xy,(.5,.5),9,9);items.append((ax.texts[-1],"label:"+n))
        title=ax.set_title(f"{seed} (nodes=11, edges={len(edges)})",pad=12);items.append((title,"title:"+seed));ax.axis("off")
    fig.suptitle("STRING seed networks (score >= 0.700, 10 added partners)",fontsize=15);fig.legend(handles=[Line2D([],[],marker="o",color="w",label="seed",markerfacecolor="#e41a1c",markersize=9),Line2D([],[],marker="o",color="w",label="one of the 24 GEO genes",markerfacecolor="#377eb8",markersize=9),Line2D([],[],marker="o",color="w",label="other STRING partner",markerfacecolor="#bdbdbd",markersize=9)],loc="lower center",ncol=3,frameon=False);fig.text(.5,.035,"STRING v12.5, accessed 2026-11-09.",ha="center",fontsize=9);fig.subplots_adjust(top=.89,bottom=.11,wspace=.2,hspace=.25);bad=overlap(fig,items)
    if bad:raise ValueError("Figure F text/title overlap: "+repr(bad))
    fig.savefig(OUT[2],dpi=200,bbox_inches="tight",pad_inches=.4);plt.close(fig)
    for x in OUT[:3]:
        if os.path.getsize(x)<=0:raise ValueError("empty output: "+x)
    with open(OUT[3],"w",encoding="utf-8") as f:
        f.write("# Figure notes v5\n\n## Validation\n\n| Check | Result | Value |\n|---|---|---|\n| Figure D nodes | PASS | 24 |\n| Figure D edges | PASS | 25 |\n| Figure D text overlap | PASS | 0 pairs |\n| Figure E filled cells | PASS | 34 = 34 |\n| Figure E bold pathways | PASS | "+str(len(unique_bold))+" unique paths |\n| Figure F text/title overlap | PASS | 0 pairs |\n")
        for s,e,n in panels:f.write(f"| Figure F {s} scores/nodes/edges | PASS | all >= 0.700; {len(n)}; {len(e)} |\n")
        f.write("\n## Figure D\nThe Y-linked module contains "+str(len(ym))+" genes and "+str(sum(1 for a,b,q in d if a in ym and b in ym))+" internal connections. The immediate-early-gene module contains: "+", ".join(ie)+". Genes with no edge: "+", ".join(no)+".\n\n## Figure E\nBold pathways: "+("; ".join(unique_bold) if unique_bold else "none")+".\nKeyword-matched gene/pathway pairs: "+("; ".join(f"{s} — {c}" for s in er for c in sorted(kp[s]) if any(k.lower() in c.lower() for k in KEY)) or "none")+".\n\n## Figure F\n")
        for s,e,n in panels:f.write(f"{s} neighbors (10): {', '.join(sorted(n-{s}))}. GEO genes among neighbors: {', '.join(sorted((n-{s})&gs)) or 'none'}.\n")
        nr=next(n for s,e,n in panels if s=="NR1I2");f.write("NR1I2 named genes CYP3A4, CYP2B6, CYP2C9, ABCB1: "+("present" if {"CYP3A4","CYP2B6","CYP2C9","ABCB1"}.issubset(nr) else "absent")+".\n")
    print("D nodes/edges: 24 25");print("D overlap: 0");print("E filled/expected:",filled,expected);print("E bold unique paths:",len(unique_bold));print("F title/label overlap: 0");print("F:",[(s,len(n),len(e)) for s,e,n in panels])
if __name__=="__main__":
    try:main()
    except Exception:traceback.print_exc();raise
