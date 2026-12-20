# Reproduction check

Run 2026-12-20 by `experiment/verify_reproduction.py`.

No network calls. Collection scripts were not run; the committed tables in `data/` are the inputs.

## Build steps

| step | result |
|---|---|
| `build_gene_evidence_table_v3.py` | ok |
| `build_ctd_pair_shared_genes_v3.py` | ok |
| `classify_assay_roles_v1.py` | ok |
| `build_shared_nodes_v1.py` | ok |
| `build_combination_candidates_v1.py` | ok |
| `build_report_figures_v1.py` | ok |
| `build_method_comparison_figure_v1.py` | ok |
| `build_ctd_sensitivity_v1.py` | ok |
| `build_ctd_sensitivity_figure_v1.py` | ok |
| `build_assay_roles_figure_v1.py` | ok |
| `build_cpic_population_figure_v1.py` | ok |
| `build_y_confound_figure_v1.py` | ok |
| `build_upset_figure_v1.py` | ok |
| `build_docking_figure_v1.py` | ok |
| `build_docking_size_figure_v1.py` | ok |
| `build_pxr_measurements_figure_v1.py` | ok |
| `build_report_facts.py` | ok |
| `build_data_dictionary.py` | ok |

## Byte-level comparison of rebuilt outputs

Running under matplotlib 3.11.2 (pinned 3.11.2); numpy 2.5.3 (pinned 2.5.3).

| output | status |
|---|---|
| `gene_evidence_table_v3.csv` | identical |
| `gene_evidence_db_coverage_v3.csv` | identical |
| `ctd_pair_shared_genes_v3.csv` | identical |
| `ctd_pair_shared_genes_long_v3.csv` | identical |
| `combination_candidates_v1.csv` | identical |
| `pubchem_assay_roles_v1.csv` | identical |
| `pubchem_role_summary_v1.csv` | identical |
| `chemical_node_sets_v1.csv` | identical |
| `pair_shared_nodes_v1.csv` | identical |
| `method_comparison_v1.csv` | identical |
| `ctd_sensitivity_v1.csv` | identical |
| `compound_enzyme_links_v1.csv` | identical |
| `fig_01_db_coverage.png` | identical |
| `fig_02_psychiatric_landscape.png` | identical |
| `fig_03_variability.png` | identical |
| `fig_04_mechanism_chain.png` | identical |
| `fig_05_integration_map.png` | identical |
| `fig_06_literature_support.png` | identical |
| `fig_07_combination_axes.png` | identical |
| `fig_08_method_comparison_v1.png` | identical |
| `fig_09_ctd_sensitivity_v1.png` | identical |
| `fig_12_assay_roles_v1.png` | identical |
| `fig_13_cpic_populations_v1.png` | identical |
| `fig_14_y_confound_v1.png` | identical |
| `fig_16_gene_set_overlap_v1.png` | identical |
| `fig_10_docking_two_enzymes_v1.png` | identical |
| `fig_11_docking_score_vs_size_v1.png` | identical |
| `fig_15_pxr_cyp_measurements_v1.png` | identical |
| `report_facts.md` | identical |

## Self-checks reported by each log

| log | FAIL rows | CHECK rows |
|---|---|---|
| `opentargets_log_v1.md` | 0 | 0 |
| `gwas_catalog_log_v1.md` | 0 | 1 |
| `uniprot_variation_log_v1.md` | 0 | 0 |
| `chembl_log_v1.md` | 0 | 2 |
| `europepmc_log_v1.md` | 0 | 0 |
| `gene_evidence_v3_log.md` | 0 | 0 |
| `ctd_pair_shared_genes_log_v3.md` | 0 | 0 |
| `cpic_log_v1.md` | 0 | 0 |
| `pubchem_bioassay_log_v1.md` | 0 | 0 |
| `reactome_log_v1.md` | 0 | 0 |
| `aopwiki_log_v1.md` | 0 | 0 |
| `combination_candidates_log_v1.md` | 0 | 0 |
| `report_figures_log_v1.md` | 0 | 0 |
| `method_notes_v1.md` | 0 | 0 |
| `assay_roles_log_v1.md` | 0 | 2 |
| `substrate_literature_log_v1.md` | 0 | 0 |
| `docking_inputs_log_v1.md` | 0 | 0 |
| `docking_log_v1.md` | 0 | 0 |

## Instruction files against the scripts that enforce them

```
checked 15 caption-length statements, 15 image lines, 2 cap tables and 3 derived facts across 5 files the report reads

all clear - the instruction files agree with build_report.py and report_facts.md
```

## Verdict

Everything rebuilt from the committed data, byte for byte, and no self-check reported a failure.
