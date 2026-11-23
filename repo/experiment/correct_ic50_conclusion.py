from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from pathlib import Path

src=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended.xlsx')
out=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_IC50_corrected.xlsx')
wb=load_workbook(src)

summary=wb['Assignment Summary']
summary['B2']='NO TEST-FIRST CANDIDATE / KEEP SEARCHING: NO INTERPRETABLE AChE IC50 IS PRESENT'
summary['B4']='FAIL / KEEP SEARCHING: AChE values are NR or absent. NR is not an IC50 value and cannot satisfy the measured AChE gate.'
summary['B5']='FAIL / KEEP SEARCHING: PBO has NR in the workbook; external CYP values cannot rescue the missing AChE IC50 gate.'
summary['B8']='PPT-compliant conclusion: do not nominate a Test First Candidate until a measured, interpretable AChE IC50 (with context) is found.'
summary['B9']='AChE IC50 and CYP IC50 are not ranked against each other; NR is not converted to a numeric value.'

screen=wb['Candidate Screening']
for r in range(2,screen.max_row+1):
    screen.cell(r,6).value='FAIL / KEEP SEARCHING'
    screen.cell(r,7).value='AChE gate fails: no measured interpretable AChE IC50; NR is not an IC50.'

cand=wb['New_Combination_Candidates']
cand.cell(1,1).value='Priority (IC50 rule applied)'
for r in range(2,cand.max_row+1):
    cand.cell(r,1).value='KEEP SEARCHING - NO AChE IC50'
    cand.cell(r,6).value=cand.cell(r,6).value + ' [CYP context only; does not satisfy AChE gate]'
    cand.cell(r,7).value='No interpretable AChE IC50: PubChem result is Inactive/NR or NR. This is not usable as a numeric inhibition value.'
    cand.cell(r,12).value=cand.cell(r,12).value + ' | AChE IC50: NR/not available; do not substitute a number.'
    cand.cell(r,13).value='Measured assay record may exist as inactive/NR, but no measured AChE IC50 is available; candidate is not eligible.'
    cand.cell(r,14).value='Scaffold hypothesis only; cannot advance to priority testing under PPT gate 1.'

final=wb['Final_New_Candidate']
final['B1']='No new combination can be selected as the final candidate from the provided evidence.'
final['B2']='KEEP SEARCHING - NO PPT-ELIGIBLE TEST-FIRST CANDIDATE'
final['B3']='The previously listed Bifenthrin + PBO is retained only as a scaffold-based hypothesis, not a selected candidate, because the required active-ingredient AChE IC50 is absent.'
final['B4']='Existing pyrethroid + PBO products motivate a scaffold hypothesis, but scaffold similarity cannot replace a measured AChE IC50.'
final['B5']='Bifenthrin AChE records are Inactive with NR value. NR means not reported/not available; it is not an IC50 and must not be converted or treated as a measured potency.'
final['B6']='CYP values may be recorded, but without an eligible AChE IC50 the four-gate decision stops at Gate 1. No cross-comparison of AChE and CYP IC50 is performed.'
final['B7']='No final candidate is selected. Bifenthrin + PBO remains a candidate for future evidence gathering only.'
final['B8']='Required first step: obtain a measured interpretable AChE IC50 with species, assay system, endpoint, relation, value, unit, assay ID/source; then reassess CYP comparability, existing pair absence, and feasibility.'
final['B9']='AChE inhibition plus CYP inhibition does not establish synergy; no synergy or safety claim is made.'

notes=wb['Evidence Notes']
notes.append(['IC50 correction','NR is not an IC50 value. No AChE value in the current Lookup results sheet can be used as a measured numeric AChE inhibition potency.','All candidate priorities are changed to KEEP SEARCHING; no final candidate is selected.'])

for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            c.font=Font(name='Arial',size=10)
            c.alignment=Alignment(wrap_text=True,vertical='top')
    for c in ws[1]:
        c.font=Font(name='Arial',size=10,bold=True,color='FFFFFF')
        c.fill=PatternFill('solid',fgColor='1F4E78')

wb.save(out)
print(out)
