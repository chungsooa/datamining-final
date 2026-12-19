# Assay roles log v1

Every PubChem record in `pubchem_cyp_assays_v1.csv` classified by what its assay measured. The classification is by assay name, the only field that says what was done.

## Self-checks

| check | value | result |
|---|---|---|
| records read | 292 | - |
| records classified | 292 | PASS |
| assay names matching no rule | 1 | CHECK |
| assays that test substrate status | 0 compounds | CHECK |

Assay names matching no rule:

- `null from US Patent US9138393-B2: "Cosmetic compositions containing substituted azole and methods for improving the appe`

## Records per endpoint

| endpoint | records |
|---|---|
| enzyme_activation | 1 |
| enzyme_activity_inhibition | 7 |
| enzyme_induction_gene_expression | 88 |
| enzyme_induction_via_pxr | 2 |
| enzyme_inhibition_or_substrate_turnover | 1 |
| enzyme_or_receptor_inhibition | 126 |
| receptor_agonism | 62 |
| receptor_binding | 2 |
| transporter_cell_viability | 2 |
| unclassified | 1 |

## CYP3A4, by compound and endpoint

| compound | endpoint | Active | Inactive | range (uM) |
|---|---|---|---|---|
| bifenthrin | enzyme_induction_gene_expression | 4 | 0 | 3.43845-11.32 |
| bifenthrin | enzyme_or_receptor_inhibition | 1 | 2 | 56.9277-56.9277 |
| deltamethrin | enzyme_or_receptor_inhibition | 0 | 4 | NA |
| permethrin | enzyme_induction_gene_expression | 1 | 3 | 22.5783-22.5783 |
| permethrin | enzyme_induction_via_pxr | 0 | 1 | NA |
| permethrin | enzyme_or_receptor_inhibition | 0 | 4 | NA |
| piperonyl butoxide | enzyme_activation | 0 | 1 | NA |
| piperonyl butoxide | enzyme_activity_inhibition | 1 | 0 | 0.849647-0.849647 |
| piperonyl butoxide | enzyme_induction_gene_expression | 4 | 0 | 2.08588-3.65734 |
| piperonyl butoxide | enzyme_induction_via_pxr | 0 | 1 | NA |
| piperonyl butoxide | enzyme_inhibition_or_substrate_turnover | 1 | 0 | 0.5012-0.5012 |
| piperonyl butoxide | enzyme_or_receptor_inhibition | 7 | 0 | 0.0453-3 |
| piperonyl butoxide | unclassified | 1 | 0 | 3-3 |
| prallethrin | enzyme_induction_gene_expression | 3 | 1 | 2.84101-14.0582 |
| prallethrin | enzyme_or_receptor_inhibition | 3 | 0 | 7.59824-8.8776 |

## Caveats that must reach the report

1. **No assay in this collection tests substrate status.** The one screen whose title mentions substrates, *qHTS Assay for Inhibitors and Substrates of Cytochrome P450 3A4*, reports a single activity outcome and cannot be separated into the two. Whether a pyrethroid is a substrate of CYP3A4 is therefore **not measured anywhere in this project**; the only support for it is indexed literature, and it must be reported as literature.
2. **Active means different things in different rows.** On an antagonist assay it means the compound inhibited the enzyme; on a gene-expression assay it means the compound changed how much enzyme the cell made. Counting the two together, as an earlier version of the combination argument did, produces a number that means nothing.
3. **Inactive on an inhibition assay does not mean the compound is unaffected by the enzyme.** It means the compound did not inhibit it. A substrate is expected to be Inactive on an inhibition screen, so an Inactive record is consistent with a substrate role rather than evidence against one.
4. ChEMBL's curated metabolism tables (`chembl_metabolism_v1.csv`, `chembl_cyp_metabolism_v1.csv`) contain **no record for any of the five study compounds**, so no curated substrate annotation exists for them in this project either.
