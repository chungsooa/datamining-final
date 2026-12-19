# ClinicalTrials.gov query log

Access date: 2026-12-19. API v2, `query.intr=<compound>`, one request at a time, page size 100.

## What was asked

| compound | hits | intervention | text only | query |
|---|---|---|---|---|
| permethrin | 69 | 46 | 23 | `https://clinicaltrials.gov/api/v2/studies?query.intr=permethrin&countTotal=true&pageSize=100&format=json&fields=NCTId%7CBriefTitle%7COverallStatus%7CHasResults%7CCondition%7CInterventionName%7CInterventionType%7CStudyType%7CPhase%7CEnrollmentCount%7CPrimaryOutcomeMeasure%7CDesignAllocation%7CDesignInterventionModel%7CDesignPrimaryPurpose%7CDesignMasking%7CStartDate%7CCompletionDate` |
| deltamethrin | 13 | 3 | 10 | `https://clinicaltrials.gov/api/v2/studies?query.intr=deltamethrin&countTotal=true&pageSize=100&format=json&fields=NCTId%7CBriefTitle%7COverallStatus%7CHasResults%7CCondition%7CInterventionName%7CInterventionType%7CStudyType%7CPhase%7CEnrollmentCount%7CPrimaryOutcomeMeasure%7CDesignAllocation%7CDesignInterventionModel%7CDesignPrimaryPurpose%7CDesignMasking%7CStartDate%7CCompletionDate` |
| bifenthrin | 0 | 0 | 0 | `https://clinicaltrials.gov/api/v2/studies?query.intr=bifenthrin&countTotal=true&pageSize=100&format=json&fields=NCTId%7CBriefTitle%7COverallStatus%7CHasResults%7CCondition%7CInterventionName%7CInterventionType%7CStudyType%7CPhase%7CEnrollmentCount%7CPrimaryOutcomeMeasure%7CDesignAllocation%7CDesignInterventionModel%7CDesignPrimaryPurpose%7CDesignMasking%7CStartDate%7CCompletionDate` |
| prallethrin | 1 | 0 | 1 | `https://clinicaltrials.gov/api/v2/studies?query.intr=prallethrin&countTotal=true&pageSize=100&format=json&fields=NCTId%7CBriefTitle%7COverallStatus%7CHasResults%7CCondition%7CInterventionName%7CInterventionType%7CStudyType%7CPhase%7CEnrollmentCount%7CPrimaryOutcomeMeasure%7CDesignAllocation%7CDesignInterventionModel%7CDesignPrimaryPurpose%7CDesignMasking%7CStartDate%7CCompletionDate` |
| piperonyl butoxide | 12 | 5 | 7 | `https://clinicaltrials.gov/api/v2/studies?query.intr=piperonyl+butoxide&countTotal=true&pageSize=100&format=json&fields=NCTId%7CBriefTitle%7COverallStatus%7CHasResults%7CCondition%7CInterventionName%7CInterventionType%7CStudyType%7CPhase%7CEnrollmentCount%7CPrimaryOutcomeMeasure%7CDesignAllocation%7CDesignInterventionModel%7CDesignPrimaryPurpose%7CDesignMasking%7CStartDate%7CCompletionDate` |

## Self-check

| check | result | value |
|---|---|---|
| every hit classified | OK | 95 studies |
| retrieved count equals hit count | OK | 95 of 95 |
| compounds with no hit at all | - | bifenthrin |

## Caveats that must reach the report

- A search hit is not a trial of the compound. The API matches text anywhere in the record, so every hit here is classified against the study's own intervention list and the two counts are reported separately.
- `overallStatus` COMPLETED means the study finished, not that results were posted. `hasResults` is the field that says whether results are on the registry: 16 of the 67 completed studies retrieved here carry them.
- No trial for a compound is not evidence that the compound is safe. It means nobody registered one, and these compounds are pesticides, which are not given to people on purpose.
- Permethrin is the exception that proves the point: it is a licensed topical treatment for scabies and lice, so its trials are trials of a medicine and say nothing about pesticide exposure.
