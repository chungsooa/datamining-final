import csv
import gzip
import hashlib
import glob
import os
import re
from collections import Counter
from datetime import date

import openpyxl

CTD_FILE = "CTD_chem_gene_ixns.csv.gz"
OUTPUT = "ctd_gene_chemical.csv"
ERROR_LOG = "ctd_query_errors.log"
TODAY = date.today().isoformat()
TARGETS = {
    "UTS2": "10911", "G0S2": "50486", "FOSB": "2354", "ID1": "3397",
    "KCNJ1": "3758", "NR4A2": "4929", "FOSL1": "8061", "EGR3": "1961",
}
FLAG_NAMES = ["prallethrin", "permethrin", "piperonyl butoxide", "deltamethrin", "decamethrin"]

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def workbook_chemicals():
    names, cas = set(), set()
    for path in glob.glob("*.xlsx"):
        try:
            book = openpyxl.load_workbook(path, read_only=True, data_only=True)
            for sheet in book.worksheets:
                for row in sheet.iter_rows(values_only=True):
                    for value in row:
                        if not isinstance(value, str):
                            continue
                        val = value.strip()
                        if re.fullmatch(r"\d{2,7}-\d{2}-\d", val):
                            cas.add(val)
                        if any(term in val.lower() for term in ["bifenthrin", "etofenprox", "permethrin", "piperonyl", "prallethrin", "deltamethrin", "decamethrin"]):
                            names.add(val)
        except Exception:
            continue
    return names, cas

def main():
    errors = []
    if not os.path.exists(CTD_FILE):
        errors.append(f"missing CTD download: {CTD_FILE}")
        open(ERROR_LOG, "w", encoding="utf-8").write("\n".join(errors) + "\n")
        raise SystemExit(errors[0])

    target_ids = set(TARGETS.values())
    records = []
    with gzip.open(CTD_FILE, "rt", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        header = ["ChemicalName", "ChemicalID", "CasRN", "GeneSymbol", "GeneID", "GeneForms", "Organism", "OrganismID", "Interaction", "InteractionActions", "PubMedIDs"]
        for row in reader:
            if not row:
                continue
            if row[0].startswith("#"):
                continue
            if len(row) < len(header):
                row += [""] * (len(header) - len(row))
            # CTD 다운로드의 문서화된 열 순서: ChemicalName, ChemicalID, CasRN,
            # GeneSymbol, GeneID, GeneForms, Organism, OrganismID, Interaction,
            # InteractionActions, PubMedIDs.
            if len(row) >= 11 and row[4] in target_ids:
                records.append(dict(zip(header, row)))

    # CTD 표준 열명을 사용하고, 원문 값은 변형하지 않습니다.
    output_fields = ["query_symbol", "query_geneid", "chemical_name", "chemical_id", "cas_rn", "interaction_text", "interaction_actions", "organism", "pmids", "source_url", "access_date"]
    output_records = []
    for item in records:
        geneid = item.get("GeneID", "")
        symbol = next((s for s, gid in TARGETS.items() if gid == geneid), "확인 못 함")
        output_records.append({
            "query_symbol": symbol, "query_geneid": geneid,
            "chemical_name": item.get("ChemicalName", ""), "chemical_id": item.get("ChemicalID", ""), "cas_rn": item.get("CasRN", ""),
            "interaction_text": item.get("Interaction", ""), "interaction_actions": item.get("InteractionActions", ""),
            "organism": item.get("Organism", ""), "pmids": item.get("PubMedIDs", ""),
            "source_url": "https://ctdbase.org/reports/CTD_chem_gene_ixns.csv.gz", "access_date": TODAY,
        })
    with open(OUTPUT, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=output_fields)
        writer.writeheader()
        writer.writerows(output_records)
    open(ERROR_LOG, "w", encoding="utf-8").write("No query errors recorded.\n" if not errors else "\n".join(errors) + "\n")

    names, cas = workbook_chemicals()
    record_names = [(r.get("chemical_name", ""), r.get("cas_rn", "")) for r in output_records]
    counts_gene = Counter(r.get("query_symbol", "") for r in output_records)
    counts_org = Counter(r.get("organism", "") for r in output_records)
    with open("ctd_summary.md", "w", encoding="utf-8") as out:
        out.write(f"# CTD gene-first chemical-gene query\n\nAccess date: {TODAY}\n\n")
        out.write("## Method\n\n")
        out.write("- Official CTD bulk download: `https://ctdbase.org/reports/CTD_chem_gene_ixns.csv.gz`\n")
        out.write(f"- Local file SHA-256: `{sha256(CTD_FILE)}`\n")
        out.write("- Method: downloaded official CTD chemical-gene interaction file; skipped CTD comment/header lines; filtered exact `GeneID` values. No non-official scraping used.\n\n")
        out.write("## Records per query gene\n\n| gene | GeneID | records |\n|---|---:|---:|\n")
        for symbol, gid in TARGETS.items():
            out.write(f"| {symbol} | {gid} | {counts_gene.get(symbol, 0)} |\n")
        out.write("\n## Records per organism\n\n| organism | records |\n|---|---:|\n")
        for org, n in counts_org.most_common():
            out.write(f"| {org} | {n} |\n")
        out.write("\n## Chemical flags\n\nFlag only; not a conclusion. Name-only matches require identity review.\n\n| query gene | target chemical | CTD name match | CTD CAS match | flag |\n|---|---|---|---|---|\n")
        for target in FLAG_NAMES:
            matched = [(n, c) for n, c in record_names if target in n.lower()]
            cas_match = [(n, c) for n, c in record_names if c and c in cas]
            out.write(f"| all queried genes | {target} | {'yes' if matched else 'no'} | {'yes' if cas_match else 'no'} | {'identity review needed' if matched and not cas_match else ('match' if matched or cas_match else 'not observed')} |\n")
        out.write("\nWorkbook chemical-name/CAS flags were generated from local `.xlsx` files; no workbook record was used to invent CTD interactions.\n\n")
        out.write("## Genes with zero records\n\n")
        for symbol, gid in TARGETS.items():
            if counts_gene.get(symbol, 0) == 0:
                out.write(f"- {symbol} ({gid}): **0 records in this query**\n")
        out.write("\nZero records are not interpreted as no effect.\n")
    print("CTD records:", len(records))
    print("Records per gene:", dict(counts_gene))
    print("Records per organism:", dict(counts_org))
    print("CTD file SHA-256:", sha256(CTD_FILE))

if __name__ == "__main__":
    main()
