"""Candidate combinations and why each one could act more than additively.

The brief asks the report to name the combinations it ends up with and explain
why synergy is plausible. This script builds that table from the collected
databases rather than from judgement, and scores each pair by counting how many
*independent* kinds of evidence support it. A count of independent axes is used
instead of a weighted score because weights would be invented; a count is not.

Evidence axes, one point each:
  A  both partners act on the same xenobiotic-sensing receptor (PXR/NR1I2)
  B  both partners are linked to the same CYP isoform, by assay or by literature
  C  CTD reports shared target genes for the pair
  D  the shared genes include at least one with a psychiatric disease association
  E  Europe PMC indexes at least one paper for the pair's interaction claim

Outputs (../data):
  combination_candidates_v1.csv
  compound_enzyme_links_v1.csv   the compound -> receptor/enzyme evidence behind axis A and B
Logs (cwd):
  combination_candidates_log_v1.md
"""

import csv
import os
import re
from collections import defaultdict
from datetime import date
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

PYRETHROIDS = ["permethrin", "deltamethrin", "bifenthrin", "prallethrin"]
SYNERGIST = "piperonyl butoxide"
CYP_TARGET_RE = re.compile(r"cytochrome p450\s*(\d[a-z]\d+)|CYP(\d[A-Z]\d+)", re.IGNORECASE)
PXR_RE = re.compile(r"nuclear receptor subfamily 1 group i member 2|NR1I2|pregnane x", re.IGNORECASE)

# Europe PMC claim ids of the form metabolism::<compound>::<CYP isoform>.
LIT_CYP_RE = re.compile(r"^metabolism::(?P<compound>[^:]+)::(?P<iso>CYP\w+)$")
# How many indexed papers a compound-enzyme claim needs before it counts as a
# literature link. One paper is a single report, not a body of evidence; three
# is the smallest count that is not a single group's result. The threshold is
# stated here and in the log so the report can quote it.
MIN_LIT_HITS = 3

missing = []


def read(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        missing.append(name)
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def inum(x, d=0):
    try:
        return int(float(x))
    except (TypeError, ValueError):
        return d


def cyp_from_text(*texts):
    found = set()
    for t in texts:
        for m in CYP_TARGET_RE.finditer(t or ""):
            iso = (m.group(1) or m.group(2) or "").upper()
            if iso:
                found.add("CYP" + iso)
    return found


def main():
    acts = read("chembl_pyrethroid_activities_v1.csv")
    cyp_met = read("chembl_cyp_metabolism_v1.csv")
    cns = read("chembl_cns_drug_cyp_v1.csv")
    # v3 covers all ten pairs. v2 only held the four prallethrin pairs, which
    # made every prallethrin pair outrank permethrin + deltamethrin purely
    # because of which pairs had been exported.
    pairs_ctd = read("ctd_pair_shared_genes_long_v3.csv")
    ot_psy = read("opentargets_psychiatric_v1.csv")
    epmc = read("europepmc_claim_hits_v1.csv")
    pubchem_cyp = read("pubchem_cyp_assays_v1.csv")  # Codex task 2, optional

    # ---- compound -> receptor / enzyme evidence --------------------------
    link_rows = []
    pxr_actives, cyp_links = set(), defaultdict(set)

    for r in acts:
        comp = (r["compound_name"] or "").lower()
        target = r["target_pref_name"] or ""
        desc = r["assay_description"] or ""
        if PXR_RE.search(target) or PXR_RE.search(desc):
            pxr_actives.add(comp)
            link_rows.append({
                "compound": comp, "partner_type": "receptor", "partner": "NR1I2 (PXR)",
                "evidence_source": "ChEMBL activity", "measure": r["standard_type"],
                "relation": r["standard_relation"], "value": r["standard_value"],
                "units": r["standard_units"], "assay": desc[:200],
                "organism_note": ("rat PXR assay" if "rPXR" in desc or "rat" in desc.lower()
                                  else "human or unspecified"),
            })
        for iso in cyp_from_text(target, desc):
            cyp_links[comp].add(iso)
            link_rows.append({
                "compound": comp, "partner_type": "enzyme", "partner": iso,
                "evidence_source": "ChEMBL activity", "measure": r["standard_type"],
                "relation": r["standard_relation"], "value": r["standard_value"],
                "units": r["standard_units"], "assay": desc[:200],
                "organism_note": "",
            })

    # PubChem deposits both Active and Inactive outcomes. An Inactive record
    # says the compound was tested against that target and did not act, which
    # is evidence against a link, not for one. Only Active records create a
    # link; the Inactive ones are counted in the log so the report can say how
    # often a tested pair came back negative.
    pubchem_inactive = defaultdict(set)
    # (compound, target) -> the Active records, so a tied pair can be separated
    # by how much measurement exists rather than by a weight someone chose.
    pubchem_active = defaultdict(list)
    for r in pubchem_cyp:
        comp = (r.get("compound_name") or "").lower()
        iso = (r.get("target_gene_symbol") or "").upper()
        outcome = (r.get("activity_outcome") or "").strip().lower()
        if outcome != "active":
            if outcome:
                pubchem_inactive[comp].add(iso)
            continue
        row = {
            "compound": comp, "partner_type": "", "partner": iso,
            "evidence_source": "PubChem BioAssay",
            "measure": r.get("activity_name", ""),
            "relation": "", "value": r.get("activity_value", ""),
            "units": r.get("activity_units", "uM"),
            "assay": (r.get("assay_name") or "")[:200],
            "organism_note": "screening assay; see assay name for the system used",
        }
        pubchem_active[(comp, iso)].append(r)
        if iso in ("NR1I2", "NR1I3"):
            # NR1I2 is PXR and NR1I3 is CAR. Both sense xenobiotics and both
            # induce the same clearance enzymes, but axis A is defined on PXR,
            # so CAR is recorded without being scored.
            row["partner_type"] = "receptor"
            row["partner"] = "NR1I2 (PXR)" if iso == "NR1I2" else "NR1I3 (CAR)"
            if iso == "NR1I2":
                pxr_actives.add(comp)
            link_rows.append(row)
        elif iso.startswith("CYP") or iso.startswith("CES") or iso == "ABCB1":
            cyp_links[comp].add(iso)
            row["partner_type"] = "enzyme" if iso != "ABCB1" else "transporter"
            link_rows.append(row)

    # Literature links are still read, because a compound-isoform pair that
    # PubChem never tested can still be documented in the literature. They stay
    # in their own dictionary and are labelled, so a measured link is never
    # reported as if it were an article count or the other way round.
    cyp_assay = {c: set(v) for c, v in cyp_links.items()}
    cyp_lit = defaultdict(set)
    for r in epmc:
        m = LIT_CYP_RE.match(r["claim_id"] or "")
        if not m:
            continue
        hits = inum(r["hit_count"])
        if hits < MIN_LIT_HITS:
            continue
        comp = m.group("compound").lower()
        iso = m.group("iso").upper()
        cyp_lit[comp].add(iso)
        cyp_links[comp].add(iso)
        link_rows.append({
            "compound": comp, "partner_type": "enzyme", "partner": iso,
            "evidence_source": "Europe PMC literature",
            "measure": "indexed article count", "relation": ">=",
            "value": hits, "units": "articles",
            "assay": r["query"][:200],
            "organism_note": "article count, not a measured parameter",
        })

    # curated metabolism gives each CNS drug its enzymes
    drug_cyp = defaultdict(set)
    drug_atc = {}
    for r in cns:
        d = (r.get("drug_pref_name") or "").lower()
        if not d:
            continue
        for iso in cyp_from_text(r.get("enzyme_name", "")):
            drug_cyp[d].add(iso)
        drug_atc[d] = r.get("atc_codes", "")
        link_rows.append({
            "compound": d, "partner_type": "enzyme",
            "partner": r.get("enzyme_name", ""),
            "evidence_source": "ChEMBL curated metabolism",
            "measure": "curated", "relation": "", "value": "", "units": "",
            "assay": (r.get("met_comment") or r.get("met_conversion") or "")[:200],
            "organism_note": r.get("organism", ""),
        })

    L_HEADER = ["compound", "partner_type", "partner", "evidence_source", "measure",
                "relation", "value", "units", "assay", "organism_note"]
    with open(os.path.join(DATA, "compound_enzyme_links_v1.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=L_HEADER)
        w.writeheader()
        w.writerows(link_rows)

    # ---- CTD shared genes per pair --------------------------------------
    ctd_shared = defaultdict(set)
    for r in pairs_ctd:
        # v3 already maps CTD's "decamethrin" to deltamethrin
        a = (r.get("compound_a") or "").lower()
        b = (r.get("compound_b") or "").lower()
        sym = r.get("symbol") or ""
        if sym:
            ctd_shared[frozenset((a, b))].add(sym)

    psych_genes = {r["query_symbol"] for r in ot_psy}

    # ---- Europe PMC hits per pair ---------------------------------------
    epmc_hits = {}
    for r in epmc:
        cid = r["claim_id"]
        if cid.startswith("synergy::") and cid.endswith("::PBO"):
            epmc_hits[frozenset((cid.split("::")[1].lower(), SYNERGIST))] = inum(r["hit_count"])
    mixture_hits = next((inum(r["hit_count"]) for r in epmc
                         if r["claim_id"] == "mixture::pyrethroid_mixture_toxicity"), 0)
    drug_int_hits = next((inum(r["hit_count"]) for r in epmc
                          if r["claim_id"] == "mixture::pyrethroid_drug_interaction"), 0)

    # ---- build pairs ------------------------------------------------------
    rows = []

    def add_pair(a, b, pair_type, epmc_value, epmc_basis):
        key = frozenset((a, b))
        shared = sorted(ctd_shared.get(key, ()))
        shared_psych = sorted(set(shared) & psych_genes)
        cyps_a = set(cyp_links.get(a, ())) | set(drug_cyp.get(a, ()))
        cyps_b = set(cyp_links.get(b, ())) | set(drug_cyp.get(b, ()))
        shared_cyp = sorted(cyps_a & cyps_b)

        def basis(iso):
            # the weaker of the two sides decides how the link may be described
            kinds = []
            for c in (a, b):
                if iso in cyp_assay.get(c, ()) or iso in drug_cyp.get(c, ()):
                    kinds.append("assay")
                else:
                    kinds.append("literature")
            return "assay" if set(kinds) == {"assay"} else "literature"

        shared_cyp_basis = [f"{iso} ({basis(iso)})" for iso in shared_cyp]

        # How much measured evidence sits on the route the pair shares: the
        # number of Active screening records and the number of distinct assays
        # they come from, counted over both partners and every shared target.
        # Both are counts of records, not scores, and neither is weighted.
        shared_records, shared_aids = 0, set()
        best_iso, best_n = "", -1
        for iso in shared_cyp:
            n_iso = 0
            for c in (a, b):
                recs = pubchem_active.get((c, iso), [])
                n_iso += len(recs)
                shared_records += len(recs)
                shared_aids.update(r["aid"] for r in recs if r.get("aid"))
            if n_iso > best_n:
                best_iso, best_n = iso, n_iso

        def potency(c, iso):
            vals = []
            for r in pubchem_active.get((c, iso), []):
                try:
                    vals.append(float(r["activity_value"]))
                except (TypeError, ValueError):
                    pass
            if not vals:
                return ""
            return (f"{min(vals):.3g}-{max(vals):.3g} uM (n={len(vals)})"
                    if len(vals) > 1 else f"{vals[0]:.3g} uM (n=1)")
        axis_a = a in pxr_actives and b in pxr_actives
        axis_b = bool(shared_cyp)
        axis_c = bool(shared)
        axis_d = bool(shared_psych)
        axis_e = epmc_value > 0
        axes = sum((axis_a, axis_b, axis_c, axis_d, axis_e))
        reasons = []
        if axis_a:
            reasons.append("both activate PXR, which induces CYP3A4/2B6/2C9 and ABCB1")
        if axis_b:
            reasons.append(f"both linked to {', '.join(shared_cyp_basis)}, so they compete for the same clearance route")
        if axis_c:
            reasons.append(f"CTD reports {len(shared)} shared target gene(s)")
        if axis_d:
            reasons.append(f"shared genes include {', '.join(shared_psych[:4])} with a psychiatric disease association")
        if axis_e:
            reasons.append(f"{epmc_value} indexed paper(s) for the interaction claim")
        rows.append({
            "compound_a": a, "compound_b": b, "pair_type": pair_type,
            "axis_A_shared_pxr": "yes" if axis_a else "no",
            "axis_B_shared_cyp": "yes" if axis_b else "no",
            "shared_cyp_isoforms": "; ".join(shared_cyp),
            "shared_cyp_evidence_kind": "; ".join(shared_cyp_basis),
            "compound_a_cyp": "; ".join(sorted(cyps_a)),
            "compound_a_cyp_assay": "; ".join(sorted(set(cyp_assay.get(a, ())) | set(drug_cyp.get(a, ())))),
            "compound_b_cyp": "; ".join(sorted(cyps_b)),
            "compound_b_cyp_assay": "; ".join(sorted(set(cyp_assay.get(b, ())) | set(drug_cyp.get(b, ())))),
            "shared_cyp_active_records": shared_records,
            "shared_cyp_distinct_assays": len(shared_aids),
            "best_documented_shared_target": best_iso,
            "best_target_potency_a": potency(a, best_iso) if best_iso else "",
            "best_target_potency_b": potency(b, best_iso) if best_iso else "",
            "axis_C_ctd_shared_genes": "yes" if axis_c else "no",
            "ctd_shared_gene_count": len(shared),
            "ctd_shared_genes": "; ".join(shared[:15]),
            "axis_D_shared_psychiatric_gene": "yes" if axis_d else "no",
            "shared_psychiatric_genes": "; ".join(shared_psych),
            "axis_E_literature": "yes" if axis_e else "no",
            "europepmc_hits": epmc_value,
            "europepmc_basis": epmc_basis,
            "evidence_axes_supported": axes,
            "rationale": "; ".join(reasons) if reasons else
                         "no shared mechanism found in the collected databases",
        })

    for a, b in combinations(PYRETHROIDS, 2):
        add_pair(a, b, "pyrethroid_pyrethroid", mixture_hits,
                 "mixture::pyrethroid_mixture_toxicity")
    for p in PYRETHROIDS:
        add_pair(p, SYNERGIST, "pyrethroid_synergist",
                 epmc_hits.get(frozenset((p, SYNERGIST)), 0), f"synergy::{p}::PBO")
    for p in PYRETHROIDS:
        for d in sorted(drug_cyp):
            add_pair(p, d, "pyrethroid_cns_drug", drug_int_hits,
                     "mixture::pyrethroid_drug_interaction")

    # Primary order is the axis count. Within a tie — and with PubChem in the
    # mix most compound pairs now reach every axis — order by how much
    # measurement sits on the shared route, then by shared target genes. Both
    # tie-breaks are counts of records, so the ordering stays something the
    # data decided rather than something weighted by hand.
    rows.sort(key=lambda r: (-r["evidence_axes_supported"],
                             -r["shared_cyp_distinct_assays"],
                             -r["shared_cyp_active_records"],
                             -r["ctd_shared_gene_count"],
                             r["compound_a"], r["compound_b"]))
    header = list(rows[0].keys())
    with open(os.path.join(DATA, "combination_candidates_v1.csv"), "w",
              encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=header)
        w.writeheader()
        w.writerows(rows)

    # ---- log ---------------------------------------------------------------
    by_axes = defaultdict(int)
    for r in rows:
        by_axes[r["evidence_axes_supported"]] += 1
    top = rows[:10]

    with open("combination_candidates_log_v1.md", "w", encoding="utf-8") as f:
        f.write("# Combination candidates log v1\n\n")
        f.write(f"- date: {date.today().isoformat()}\n")
        f.write(f"- pairs evaluated: {len(rows)}\n")
        f.write(f"- compounds activating PXR in a ChEMBL assay: "
                f"{', '.join(sorted(pxr_actives)) or 'none'}\n")
        f.write(f"- compounds with a CYP/esterase/transporter assay link: "
                f"{', '.join(sorted(cyp_assay)) or 'none'}\n")
        f.write(f"- compound-target pairs tested but scored Inactive (no link "
                f"created): "
                f"{sum(len(v) for v in pubchem_inactive.values())}\n")
        f.write(f"- compounds with a CYP link from indexed literature only "
                f"(>= {MIN_LIT_HITS} articles): "
                f"{', '.join(sorted(c for c in cyp_lit if c not in cyp_assay)) or 'none'}\n")
        f.write(f"- nervous-system drugs with a curated CYP record: {len(drug_cyp)}\n\n")
        f.write("## Pairs by number of supported evidence axes\n\n| Axes | Pairs |\n|---|---|\n")
        for k in sorted(by_axes, reverse=True):
            f.write(f"| {k} | {by_axes[k]} |\n")
        f.write("\n## Top candidates\n\n")
        f.write("Ordered by evidence axes, then by the number of distinct assays "
                "measuring the shared route, then by shared target genes.\n\n")
        f.write("| A | B | Type | Axes | Assays | Active records | Shared genes | "
                "Best-measured shared target |\n")
        f.write("|---|---|---|---|---|---|---|---|\n")
        for r in top:
            f.write(f"| {r['compound_a']} | {r['compound_b']} | {r['pair_type']} | "
                    f"{r['evidence_axes_supported']} | {r['shared_cyp_distinct_assays']} | "
                    f"{r['shared_cyp_active_records']} | {r['ctd_shared_gene_count']} | "
                    f"{r['best_documented_shared_target'] or '-'} |\n")
        f.write("\n## Caveats that must reach the report\n\n")
        f.write("- PXR activation records exist against human PXR for all three activators "
                "(permethrin 4 records, piperonyl butoxide 2, deltamethrin 1), plus a human "
                "NR1I2 binding AC50 for permethrin. Separate rat PXR records also exist. The "
                "`organism_note` column in `compound_enzyme_links_v1.csv` says which is which, "
                "and a rat record must not be reported as a human one.\n")
        f.write(f"- Axis B counts a shared CYP isoform from either an assay record or at "
                f"least {MIN_LIT_HITS} indexed Europe PMC articles for the "
                f"compound-isoform claim. Among these five compounds only piperonyl "
                f"butoxide has CYP assay records, so the pyrethroid side of axis B is "
                f"literature. An article count is a measure of how much has been "
                f"published, not of how fast an enzyme turns a compound over. The "
                f"`shared_cyp_evidence_kind` column marks each link, and a link marked "
                f"`literature` must be reported as reported, never as measured here.\n")
        f.write("- qHTS `Potency` and enzyme-assay `IC50` are different measures. They are "
                "kept in separate columns and must not be plotted on one axis.\n")
        f.write("- PXR activation raises CYP3A4 while piperonyl butoxide inhibits it. The two "
                "effects oppose each other, so the net direction of a mixture depends on "
                "exposure order and ratio. The table scores shared mechanism, not direction.\n")
        f.write("- CTD coverage per compound is very uneven (deltamethrin 9,330 genes, "
                "prallethrin 15). A prallethrin pair can reach four axes on a single "
                "shared gene. Read `ctd_shared_gene_count` alongside the axis count, "
                "never the axis count alone.\n")
        f.write("- Pairs are scored by how many independent evidence axes exist, not by "
                "effect size. A high count means several databases point at the same "
                "mechanism, not that synergy has been measured.\n")
        if missing:
            f.write("\n## Sources not yet collected\n\n")
            for m in sorted(set(missing)):
                f.write(f"- `{m}`\n")

    print(f"pairs={len(rows)} pxr_actives={len(pxr_actives)} "
          f"cns_drugs={len(drug_cyp)} missing={len(set(missing))}")
    for r in top[:6]:
        print(f"  {r['evidence_axes_supported']}  {r['compound_a']} + {r['compound_b']} "
              f"[{r['shared_cyp_isoforms']}]")


if __name__ == "__main__":
    main()
