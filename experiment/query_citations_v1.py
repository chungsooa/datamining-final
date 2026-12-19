"""Full bibliographic records for every PMID the report cites.

The report's reference list has to carry authors, year and journal, not a
bare PMID, and the first draft's last two references had only the number.
Rather than type them, they are fetched once from Europe PMC and written to
a csv the report facts read.

The PMID list is read from the files that cite them, so a PMID added to the
analysis later turns up here without this script being edited.

Output (../data): citations_v1.csv
Log (cwd): citations_log_v1.md
"""

import csv
import json
import os
import re
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
SKILL = os.path.join(HERE, "..", "skill")
OUT = os.path.join(DATA, "citations_v1.csv")
LOG = os.path.join(HERE, "citations_log_v1.md")

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

# files that may cite a PMID; the union of what they cite is what is fetched
SOURCES = [
    os.path.join(DATA, "substrate_literature_v1.csv"),
    os.path.join(DATA, "docking_inputs_v1.csv"),
    os.path.join(SKILL, "evidence-report", "SKILL.md"),
]

FIELDS = ["pmid", "authors", "title", "journal", "year", "volume", "pages",
          "doi"]


# A PMID is only taken where it is labelled as one: a csv column whose name
# ends in "pmid", or the word PMID in prose. Scanning for any seven or eight
# digit number pulled in PubChem CIDs and DOI fragments, and they resolved to
# real but unrelated articles (attempt_log.md row 45).
LABELLED = re.compile(r"PMID[:\s]*(\d{7,8})", re.IGNORECASE)


def pmids():
    found = set()
    for path in SOURCES:
        if not os.path.exists(path):
            continue
        if path.endswith(".csv"):
            with open(path, encoding="utf-8-sig", newline="") as f:
                for row in csv.DictReader(f):
                    for col, val in row.items():
                        if col and col.strip().lower().endswith("pmid"):
                            for v in re.findall(r"\d{7,8}", str(val or "")):
                                found.add(v)
                        else:
                            found |= set(LABELLED.findall(str(val or "")))
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            found |= set(LABELLED.findall(f.read()))
    return sorted(found)


def fetch(pmid):
    q = urllib.parse.urlencode({"query": f"EXT_ID:{pmid} AND SRC:MED",
                                "format": "json", "resultType": "core"})
    with urllib.request.urlopen(f"{BASE}?{q}", timeout=30) as r:
        res = json.load(r)["resultList"]["result"]
    if not res:
        return None
    a = res[0]
    ji = a.get("journalInfo") or {}
    return {
        "pmid": pmid,
        "authors": a.get("authorString") or "",
        "title": a.get("title") or "",
        "journal": (ji.get("journal") or {}).get("title") or "",
        "year": str(a.get("pubYear") or ""),
        "volume": ji.get("volume") or "",
        "pages": a.get("pageInfo") or "",
        "doi": a.get("doi") or "",
    }


def main():
    if os.path.exists(OUT) and "--overwrite" not in sys.argv:
        print(f"STOP: {os.path.relpath(OUT, HERE)} already exists; "
              f"refusing to overwrite.")
        return 1
    want = pmids()
    rows, missing = [], []
    for p in want:
        try:
            r = fetch(p)
        except Exception as e:                       # noqa: BLE001
            missing.append((p, f"request failed: {e}"))
            continue
        if r is None or not r["authors"]:
            missing.append((p, "not a PMID Europe PMC knows"))
            continue
        rows.append(r)

    print("validation")
    print(f"  candidate numbers found  {len(want)}")
    print(f"  resolved to an article   {len(rows)}")
    print(f"  not resolved             {len(missing)}")
    for p, why in missing:
        print(f"    {p}: {why}")
    if not rows:
        print("FAIL: nothing resolved; not writing")
        return 1

    rows.sort(key=lambda r: (r["year"], r["authors"]))
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {os.path.relpath(OUT, HERE)} ({len(rows)} rows)")

    with open(LOG, "w", encoding="utf-8") as f:
        f.write("# Citation lookup log v1\n\n")
        f.write("Source: Europe PMC REST `search`, "
                "`EXT_ID:<pmid> AND SRC:MED`, resultType core. "
                "Retrieved 2026-12-19.\n\n")
        f.write("## Self-check\n\n")
        f.write("| check | value | pass |\n|---|---|---|\n")
        f.write(f"| candidate numbers scanned out of the citing files | "
                f"{len(want)} | - |\n")
        f.write(f"| resolved to an article | {len(rows)} | "
                f"{'yes' if rows else 'no'} |\n")
        f.write(f"| rows with a non-empty author string | "
                f"{sum(1 for r in rows if r['authors'])} | "
                f"{'yes' if all(r['authors'] for r in rows) else 'no'} |\n")
        f.write(f"| rows with a journal and a year | "
                f"{sum(1 for r in rows if r['journal'] and r['year'])} | "
                f"{'yes' if all(r['journal'] and r['year'] for r in rows) else 'no'} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write("- The numbers were scraped out of the files that cite them, "
                "so a seven or eight digit number that is not a PMID is "
                "offered to Europe PMC and dropped when it is not known. "
                "The dropped list is above.\n")
        f.write("- A citation here is the record Europe PMC holds, not a "
                "reading of the article. Which articles were read, and what "
                "they were read for, is in "
                "`data/substrate_literature_v1.csv`.\n")
        if missing:
            f.write("\n## Not resolved\n\n")
            for p, why in missing:
                f.write(f"- {p}: {why}\n")
    print(f"wrote {os.path.relpath(LOG, HERE)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
