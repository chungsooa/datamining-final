# GSE251778 PyDESeq2 differential expression

Access date: 2026-10-28

## Fixed settings

- Contrast: MDD vs control; control is the reference. Positive log2FC means higher in MDD.
- Selection: abs(log2FC) > 1 and padj < 0.05.
- Models: `~ group` and `~ platform + group`.
- Original count file was not modified; ENSG IDs were retained.

## Input and result checks

- Count column order matched `sample_map.csv`: yes; 169 samples.
- Input gene rows: 52237.
- `~ group` non-missing padj rows: 23936.
- `~ platform + group` non-missing padj rows: 22084.
- Missing padj is not interpreted as no effect; it is a missing statistical result.

## Selection comparison

| model | selected total | up in MDD | down in MDD |
|---|---:|---:|---:|
| ~ group | 59 | 46 | 13 |
| ~ platform + group | 53 | 35 | 18 |
| overlap | 35 | not applicable | not applicable |

## Annotation

- Separate table: `gene_annotation.csv`
- Source: MyGene.info v3 REST API
- Lookup date: 2026-10-28
- Annotation matching failures: 34233

## Input SHA-256

- count file: `c78ac40912c8077400c238f95ca3e1d53dbf12912b5d0b02b90fbf2fcdc967f7`
- sample_map.csv: `ee7c9995772667e6de8b2c28b68b9cc662c53621f5e0ab224d8b9645b13dceae`

## Package versions

- pydeseq2: 0.5.4
- pandas: 3.0.6
- numpy: 2.5.3
- matplotlib: 3.11.2
- requests: 2.34.2

## Outputs

- `results_group_only_all.csv`, `results_group_only_selected.csv`
- `results_platform_group_all.csv`, `results_platform_group_selected.csv`
- annotated result variants
- `model_selection_comparison.csv`
- `gene_annotation.csv`
- `volcano_pydeseq2.png`
- Code: `run_pydeseq2_gse251778.py`
