"""GWAS Catalog gene-trait associations (EBI, API v2).

Gene-side only. A trait-side pass (drug-response traits such as "response to
citalopram") was attempted and dropped: GWAS Catalog API v2 exposes no working
free-text trait search (/search, /efotraits and /studies/search all return 404
or 500, and /studies?query= is ignored), so any trait-side table would have had
to be assembled by guessing EFO ids. The pharmacogenomic drug-response layer is
taken from CPIC and PharmGKB instead, which curate it directly.

Outputs (../data):
  gwas_gene_associations_v1.csv
  gwas_psychiatric_associations_v1.csv   (psychiatric/neuro traits only)
Logs (cwd):
  gwas_catalog_log_v1.md, gwas_catalog_errors_v1.log
"""

import csv
import json
import os
import re
import time
from datetime import date
from urllib.parse import quote
from urllib.request import Request, urlopen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(HERE, "..", "data")
BASE = "https://www.ebi.ac.uk/gwas/api/v2"
UA = "Mozilla/5.0 (compatible; course-gwas-query/1.0)"
PAGE = 100

GEO_GENES = [
    "TMEM132A", "UTS2", "G0S2", "SLC12A5", "FOSB", "ID1", "KCNJ1", "NR4A2",
    "SCGB3A1", "SCN3B", "SEMA6B", "ENTPD3", "FOSL1", "EGR3", "DDN", "KLRF2",
    "RPL3L", "KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY",
]
ADME_GENES = [
    "NR1I2", "NR1I3", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C9", "CYP2C19",
    "CYP2D6", "CYP1A2", "CES1", "CES2", "ABCB1",
]
NEIGHBOUR_GENES = ["TH", "SLC6A3", "PITX3", "JUN", "JUNB", "EGR1", "FOS", "SCN2A", "SCN9A"]

GENES = ([(g, "GEO_24") for g in GEO_GENES]
         + [(g, "ADME_panel") for g in ADME_GENES]
         + [(g, "STRING_neighbour") for g in NEIGHBOUR_GENES])

PSYCH_TERMS = [
    "depress", "schizophren", "bipolar", "anxiet", "psychiatric", "psychos",
    "suicid", "mood", "attention deficit", "autism", "substance", "addict",
    "alcohol", "cocaine", "opioid", "cannabis", "nicotine", "smoking",
    "neurotic", "insomnia", "sleep", "antidepress", "citalopram", "escitalopram",
    "sertraline", "fluoxetine", "antipsychotic", "haloperidol", "clozapine",
    "parkinson", "epilep", "seizure", "neurodegener", "cognit", "intelligence",
    "well-being", "mental", "brain",
]
PSYCH_RE = re.compile("|".join(re.escape(t) for t in PSYCH_TERMS), re.IGNORECASE)

HEADER = [
    "query", "query_type", "gene_group", "accession_id", "pubmed_id", "author",
    "publication_date", "trait_name", "efo_trait_ids", "efo_trait_labels",
    "mapped_genes", "risk_allele", "risk_frequency", "p_value", "p_value_mantissa",
    "p_value_exponent", "p_value_annotation", "beta_or_or", "ci", "location",
]

errors = []
_last = 0.0


def get_json(url):
    global _last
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
        errors.append(f"{url}\t{type(exc).__name__}: {exc}")
        return None


def compose_p(mantissa, exponent):
    """GWAS Catalog splits p into mantissa and exponent; keep both and a string form."""
    if mantissa in (None, "") or exponent in (None, ""):
        return ""
    return f"{mantissa}e{exponent}"


def flatten(assoc, query, query_type, gene_group):
    efo = assoc.get("efoTraits") or []
    allele = assoc.get("riskAllele") or []
    return {
        "query": query,
        "query_type": query_type,
        "gene_group": gene_group,
        "accession_id": assoc.get("accessionId", ""),
        "pubmed_id": assoc.get("pubmedId", ""),
        "author": assoc.get("author", ""),
        "publication_date": assoc.get("publicationDate", ""),
        "trait_name": "; ".join(assoc.get("traitName") or []),
        "efo_trait_ids": "; ".join(t.get("key", "") for t in efo),
        "efo_trait_labels": "; ".join(t.get("label", "") for t in efo),
        "mapped_genes": "; ".join(assoc.get("mappedGenes") or []),
        "risk_allele": "; ".join(a.get("label", "") for a in allele),
        "risk_frequency": assoc.get("riskFrequency", ""),
        "p_value": compose_p(assoc.get("pValue"), assoc.get("pValueExponent")),
        "p_value_mantissa": assoc.get("pValue", ""),
        "p_value_exponent": assoc.get("pValueExponent", ""),
        "p_value_annotation": assoc.get("pValueAnnotation", ""),
        "beta_or_or": assoc.get("beta") or assoc.get("orPerCopyNum") or "",
        "ci": assoc.get("ci", ""),
        "location": "; ".join(assoc.get("locations") or []),
    }


def fetch_paged(url_tmpl, query, query_type, gene_group):
    rows, page = [], 0
    while True:
        data = get_json(url_tmpl.format(page=page, size=PAGE))
        if data is None:
            break
        assocs = (data.get("_embedded") or {}).get("associations") or []
        for a in assocs:
            rows.append(flatten(a, query, query_type, gene_group))
        meta = data.get("page") or {}
        if page + 1 >= meta.get("totalPages", 0) or not assocs:
            break
        page += 1
        if page > 50:  # hard stop
            break
    return rows


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEADER)
        w.writeheader()
        w.writerows(rows)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    gene_rows, per_gene = [], {}
    for symbol, group in GENES:
        tmpl = f"{BASE}/genes/{quote(symbol)}/associations?page={{page}}&size={{size}}"
        rows = fetch_paged(tmpl, symbol, "gene", group)
        per_gene[symbol] = len(rows)
        gene_rows.extend(rows)
        print(f"gene {symbol}\t{group}\t{len(rows)}")

    write_csv(os.path.join(OUT_DIR, "gwas_gene_associations_v1.csv"), gene_rows)

    psych = [r for r in gene_rows
             if PSYCH_RE.search(r["trait_name"]) or PSYCH_RE.search(r["efo_trait_labels"])]
    write_csv(os.path.join(OUT_DIR, "gwas_psychiatric_associations_v1.csv"), psych)

    # self-checks
    no_acc = [r for r in gene_rows if not r["accession_id"]]
    bad_p = [r for r in gene_rows
             if r["p_value_exponent"] not in ("", None) and not str(r["p_value_exponent"]).lstrip("-").isdigit()]
    gw_sig = [r for r in gene_rows
              if str(r["p_value_exponent"]).lstrip("-").isdigit() and int(r["p_value_exponent"]) <= -8]
    psych_genes = sorted({r["query"] for r in psych})

    with open("gwas_catalog_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# GWAS Catalog query log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n- endpoint: {BASE}\n")
        f.write(f"- genes queried: {len(GENES)}\n")
        f.write(f"- gene-side rows: {len(gene_rows)}\n")
        f.write(f"- psychiatric/neuro rows: {len(psych)} over {len(psych_genes)} genes "
                f"({', '.join(psych_genes) if psych_genes else 'none'})\n")
        f.write(f"- genome-wide significant rows (p exponent <= -8): {len(gw_sig)}\n")
        f.write("- trait-side pass: not run. GWAS Catalog API v2 has no working free-text "
                "trait search (/search 404, /efotraits 404, /efotraits/{id}/associations 500, "
                "/studies?query= ignored). Drug-response pharmacogenomics comes from "
                "CPIC/PharmGKB instead.\n\n")
        f.write("## Self-check\n\n| Check | Result | Value |\n|---|---|---|\n")
        f.write(f"| accession id present | {'PASS' if not no_acc else 'FAIL'} | {len(no_acc)} missing |\n")
        f.write(f"| p exponent integer | {'PASS' if not bad_p else 'FAIL'} | {len(bad_p)} bad |\n")
        f.write(f"| genes with >=1 row | CHECK | {sum(1 for v in per_gene.values() if v)}/{len(per_gene)} |\n\n")
        f.write("## Rows per gene\n\n| Gene | Rows |\n|---|---|\n")
        for g, n in per_gene.items():
            f.write(f"| {g} | {n} |\n")
        if errors:
            f.write(f"\n## Errors\n\n{len(errors)} request(s) failed; see gwas_catalog_errors_v1.log\n")

    if errors:
        with open("gwas_catalog_errors_v1.log", "w", encoding="utf-8") as f:
            f.write("\n".join(errors))

    print(f"\ngene_rows={len(gene_rows)} psych={len(psych)} errors={len(errors)}")


if __name__ == "__main__":
    main()
