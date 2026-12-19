# ClinicalTrials.gov product-name pass

- date: 2026-12-19
- endpoint: `https://clinicaltrials.gov/api/v2/studies?query.intr=<product>`, full records
- a product's composition is never assumed; a study counts only where the registry's own text names the chemicals, and that sentence is stored verbatim

## Per product term

| term | hits | retrieved | studies naming one of the five | co-exposure studies |
|---|---|---|---|---|
| Olyset Plus | 7 | 7 | 5 | 3 |
| PermaNet 3.0 | 3 | 3 | 3 | 2 |
| Veeralin | 1 | 1 | 1 | 0 |
| PBO net | 6 | 6 | 6 | 3 |
| piperonyl butoxide net | 8 | 8 | 8 | 4 |

## Studies that name a pyrethroid and the synergist

### NCT02288637 - Evaluation of a Novel Long Lasting Insecticidal Net and Indoor Residual Spray Product

- compounds named by the study: permethrin, piperonyl butoxide
- design: INTERVENTIONAL, RANDOMIZED, FACTORIAL, enrolment 3840
- condition: Malaria; Anaemia
- primary outcome: Difference in prevalence of malaria infection in children 0.5-14 years between intervention arms; Difference in Entomological Inoculation Rate
- status: COMPLETED, results posted: false
- record: https://clinicaltrials.gov/study/NCT02288637
- permethrin, in the description of intervention 'Olyset Plus LLIN': "Olyset Plus is a LLIN containing the pyrethroid permethrin and the synergist piperonyl butoxide PBO as the active ingredients (AI).The LLIN can withstand repeated washing and retains efficacy over years of use"
- piperonyl butoxide, in the description of intervention 'Olyset Plus LLIN': "Olyset Plus is a LLIN containing the pyrethroid permethrin and the synergist piperonyl butoxide PBO as the active ingredients (AI).The LLIN can withstand repeated washing and retains efficacy over years of use"

### NCT04157894 - Estimating the Malaria Prevention Impact of New Nets: Observational Analyses to Evaluate the Evidence Generated During Piloted New Net Distributions in Burkina Faso

- compounds named by the study: deltamethrin, piperonyl butoxide
- design: OBSERVATIONAL, , , enrolment 5606
- condition: Malaria
- primary outcome: Cumulative malaria incidence
- status: COMPLETED, results posted: false
- record: https://clinicaltrials.gov/study/NCT04157894
- deltamethrin, in the description of intervention 'Piperonyl butoxide long-lasting insecticidal net': "PermaNet®3.0 (Vestergaard) contains deltamethrin, a pyrethroid insecticide, and piperonyl butoxide, an insecticide synergist."
- piperonyl butoxide, in the intervention name: "Piperonyl butoxide long-lasting insecticidal net"

### NCT04182126 - Adaptive Interventions for Optimizing Malaria Control: a Cluster-Randomized SMART Trial

- compounds named by the study: permethrin, piperonyl butoxide
- design: INTERVENTIONAL, RANDOMIZED, SEQUENTIAL, enrolment 122872
- condition: LLIN, PBO LLIN, IRS, Larviciding
- primary outcome: Annual clinical malaria incidence rate
- status: COMPLETED, results posted: false
- record: https://clinicaltrials.gov/study/NCT04182126
- permethrin, in the description of intervention 'Regular long-lasting insecticidal nets': "Olyset nets: containing 2% permethrin or PermaNet 2.0 containing 1.8 and 1.4 g/kg, respectively, for 75 and 100 denier yarn"
- piperonyl butoxide, in the intervention name: "LLIN plus Piperonyl butoxide-treated LLIN"

### NCT04566510 - LLIN Evaluation in Uganda Project

- compounds named by the study: deltamethrin, piperonyl butoxide
- design: INTERVENTIONAL, RANDOMIZED, PARALLEL, enrolment 32895
- condition: Malaria
- primary outcome: Malaria Incidence
- status: COMPLETED, results posted: true
- record: https://clinicaltrials.gov/study/NCT04566510
- deltamethrin, in the intervention name: "long lasting insecticidal nets with deltamethrin + piperonyl butoxide (PBO LLIN, PermaNet 3.0))"
- piperonyl butoxide, in the intervention name: "long lasting insecticidal nets with deltamethrin + piperonyl butoxide (PBO LLIN, PermaNet 3.0))"

### NCT04716387 - Estimating the Malaria Prevention Impact of New Nets: Observational Analyses to Evaluate the Evidence Generated During Piloted New Net Distributions in Mozambique

- compounds named by the study: permethrin, piperonyl butoxide
- design: OBSERVATIONAL, , , enrolment 8726
- condition: Malaria
- primary outcome: Cumulative malaria incidence
- status: COMPLETED, results posted: false
- record: https://clinicaltrials.gov/study/NCT04716387
- permethrin, in the description of intervention 'Piperonyl butoxide ITN': "Insecticide treated net containing permethrin, a pyrethroid, and piperonyl butoxide, an insecticide synergist, manufactured by Sumitomo Chemical."
- piperonyl butoxide, in the intervention name: "Piperonyl butoxide ITN"

## Self-check

| Check | Result | Value |
|---|---|---|
| every product term asked | PASS | 5 of 5 |
| every description match carries its sentence | PASS | 0 without |
| co-exposure studies found | PASS | 5 |

## Caveats that must reach the report

- A net trial measures malaria, not metabolism. Its primary outcome is infection or case incidence, so it shows that two substances are used on people together and measures nothing about the clearance enzymes.
- A treated net is **skin and airway contact while sleeping**. That is not oral dosing and not systemic exposure, and no dose to the person is recorded in any of these records.
- `hasResults` false means nothing has been posted to the registry. Several of these trials have published results in journals; the registry field is about the registry.
- The product terms were chosen because they name nets that carry a synergist. They are a convenience sample, not a systematic search of every net product.
