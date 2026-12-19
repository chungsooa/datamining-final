import csv
import math
import os
from collections import Counter, defaultdict

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


OUTS = ["fig_network_A_geo_genes_v1.png", "fig_network_B_prallethrin_pair_v1.png", "network_edges_used_v1.csv", "network_notes_v1.md"]
Y_LINKED = {"KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY"}
COLLAPSE = {"AR.L": "AR", "ESR1.L": "ESR1", "ESR2A": "ESR2", "ESR2B": "ESR2"}


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def split_pmids(value):
    return {x.strip() for x in str(value or "").replace(";", "|").split("|") if x.strip()}


def safe_name(value):
    return str(value or "").strip()


def main():
    existing = [x for x in OUTS if os.path.exists(x)]
    if existing:
        raise FileExistsError("Refusing to overwrite existing outputs: " + ", ".join(existing))
    py = read_csv("ctd_pyrethroid_hits_v4.csv")
    incb = read_csv("ctd_incb_hits_v4.csv")
    pair = read_csv("ctd_pair_shared_genes_v2.csv")
    chem = read_csv("ctd_chemical_first_v4.csv")
    union = read_csv("union_gene_ids_v1.csv")
    union_by_id = {r.get("entrez_geneid", "").strip(): r for r in union if r.get("entrez_geneid", "").strip()}
    protein_ids = {gid for gid, r in union_by_id.items() if r.get("gene_type") == "protein-coding"}
    protein_symbols = {gid: r.get("symbol", "") for gid, r in union_by_id.items() if gid in protein_ids}
    all_gene_ids = {r.get("query_geneid", "").strip() for r in py + incb if r.get("query_geneid", "").strip()} & protein_ids
    all_ctd_gene_ids = set(r.get("query_geneid", "").strip() for r in py + incb if r.get("query_geneid", "").strip())

    # Figure A에서 사용할 chemical-gene evidence를 합칩니다.
    a_rows = [r for r in py + incb if r.get("query_geneid", "").strip() in protein_ids]
    incb_chemicals = list(dict.fromkeys(safe_name(r.get("chemical_name")) for r in incb if safe_name(r.get("chemical_name"))))
    a_chemicals = ["permethrin", "decamethrin", "bifenthrin"] + incb_chemicals
    a_rows = [r for r in a_rows if safe_name(r.get("chemical_name")) in a_chemicals]
    a_edges = {}
    for r in a_rows:
        key = (safe_name(r.get("chemical_name")), r.get("query_geneid", "").strip())
        e = a_edges.setdefault(key, {"pmids": set(), "organisms": set(), "model_support": r.get("model_support", ""), "direction": r.get("group_direction", "") or r.get("platform_direction", "")})
        e["pmids"] |= split_pmids(r.get("pmids")); e["organisms"].add(r.get("organism", ""))

    edge_rows = []
    for (chemical, gid), e in a_edges.items():
        organisms = sorted(e["organisms"])
        edge_rows.append({"figure": "A", "source": chemical, "target": protein_symbols.get(gid, gid), "gene_id": gid, "edge_width": len(e["pmids"]), "distinct_pmid_count": len(e["pmids"]), "organisms": "|".join(organisms), "line_style": "solid" if "Homo sapiens" in e["organisms"] else "dashed", "model_support": e["model_support"], "direction": e["direction"], "y_linked": "yes" if protein_symbols.get(gid, "") in Y_LINKED else "no", "collapsed_flag": "no", "collapse_note": ""})

    # 수동 layered layout: chemicals 왼쪽, genes 오른쪽.
    genes = sorted({r["target"] for r in edge_rows}); chemicals = sorted({r["source"] for r in edge_rows})
    fig, ax = plt.subplots(figsize=(16, max(8, len(genes) * 0.32)))
    pos_c = {c: (0.08, 1 - (i + 1) / (len(chemicals) + 1)) for i, c in enumerate(chemicals)}
    pos_g = {g: (0.82, 1 - (i + 1) / (len(genes) + 1)) for i, g in enumerate(genes)}
    for e in edge_rows:
        ax.plot([pos_c[e["source"]][0], pos_g[e["target"]][0]], [pos_c[e["source"]][1], pos_g[e["target"]][1]], color="#888888", alpha=.45, linewidth=max(.5, min(5, .5 + math.log1p(e["edge_width"]))), linestyle="-" if e["line_style"] == "solid" else "--", zorder=1)
    for c, p in pos_c.items(): ax.scatter(*p, s=240, color="#f4a261", edgecolor="black", zorder=3); ax.text(p[0]-.015, p[1], c, ha="right", va="center", fontsize=8)
    for g, p in pos_g.items():
        rr = next(r for r in edge_rows if r["target"] == g); color = "#bdbdbd" if rr["y_linked"] == "yes" else ("#4daf4a" if "up" in rr["direction"] else "#377eb8"); outline = "black" if rr["model_support"] == "both" else ("#e41a1c" if rr["model_support"] == "group_only" else "#984ea3")
        ax.scatter(*p, s=180, color=color, edgecolor=outline, linewidth=2, zorder=3); ax.text(p[0]+.015, p[1], g, ha="left", va="center", fontsize=8)
    ax.set_title("Figure A: CTD chemical-gene network for GEO genes")
    ax.text(.5, -.03, "Exploratory; CTD = literature-curated reports; not proof of mixture effects.", transform=ax.transAxes, ha="center", fontsize=9)
    ax.legend(handles=[Line2D([0], [0], marker="o", color="w", label="Y-linked (possible sex confound)", markerfacecolor="#bdbdbd", markeredgecolor="black", markersize=9), Line2D([0], [0], color="#777", label="Homo sapiens evidence", linestyle="-"), Line2D([0], [0], color="#777", label="non-human only", linestyle="--")], loc="upper center", bbox_to_anchor=(.5, 1.02), ncol=3, frameon=False)
    ax.axis("off"); fig.tight_layout(); fig.savefig("fig_network_A_geo_genes_v1.png", dpi=300, bbox_inches="tight"); plt.close(fig)

    # Figure B: pair CSV와 chemical-first evidence에서 두 chemical의 gene evidence를 구성합니다.
    pair_rows = []
    for r in pair:
        if r.get("chemical_b") not in {"permethrin", "piperonyl butoxide"}:
            continue
        symbol = r.get("symbol", ""); collapsed = symbol in COLLAPSE
        pair_rows.append({"figure": "B", "source": "prallethrin", "target": COLLAPSE.get(symbol, symbol), "gene_id": r.get("gene_id", ""), "edge_width": r.get("prallethrin_distinct_pmid_count", ""), "distinct_pmid_count": r.get("prallethrin_distinct_pmid_count", ""), "organisms": "", "line_style": "solid", "model_support": union_by_id.get(r.get("gene_id", ""), {}).get("model_support", ""), "direction": union_by_id.get(r.get("gene_id", ""), {}).get("group_direction", ""), "y_linked": "no", "collapsed_flag": "yes" if collapsed else "no", "collapse_note": f"{symbol} collapsed to {COLLAPSE[symbol]}" if collapsed else ""})
        pair_rows.append({"figure": "B", "source": r.get("chemical_b", ""), "target": COLLAPSE.get(symbol, symbol), "gene_id": r.get("gene_id", ""), "edge_width": r.get("other_distinct_pmid_count", ""), "distinct_pmid_count": r.get("other_distinct_pmid_count", ""), "organisms": "", "line_style": "solid", "model_support": union_by_id.get(r.get("gene_id", ""), {}).get("model_support", ""), "direction": union_by_id.get(r.get("gene_id", ""), {}).get("group_direction", ""), "y_linked": "no", "collapsed_flag": "yes" if collapsed else "no", "collapse_note": f"{symbol} collapsed to {COLLAPSE[symbol]}" if collapsed else ""})
    fig, ax = plt.subplots(figsize=(13, max(7, len(set(r["target"] for r in pair_rows)) * .45)))
    nodes = sorted(set(r["target"] for r in pair_rows)); sources = ["prallethrin", "permethrin", "piperonyl butoxide"]; ps = {s: (.1, .72 - i*.28) for i,s in enumerate(sources)}; pg = {g: (.82, 1-(i+1)/(len(nodes)+1)) for i,g in enumerate(nodes)}
    for r in pair_rows:
        ax.plot([ps[r["source"]][0], pg[r["target"]][0]], [ps[r["source"]][1], pg[r["target"]][1]], color="#777", linewidth=max(.8, min(5, .8+math.log1p(float(r["edge_width"])))))
    for s,p in ps.items(): ax.scatter(*p,s=300,color="#f4a261",edgecolor="black"); ax.text(p[0]-.02,p[1],s,ha="right",va="center")
    for g,p in pg.items():
        single = any(r["target"] == g and r["source"] == "prallethrin" and str(r["distinct_pmid_count"]) == "1" for r in pair_rows); ax.scatter(*p,s=210,color="#9ecae1",edgecolor="black",linewidth=2,linestyle=":" if single else "-"); ax.text(p[0]+.02,p[1],g,ha="left",va="center")
    ax.set_title("Figure B: prallethrin shared-gene pair network"); ax.text(.5,-.03,"Exploratory; shared CTD reports are not proof of synergy or causation.",transform=ax.transAxes,ha="center",fontsize=9); ax.axis("off"); fig.tight_layout(); fig.savefig("fig_network_B_prallethrin_pair_v1.png",dpi=300,bbox_inches="tight"); plt.close(fig)

    fields = list(edge_rows[0]) if edge_rows else ["figure", "source", "target", "gene_id", "edge_width", "distinct_pmid_count", "organisms", "line_style", "model_support", "direction", "y_linked", "collapsed_flag", "collapse_note"]
    with open("network_edges_used_v1.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(edge_rows + pair_rows)
    zero_genes = sorted(set(protein_symbols.values()) - {r["target"] for r in edge_rows})
    with open("network_notes_v1.md", "w", encoding="utf-8") as f:
        f.write("# Network notes (exploratory)\n\n")
        f.write(f"Figure A nodes: {len(chemicals)} chemical nodes + {len(genes)} gene nodes; edges: {len(edge_rows)}.\n")
        f.write(f"Figure B shared-gene edges: {len(pair_rows)}; shared-gene nodes: {len(set(r['target'] for r in pair_rows))}.\n\n")
        f.write("Genes with 0 CTD records: " + (", ".join(zero_genes) if zero_genes else "none observed") + "\n\n")
        f.write("Y-linked genes are grey and labeled in the legend as possible sex confounds. Edge width is based on distinct PMID count. Solid/dashed Figure A edges indicate any Homo sapiens evidence versus non-human-only evidence.\n\n")
        f.write("Collapses: " + ("; ".join(sorted(set(r["collapse_note"] for r in pair_rows if r["collapse_note"]))) if any(r["collapse_note"] for r in pair_rows) else "none observed") + "\n")
        f.write("Exclusions: Figure A used only protein-coding union genes with CTD records and the specified chemical groups; Figure B used only prallethrin, permethrin, and piperonyl butoxide shared-gene rows. No records were invented.\n\n")
        f.write("The figures are exploratory and do not establish mixture effects, synergy, or causation.\n")
    print("Figure A nodes/edges:", len(chemicals), len(edge_rows)); print("Figure B shared-gene edges:", len(pair_rows)); print("network_edges_used_v1 rows:", len(edge_rows)+len(pair_rows)); print("genes with 0 CTD records:", zero_genes)


if __name__ == "__main__": main()
