#!/usr/bin/env python3
"""ClinicalTrials.gov, second pass: nets named by product rather than by chemical.

The first pass (query_clinicaltrials_v1.py) searched the compound names and
classified each hit by whether the study's own intervention list named the
compound. That pass misses a whole class of trial: a net is registered under
its product name, and the chemicals are stated inside the intervention's
description. Olyset Plus is the case that matters here - it is a net that
carries permethrin and piperonyl butoxide together, which is this project's
proposed pair.

So this pass searches product names, pulls the full study record, and looks
for the five compounds in the intervention name, its otherNames and its
description. Nothing is inferred from the brand: a study only counts as
co-exposure when the registry's own text says which chemicals the product
carries, and that sentence is stored verbatim in `evidence_quote` so the
report quotes the registry rather than this script.

Writes
  data/clinicaltrials_product_search_v1.csv   one row per product term
  data/clinicaltrials_product_studies_v1.csv  one row per study and compound
  experiment/clinicaltrials_products_log_v1.md

Usage: python3 -I experiment/query_clinicaltrials_products_v1.py [--overwrite]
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
API = "https://clinicaltrials.gov/api/v2/studies"
UA = "datamining-coursework-script/1.0"
PAUSE = 0.5
RETRIEVED = time.strftime("%Y-%m-%d")

# Product and category terms a net trial is registered under. These are search
# terms only; no composition is assumed from any of them.
PRODUCTS = ["Olyset Plus", "PermaNet 3.0", "Veeralin", "PBO net",
            "piperonyl butoxide net"]
COMPOUNDS = ["permethrin", "deltamethrin", "bifenthrin", "prallethrin",
             "piperonyl butoxide"]
# How the registry writes the synergist when it does not spell it out.
ALIASES = {"piperonyl butoxide": [r"piperonyl[\s-]?butoxide", r"PBO"]}
# A plain substring search finds "permethrin" inside "alpha-cypermethrin",
# which is a different pyrethroid and not one of the five. Every compound
# pattern is bounded on both sides, with the hyphen in the lookbehind.
BOUND_L = r"(?<![A-Za-z-])"
BOUND_R = r"(?![A-Za-z])"

FIELDS = ["compound", "product_term", "nct_id", "brief_title", "match_kind",
          "matched_in", "evidence_quote", "conditions", "intervention_names",
          "study_type", "allocation", "intervention_model", "enrollment",
          "primary_outcome", "overall_status", "has_results", "start_date",
          "completion_date", "record_url", "query_url", "retrieved"]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def patterns(compound):
    return [re.compile(BOUND_L + p + BOUND_R, re.I)
            for p in ALIASES.get(compound, [re.escape(compound)])]


def sentence_with(text, pats):
    """The first sentence of `text` that any pattern matches, verbatim."""
    for s in re.split(r"(?<=[.;])\s+", text or ""):
        if any(p.search(s) for p in pats):
            return s.strip()
    return ""


def main():
    overwrite = "--overwrite" in sys.argv
    out_s = os.path.join(DATA, "clinicaltrials_product_search_v1.csv")
    out_t = os.path.join(DATA, "clinicaltrials_product_studies_v1.csv")
    present = [p for p in (out_s, out_t) if os.path.exists(p)]
    if present and not overwrite:
        print("refusing to overwrite:\n  " + "\n  ".join(present))
        return 1

    search_rows, rows = [], []
    for term in PRODUCTS:
        url = (f"{API}?query.intr={urllib.parse.quote(term)}"
               "&countTotal=true&pageSize=100&format=json")
        try:
            payload = get(url)
        except Exception as exc:                      # noqa: BLE001
            print(f"  {term:<24} failed: {exc}")
            search_rows.append({"product_term": term, "status": "failed",
                                "hit_count": "NA", "studies_retrieved": "NA",
                                "studies_with_a_compound": "NA",
                                "co_exposure_studies": "NA",
                                "query_url": url, "retrieved": RETRIEVED})
            time.sleep(PAUSE)
            continue
        studies = payload.get("studies") or []
        found, co = set(), set()
        for st in studies:
            p = st.get("protocolSection") or {}
            idm = p.get("identificationModule") or {}
            des = p.get("designModule") or {}
            arms = p.get("armsInterventionsModule") or {}
            stat = p.get("statusModule") or {}
            cond = (p.get("conditionsModule") or {}).get("conditions") or []
            outs = (p.get("outcomesModule") or {}).get("primaryOutcomes") or []
            ivs = arms.get("interventions") or []
            nct = idm.get("nctId", "")
            names = "; ".join(f"{i.get('type', '')}: {i.get('name', '')}"
                              for i in ivs)
            info = des.get("designInfo") or {}
            hits_here = []
            for comp in COMPOUNDS:
                pats = patterns(comp)
                kind, where, quote = "", "", ""
                for iv in ivs:
                    nm = iv.get("name") or ""
                    alt = " ".join(iv.get("otherNames") or [])
                    desc = iv.get("description") or ""
                    if any(p.search(nm) or p.search(alt) for p in pats):
                        kind, where = "intervention_name", "intervention name"
                        quote = nm
                        break
                    if any(p.search(desc) for p in pats):
                        kind = "intervention_description"
                        where = f"description of intervention '{nm}'"
                        quote = sentence_with(desc, pats)
                        break
                if not kind:
                    blob = json.dumps(st)
                    if any(p.search(blob) for p in pats):
                        kind, where = "text_only", "elsewhere in the record"
                        quote = ""
                    else:
                        continue
                hits_here.append((comp, kind))
                rows.append({
                    "compound": comp, "product_term": term, "nct_id": nct,
                    "brief_title": idm.get("briefTitle", ""),
                    "match_kind": kind, "matched_in": where,
                    "evidence_quote": quote,
                    "conditions": "; ".join(cond),
                    "intervention_names": names,
                    "study_type": des.get("studyType", ""),
                    "allocation": info.get("allocation", ""),
                    "intervention_model": info.get("interventionModel", ""),
                    "enrollment": (des.get("enrollmentInfo") or {}).get("count", ""),
                    "primary_outcome": "; ".join(o.get("measure", "")
                                                 for o in outs),
                    "overall_status": stat.get("overallStatus", ""),
                    "has_results": str(st.get("hasResults", False)).lower(),
                    "start_date": (stat.get("startDateStruct") or {}).get("date", ""),
                    "completion_date": (stat.get("completionDateStruct")
                                        or {}).get("date", ""),
                    "record_url": f"https://clinicaltrials.gov/study/{nct}",
                    "query_url": url, "retrieved": RETRIEVED,
                })
            if hits_here:
                found.add(nct)
            # co-exposure: a pyrethroid and the synergist, both named by the
            # study itself (not merely somewhere in the record)
            strong = {c for c, k in hits_here if k != "text_only"}
            if ("piperonyl butoxide" in strong
                    and any(c != "piperonyl butoxide" for c in strong)):
                co.add(nct)
        print(f"  {term:<24} hits {payload.get('totalCount', len(studies)):>4}"
              f"  studies {len(studies):>4}  with a compound {len(found):>3}"
              f"  co-exposure {len(co):>3}")
        search_rows.append({"product_term": term, "status": "ok",
                            "hit_count": payload.get("totalCount",
                                                     len(studies)),
                            "studies_retrieved": len(studies),
                            "studies_with_a_compound": len(found),
                            "co_exposure_studies": len(co),
                            "query_url": url, "retrieved": RETRIEVED})
        time.sleep(PAUSE)

    # One study can be found under several product terms. Keep one row per
    # study and compound: the strongest match wins, and the terms that found
    # it are joined, so no count double-counts a trial.
    RANK = {"intervention_name": 0, "intervention_description": 1,
            "text_only": 2}
    best = {}
    for r in rows:
        key = (r["nct_id"], r["compound"])
        cur = best.get(key)
        if cur is None or RANK[r["match_kind"]] < RANK[cur["match_kind"]]:
            r = dict(r)
            r["product_term"] = {r["product_term"]}
            if cur:
                r["product_term"] |= cur["product_term"]
            best[key] = r
        else:
            cur["product_term"].add(r["product_term"])
    rows = []
    for key in sorted(best):
        r = best[key]
        r["product_term"] = "; ".join(sorted(r["product_term"]))
        rows.append(r)

    os.makedirs(DATA, exist_ok=True)
    with open(out_s, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(search_rows[0].keys()))
        w.writeheader()
        w.writerows(search_rows)
    with open(out_t, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out_s} ({len(search_rows)} rows)")
    print(f"wrote {out_t} ({len(rows)} rows)")

    # co-exposure studies, by compound pair, counting only non-text matches
    strong = [r for r in rows if r["match_kind"] != "text_only"]
    by_nct = {}
    for r in strong:
        by_nct.setdefault(r["nct_id"], set()).add(r["compound"])
    pairs = {n: s for n, s in by_nct.items()
             if "piperonyl butoxide" in s and len(s) > 1}

    with open(os.path.join(HERE, "clinicaltrials_products_log_v1.md"), "w",
              encoding="utf-8") as f:
        f.write("# ClinicalTrials.gov product-name pass\n\n")
        f.write(f"- date: {RETRIEVED}\n")
        f.write(f"- endpoint: `{API}?query.intr=<product>`, full records\n")
        f.write("- a product's composition is never assumed; a study counts "
                "only where the registry's own text names the chemicals, and "
                "that sentence is stored verbatim\n\n")
        f.write("## Per product term\n\n")
        f.write("| term | hits | retrieved | studies naming one of the five | "
                "co-exposure studies |\n|---|---|---|---|---|\n")
        for r in search_rows:
            f.write(f"| {r['product_term']} | {r['hit_count']} | "
                    f"{r['studies_retrieved']} | "
                    f"{r['studies_with_a_compound']} | "
                    f"{r['co_exposure_studies']} |\n")
        f.write("\n## Studies that name a pyrethroid and the synergist\n\n")
        for nct in sorted(pairs):
            mine = [r for r in strong if r["nct_id"] == nct]
            r0 = mine[0]
            f.write(f"### {nct} - {r0['brief_title']}\n\n")
            f.write(f"- compounds named by the study: "
                    f"{', '.join(sorted(pairs[nct]))}\n")
            f.write(f"- design: {r0['study_type']}, {r0['allocation']}, "
                    f"{r0['intervention_model']}, enrolment "
                    f"{r0['enrollment']}\n")
            f.write(f"- condition: {r0['conditions']}\n")
            f.write(f"- primary outcome: {r0['primary_outcome']}\n")
            f.write(f"- status: {r0['overall_status']}, results posted: "
                    f"{r0['has_results']}\n")
            f.write(f"- record: {r0['record_url']}\n")
            for r in sorted(mine, key=lambda x: x["compound"]):
                if r["evidence_quote"]:
                    f.write(f"- {r['compound']}, in the {r['matched_in']}: "
                            f"\"{r['evidence_quote']}\"\n")
            f.write("\n")
        f.write("## Self-check\n\n| Check | Result | Value |\n|---|---|---|\n")
        f.write(f"| every product term asked | "
                f"{'PASS' if len(search_rows) == len(PRODUCTS) else 'FAIL'} | "
                f"{len(search_rows)} of {len(PRODUCTS)} |\n")
        noq = [r for r in strong
               if r["match_kind"] == "intervention_description"
               and not r["evidence_quote"]]
        f.write(f"| every description match carries its sentence | "
                f"{'PASS' if not noq else 'FAIL'} | {len(noq)} without |\n")
        f.write(f"| co-exposure studies found | "
                f"{'PASS' if pairs else 'NONE'} | {len(pairs)} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write("- A net trial measures malaria, not metabolism. Its primary "
                "outcome is infection or case incidence, so it shows that two "
                "substances are used on people together and measures nothing "
                "about the clearance enzymes.\n")
        f.write("- A treated net is **skin and airway contact while "
                "sleeping**. That is not oral dosing and not systemic "
                "exposure, and no dose to the person is recorded in any of "
                "these records.\n")
        f.write("- `hasResults` false means nothing has been posted to the "
                "registry. Several of these trials have published results in "
                "journals; the registry field is about the registry.\n")
        f.write("- The product terms were chosen because they name nets that "
                "carry a synergist. They are a convenience sample, not a "
                "systematic search of every net product.\n")
    print("wrote clinicaltrials_products_log_v1.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
