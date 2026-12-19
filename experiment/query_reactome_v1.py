"""Reactome pathway enrichment for the gene sets this project works with.

Why this is worth doing after Enrichr. The earlier Enrichr run gave pathways
that ranked highly but whose adjusted p-values were not significant, so the
report could only say the ranking was suggestive. Reactome's analysis service
runs its own over-representation test with FDR correction, which is a second,
independent answer to the same question rather than a restatement.

API: https://reactome.org/AnalysisService/ (no key). Gene symbols are posted
as plain text; `projection` maps them to human Reactome entities.

Gene sets analysed:
  geo_24_all        every differentially expressed gene from GSE251778
  geo_17_nonY       the same set without the Y-linked genes, which track sex
  adme_panel        the receptors, enzymes and transporter of the clearance route
  string_neighbour  the STRING neighbours that motivated the route

Outputs (../data):
  reactome_enrichment_{set}_v1.csv   one row per pathway
  reactome_pathway_hierarchy_v1.csv  parent of each significant pathway
Logs (cwd):
  reactome_log_v1.md
  reactome_errors_v1.log
"""

import csv
import json
import os
import time
import urllib.error
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
ANALYSIS = "https://reactome.org/AnalysisService/"
CONTENT = "https://reactome.org/ContentService/"
PAUSE = 1.0
UA = "datamining-final-coursework/1.0 (academic use; stdlib urllib)"
FDR_CUTOFF = 0.05

errors = []


def read_csv(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def post(url, body):
    req = urllib.request.Request(
        url, data=body.encode("utf-8"),
        headers={"User-Agent": UA, "Content-Type": "text/plain",
                 "Accept": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            if attempt == 3:
                errors.append(f"POST {url}\t{type(e).__name__}: {e}")
                return None
            time.sleep(3 * (attempt + 1))
        finally:
            time.sleep(PAUSE)
    return None


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
        errors.append(f"GET {url}\t{type(e).__name__}: {e}")
        return None
    finally:
        time.sleep(PAUSE)


def main():
    # The canonical differentially expressed set is the 24 symbols in the
    # evidence table. `union_gene_ids_v1.csv` is the identifier-resolution
    # worksheet and holds 77 rows including unresolved ones, so submitting it
    # would send symbols that were never in the result.
    geo24 = [r["symbol"] for r in read_csv("gene_evidence_table_v3.csv")
             if r.get("symbol")]
    if not geo24:
        geo24 = sorted({r["symbol"] for r in read_csv("union_gene_ids_v1.csv")
                        if r.get("symbol") and r.get("failure_type") == "resolved"})
    y_linked = {"KDM5D", "DDX3Y", "ZFY", "USP9Y", "RPS4Y1", "UTY", "EIF1AY"}
    geo17 = [g for g in geo24 if g not in y_linked]
    adme = ["NR1I2", "NR1I3", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C9",
            "CYP2C19", "CYP2D6", "CYP1A2", "CES1", "CES2", "ABCB1"]
    neighbour = ["TH", "SLC6A3", "PITX3", "JUN", "JUNB", "EGR1", "FOS",
                 "SCN2A", "SCN9A"]

    sets = {"geo_24_all": geo24, "geo_17_nonY": geo17,
            "adme_panel": adme, "string_neighbour": neighbour}

    summary, all_sig = {}, []
    for name, genes in sets.items():
        res = post(ANALYSIS + "identifiers/projection?species=Homo%20sapiens"
                   "&pageSize=200&page=1&sortBy=ENTITIES_PVALUE&order=ASC",
                   "\n".join(genes))
        if not res:
            summary[name] = (len(genes), 0, 0, 0, "request failed")
            continue
        s = res.get("summary", {})
        token = s.get("token", "")
        not_found = res.get("identifiersNotFound", 0)
        rows = []
        for p in res.get("pathways", []):
            e = p["entities"]
            rows.append({
                "gene_set": name,
                "pathway_stid": p["stId"],
                "pathway_name": p["name"],
                "entities_found": e.get("found", ""),
                "entities_total": e.get("total", ""),
                "entities_ratio": e.get("ratio", ""),
                "p_value": e.get("pValue", ""),
                "fdr": e.get("fdr", ""),
                "significant_fdr_0_05": "yes" if (e.get("fdr") is not None
                                                  and e["fdr"] < FDR_CUTOFF)
                                        else "no",
                "reactions_found": p.get("reactions", {}).get("found", ""),
                "reactions_total": p.get("reactions", {}).get("total", ""),
                "species": p.get("species", {}).get("name", ""),
                "entities_fdr": e.get("fdr", ""),
                "found_gene_symbols": "",
            })

        # Which submitted genes landed in each pathway. The analysis response
        # gives only a count, so the token-backed endpoint is asked for the
        # significant pathways. Without this the evidence table cannot say
        # which gene a pathway supports.
        for r in rows:
            if r["significant_fdr_0_05"] != "yes" or not token:
                continue
            d = get(f"{ANALYSIS}token/{token}/found/all/"
                    f"{r['pathway_stid']}?resource=TOTAL")
            if d:
                r["found_gene_symbols"] = "; ".join(
                    sorted({x["id"] for x in d.get("entities", []) if x.get("id")}))
        with open(os.path.join(DATA, f"reactome_enrichment_{name}_v1.csv"),
                  "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows
                               else ["gene_set", "pathway_stid"])
            w.writeheader()
            w.writerows(rows)
        sig = [r for r in rows if r["significant_fdr_0_05"] == "yes"]
        all_sig.extend(sig)
        summary[name] = (len(genes), not_found, len(rows), len(sig),
                         s.get("token", "")[:24])

    # ---- parent pathway of each significant hit --------------------------
    hier = []
    seen = set()
    for r in all_sig:
        sid = r["pathway_stid"]
        if sid in seen:
            continue
        seen.add(sid)
        parents = get(CONTENT + f"data/event/{sid}/ancestors")
        top = ""
        if parents and isinstance(parents, list) and parents[0]:
            # the last ancestor in the first branch is the top-level pathway
            top = parents[0][-1].get("displayName", "")
        hier.append({"pathway_stid": sid, "pathway_name": r["pathway_name"],
                     "gene_set": r["gene_set"], "top_level_pathway": top,
                     "fdr": r["fdr"]})
    if hier:
        with open(os.path.join(DATA, "reactome_pathway_hierarchy_v1.csv"), "w",
                  encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(hier[0].keys()))
            w.writeheader()
            w.writerows(hier)

    # ---- log --------------------------------------------------------------
    with open("reactome_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# Reactome enrichment log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- endpoint: `{ANALYSIS}identifiers/projection`\n")
        f.write(f"- species: Homo sapiens; FDR cutoff {FDR_CUTOFF}\n")
        f.write(f"- failed requests: {len(errors)}\n\n")
        f.write("## Gene sets\n\n")
        f.write("| Set | Genes submitted | Not mapped | Pathways returned | "
                "FDR < 0.05 |\n|---|---|---|---|---|\n")
        for name, (n, nf, tot, sig, _) in summary.items():
            f.write(f"| `{name}` | {n} | {nf} | {tot} | {sig} |\n")
        f.write("\n## Most significant pathway per gene set\n\n")
        f.write("| Set | Pathway | Found / total | FDR |\n|---|---|---|---|\n")
        for name in sets:
            best = [r for r in all_sig if r["gene_set"] == name]
            if not best:
                f.write(f"| `{name}` | none reached FDR < {FDR_CUTOFF} | - | - |\n")
                continue
            b = min(best, key=lambda r: float(r["fdr"]))
            f.write(f"| `{name}` | {b['pathway_name']} | "
                    f"{b['entities_found']} / {b['entities_total']} | "
                    f"{float(b['fdr']):.3g} |\n")
        f.write("\n## Checks\n\n| Check | Result |\n|---|---|\n")
        f.write(f"| every gene set returned pathways | "
                f"{'PASS' if all(v[2] > 0 for v in summary.values()) else 'FAIL'} |\n")
        f.write(f"| every significant row has an FDR below the cutoff | "
                f"{'PASS' if all(float(r['fdr']) < FDR_CUTOFF for r in all_sig) else 'FAIL'} |\n")
        f.write(f"| no request failed | {'PASS' if not errors else 'FAIL'} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write("- This is over-representation of a gene list against Reactome's "
                "annotation, not a measurement in any sample. A pathway is "
                "enriched because several submitted genes are annotated to it, "
                "which partly reflects how well that pathway has been studied.\n")
        f.write("- Reactome and the earlier Enrichr run are not independent "
                "evidence of each other: they share much of their underlying "
                "annotation. Reactome is reported here because it applies its "
                "own FDR correction, not because it confirms Enrichr.\n")
        f.write("- Genes that Reactome could not map are counted in the table "
                "above. A small gene set with unmapped members makes every "
                "p-value less stable, so the found/total column is reported "
                "beside each result.\n")
        f.write("- The ADME panel was chosen because of the mechanism this "
                "project argues for, so finding it enriched for drug metabolism "
                "is expected and is not evidence for the argument. It is "
                "reported as a check that the panel is what it claims to be.\n")

    if errors:
        with open("reactome_errors_v1.log", "w", encoding="utf-8") as f:
            f.write("\n".join(errors) + "\n")

    print(f"sets={len(sets)} significant_total={len(all_sig)} "
          f"hierarchy_rows={len(hier)} errors={len(errors)}")
    for name, (n, nf, tot, sig, _) in summary.items():
        print(f"  {name}: {n} genes, {nf} unmapped, {tot} pathways, {sig} FDR<0.05")


if __name__ == "__main__":
    main()
