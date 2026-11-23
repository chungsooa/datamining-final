import csv
import json
import os
import time
import traceback
from datetime import date
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

INPUT = "union_gene_ids_v1.csv"
OUTPUTS = [
    "string_ids_v1.csv", "string_network_full_v1.tsv", "string_network_physical_v1.tsv",
    "string_seed_NR4A2_v1.tsv", "string_seed_SCN3B_v1.tsv", "string_seed_NR1I2_v1.tsv",
    "string_seed_FOSB_v1.tsv", "kegg_gene_pathways_v1.csv", "kegg_compounds_v1.csv",
    "query_log_v1.md", "string_kegg_errors_v1.log"
]
UA = "Mozilla/5.0 (compatible; STRING-KEGG-course-query/1.0)"
last_request = 0.0
errors = []

def request_text(url):
    global last_request
    wait = 1.0 - (time.monotonic() - last_request)
    if wait > 0:
        time.sleep(wait)
    try:
        req = Request(url, headers={"User-Agent": UA, "Accept": "text/plain"})
        with urlopen(req, timeout=60) as response:
            data = response.read().decode("utf-8", errors="replace")
            last_request = time.monotonic()
            return data
    except Exception as exc:
        last_request = time.monotonic()
        msg = f"{type(exc).__name__}: {exc}"
        errors.append(f"{url}\t{msg}")
        raise RuntimeError(f"HTTP request failed: {url}\n{msg}") from exc

def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)

def tsv_rows(text):
    lines = text.splitlines()
    if not lines:
        return [], []
    header = lines[0].split("\t")
    return header, [dict(zip(header, line.split("\t"))) for line in lines[1:] if line.strip()]

def main():
    existing = [p for p in OUTPUTS if os.path.exists(p)]
    if existing:
        raise FileExistsError("Refusing to run because output already exists: " + ", ".join(existing))
    with open(INPUT, encoding="utf-8-sig", newline="") as f:
        genes = list(csv.DictReader(f))
    selected = [r for r in genes if r.get("gene_type", "") == "protein-coding" and r.get("entrez_geneid", "").strip()]
    if len(selected) != 24:
        raise ValueError(f"Expected 24 protein-coding genes with Entrez IDs; found {len(selected)}")
    symbols = [r["symbol"].strip() for r in selected]
    access_date = date.today().isoformat()
    string_urls = []
    ids = []
    for symbol in symbols:
        url = "https://string-db.org/api/tsv/get_string_ids?identifiers=" + quote(symbol) + "&species=9606&limit=1&echo_query=1"
        string_urls.append(url)
        header, rows = tsv_rows(request_text(url))
        if rows:
            row = rows[0]
            ids.append({"query_symbol": symbol, "string_id": row.get("stringId", ""), "preferred_name": row.get("preferredName", ""), "query_match": row.get("queryItem", ""), "preferred_name_differs": "yes" if row.get("preferredName", "") != symbol else "no"})
        else:
            ids.append({"query_symbol": symbol, "string_id": "", "preferred_name": "", "query_match": "", "preferred_name_differs": "not returned"})
    with open("string_ids_v1.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["query_symbol", "string_id", "preferred_name", "query_match", "preferred_name_differs"])
        w.writeheader(); w.writerows(ids)
    joined = "%0d".join(symbols)
    network_urls = []
    for name, params in [("string_network_full_v1.tsv", "required_score=700&add_nodes=0"), ("string_network_physical_v1.tsv", "required_score=400&network_type=physical")]:
        url = "https://string-db.org/api/tsv/network?identifiers=" + joined + "&species=9606&" + params
        network_urls.append(url); write_text(name, request_text(url))
    seed_urls = []
    for seed in ["NR4A2", "SCN3B", "NR1I2", "FOSB"]:
        url = "https://string-db.org/api/tsv/network?identifiers=" + quote(seed) + "&species=9606&required_score=700&add_nodes=10"
        seed_urls.append(url); write_text("string_seed_" + seed + "_v1.tsv", request_text(url))
    pathway_names = {}
    pathway_text = request_text("https://rest.kegg.jp/list/pathway/hsa")
    for line in pathway_text.splitlines():
        parts = line.split("\t", 1)
        if len(parts) == 2: pathway_names[parts[0].replace("path:", "")] = parts[1]
    gene_pathways = []
    for r in selected:
        eid = r["entrez_geneid"].strip(); text = request_text("https://rest.kegg.jp/link/pathway/hsa:" + quote(eid))
        links = [x.split("\t", 1)[1].replace("path:", "") for x in text.splitlines() if "\t" in x]
        if not links: links = [""]
        for pid in links: gene_pathways.append({"symbol": r["symbol"], "entrez": eid, "pathway_id": pid, "pathway_name": pathway_names.get(pid, "")})
    with open("kegg_gene_pathways_v1.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["symbol", "entrez", "pathway_id", "pathway_name"]); w.writeheader(); w.writerows(gene_pathways)
    compounds = []
    for query in ["prallethrin", "permethrin", "piperonyl butoxide", "decamethrin", "deltamethrin", "bifenthrin"]:
        find_url = "https://rest.kegg.jp/find/compound/" + quote(query)
        find_text = request_text(find_url)
        hits = []
        for line in find_text.splitlines():
            parts = line.split("\t", 1)
            if len(parts) == 2: hits.append((parts[0].replace("cpd:", ""), parts[1]))
        if not hits:
            compounds.append({"query_text": query, "candidate_compound_id": "", "candidate_hit": "", "pathway_id": "", "pathway_name": ""})
        for cid, hit in hits:
            link_text = request_text("https://rest.kegg.jp/link/pathway/" + quote(cid))
            links = [x.split("\t", 1)[1].replace("path:", "") for x in link_text.splitlines() if "\t" in x] or [""]
            for pid in links: compounds.append({"query_text": query, "candidate_compound_id": cid, "candidate_hit": hit, "pathway_id": pid, "pathway_name": pathway_names.get(pid, "")})
    with open("kegg_compounds_v1.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["query_text", "candidate_compound_id", "candidate_hit", "pathway_id", "pathway_name"]); w.writeheader(); w.writerows(compounds)
    lines = ["# STRING and KEGG query log", "", f"Access date: {access_date}", "", "Requests used one request per second with a generic User-Agent.", "", "## STRING", "Species: 9606", "Network settings: full required_score=700 add_nodes=0; physical required_score=400 network_type=physical; seeds required_score=700 add_nodes=10", "", "## URLs", *string_urls, *network_urls, *seed_urls, "https://rest.kegg.jp/list/pathway/hsa", "https://rest.kegg.jp/link/pathway/hsa:<entrez_id>", "https://rest.kegg.jp/find/compound/<query>", "https://rest.kegg.jp/link/pathway/<compound_id>", "", "## Output row counts", f"string_ids_v1.csv: {len(ids)}", f"kegg_gene_pathways_v1.csv: {len(gene_pathways)}", f"kegg_compounds_v1.csv: {len(compounds)}", "string_network_full_v1.tsv: written", "string_network_physical_v1.tsv: written", "string_seed_*_v1.tsv: 4 files", "", "## HTTP errors", "none"]
    write_text("query_log_v1.md", "\n".join(lines) + "\n")
    write_text("string_kegg_errors_v1.log", "\n".join(errors) + ("\n" if errors else ""))
    print("STRING IDs:", len(ids)); print("KEGG gene pathway rows:", len(gene_pathways)); print("KEGG compound rows:", len(compounds)); print("HTTP errors: none")

if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        if errors:
            write_text("string_kegg_errors_v1.log", "\n".join(errors) + "\n")
        raise
