# Substrate literature log v1

Retrieved 2026-12-18 from Europe PMC (`https://www.ebi.ac.uk/europepmc/webservices/rest/search`).

## Why this file exists

The combination argument needs one compound to be a **substrate** of CYP3A4.
No assay in this project measures substrate status, and ChEMBL's curated
metabolism tables hold no record for any of the five study compounds, so this
leg of the argument is literature. An earlier draft stated it as *"115 Europe
PMC articles, the most of the five compounds"*. That is a count of how much
has been published, not evidence that permethrin is a substrate, and
`skill/evidence-report/SKILL.md` section 5.1.1 forbids using a citation count
as the strength of an argument. The count was withdrawn and four papers were
read instead.

## Queries run

| # | query | results looked at |
|---|---|---|
| 1 | `TITLE_ABS:"permethrin" AND TITLE_ABS:"CYP3A4" AND TITLE_ABS:"human"` | 8 |
| 2 | `TITLE_ABS:"pyrethroid" AND TITLE_ABS:"CYP3A4" AND TITLE_ABS:"metabolism"` | 8 |
| 3 | `TITLE_ABS:"piperonyl butoxide" AND TITLE_ABS:"CYP3A4"` | 3 |

Each hit's title and abstract were read. Papers were kept only where the
abstract states what was measured in a human system. The four kept papers are
in `data/substrate_literature_v1.csv` with a one-line statement of what each
measured and a caveat line.

The citation-ranked pool in `report/references.md` was **not** used for this.
Searching the same claim there returns endocrine-disruption reviews and
insect P450 papers at the top, because that pool is ordered by citation
count. That is the failure section 5.1.1 of the skill describes.

## What was kept, and what each paper does to the argument

| PMID | year | what it measured | effect on the argument |
|---|---|---|---|
| 29779438 | 2019 | permethrin and deltamethrin metabolism by individually expressed human CYP enzymes | **supports**, with a limit: CYP3A4 metabolises permethrin but is a minor contributor; CYP2C19 had the highest intrinsic clearance |
| 24548679 | 2014 | permethrin enantiomers in human liver microsomes and recombinant CYP3A4 and CYP2C19, with ketoconazole inhibition | **supports**: recombinant human CYP3A4 catalyses the reaction, and inhibiting CYP slows it |
| 18948380 | 2009 | intrinsic clearance of seven pyrethroids in rat and human hepatic microsomes, oxidative versus hydrolytic | **supports** oxidative (CYP) clearance in human microsomes, but does not name an isoform, and reports rat clearance 5-15x human |
| 19249324 | 2009 | CYP3A4 expression in primary human hepatocytes after pyrethroid exposure, with PXR involvement | **counter-evidence**: the pyrethroids themselves induce CYP3A4, the opposite direction to the synergist's inhibition |

## Self-checks

| check | value | result |
|---|---|---|
| papers kept | 4 | - |
| papers with both a PMID and a DOI | 4 | PASS |
| papers measured in a human system | 4 | PASS |
| papers that are counter-evidence | 1 | PASS - a supporting-only list would be a warning sign |
| citation counts used as evidence strength | 0 | PASS |

## Caveats that must reach the report

1. **CYP3A4 is not permethrin's main clearance route.** The strongest paper
   here puts the highest intrinsic clearance on CYP2C19, with CYP2B6 also
   ahead of CYP3A4. The shared route the combination argues for is a real but
   secondary one, and the report must say so rather than implying CYP3A4 is
   the route.
2. **The direction is contested in the literature too, not only in the assay
   records.** PMID 19249324 reports that pyrethroids induce CYP3A4 in primary
   human hepatocytes. Induction raises enzyme activity; the synergist lowers
   it. Neither this project's data nor these papers say which dominates in a
   mixture.
3. **Slower metabolism is not simply more harm.** PMID 24548679 notes that
   ester cleavage detoxifies the acute neurological effect while the
   metabolites formed are oestrogenic. "Less metabolism therefore more
   neurotoxicity" is a hypothesis, and the papers read here do not settle it.
4. This table was assembled by reading abstracts, not by an automated
   extraction. It is reproducible in the sense that the queries are recorded
   above and return the same papers; the selection among the hits was a
   judgement and is recorded as such.
