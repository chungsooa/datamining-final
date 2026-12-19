"""PubChem BioAssay: measured activity of the five study compounds against the
enzymes and receptors that carry this project's mechanism.

Why this matters to the argument. The combination table scores a pair on
whether both partners touch the same CYP isoform. Until now only piperonyl
butoxide had an assay record for that, and the pyrethroid side rested on a
count of indexed papers. PubChem holds the screening data that ChEMBL does not
curate, so this is the step that can replace an article count with a measured
concentration.

APIs, neither needing a key:
  PUG REST   https://pubchem.ncbi.nlm.nih.gov/rest/pug/
  E-utilities https://eutils.ncbi.nlm.nih.gov/entrez/eutils/   (symbol -> GeneID)

Gene identifiers are resolved through E-utilities rather than written in by
hand, so the join key is traceable instead of remembered.

Outputs (../data):
  pubchem_cid_map_v1.csv        compound -> CID, and how it was resolved
  pubchem_assaysummary_v1.csv   every assay record for those CIDs
  pubchem_human_targets_v1.csv  the records that name a human gene target
  pubchem_cyp_assays_v1.csv     the ADME-panel subset, joined on GeneID
  pubchem_activity_summary_v1.csv  one row per compound x target
Logs (cwd):
  pubchem_bioassay_log_v1.md
  pubchem_bioassay_errors_v1.log
"""

import csv
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
PUG = "https://pubchem.ncbi.nlm.nih.gov/rest/pug/"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
PAUSE = 0.4          # PubChem asks for no more than 5 requests a second
UA = "datamining-final-coursework/1.0 (academic use; stdlib urllib)"

COMPOUNDS = ["permethrin", "deltamethrin", "bifenthrin", "prallethrin",
             "piperonyl butoxide"]

# The route the report argues for: the sensing receptors, the enzymes they
# induce, the esterases that clear pyrethroids, and the efflux transporter.
ADME_PANEL = ["NR1I2", "NR1I3", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C9",
              "CYP2C19", "CYP2D6", "CYP1A2", "CYP2E1", "CES1", "CES2",
              "ABCB1"]

errors = []


def fetch(url, tries=4):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:          # "no record", a real answer
                return None
            if attempt == tries - 1:
                errors.append(f"{url}\tHTTP {e.code}")
                return None
            time.sleep(3 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt == tries - 1:
                errors.append(f"{url}\t{type(e).__name__}: {e}")
                return None
            time.sleep(3 * (attempt + 1))
        finally:
            time.sleep(PAUSE)
    return None


def fetch_json(url):
    raw = fetch(url)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        errors.append(f"{url}\tJSONDecodeError: {e}")
        return None


def write(name, header, rows):
    with open(os.path.join(DATA, name), "w", encoding="utf-8-sig",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def resolve_genes():
    """Gene symbol -> human Entrez GeneID, via E-utilities."""
    out, unresolved = {}, []
    for sym in ADME_PANEL:
        term = urllib.parse.quote(f"{sym}[Preferred Symbol] AND human[orgn]")
        d = fetch_json(f"{EUTILS}esearch.fcgi?db=gene&term={term}&retmode=json")
        ids = (d or {}).get("esearchresult", {}).get("idlist", [])
        if len(ids) == 1:
            out[ids[0]] = sym
        else:
            # Ambiguous or empty: record it rather than guess which id is meant.
            unresolved.append((sym, ids))
    return out, unresolved


def main():
    gene_by_id, unresolved = resolve_genes()

    # ---- compound -> CID --------------------------------------------------
    cid_rows, cids = [], {}
    for name in COMPOUNDS:
        d = fetch_json(PUG + "compound/name/"
                       + urllib.parse.quote(name) + "/cids/JSON")
        got = (d or {}).get("IdentifierList", {}).get("CID", [])
        if not got:
            cid_rows.append({"compound_name": name, "cid": "",
                             "resolved_by": "name search",
                             "candidate_count": 0,
                             "note": "no CID returned"})
            continue
        # PubChem returns the best match first; several CIDs mean stereoisomers
        # or salt forms, which is worth recording rather than hiding.
        cids[name] = got[0]
        cid_rows.append({"compound_name": name, "cid": got[0],
                         "resolved_by": "name search",
                         "candidate_count": len(got),
                         "note": ("single CID" if len(got) == 1 else
                                  "first of " + str(len(got))
                                  + " CIDs: " + ", ".join(str(c) for c in got[:8]))})
    write("pubchem_cid_map_v1.csv", list(cid_rows[0].keys()), cid_rows)

    # ---- assay summary per CID -------------------------------------------
    all_rows = []
    for name, cid in cids.items():
        d = fetch_json(f"{PUG}compound/cid/{cid}/assaysummary/JSON")
        table = (d or {}).get("Table")
        if not table:
            continue
        cols = table["Columns"]["Column"]
        for row in table["Row"]:
            rec = dict(zip(cols, row["Cell"]))
            all_rows.append({
                "compound_name": name,
                "cid": cid,
                "aid": rec.get("AID", ""),
                "sid": rec.get("SID", ""),
                "activity_outcome": rec.get("Activity Outcome", ""),
                "target_accession": rec.get("Target Accession", ""),
                "target_geneid": rec.get("Target GeneID", ""),
                "activity_value_um": rec.get("Activity Value [uM]", ""),
                "activity_name": rec.get("Activity Name", ""),
                "assay_name": rec.get("Assay Name", ""),
                "assay_type": rec.get("Assay Type", ""),
                "pubmed_id": rec.get("PubMed ID", ""),
            })
    n_all = write("pubchem_assaysummary_v1.csv",
                  list(all_rows[0].keys()) if all_rows else ["compound_name"],
                  all_rows)

    # ---- the records that name a gene target ------------------------------
    human = [r for r in all_rows if r["target_geneid"]]
    n_human = write("pubchem_human_targets_v1.csv",
                    list(all_rows[0].keys()) if all_rows else ["compound_name"],
                    human)

    # ---- the ADME panel subset -------------------------------------------
    cyp_rows = []
    for r in all_rows:
        sym = gene_by_id.get(str(r["target_geneid"]))
        if not sym:
            continue
        cyp_rows.append({
            "compound_name": r["compound_name"],
            "target_gene_symbol": sym,
            "target_geneid": r["target_geneid"],
            "activity_outcome": r["activity_outcome"],
            "activity_name": r["activity_name"],
            "activity_value": r["activity_value_um"],
            "activity_units": "uM" if r["activity_value_um"] else "",
            "assay_name": r["assay_name"],
            "assay_type": r["assay_type"],
            "aid": r["aid"],
            "pubmed_id": r["pubmed_id"],
        })
    cyp_rows.sort(key=lambda r: (r["compound_name"], r["target_gene_symbol"],
                                 r["activity_outcome"]))
    n_cyp = write("pubchem_cyp_assays_v1.csv",
                  list(cyp_rows[0].keys()) if cyp_rows else
                  ["compound_name", "target_gene_symbol", "activity_name",
                   "activity_value", "assay_name"], cyp_rows)

    # ---- one row per compound x target -----------------------------------
    grouped = defaultdict(list)
    for r in cyp_rows:
        grouped[(r["compound_name"], r["target_gene_symbol"])].append(r)
    sum_rows = []
    for (c, g), rs in sorted(grouped.items()):
        vals = []
        for r in rs:
            try:
                vals.append(float(r["activity_value"]))
            except (TypeError, ValueError):
                pass
        active = [r for r in rs if r["activity_outcome"] == "Active"]
        sum_rows.append({
            "compound_name": c,
            "target_gene_symbol": g,
            "records": len(rs),
            "active_records": len(active),
            "inactive_records": sum(1 for r in rs
                                    if r["activity_outcome"] == "Inactive"),
            "records_with_a_value": len(vals),
            "min_activity_um": min(vals) if vals else "",
            "median_activity_um": (sorted(vals)[len(vals) // 2] if vals else ""),
            "max_activity_um": max(vals) if vals else "",
            "activity_names": "; ".join(sorted({r["activity_name"]
                                                for r in rs if r["activity_name"]})),
            "example_assay": rs[0]["assay_name"][:160],
        })
    write("pubchem_activity_summary_v1.csv",
          list(sum_rows[0].keys()) if sum_rows else ["compound_name"], sum_rows)

    # ---- log --------------------------------------------------------------
    per_compound = Counter(r["compound_name"] for r in all_rows)
    panel_hits = defaultdict(set)
    for r in cyp_rows:
        panel_hits[r["compound_name"]].add(r["target_gene_symbol"])
    actives = [r for r in cyp_rows if r["activity_outcome"] == "Active"]
    no_panel = [c for c in cids if not panel_hits.get(c)]

    with open("pubchem_bioassay_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# PubChem BioAssay collection log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- endpoints: `{PUG}`, `{EUTILS}`\n")
        f.write(f"- failed requests: {len(errors)}\n\n")
        f.write("## Gene identifiers resolved through E-utilities\n\n")
        f.write("| Symbol | Entrez GeneID |\n|---|---|\n")
        for gid, sym in sorted(gene_by_id.items(), key=lambda x: x[1]):
            f.write(f"| {sym} | {gid} |\n")
        if unresolved:
            f.write("\n**Not resolved to exactly one id** (left out of the "
                    "panel join rather than guessed):\n\n")
            for sym, ids in unresolved:
                f.write(f"- {sym}: {ids or 'no match'}\n")
        f.write("\n## Compounds and record counts\n\n")
        f.write("| Compound | CID | Assay records | ADME-panel records | "
                "Panel targets hit |\n|---|---|---|---|---|\n")
        for c in COMPOUNDS:
            hits = sorted(panel_hits.get(c, ()))
            f.write(f"| {c} | {cids.get(c, '-')} | {per_compound.get(c, 0)} | "
                    f"{sum(1 for r in cyp_rows if r['compound_name'] == c)} | "
                    f"{', '.join(hits) or 'none'} |\n")
        f.write(f"\n## Rows written\n\n| File | Rows |\n|---|---|\n")
        f.write(f"| `pubchem_assaysummary_v1.csv` | {n_all} |\n")
        f.write(f"| `pubchem_human_targets_v1.csv` | {n_human} |\n")
        f.write(f"| `pubchem_cyp_assays_v1.csv` | {n_cyp} |\n")
        f.write(f"| `pubchem_activity_summary_v1.csv` | {len(sum_rows)} |\n")
        f.write("\n## Checks\n\n| Check | Result |\n|---|---|\n")
        f.write(f"| every compound resolved to a CID | "
                f"{'PASS' if len(cids) == len(COMPOUNDS) else 'FAIL'} |\n")
        f.write(f"| every panel row carries a resolved gene symbol | "
                f"{'PASS' if all(r['target_gene_symbol'] for r in cyp_rows) else 'FAIL'} |\n")
        f.write(f"| no request failed | {'PASS' if not errors else 'FAIL'} |\n")
        f.write(f"| compounds with no ADME-panel record | "
                f"{', '.join(no_panel) if no_panel else 'none'} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write(f"- {len(cyp_rows)} panel records were found and {len(actives)} "
                f"of them are scored Active. An `Inactive` record is a result, "
                f"not a missing one: it says the compound was tested against "
                f"that target and did not act at the concentrations used. Report "
                f"both counts; quoting only the actives would overstate the "
                f"link.\n")
        f.write("- `Activity Value [uM]` collapses several kinds of measurement "
                "(IC50, EC50, AC50, Potency) into one column. The "
                "`activity_name` column says which, and values of different "
                "kinds must not be averaged or plotted on one scale.\n")
        f.write("- A PubChem assay record is a screening result deposited by a "
                "laboratory, not a curated conclusion. Several records for one "
                "compound and target can disagree. Report the spread in "
                "`pubchem_activity_summary_v1.csv`, not a single number.\n")
        f.write("- Where a name search returned more than one CID, the first was "
                "used. `pubchem_cid_map_v1.csv` records how many there were, "
                "because stereoisomers of a pyrethroid differ in potency.\n")
        f.write("- Many assays are run in a cell line or with recombinant "
                "enzyme. That is not the same as a measurement in a person, and "
                "the report must not read a screening concentration as an "
                "exposure level.\n")

    if errors:
        with open("pubchem_bioassay_errors_v1.log", "w", encoding="utf-8") as f:
            f.write("\n".join(errors) + "\n")

    print(f"cids={len(cids)} assay_records={n_all} human_target={n_human} "
          f"panel={n_cyp} active={len(actives)} errors={len(errors)}")
    for c in COMPOUNDS:
        print(f"  {c}: {sorted(panel_hits.get(c, ())) or 'no panel record'}")


if __name__ == "__main__":
    main()
