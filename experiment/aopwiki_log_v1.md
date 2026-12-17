# AOP-Wiki collection log v1

- date: 2026-12-17
- endpoints: `https://aopwiki.org/aops.json`, `events.json`, `stressors.json`
- failed requests: 0

## Rows written

| File | Rows |
|---|---|
| `aopwiki_aops_v1.csv` | 598 |
| `aopwiki_neurotox_aops_v1.csv` | 189 |
| `aopwiki_key_events_v1.csv` | 155 |
| `aopwiki_stressors_v1.csv` | 884 |
| `aopwiki_pyrethroid_match_v1.csv` | 8 |
| `aopwiki_geo_gene_overlap_v1.csv` | 1 |

- nervous-system AOPs: 189 of 598
- stressors matching this project's compounds: 8

| Stressor | Matched compound |
|---|---|
| Deltamethrin | deltamethrin |
| Bifenthrin | bifenthrin |
| Cypermethrin | permethrin |
| Esfenvalerate | esfenvalerate |
| Lambda-Cyhalothrin | cyhalothrin |
| Permethrin | permethrin |
| Piperonyl butoxide | piperonyl butoxide |
| Pyrethrins and Pyrethroids | pyrethroid |

- panel genes named in a nervous-system key event: SLC6A3
- of those, in the GSE251778 set: none

## Checks

| Check | Result |
|---|---|
| AOP list downloaded in full | PASS |
| every neurotoxicity row records the term that matched | PASS |
| no request failed | PASS |

## Caveats that must reach the report

- The nervous-system subset comes from a keyword filter on AOP titles and abstracts, not from an AOP-Wiki category. The term that matched is on every row so the filter can be checked, and the count must be described as 'AOPs whose text mentions the nervous system', not as 'neurotoxicity AOPs' as if curated.
- AOP-Wiki's JSON does not expose a gene field. The gene overlap is a symbol match in free text, which will both miss genes written by another name and catch abbreviations that are not genes. It is a pointer for reading the pathway, not evidence of a gene-pathway link, and must never be counted alongside the curated databases.
- An AOP is a description of a plausible causal chain, not a measurement. Many carry no OECD endorsement. The status columns are kept and should be quoted when an AOP is cited.
- 8 stressor entries match this project's compounds. If that number is small or zero, say so plainly: it means the route this project assembled is not yet described as an AOP, which is a finding about the literature, not a weakness in the evidence.
