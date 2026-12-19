"""Europe PMC literature evidence for the specific claims this report makes.

The brief asks for peer-reviewed or authoritative sources beyond the databases,
and rules out blogs and unsourced material. So instead of reading around the
topic, this script turns each claim the report will make into a structured
query, records how many indexed papers support it, and keeps the top articles
with their PMIDs. A claim with zero hits stays in the table with zero, which is
itself a result.

Outputs (../data):
  europepmc_claim_hits_v1.csv     one row per claim: query, hit count
  europepmc_articles_v1.csv       top articles per claim with identifiers
Logs (cwd):
  europepmc_log_v1.md, europepmc_errors_v1.log
"""

import csv
import json
import os
import time
from datetime import date
from urllib.parse import quote
from urllib.request import Request, urlopen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "data")
BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
UA = "Mozilla/5.0 (compatible; course-europepmc-query/1.0)"
TOP_N = 10
# Europe PMC answers slowly through this project's proxy (~20 s a query), so
# answered claims are cached. A rerun only re-asks the claims that failed, which
# keeps the script both reproducible and resumable.
CACHE = "europepmc_cache_v1.json"

PYRETHROIDS = ["permethrin", "deltamethrin", "bifenthrin", "prallethrin"]
SYNERGIST = "piperonyl butoxide"
CYPS = ["CYP3A4", "CYP2B6", "CYP2C9", "CYP2C19", "CYP2D6", "CYP1A2"]
# all 24 differentially expressed genes, so the database-coverage matrix in the
# report has a real value for every gene rather than a blank for the ones that
# happened not to be picked out
GEO_FOCUS = [
    "TMEM132A", "UTS2", "G0S2", "SLC12A5", "FOSB", "ID1", "KCNJ1", "NR4A2",
    "SCGB3A1", "SCN3B", "SEMA6B", "ENTPD3", "FOSL1", "EGR3", "DDN", "KLRF2",
    "RPL3L", "KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY",
]
PSYCH_OUTCOMES = [
    "depression", "major depressive disorder", "anxiety", "schizophrenia",
    "neurotoxicity", "cognitive impairment", "Parkinson disease",
]

errors = []
_last = 0.0


def load_cache():
    if os.path.exists(CACHE):
        with open(CACHE, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_cache(cache):
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f)


def get_json(url, tries=4):
    global _last
    for attempt in range(tries):
        wait = 0.5 - (time.monotonic() - _last)
        if wait > 0:
            time.sleep(wait)
        req = Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urlopen(req, timeout=90) as r:
                _last = time.monotonic()
                return json.loads(r.read().decode("utf-8", errors="replace"))
        except Exception as exc:
            _last = time.monotonic()
            if attempt == tries - 1:
                errors.append(f"{url}\t{type(exc).__name__}: {exc}")
                return None
            time.sleep(3 * (attempt + 1))
    return None


def build_claims():
    """Each claim is (claim_id, claim_group, human-readable claim, Europe PMC query)."""
    claims = []

    # 1. which CYP isoform clears which pyrethroid
    for p in PYRETHROIDS:
        for c in CYPS:
            claims.append((
                f"metabolism::{p}::{c}", "pyrethroid_CYP_metabolism",
                f"{p} is metabolised by {c}",
                f'("{p}") AND ("{c}") AND (metabolism OR metabolis* OR oxidation OR clearance)',
            ))

    # 2. the synergist mechanism
    for p in PYRETHROIDS:
        claims.append((
            f"synergy::{p}::PBO", "pyrethroid_synergist",
            f"piperonyl butoxide increases {p} toxicity or exposure",
            f'("{p}") AND ("{SYNERGIST}") AND (synerg* OR potentiat* OR inhibit*)',
        ))
    claims.append((
        "synergy::PBO::CYP_inhibition", "pyrethroid_synergist",
        "piperonyl butoxide inhibits cytochrome P450",
        f'("{SYNERGIST}") AND (CYP OR "cytochrome P450") AND (inhibit* OR inactivat*)',
    ))

    # 3. mixtures of pyrethroids
    claims.append((
        "mixture::pyrethroid_mixture_toxicity", "mixture_toxicity",
        "pyrethroid mixtures show greater than additive toxicity",
        '(pyrethroid) AND (mixture OR "co-exposure" OR combined) AND '
        '(synerg* OR "greater than additive" OR potentiat*)',
    ))
    claims.append((
        "mixture::pyrethroid_drug_interaction", "mixture_toxicity",
        "pyrethroid exposure interacts with drug metabolism",
        '(pyrethroid) AND ("drug interaction" OR "drug metabolism" OR '
        '"metabolic interaction") AND (CYP OR "cytochrome P450")',
    ))

    # 4. pyrethroid to neurological or psychiatric outcome
    for p in PYRETHROIDS + ["pyrethroid"]:
        for o in PSYCH_OUTCOMES:
            claims.append((
                f"outcome::{p}::{o}", "pyrethroid_outcome",
                f"{p} exposure is associated with {o}",
                f'("{p}") AND ("{o}")',
            ))

    # 5. gene to pyrethroid
    for g in GEO_FOCUS:
        claims.append((
            f"gene_chem::{g}::pyrethroid", "gene_pyrethroid",
            f"{g} expression responds to pyrethroid exposure",
            f'("{g}") AND (pyrethroid OR permethrin OR deltamethrin OR bifenthrin)',
        ))

    # 6. gene to psychiatric outcome
    for g in GEO_FOCUS:
        claims.append((
            f"gene_psych::{g}::depression", "gene_psychiatric",
            f"{g} is implicated in depression",
            f'("{g}") AND (depression OR "depressive disorder" OR antidepressant)',
        ))

    # 7. the pharmacogenomic variability claim
    for c in CYPS:
        claims.append((
            f"pgx::{c}::variability", "pharmacogenomic_variability",
            f"{c} genotype changes drug response or adverse effects",
            f'("{c}") AND (polymorphism OR genotype OR "poor metaboliser" OR '
            f'"poor metabolizer") AND ("adverse" OR "side effect" OR response)',
        ))

    # 8. the sodium channel initiating event
    claims.append((
        "mie::pyrethroid::VGSC", "molecular_initiating_event",
        "pyrethroids act on voltage-gated sodium channels",
        '(pyrethroid) AND ("voltage-gated sodium channel" OR "sodium channel") '
        'AND (gating OR prolong* OR modulat*)',
    ))
    claims.append((
        "mie::SCN3B::sodium_channel", "molecular_initiating_event",
        "SCN3B is a sodium channel beta subunit relevant to excitability",
        '("SCN3B") AND ("sodium channel") AND (excitability OR subunit)',
    ))
    return claims


def search(query, page_size):
    url = (f"{BASE}?query={quote(query)}&format=json&pageSize={page_size}"
           f"&resultType=lite&sort=CITED%20desc")
    return get_json(url)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    claims = build_claims()
    claim_rows, article_rows = [], []
    cache = load_cache()
    from_cache = 0

    for claim_id, group, text, query in claims:
        if claim_id in cache:
            data = cache[claim_id]
            from_cache += 1
        else:
            data = search(query, TOP_N)
            if data is not None:
                cache[claim_id] = data
                save_cache(cache)
        if data is None:
            claim_rows.append({
                "claim_id": claim_id, "claim_group": group, "claim": text,
                "query": query, "hit_count": "", "articles_kept": 0,
                "status": "request_failed",
            })
            continue
        res = (data.get("resultList") or {}).get("result") or []
        hit_count = data.get("hitCount", 0)
        claim_rows.append({
            "claim_id": claim_id, "claim_group": group, "claim": text,
            "query": query, "hit_count": hit_count, "articles_kept": len(res),
            "status": "ok" if hit_count else "no_hits",
        })
        for r in res:
            article_rows.append({
                "claim_id": claim_id,
                "claim_group": group,
                "pmid": r.get("pmid", ""),
                "pmcid": r.get("pmcid", ""),
                "doi": r.get("doi", ""),
                "title": (r.get("title") or "").replace("\n", " "),
                "journal": r.get("journalTitle") or ((r.get("journalInfo") or {}).get("journal") or {}).get("title", ""),
                "year": r.get("pubYear", ""),
                "cited_by_count": r.get("citedByCount", ""),
                "is_open_access": r.get("isOpenAccess", ""),
                "pub_type": "; ".join(r.get("pubTypeList", {}).get("pubType", []))
                             if isinstance(r.get("pubTypeList"), dict) else "",
                "source": r.get("source", ""),
            })
        print(f"{claim_id}\t{hit_count}")

    C_HEADER = ["claim_id", "claim_group", "claim", "query", "hit_count",
                "articles_kept", "status"]
    A_HEADER = ["claim_id", "claim_group", "pmid", "pmcid", "doi", "title",
                "journal", "year", "cited_by_count", "is_open_access", "pub_type", "source"]
    with open(os.path.join(OUT_DIR, "europepmc_claim_hits_v1.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=C_HEADER)
        w.writeheader()
        w.writerows(claim_rows)
    with open(os.path.join(OUT_DIR, "europepmc_articles_v1.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=A_HEADER)
        w.writeheader()
        w.writerows(article_rows)

    # self-checks
    failed = [r for r in claim_rows if r["status"] == "request_failed"]
    zero = [r for r in claim_rows if r["status"] == "no_hits"]
    no_id = [a for a in article_rows if not (a["pmid"] or a["pmcid"] or a["doi"])]
    by_group = {}
    for r in claim_rows:
        g = by_group.setdefault(r["claim_group"], {"claims": 0, "with_hits": 0, "total_hits": 0})
        g["claims"] += 1
        if isinstance(r["hit_count"], int) and r["hit_count"] > 0:
            g["with_hits"] += 1
            g["total_hits"] += r["hit_count"]

    with open("europepmc_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# Europe PMC literature evidence log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n- endpoint: {BASE}\n")
        f.write(f"- claims tested: {len(claim_rows)}\n")
        f.write(f"- answers served from `{CACHE}` rather than re-queried: {from_cache}\n")
        f.write(f"- claims with at least one indexed paper: "
                f"{sum(1 for r in claim_rows if isinstance(r['hit_count'], int) and r['hit_count'] > 0)}\n")
        f.write(f"- claims with zero hits: {len(zero)}\n")
        f.write(f"- articles kept (top {TOP_N} per claim by citation count): {len(article_rows)}\n\n")
        f.write("## By claim group\n\n| Group | Claims | With hits | Total hits |\n|---|---|---|---|\n")
        for g, v in by_group.items():
            f.write(f"| {g} | {v['claims']} | {v['with_hits']} | {v['total_hits']} |\n")
        f.write("\n## Claims with zero hits\n\n")
        if zero:
            for r in zero:
                f.write(f"- {r['claim']}\n")
        else:
            f.write("None.\n")
        f.write("\n## Self-check\n\n| Check | Result | Value |\n|---|---|---|\n")
        f.write(f"| all requests succeeded | {'PASS' if not failed else 'FAIL'} | {len(failed)} failed |\n")
        f.write(f"| every article has an identifier | {'PASS' if not no_id else 'CHECK'} | "
                f"{len(no_id)} without pmid/pmcid/doi |\n")
        f.write(f"| articles_kept <= {TOP_N} per claim | "
                f"{'PASS' if all(r['articles_kept'] <= TOP_N for r in claim_rows) else 'FAIL'} | ok |\n")
        if errors:
            f.write(f"\n## Errors\n\n{len(errors)} request(s) failed; see europepmc_errors_v1.log\n")

    if errors:
        with open("europepmc_errors_v1.log", "w", encoding="utf-8") as f:
            f.write("\n".join(errors))

    print(f"\nclaims={len(claim_rows)} articles={len(article_rows)} "
          f"zero_hit={len(zero)} errors={len(errors)}")


if __name__ == "__main__":
    main()
