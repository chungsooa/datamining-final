# Reactome enrichment log v1

- date: 2026-12-17
- endpoint: `https://reactome.org/AnalysisService/identifiers/projection`
- species: Homo sapiens; FDR cutoff 0.05
- failed requests: 0

## Gene sets

| Set | Genes submitted | Not mapped | Pathways returned | FDR < 0.05 |
|---|---|---|---|---|
| `geo_24_all` | 24 | 7 | 119 | 49 |
| `geo_17_nonY` | 17 | 4 | 101 | 5 |
| `adme_panel` | 12 | 0 | 51 | 35 |
| `string_neighbour` | 9 | 1 | 146 | 98 |

## Most significant pathway per gene set

| Set | Pathway | Found / total | FDR |
|---|---|---|---|
| `geo_24_all` | NGF-stimulated transcription | 5 / 56 | 5.28e-06 |
| `geo_17_nonY` | NGF-stimulated transcription | 5 / 56 | 7.23e-07 |
| `adme_panel` | Nuclear Receptor transcription pathway | 9 / 86 | 4.53e-14 |
| `string_neighbour` | NGF-stimulated transcription | 5 / 56 | 2.53e-07 |

## Checks

| Check | Result |
|---|---|
| every gene set returned pathways | PASS |
| every significant row has an FDR below the cutoff | PASS |
| no request failed | PASS |

## Caveats that must reach the report

- This is over-representation of a gene list against Reactome's annotation, not a measurement in any sample. A pathway is enriched because several submitted genes are annotated to it, which partly reflects how well that pathway has been studied.
- Reactome and the earlier Enrichr run are not independent evidence of each other: they share much of their underlying annotation. Reactome is reported here because it applies its own FDR correction, not because it confirms Enrichr.
- Genes that Reactome could not map are counted in the table above. A small gene set with unmapped members makes every p-value less stable, so the found/total column is reported beside each result.
- The ADME panel was chosen because of the mechanism this project argues for, so finding it enriched for drug metabolism is expected and is not evidence for the argument. It is reported as a check that the panel is what it claims to be.
