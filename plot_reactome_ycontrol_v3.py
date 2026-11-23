import sys
sys.stdout.reconfigure(encoding="utf-8")
import csv, io, math, os, textwrap, traceback
OUT="fig_reactome_ycontrol_dumbbell_v3.png"
def main():
    if os.path.exists(OUT): raise RuntimeError("output already exists: "+OUT)
    with open("reactome_compare_24_vs_17_v3.csv",encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
    counts={}
    for r in rows: counts[r["status"]]=counts.get(r["status"],0)+1
    sel=[r for r in rows if r["status"] in ("both_sig","only_24")]
    both=counts.get("both_sig",0); only=counts.get("only_24",0); neither=counts.get("neither",0)
    na24=sum(r["fdr_24"] in ("","NA") for r in sel); na17=sum(r["fdr_17"] in ("","NA") for r in sel)
    print("status counts:",counts); print("selected:",len(sel),"NA fdr_24:",na24,"NA fdr_17:",na17)
    if len(sel)!=49 or both+only!=49: raise RuntimeError(f"expected 49 selected pathways, got {len(sel)}")
    vals=[]
    for r in sel:
        a=float(r["fdr_24"]); b=None if r["fdr_17"] in ("","NA") else float(r["fdr_17"])
        vals.append((r,a,b,-math.log10(a),None if b is None else -math.log10(b)))
    vals.sort(key=lambda x:x[3],reverse=True)
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig,ax=plt.subplots(figsize=(10,15)); ymax=len(vals)-1
    xx=[v[3] for v in vals]+[v[4] for v in vals if v[4] is not None]; xmax=max(xx+[-math.log10(.05)])+.7
    for i,(r,f24,f17,x24,x17) in enumerate(vals):
        color="#173f5f" if r["status"]=="both_sig" else "#6baed6"
        if f17 is not None:
            if f17>=.05: color="#888888"
            ax.plot([x24,x17],[i,i],color="#9e9e9e",lw=1,zorder=1)
            ax.scatter(x17,i,s=38,facecolors="white",edgecolors=color,linewidths=1.2,zorder=3)
        else: ax.scatter(xmax-.12,i,marker="x",s=24,color="#777777",linewidths=1,zorder=3)
        ax.scatter(x24,i,s=42,color=color,edgecolors="black",linewidths=.35,zorder=4)
    threshold=-math.log10(.05); ax.axvline(threshold,color="#555",ls="--",lw=1)
    ax.text(threshold,1.025,"FDR=0.05",transform=ax.get_xaxis_transform(),ha="center",va="bottom",fontsize=8,color="#555")
    def lab(name):
        z=textwrap.wrap(name,width=50,break_long_words=False,break_on_hyphens=False)
        if len(z)>2: z=z[:2]; z[-1]=z[-1].rstrip(" .,;:")+"…"
        return "\n".join(z)
    ax.set_yticks(range(len(vals))); ax.set_yticklabels([lab(v[0]["pathway_name"]) for v in vals],fontsize=7); ax.invert_yaxis(); ax.set_xlim(0,xmax); ax.set_ylim(-.7,ymax+.7)
    ax.set_xlabel(r"$-\log_{10}(FDR)$")
    ax.set_title(f"Pathways significant with 24 genes:\n{only} of {both+only} not significant after removing Y-linked genes",fontsize=12,pad=26)
    handles=[
        Line2D([0],[0],marker="o",color="none",markerfacecolor="#173f5f",markeredgecolor="black",label=f"both_sig ({both})"),
        Line2D([0],[0],marker="o",color="none",markerfacecolor="#6baed6",markeredgecolor="black",label=f"only in 24-gene ({only})"),
        Line2D([0],[0],marker="o",color="none",markerfacecolor="white",markeredgecolor="#555",label="17-gene value"),
        Line2D([0],[0],marker="o",color="none",markerfacecolor="white",markeredgecolor="#888",label="17-gene value, FDR ≥ 0.05"),
        Line2D([0],[0],marker="x",color="#777",linestyle="none",label="not in 17-gene significant list")]
    ax.legend(handles=handles,loc="upper left",bbox_to_anchor=(1.01,1.02),fontsize=8,frameon=True)
    ax.text(1.0,1.02,"17-gene: not in significant list",transform=ax.transAxes,ha="right",va="bottom",fontsize=8,color="#666")
    fig.text(.02,.018,"Reactome release 98, 2026-11-11. Same pathway significance ≠ independent evidence (nested NGF/NTRK pathways).\nFDR depends on input gene set size; 'not significant' ≠ 'no effect'.",fontsize=8)
    fig.tight_layout(rect=(0,.055,.84,.96)); fig.canvas.draw(); buf=io.BytesIO(); fig.savefig(buf,format="png",dpi=200,bbox_inches="tight"); plt.close(fig); data=buf.getvalue()
    if not data: raise RuntimeError("rendered PNG is empty")
    try:
        with open(OUT,"wb") as f:f.write(data)
    except Exception:
        if os.path.exists(OUT): os.remove(OUT)
        raise
    print("wrote:",OUT,"bytes:",len(data)); print("verification:","both_sig",both,"only_24",only,"neither",neither,"NA_fdr24",na24,"NA_fdr17",na17)
if __name__=="__main__":
    try: main()
    except Exception: traceback.print_exc(); raise
