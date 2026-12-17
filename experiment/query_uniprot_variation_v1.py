"""UniProt protein records and natural variants via the EBI Proteins API.

Purpose: the interindividual-variability layer. For each drug-metabolising enzyme
and transporter in the ADME panel, and for the protein-coding GEO genes, we pull
every annotated natural variant with its consequence, clinical significance and
population frequency. Frequency is what turns "this enzyme matters" into
"this fraction of people carry a different version of it".

Outputs (../data):
  uniprot_proteins_v1.csv          one row per gene: accession, name, length, function
  uniprot_variants_v1.csv          one row per variant
  uniprot_variant_frequencies_v1.csv  one row per (variant, population, source)
Logs (cwd):
  uniprot_variation_log_v1.md, uniprot_variation_errors_v1.log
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
BASE = "https://www.ebi.ac.uk/proteins/api"
UA = "Mozilla/5.0 (compatible; course-uniprot-query/1.0)"

ADME_GENES = [
    "NR1I2", "NR1I3", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C9", "CYP2C19",
    "CYP2D6", "CYP1A2", "CES1", "CES2", "ABCB1",
]
# protein-coding genes from the GEO 24 (pseudogenes/ncRNA have no UniProt entry)
GEO_PROTEIN_GENES = [
    "TMEM132A", "UTS2", "G0S2", "SLC12A5", "FOSB", "ID1", "KCNJ1", "NR4A2",
    "SCGB3A1", "SCN3B", "SEMA6B", "ENTPD3", "FOSL1", "EGR3", "DDN", "KLRF2",
    "RPL3L", "KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY",
]
GENES = [(g, "ADME_panel") for g in ADME_GENES] + [(g, "GEO_24") for g in GEO_PROTEIN_GENES]

errors = []
_last = 0.0


def get_json(url):
    global _last
    wait = 0.6 - (time.monotonic() - _last)
    if wait > 0:
        time.sleep(wait)
    req = Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    try:
        with urlopen(req, timeout=120) as r:
            _last = time.monotonic()
            return json.loads(r.read().decode("utf-8", errors="replace"))
    except Exception as exc:
        _last = time.monotonic()
        errors.append(f"{url}\t{type(exc).__name__}: {exc}")
        return None


def pick_accession(gene):
    """Reviewed (Swiss-Prot) human entry whose gene name matches exactly."""
    url = (f"{BASE}/proteins?gene={quote(gene)}&taxid=9606&reviewed=true"
           f"&size=20&format=json")
    data = get_json(url)
    if not data:
        return None
    # drop isoform records (accession carries a "-n" suffix); we want the canonical entry
    data = [e for e in data if "-" not in (e.get("accession") or "")] or data
    exact = []
    for entry in data:
        names = []
        for g in entry.get("gene", []) or []:
            nm = (g.get("name") or {}).get("value")
            if nm:
                names.append(nm.upper())
        if gene.upper() in names:
            exact.append(entry)
    chosen = (exact or data)[0]
    return chosen


def protein_row(gene, group, entry):
    acc = entry.get("accession", "")
    seq = (entry.get("sequence") or {}).get("sequence", "")
    rec = ((entry.get("protein") or {}).get("recommendedName") or {})
    pname = ((rec.get("fullName") or {}).get("value", ""))
    func = ""
    for c in entry.get("comments", []) or []:
        if c.get("type") == "FUNCTION":
            texts = c.get("text") or []
            if texts:
                func = (texts[0].get("value") or "").replace("\n", " ")
            break
    gene_names = []
    for g in entry.get("gene", []) or []:
        nm = (g.get("name") or {}).get("value")
        if nm:
            gene_names.append(nm)
    return {
        "query_gene": gene,
        "gene_group": group,
        "accession": acc,
        "entry_name": entry.get("id", ""),
        "uniprot_gene_names": "; ".join(gene_names),
        "protein_name": pname,
        "sequence_length": len(seq),
        "function_summary": func[:1000],
        "exact_gene_match": "yes" if gene.upper() in [n.upper() for n in gene_names] else "no",
    }


def variant_rows(gene, group, accession):
    data = get_json(f"{BASE}/variation?accession={quote(accession)}")
    if not data:
        return [], []
    vrows, frows = [], []
    for entry in data:
        for f in entry.get("features", []) or []:
            if f.get("type") != "VARIANT":
                continue
            xrefs = f.get("xrefs") or []
            rsids = sorted({x.get("id", "") for x in xrefs
                            if str(x.get("id", "")).startswith("rs")})
            pmids = sorted({(e.get("source") or {}).get("id", "")
                            for e in f.get("evidences") or []
                            if (e.get("source") or {}).get("name") == "pubmed"})
            loc = (f.get("locations") or [{}])[0].get("loc", "")
            descs = "; ".join((d.get("value") or "") for d in f.get("descriptions") or [])
            vid = f.get("ftId") or (rsids[0] if rsids else f"{accession}:{f.get('begin')}")
            vrows.append({
                "query_gene": gene,
                "gene_group": group,
                "accession": accession,
                "variant_id": vid,
                "ft_id": f.get("ftId", ""),
                "rsids": "; ".join(rsids),
                "position": f.get("begin", ""),
                "wild_type": f.get("wildType", ""),
                "mutated_type": f.get("mutatedType") or f.get("alternativeSequence", ""),
                "protein_change": loc,
                "consequence_type": f.get("consequenceType", ""),
                "clinical_significances": "; ".join(
                    f"{c.get('type','')}({c.get('sources') and ','.join(c['sources']) or ''})"
                    for c in f.get("clinicalSignificances") or []),
                "association": "; ".join(
                    (a.get("name") or "") for a in f.get("association") or []),
                "source_type": f.get("sourceType", ""),
                "somatic_status": f.get("somaticStatus", ""),
                "genomic_location": "; ".join(f.get("genomicLocation") or []),
                "cytogenetic_band": f.get("cytogeneticBand", ""),
                "descriptions": descs[:500],
                "pubmed_ids": "; ".join(p for p in pmids if p),
                "n_population_frequencies": len(f.get("populationFrequencies") or []),
            })
            for pf in f.get("populationFrequencies") or []:
                frows.append({
                    "query_gene": gene,
                    "accession": accession,
                    "variant_id": vid,
                    "rsids": "; ".join(rsids),
                    "protein_change": loc,
                    "population_name": pf.get("populationName", ""),
                    "frequency": pf.get("frequency", ""),
                    "source": pf.get("source", ""),
                })
    return vrows, frows


def write_csv(path, rows, header):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)


P_HEADER = ["query_gene", "gene_group", "accession", "entry_name", "uniprot_gene_names",
            "protein_name", "sequence_length", "function_summary", "exact_gene_match"]
V_HEADER = ["query_gene", "gene_group", "accession", "variant_id", "ft_id", "rsids",
            "position", "wild_type", "mutated_type", "protein_change", "consequence_type",
            "clinical_significances", "association", "source_type", "somatic_status",
            "genomic_location", "cytogenetic_band", "descriptions", "pubmed_ids",
            "n_population_frequencies"]
F_HEADER = ["query_gene", "accession", "variant_id", "rsids", "protein_change",
            "population_name", "frequency", "source"]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    proteins, variants, freqs = [], [], []
    not_found, per_gene = [], {}

    for gene, group in GENES:
        entry = pick_accession(gene)
        if not entry:
            not_found.append(gene)
            per_gene[gene] = 0
            print(f"{gene}\t{group}\tNOT FOUND")
            continue
        prow = protein_row(gene, group, entry)
        proteins.append(prow)
        v, fr = variant_rows(gene, group, prow["accession"])
        variants.extend(v)
        freqs.extend(fr)
        per_gene[gene] = len(v)
        print(f"{gene}\t{group}\t{prow['accession']}\t{len(v)} variants\t{len(fr)} freq rows")

    write_csv(os.path.join(OUT_DIR, "uniprot_proteins_v1.csv"), proteins, P_HEADER)
    write_csv(os.path.join(OUT_DIR, "uniprot_variants_v1.csv"), variants, V_HEADER)
    write_csv(os.path.join(OUT_DIR, "uniprot_variant_frequencies_v1.csv"), freqs, F_HEADER)

    # self-checks
    bad_acc = [p for p in proteins if not p["accession"].strip()]
    inexact = [p["query_gene"] for p in proteins if p["exact_gene_match"] == "no"]
    bad_freq = [r for r in freqs
                if not (isinstance(r["frequency"], (int, float)) and 0 <= r["frequency"] <= 1)]
    freq_ids = {r["variant_id"] for r in freqs}
    declared = sum(v["n_population_frequencies"] for v in variants)
    clin = [v for v in variants if v["clinical_significances"]]

    with open("uniprot_variation_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# UniProt variation query log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n- endpoint: {BASE}\n")
        f.write("- filter: reviewed (Swiss-Prot) human entries only\n")
        f.write(f"- genes queried: {len(GENES)}; resolved: {len(proteins)}; "
                f"not found: {len(not_found)}"
                f"{' (' + ', '.join(not_found) + ')' if not_found else ''}\n")
        f.write(f"- variants: {len(variants)}\n")
        f.write(f"- variants carrying a clinical significance: {len(clin)}\n")
        f.write(f"- population-frequency rows: {len(freqs)} over {len(freq_ids)} variants\n\n")
        f.write("## Self-check\n\n| Check | Result | Value |\n|---|---|---|\n")
        f.write(f"| accession present | {'PASS' if not bad_acc else 'FAIL'} | {len(bad_acc)} missing |\n")
        f.write(f"| gene name matches query exactly | {'PASS' if not inexact else 'CHECK'} | "
                f"{len(inexact)} inexact{': ' + ', '.join(inexact) if inexact else ''} |\n")
        f.write(f"| frequency within 0-1 | {'PASS' if not bad_freq else 'FAIL'} | {len(bad_freq)} out of range |\n")
        f.write(f"| frequency rows = declared count | "
                f"{'PASS' if len(freqs) == declared else 'FAIL'} | {len(freqs)} vs {declared} |\n\n")
        f.write("## Variants per gene\n\n| Gene | Variants |\n|---|---|\n")
        for g, n in per_gene.items():
            f.write(f"| {g} | {n} |\n")
        if errors:
            f.write(f"\n## Errors\n\n{len(errors)} request(s) failed; see uniprot_variation_errors_v1.log\n")

    if errors:
        with open("uniprot_variation_errors_v1.log", "w", encoding="utf-8") as f:
            f.write("\n".join(errors))

    print(f"\nproteins={len(proteins)} variants={len(variants)} freq_rows={len(freqs)} errors={len(errors)}")


if __name__ == "__main__":
    main()
