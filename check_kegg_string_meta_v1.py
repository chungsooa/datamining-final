import csv
import json
import os
import time
import traceback
from datetime import date
from urllib.request import Request, urlopen

UA = "Mozilla/5.0 (compatible; KEGG-STRING-meta-check/1.0)"
COMPOUNDS = ["C18510", "C14388", "C18880", "C10985", "C10980"]
GENES = [("SCN3B", "55800"), ("NR4A2", "4929"), ("FOSB", "2354"), ("SLC12A5", "57468")]
OUT = ["string_version_v1.json", "kegg_compounds_exact_v1.csv", "kegg_compound_ids_v1.csv", "kegg_gene_entry_pathways_v1.csv", "meta_check_log_v1.md", "meta_check_errors_v1.log"]
OUT += ["kegg_entry_" + x + "_v1.txt" for x in COMPOUNDS]
OUT += ["kegg_gene_entry_" + s + "_v1.txt" for s, _ in GENES]
last = 0.0

def get(url):
    global last
    wait = 1.0 - (time.monotonic() - last)
    if wait > 0: time.sleep(wait)
    try:
        with urlopen(Request(url, headers={"User-Agent": UA}), timeout=60) as r:
            text = r.read().decode("utf-8", errors="replace")
        last = time.monotonic()
        return text
    except Exception:
        last = time.monotonic()
        raise

def field_lines(text, key):
    vals=[]
    for line in text.splitlines():
        if line.startswith(key): vals.append(line[12:].strip())
        elif vals and line.startswith(" ") and not line.startswith(" "):
            vals.append(line.strip())
    return vals

def parse_entry(text):
    names=[]; cas=[]; pubchem=[]; chebi=[]; has_pathway=False; current=None
    for line in text.splitlines():
        key=line[:12].strip(); value=line[12:].strip()
        if key == "NAME": names.append(value); current="NAME"
        elif key == "DBLINKS": current="DBLINKS"
        elif key == "PATHWAY": has_pathway=True; current="PATHWAY"
        elif line.startswith(" ") and current == "NAME": names.append(value)
        elif line.startswith(" ") and current == "DBLINKS":
            if value.startswith("CAS:"): cas.append(value[4:].strip())
            elif value.startswith("PubChem:"): pubchem.append(value[8:].strip())
            elif value.startswith("ChEBI:"): chebi.append(value[6:].strip())
    return names, cas, pubchem, chebi, has_pathway

def main():
    existing=[x for x in OUT if os.path.exists(x)]
    if existing: raise FileExistsError("Refusing to run because output already exists: "+", ".join(existing))
    raw={}
    urls={"string_version":"https://string-db.org/api/json/version"}
    raw["string_version"]=get(urls["string_version"])
    print(raw["string_version"])
    with open("kegg_compounds_v1.csv", encoding="utf-8-sig", newline="") as f: compound_rows=list(csv.DictReader(f))
    exact=[]
    for r in compound_rows:
        q=r.get("query_text","").strip().lower(); candidates=[x.strip().lower() for x in r.get("candidate_hit","").split(";") if x.strip()]
        exact.append({**r,"exact_name_match":"yes" if q in candidates else "no"})
    entries={}
    for cid in COMPOUNDS:
        urls[cid]="https://rest.kegg.jp/get/"+cid; entries[cid]=get(urls[cid])
    gene_entries={}
    for sym,eid in GENES:
        urls[sym]="https://rest.kegg.jp/get/hsa:"+eid; gene_entries[sym]=get(urls[sym])
    with open("string_version_v1.json","w",encoding="utf-8") as f: f.write(raw["string_version"])
    with open("kegg_compounds_exact_v1.csv","w",encoding="utf-8-sig",newline="") as f:
        fields=list(exact[0]) if exact else ["exact_name_match"]; w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(exact)
    ids=[]
    for cid,text in entries.items():
        n,ca,pu,ch,has=parse_entry(text); ids.append({"compound_id":cid,"names":"; ".join(n),"cas":"; ".join(ca),"pubchem":"; ".join(pu),"chebi":"; ".join(ch),"has_pathway_field":"yes" if has else "no"})
        with open("kegg_entry_"+cid+"_v1.txt","w",encoding="utf-8") as f: f.write(text)
    with open("kegg_compound_ids_v1.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["compound_id","names","cas","pubchem","chebi","has_pathway_field"]); w.writeheader(); w.writerows(ids)
    pathways=[]
    for sym,eid in GENES:
        text=gene_entries[sym]
        with open("kegg_gene_entry_"+sym+"_v1.txt","w",encoding="utf-8") as f: f.write(text)
        for line in text.splitlines():
            if line.startswith("PATHWAY") or line.startswith(" "):
                val=line[12:].strip()
                if val.startswith("hsa"): pathways.append({"symbol":sym,"entrez":eid,"pathway_id":val.split()[0],"pathway_name":" ".join(val.split()[1:])})
    with open("kegg_gene_entry_pathways_v1.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["symbol","entrez","pathway_id","pathway_name"]); w.writeheader(); w.writerows(pathways)
    known=[("decamethrin","52820-00-5"),("deltamethrin","52918-63-5"),("permethrin","52645-53-1"),("prallethrin","23031-36-9"),("piperonyl butoxide","51-03-6"),("bifenthrin","82657-04-3")]
    log=["# KEGG/STRING metadata check", "", "Access date: "+date.today().isoformat(), "", "## URLs used"]+[f"- {k}: {v}" for k,v in urls.items()]+["", "## STRING version raw response", raw["string_version"], "", "## Row counts", f"kegg_compounds_v1.csv input: {len(compound_rows)}", f"kegg_compounds_exact_v1.csv: {len(exact)}", f"kegg_compound_ids_v1.csv: {len(ids)}", f"kegg_gene_entry_pathways_v1.csv: {len(pathways)}", "", "## CAS comparison"]
    casmap={x["compound_id"]:x["cas"] for x in ids}
    for name,knowncas in known:
        found="; ".join(sorted({c for c in casmap.values() if c}))
        status="same" if knowncas in found.split("; ") else "missing"
        log.append(f"{name}: known={knowncas}; KEGG CAS={found or 'missing'}; status={status}")
    log += ["", "No interpretation is made about whether CAS numbers represent the same substance."]
    with open("meta_check_log_v1.md","w",encoding="utf-8") as f: f.write("\n".join(log)+"\n")
    with open("meta_check_errors_v1.log","w",encoding="utf-8") as f: f.write("")
    print("Rows:", len(exact), len(ids), len(pathways))

if __name__=="__main__":
    try: main()
    except Exception:
        err=traceback.format_exc()
        with open("meta_check_errors_v1.log","w",encoding="utf-8") as f: f.write(err)
        print(err, end="")
        raise
