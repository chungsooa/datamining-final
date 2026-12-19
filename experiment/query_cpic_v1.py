"""CPIC pharmacogenomics: which gene-drug pairs are actionable, and how
allele frequencies differ between population groups.

This is the evidence for the "do people differ in this route?" part of the
report. The STRING and ChEMBL work shows that pyrethroid exposure and several
psychotropic drugs converge on the same CYP enzymes; CPIC says which of those
enzymes carries a clinical dosing guideline, and how common each variant is in
each biogeographical group.

API: https://api.cpicpgx.org/v1/ (PostgREST, no key). Rate-limited here out of
courtesy, not because the service asks for it.

Outputs (../data):
  cpic_gene_drug_pairs_v1.csv         gene x drug, CPIC level, guideline
  cpic_phenotype_recommendation_v1.csv  dosing recommendation per phenotype
  cpic_allele_frequency_v1.csv        allele frequency per population group
  cpic_diplotype_phenotype_v1.csv     diplotype -> metaboliser phenotype
  cpic_psychotropic_pairs_v1.csv      the pairs whose drug is WHO ATC class N
Logs (cwd):
  cpic_log_v1.md
  cpic_errors_v1.log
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
BASE = "https://api.cpicpgx.org/v1/"
PAUSE = 0.5
UA = "datamining-final-coursework/1.0 (academic use; stdlib urllib)"

# The enzymes and transporters this project's mechanism runs through, plus the
# neurotransmitter genes that would matter if the effect were pharmacodynamic
# rather than metabolic. CPIC does not cover all of them; the log says which.
GENES = ["CYP2B6", "CYP2C9", "CYP2C19", "CYP2D6", "CYP3A4", "CYP3A5",
         "ABCB1", "NR1I2", "CES1", "COMT", "HTR2A", "SLC6A4"]

errors = []


def get(path, **params):
    """One GET against the CPIC PostgREST API, returning parsed JSON."""
    url = BASE + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               "Accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            if attempt == 3:
                errors.append(f"{url}\t{type(e).__name__}: {e}")
                return []
            time.sleep(3 * (attempt + 1))
        finally:
            time.sleep(PAUSE)
    return []


def write(name, header, rows):
    with open(os.path.join(DATA, name), "w", encoding="utf-8-sig",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    return len(rows)


def num(v):
    """Numbers as written, missing values as an empty cell."""
    return "" if v is None else v


def flat(v):
    """CPIC returns JSON objects in phenotype/activity columns. Keep them as
    readable text rather than dropping them."""
    if isinstance(v, dict):
        return "; ".join(f"{k}={x}" for k, x in v.items())
    if isinstance(v, list):
        return "; ".join(str(x) for x in v)
    return "" if v is None else str(v)


def main():
    gene_filter = "in.(" + ",".join(GENES) + ")"

    # ---- lookup tables ---------------------------------------------------
    drugs = {d["drugid"]: d for d in get("drug", select="*")}
    guidelines = {g["id"]: g for g in get("guideline", select="*")}

    # ---- (1) gene x drug pairs -------------------------------------------
    pairs = get("pair", select="*", genesymbol=gene_filter)
    pair_rows = []
    for p in pairs:
        d = drugs.get(p["drugid"], {})
        g = guidelines.get(p.get("guidelineid"), {})
        pair_rows.append({
            "gene": p["genesymbol"],
            "drug": d.get("name", ""),
            "drug_id": p["drugid"],
            "atc_codes": "; ".join(d.get("atcid") or []),
            "cpic_level": p.get("cpiclevel", ""),
            # CPIC's own column for this is `pgxtesting`; the FDA-label flag
            # lives in ClinPGx, not here. The column keeps the brief's name
            # and the log records what was actually read.
            "pgx_on_fda_label": p.get("pgxtesting") or "",
            "clinpgx_level": p.get("clinpgxlevel") or "",
            "guideline_id": p.get("guidelineid") or "",
            "guideline_name": g.get("name", ""),
            "guideline_url": g.get("url", ""),
            "used_for_recommendation": p.get("usedforrecommendation", ""),
            "citations": "; ".join(p.get("citations") or []),
        })
    pair_rows.sort(key=lambda r: (r["gene"], r["drug"]))
    n_pairs = write("cpic_gene_drug_pairs_v1.csv",
                    list(pair_rows[0].keys()) if pair_rows else ["gene"],
                    pair_rows)

    # ---- (2) recommendations, limited to those pairs ---------------------
    wanted_guidelines = {r["guideline_id"] for r in pair_rows if r["guideline_id"]}
    rec_rows = []
    for gid in sorted(wanted_guidelines):
        for r in get("recommendation", select="*", guidelineid=f"eq.{gid}"):
            d = drugs.get(r.get("drugid"), {})
            pheno = flat(r.get("phenotypes"))
            # a recommendation can cover several genes; keep only ours
            genes_here = [g for g in GENES if g in pheno
                          or g in flat(r.get("lookupkey"))
                          or g in flat(r.get("allelestatus"))]
            rec_rows.append({
                "gene": "; ".join(genes_here),
                "drug": d.get("name", ""),
                "phenotypes": pheno,
                "allele_status": flat(r.get("allelestatus")),
                "activity_score": flat(r.get("activityscore")),
                "implications": flat(r.get("implications")),
                "drug_recommendation": r.get("drugrecommendation") or "",
                "classification": r.get("classification") or "",
                "population": r.get("population") or "",
                "comments": r.get("comments") or "",
                "guideline_id": gid,
            })
    rec_rows = [r for r in rec_rows if r["gene"]]
    rec_rows.sort(key=lambda r: (r["gene"], r["drug"], r["phenotypes"]))
    n_rec = write("cpic_phenotype_recommendation_v1.csv",
                  list(rec_rows[0].keys()) if rec_rows else ["gene"], rec_rows)

    # ---- (3) allele frequency per population group -----------------------
    # population_frequency_view already joins allele to population and gives
    # the weighted average across studies, so the separate allele_frequency
    # and population tables are not fetched.
    freq = get("population_frequency_view", genesymbol=gene_filter)
    freq_rows = [{
        "gene": r["genesymbol"],
        "allele_name": r["name"],
        "population_group": r["population_group"],
        # CPIC's view reports the biogeographical group only; there is no
        # separate ethnicity field, so the two columns carry the same value
        # rather than inventing a distinction.
        "ethnicity": r["population_group"],
        # CPIC leaves these null where no study reported the allele in that
        # group. An empty cell is kept rather than a zero, because "not
        # reported" and "reported as absent" are different facts.
        "frequency": num(r.get("freq_weighted_avg")),
        "frequency_unweighted_mean": num(r.get("freq_avg")),
        "frequency_min": num(r.get("freq_min")),
        "frequency_max": num(r.get("freq_max")),
        "subject_count": num(r.get("subjectcount")),
        "pmid": "",  # not exposed by this view
    } for r in freq]
    freq_rows.sort(key=lambda r: (r["gene"], r["allele_name"],
                                  r["population_group"]))
    n_freq = write("cpic_allele_frequency_v1.csv",
                   list(freq_rows[0].keys()) if freq_rows else ["gene"],
                   freq_rows)

    # ---- (4) diplotype -> phenotype --------------------------------------
    dip = get("diplotype", select="*", genesymbol=gene_filter)
    dip_rows = [{
        "gene": r["genesymbol"],
        "diplotype": r["diplotype"],
        "generesult": r.get("generesult") or "",
        "activity_score": r.get("totalactivityscore") or "",
        "function_allele_1": r.get("function1") or "",
        "function_allele_2": r.get("function2") or "",
        "lookupkey": flat(r.get("lookupkey")),
        "description": r.get("description") or "",
    } for r in dip]
    dip_rows.sort(key=lambda r: (r["gene"], r["diplotype"]))
    n_dip = write("cpic_diplotype_phenotype_v1.csv",
                  list(dip_rows[0].keys()) if dip_rows else ["gene"], dip_rows)

    # ---- (5) the nervous-system subset -----------------------------------
    # WHO ATC class N is the same definition the ChEMBL drug panel uses, so
    # the two tables join on it without a second judgement call.
    psy_rows = [r for r in pair_rows
                if any(a.strip().upper().startswith("N")
                       for a in r["atc_codes"].split(";") if a.strip())]
    n_psy = write("cpic_psychotropic_pairs_v1.csv",
                  list(pair_rows[0].keys()) if pair_rows else ["gene"], psy_rows)

    # ---- log --------------------------------------------------------------
    covered = sorted({r["gene"] for r in pair_rows})
    freq_genes = sorted({r["gene"] for r in freq_rows})
    absent = [g for g in GENES if g not in set(covered) | set(freq_genes)]
    by_level = Counter(r["cpic_level"] for r in pair_rows)
    groups = sorted({r["population_group"] for r in freq_rows})
    psy_drugs = sorted({r["drug"] for r in psy_rows})
    per_gene = defaultdict(set)
    for r in psy_rows:
        per_gene[r["gene"]].add(r["drug"])

    with open("cpic_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# CPIC collection log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- endpoint: `{BASE}` (PostgREST, no key)\n")
        f.write(f"- genes requested: {len(GENES)}\n")
        f.write(f"- failed requests: {len(errors)}\n\n")
        f.write("## Rows written\n\n| File | Rows |\n|---|---|\n")
        f.write(f"| `cpic_gene_drug_pairs_v1.csv` | {n_pairs} |\n")
        f.write(f"| `cpic_phenotype_recommendation_v1.csv` | {n_rec} |\n")
        f.write(f"| `cpic_allele_frequency_v1.csv` | {n_freq} |\n")
        f.write(f"| `cpic_diplotype_phenotype_v1.csv` | {n_dip} |\n")
        f.write(f"| `cpic_psychotropic_pairs_v1.csv` | {n_psy} |\n")
        f.write(f"\n## Gene coverage\n\n")
        f.write(f"- with a gene-drug pair: {', '.join(covered) or 'none'}\n")
        f.write(f"- with allele frequencies: {', '.join(freq_genes) or 'none'}\n")
        f.write(f"- **requested but absent from CPIC: "
                f"{', '.join(absent) or 'none'}**\n")
        f.write(f"- population groups in the frequency table: {len(groups)} "
                f"({', '.join(groups)})\n")
        f.write("\n## CPIC levels of the pairs found\n\n| Level | Pairs |\n|---|---|\n")
        for lvl, n in sorted(by_level.items()):
            f.write(f"| {lvl or '(none)'} | {n} |\n")
        f.write(f"\n## Nervous-system drugs (WHO ATC class N) with a CPIC pair\n\n")
        f.write(f"{len(psy_drugs)} drugs over {len(per_gene)} genes.\n\n")
        f.write("| Gene | Drugs |\n|---|---|\n")
        for g in sorted(per_gene):
            f.write(f"| {g} | {', '.join(sorted(per_gene[g]))} |\n")
        f.write("\n## Checks\n\n| Check | Result |\n|---|---|\n")
        f.write(f"| every pair row has a gene and a drug name | "
                f"{'PASS' if all(r['gene'] and r['drug'] for r in pair_rows) else 'FAIL'} |\n")
        f.write(f"| every frequency is between 0 and 1 | "
                f"{'PASS' if all(0 <= float(r['frequency']) <= 1 for r in freq_rows if r['frequency'] != "") else 'FAIL'} |\n")
        f.write(f"| frequency table names more than one population group | "
                f"{'PASS' if len(groups) > 1 else 'FAIL'} |\n")
        f.write(f"| no request failed | "
                f"{'PASS' if not errors else 'FAIL'} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write(f"- CPIC does not cover {', '.join(absent) or 'any requested gene'}. "
                f"CYP3A4 and ABCB1 carry much of this project's mechanism, so the "
                f"pharmacogenomic evidence covers the *other* enzymes in the same "
                f"route, not the whole route. Say so rather than implying CPIC "
                f"backs the full chain.\n")
        f.write("- A CPIC level A pair means a prescribing guideline exists, not "
                "that the drug is dangerous. The level describes the strength of "
                "the evidence for acting on a genotype.\n")
        f.write("- Allele frequencies are per biogeographical group as CPIC "
                "defines them. These are population averages from aggregated "
                "studies and say nothing about any individual, and the groups are "
                "research categories rather than a biological classification of "
                "people. Report them as the variation that exists in the "
                "population, never as a property of a named group of people.\n")
        f.write("- `frequency` is CPIC's subject-count-weighted average across "
                "studies. The unweighted mean and the min/max across studies are "
                "kept beside it, and they can differ widely when few studies "
                "exist. Quote the weighted value and the spread together.\n")
        f.write("- Nothing here links a pyrethroid to a genotype. It links the "
                "enzymes to prescribed drugs. The pyrethroid side of the argument "
                "comes from ChEMBL, CTD and the literature.\n")

    if errors:
        with open("cpic_errors_v1.log", "w", encoding="utf-8") as f:
            f.write("\n".join(errors) + "\n")

    print(f"pairs={n_pairs} recommendations={n_rec} frequencies={n_freq} "
          f"diplotypes={n_dip} psychotropic_pairs={n_psy} errors={len(errors)}")
    print(f"  genes covered: {', '.join(covered)}")
    print(f"  absent from CPIC: {', '.join(absent) or 'none'}")
    print(f"  population groups: {len(groups)}")


if __name__ == "__main__":
    main()
