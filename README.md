# A shared clearance route between pyrethroid insecticides and psychotropic drugs

Final project for the data-mining course. Public-database evidence is integrated
to ask whether pyrethroid insecticides, the synergist piperonyl butoxide, and
prescribed psychotropic drugs can interact through the enzymes that clear them,
and whether people differ in that route.

## Layout

| folder | contents |
|---|---|
| `data/` | tables extracted from public databases. These are inputs; nothing here is computed by this project except where a filename says so. |
| `experiment/` | every script that was run, the logs they wrote, the intermediate tables, the figures, and `failed_attempts/` with the versions that did not work. |
| `skill/` | what the report-writing model reads: instructions, outline, style rules, the generated fact sheet, and the prompt. |
| `report/` | the final report, in English. |
| `coursework/` | the classroom practice files this project grew out of: lecture material, earlier spreadsheets, scratch scripts and `failed_attempts/`. Nothing in the four folders above reads from here. It is kept so the working history is visible, not because the report depends on it. |

`MANIFEST.csv` records the one-off step that chose which coursework files were
copied into the submission folders and which were left out, with a checksum for
each. It is a record of that selection, not a listing of the repository as it
stands now.

## Databases used

GEO (GSE251778), CTD, STRING v12.5, KEGG, PubChem, Enrichr, INCB Green and
Yellow lists, Expression Atlas, ChEMBL, Open Targets, GWAS Catalog, UniProt,
Europe PMC, and — where the separate collection step has been run — CPIC,
PharmGKB, AOP-Wiki and Reactome.

Access dates and the identifier used for each join are in
`experiment/search_log.md` and the per-database logs beside it. Row counts are in
`skill/report_facts.md`.

### A note on where the collection ran

The analysis machine's network allowed only EBI-hosted services
(`www.ebi.ac.uk`). Everything reachable from there — ChEMBL, Open Targets, GWAS
Catalog, UniProt, Europe PMC — was collected by the scripts in `experiment/`.
The rest was collected on a second machine using the prompts in
`experiment/codex_prompts/`. Both write into `data/` with the same column
schemas, so the analysis does not care which machine a table came from.

## Reproducing the report

Nothing below needs network access: the collected tables are committed.

```bash
pip install -r requirements.txt             # matplotlib, numpy, openpyxl

cd experiment
python3 build_gene_evidence_table_v3.py     # gene x database evidence table
python3 build_ctd_pair_shared_genes_v3.py   # shared CTD target genes per pair
python3 build_combination_candidates_v1.py  # candidate pairs and evidence axes
python3 build_report_figures_v1.py          # the seven report figures

cd ../skill
python3 build_report_facts.py               # the numbers the report may state
python3 build_data_dictionary.py            # what each table holds

# then either
python3 run_solar.py                        # needs UPSTAGE_API_KEY
# or follow route A in skill/prompt.md and paste the files into Solar Pro4
python3 run_solar.py --check                # word count per section vs the caps
```

Each build script writes a log beside itself with a self-check table. If a check
says FAIL, the output is not trustworthy and the reason is in the log.

`python3 experiment/verify_reproduction.py` runs all six build steps, compares
the rebuilt outputs with the committed ones byte for byte, and scans every log
for failed checks. It writes `experiment/reproduction_check.md`. Only the figure
step needs the pinned package versions; the tables and the fact sheet rebuild on
the standard library alone.

## Refreshing the data

The `query_*.py` scripts in `experiment/` re-fetch from the public APIs. They are
rate-limited, log their failures, and write the same filenames, so the report can
be rebuilt on newer data by rerunning them and then the build scripts above.
`query_europepmc_v1.py` caches its answers in `europepmc_cache_v1.json`; delete
that file to force a fresh fetch.

## What this project does not show

The report's limitations section is the honest version, generated from the data.
In short: GSE251778 is a depression cohort, not an exposure cohort; no mixture
was measured here; receptor induction and enzyme inhibition pull in opposite
directions and the net effect is not predicted; and seven of the twenty-four
genes are Y-linked and track sex rather than chemistry.
