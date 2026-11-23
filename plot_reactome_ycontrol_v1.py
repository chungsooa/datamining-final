import sys
sys.stdout.reconfigure(encoding="utf-8")
import csv, io, math, os, textwrap, traceback

OUT = "fig_reactome_ycontrol_dumbbell_v1.png"
INPUT = "reactome_compare_24_vs_17_v3.csv"

def main():
    if os.path.exists(OUT):
        raise RuntimeError(f"output already exists: {OUT}")
    with open(INPUT, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    counts = {}
    for r in rows:
        counts[r["status"]] = counts.get(r["status"], 0) + 1
    selected = [r for r in rows if r["status"] in ("both_sig", "only_24")]
    na24 = sum(r["fdr_24"] == "NA" or not r["fdr_24"].strip() for r in selected)
    na17 = sum(r["fdr_17"] == "NA" or not r["fdr_17"].strip() for r in selected)
    both = counts.get("both_sig", 0); only24 = counts.get("only_24", 0)
    print("status counts:", counts)
    print("selected:", len(selected), "NA fdr_24:", na24, "NA fdr_17:", na17)
    if len(selected) != 49 or both + only24 != 49:
        raise RuntimeError(f"expected 49 selected pathways, got {len(selected)}; both_sig + only_24 = {both + only24}")

    vals=[]
    for r in selected:
        f24=float(r["fdr_24"])
        f17=None if r["fdr_17"] in ("NA", "") else float(r["fdr_17"])
        vals.append((r, f24, f17, -math.log10(f24), None if f17 is None else -math.log10(f17)))
    vals.sort(key=lambda x:x[3], reverse=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig, ax = plt.subplots(figsize=(10, 12))
    ymax=max(1, len(vals)-1)
    xvals=[v[3] for v in vals]+[v[4] for v in vals if v[4] is not None]
    xmax=max(xvals+[ -math.log10(0.05)])+0.7
    for i,(r,f24,f17,x24,x17) in enumerate(vals):
        color="#173f5f" if r["status"]=="both_sig" else "#6baed6"
        if f17 is not None:
            if f17 >= 0.05: color="#888888"
            ax.plot([x24,x17],[i,i],color="#9e9e9e",lw=1,zorder=1)
            ax.scatter(x17,i,s=38,facecolors="white",edgecolors=color,linewidths=1.2,zorder=3)
        else:
            ax.text(xmax-0.02,i,"× not significant / not detected",ha="right",va="center",fontsize=7,color="#666666")
        ax.scatter(x24,i,s=42,color=color,edgecolors="black",linewidths=.35,zorder=4)
    threshold=-math.log10(0.05)
    ax.axvline(threshold,color="#555555",ls="--",lw=1)
    ax.text(threshold+0.04,ymax+0.35,"FDR=0.05",rotation=90,va="top",fontsize=8,color="#555555")
    labels=[textwrap.fill(v[0]["pathway_name"], width=42) for v in vals]
    ax.set_yticks(range(len(vals))); ax.set_yticklabels(labels,fontsize=7)
    ax.invert_yaxis(); ax.set_xlim(0,xmax); ax.set_ylim(-0.7,ymax+0.7)
    ax.set_xlabel(r"$-\log_{10}(FDR)$")
    ax.set_title(f"Removing Y-linked genes removes {only24} of {both+only24} Reactome pathways",fontsize=13,pad=12)
    handles=[Line2D([0],[0],marker="o",color="none",markerfacecolor="#173f5f",markeredgecolor="black",label=f"both_sig ({both})"),Line2D([0],[0],marker="o",color="none",markerfacecolor="#6baed6",markeredgecolor="black",label=f"only in 24-gene ({only24})"),Line2D([0],[0],marker="o",color="none",markerfacecolor="white",markeredgecolor="#555555",label="17-gene value")]
    ax.legend(handles=handles,loc="lower right",fontsize=8,frameon=True)
    fig.text(0.02,0.012,"Reactome release 98, 2026-11-11. Same pathway significance ≠ independent evidence (nested NGF/NTRK pathways).",fontsize=8)
    fig.tight_layout(rect=(0,0.045,1,1))
    fig.canvas.draw()
    buf=io.BytesIO(); fig.savefig(buf,format="png",dpi=200,bbox_inches="tight"); plt.close(fig)
    data=buf.getvalue()
    if not data: raise RuntimeError("rendered PNG is empty")
    try:
        with open(OUT,"wb") as f: f.write(data)
    except Exception:
        if os.path.exists(OUT): os.remove(OUT)
        raise
    print("wrote:",OUT,"bytes:",len(data))
    print("verification: selected=",len(selected),"both_sig=",both,"only_24=",only24,"neither=",counts.get("neither",0),"NA_fdr24=",na24,"NA_fdr17=",na17)

if __name__=="__main__":
    try: main()
    except Exception: traceback.print_exc(); raise
