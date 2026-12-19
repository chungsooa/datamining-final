# EPA CompTox / ToxCast (InvitroDB) collection log

- date: 2026-12-19
- endpoint: `https://comptox.epa.gov/dashboard-api/ccdapp1/bioactivity-summary/search/by-dtxsid?id=<DTXSID>`
- identifiers resolved by name through `https://comptox.epa.gov/dashboard-api/ccdapp1/search/chemical/start-with/<name>`, not hard-coded

## Per compound

| compound | DTXSID | status | endpoints | hits | nuclear receptor | cyp |
|---|---|---|---|---|---|---|
| permethrin | DTXSID8022292 | ok | 1188 | 135 | 216 | 47 |
| deltamethrin | DTXSID8020381 | ok | 948 | 137 | 139 | 18 |
| bifenthrin | DTXSID9020160 | ok | 1139 | 180 | 201 | 47 |
| prallethrin | DTXSID0032572 | ok | 824 | 226 | 158 | 46 |
| piperonyl butoxide | DTXSID1021166 | ok | 1001 | 142 | 152 | 64 |

## PXR and CAR endpoints, active only

| compound | endpoint | receptor | AC50 (uM) |
|---|---|---|---|
| bifenthrin | ATG_PXRE_CIS | human | 2.31 |
| bifenthrin | ATG_mPXR_XSP1 | mouse | 2.23 |
| bifenthrin | ATG_mPXR_XSP2 | mouse | 2.00 |
| bifenthrin | TOX21_PXR_LUC_Agonist | human | 9.07 |
| bifenthrin | TOX21_PXR_LUC_Agonist | human | 10.7 |
| deltamethrin | ATG_PXRE_CIS | human | 0.312 |
| deltamethrin | ATG_PXR_TRANS | human | 0.166 |
| deltamethrin | TOX21_PXR_LUC_Agonist | human | 6.83 |
| deltamethrin | TOX21_PXR_LUC_Agonist | human | 4.72 |
| permethrin | ATG_PXRE_CIS | human | 7.62 |
| permethrin | ATG_PXR_TRANS | human | 20.2 |
| permethrin | ATG_mPXR_XSP1 | mouse | 1.73 |
| permethrin | ATG_mPXR_XSP2 | mouse | 3.06 |
| permethrin | TOX21_PXR_LUC_Agonist | human | 12.7 |
| permethrin | TOX21_PXR_LUC_Agonist | human | 18.2 |
| piperonyl butoxide | ATG_PXRE_CIS | human | 2.21 |
| piperonyl butoxide | ATG_PXR_TRANS | human | 16.9 |
| piperonyl butoxide | TOX21_PXR_LUC_Agonist | human | 12.4 |
| piperonyl butoxide | TOX21_PXR_LUC_Agonist | human | 8.43 |
| prallethrin | ATG_PXRE_CIS | human | 1.15 |
| prallethrin | ATG_PXR_TRANS | human | 3.12 |
| prallethrin | ATG_mPXR_XSP1 | mouse | 0.320 |
| prallethrin | ATG_mPXR_XSP2 | mouse | 0.712 |
| prallethrin | TOX21_PXR_LUC_Agonist | human | 17.5 |

## CYP endpoints, active only

| compound | endpoint | AC50 (uM) |
|---|---|---|
| bifenthrin | CLD_CYP1A1_24hr | 33.5 |
| bifenthrin | CLD_CYP1A1_48hr | 20.0 |
| bifenthrin | CLD_CYP1A2_24hr | 32.8 |
| bifenthrin | CLD_CYP2B6_24hr | 7.44 |
| bifenthrin | CLD_CYP2B6_48hr | 6.92 |
| bifenthrin | CLD_CYP2B6_6hr | 7.28 |
| bifenthrin | CLD_CYP3A4_24hr | 8.37 |
| bifenthrin | CLD_CYP3A4_48hr | 3.99 |
| bifenthrin | CLD_CYP3A4_6hr | 6.91 |
| bifenthrin | LTEA_HepaRG_CYP1A1 | 33.3 |
| bifenthrin | LTEA_HepaRG_CYP1A2 | 76.3 |
| bifenthrin | LTEA_HepaRG_CYP2B6 | 15.4 |
| bifenthrin | LTEA_HepaRG_CYP2C19 | 21.3 |
| bifenthrin | LTEA_HepaRG_CYP2E1 | 48.2 |
| bifenthrin | LTEA_HepaRG_CYP3A4 | 11.2 |
| bifenthrin | LTEA_HepaRG_CYP3A7 | 4.87 |
| bifenthrin | LTEA_HepaRG_CYP7A1 | 14.8 |
| bifenthrin | NVS_ADME_hCYP2C19 | 12.9 |
| bifenthrin | TOX21_p450_CYP1A2_Antagonist | 56.4 |
| bifenthrin | TOX21_p450_CYP2C19_Antagonist | 7.03 |
| bifenthrin | TOX21_p450_CYP2C19_Antagonist | 6.32 |
| bifenthrin | TOX21_p450_CYP2C9_Antagonist | 13.6 |
| bifenthrin | TOX21_p450_CYP2C9_Antagonist | 6.55 |
| bifenthrin | TOX21_p450_CYP2D6_Antagonist | 22.8 |
| bifenthrin | TOX21_p450_CYP2D6_Antagonist | 22.5 |
| bifenthrin | TOX21_p450_CYP3A4_Antagonist | 53.9 |
| deltamethrin | NVS_ADME_hCYP2C19 | 0.134 |
| deltamethrin | NVS_ADME_hCYP2D6 | 2.26 |
| deltamethrin | TOX21_p450_CYP1A2_Antagonist | 33.6 |
| deltamethrin | TOX21_p450_CYP2C19_Antagonist | 6.98 |
| deltamethrin | TOX21_p450_CYP2C19_Antagonist | 7.03 |
| deltamethrin | TOX21_p450_CYP2C9_Antagonist | 3.16 |
| deltamethrin | TOX21_p450_CYP2C9_Antagonist | 4.04 |
| deltamethrin | TOX21_p450_CYP2D6_Antagonist | 59.4 |
| deltamethrin | TOX21_p450_CYP2D6_Antagonist | 0.000147 |
| permethrin | CLD_CYP1A2_48hr | 8.79 |
| permethrin | CLD_CYP2B6_24hr | 7.12 |
| permethrin | CLD_CYP2B6_48hr | 3.86 |
| permethrin | CLD_CYP2B6_6hr | 0.0830 |
| permethrin | LTEA_HepaRG_CYP1A1 | 35.9 |
| permethrin | LTEA_HepaRG_CYP1A2 | 11.0 |
| permethrin | LTEA_HepaRG_CYP2B6 | 11.9 |
| permethrin | LTEA_HepaRG_CYP2E1 | 26.2 |
| permethrin | LTEA_HepaRG_CYP3A4 | 22.6 |
| permethrin | LTEA_HepaRG_CYP3A7 | 18.3 |
| permethrin | TOX21_p450_CYP1A2_Antagonist | 29.1 |
| permethrin | TOX21_p450_CYP1A2_Antagonist | 28.0 |
| permethrin | TOX21_p450_CYP2C19_Antagonist | 6.93 |
| permethrin | TOX21_p450_CYP2C19_Antagonist | 8.15 |
| permethrin | TOX21_p450_CYP2C9_Antagonist | 9.41 |
| permethrin | TOX21_p450_CYP2C9_Antagonist | 7.93 |
| permethrin | TOX21_p450_CYP2D6_Antagonist | 19.6 |
| permethrin | TOX21_p450_CYP2D6_Antagonist | 30.7 |
| piperonyl butoxide | CLD_CYP1A1_24hr | 6.66 |
| piperonyl butoxide | CLD_CYP1A1_48hr | 12.0 |
| piperonyl butoxide | CLD_CYP1A1_6hr | 2.25 |
| piperonyl butoxide | CLD_CYP1A2_24hr | 0.907 |
| piperonyl butoxide | CLD_CYP1A2_48hr | 3.40 |
| piperonyl butoxide | CLD_CYP1A2_6hr | 7.28 |
| piperonyl butoxide | CLD_CYP2B6_24hr | 6.40 |
| piperonyl butoxide | CLD_CYP2B6_48hr | 6.36 |
| piperonyl butoxide | CLD_CYP2B6_6hr | 1.28 |
| piperonyl butoxide | CLD_CYP3A4_24hr | 3.37 |
| piperonyl butoxide | CLD_CYP3A4_48hr | 6.74 |
| piperonyl butoxide | CLD_CYP3A4_6hr | 6.56 |
| piperonyl butoxide | LTEA_HepaRG_CYP1A1 | 12.8 |
| piperonyl butoxide | LTEA_HepaRG_CYP1A2 | 20.8 |
| piperonyl butoxide | LTEA_HepaRG_CYP2B6 | 2.28 |
| piperonyl butoxide | LTEA_HepaRG_CYP2C19 | 5.73 |
| piperonyl butoxide | LTEA_HepaRG_CYP2C8 | 4.61 |
| piperonyl butoxide | LTEA_HepaRG_CYP2C9 | 3.39 |
| piperonyl butoxide | LTEA_HepaRG_CYP2E1 | 10.6 |
| piperonyl butoxide | LTEA_HepaRG_CYP3A4 | 3.66 |
| piperonyl butoxide | LTEA_HepaRG_CYP3A7 | 7.19 |
| piperonyl butoxide | NVS_ADME_hCYP1A1 | 5.81 |
| piperonyl butoxide | NVS_ADME_hCYP1A2 | 1.46 |
| piperonyl butoxide | NVS_ADME_hCYP2B6 | 10.0 |
| piperonyl butoxide | NVS_ADME_hCYP2C18 | 2.96 |
| piperonyl butoxide | NVS_ADME_hCYP2C19 | 1.72 |
| piperonyl butoxide | NVS_ADME_hCYP2C9 | 4.67 |
| piperonyl butoxide | NVS_ADME_hCYP2D6 | 4.42 |
| piperonyl butoxide | NVS_ADME_hCYP2J2 | 0.116 |
| piperonyl butoxide | NVS_ADME_hCYP3A4 | 0.821 |
| piperonyl butoxide | NVS_ADME_rCYP2C11 | 6.67 |
| piperonyl butoxide | NVS_ADME_rCYP2C6 | 5.00 |
| piperonyl butoxide | NVS_ADME_rCYP2D1 | 4.73 |
| piperonyl butoxide | NVS_ADME_rCYP3A1 | 3.79 |
| piperonyl butoxide | NVS_ADME_rCYP3A2 | 3.58 |
| piperonyl butoxide | TOX21_p450_CYP1A2_Antagonist | 0.722 |
| piperonyl butoxide | TOX21_p450_CYP1A2_Antagonist | 0.907 |
| piperonyl butoxide | TOX21_p450_CYP2C19_Antagonist | 1.03 |
| piperonyl butoxide | TOX21_p450_CYP2C19_Antagonist | 1.03 |
| piperonyl butoxide | TOX21_p450_CYP2C9_Antagonist | 0.604 |
| piperonyl butoxide | TOX21_p450_CYP2C9_Antagonist | 0.682 |
| piperonyl butoxide | TOX21_p450_CYP2D6_Antagonist | 7.23 |
| piperonyl butoxide | TOX21_p450_CYP2D6_Antagonist | 7.21 |
| piperonyl butoxide | TOX21_p450_CYP3A4_Antagonist | 0.111 |
| piperonyl butoxide | TOX21_p450_CYP3A4_Antagonist | 0.153 |
| prallethrin | CLD_CYP1A1_24hr | 33.6 |
| prallethrin | CLD_CYP1A1_48hr | 34.3 |
| prallethrin | CLD_CYP1A2_24hr | 20.0 |
| prallethrin | CLD_CYP1A2_48hr | 20.0 |
| prallethrin | CLD_CYP2B6_24hr | 4.22 |
| prallethrin | CLD_CYP2B6_48hr | 4.94 |
| prallethrin | CLD_CYP2B6_6hr | 1.08 |
| prallethrin | CLD_CYP3A4_24hr | 4.67 |
| prallethrin | CLD_CYP3A4_48hr | 15.0 |
| prallethrin | LTEA_HepaRG_CYP1A1 | 49.7 |
| prallethrin | LTEA_HepaRG_CYP2B6 | 14.2 |
| prallethrin | LTEA_HepaRG_CYP2E1 | 73.3 |
| prallethrin | LTEA_HepaRG_CYP4A11 | 49.7 |
| prallethrin | LTEA_HepaRG_CYP4A22 | 81.5 |
| prallethrin | NVS_ADME_hCYP2C18 | 7.41 |
| prallethrin | NVS_ADME_hCYP2C9 | 6.23 |
| prallethrin | NVS_ADME_hCYP2J2 | 10.0 |
| prallethrin | NVS_ADME_rCYP2A2 | 3.46 |
| prallethrin | NVS_ADME_rCYP3A1 | 7.59 |
| prallethrin | NVS_ADME_rCYP3A2 | 2.24 |
| prallethrin | TOX21_p450_CYP1A2_Antagonist | 23.2 |
| prallethrin | TOX21_p450_CYP2C19_Antagonist | 4.96 |
| prallethrin | TOX21_p450_CYP2C9_Antagonist | 12.5 |
| prallethrin | TOX21_p450_CYP2D6_Antagonist | 41.0 |
| prallethrin | TOX21_p450_CYP3A4_Antagonist | 7.58 |

## Self-check

| Check | Result | Value |
|---|---|---|
| every compound asked | PASS | 5 of 5 |
| hit_call is 0 or 1 everywhere | PASS | 0 other |
| subset rows all carry a group | PASS | 1088 rows |
| endpoints = sum of the per-compound counts | PASS | 5100 |

## Caveats that must reach the report

- ToxCast is **cell-based high-throughput screening**. An AC50 here is a concentration in a well. It is not a dose in a person and it does not describe metabolism between two people.
- A hit at a CYP endpoint in these panels is mostly a **change in expression** of that enzyme in a liver cell line, not a measurement of the compound being a substrate of it. The substrate question stays unmeasured here.
- The dashboard returns no unit field. AC50 and ACC are recorded in micromolar, which is the InvitroDB convention and is consistent with `logac50` being the natural log of `ac50` in every row returned.
- `hitCall` 0 means the endpoint was run and did not fire. It is evidence against activity at the tested concentrations, not a missing value.
- The dashboard's `organism` field is the species of the **cell** the assay runs in, not of the receptor the construct carries: every `ATG_mPXR` row comes back as human because the reporter line is human. The receptor species is in `receptor_construct_species`, read from the endpoint name. Mouse-PXR records must not be quoted as human PXR.
- Endpoint counts differ widely between compounds, so a larger number of hits can be a larger screening panel rather than more activity. Compare within an endpoint, not across totals.
