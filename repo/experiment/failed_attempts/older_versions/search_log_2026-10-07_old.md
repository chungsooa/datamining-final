# Expression Atlas condition-search log

- Access date: 2026-10-07 (Asia/Seoul)
- Database: EMBL-EBI Expression Atlas
- Home: https://www.ebi.ac.uk/gxa/home
- Experiment browser: https://www.ebi.ac.uk/gxa/experiments?experimentType=baseline
- Differential browser: https://www.ebi.ac.uk/gxa/experiments?experimentType=differential
- Experiment metadata API route used for follow-up: https://www.ebi.ac.uk/gxa/json/experiments/{ACCESSION}

## Keyword searches

The Atlas home page exposes the condition field as “Biological conditions”. The following exact query URLs were used for the condition-search attempts:

| Keyword | Exact query URL | Result recorded |
|---|---|---|
| neurotoxicity | https://www.ebi.ac.uk/gxa/query?geneQuery=null&conditionQuery=neurotoxicity | No experiment was added: no accessible Atlas experiment page with this exact condition/compound text was verified in this run. |
| pyrethroid | https://www.ebi.ac.uk/gxa/query?geneQuery=null&conditionQuery=pyrethroid | No experiment was added: no accessible Atlas experiment page with this exact condition/compound text was verified in this run. |
| insecticide | https://www.ebi.ac.uk/gxa/query?geneQuery=null&conditionQuery=insecticide | No experiment was added: no accessible Atlas experiment page with this exact condition/compound text was verified in this run. |
| pesticide exposure | https://www.ebi.ac.uk/gxa/query?geneQuery=null&conditionQuery=pesticide%20exposure | No experiment was added: no accessible Atlas experiment page with this exact condition/compound text was verified in this run. |

## Required baseline control

E-MTAB-513 was verified from its experiment page:

https://www.ebi.ac.uk/gxa/experiments/E-MTAB-513

The page identifies the study as “RNA-Seq of human individual tissues and mixture of 16 tissues (Illumina Body Map)”, “RNA-Seq mRNA baseline”, and organism “Homo sapiens”. It is a baseline expression experiment, not a pesticide-exposure experiment. The page does not state prallethrin, piperonyl butoxide, pyrethroid, insecticide, or pesticide exposure as a treatment condition.

## Interpretation rule used

“Same compound” was assigned only when the experiment metadata explicitly named prallethrin or piperonyl butoxide. “Same class” was assigned only when the metadata explicitly named a pyrethroid or another relevant class. No keyword hit was converted into relevance by inference. Species were not mixed: E-MTAB-513 is human, while any future non-human experiment must retain its own species label.

## Retrieval limitation

The Atlas interface is a dynamic web application and the condition-search result endpoint did not return a verifiable result payload in this run. Therefore, “no experiment added” means “no experiment page and metadata were verified for inclusion”, not a proof that the entire Atlas contains no related study. Re-run the exact URLs above when the Atlas condition-search service is responding, then append verified experiment pages and metadata to `candidate_experiments.csv`.
