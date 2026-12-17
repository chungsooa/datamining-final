# Method comparison notes v1

- date: 2026-12-17
- species: Homo sapiens only. CTD rows for other species are counted per chemical but never pooled with human rows, because the Entrez id differs between species and joining by symbol would merge them.
- genes are joined on Entrez id, never on symbol.

## Chemicals and node counts

| Chemical | Human genes (CTD) | Pathways | Other-species genes |
|---|---|---|---|
| bifenthrin | 51 | 21 | 178 |
| deltamethrin | 62 | 65 | 9309 |
| permethrin | 385 | 46 | 1934 |
| piperonyl butoxide | 12 | 17 | 464 |
| prallethrin | 6 | 4 | 13 |

## Do the three methods agree?

- pairs in the top three by **all three** methods: bifenthrin + deltamethrin, deltamethrin + permethrin
- pairs in the top three by **only one** method: bifenthrin + prallethrin
- **methods 1 and 2 are not ranked.** Gene nodes come only from ['CTD']. A single-database ranking cannot be told apart from that database's coverage, so the rank column is NA.

## Attempt table

| Method | Result | What it assumes | Limitation |
|---|---|---|---|
| 1. shared gene count | counted, not ranked | that a larger intersection means a closer relationship | a heavily studied chemical has more genes, so the count partly measures research attention |
| 2. Jaccard similarity | counted, not ranked | that dividing by the union removes the size advantage | a chemical with very few genes can score high on one or two shared genes |
| 3. shared pathway count | ranked | that pathway membership carries the comparison upward | pathways nest inside one another, so several shared pathways can be one fact counted repeatedly; membership is not mechanism |

## Rules applied

- Genes joined on Entrez id. CTD's export is mostly mouse and rat, and symbol joining would have merged them with human genes.
- Missing values are written NA and never as 0.
- A ranking is withheld where the nodes come from one database.
- Shared genes whose support on both sides rests on a single PubMed id are counted in `shared_genes_resting_on_one_pmid`, because one paper cited twice is one observation.
- Ties are reported as ties. Where every pair ties, that is the result.
