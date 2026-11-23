import csv
import gzip
import glob
import hashlib
import os
from collections import Counter, defaultdict
from datetime import date

import openpyxl

CTD_FILE = "CTD_chem_gene_ixns.csv.gz"
UNION_FILE = "union_gene_ids_v1.csv"
OUT_GENE = "ctd_gene_chemical_v4.csv"
OUT_PY = "ctd_pyrethroid_hits_v4.csv"
OUT_INCB = "ctd_incb_hits_v4.csv"
OUT_CHEM = "ctd_chemical_first_v4.csv"
OUT_SUMMARY = "ctd_summary_v4.md"
OUT_ERRORS = "ctd_query_errors_v4.log"
TODAY = date.today().isoformat()
TARGETS = {
    "prallethrin": "23031-36-9",
    "permethrin": "52645-53-1",
    "piperonyl butoxide": "51-03-6",
    "deltamethrin": "52918-63-5",
    "decamethrin": "52820-00-5",
    "bifenthrin": "82657-04-3",
}
Y_LINKED = {"KDM5D", "DDX3Y", "ZFY", "PRKY", "USP9Y", "RPS4Y1", "TXLNGY", "UTY", "EIF1AY"}
CTD_HEADER = ["ChemicalName", "ChemicalID", "CasRN", "GeneSymbol", "GeneID", "GeneForms", "Organism", "OrganismID", "Interaction", "InteractionActions", "PubMedIDs"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def norm(x):
    return str(x or "").strip().lower()


def load_union():
    with open(UNION_FILE, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    union = {r["ensembl_id"]: r for r in rows}
    targets = {r["entrez_geneid"].strip(): r for r in rows if r.get("gene_type") == "protein-coding" and r.get("entrez_geneid", "").strip()}
    return rows, union, targets


def load_incb():
    result = defaultdict(list)
    for path in glob.glob("*.xlsx"):
        if "INCB" not in path.upper():
            continue
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
        for ws in wb.worksheets:
            rows = ws.iter_rows(values_only=True)
            header = next(rows, None)
            if not header:
                continue
            positions = {str(v).strip(): i for i, v in enumerate(header) if v is not None}
            cas_i = next((i for k, i in positions.items() if k.startswith("CAS Number (INCB")), None)
            ids_i = next((i for k, i in positions.items() if "IDS" in k), None)
            sched_i = next((i for k, i in positions.items() if k in {"스케줄", "Schedule", "분류"}), None)
            if cas_i is None:
                continue
            for row in rows:
                cas = str(row[cas_i]).strip() if cas_i < len(row) and row[cas_i] is not None else ""
                if cas:
                    result[cas].append({"IDS_code": str(row[ids_i]).strip() if ids_i is not None and row[ids_i] is not None else "확인 못 함", "Schedule": str(row[sched_i]).strip() if sched_i is not None and row[sched_i] is not None else "확인 못 함", "list_name": ws.title})
    return result


def chemical_match(row):
    matches = []
    for name, cas in TARGETS.items():
        if norm(row["ChemicalName"]) == name or str(row["CasRN"]).strip() == cas:
            matches.append(name)
    return matches


def main():
    output_paths = [OUT_GENE, OUT_PY, OUT_INCB, OUT_CHEM, OUT_SUMMARY, OUT_ERRORS]
    existing = [p for p in output_paths if os.path.exists(p)]
    if existing:
        raise FileExistsError("Refusing to overwrite existing output(s): " + ", ".join(existing))
    union_rows, union_by_ensembl, gene_targets = load_union()
    errors = []
    records = []
    with gzip.open(CTD_FILE, "rt", encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f):
            if row and not row[0].startswith("#") and len(row) >= 11:
                item = dict(zip(CTD_HEADER, row))
                records.append(item)

    gene_records = [r for r in records if r["GeneID"] in gene_targets]
    gene_fields = ["query_symbol", "query_geneid", "ctd_gene_symbol", "chemical_name", "chemical_id", "cas_rn", "interaction_text", "interaction_actions", "organism", "pmids", "model_support", "group_direction", "platform_direction", "sex_linked_flag"]
    gene_out = []
    mismatch = []
    for r in gene_records:
        q = gene_targets[r["GeneID"]]
        row = {"query_symbol": q.get("symbol", ""), "query_geneid": r["GeneID"], "ctd_gene_symbol": r["GeneSymbol"], "chemical_name": r["ChemicalName"], "chemical_id": r["ChemicalID"], "cas_rn": r["CasRN"], "interaction_text": r["Interaction"], "interaction_actions": r["InteractionActions"], "organism": r["Organism"], "pmids": r["PubMedIDs"], "model_support": q.get("model_support", ""), "group_direction": q.get("group_direction", ""), "platform_direction": q.get("platform_direction", ""), "sex_linked_flag": "Y-linked" if q.get("symbol", "") in Y_LINKED else ""}
        gene_out.append(row)
        if row["ctd_gene_symbol"] != row["query_symbol"]:
            mismatch.append(row)
    with open(OUT_GENE, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=gene_fields); w.writeheader(); w.writerows(gene_out)
    for r in mismatch:
        errors.append("CTD GeneSymbol mismatch: " + repr(r))

    chem_hits = [r for r in records if chemical_match(r)]
    chem_fields = ["chemical_name", "cas_rn", "gene_symbol", "gene_id", "organism", "interaction_text", "interaction_actions", "pmids"]
    with open(OUT_CHEM, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=chem_fields); w.writeheader(); w.writerows([{"chemical_name": r["ChemicalName"], "cas_rn": r["CasRN"], "gene_symbol": r["GeneSymbol"], "gene_id": r["GeneID"], "organism": r["Organism"], "interaction_text": r["Interaction"], "interaction_actions": r["InteractionActions"], "pmids": r["PubMedIDs"]} for r in chem_hits])

    py_gene_hits = [r for r in gene_out if any(norm(r["chemical_name"]) == n or r["cas_rn"].strip() == c for n, c in TARGETS.items())]
    with open(OUT_PY, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=gene_fields); w.writeheader(); w.writerows(py_gene_hits)

    incb = load_incb(); incb_out = []
    for r in gene_out:
        for info in incb.get(r["cas_rn"].strip(), []):
            x = dict(r); x.update(info); incb_out.append(x)
    with open(OUT_INCB, "w", encoding="utf-8-sig", newline="") as f:
        fields = gene_fields + ["IDS_code", "Schedule", "list_name"]
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(incb_out)

    with open(OUT_ERRORS, "w", encoding="utf-8") as f:
        f.write("\n".join(errors) + ("\n" if errors else "No query or CTD GeneSymbol mismatch errors recorded.\n"))

    gene_counts = Counter(r["query_symbol"] for r in gene_out)
    org_counts = Counter(r["organism"] or "unspecified" for r in gene_out)
    with open(OUT_SUMMARY, "w", encoding="utf-8") as out:
        out.write(f"# CTD v4 gene-first and chemical-first query\n\nAccess date: {TODAY}\n\nCTD SHA-256: `{sha256(CTD_FILE)}`\n\n")
        out.write(f"Gene-first target count: {len(gene_targets)}\n\n## Records per gene\n\n| gene | records |\n|---|---:|\n")
        for gid, q in gene_targets.items(): out.write(f"| {q.get('symbol','')} | {gene_counts.get(q.get('symbol',''), 0)} |\n")
        out.write("\n## Records per organism\n\n| organism | records |\n|---|---:|\n")
        for org, n in org_counts.most_common(): out.write(f"| {org} | {n} |\n")
        out.write(f"\nCTD GeneSymbol mismatch rows: {len(mismatch)}\n\n")
        out.write("## Target chemicals: chemical-first counts\n\n| target | name records | CAS records | total unique records | distinct PMIDs |\n|---|---:|---:|---:|---:|\n")
        for name, cas in TARGETS.items():
            name_rs = [r for r in records if norm(r["ChemicalName"]) == name]
            cas_rs = [r for r in records if r["CasRN"].strip() == cas]
            all_rs = [r for r in chem_hits if name in chemical_match(r)]
            pmids = {p.strip() for r in all_rs for p in r["PubMedIDs"].split("|") if p.strip()}
            out.write(f"| {name} | {len(name_rs)} | {len(cas_rs)} | {len(all_rs)} | {len(pmids)} |\n")
        all_gene_ids = {r["gene_id"] for r in union_rows if r.get("entrez_geneid", "").strip()}
        overlap = [r for r in chem_hits if r["GeneID"] in all_gene_ids]
        overlap_unique = {}
        for r in overlap: overlap_unique[r["GeneID"]] = r
        out.write("\n## Chemical-first overlap with Entrez-resolved union genes\n\n| gene_id | gene_symbol | model_support | group_direction | platform_direction |\n|---|---|---|---|---|\n")
        for gid, r in sorted(overlap_unique.items()):
            q = next((x for x in union_rows if x.get("entrez_geneid", "").strip() == gid), {})
            out.write(f"| {gid} | {r['GeneSymbol']} | {q.get('model_support','')} | {q.get('group_direction','')} | {q.get('platform_direction','')} |\n")
        out.write(f"\nChemical-first total rows: {len(chem_hits)}\nChemical-first distinct overlapping genes: {len(overlap_unique)}\n")
        out.write("\nEmpty organism values are shown as `unspecified` in this summary only; CSV values preserve the original CTD value.\n")
    print("Records per gene:", dict(gene_counts))
    print("Rows in ctd_gene_chemical_v4.csv:", len(gene_out))
    print("Rows in ctd_pyrethroid_hits_v4.csv:", len(py_gene_hits))
    print("Rows in ctd_incb_hits_v4.csv:", len(incb_out))
    print("Rows in ctd_chemical_first_v4.csv:", len(chem_hits))
    print("Distinct genes linked to each target chemical:")
    for name in TARGETS:
        print(name, len({r["GeneID"] for r in chem_hits if name in chemical_match(r)}))
    print("Overlap gene list:", sorted({r["GeneID"] for r in chem_hits if r["GeneID"] in {x.get('entrez_geneid','').strip() for x in union_rows if x.get('entrez_geneid','').strip()}}, key=int))


if __name__ == "__main__": main()
