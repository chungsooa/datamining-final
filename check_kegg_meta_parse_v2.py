import csv
import os
import re
import traceback

FILES = ["C18510", "C14388", "C18880", "C10985", "C10980"]
EXPECTED = {
    "C18510": ("prallethrin", "23031-36-9"),
    "C14388": ("permethrin", "52645-53-1"),
    "C18880": ("piperonyl butoxide", "51-03-6"),
    "C10985": ("deltamethrin", "52918-63-5"),
    "C10980": ("bifenthrin", "82657-04-3"),
}
OUTPUTS = ["kegg_compound_ids_v2.csv", "meta_check_log_v2.md"]

def is_field(line):
    return bool(re.match(r"^[A-Z][A-Z0-9_]+\s", line))

def parse(path):
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    name_lines=[]; dblinks=[]; mode=None
    for line in lines:
        if line.startswith("NAME") and (len(line) == 4 or line[4].isspace()):
            mode="NAME"; name_lines.append(line[12:].strip()); continue
        if line.startswith("DBLINKS") and (len(line) == 7 or line[7].isspace()):
            mode="DBLINKS"; dblinks.append(line[12:].strip()); continue
        if is_field(line):
            mode=None
        elif line.startswith(" ") and mode == "NAME":
            name_lines.append(line[12:].strip())
        elif line.startswith(" ") and mode == "DBLINKS":
            dblinks.append(line[12:].strip())
    joined="\n".join(dblinks)
    cas=re.search(r"CAS:\s*([^\s;]+)", joined)
    pub=re.search(r"PubChem:\s*([^\s;]+)", joined)
    chebi=re.search(r"ChEBI:\s*([^\s;]+)", joined)
    raw="\n".join(lines)
    if cas is None and "CAS:" in raw:
        raise ValueError(f"{path}: CAS: exists in file but was not parsed")
    names=[x.rstrip(";").strip() for x in name_lines if x.strip()]
    cid=os.path.basename(path).split("_")[2]
    expected_name, expected_cas=EXPECTED[cid]
    cas_value=cas.group(1) if cas else "missing"
    return {"compound_id":cid,"kegg_names":"; ".join(names),"cas_kegg":cas_value,"pubchem_sid":pub.group(1) if pub else "","chebi":chebi.group(1) if chebi else "","cas_expected":expected_cas,"cas_match":"yes" if cas_value==expected_cas else "no"}

def main():
    existing=[x for x in OUTPUTS if os.path.exists(x)]
    if existing: raise FileExistsError("Refusing to run because output already exists: "+", ".join(existing))
    rows=[parse("kegg_entry_"+cid+"_v1.txt") for cid in FILES]
    with open("kegg_compound_ids_v2.csv","w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["compound_id","kegg_names","cas_kegg","pubchem_sid","chebi","cas_expected","cas_match"]); w.writeheader(); w.writerows(rows)
    mismatches=[r for r in rows if r["cas_match"]!="yes"]
    with open("meta_check_log_v2.md","w",encoding="utf-8") as f:
        f.write("# KEGG compound metadata parsing v2\n\n")
        f.write("입력 파일 5개를 읽었다.\n\n")
        f.write("파싱 규칙: NAME부터 다음 대문자 항목 전까지 모든 줄을 이름으로 수집하고, DBLINKS부터 다음 대문자 항목 전까지 들여쓰기 줄을 수집했다. 수집한 DBLINKS에서 CAS:, PubChem:, ChEBI: 값을 추출했다.\n\n")
        f.write("| compound_id | kegg_names | cas_kegg | cas_expected | cas_match |\n|---|---|---|---|---|\n")
        for r in rows: f.write(f"| {r['compound_id']} | {r['kegg_names']} | {r['cas_kegg']} | {r['cas_expected']} | {r['cas_match']} |\n")
        f.write("\n불일치 목록: "+("; ".join(r["compound_id"] for r in mismatches) if mismatches else "없음")+"\n")
        f.write("이전 v1 로그가 틀린 원인은 여러 줄 DBLINKS 처리 오류였다.\n")
    print("compound_id\tcas_kegg\tcas_expected\tcas_match")
    for r in rows: print(f"{r['compound_id']}\t{r['cas_kegg']}\t{r['cas_expected']}\t{r['cas_match']}")
    print("PASS" if not mismatches else "FAIL")

if __name__=="__main__":
    try: main()
    except Exception:
        traceback.print_exc()
        raise
