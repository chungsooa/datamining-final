# Method comparison notes v1

- date: 2026-12-19
- species: Homo sapiens only. CTD rows for other species are counted per chemical but never pooled with human rows, because the Entrez id differs between species and joining by symbol would merge them.
- genes are joined on Entrez id, never on symbol.

## Definitions used throughout

Two counts are easy to confuse, so the report uses one of them and names it every time.

- **gene** = one distinct Entrez gene id. This is the node set, and every count in this project called a gene count means this.
- **CTD record** = one row of CTD's chemical-gene export. A single gene can carry several rows, because CTD records each interaction type and each supporting paper separately. Row counts measure how much has been written, not how many genes there are, and must never be reported as a gene count.

## Chemicals and node counts

| Chemical | Human genes (distinct Entrez ids) | CTD records behind them | Records per gene | Pathways (top level) | Pathways if nesting kept | Other-species genes | Other-species records |
|---|---|---|---|---|---|---|---|
| bifenthrin | 51 | 79 | 1.55 | 5 | 21 | 178 | 320 |
| deltamethrin | 62 | 140 | 2.26 | 14 | 65 | 9309 | 10387 |
| permethrin | 385 | 450 | 1.17 | 14 | 46 | 1934 | 2256 |
| piperonyl butoxide | 12 | 16 | 1.33 | 1 | 17 | 464 | 559 |
| prallethrin | 6 | 7 | 1.17 | 1 | 4 | 13 | 20 |

The gene column is what every position and Jaccard value here is computed from. Within the human subset the distinct symbol count happens to equal the distinct Entrez count for all five chemicals, so joining on Entrez changes no number in this table. It matters because CTD's full export is cross-species: joining on symbol merges human ABCB1 (5243) with mouse Abcb1b (18669), and that is what the species filter and the id join together prevent.

## Do the three methods agree?

- pairs appearing in the **top three positions under all three** methods: bifenthrin + deltamethrin, deltamethrin + permethrin
- pairs in the top three positions under **only one** method: bifenthrin + prallethrin
- *Position* means where a pair sits when the ten pairs are ordered by that method's value. It is not a rank this project endorses: see below.

### None of the three methods is ranked

Every chemical reaches its nodes through one database:

```
method 1, 2   chemical -> CTD -> gene
method 3      chemical -> CTD -> gene -> KEGG/Reactome -> pathway
```

['KEGG', 'Reactome'] supply the pathway *names*, but the only thing joining a chemical to anything is CTD. So method 3 is no more independent of that coverage than methods 1 and 2. All three rank columns are NA; the position columns are reported so the instability can be seen, and the report must describe them as positions, never as ranks.

## Attempt table

| Method | Result | What it assumes | Limitation |
|---|---|---|---|
| 1. shared gene count | counted, not ranked | that a larger intersection means a closer relationship | a heavily studied chemical has more genes, so the count partly measures research attention |
| 2. Jaccard similarity | counted, not ranked | that dividing by the union removes the size advantage | a chemical with very few genes can score high on one or two shared genes |
| 3. shared pathway count | counted, not ranked | that pathway membership carries the comparison upward | Reactome pathways nest, so they are collapsed to their top-level pathway before counting; that leaves many ties, and pathway membership is still not mechanism |

## Rules applied

- Genes joined on Entrez id. CTD's export is mostly mouse and rat, and symbol joining would have merged them with human genes.
- Missing values are written NA and never as 0.
- Reactome pathways are collapsed to their top-level pathway before anything is counted, because a pathway and the pathway containing it are not two independent facts. Across the five chemicals this takes the pathway nodes from 153 to 35; the uncollapsed count is kept as `m3_shared_pathways_nested` so the change is visible. 0 significant Reactome pathways had no top-level parent in the hierarchy export and were left as themselves.
- KEGG pathways are not collapsed: the KEGG extract used here carries no parent-child relation, so there is nothing to collapse them with. This is a limitation, not a decision.
- A ranking is withheld where the chemical reaches its nodes through one database, which is the case for all three methods here.
- Shared genes whose support on both sides rests on a single PubMed id are counted in `shared_genes_resting_on_one_pmid`, because one paper cited twice is one observation.
- Ties are reported as ties. Where every pair ties, that is the result.
