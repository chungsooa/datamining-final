"""build_network_v3.py - exploratory CTD evidence figures (Fig A/B/C). Run from the project folder.
Never overwrites existing outputs. Changes vs v2: Agg backend, de-duplicated Fig B edges,
Fig C built from CTD evidence for all 5 pyrethroids + INCB (by CAS) with direction symbols,
zero-record genes computed from data, layout with explicit axes limits."""
import csv, os, sys
from collections import defaultdict
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

PY = {"prallethrin": "23031-36-9", "permethrin": "52645-53-1", "piperonyl butoxide": "51-03-6",
      "decamethrin": "52820-00-5", "bifenthrin": "82657-04-3"}
PY_CAS = {v: k for k, v in PY.items()}
COLLAPSE = {"AR.L": "AR", "ESR1.L": "ESR1", "ESR2A": "ESR2", "ESR2B": "ESR2"}
OUT = {"A": "fig_network_A_geo_genes_v3.png", "B": "fig_network_B_prallethrin_pair_v3.png",
       "C": "fig_matrix_C_evidence_v3.png", "edges": "network_edges_used_v3.csv", "notes": "network_notes_v3.md"}
FILES = {"py": "ctd_pyrethroid_hits_v4.csv", "incb": "ctd_incb_hits_v4.csv", "chem": "ctd_chemical_first_v4.csv",
         "union": "union_gene_ids_v1.csv", "allgc": "ctd_gene_chemical_v4.csv"}
NEED = {"py": ["query_symbol", "query_geneid", "cas_rn", "chemical_name", "organism", "pmids", "interaction_actions"],
        "incb": ["query_symbol", "query_geneid", "cas_rn", "chemical_name", "organism", "pmids", "interaction_actions"],
        "chem": ["chemical_name", "cas_rn", "gene_symbol", "gene_id", "organism", "interaction_actions", "pmids"],
        "union": ["symbol", "entrez_geneid", "gene_type", "model_support", "group_direction", "platform_direction"]}
Y = {"KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY"}
missing_cols = []

def read(key):
    with open(FILES[key], encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f); rows = list(rd); cols = rd.fieldnames or []
    print(f"[{FILES[key]}] columns: {cols}")
    for c in NEED.get(key, []):
        if c not in cols: missing_cols.append((FILES[key], c))
    return rows, cols

def pm(x): return {z.strip() for z in str(x or "").replace(";", "|").split("|") if z.strip()}
def canon(s): s = (s or "").strip(); return COLLAPSE.get(s, s).upper()
def width(n): return min(6, .8 + .5 * n)
def dir_of(r):
    d = (r.get("group_direction") or r.get("platform_direction") or "").lower()
    return "up" if "up" in d else "down" if "down" in d else ""
def dcolor(d): return {"up": "#4daf4a", "down": "#377eb8"}.get(d, "#bdbdbd")
def act_flags(a):
    toks = [t.strip().lower() for t in str(a or "").split("|") if t.strip()]
    return any(t.startswith("increases") for t in toks), any(t.startswith("decreases") for t in toks)
def arrow(e):
    if e["inc"] and e["dec"]: return "±"
    if e["inc"]: return "↑"
    if e["dec"]: return "↓"
    return "●"

def main():
    old = [p for p in OUT.values() if os.path.exists(p)]
    if old: sys.exit("Refusing to overwrite: " + ", ".join(old))
    py, _ = read("py"); incb, _ = read("incb"); chem, _ = read("chem"); union, _ = read("union")
    allgc = None
    if os.path.exists(FILES["allgc"]): allgc, gcols = read("allgc")

    # GEO genes (protein-coding with Entrez)
    geo = {}
    for r in union:
        if r.get("gene_type") == "protein-coding" and r.get("entrez_geneid", "").strip():
            geo[r["symbol"].upper()] = r
    geo_dir = {s: dir_of(r) for s, r in geo.items()}

    # evidence[(cas, SYMBOL)] merged from all sources, PMIDs unioned
    ev = {}; cname = {}
    def add(cas, name, sym, org, pmids, actions, src):
        cas = cas.strip(); cname.setdefault(cas, PY_CAS.get(cas, name.strip().lower()))
        e = ev.setdefault((cas, canon(sym)), {"pmids": set(), "orgs": set(), "inc": False, "dec": False, "orig": set(), "src": set()})
        e["pmids"] |= pm(pmids); e["orgs"].add(org); i, d = act_flags(actions); e["inc"] |= i; e["dec"] |= d
        e["orig"].add(sym); e["src"].add(src)
    for r in chem:
        if r["cas_rn"].strip() in PY_CAS: add(r["cas_rn"], r["chemical_name"], r["gene_symbol"], r["organism"], r["pmids"], r["interaction_actions"], "chem")
    for r in py:
        if r["cas_rn"].strip() in PY_CAS: add(r["cas_rn"], r["chemical_name"], r["query_symbol"], r["organism"], r["pmids"], r["interaction_actions"], "pyhits")
    incb_cas = []
    for r in incb:
        add(r["cas_rn"], r["chemical_name"], r["query_symbol"], r["organism"], r["pmids"], r["interaction_actions"], "incb")
        if r["cas_rn"].strip() not in incb_cas: incb_cas.append(r["cas_rn"].strip())
    # one display name per CAS (INCB names lowercased)
    incb_names = sorted({cname[c] for c in incb_cas if c not in PY_CAS})
    name2cas = {cname[c]: c for c in cname}

    # ---------- Figure A ----------
    edgesA = {(c, s): e for (c, s), e in ev.items() if s in geo}
    chA_py = [n for n in PY if any(name2cas.get(n) == c for c, _ in edgesA)]
    chA_in = [n for n in incb_names if any(name2cas.get(n) == c for c, _ in edgesA)]
    chA = chA_py + chA_in
    genesA = sorted({s for _, s in edgesA}, key=lambda s: (-sum(len(e["pmids"]) for (c, g), e in edgesA.items() if g == s), s))
    n_c, n_g = len(chA), len(genesA)
    fig, ax = plt.subplots(figsize=(14, max(8, n_g * .35, n_c * .5))); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ys = {}; top, bot = .92, .08; gap = .04 if chA_py and chA_in else 0
    step = (top - bot - gap) / max(n_c - 1, 1)
    for i, n in enumerate(chA): ys[n] = top - i * step - (gap if i >= len(chA_py) else 0)
    pg = {s: (.80, top - i * (top - bot) / max(n_g - 1, 1)) for i, s in enumerate(genesA)}
    for (c, s), e in edgesA.items():
        n = cname[c]; human = any("homo" in o.lower() for o in e["orgs"])
        ax.plot([.2, pg[s][0]], [ys[n], pg[s][1]], color="#e67e22" if c in PY_CAS else "#636363", lw=width(len(e["pmids"])), ls="-" if human else "--", alpha=.6, zorder=1)
    for n in chA:
        ax.scatter(.2, ys[n], s=240, color="#f4a261" if n in PY else "#b0b0b0", edgecolor="black", zorder=3); ax.text(.18, ys[n], n, ha="right", va="center", fontsize=9)
    for s, (x, y) in pg.items():
        r = geo[s]; ms = r.get("model_support", "")
        ax.scatter(x, y, s=190, color="#bdbdbd" if s in Y else dcolor(geo_dir[s]), edgecolor={"both": "black", "group_only": "red"}.get(ms, "purple"), linewidth=2.2, zorder=3)
        ax.text(x + .02, y, r["symbol"], ha="left", va="center", fontsize=9)
    if chA_py: ax.text(.02, ys[chA_py[0]] + .05, "Pyrethroids / synergist", weight="bold", fontsize=10)
    if chA_in: ax.text(.02, ys[chA_in[0]] + .05, "INCB-controlled substances", weight="bold", fontsize=10)
    ax.set_title("Figure A: CTD chemical–gene evidence for GEO MDD genes (exploratory)", fontsize=12)
    H = [Line2D([0], [0], marker="o", color="w", label="up in MDD", markerfacecolor="#4daf4a", markersize=9),
         Line2D([0], [0], marker="o", color="w", label="down in MDD", markerfacecolor="#377eb8", markersize=9),
         Line2D([0], [0], marker="o", color="w", label="Y-linked (possible sex confound)", markerfacecolor="#bdbdbd", markersize=9),
         Line2D([0], [0], marker="o", color="w", label="both models", markeredgecolor="black", markerfacecolor="white", markersize=9, markeredgewidth=2),
         Line2D([0], [0], marker="o", color="w", label="group_only", markeredgecolor="red", markerfacecolor="white", markersize=9, markeredgewidth=2),
         Line2D([0], [0], marker="o", color="w", label="platform_only", markeredgecolor="purple", markerfacecolor="white", markersize=9, markeredgewidth=2),
         Line2D([0], [0], color="#777", label="solid: human evidence"), Line2D([0], [0], color="#777", ls="--", label="dashed: non-human only"),
         Line2D([0], [0], color="#777", lw=4, label="width = distinct PMIDs")]
    ax.legend(handles=H, loc="upper center", bbox_to_anchor=(.5, -.01), ncol=3, fontsize=8, frameon=False)
    fig.text(.5, .005, "Literature-curated CTD reports; not proof of mixture effects.", ha="center", fontsize=8)
    fig.savefig(OUT["A"], dpi=300, bbox_inches="tight"); plt.close(fig)
    edgeout = [{"figure": "A", "source": cname[c], "target": s, "distinct_pmid_count": len(e["pmids"]), "edge_width": width(len(e["pmids"])),
                "organisms": "|".join(sorted(e["orgs"])), "line_style": "solid" if any("homo" in o.lower() for o in e["orgs"]) else "dashed",
                "direction_symbol": arrow(e), "collapsed_from": ""} for (c, s), e in edgesA.items()]

    # ---------- Figure B ----------
    P = {n: {s: e for (c, s), e in ev.items() if c == PY[n]} for n in PY}
    bg = sorted(set(P["prallethrin"]) & (set(P["permethrin"]) | set(P["piperonyl butoxide"])), key=lambda s: (-len(P["prallethrin"][s]["pmids"]), s))
    partners = ["permethrin", "piperonyl butoxide"]
    fig, ax = plt.subplots(figsize=(12, max(6, len(bg) * .55))); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ps = {"prallethrin": (.12, .72), "permethrin": (.12, .45), "piperonyl butoxide": (.12, .2)}
    pgb = {s: (.82, .94 - i * (.88) / max(len(bg) - 1, 1)) for i, s in enumerate(bg)}
    drawn = set()
    for s in bg:
        for src in ["prallethrin"] + partners:
            if s not in P[src] or (src, s) in drawn: continue
            drawn.add((src, s)); e = P[src][s]
            ax.plot([ps[src][0], pgb[s][0]], [ps[src][1], pgb[s][1]], color="#e67e22", lw=width(len(e["pmids"])), alpha=.6, zorder=1)
            edgeout.append({"figure": "B", "source": src, "target": s, "distinct_pmid_count": len(e["pmids"]), "edge_width": width(len(e["pmids"])),
                            "organisms": "|".join(sorted(e["orgs"])), "line_style": "solid", "direction_symbol": arrow(e),
                            "collapsed_from": "|".join(sorted(x for x in e["orig"] if x.upper() != s)) })
    for n, p in ps.items(): ax.scatter(*p, s=320, color="#f4a261", edgecolor="black", zorder=3); ax.text(p[0] - .02, p[1], n, ha="right", va="center", fontsize=10)
    for s, p in pgb.items():
        single = len(P["prallethrin"][s]["pmids"]) == 1
        ax.scatter(*p, s=210, color=dcolor(geo_dir.get(s, "")) if s in geo else "#e0e0e0", edgecolor="black", linewidth=2, linestyles=":" if single else "-", zorder=3)
        ax.text(p[0] + .02, p[1], s + f"  (pral. PMIDs: {len(P['prallethrin'][s]['pmids'])})", ha="left", va="center", fontsize=9)
    H = [Line2D([0], [0], marker="o", color="w", label="up in MDD (GEO DEG)", markerfacecolor="#4daf4a", markersize=9),
         Line2D([0], [0], marker="o", color="w", label="down in MDD (GEO DEG)", markerfacecolor="#377eb8", markersize=9),
         Line2D([0], [0], marker="o", color="w", label="not a GEO DEG", markeredgecolor="black", markerfacecolor="#e0e0e0", markersize=9),
         Line2D([0], [0], color="#e67e22", lw=4, label="width = distinct PMIDs"),
         Line2D([0], [0], marker="o", color="w", label="dotted outline: prallethrin evidence = single PMID", markeredgecolor="black", markerfacecolor="white", markersize=9)]
    ax.legend(handles=H, loc="upper center", bbox_to_anchor=(.5, -.01), ncol=2, fontsize=8, frameon=False)
    ax.set_title("Figure B: genes with CTD evidence for prallethrin and a partner chemical (exploratory)", fontsize=11)
    fig.text(.5, .005, "Shared CTD reports are not proof of synergy or causation.", ha="center", fontsize=8)
    fig.savefig(OUT["B"], dpi=300, bbox_inches="tight"); plt.close(fig)

    # ---------- Figure C ----------
    cols = list(PY) + incb_names
    rows_g = sorted({s for _, s in edgesA} | set(bg))
    fig, ax = plt.subplots(figsize=(max(11, len(cols) * 1.1), max(7, len(rows_g) * .38)))
    ax.set_xlim(-.6, len(cols) - .4); ax.set_ylim(len(rows_g) - .4, -.6)
    cnt = defaultdict(int)
    for yi, s in enumerate(rows_g):
        for xi, n in enumerate(cols):
            e = ev.get((name2cas.get(n, PY.get(n, "")), s))
            if not e or not e["pmids"]: continue
            cnt[n] += 1
            ax.scatter(xi, yi, s=60 + 35 * len(e["pmids"]), color="#e67e22" if n in PY else "#636363", alpha=.35, zorder=2)
            ax.text(xi, yi, arrow(e), ha="center", va="center", fontsize=9, zorder=3)
    ax.set_xticks(range(len(cols))); ax.set_xticklabels(cols, rotation=55, ha="right"); ax.set_yticks(range(len(rows_g)))
    ax.set_yticklabels([s + ("  *" if s in geo else "") for s in rows_g], fontsize=8); ax.grid(alpha=.2)
    ax.set_title("Figure C: CTD evidence matrix (exploratory)")
    ax.set_xlabel("Chemical (orange = pyrethroid/synergist, grey = INCB)\n\n"
                  "Dot size = distinct PMIDs. ↑ increased, ↓ decreased, ± both reported, ● direction not stated. * = GEO MDD gene.\n"
                  "INCB chemicals were queried only for GEO genes: empty INCB cells on non-GEO genes mean 'not queried'.", fontsize=8)
    fig.savefig(OUT["C"], dpi=300, bbox_inches="tight"); plt.close(fig)

    # ---------- zero-record genes ----------
    hit_ids = {r["query_geneid"].strip() for r in py + incb} | {r["gene_id"].strip() for r in chem}
    zero_note = ""
    if allgc is not None:
        idcol = next((c for c in ("query_geneid", "gene_id", "GeneID", "geneid") if c in gcols), None)
        if idcol:
            all_ids = {r[idcol].strip() for r in allgc}
            zero = [r["symbol"] for r in geo.values() if r["entrez_geneid"].strip() not in all_ids]
            zero_note = f"(from {FILES['allgc']}, column {idcol})"
        else:
            zero = None; zero_note = f"{FILES['allgc']} has no recognised GeneID column; cannot compute"
            missing_cols.append((FILES["allgc"], "GeneID column"))
    else:
        zero = None; zero_note = f"{FILES['allgc']} not found; cannot compute"
    noedge = [s for s in geo if s not in {x for _, x in edgesA}]

    with open(OUT["edges"], "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(edgeout[0])); w.writeheader(); w.writerows(edgeout)
    with open(OUT["notes"], "w", encoding="utf-8") as f:
        f.write("# Network notes v3 (exploratory)\n\n")
        f.write(f"- Figure A: {n_c} chemical nodes, {n_g} gene nodes, {len(edgesA)} edges.\n")
        f.write(f"- Figure B: {len(bg)} shared gene nodes, {sum(r['figure']=='B' for r in edgeout)} edges (deduplicated).\n")
        f.write(f"- Figure C: {len(rows_g)} rows x {len(cols)} columns; non-empty cells per chemical: {dict(cnt)}.\n\n")
        f.write("Genes with no edge in Figure A (not the same as zero CTD records): " + (", ".join(sorted(noedge)) or "none") + "\n\n")
        f.write("Genes with truly 0 CTD records " + zero_note + ": " + (", ".join(zero) if zero else ("none" if zero is not None else "NOT COMPUTED")) + "\n\n")
        f.write("Collapses: AR.L->AR, ESR1.L->ESR1, ESR2A/ESR2B->ESR2; PMIDs and organisms were unioned. Chemical identity by exact CAS.\n")
        f.write("Direction symbols are parsed from CTD interaction_actions and can be mixed across studies.\n")
        f.write("All figures are exploratory and do not establish synergy or causation.\n")
    print("Figure A nodes (chem, gene) / edges:", n_c, n_g, len(edgesA))
    print("Figure B shared genes / edges:", len(bg), sum(r["figure"] == "B" for r in edgeout))
    print("Figure C rows x cols:", len(rows_g), len(cols), "non-empty per chemical:", dict(cnt))
    print("genes with no edge in Fig A:", sorted(noedge)); print("truly 0 CTD records:", zero, zero_note)
    print("MISSING COLUMNS:", missing_cols if missing_cols else "none")

if __name__ == "__main__": main()