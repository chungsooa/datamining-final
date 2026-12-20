# A shared clearance route between pyrethroid insecticides and psychotropic drugs

Final project for the data-mining course. Public-database evidence is integrated
to ask whether pyrethroid insecticides, the synergist piperonyl butoxide, and
prescribed psychotropic drugs can interact through the enzymes that clear them,
and whether people differ in that route.

## If you are grading this

**To reproduce the report:** hand this repository's link to a coding agent and
ask it to read **`skill/evidence-report/SKILL.md`** and write the English
report from it. That file is the instruction sheet; `skill/SKILL.md` is only a
folder index that points at it. The agent needs nothing else from a person: the
collected tables, the figures and the fact sheet are all committed, and
`skill/prompt.md` holds the exact brief, for a model with an API key and for one
being pasted into by hand.

**Who wrote what.** Two things can be checked and one is reported. `git log`
shows one commit of 2026-11-23, authored under the project owner's own name,
carrying the coursework collection - the GEO, CTD, STRING, KEGG and Enrichr
queries - and it shows that everything from 2026-12-17 on was committed by
Claude: the rest of the collection scripts, the analysis, the instruction
sheet, the fact sheet, the figures and the checker, built in a cloud
container. `git log` on any file in `experiment/` says which of the two it
belongs to. What `git log` cannot show is which assistant sat at which machine;
the project owner reports that the 2026-11-23 collection scripts were written
with Codex, on a university machine. The final report in `report/` is written
by **Solar Pro4** reading `skill/`. No person edits the report: a wrong
sentence is fixed by changing a rule in `skill/` and generating again.

**Does that hold on another model?** It was tested rather than asserted. A
Claude agent that knew nothing about the project was given `skill/prompt.md` and
nothing else; it proposed the same combination for the same reasons, listed the
same counter-examples, stated the same database count, passed the checker and came in
under the page cap. Its output is kept at
`experiment/crosscheck/report_claude_v1.md`, as a record of the test and not as
a report; `report/` holds the final report alone. Details are under "Does the
skill reproduce on another model?" below.

**What it is built on:** 18 public databases, listed under "Databases used".

**Where each scoring item is answered.** One row per item, with the thing to
open rather than a claim about it.

| scoring item | where it is answered |
|---|---|
| Diversity of databases | 18 of them, listed under "Databases used" below and in Table 1 of the report. Every row has an extract file in `data/`; a database with no extract is not counted. `skill/report_facts.md` derives the count, so the title, the abstract and section 2 cannot disagree |
| Linkage between databases | `experiment/fig_05_integration_map.png` draws every join actually performed and the identifier each was made on. Section 3 of the report walks it. The joins are on Entrez GeneID, CAS number, UniProt accession and PMID, and the places a join failed are written down rather than dropped |
| Visualisation with matplotlib | 15 figures in the report, built by the scripts in `experiment/`; `experiment/figure_notes_v1.md` gives, for each, what it shows and what it cannot be used to say. Every figure carries its source and retrieval date, and missing data is drawn as missing |
| Reproducibility through the skill | `skill/evidence-report/SKILL.md` is the instruction sheet; `python3 experiment/verify_reproduction.py` reruns the build and compares every output byte for byte; `python3 experiment/check_instructions_v1.py` checks the instruction files against the script that enforces them. Tested on a second model - see above |
| Extra credit | Section 6 (psychiatric association, Figure 13 and Table 4) and section 7 (interindividual variation, Figures 14-15 and Table 5). The report is held under the page cap by `report/estimate_pages.py`, and the paper size (A4), the body size, table and caption sizes, line spacing and margins are fixed in `report/reference.docx` rather than left to a converter default |

**The three files worth opening first:** `skill/evidence-report/SKILL.md` for
the rules the report obeys, `skill/report_facts.md` for every number it is
allowed to state and the caveats it must carry, and `experiment/attempt_log.md`
for what was tried, what went wrong and what changed because of it.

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

### One figure that is not in the report

`experiment/structures_2d_v1.png` draws the five study compounds as 2D
structures and picks out, in orange, the methylenedioxyphenyl group on
piperonyl butoxide. That group is the classic cytochrome P450 inhibition
motif, and it is the structural side of the split this project keeps meeting:
on CYP3A4 inhibition endpoints piperonyl butoxide is Active 7 times out of 7
and permethrin 0 times out of 4. The drawing shows a difference in structure
and not a measurement; in particular it does not show that the pyrethroids
are substrates, which nothing here measured.

It is **reference material for this repository and is not in the report**:
the report's figures are fixed by `skill/outline.md`, and nothing in `skill/`
or `skill/report_facts.md` mentions this one. Regenerate it with

```bash
cd experiment && python3 build_structures_figure_v1.py --overwrite
```

It is deliberately **not** in the reproduction check. Its bytes come from
RDKit's own drawing code, so a different RDKit or cairo build would report it
as CHANGED, and that would be a failing row for a figure the report does not
use. Everything the report stands on is in the check.

### Which version of a script is the final one

Nothing in `experiment/` is deleted when a later version replaces it. Three of
this project's findings are corrections of an earlier script, and
`experiment/attempt_log.md` cites those scripts by name, so the superseded
versions are the record of what was tried rather than clutter. Eight filenames
therefore come in two, three or four versions. This table says which one the
report stands on; `experiment/script_versions_v1.py` writes it, checks it
against the folder and against the steps the reproduction runs, and fills the
`note` column of `MANIFEST.csv` with the same answer.

<!-- begin script versions (experiment/script_versions_v1.py) -->

| family | the one to read | what it does |
|---|---|---|
| `add_entrez_ids_mygene*` (4 files) | `add_entrez_ids_mygene_v3.py` | resolves gene symbols to Entrez IDs through MyGene.info and writes `data/gene_ids_v3.csv`. The gene list the report is built on is `data/union_gene_ids_v1.csv`, from `map_union_genes_v1.py` |
| `query_ctd_gene_first*` (3 files) | `query_ctd_gene_first_v3.py` | queries CTD gene-first and writes `ctd_gene_chemical_v3.csv` and `ctd_pyrethroid_hits_v3.csv` |
| `ctd_overlap_stats*` (2 files) | `ctd_overlap_stats_v2.py` | counts how far the CTD exports overlap the 24-gene panel |
| `build_gene_evidence_table*` (2 files) | `build_gene_evidence_table_v3.py` | builds the per-gene evidence table the report's first figure draws from; the reproduction runs it as its first build step |
| `build_network*` (3 files) | `build_network_v3.py` | draws the early STRING/CTD network panels (`fig_network_A_geo_genes_v3.png` and the two beside it) |
| `build_repo*` (2 files) | `build_repo_v6.py` | assembled the submission folders when they lived under `repo/` |
| `_an.py`, `_an2.py`, `_an3.py`, `_raw.py`, `inspect_ctd.py`, `inspect_ctd2.py`, `test_mygene_lookup.py` | none of them | nothing that survives |

<!-- end script versions -->

Every figure and table in the report is built by a script the reproduction
runs, and `experiment/reproduction_check.md` lists those by name: a script
that is not in that list did not make anything the report shows.

## Databases used

**18 databases.** They are the rows of Table 1, which is built from
`skill/report_facts.md`; `n_databases` there is the single value the title, the
abstract and section 2 all use, and it is the authority if this paragraph ever
falls behind it. They are GEO (GSE251778), CTD, STRING v12.5,
KEGG, Reactome, Open Targets, GWAS Catalog, UniProt Proteins API, ChEMBL,
PubChem BioAssay, Europe PMC, CPIC, AOP-Wiki, Enrichr/LINCS, RCSB PDB,
ClinicalTrials.gov, ClinPGx and EPA CompTox / ToxCast (InvitroDB).

Two further sources are used but not counted as databases: the INCB Green and
Yellow lists, which are PDFs read by hand, and the figure and log files in
`experiment/`. Expression Atlas and TCGA/GDC/cBioPortal were read early and
dropped — baseline tissue expression and tumour tissue do not speak to a blood
transcriptome in depression — and the report says so rather than implying they
held nothing. PharmGKB is no longer a separate source: it is now ClinPGx, and
`api.pharmgkb.org` no longer answers.

Access dates and the identifier used for each join are in
`experiment/search_log.md` and the per-database logs beside it. Row counts are in
`skill/report_facts.md`.

### A note on where the collection ran

Until 2026-12-17 the container's network allowed only EBI-hosted services
(`www.ebi.ac.uk`), so ChEMBL, Open Targets, GWAS Catalog, UniProt and Europe
PMC could be collected from it and CPIC, PubChem BioAssay, AOP-Wiki and
Reactome could not. The four prompts in `experiment/codex_prompts/` were
written to collect those four on a second machine, with the column schemas
fixed in advance so that either machine's output would drop into `data/`
unchanged.

**They were not used.** The allowed-host list was extended on 2026-12-17 and
the four were collected in the same container as everything else, by
`query_cpic_v1.py`, `query_pubchem_bioassay_v1.py`, `query_aopwiki_v1.py` and
`query_reactome_v1.py` (commit `9886f0b`). The prompts are kept as the record
of a plan that the network change made unnecessary, and no table in `data/`
comes from them.

## Reproducing the report

Nothing below needs network access: the collected tables are committed.

```bash
pip install -r requirements.txt             # matplotlib, numpy, openpyxl, rdkit

cd experiment
python3 build_gene_evidence_table_v3.py     # gene x database evidence table
python3 build_ctd_pair_shared_genes_v3.py   # shared CTD target genes per pair
python3 classify_assay_roles_v1.py          # what each PubChem assay measured
python3 build_shared_nodes_v1.py            # the three methods, side by side
python3 build_ctd_sensitivity_v1.py         # the same three without CTD
python3 build_combination_candidates_v1.py  # candidate pairs and evidence axes
python3 build_report_figures_v1.py          # figures 1 to 7
python3 build_method_comparison_figure_v1.py
python3 build_ctd_sensitivity_figure_v1.py
python3 build_assay_roles_figure_v1.py      # inhibition / induction / receptor
python3 build_cpic_population_figure_v1.py  # CPIC allele frequencies by group
python3 build_y_confound_figure_v1.py       # Reactome with and without Y genes
python3 build_upset_figure_v1.py           # gene-set overlap, UpSet
python3 build_pxr_measurements_figure_v1.py # every PXR and CYP3A4 concentration
python3 build_docking_figure_v1.py          # needs the docking outputs below
python3 build_docking_size_figure_v1.py     # score against molecular size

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

The docking experiment is a separate step because it takes about half an hour
and needs two things pip cannot supply: AutoDock Vina, installed with the system
package manager (`apt-get install autodock-vina`), and Open Babel for the pdbqt
conversion.

```bash
cd experiment
python3 prepare_docking_inputs_v1.py        # structures and ligands
python3 run_docking_v1.py                   # 2 enzymes x 8 ligands x 3 seeds
```

Its outputs are committed but are not part of the byte-for-byte check below:
AutoDock Vina's result depends on the build and the processor as well as on the
seed, so the procedure is fixed and written down (`experiment/docking_log_v1.md`)
rather than the bytes being guaranteed.

`python3 experiment/verify_reproduction.py` runs every build step, compares
the rebuilt outputs with the committed ones byte for byte, and scans every log
for failed checks. It writes `experiment/reproduction_check.md`. Only the figure
step needs the pinned package versions; the tables and the fact sheet rebuild on
the standard library alone.

It prints the installed matplotlib and numpy against the pinned ones before it
starts, and if a figure comes back changed on another version it says so in the
failure itself: a run where only the `.png` rows differ has reproduced every
number the report states. A grader on matplotlib 3.10.9 met `PROBLEMS: 16` with
that explanation eight lines away, which is why it is now in the message.

## Refreshing the data

The `query_*.py` scripts in `experiment/` re-fetch from the public APIs. They are
rate-limited, log their failures, and write the same filenames, so the report can
be rebuilt on newer data by rerunning them and then the build scripts above.
`query_europepmc_v1.py` caches its answers in `europepmc_cache_v1.json`; delete
that file to force a fresh fetch.

`query_clinicaltrials_v1.py`, `query_clinicaltrials_products_v1.py`,
`query_clinpgx_v1.py` and `query_toxcast_v1.py` are the four added last; all are stdlib-only and write their logs beside
themselves. `query_toxcast_v1.py` resolves each compound's DTXSID by name
through the dashboard's own search, so no identifier is hard-coded.

`query_citations_v1.py` is the one to rerun after adding a paper to the
analysis. It reads the PMIDs out of the files that cite them and writes the
full bibliographic record of each to `data/citations_v1.csv`, which is where
the report's reference list is copied from.

## Does the skill reproduce on another model?

The report is written by a model reading `skill/`, and a grader may hand the
repository to a different agent than the one it was built for. So it was tried:
on 2026-12-19 a Claude agent with no knowledge of the project was given
`skill/prompt.md` and nothing else and asked to write the report. Its output is
in `experiment/crosscheck/report_claude_v1.md`, kept as evidence rather than as a
deliverable.

It proposed the same combination, permethrin + piperonyl butoxide, for the same
reasons in the same order, listed the same counter-examples including the ones
that weaken the pair, stated the same database count, passed
`build_report.py --check` with no problems, and converted inside the 20-page
cap. The conclusions did not move.

That report is kept exactly as it was generated, so it is checked against the
rules of the day it was written, and four rules have changed since. Section
9's table has been cut from every caveat to the twelve whose discovery changed
an answer, the word targets have been cut to what the paper holds, and a
caption is now two sentences of at most 50 words. So `build_report.py --check`
reports findings against it on exactly those counts - the length of that
table, two captions over the new caption cap, two captions written as a single
sentence, and its length in pages at the targets that hold now - and nothing
else. `report/estimate_pages.py` converts it with section 9 brought to the
current rule, and the conversion in this project's container comes in under
the cap of 20. The page count moves by a page or two with the machine that
converts it: font substitution and paper size, not content. The estimate the
checker prints without converting is fitted to the longest of the machines
this template has been converted on, so a report that passes the estimate
passes the conversion.

It also found four faults in the instructions, which are fixed and recorded in
`experiment/attempt_log.md` rows 73 to 76: stale numbers left in example
sentences, two files carrying the same word caps with different values, a
caveat-numbering rule that collided with the number check, and a table whose
stated source was a file the writing step is forbidden to read.

## What this project does not show

The report's limitations section is the honest version, generated from the data.
In short: GSE251778 is a depression cohort, not an exposure cohort; no mixture
was measured here; receptor induction and enzyme inhibition pull in opposite
directions and the net effect is not predicted; and seven of the twenty-four
genes are Y-linked and track sex rather than chemistry.
