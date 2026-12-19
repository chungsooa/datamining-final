"""Is any of the five study compounds the intervention of a registered trial?

ClinicalTrials.gov answers a question none of the other databases here can:
whether a compound has been given to people on purpose, and what was measured
when it was. It is also the clearest place to see the difference between a
search hit and a study: the API matches text anywhere in a record, so a
compound named in a sponsor's description comes back beside a compound that is
the intervention itself.

Every hit is therefore classified against the record's own intervention list:

  intervention   the compound is named in an intervention of the study
  text_only      the compound appears somewhere else in the record

Written with the standard library only, one request at a time.

Outputs (../data):
  clinicaltrials_search_v1.csv    one row per compound: the query and its count
  clinicaltrials_studies_v1.csv   one row per study returned
Log (cwd): clinicaltrials_log_v1.md
"""

import csv
import json
import os
import re
import ssl
import sys
import time
import urllib.parse
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
API = "https://clinicaltrials.gov/api/v2/studies"
RETRIEVED = date.today().isoformat()
PAGE = 100
PAUSE = 0.5

COMPOUNDS = ["permethrin", "deltamethrin", "bifenthrin", "prallethrin",
             "piperonyl butoxide"]

FIELDS = ("NCTId|BriefTitle|OverallStatus|HasResults|Condition|"
          "InterventionName|InterventionType|StudyType|Phase|EnrollmentCount|"
          "PrimaryOutcomeMeasure|DesignAllocation|DesignInterventionModel|"
          "DesignPrimaryPurpose|DesignMasking|StartDate|CompletionDate")


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(req, timeout=90, context=ctx) as r:
        return json.loads(r.read().decode("utf-8"))


def walk(node, out):
    """Every string in a nested JSON document, for the text-only test."""
    if isinstance(node, dict):
        for v in node.values():
            walk(v, out)
    elif isinstance(node, list):
        for v in node:
            walk(v, out)
    elif isinstance(node, str):
        out.append(node)


def interventions(study):
    arm = (study.get("protocolSection", {})
                .get("armsInterventionsModule", {}) or {})
    return [(i.get("type", ""), i.get("name", ""),
             "; ".join(i.get("otherNames", []) or []))
            for i in (arm.get("interventions") or [])]


def main():
    out_search = os.path.join(DATA, "clinicaltrials_search_v1.csv")
    out_studies = os.path.join(DATA, "clinicaltrials_studies_v1.csv")
    if os.path.exists(out_studies) and "--overwrite" not in sys.argv:
        print(f"STOP: {out_studies} already exists; refusing to overwrite.")
        return 1

    searches, studies = [], []
    for name in COMPOUNDS:
        q = urllib.parse.urlencode({
            "query.intr": name, "countTotal": "true",
            "pageSize": PAGE, "format": "json", "fields": FIELDS})
        url = f"{API}?{q}"
        page, total, got = url, None, 0
        while page:
            d = get(page)
            if total is None:
                total = d.get("totalCount", 0)
            for s in d.get("studies", []):
                got += 1
                ident = s["protocolSection"]["identificationModule"]
                status = s["protocolSection"].get("statusModule", {})
                design = s["protocolSection"].get("designModule", {}) or {}
                conds = (s["protocolSection"].get("conditionsModule", {}) or {}
                         ).get("conditions") or []
                outcomes = (s["protocolSection"].get("outcomesModule", {})
                            or {}).get("primaryOutcomes") or []
                ivs = interventions(s)
                hay = " | ".join(f"{t} {n} {o}" for t, n, o in ivs)
                # Word-bounded, or "permethrin" matches inside
                # "alpha-cypermethrin", which is a different pyrethroid and
                # not one of the five. The hyphen is in the lookbehind for
                # the "alpha-cypermethrin" spelling.
                pat = re.compile(r"(?<![A-Za-z-])" + re.escape(name)
                                 + r"(?![A-Za-z])", re.I)
                kind = "intervention" if pat.search(hay) else "text_only"
                if kind == "text_only":
                    blob = []
                    walk(s, blob)
                    where = [b for b in blob if pat.search(b)]
                    why = (f"named in: {where[0][:160]}" if where
                           else "no field holds the name; matched by the "
                                "API's own text index")
                else:
                    why = ""
                studies.append({
                    "compound": name,
                    "nct_id": ident.get("nctId", ""),
                    "brief_title": ident.get("briefTitle", ""),
                    "match_kind": kind,
                    "why_not_intervention": why,
                    "conditions": "; ".join(conds),
                    "interventions": "; ".join(
                        f"{t}: {n}" for t, n, o in ivs),
                    "study_type": design.get("studyType", ""),
                    "phases": "; ".join(design.get("phases") or []),
                    "allocation": (design.get("designInfo", {}) or {}
                                   ).get("allocation", ""),
                    "intervention_model": (design.get("designInfo", {}) or {}
                                           ).get("interventionModel", ""),
                    "primary_purpose": (design.get("designInfo", {}) or {}
                                        ).get("primaryPurpose", ""),
                    "masking": ((design.get("designInfo", {}) or {}
                                 ).get("maskingInfo", {}) or {}
                                ).get("masking", ""),
                    "enrollment": (design.get("enrollmentInfo", {}) or {}
                                   ).get("count", ""),
                    "primary_outcome": "; ".join(
                        o.get("measure", "") for o in outcomes),
                    "overall_status": status.get("overallStatus", ""),
                    "has_results": str(s.get("hasResults", False)).lower(),
                    "start_date": (status.get("startDateStruct", {}) or {}
                                   ).get("date", ""),
                    "completion_date": (
                        status.get("completionDateStruct", {}) or {}
                    ).get("date", ""),
                    "query_url": url,
                    "retrieved": RETRIEVED,
                })
            tok = d.get("nextPageToken")
            page = f"{url}&pageToken={tok}" if tok else None
            time.sleep(PAUSE)
        mine = [s for s in studies if s["compound"] == name]
        n_iv = sum(1 for s in mine if s["match_kind"] == "intervention")
        searches.append({
            "compound": name,
            "hit_count": total,
            "studies_retrieved": got,
            "intervention_matches": n_iv,
            "text_only_matches": got - n_iv,
            "status": "ok" if total else "no_entry",
            "query_url": url,
            "retrieved": RETRIEVED,
        })
        print(f"  {name:<20} hits {total:>3}  intervention {n_iv:>3}  "
              f"text only {got - n_iv:>3}")

    os.makedirs(DATA, exist_ok=True)
    with open(out_search, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(searches[0].keys()))
        w.writeheader()
        w.writerows(searches)
    with open(out_studies, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(studies[0].keys()))
        w.writeheader()
        w.writerows(studies)
    print(f"wrote {out_search} ({len(searches)} rows)")
    print(f"wrote {out_studies} ({len(studies)} rows)")

    done = [s for s in studies if s["overall_status"] == "COMPLETED"]
    done_with = [s for s in done if s["has_results"] == "true"]
    lines = [
        "# ClinicalTrials.gov query log",
        "",
        f"Access date: {RETRIEVED}. API v2, `query.intr=<compound>`, one "
        f"request at a time, page size {PAGE}.",
        "",
        "## What was asked",
        "",
        "| compound | hits | intervention | text only | query |",
        "|---|---|---|---|---|",
    ]
    for s in searches:
        lines.append(f"| {s['compound']} | {s['hit_count']} | "
                     f"{s['intervention_matches']} | {s['text_only_matches']} "
                     f"| `{s['query_url']}` |")
    lines += [
        "",
        "## Self-check",
        "",
        "| check | result | value |",
        "|---|---|---|",
        f"| every hit classified | {'OK' if all(s['match_kind'] in ('intervention', 'text_only') for s in studies) else 'FAIL'} | {len(studies)} studies |",
        f"| retrieved count equals hit count | {'OK' if all(s['studies_retrieved'] == s['hit_count'] for s in searches) else 'FAIL'} | {sum(s['studies_retrieved'] for s in searches)} of {sum(s['hit_count'] for s in searches)} |",
        f"| compounds with no hit at all | - | {', '.join(s['compound'] for s in searches if not s['hit_count']) or 'none'} |",
        "",
        "## Caveats that must reach the report",
        "",
        "- A search hit is not a trial of the compound. The API matches text "
        "anywhere in the record, so every hit here is classified against the "
        "study's own intervention list and the two counts are reported "
        "separately.",
        "- `overallStatus` COMPLETED means the study finished, not that "
        "results were posted. `hasResults` is the field that says whether "
        f"results are on the registry: {len(done_with)} of the {len(done)} "
        "completed studies retrieved here carry them.",
        "- No trial for a compound is not evidence that the compound is safe. "
        "It means nobody registered one, and these compounds are pesticides, "
        "which are not given to people on purpose.",
        "- Permethrin is the exception that proves the point: it is a "
        "licensed topical treatment for scabies and lice, so its trials are "
        "trials of a medicine and say nothing about pesticide exposure.",
    ]
    with open(os.path.join(HERE, "clinicaltrials_log_v1.md"), "w",
              encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("wrote clinicaltrials_log_v1.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
