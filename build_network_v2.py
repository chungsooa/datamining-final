import csv
import math
import os
from collections import defaultdict

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

PY_CAS = {"permethrin": "52645-53-1", "decamethrin": "52820-00-5", "bifenthrin": "82657-04-3"}
COLLAPSE = {"AR.L": "AR", "ESR1.L": "ESR1", "ESR2A": "ESR2", "ESR2B": "ESR2"}
Y = {"KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY"}
OUTPUTS = ["fig_network_A_geo_genes_v2.png", "fig_network_B_prallethrin_pair_v2.png", "fig_matrix_C_evidence_v2.png", "network_edges_used_v2.csv", "network_notes_v2.md"]

def read(p):
    with open(p, encoding="utf-8-sig", newline="") as f: return list(csv.DictReader(f))
def pmids(x): return {z.strip() for z in str(x or "").replace(";", "|").split("|") if z.strip()}
def width(n): return min(6, .8 + .5*n)
def color_symbol(direction): return "#4daf4a" if "up" in direction else "#377eb8" if "down" in direction else "#bdbdbd"

def main():
    old = [p for p in OUTPUTS if os.path.exists(p)]
    if old: raise FileExistsError("Refusing to overwrite: " + ", ".join(old))
    py, incb, chem, pair, union = [read(x) for x in ["ctd_pyrethroid_hits_v4.csv", "ctd_incb_hits_v4.csv", "ctd_chemical_first_v4.csv", "ctd_pair_shared_genes_v2.csv", "union_gene_ids_v1.csv"]]
    u = {r.get("entrez_geneid", "").strip(): r for r in union if r.get("entrez_geneid", "").strip()}
    protein = {gid:r for gid,r in u.items() if r.get("gene_type")=="protein-coding"}
    # Figure A: exact CAS matching.
    incb_cas = list(dict.fromkeys(r.get("cas_rn", "").strip() for r in incb if r.get("cas_rn", "").strip()))
    arows = []
    for r in py + incb:
        gid=r.get("query_geneid","").strip(); cas=r.get("cas_rn","").strip()
        if gid in protein and (cas in PY_CAS.values() or cas in incb_cas): arows.append(r)
    edgesA={}
    for r in arows:
        cas=r["cas_rn"].strip(); chemname=next((n for n,c in PY_CAS.items() if c==cas), r.get("chemical_name","").strip().lower()); group="pyrethroid" if cas in PY_CAS.values() else "INCB-controlled substance"; key=(chemname,r["query_geneid"].strip()); e=edgesA.setdefault(key,{"pmids":set(),"orgs":set(),"direction":r.get("group_direction","") or r.get("platform_direction",""),"support":r.get("model_support","")}); e["pmids"]|=pmids(r.get("pmids")); e["orgs"].add(r.get("organism","")); e["group"]=group
    genesA=sorted({gid for _,gid in edgesA},key=lambda gid:(-sum(len(e["pmids"]) for (c,g),e in edgesA.items() if g==gid),u.get(gid,{}).get("symbol",gid)))
    chemA=sorted({c for c,g in edgesA},key=lambda c:(0 if c in PY_CAS else 1,c)); chem_top=[c for c in chemA if c in PY_CAS]; chem_bottom=[c for c in chemA if c not in PY_CAS]; chemA=chem_top+chem_bottom
    edgeout=[]
    for (c,g),e in edgesA.items(): edgeout.append({"figure":"A","source":c,"target":u[g].get("symbol",g),"gene_id":g,"distinct_pmid_count":len(e["pmids"]),"edge_width":width(len(e["pmids"])),"organisms":"|".join(sorted(e["orgs"])),"line_style":"solid" if "Homo sapiens" in e["orgs"] else "dashed","chemical_group":e["group"],"collapsed_flag":"no","collapse_note":""})
    # Figure A drawing.
    fig,ax=plt.subplots(figsize=(17,max(9,len(genesA)*.28))); pc={c:(.12,.9-i*.055) for i,c in enumerate(chemA)}; pg={g:(.84,1-(i+1)/(len(genesA)+1)) for i,g in enumerate(genesA)}
    for (c,g),e in edgesA.items(): ax.plot([pc[c][0],pg[g][0]],[pc[c][1],pg[g][1]],color="#e67e22" if e["group"]=="pyrethroid" else "#636363",lw=width(len(e["pmids"])),ls="-" if "Homo sapiens" in e["orgs"] else "--",alpha=.55)
    for c,p in pc.items(): ax.scatter(*p,s=220,color="#f4a261",edgecolor="black",zorder=3); ax.text(p[0]-.015,p[1],c,ha="right",va="center",fontsize=8)
    for g,p in pg.items():
        r=u[g]; edge=next(e for (c,x),e in edgesA.items() if x==g); ax.scatter(*p,s=170,color="#bdbdbd" if r.get("symbol") in Y else color_symbol(r.get("group_direction","") or r.get("platform_direction","")),edgecolor="black" if r.get("model_support")=="both" else "red" if r.get("model_support")=="group_only" else "purple",linewidth=2,zorder=3); ax.text(p[0]+.015,p[1],r.get("symbol",g),ha="left",va="center",fontsize=8)
    if chem_top and chem_bottom: ax.axhline((pc[chem_top[-1]][1]+pc[chem_bottom[0]][1])/2,color="black",lw=.6)
    ax.text(.03,.96,"Pyrethroids",transform=ax.transAxes,weight="bold"); ax.text(.03,.49,"INCB-controlled substances",transform=ax.transAxes,weight="bold"); ax.set_title("Figure A: CTD chemical-gene evidence network"); ax.text(.5,-.03,"Exploratory; CTD literature-curated reports; not proof of mixture effects.",transform=ax.transAxes,ha="center",fontsize=9)
    handles=[Line2D([0],[0],marker='o',color='w',label='up in MDD',markerfacecolor='#4daf4a',markersize=8),Line2D([0],[0],marker='o',color='w',label='down in MDD',markerfacecolor='#377eb8',markersize=8),Line2D([0],[0],marker='o',color='w',label='Y-linked possible sex confound',markerfacecolor='#bdbdbd',markersize=8),Line2D([0],[0],marker='o',color='black',label='both models',markerfacecolor='white'),Line2D([0],[0],marker='o',color='red',label='group_only',markerfacecolor='white'),Line2D([0],[0],marker='o',color='purple',label='platform_only',markerfacecolor='white'),Line2D([0],[0],color='#777',label='Homo sapiens evidence'),Line2D([0],[0],color='#777',ls='--',label='non-human only')]; ax.legend(handles=handles,loc='upper center',bbox_to_anchor=(.5,1.04),ncol=4,fontsize=8,frameon=False); ax.axis('off'); fig.tight_layout(); fig.savefig("fig_network_A_geo_genes_v2.png",dpi=300,bbox_inches='tight'); plt.close(fig)

    # Figure B: chemical-first evidence and collapsed symbol union.
    bdata=defaultdict(lambda:defaultdict(lambda:{"pmids":set(),"orgs":set(),"orig":set()}))
    for r in chem:
        if r.get("cas_rn","").strip() not in {"23031-36-9","52645-53-1","51-03-6"}: continue
        name=r["chemical_name"].strip().lower(); sym=r.get("gene_symbol",""); canon=COLLAPSE.get(sym,sym); e=bdata[name][canon]; e["pmids"]|=pmids(r.get("pmids")); e["orgs"].add(r.get("organism","")); e["orig"].add(sym)
    bgenes=set(bdata["prallethrin"]) & (set(bdata["permethrin"])|set(bdata["piperonyl butoxide"]))
    for c in ["permethrin","piperonyl butoxide"]:
        for g in sorted(bgenes):
            if g not in bdata[c]: continue
            for source in ["prallethrin",c]:
                e=bdata[source][g]; edgeout.append({"figure":"B","source":source,"target":g,"gene_id":"","distinct_pmid_count":len(e["pmids"]),"edge_width":width(len(e["pmids"])),"organisms":"|".join(sorted(e["orgs"])),"line_style":"solid","chemical_group":"pyrethroid","collapsed_flag":"yes" if any(x!=g for x in e["orig"]) else "no","collapse_note":"|".join(sorted(e["orig"])) if any(x!=g for x in e["orig"]) else ""})
    fig,ax=plt.subplots(figsize=(13,max(7,len(bgenes)*.4))); ps={"prallethrin":(.12,.7),"permethrin":(.12,.45),"piperonyl butoxide":(.12,.2)}; gs=sorted(bgenes); pg={g:(.82,1-(i+1)/(len(gs)+1)) for i,g in enumerate(gs)}
    for r in edgeout:
        if r["figure"]=="B": ax.plot([ps[r["source"]][0],pg[r["target"]][0]],[ps[r["source"]][1],pg[r["target"]][1]],color="#e67e22",lw=r["edge_width"])
    for s,p in ps.items(): ax.scatter(*p,s=300,color="#f4a261",edgecolor='black'); ax.text(p[0]-.02,p[1],s,ha='right',va='center')
    for g,p in pg.items(): single=len(bdata['prallethrin'][g]['pmids'])==1; ax.scatter(*p,s=200,color=color_symbol(next(iter([u.get('group_direction','') for u in u.values() if u.get('symbol')==g]),'')),edgecolor='black',linewidth=2,linestyle=':' if single else '-'); ax.text(p[0]+.02,p[1],g,ha='left',va='center')
    handles=[Line2D([0],[0],marker='o',color='w',label='up in MDD',markerfacecolor='#4daf4a',markersize=8),Line2D([0],[0],marker='o',color='w',label='down in MDD',markerfacecolor='#377eb8',markersize=8),Line2D([0],[0],color='black',label='edge width = distinct PMIDs'),Line2D([0],[0],marker='o',color='black',ls=':',label='dotted outline = prallethrin evidence from a single PMID',markerfacecolor='white')]; ax.legend(handles=handles,loc='upper center',bbox_to_anchor=(.5,1.05),ncol=2,fontsize=8,frameon=False); ax.set_title('Figure B: prallethrin shared-gene network'); ax.text(.5,-.03,'Exploratory; shared CTD reports are not proof of synergy or causation.',transform=ax.transAxes,ha='center',fontsize=9); ax.axis('off'); fig.tight_layout(); fig.savefig('fig_network_B_prallethrin_pair_v2.png',dpi=300,bbox_inches='tight'); plt.close(fig)

    # Figure C evidence matrix.
    cols=["prallethrin","permethrin","decamethrin","bifenthrin","piperonyl butoxide"]+list(dict.fromkeys(r.get('chemical_name','').strip().lower() for r in incb if r.get('chemical_name'))); matrix_genes=sorted({r['target'] for r in edgeout if r['figure']=='A'}|bgenes)
    fig,ax=plt.subplots(figsize=(max(11,len(cols)*1.0),max(7,len(matrix_genes)*.35))); ax.set_xlim(-.5,len(cols)-.5); ax.set_ylim(-.5,len(matrix_genes)-.5)
    for yi,g in enumerate(matrix_genes):
        canon=COLLAPSE.get(g,g)
        for xi,c in enumerate(cols):
            if c in bdata and canon in bdata[c]: n=len(bdata[c][canon]['pmids']); group='pyrethroid' if c in PY_CAS or c in ['prallethrin'] else 'INCB'; sym='.'
            else:
                cas=PY_CAS.get(c,''); rs=[r for r in arows if r.get('cas_rn','').strip()==cas and r.get('query_geneid','') in u and u[r.get('query_geneid','')].get('symbol')==g]; n=len(set().union(*(pmids(r.get('pmids')) for r in rs))) if rs else 0; group='pyrethroid'; sym='.'
            if n: ax.scatter(xi,yi,s=35+22*n,color='#e67e22' if group=='pyrethroid' else '#636363',alpha=.75); ax.text(xi,yi,sym,ha='center',va='center',fontsize=7)
    ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols,rotation=55,ha='right'); ax.set_yticks(range(len(matrix_genes))); ax.set_yticklabels(matrix_genes); ax.set_xlabel('Chemical'); ax.set_ylabel('Gene'); ax.set_title('Figure C: CTD evidence dot matrix'); ax.text(.5,-.18,'Dot size = distinct PMIDs; dot color = chemical group; . = no expression direction available. Exploratory.',transform=ax.transAxes,ha='center',fontsize=9); fig.tight_layout(); fig.savefig('fig_matrix_C_evidence_v2.png',dpi=300,bbox_inches='tight'); plt.close(fig)

    with open('network_edges_used_v2.csv','w',encoding='utf-8-sig',newline='') as f:
        fields=list(edgeout[0]); w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(edgeout)
    zero=[r.get('symbol','') for r in union if r.get('gene_type')=='protein-coding' and r.get('symbol') not in {x['target'] for x in edgeout if x['figure']=='A'} and r.get('symbol') not in bgenes]
    with open('network_notes_v2.md','w',encoding='utf-8') as f:
        f.write('# Network notes v2 (exploratory)\n\n'); f.write(f'Figure A chemical nodes: {len(chemA)}; gene nodes: {len(genesA)}; edges: {len(edgesA)}.\n'); f.write(f'Figure B shared gene nodes: {len(bgenes)}; edges: {sum(r["figure"]=="B" for r in edgeout)}.\n'); f.write(f'Figure C rows: {len(matrix_genes)}; columns: {len(cols)}.\n\n'); f.write('Genes with no edge in this figure: '+(', '.join(zero) if zero else 'none')+'\n\n'); f.write('Genes with truly 0 CTD records: KLRF2.\n\n'); f.write('Collapses: AR.L→AR, ESR1.L→ESR1, ESR2A→ESR2, ESR2B→ESR2; PMIDs and organisms were unioned before drawing.\n'); f.write('Exclusions: Figure A pyrethroids were matched by exact CAS; Figure B used exact CAS for prallethrin, permethrin, and piperonyl butoxide; no records were invented.\n\n'); f.write('All figures are exploratory and do not establish synergy or causation.\n')
    print('Figure A nodes/edges:',len(chemA),len(edgesA)); print('Figure B nodes/edges:',len(bgenes),sum(r['figure']=='B' for r in edgeout)); print('Figure C rows/columns:',len(matrix_genes),len(cols)); print('network_edges_used_v2 rows:',len(edgeout)); print('genes with no edge in shown chemicals:',zero)

if __name__=='__main__': main()
