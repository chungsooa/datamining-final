# CPIC collection log v1

- date: 2026-12-17
- endpoint: `https://api.cpicpgx.org/v1/` (PostgREST, no key)
- genes requested: 12
- failed requests: 0

## Rows written

| File | Rows |
|---|---|
| `cpic_gene_drug_pairs_v1.csv` | 218 |
| `cpic_phenotype_recommendation_v1.csv` | 1691 |
| `cpic_allele_frequency_v1.csv` | 2876 |
| `cpic_diplotype_phenotype_v1.csv` | 21549 |
| `cpic_psychotropic_pairs_v1.csv` | 116 |

## Gene coverage

- with a gene-drug pair: ABCB1, CES1, COMT, CYP2B6, CYP2C19, CYP2C9, CYP2D6, CYP3A4, CYP3A5, HTR2A, SLC6A4
- with allele frequencies: CYP2B6, CYP2C19, CYP2C9, CYP2D6, CYP3A5
- **requested but absent from CPIC: NR1I2**
- population groups in the frequency table: 9 (African American/Afro-Caribbean, American, Central/South Asian, East Asian, European, Latino, Near Eastern, Oceanian, Sub-Saharan African)

## CPIC levels of the pairs found

| Level | Pairs |
|---|---|
| A | 34 |
| A/B | 5 |
| B | 19 |
| B/C | 36 |
| C | 114 |
| C/D | 9 |
| D | 1 |

## Nervous-system drugs (WHO ATC class N) with a CPIC pair

66 drugs over 9 genes.

| Gene | Drugs |
|---|---|
| ABCB1 | antidepressants, fentanyl, methadone, morphine, oxycodone, tramadol |
| COMT | Selective serotonin reuptake inhibitors, alfentanil, buprenorphine, citalopram, codeine, escitalopram, fentanyl, hydromorphone, levomethadone, methadone, morphine, naltrexone, nicotine, oxycodone, remifentanil, sufentanil, tramadol |
| CYP2B6 | bupropion, methadone, sertraline |
| CYP2C19 | amitriptyline, citalopram, clobazam, clomipramine, diazepam, doxepin, duloxetine, escitalopram, fluoxetine, fluvoxamine, imipramine, paroxetine, sertraline, trimipramine, venlafaxine, vortioxetine |
| CYP2C9 | aspirin, fosphenytoin, metamizole, phenytoin |
| CYP2D6 | amitriptyline, amoxapine, amphetamine, aripiprazole, atomoxetine, cevimeline, citalopram, clomipramine, clozapine, codeine, desipramine, donepezil, doxepin, duloxetine, escitalopram, fluoxetine, fluvoxamine, galantamine, haloperidol, imipramine, lofexidine, methadone, methylphenidate, mirtazapine, modafinil, nortriptyline, olanzapine, oxycodone, paroxetine, perphenazine, pimozide, pitolisant, protriptyline, risperidone, sertraline, tetrabenazine, thioridazine, tramadol, trimipramine, venlafaxine, vortioxetine, zuclopenthixol |
| CYP3A5 | midazolam |
| HTR2A | antidepressants, citalopram, desvenlafaxine, duloxetine, escitalopram, fluoxetine, fluvoxamine, levomilnacipran, milnacipran, paroxetine, sertraline, venlafaxine, vilazodone, vortioxetine |
| SLC6A4 | citalopram, desvenlafaxine, duloxetine, escitalopram, fluoxetine, fluvoxamine, levomilnacipran, milnacipran, paroxetine, sertraline, venlafaxine, vilazodone, vortioxetine |

## Checks

| Check | Result |
|---|---|
| every pair row has a gene and a drug name | PASS |
| every frequency is between 0 and 1 | PASS |
| frequency table names more than one population group | PASS |
| no request failed | PASS |

## Caveats that must reach the report

- CPIC does not cover NR1I2. CYP3A4 and ABCB1 carry much of this project's mechanism, so the pharmacogenomic evidence covers the *other* enzymes in the same route, not the whole route. Say so rather than implying CPIC backs the full chain.
- A CPIC level A pair means a prescribing guideline exists, not that the drug is dangerous. The level describes the strength of the evidence for acting on a genotype.
- Allele frequencies are per biogeographical group as CPIC defines them. These are population averages from aggregated studies and say nothing about any individual, and the groups are research categories rather than a biological classification of people. Report them as the variation that exists in the population, never as a property of a named group of people.
- `frequency` is CPIC's subject-count-weighted average across studies. The unweighted mean and the min/max across studies are kept beside it, and they can differ widely when few studies exist. Quote the weighted value and the spread together.
- Nothing here links a pyrethroid to a genotype. It links the enzymes to prescribed drugs. The pyrethroid side of the argument comes from ChEMBL, CTD and the literature.
