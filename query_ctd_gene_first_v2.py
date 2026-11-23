import csv
import gzip
import hashlib
import glob
import os
from collections import Counter
from datetime import date

import openpyxl

CTD_FILE = "CTD_chem_gene_ixns.csv.gz"
GENE_FILE = "gene_ids_v3.csv"
OUT = "ctd_gene_chemical_v2.csv"
SUMMARY = "ctd_summary_v2.md"
ERROR_LOG = "ctd_query_errors_v2.log"
TODAY = date.today().isoformat()
TARGET_CHEMICALS = {
    "prallethrin": "23031-36-9",
    "permethrin": "52645-53-1",
    "piperonyl butoxide": "51-03-6",
    "deltamethrin": "52918-63-5",
    "decamethrin": "52820-00-5",
    "bifenthrin": "82657-04-3",
}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def load_targets():
    targets = []
    with open(GENE_FILE, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row.get("gene_type", "") == "protein-coding" and row.get("entrez_geneid", "").strip():
                targets.append((row.get("symbol", ""), row["entrez_geneid"].strip()))
    return targets


def load_incb():
    rows = []
    for path in glob.glob("*.xlsx"):
        if "INCB" not in path.upper():
            continue
        try:
            wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
            for ws in wb.worksheets:
                iterator = ws.iter_rows(values_only=True)
                header = next(iterator, None)
                if not header:
                    continue
                positions = {str(v).strip(): i for i, v in enumerate(header) if v is not None}
                cas_pos = next((i for k, i in positions.items() if k.startswith("CAS Number (INCB")), None)
                ids_pos = next((i for k, i in positions.items() if "IDS" in k), None)
                schedule_pos = next((i for k, i in positions.items() if k in {"분류", "Schedule"}), None)
                if cas_pos is None:
                    continue
                for row in iterator:
                    cas = str(row[cas_pos]).strip() if cas_pos < len(row) and row[cas_pos] is not None else ""
                    if cas:
                        rows.append({"cas": cas, "ids_code": str(row[ids_pos]).strip() if ids_pos is not None and row[ids_pos] is not None else "확인 못 함", "schedule": str(row[schedule_pos]).strip() if schedule_pos is not None and row[schedule_pos] is not None else "확인 못 함"})
        except Exception:
            continue
    return {r["cas"]: r for r in rows}


def main():
    errors = []
    targets = load_targets()
    if len(targets) != 8:
        errors.append(f"Expected 8 protein-coding targets with non-empty Entrez IDs; found {len(targets)}")
    target_by_id = {geneid: symbol for symbol, geneid in targets}
    records = []
    header = ["ChemicalName", "ChemicalID", "CasRN", "GeneSymbol", "GeneID", "GeneForms", "Organism", "OrganismID", "Interaction", "InteractionActions", "PubMedIDs"]
    try:
        with gzip.open(CTD_FILE, "rt", encoding="utf-8-sig", newline="") as f:
            for row in csv.reader(f):
                if not row or row[0].startswith("#"):
                    continue
                if len(row) >= 11 and row[4] in target_by_id:
                    records.append(dict(zip(header, row)))
    except Exception as exc:
        errors.append(f"CTD read error: {repr(exc)}")

    fields = ["query_symbol", "query_geneid", "ctd_gene_symbol", "chemical_name", "chemical_id", "cas_rn", "interaction_text", "interaction_actions", "organism", "pmids", "source_url", "access_date"]
    normalized = []
    for r in records:
        normalized.append({"query_symbol": target_by_id[r["GeneID"]], "query_geneid": r["GeneID"], "ctd_gene_symbol": r["GeneSymbol"], "chemical_name": r["ChemicalName"], "chemical_id": r["ChemicalID"], "cas_rn": r["CasRN"], "interaction_text": r["Interaction"], "interaction_actions": r["InteractionActions"], "organism": r["Organism"], "pmids": r["PubMedIDs"], "source_url": "https://ctdbase.org/reports/CTD_chem_gene_ixns.csv.gz", "access_date": TODAY})
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(normalized)

    mismatch = [r for r in normalized if r["ctd_gene_symbol"] != r["query_symbol"]]
    for r in mismatch:
        errors.append("CTD GeneSymbol mismatch: " + repr(r))

    py_hits = []
    flag_details = {}
    for name, cas in TARGET_CHEMICALS.items():
        name_rows = [r for r in normalized if r["chemical_name"].strip().lower() == name]
        cas_rows = [r for r in normalized if r["cas_rn"].strip() == cas]
        hits = {id(r): r for r in name_rows + cas_rows}.values()
        hits = list(hits)
        py_hits.extend(hits)
        flag_details[name] = {"name": name_rows, "cas": cas_rows, "hits": hits}
    py_hits = list({(r["query_geneid"], r["chemical_name"], r["pmids"], r["organism"], r["interaction_text"]): r for r in py_hits}.values())
    with open("ctd_pyrethroid_hits.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(py_hits)

    incb = load_incb(); incb_hits = []
    for r in normalized:
        if r["cas_rn"].strip() in incb:
            x = dict(r); x["IDS_code"] = incb[r["cas_rn"].strip()]["ids_code"]; x["Schedule"] = incb[r["cas_rn"].strip()]["schedule"]; incb_hits.append(x)
    with open("ctd_incb_hits.csv", "w", encoding="utf-8-sig", newline="") as f:
        out_fields = fields + ["IDS_code", "Schedule"]
        w = csv.DictWriter(f, fieldnames=out_fields); w.writeheader(); w.writerows(incb_hits)
    with open(ERROR_LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(errors) + ("\n" if errors else "No query or CTD GeneSymbol mismatch errors recorded.\n"))

    counts_gene = Counter(r["query_symbol"] for r in normalized)
    counts_org = Counter(r["organism"] or "unspecified" for r in normalized)
    with open(SUMMARY, "w", encoding="utf-8") as out:
        out.write(f"# CTD gene-first query v2\n\nAccess date: {TODAY}\n\n")
        out.write(f"Official CTD file: https://ctdbase.org/reports/CTD_chem_gene_ixns.csv.gz\n\nCTD file SHA-256: `{sha256(CTD_FILE)}`\n\n")
        out.write("## Target genes\n\n")
        for symbol, geneid in targets: out.write(f"- {symbol} ({geneid})\n")
        out.write("\n## Total records per gene\n\n| gene | records |\n|---|---:|\n")
        for symbol, _ in targets: out.write(f"| {symbol} | {counts_gene.get(symbol, 0)} |\n")
        out.write("\n## Records per organism\n\n| organism | records |\n|---|---:|\n")
        for org, n in counts_org.most_common(): out.write(f"| {org} | {n} |\n")
        out.write("\n## CTD GeneSymbol consistency\n\n")
        out.write(f"Mismatch rows: {len(mismatch)}\n\n")
        if mismatch:
            for r in mismatch: out.write(f"- {r['query_symbol']} / {r['query_geneid']} / CTD symbol {r['ctd_gene_symbol']} / chemical {r['chemical_name']} / organism {r['organism'] or 'unspecified'}\n")
        else: out.write("No mismatches observed.\n")
        out.write("\n## Target chemical flags\n\n")
        for name, cas in TARGET_CHEMICALS.items():
            d = flag_details[name]
            out.write(f"### {name} (CAS {cas})\n\n")
            out.write("| match type | total records | per gene | per organism | flag |\n|---|---:|---|---|---|\n")
            for typ, rows in [("name", d["name"]), ("CAS", d["cas"]), ("name or CAS", d["hits"])]:
                gc = "; ".join(f"{g}: {sum(x['query_symbol']==g for x in rows)}" for g, _ in targets)
                oc = "; ".join(f"{o}: {n}" for o, n in Counter(x["organism"] or "unspecified" for x in rows).items()) or "none"
                flag = "match" if rows else "0 records in this query"
                if typ == "name" and rows and not d["cas"]: flag = "identity review needed"
                out.write(f"| {typ} | {len(rows)} | {gc} | {oc} | {flag} |\n")
            out.write("\n")
        out.write("## Extra outputs\n\n")
        out.write(f"- `ctd_pyrethroid_hits.csv`: {len(py_hits)} rows\n- `ctd_incb_hits.csv`: {len(incb_hits)} rows\n")
        out.write("\nEmpty organism values are shown as `unspecified` in this summary only; CSV values preserve the original CTD value.\n")
    print("Total records per gene:", dict(counts_gene))
    print("ctd_pyrethroid_hits.csv rows:", len(py_hits))
    print("ctd_incb_hits.csv rows:", len(incb_hits))

if __name__ == "__main__": main()
