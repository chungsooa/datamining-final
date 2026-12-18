"""Build the reference list the brief requires (R4), from indexed literature
only.

The brief says external sources are allowed and that a source without
provenance damages the work. So this script writes a reference list from
Europe PMC records only, and every entry carries an identifier. Anything
without a DOI or a PMID is left out rather than cited loosely, and nothing
here comes from a blog, a wiki or an unsourced page.

Selection: for each claim group used in the report, the most-cited indexed
articles. Citation count is a measure of attention, not of correctness, and
the output says so.

Input (../data): europepmc_articles_v1.csv, europepmc_claim_hits_v1.csv
Output (cwd): references.md, references.csv
"""

import csv
import html
import os
from collections import defaultdict
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

PER_GROUP = 6          # kept short on purpose; the report has a page budget
GROUP_TITLES = {
    "pyrethroid_CYP_metabolism": "Pyrethroid metabolism by cytochrome P450",
    "synergy": "Piperonyl butoxide and synergism",
    "mixture": "Mixture toxicity and drug interaction",
    "outcome": "Neurological and psychiatric outcomes after exposure",
    "gene_chem": "Study genes and pyrethroid exposure",
    "gene_psych": "Study genes and psychiatric disease",
    "pgx": "Pharmacogenomics of the clearance enzymes",
    "MIE": "Molecular initiating events",
}


def read(name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def inum(v):
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return 0


def main():
    arts = read("europepmc_articles_v1.csv")
    if not arts:
        print("europepmc_articles_v1.csv not found; nothing written.")
        return 1

    by_group = defaultdict(list)
    for a in arts:
        # R4: an entry without an identifier is not a citable source here
        if not (a.get("doi") or a.get("pmid")):
            continue
        by_group[a.get("claim_group", "other")].append(a)

    chosen, seen = [], set()
    for group in sorted(by_group):
        ranked = sorted(by_group[group],
                        key=lambda a: -inum(a.get("cited_by_count")))
        n = 0
        for a in ranked:
            key = a.get("doi") or a.get("pmid")
            if key in seen:
                continue
            seen.add(key)
            chosen.append({
                "group": group,
                # Europe PMC returns titles with HTML entities in them
                "title": html.unescape((a.get("title") or "")).strip().rstrip("."),
                "journal": a.get("journal", ""),
                "year": a.get("year", ""),
                "pmid": a.get("pmid", ""),
                "doi": a.get("doi", ""),
                "cited_by_count": inum(a.get("cited_by_count")),
                "open_access": a.get("is_open_access", ""),
                "source": "Europe PMC",
            })
            n += 1
            if n >= PER_GROUP:
                break

    with open(os.path.join(HERE, "references.csv"), "w", encoding="utf-8",
              newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(chosen[0].keys()))
        w.writeheader()
        w.writerows(chosen)

    with open(os.path.join(HERE, "references.md"), "w", encoding="utf-8") as f:
        f.write("# References\n\n")
        f.write("Indexed literature retrieved through Europe PMC on "
                f"{date.today().isoformat()}. Every entry carries a DOI or a "
                "PubMed identifier; records without either were excluded "
                "rather than cited. Entries are the most-cited indexed "
                "articles for each claim group, so the ordering reflects "
                "citation count, which measures attention rather than "
                "correctness. No blog, wiki or unsourced page is cited.\n\n")
        f.write("This file is a **pool**, not the report's bibliography. "
                "Ranking by citation count favours well-known reviews over "
                "papers that address this project's specific claim, so some "
                "entries here are broad or methodological and are not on "
                "topic. The report cites only the entries it actually uses, "
                "and each citation must support the sentence it is attached "
                "to.\n")
        i = 0
        for group in sorted({c["group"] for c in chosen}):
            f.write(f"\n## {GROUP_TITLES.get(group, group)}\n\n")
            for c in [c for c in chosen if c["group"] == group]:
                i += 1
                ident = (f"doi:{c['doi']}" if c["doi"]
                         else f"PMID:{c['pmid']}")
                extra = f" PMID:{c['pmid']}" if c["doi"] and c["pmid"] else ""
                f.write(f"{i}. {c['title']}. *{c['journal']}* "
                        f"{c['year']}. {ident}.{extra} "
                        f"Cited {c['cited_by_count']} times.\n")

    groups = sorted({c["group"] for c in chosen})
    print(f"references: {len(chosen)} entries over {len(groups)} claim groups")
    print(f"  entries with a DOI:  {sum(1 for c in chosen if c['doi'])}")
    print(f"  entries with a PMID: {sum(1 for c in chosen if c['pmid'])}")
    print(f"  articles available:  {len(arts)}  "
          f"(with an identifier: {sum(len(v) for v in by_group.values())})")
    print("wrote report/references.md, report/references.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
