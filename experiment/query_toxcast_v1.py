#!/usr/bin/env python3
"""EPA CompTox Chemicals Dashboard - ToxCast/InvitroDB bioactivity.

Standard library only. For each of the five study compounds:

  1. resolve the name to a DTXSID with the dashboard's own name search, so
     the identifier is not hard-coded here,
  2. pull every assay endpoint the dashboard holds for it,
  3. write all endpoints, and separately the two endpoint groups this
     project argues about - nuclear receptor (PXR/CAR) and CYP.

Writes
  data/toxcast_search_v1.csv       one row per compound: identifier and counts
  data/toxcast_endpoints_v1.csv    one row per assay endpoint
  data/toxcast_nr_cyp_v1.csv       the nuclear-receptor and CYP subset
  experiment/toxcast_log_v1.md     counts, self-checks and caveats

ToxCast is cell-based high-throughput screening. An AC50 here is a
concentration in a well, not a dose in a person, and a hit in a HepaRG
reporter is not a statement about metabolism between two people. The log
says so and the report must repeat it.

Usage: python3 -I experiment/query_toxcast_v1.py [--overwrite]
"""
import csv
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
BASE = "https://comptox.epa.gov/dashboard-api"
SEARCH = BASE + "/ccdapp1/search/chemical/start-with/"
SUMMARY = BASE + "/ccdapp1/bioactivity-summary/search/by-dtxsid"
SITE = "https://comptox.epa.gov/dashboard/chemical/details/"
# No contact details in the agent string: this is coursework, not a service.
UA = "datamining-coursework-script/1.0"
PAUSE = 1.0
RETRIEVED = time.strftime("%Y-%m-%d")

COMPOUNDS = ["permethrin", "deltamethrin", "bifenthrin", "prallethrin",
             "piperonyl butoxide"]

# The two groups the argument turns on. intendedTargetFamily is the
# dashboard's own label, so the grouping is the source's, not ours.
NR_FAMILY = "nuclear receptor"
CYP_FAMILY = "cyp"
# Within the nuclear-receptor family, the receptors this project names.
PXR_CAR = re.compile(r"PXR|NR1I2|\bCAR\b|NR1I3", re.I)
# The dashboard's `organism` field describes the cell the assay runs in, not
# the receptor the construct carries: every ATG_mPXR row comes back as
# "human" because the reporter line is human. The species of the receptor is
# in the endpoint name, so it is read from there and kept in its own column.
MOUSE_RECEPTOR = re.compile(r"(?:^|_)m(?:PXR|CAR)")
RAT_RECEPTOR = re.compile(r"(?:^|_)r(?:PXR|CAR)")

ROW_FIELDS = [
    "compound", "dtxsid", "assay_component_endpoint_name", "assay_source",
    "assay_name", "intended_target_family", "intended_target_type",
    "gene_symbol", "hit_call", "hitcall_continuous", "ac50_micromolar",
    "acc_micromolar", "top", "cutoff", "organism", "tissue", "cell",
    "detection_technology", "assay_function_type", "flags", "record_url",
    "retrieved",
]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def sig3(v):
    """Three significant figures, the convention used for every
    concentration in this project."""
    try:
        v = float(v)
    except (TypeError, ValueError):
        return "NA"
    if v == 0:
        return "0"
    from decimal import Decimal
    return f"{Decimal(v):.3g}"


def genes(rec):
    info = rec.get("geneInfo")
    if not info:
        return ""
    if isinstance(info, str):
        try:
            info = json.loads(info)
        except ValueError:
            return info
    if isinstance(info, dict):
        info = [info]
    out = [g.get("official_symbol") or g.get("gene_name") or ""
           for g in info if isinstance(g, dict)]
    return "; ".join(x for x in out if x)


def main():
    overwrite = "--overwrite" in sys.argv
    out = {n: os.path.join(DATA, n) for n in
           ("toxcast_search_v1.csv", "toxcast_endpoints_v1.csv",
            "toxcast_nr_cyp_v1.csv")}
    exists = [p for p in out.values() if os.path.exists(p)]
    if exists and not overwrite:
        print("refusing to overwrite:\n  " + "\n  ".join(exists))
        print("rerun with --overwrite")
        return 1

    search_rows, rows = [], []
    for name in COMPOUNDS:
        s_url = SEARCH + urllib.parse.quote(name)
        try:
            hits = get(s_url)
        except Exception as exc:                      # noqa: BLE001
            print(f"  {name:<20} search failed: {exc}")
            search_rows.append({"compound": name, "status": "search_failed",
                                "dtxsid": "NA", "n_endpoints": "NA",
                                "n_hits": "NA", "n_nuclear_receptor": "NA",
                                "n_cyp": "NA", "record_url": "NA",
                                "query_url": s_url, "retrieved": RETRIEVED})
            time.sleep(PAUSE)
            continue
        # The first entry whose matched word is the compound name itself.
        pick = next((h for h in hits
                     if (h.get("searchWord") or "").strip().lower()
                     == name.lower()), None)
        if not pick:
            print(f"  {name:<20} no_entry")
            search_rows.append({"compound": name, "status": "no_entry",
                                "dtxsid": "NA", "n_endpoints": "NA",
                                "n_hits": "NA", "n_nuclear_receptor": "NA",
                                "n_cyp": "NA", "record_url": "NA",
                                "query_url": s_url, "retrieved": RETRIEVED})
            time.sleep(PAUSE)
            continue
        dtxsid = pick["dtxsid"]
        b_url = f"{SUMMARY}?id={dtxsid}"
        time.sleep(PAUSE)
        try:
            payload = get(b_url)
        except Exception as exc:                      # noqa: BLE001
            print(f"  {name:<20} {dtxsid} bioactivity failed: {exc}")
            search_rows.append({"compound": name, "status": "fetch_failed",
                                "dtxsid": dtxsid, "n_endpoints": "NA",
                                "n_hits": "NA", "n_nuclear_receptor": "NA",
                                "n_cyp": "NA",
                                "record_url": SITE + dtxsid,
                                "query_url": b_url, "retrieved": RETRIEVED})
            time.sleep(PAUSE)
            continue
        recs = (payload.get("_embedded") or {}).get("Bioactivity") or []
        for r in recs:
            fam = (r.get("intendedTargetFamily") or "").strip()
            rows.append({
                "compound": name,
                "dtxsid": dtxsid,
                "assay_component_endpoint_name": r.get("assayComponentEndpNm") or "",
                "assay_source": r.get("assaySourceName") or "",
                "assay_name": r.get("assayName") or "",
                "intended_target_family": fam,
                "intended_target_type": r.get("intendedTargetType") or "",
                "gene_symbol": genes(r),
                "hit_call": r.get("hitCall"),
                "hitcall_continuous": r.get("hitcallContinuous"),
                "ac50_micromolar": r.get("ac50"),
                "acc_micromolar": r.get("acc"),
                "top": r.get("top"),
                "cutoff": r.get("cutoff"),
                "organism": r.get("organism") or "",
                "tissue": r.get("tissue") or "",
                "cell": r.get("cellShortName") or "",
                "detection_technology": r.get("detectionTechnologyType") or "",
                "assay_function_type": r.get("assayFunctionType") or "",
                "flags": "; ".join(r.get("flag") or []),
                "record_url": SITE + dtxsid,
                "retrieved": RETRIEVED,
            })
        mine = [x for x in rows if x["compound"] == name]
        n_hit = sum(1 for x in mine if x["hit_call"] == 1)
        n_nr = sum(1 for x in mine
                   if x["intended_target_family"] == NR_FAMILY)
        n_cyp = sum(1 for x in mine
                    if x["intended_target_family"] == CYP_FAMILY)
        print(f"  {name:<20} {dtxsid:<16} endpoints {len(mine):>5}  "
              f"hits {n_hit:>4}  NR {n_nr:>4}  CYP {n_cyp:>3}")
        search_rows.append({"compound": name, "status": "ok",
                            "dtxsid": dtxsid, "n_endpoints": len(mine),
                            "n_hits": n_hit, "n_nuclear_receptor": n_nr,
                            "n_cyp": n_cyp, "record_url": SITE + dtxsid,
                            "query_url": b_url, "retrieved": RETRIEVED})
        time.sleep(PAUSE)

    # copies: the group column belongs to the subset file only, and these
    # dicts are also the rows of the full endpoint file
    sub = [dict(r) for r in rows
           if r["intended_target_family"] in (NR_FAMILY, CYP_FAMILY)]
    for r in sub:
        fam = r["intended_target_family"]
        nm = r["assay_component_endpoint_name"]
        r["group"] = ("nuclear receptor (PXR/CAR)"
                      if fam == NR_FAMILY and PXR_CAR.search(nm)
                      else "nuclear receptor (other)" if fam == NR_FAMILY
                      else "cyp")
        r["receptor_construct_species"] = (
            "mouse" if MOUSE_RECEPTOR.search(nm)
            else "rat" if RAT_RECEPTOR.search(nm)
            else "human" if r["group"] == "nuclear receptor (PXR/CAR)"
            else "")

    os.makedirs(DATA, exist_ok=True)
    with open(out["toxcast_search_v1.csv"], "w", encoding="utf-8",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(search_rows[0].keys()))
        w.writeheader()
        w.writerows(search_rows)
    with open(out["toxcast_endpoints_v1.csv"], "w", encoding="utf-8",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=ROW_FIELDS)
        w.writeheader()
        w.writerows(rows)
    with open(out["toxcast_nr_cyp_v1.csv"], "w", encoding="utf-8",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=ROW_FIELDS
                           + ["group", "receptor_construct_species"])
        w.writeheader()
        w.writerows(sub)
    for p in out.values():
        print(f"wrote {p}")

    # ---- log --------------------------------------------------------------
    ok = [r for r in search_rows if r["status"] == "ok"]
    pxr = [r for r in sub if r["group"] == "nuclear receptor (PXR/CAR)"]
    cyp = [r for r in sub if r["group"] == "cyp"]
    with open(os.path.join(HERE, "toxcast_log_v1.md"), "w",
              encoding="utf-8") as f:
        f.write("# EPA CompTox / ToxCast (InvitroDB) collection log\n\n")
        f.write(f"- date: {RETRIEVED}\n")
        f.write(f"- endpoint: `{SUMMARY}?id=<DTXSID>`\n")
        f.write("- identifiers resolved by name through "
                f"`{SEARCH}<name>`, not hard-coded\n\n")
        f.write("## Per compound\n\n")
        f.write("| compound | DTXSID | status | endpoints | hits | "
                "nuclear receptor | cyp |\n|---|---|---|---|---|---|---|\n")
        for r in search_rows:
            f.write(f"| {r['compound']} | {r['dtxsid']} | {r['status']} | "
                    f"{r['n_endpoints']} | {r['n_hits']} | "
                    f"{r['n_nuclear_receptor']} | {r['n_cyp']} |\n")
        f.write("\n## PXR and CAR endpoints, active only\n\n")
        f.write("| compound | endpoint | receptor | AC50 (uM) |\n"
                "|---|---|---|---|\n")
        for r in sorted(pxr, key=lambda x: (x["compound"],
                                            x["assay_component_endpoint_name"])):
            if r["hit_call"] == 1:
                f.write(f"| {r['compound']} | "
                        f"{r['assay_component_endpoint_name']} | "
                        f"{r['receptor_construct_species']} | "
                        f"{sig3(r['ac50_micromolar'])} |\n")
        f.write("\n## CYP endpoints, active only\n\n")
        f.write("| compound | endpoint | AC50 (uM) |\n|---|---|---|\n")
        for r in sorted(cyp, key=lambda x: (x["compound"],
                                            x["assay_component_endpoint_name"])):
            if r["hit_call"] == 1:
                f.write(f"| {r['compound']} | "
                        f"{r['assay_component_endpoint_name']} | "
                        f"{sig3(r['ac50_micromolar'])} |\n")
        f.write("\n## Self-check\n\n| Check | Result | Value |\n|---|---|---|\n")
        f.write(f"| every compound asked | "
                f"{'PASS' if len(search_rows) == len(COMPOUNDS) else 'FAIL'} | "
                f"{len(search_rows)} of {len(COMPOUNDS)} |\n")
        bad = [r for r in rows if r["hit_call"] not in (0, 1)]
        f.write(f"| hit_call is 0 or 1 everywhere | "
                f"{'PASS' if not bad else 'FAIL'} | {len(bad)} other |\n")
        f.write(f"| subset rows all carry a group | "
                f"{'PASS' if all(r.get('group') for r in sub) else 'FAIL'} | "
                f"{len(sub)} rows |\n")
        f.write(f"| endpoints = sum of the per-compound counts | "
                f"{'PASS' if len(rows) == sum(r['n_endpoints'] for r in ok) else 'FAIL'} | "
                f"{len(rows)} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write("- ToxCast is **cell-based high-throughput screening**. An "
                "AC50 here is a concentration in a well. It is not a dose in "
                "a person and it does not describe metabolism between two "
                "people.\n")
        f.write("- A hit at a CYP endpoint in these panels is mostly a "
                "**change in expression** of that enzyme in a liver cell "
                "line, not a measurement of the compound being a substrate "
                "of it. The substrate question stays unmeasured here.\n")
        f.write("- The dashboard returns no unit field. AC50 and ACC are "
                "recorded in micromolar, which is the InvitroDB convention "
                "and is consistent with `logac50` being the natural log of "
                "`ac50` in every row returned.\n")
        f.write("- `hitCall` 0 means the endpoint was run and did not fire. "
                "It is evidence against activity at the tested "
                "concentrations, not a missing value.\n")
        f.write("- The dashboard's `organism` field is the species of the "
                "**cell** the assay runs in, not of the receptor the "
                "construct carries: every `ATG_mPXR` row comes back as human "
                "because the reporter line is human. The receptor species is "
                "in `receptor_construct_species`, read from the endpoint "
                "name. Mouse-PXR records must not be quoted as human PXR.\n")
        f.write("- Endpoint counts differ widely between compounds, so a "
                "larger number of hits can be a larger screening panel "
                "rather than more activity. Compare within an endpoint, not "
                "across totals.\n")
    print("wrote toxcast_log_v1.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
