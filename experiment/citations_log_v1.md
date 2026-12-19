# Citation lookup log v1

Source: Europe PMC REST `search`, `EXT_ID:<pmid> AND SRC:MED`, resultType core. Retrieved 2026-12-19.

## Self-check

| check | value | pass |
|---|---|---|
| candidate numbers scanned out of the citing files | 7 | - |
| resolved to an article | 7 | yes |
| rows with a non-empty author string | 7 | yes |
| rows with a journal and a year | 7 | yes |

## Caveats that must reach the report

- The numbers were scraped out of the files that cite them, so a seven or eight digit number that is not a PMID is offered to Europe PMC and dropped when it is not known. The dropped list is above.
- A citation here is the record Europe PMC holds, not a reading of the article. Which articles were read, and what they were read for, is in `data/substrate_literature_v1.csv`.
