"""AOP-Wiki: the adverse outcome pathways that describe neurotoxicity, and
whether any of them names a pyrethroid as a stressor.

An Adverse Outcome Pathway is a curated causal chain: a molecular initiating
event, a series of key events, and an adverse outcome at the level of the
organism. It is the one source in this project that states a *mechanism* in
causal order rather than an association. That makes it the right place to ask
whether the route this project assembled from separate databases already
exists as a described pathway, and to be explicit when it does not.

API: https://aopwiki.org/*.json (no key). The endpoints are paginated.

Outputs (../data):
  aopwiki_aops_v1.csv              every AOP, with its status
  aopwiki_neurotox_aops_v1.csv     the neurotoxicity / nervous-system subset
  aopwiki_key_events_v1.csv        key events of the neurotoxicity subset
  aopwiki_stressors_v1.csv         stressors named by those AOPs
  aopwiki_pyrethroid_match_v1.csv  stressors matching this project's compounds
  aopwiki_geo_gene_overlap_v1.csv  AOP genes against the GSE251778 gene set
Logs (cwd):
  aopwiki_log_v1.md
  aopwiki_errors_v1.log
"""

import csv
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
BASE = "https://aopwiki.org/"
PAUSE = 0.8
UA = "datamining-final-coursework/1.0 (academic use; stdlib urllib)"

# Terms that mark an AOP as being about the nervous system. Deliberately broad:
# it is better to pull in a few irrelevant pathways and show the filter than to
# miss one, and the matched term is recorded on every row so the choice can be
# checked.
NEURO_TERMS = [
    "neurotox", "neuro", "neural", "nervous system", "brain", "cognit",
    "parkinson", "alzheimer", "dopamin", "seroton", "acetylcholin",
    "synap", "axon", "myelin", "seizure", "convuls", "motor deficit",
    "learning", "memory", "behaviou", "behavio", "depress", "anxiet",
    "sodium channel", "gaba", "nmda", "neurodegener",
]

COMPOUNDS = ["permethrin", "deltamethrin", "decamethrin", "bifenthrin",
             "prallethrin", "piperonyl butoxide", "pyrethroid", "pyrethrin",
             "cypermethrin", "cyhalothrin", "esfenvalerate", "fenvalerate",
             "tetramethrin", "allethrin"]

TAG_RE = re.compile(r"<[^>]+>")
GENE_RE = re.compile(r"\b([A-Z][A-Z0-9]{2,7})\b")

errors = []


def strip_html(t):
    return re.sub(r"\s+", " ", TAG_RE.sub(" ", t or "")).strip()


def fetch_all(resource, key):
    """Walk a paginated AOP-Wiki JSON endpoint and return every record."""
    out, page = [], 1
    while True:
        url = f"{BASE}{resource}.json?page={page}"
        req = urllib.request.Request(url, headers={"User-Agent": UA,
                                                   "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                d = json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            errors.append(f"{url}\t{type(e).__name__}: {e}")
            break
        finally:
            time.sleep(PAUSE)
        # aops.json wraps its records with pagination; events.json and
        # stressors.json return a bare list. Handle both rather than assume.
        if isinstance(d, list):
            if not d:
                break
            out.extend(d)
            page += 1
            if page > 200:          # guard against an endpoint that never empties
                errors.append(f"{resource}: stopped at page 200")
                break
            continue
        out.extend(d.get(key, []))
        pg = d.get("pagination", {})
        if page >= pg.get("total_pages", 1):
            break
        page += 1
    return out


def write(name, rows, fallback):
    header = list(rows[0].keys()) if rows else fallback
    with open(os.path.join(DATA, name), "w", encoding="utf-8-sig",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def neuro_match(*texts):
    blob = " ".join(strip_html(t) for t in texts).lower()
    return [t for t in NEURO_TERMS if t in blob]


def main():
    aops = fetch_all("aops", "aops")
    events = fetch_all("events", "events")

    aop_rows = [{
        "aop_id": a["id"],
        "title": strip_html(a.get("title")),
        "short_name": strip_html(a.get("short_name")),
        "oecd_status_id": a.get("oecd_status_id", ""),
        "saaop_status_id": a.get("saaop_status_id", ""),
        "abstract": strip_html(a.get("abstract"))[:1000],
    } for a in aops]
    n_aops = write("aopwiki_aops_v1.csv", aop_rows, ["aop_id", "title"])

    neuro_rows = []
    for a, row in zip(aops, aop_rows):
        hits = neuro_match(a.get("title"), a.get("short_name"),
                           a.get("abstract"), a.get("background"))
        if hits:
            r = dict(row)
            r["matched_terms"] = "; ".join(hits)
            r["matched_term_count"] = len(hits)
            neuro_rows.append(r)
    neuro_rows.sort(key=lambda r: -r["matched_term_count"])
    n_neuro = write("aopwiki_neurotox_aops_v1.csv", neuro_rows,
                    ["aop_id", "title", "matched_terms"])

    # key events: AOP-Wiki's events endpoint is not keyed by AOP, so the
    # nervous-system filter is applied to the events themselves.
    ke_rows = []
    for e in events:
        hits = neuro_match(e.get("title"), e.get("short_name"),
                           e.get("description"))
        if not hits:
            continue
        ke_rows.append({
            "event_id": e.get("id", ""),
            "title": strip_html(e.get("title")),
            "short_name": strip_html(e.get("short_name")),
            "biological_organization": (e.get("biological_organization") or {}).get("title", "")
                                       if isinstance(e.get("biological_organization"), dict)
                                       else (e.get("biological_organization") or ""),
            "matched_terms": "; ".join(hits),
            "description": strip_html(e.get("description"))[:800],
        })
    n_ke = write("aopwiki_key_events_v1.csv", ke_rows,
                 ["event_id", "title"])

    # stressors: AOP-Wiki exposes them on the stressors endpoint
    stressors = fetch_all("stressors", "stressors")
    st_rows = [{
        "stressor_id": s.get("id", ""),
        "name": strip_html(s.get("name")),
        "description": strip_html(s.get("description"))[:500],
    } for s in stressors]
    n_st = write("aopwiki_stressors_v1.csv", st_rows,
                 ["stressor_id", "name"])

    match_rows = []
    for s in st_rows:
        low = s["name"].lower()
        for c in COMPOUNDS:
            if c in low:
                match_rows.append({**s, "matched_compound": c,
                                   "match_method": "substring on stressor name"})
                break
    n_match = write("aopwiki_pyrethroid_match_v1.csv", match_rows,
                    ["stressor_id", "name", "matched_compound"])

    # gene overlap: AOP-Wiki's JSON does not carry a gene field, so symbols are
    # read out of the key-event text. This is a text match, not a curated
    # mapping, and the log says so.
    union_path = os.path.join(DATA, "union_gene_ids_v1.csv")
    geo = []
    if os.path.exists(union_path):
        with open(union_path, encoding="utf-8-sig", newline="") as f:
            geo = [r["symbol"] for r in csv.DictReader(f) if r["symbol"]]
    geo_set = set(geo)
    panel = set(geo) | {"NR1I2", "NR1I3", "CYP3A4", "CYP2B6", "CYP2C9",
                        "CYP2D6", "CYP1A2", "ABCB1", "CES1", "CES2",
                        "TH", "SLC6A3", "PITX3", "SCN2A", "SCN9A"}
    overlap_rows = []
    for r in ke_rows:
        found = {g for g in GENE_RE.findall(
            r["title"] + " " + r["description"]) if g in panel}
        for g in sorted(found):
            overlap_rows.append({
                # `gene_symbol` and `aop_title` are the names the evidence
                # table joins on; `symbol` is kept as well so the file reads
                # the same way as the other gene tables.
                "gene_symbol": g,
                "symbol": g,
                "in_gse251778_set": "yes" if g in geo_set else "no",
                "event_id": r["event_id"],
                "aop_title": r["title"],
                "event_title": r["title"],
                "biological_organization": r["biological_organization"],
                "match_method": "symbol found in key-event text",
            })
    n_overlap = write("aopwiki_geo_gene_overlap_v1.csv", overlap_rows,
                      ["gene_symbol", "symbol", "in_gse251778_set", "event_id",
                       "aop_title", "event_title"])

    # ---- log --------------------------------------------------------------
    geo_hits = sorted({r["gene_symbol"] for r in overlap_rows
                       if r["in_gse251778_set"] == "yes"})
    panel_hits = sorted({r["gene_symbol"] for r in overlap_rows})
    with open("aopwiki_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# AOP-Wiki collection log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- endpoints: `{BASE}aops.json`, `events.json`, `stressors.json`\n")
        f.write(f"- failed requests: {len(errors)}\n\n")
        f.write("## Rows written\n\n| File | Rows |\n|---|---|\n")
        f.write(f"| `aopwiki_aops_v1.csv` | {n_aops} |\n")
        f.write(f"| `aopwiki_neurotox_aops_v1.csv` | {n_neuro} |\n")
        f.write(f"| `aopwiki_key_events_v1.csv` | {n_ke} |\n")
        f.write(f"| `aopwiki_stressors_v1.csv` | {n_st} |\n")
        f.write(f"| `aopwiki_pyrethroid_match_v1.csv` | {n_match} |\n")
        f.write(f"| `aopwiki_geo_gene_overlap_v1.csv` | {n_overlap} |\n")
        f.write(f"\n- nervous-system AOPs: {n_neuro} of {n_aops}\n")
        f.write(f"- stressors matching this project's compounds: {n_match}\n")
        if match_rows:
            f.write("\n| Stressor | Matched compound |\n|---|---|\n")
            for r in match_rows[:25]:
                f.write(f"| {r['name']} | {r['matched_compound']} |\n")
        f.write(f"\n- panel genes named in a nervous-system key event: "
                f"{', '.join(panel_hits) or 'none'}\n")
        f.write(f"- of those, in the GSE251778 set: "
                f"{', '.join(geo_hits) or 'none'}\n")
        f.write("\n## Checks\n\n| Check | Result |\n|---|---|\n")
        f.write(f"| AOP list downloaded in full | "
                f"{'PASS' if n_aops > 500 else 'CHECK'} |\n")
        f.write(f"| every neurotoxicity row records the term that matched | "
                f"{'PASS' if all(r.get('matched_terms') for r in neuro_rows) else 'FAIL'} |\n")
        f.write(f"| no request failed | {'PASS' if not errors else 'FAIL'} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write("- The nervous-system subset comes from a keyword filter on AOP "
                "titles and abstracts, not from an AOP-Wiki category. The term "
                "that matched is on every row so the filter can be checked, and "
                "the count must be described as 'AOPs whose text mentions the "
                "nervous system', not as 'neurotoxicity AOPs' as if curated.\n")
        f.write("- AOP-Wiki's JSON does not expose a gene field. The gene "
                "overlap is a symbol match in free text, which will both miss "
                "genes written by another name and catch abbreviations that are "
                "not genes. It is a pointer for reading the pathway, not "
                "evidence of a gene-pathway link, and must never be counted "
                "alongside the curated databases.\n")
        f.write("- An AOP is a description of a plausible causal chain, not a "
                "measurement. Many carry no OECD endorsement. The status "
                "columns are kept and should be quoted when an AOP is cited.\n")
        f.write(f"- {n_match} stressor entries match this project's compounds. "
                f"If that number is small or zero, say so plainly: it means the "
                f"route this project assembled is not yet described as an AOP, "
                f"which is a finding about the literature, not a weakness in "
                f"the evidence.\n")

    if errors:
        with open("aopwiki_errors_v1.log", "w", encoding="utf-8") as f:
            f.write("\n".join(errors) + "\n")

    print(f"aops={n_aops} neuro={n_neuro} key_events={n_ke} stressors={n_st} "
          f"compound_matches={n_match} gene_overlap={n_overlap} errors={len(errors)}")
    print(f"  compound stressors: {[r['name'] for r in match_rows][:10]}")
    print(f"  GEO genes named in a nervous-system key event: {geo_hits}")


if __name__ == "__main__":
    main()
