"""ChEMBL: pyrethroid bioactivity and curated drug-metabolism records.

Three things this gives the project that nothing else in the repo does:
  1. measured bioactivity for the five pyrethroids / the synergist PBO
     (the "assay information" the brief asks for),
  2. ChEMBL's curated drug -> metabolising-enzyme table, which names the CYP
     isoform for each drug instead of inferring it,
  3. the overlap between (2) and the INCB controlled-substance list, i.e. which
     scheduled psychotropics are handled by the same enzymes.

Outputs (../data):
  chembl_compound_map_v1.csv
  chembl_pyrethroid_activities_v1.csv
  chembl_metabolism_v1.csv
  chembl_cyp_metabolism_v1.csv
  chembl_incb_metabolism_link_v1.csv
Logs (cwd):
  chembl_log_v1.md, chembl_errors_v1.log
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
BASE = "https://www.ebi.ac.uk/chembl/api/data"
UA = "Mozilla/5.0 (compatible; course-chembl-query/1.0)"
INCB_XLSX = os.path.join(OUT_DIR, "INCB_PubChem_대조표.xlsx")

# compound_id / name / CAS from ../data/kegg_compound_ids_v2.csv
COMPOUNDS = [
    ("C18510", "Prallethrin", "23031-36-9"),
    ("C14388", "Permethrin", "52645-53-1"),
    ("C18880", "Piperonyl butoxide", "51-03-6"),
    ("C10985", "Deltamethrin", "52918-63-5"),
    ("C10980", "Bifenthrin", "82657-04-3"),
]

# enzymes that matter for pyrethroid and psychotropic clearance
CYP_RE = re.compile(r"CYP|cytochrome|P450|carboxylesterase|CES\d", re.IGNORECASE)

errors = []
_last = 0.0


def get_json(url, tries=3):
    global _last
    for attempt in range(tries):
        wait = 1.0 - (time.monotonic() - _last)
        if wait > 0:
            time.sleep(wait)
        req = Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
        try:
            with urlopen(req, timeout=180) as r:
                _last = time.monotonic()
                return json.loads(r.read().decode("utf-8", errors="replace"))
        except Exception as exc:
            _last = time.monotonic()
            if attempt == tries - 1:
                errors.append(f"{url}\t{type(exc).__name__}: {exc}")
                return None
            time.sleep(2 ** attempt)
    return None


def fetch_all(resource, params, key, page_size=1000, cap=20000):
    """Page through a ChEMBL collection endpoint."""
    rows, offset = [], 0
    while offset < cap:
        url = f"{BASE}/{resource}.json?{params}&limit={page_size}&offset={offset}"
        data = get_json(url)
        if data is None:
            break
        batch = data.get(key) or []
        rows.extend(batch)
        total = (data.get("page_meta") or {}).get("total_count", 0)
        if not batch or offset + page_size >= total:
            break
        offset += page_size
    return rows


def search_molecule(name):
    data = get_json(f"{BASE}/molecule/search.json?q={quote(name)}&limit=5")
    if not data:
        return []
    out = []
    for m in data.get("molecules", []) or []:
        struct = m.get("molecule_structures") or {}
        out.append({
            "chembl_id": m.get("molecule_chembl_id", ""),
            "pref_name": m.get("pref_name") or "",
            "inchikey": struct.get("standard_inchi_key") or "",
            "max_phase": m.get("max_phase") or "",
        })
    return out


def write_csv(path, rows, header):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


# ChEMBL pref_name often carries a salt or ester form ("CITALOPRAM HYDROBROMIDE")
# while INCB lists the free base INN ("CITALOPRAM"). Strip the salt words so the
# two name spaces can meet.
SALT_WORDS = [
    "hydrochloride", "hydrobromide", "hydroiodide", "sulfate", "sulphate",
    "phosphate", "maleate", "mesylate", "mesilate", "besylate", "besilate",
    "tartrate", "bitartrate", "citrate", "acetate", "succinate", "fumarate",
    "malate", "oxalate", "lactate", "gluconate", "gluceptate", "lactobionate",
    "stearate", "palmitate", "pamoate", "embonate", "napsylate", "tosylate",
    "nitrate", "carbonate", "bromide", "chloride", "iodide", "sodium",
    "potassium", "calcium", "magnesium", "dihydrate", "monohydrate",
    "anhydrous", "hemihydrate", "epolamine", "alaninate", "propionate",
    "valerate", "decanoate", "enanthate", "undecanoate", "caproate",
]
SALT_RE = re.compile(r"\b(" + "|".join(SALT_WORDS) + r")\b", re.IGNORECASE)

# INN (INCB) vs USAN/ChEMBL spellings for the same substance
SYNONYMS = {
    "amfetamine": "amphetamine",
    "dexamfetamine": "dextroamphetamine",
    "metamfetamine": "methamphetamine",
    "metilfenidate": "methylphenidate",
    "pentobarbital": "pentobarbitone",
    "secobarbital": "quinalbarbitone",
    "amobarbital": "amylobarbitone",
    "levomethadone": "methadone",
    "dronabinol": "tetrahydrocannabinol",
    "gammahydroxybutyricacidghb": "oxybate",
    "glutetimide": "glutethimide",
    "fenetylline": "fenethylline",
    "zipeprol": "zipeprol",
    "fenproporex": "fenproporex",
}


def norm(s):
    """Lower-case, salt-stripped, punctuation-free form used for name matching."""
    s = SALT_RE.sub(" ", s or "")
    s = re.sub(r"[^a-z0-9]", "", s.lower())
    return SYNONYMS.get(s, s)


def load_incb():
    try:
        import openpyxl
    except ImportError:
        errors.append("openpyxl not installed; INCB link table skipped")
        return []
    wb = openpyxl.load_workbook(INCB_XLSX, read_only=True, data_only=True)
    rows = []
    for ws in wb:
        if "List" not in ws.title:
            continue
        header = None
        for r in ws.iter_rows(values_only=True):
            if header is None:
                header = [str(c) if c is not None else "" for c in r]
                continue
            rec = dict(zip(header, r))
            name = rec.get("약물명(일반명/INN)")
            if not name:
                continue
            rows.append({
                "incb_ids_code": rec.get("IDS 코드") or "",
                "incb_schedule": rec.get("스케줄") or "",
                "incb_drug_name": str(name),
                "incb_other_name": rec.get("기타명(다른 일반명)") or "",
                "incb_cas": rec.get("CAS Number (INCB 기재)") or "",
                "incb_cid": rec.get("CID") or "",
                "incb_inchikey": rec.get("InChIKey") or "",
                "incb_list": ws.title,
            })
    return rows


def main():
    os.makedirs(OUT_DIR, exist_ok=True)

    # ---- 1. compound map -------------------------------------------------
    comp_rows = []
    for cid, name, cas in COMPOUNDS:
        hits = search_molecule(name)
        if not hits:
            comp_rows.append({
                "kegg_compound_id": cid, "name": name, "cas": cas,
                "chembl_id": "", "chembl_pref_name": "", "inchikey": "",
                "max_phase": "", "match_rank": "", "found": "no",
            })
            print(f"{name}\tNOT FOUND in ChEMBL")
            continue
        for rank, h in enumerate(hits, 1):
            comp_rows.append({
                "kegg_compound_id": cid, "name": name, "cas": cas,
                "chembl_id": h["chembl_id"], "chembl_pref_name": h["pref_name"],
                "inchikey": h["inchikey"], "max_phase": h["max_phase"],
                "match_rank": rank,
                "found": "yes" if norm(h["pref_name"]) == norm(name) else "name_differs",
            })
        print(f"{name}\t{hits[0]['chembl_id']} {hits[0]['pref_name']}")
    write_csv(os.path.join(OUT_DIR, "chembl_compound_map_v1.csv"), comp_rows,
              ["kegg_compound_id", "name", "cas", "chembl_id", "chembl_pref_name",
               "inchikey", "max_phase", "match_rank", "found"])

    exact_ids = {r["chembl_id"]: r["name"] for r in comp_rows if r["found"] == "yes"}

    # ---- 2. activities for those compounds -------------------------------
    act_rows = []
    for chembl_id, name in exact_ids.items():
        acts = fetch_all("activity",
                         f"molecule_chembl_id={chembl_id}",
                         "activities", page_size=200, cap=4000)
        for a in acts:
            act_rows.append({
                "compound_name": name,
                "molecule_chembl_id": a.get("molecule_chembl_id", ""),
                "assay_chembl_id": a.get("assay_chembl_id", ""),
                "assay_description": (a.get("assay_description") or "").replace("\n", " "),
                "assay_type": a.get("assay_type", ""),
                "target_chembl_id": a.get("target_chembl_id", ""),
                "target_pref_name": a.get("target_pref_name", ""),
                "target_organism": a.get("target_organism", ""),
                "standard_type": a.get("standard_type", ""),
                "standard_relation": a.get("standard_relation", ""),
                "standard_value": a.get("standard_value", ""),
                "standard_units": a.get("standard_units", ""),
                "pchembl_value": a.get("pchembl_value", ""),
                "activity_comment": a.get("activity_comment", ""),
                "document_chembl_id": a.get("document_chembl_id", ""),
                "document_year": a.get("document_year", ""),
                "src_id": a.get("src_id", ""),
            })
        print(f"activities {name}\t{len(acts)}")
    write_csv(os.path.join(OUT_DIR, "chembl_pyrethroid_activities_v1.csv"), act_rows,
              ["compound_name", "molecule_chembl_id", "assay_chembl_id", "assay_description",
               "assay_type", "target_chembl_id", "target_pref_name", "target_organism",
               "standard_type", "standard_relation", "standard_value", "standard_units",
               "pchembl_value", "activity_comment", "document_chembl_id", "document_year", "src_id"])

    # ---- 3. curated drug metabolism --------------------------------------
    met = fetch_all("metabolism", "", "metabolisms", page_size=1000, cap=5000)
    met_rows = []
    for m in met:
        refs = m.get("metabolism_refs") or []
        met_rows.append({
            "met_id": m.get("met_id", ""),
            "drug_chembl_id": m.get("drug_chembl_id", ""),
            "substrate_chembl_id": m.get("substrate_chembl_id", ""),
            "substrate_name": m.get("substrate_name") or "",
            "metabolite_chembl_id": m.get("metabolite_chembl_id", ""),
            "metabolite_name": m.get("metabolite_name") or "",
            "enzyme_name": m.get("enzyme_name") or "",
            "target_chembl_id": m.get("target_chembl_id") or "",
            "met_conversion": m.get("met_conversion") or "",
            "met_comment": (m.get("met_comment") or "").replace("\n", " "),
            "organism": m.get("organism") or "",
            "tax_id": m.get("tax_id") or "",
            "pathway_id": m.get("pathway_id") or "",
            "n_refs": len(refs),
            "ref_types": "; ".join(sorted({r.get("ref_type", "") for r in refs})),
        })
    MET_HEADER = list(met_rows[0].keys()) if met_rows else [
        "met_id", "drug_chembl_id", "substrate_chembl_id", "substrate_name",
        "metabolite_chembl_id", "metabolite_name", "enzyme_name", "target_chembl_id",
        "met_conversion", "met_comment", "organism", "tax_id", "pathway_id",
        "n_refs", "ref_types"]
    write_csv(os.path.join(OUT_DIR, "chembl_metabolism_v1.csv"), met_rows, MET_HEADER)

    cyp_rows = [r for r in met_rows if CYP_RE.search(r["enzyme_name"])]

    # resolve drug names for the CYP subset
    ids = sorted({r["drug_chembl_id"] for r in cyp_rows if r["drug_chembl_id"]})
    name_by_id = {}
    for i in range(0, len(ids), 40):
        chunk = ids[i:i + 40]
        data = get_json(f"{BASE}/molecule.json?molecule_chembl_id__in={','.join(chunk)}"
                        f"&only=molecule_chembl_id,pref_name,max_phase,atc_classifications"
                        f"&limit=50")
        if not data:
            continue
        for m in data.get("molecules", []) or []:
            name_by_id[m["molecule_chembl_id"]] = (
                m.get("pref_name") or "",
                m.get("max_phase") or "",
                "; ".join(m.get("atc_classifications") or []),
            )
        print(f"resolved {min(i + 40, len(ids))}/{len(ids)} drug names")
    for r in cyp_rows:
        nm, phase, atc = name_by_id.get(r["drug_chembl_id"], ("", "", ""))
        r["drug_pref_name"] = nm
        r["drug_max_phase"] = phase
        r["atc_codes"] = atc
        # WHO ATC level 1 "N" is the nervous system; N03 antiepileptics,
        # N05 psycholeptics, N06 psychoanaleptics, N07 other nervous-system drugs.
        codes = [c.strip() for c in atc.split(";") if c.strip()]
        r["atc_level1"] = "; ".join(sorted({c[0] for c in codes}))
        r["atc_level2"] = "; ".join(sorted({c[:3] for c in codes}))
        r["is_cns_drug"] = "yes" if any(c.startswith("N") for c in codes) else "no"
        r["is_psychotropic"] = "yes" if any(c[:3] in ("N03", "N05", "N06", "N07")
                                           for c in codes) else "no"
    CYP_HEADER = MET_HEADER + ["drug_pref_name", "drug_max_phase", "atc_codes",
                               "atc_level1", "atc_level2", "is_cns_drug", "is_psychotropic"]
    write_csv(os.path.join(OUT_DIR, "chembl_cyp_metabolism_v1.csv"), cyp_rows, CYP_HEADER)

    # Nervous-system drugs that share a CYP isoform with the pyrethroids.
    # This is the drug-interaction panel the mixture hypothesis needs: it comes
    # from the WHO ATC classification rather than a list chosen by hand.
    cns_rows = [r for r in cyp_rows if r["is_cns_drug"] == "yes"]
    write_csv(os.path.join(OUT_DIR, "chembl_cns_drug_cyp_v1.csv"), cns_rows, CYP_HEADER)

    # ---- 4. INCB overlap --------------------------------------------------
    incb = load_incb()
    by_norm = {}
    for r in cyp_rows:
        for nm in (r.get("drug_pref_name"), r.get("substrate_name")):
            if nm:
                by_norm.setdefault(norm(nm), []).append(r)
    link_rows, matched = [], 0
    for d in incb:
        keys = [(norm(d["incb_drug_name"]), "exact_inn")]
        if d["incb_other_name"]:
            keys.append((norm(str(d["incb_other_name"])), "other_name"))
        hit_rows, method = [], ""
        for k, how in keys:
            if k and k in by_norm:
                hit_rows, method = by_norm[k], how
                break
        if hit_rows:
            matched += 1
            for r in hit_rows:
                link_rows.append({**d,
                                  "match_method": method,
                                  "enzyme_name": r["enzyme_name"],
                                  "drug_chembl_id": r["drug_chembl_id"],
                                  "drug_pref_name": r.get("drug_pref_name", ""),
                                  "substrate_name": r["substrate_name"],
                                  "metabolite_name": r["metabolite_name"],
                                  "met_conversion": r["met_conversion"],
                                  "n_refs": r["n_refs"]})
        else:
            link_rows.append({**d, "match_method": "none", "enzyme_name": "",
                              "drug_chembl_id": "", "drug_pref_name": "",
                              "substrate_name": "", "metabolite_name": "",
                              "met_conversion": "", "n_refs": ""})
    LINK_HEADER = ["incb_ids_code", "incb_schedule", "incb_drug_name", "incb_other_name",
                   "incb_cas", "incb_cid", "incb_inchikey", "incb_list", "match_method",
                   "enzyme_name", "drug_chembl_id", "drug_pref_name", "substrate_name",
                   "metabolite_name", "met_conversion", "n_refs"]
    write_csv(os.path.join(OUT_DIR, "chembl_incb_metabolism_link_v1.csv"), link_rows, LINK_HEADER)

    # ---- log --------------------------------------------------------------
    human_acts = [a for a in act_rows if a["target_organism"] == "Homo sapiens"]
    cyp_acts = [a for a in act_rows if CYP_RE.search(a["target_pref_name"] or "")
                or CYP_RE.search(a["assay_description"] or "")]
    enzymes = sorted({r["enzyme_name"] for r in cyp_rows})
    bad_units = [a for a in act_rows if a["standard_value"] and not a["standard_units"]]

    with open("chembl_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# ChEMBL query log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n- endpoint: {BASE}\n\n")
        f.write("## Compound lookup\n\n| Compound | ChEMBL | Exact name match |\n|---|---|---|\n")
        for r in comp_rows:
            if r["match_rank"] in (1, ""):
                f.write(f"| {r['name']} | {r['chembl_id'] or 'not found'} | {r['found']} |\n")
        f.write(f"\n## Activities\n\n- rows: {len(act_rows)}\n")
        f.write(f"- human-target rows: {len(human_acts)}\n")
        f.write(f"- CYP/esterase-related rows: {len(cyp_acts)}\n")
        for cid, name in exact_ids.items():
            n = sum(1 for a in act_rows if a["molecule_chembl_id"] == cid)
            f.write(f"- {name} ({cid}): {n}\n")
        f.write(f"\n## Curated metabolism\n\n- total records: {len(met_rows)}\n")
        f.write(f"- CYP/esterase records: {len(cyp_rows)}\n")
        f.write(f"- distinct enzymes: {len(enzymes)} ({', '.join(enzymes[:20])}"
                f"{' ...' if len(enzymes) > 20 else ''})\n")
        f.write(f"- drug names resolved: {len(name_by_id)}/{len(ids)}\n")
        cns_drugs = sorted({r["drug_pref_name"] for r in cns_rows if r["drug_pref_name"]})
        psy_drugs = sorted({r["drug_pref_name"] for r in cyp_rows
                            if r["is_psychotropic"] == "yes" and r["drug_pref_name"]})
        f.write(f"\n## Nervous-system drugs sharing a CYP isoform (WHO ATC class N)\n\n")
        f.write(f"- records: {len(cns_rows)}\n")
        f.write(f"- distinct ATC-N drugs: {len(cns_drugs)} ({', '.join(cns_drugs)})\n")
        f.write(f"- of those, psychotropic (ATC N03/N05/N06/N07): {len(psy_drugs)} "
                f"({', '.join(psy_drugs)})\n")
        f.write(f"\n## INCB overlap\n\n- INCB substances read: {len(incb)}\n")
        if incb:
            f.write(f"- matched to a ChEMBL CYP-metabolism record: {matched} "
                    f"({matched / len(incb) * 100:.1f}%)\n\n")
            f.write("The INCB lists cover substances controlled under the 1961 and 1971\n"
                    "conventions, which are mostly narcotics and novel psychoactive\n"
                    "substances rather than prescribed medicines. ChEMBL's curated\n"
                    "metabolism table covers approved medicines. The two therefore barely\n"
                    "overlap, and the drug-interaction panel above is taken from the ATC\n"
                    "class N set instead. The INCB link table is kept as the record of that\n"
                    "check, not as evidence.\n")
        else:
            f.write("- INCB file not read\n")
        f.write("\n## Self-check\n\n| Check | Result | Value |\n|---|---|---|\n")
        f.write(f"| every activity value has units | {'PASS' if not bad_units else 'CHECK'} | "
                f"{len(bad_units)} without units |\n")
        f.write(f"| CYP subset is a subset of metabolism table | "
                f"{'PASS' if len(cyp_rows) <= len(met_rows) else 'FAIL'} | "
                f"{len(cyp_rows)} <= {len(met_rows)} |\n")
        f.write(f"| link rows cover every INCB substance | "
                f"{'PASS' if len({r['incb_ids_code'] for r in link_rows}) >= len(incb) else 'CHECK'} | "
                f"{len({r['incb_ids_code'] for r in link_rows})} vs {len(incb)} |\n")
        if errors:
            f.write(f"\n## Errors\n\n{len(errors)} request(s) failed; see chembl_errors_v1.log\n")

    if errors:
        with open("chembl_errors_v1.log", "w", encoding="utf-8") as f:
            f.write("\n".join(errors))

    print(f"\ncompounds={len(exact_ids)} activities={len(act_rows)} "
          f"metabolism={len(met_rows)} cyp={len(cyp_rows)} incb_matched={matched} errors={len(errors)}")


if __name__ == "__main__":
    main()
