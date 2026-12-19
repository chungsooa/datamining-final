import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import csv, os, io, traceback

OUT = ["id_crosswalk_v1.csv", "id_crosswalk_notes_v1.md"]

def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f)), list(csv.reader([f.readline()])) if False else None

def norm(x):
    return (x or "").strip()

def find_col(headers, candidates, contains=False):
    low = {h.lower(): h for h in headers}
    for c in candidates:
        if c.lower() in low: return low[c.lower()]
    if contains:
        for h in headers:
            if any(c.lower() in h.lower() for c in candidates): return h
    return None

def csv_mem(headers, rows):
    s=io.StringIO(newline=""); w=csv.writer(s); w.writerow(headers); w.writerows(rows); return s.getvalue()

def main():
    if any(os.path.exists(x) for x in OUT): raise RuntimeError("output already exists: " + ", ".join(x for x in OUT if os.path.exists(x)))
    with open("gene_evidence_table_v2.csv", encoding="utf-8-sig", newline="") as f: genes=list(csv.DictReader(f))
    if len(genes)!=24: raise RuntimeError(f"expected 24 genes, got {len(genes)}")
    symbols=[norm(r.get("symbol")) for r in genes]
    if len(set(symbols))!=24 or any(not x for x in symbols): raise RuntimeError("symbols are not unique/nonempty")
    base={s:r for s,r in zip(symbols,genes)}
    for s in symbols:
        if not norm(base[s].get("entrez_geneid")).isdigit(): raise RuntimeError(f"non-numeric Entrez ID for {s}: {base[s].get('entrez_geneid')}")
    issues=[]; sources={s:["gene_evidence_table_v2.csv"] for s in symbols}; up={}; st={}; kp={}
    with open("uniprot_genes_v1.csv", encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            s=norm(r.get("symbol"));
            if s in base: up[s]=norm(r.get("accession")); sources[s].append("uniprot_genes_v1.csv")
    with open("string_ids_v1.csv", encoding="utf-8-sig", newline="") as f:
        reader=csv.DictReader(f); h=reader.fieldnames or []
        symcol=find_col(h,["symbol","queryItem","query","preferredName"],True)
        idcol=find_col(h,["stringId","string_id","string identifier","protein_external_id"],True)
        if not symcol or not idcol: raise RuntimeError("STRING columns not found; header: " + repr(h))
        for r in reader:
            s=norm(r.get(symcol));
            if s in base: st[s]=norm(r.get(idcol)); sources[s].append("string_ids_v1.csv")
    with open("kegg_gene_pathways_v1.csv", encoding="utf-8-sig", newline="") as f:
        reader=csv.DictReader(f); h=reader.fieldnames or []
        symcol=find_col(h,["symbol"],True); idcol=find_col(h,["kegg_gene_id","gene_id","entrez","gene"],True)
        if idcol:
            for r in reader:
                s=norm(r.get(symcol)); v=norm(r.get(idcol))
                if s in base and v: kp.setdefault(s,set()).add(v); sources[s].append("kegg_gene_pathways_v1.csv")
    rows=[]
    for s in symbols:
        entrez=norm(base[s]["entrez_geneid"]); vals=kp.get(s,set())
        if vals: kegg=";".join(sorted(vals)); k_note=""
        else: kegg="hsa:"+entrez; k_note="derived"
        for label,val in [("UniProt",up.get(s,"")),("STRING",st.get(s,""))]:
            if not val: issues.append((s,"missing",label+" value not found"))
        if len(vals)>1: issues.append((s,"multiple", "KEGG IDs: "+";".join(sorted(vals))))
        rows.append([s,entrez,kegg,up.get(s,""),st.get(s,""),";".join(dict.fromkeys(sources[s])) + ("; note=derived" if k_note else "")])
    text1=csv_mem(["symbol","entrez_geneid","kegg_gene_id","uniprot_accession","string_id","source_files"],rows)
    note="# ID crosswalk notes v1\n\n## Missing or incomplete values\n\n"+"\n".join(f"- {s}: {why}" for s,_,why in issues if _=="missing")
    if not any(x[1]=="missing" for x in issues): note+="- None\n"
    note+="\n## Conflicts or special cases\n\n"+"\n".join(f"- {s}: {why}" for s,t,why in issues if t!="missing")
    if not any(x[1]!="missing" for x in issues): note+="- None\n"
    note+="\nKEGG IDs absent from the input table were constructed as hsa:<Entrez ID> and marked `derived` in source_files.\n"
    contents={OUT[0]:text1,OUT[1]:note}
    made=[]
    try:
        for p,t in contents.items():
            with open(p,"w",encoding="utf-8-sig" if p.endswith(".csv") else "utf-8",newline="" if p.endswith(".csv") else None) as f:f.write(t)
            made.append(p)
    except Exception:
        for p in made:
            try: os.remove(p)
            except OSError: pass
        raise
    print("rows:",len(rows)); print("missing:",[(s,w) for s,t,w in issues if t=="missing"]); print("conflicts/special:",[(s,w) for s,t,w in issues if t!="missing"]); print("wrote:",OUT)

if __name__=="__main__":
    try: main()
    except Exception:
        traceback.print_exc(); raise
