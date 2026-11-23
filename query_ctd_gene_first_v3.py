import csv
import gzip
import glob
import os
from collections import Counter
from datetime import date

import openpyxl

import query_ctd_gene_first_v2 as base

CTD_FILE = "CTD_chem_gene_ixns.csv.gz"
OUT = "ctd_gene_chemical_v3.csv"
SUMMARY = "ctd_summary_v3.md"
ERROR_LOG = "ctd_query_errors_v3.log"
PY_OUT = "ctd_pyrethroid_hits_v3.csv"
INCB_OUT = "ctd_incb_hits_v3.csv"
TODAY = date.today().isoformat()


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
                schedule_pos = next((i for k, i in positions.items() if k in {"Schedule", "분류", "스케줄"}), None)
                if cas_pos is None:
                    continue
                for row in iterator:
                    if cas_pos >= len(row) or row[cas_pos] is None:
                        continue
                    cas = str(row[cas_pos]).strip()
                    if cas:
                        rows.append({"cas": cas, "ids_code": str(row[ids_pos]).strip() if ids_pos is not None and row[ids_pos] is not None else "확인 못 함", "schedule": str(row[schedule_pos]).strip() if schedule_pos is not None and row[schedule_pos] is not None else "확인 못 함", "list_name": ws.title})
        except Exception:
            continue
    return {r["cas"]: r for r in rows}


def main():
    targets = base.load_targets()
    target_by_id = {geneid: symbol for symbol, geneid in targets}
    records = []
    header = ["ChemicalName", "ChemicalID", "CasRN", "GeneSymbol", "GeneID", "GeneForms", "Organism", "OrganismID", "Interaction", "InteractionActions", "PubMedIDs"]
    with gzip.open(CTD_FILE, "rt", encoding="utf-8-sig", newline="") as f:
        for row in csv.reader(f):
            if row and not row[0].startswith("#") and len(row) >= 11 and row[4] in target_by_id:
                records.append(dict(zip(header, row)))
    fields = ["query_symbol", "query_geneid", "ctd_gene_symbol", "chemical_name", "chemical_id", "cas_rn", "interaction_text", "interaction_actions", "organism", "pmids", "source_url", "access_date"]
    normalized = [{"query_symbol": target_by_id[r["GeneID"]], "query_geneid": r["GeneID"], "ctd_gene_symbol": r["GeneSymbol"], "chemical_name": r["ChemicalName"], "chemical_id": r["ChemicalID"], "cas_rn": r["CasRN"], "interaction_text": r["Interaction"], "interaction_actions": r["InteractionActions"], "organism": r["Organism"], "pmids": r["PubMedIDs"], "source_url": "https://ctdbase.org/reports/CTD_chem_gene_ixns.csv.gz", "access_date": TODAY} for r in records]
    with open(OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(normalized)
    errors = ["CTD GeneSymbol mismatch: " + repr(r) for r in normalized if r["ctd_gene_symbol"] != r["query_symbol"]]
    py_hits = []
    for name, cas in base.TARGET_CHEMICALS.items():
        py_hits += [r for r in normalized if r["chemical_name"].strip().lower() == name or r["cas_rn"].strip() == cas]
    py_hits = list({(r["query_geneid"], r["chemical_name"], r["pmids"], r["organism"], r["interaction_text"]): r for r in py_hits}.values())
    with open(PY_OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(py_hits)
    incb = load_incb(); incb_hits = []
    for r in normalized:
        if r["cas_rn"].strip() in incb:
            x = dict(r); x.update({"IDS_code": incb[r["cas_rn"].strip()]["ids_code"], "Schedule": incb[r["cas_rn"].strip()]["schedule"], "list_name": incb[r["cas_rn"].strip()]["list_name"]}); incb_hits.append(x)
    with open(INCB_OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields + ["IDS_code", "Schedule", "list_name"]); w.writeheader(); w.writerows(incb_hits)
    with open(ERROR_LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(errors) + ("\n" if errors else "No query or CTD GeneSymbol mismatch errors recorded.\n"))
    counts = Counter(r["query_symbol"] for r in normalized)
    unknown_schedule = sum(r["Schedule"] == "확인 못 함" for r in incb_hits)
    with open(SUMMARY, "w", encoding="utf-8") as out:
        out.write(f"# CTD gene-first query v3\n\nAccess date: {TODAY}\n\n")
        out.write(f"CTD file SHA-256: `{base.sha256(CTD_FILE)}`\n\n")
        out.write("## Records per gene\n\n| gene | records |\n|---|---:|\n")
        for symbol, _ in targets: out.write(f"| {symbol} | {counts.get(symbol, 0)} |\n")
        out.write(f"\nCTD GeneSymbol mismatch rows: {len(errors)}\n")
        if errors:
            out.write("\n".join("- " + e for e in errors) + "\n")
        out.write(f"\n`{PY_OUT}` rows: {len(py_hits)}\n`{INCB_OUT}` rows: {len(incb_hits)}\nSchedule still `확인 못 함`: {unknown_schedule}\n")
    print("Total records per gene:", dict(counts))
    print(f"{PY_OUT} rows:", len(py_hits))
    print(f"{INCB_OUT} rows:", len(incb_hits))
    print("INCB rows with Schedule still 확인 못 함:", unknown_schedule)


if __name__ == "__main__":
    main()
