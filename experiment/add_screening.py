from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from pathlib import Path

src = Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom.xlsx')
out = src.with_name('Insecticide_Ingredient_Combinations_Classroom_screened.xlsx')
wb = load_workbook(src)

for name in ['Assignment Summary', 'Candidate Screening', 'Evidence Notes']:
    if name in wb.sheetnames:
        del wb[name]

summary = wb.create_sheet('Assignment Summary')
rows = [
    ['PPT-based assignment result', ''],
    ['Decision', 'NO TEST-FIRST CANDIDATE CAN BE DEFENSIBLY SELECTED FROM THE PROVIDED WORKBOOK'],
    ['Reason', 'The workbook has only a Lookup results sheet; no existing ingredient-pair columns are present.'],
    ['Gate 1: measured interpretable AChE evidence', 'FAIL / KEEP SEARCHING: AChE column contains Inactive or NR; no measured active AChE IC50 is recorded.'],
    ['Gate 2: strong CYP-inhibitor additive evidence', 'FAIL / KEEP SEARCHING: PBO is listed, but its CYP field is NR in this workbook; no isoform/species/system/value context is recorded.'],
    ['Gate 3: existing workbook pair', 'NOT VERIFIABLE: no pair/composition sheet or pair columns are present in this workbook.'],
    ['Gate 4: purchase and combination-test feasibility', 'NOT ASSESSABLE from the provided files: no supplier, stock, formulation, purity, or test-compatibility information.'],
    ['PPT-compliant conclusion', 'Do not prioritize a pair. Keep searching for comparable measured AChE evidence, strong CYP evidence, pair identity, and feasibility.'],
    ['Important limitation', 'AChE and CYP IC50 values must not be ranked against each other; AChE+CYP does not prove synergy.'],
]
for row in rows: summary.append(row)

screen = wb.create_sheet('Candidate Screening')
headers = ['Candidate / pair hypothesis', 'Active ingredient evidence', 'Additive evidence', 'Existing pair in workbook', 'Feasibility', 'Gate result', 'Decision / reason', 'Traceability']
screen.append(headers)
candidates = [
    ['Deltamethrin + PBO', 'Deltamethrin: AChE Inactive, NR uM; no interpretable measured inhibition value', 'PBO: NR in current workbook; no isoform/species/system/value', 'NOT VERIFIABLE; no pair columns', 'NOT ASSESSABLE', 'FAIL', 'KEEP SEARCHING; cannot nominate under PPT gates', 'Deltamethrin row 13; PBO row 16 in Lookup results'],
    ['Prallethrin + PBO', 'Prallethrin: AChE Inactive, NR uM; no interpretable measured inhibition value', 'PBO: NR in current workbook; no isoform/species/system/value', 'NOT VERIFIABLE; no pair columns', 'NOT ASSESSABLE', 'FAIL', 'KEEP SEARCHING; cannot nominate under PPT gates', 'Prallethrin row 9; PBO row 16 in Lookup results'],
    ['Pyrethrins + PBO', 'Pyrethrins: AChE NR; no interpretable measured inhibition value', 'PBO: NR in current workbook; no isoform/species/system/value', 'NOT VERIFIABLE; no pair columns', 'NOT ASSESSABLE', 'FAIL', 'KEEP SEARCHING; cannot nominate under PPT gates', 'Pyrethrins row 31; PBO row 16 in Lookup results'],
]
for row in candidates: screen.append(row)

notes = wb.create_sheet('Evidence Notes')
notes_rows = [
    ['Field', 'Finding', 'Interpretation'],
    ['Workbook structure', 'Only sheet is Lookup results; columns A:L', 'No existing pair/composition evidence can be checked.'],
    ['AChE', 'Recorded entries are Inactive/NR; AChE values column is NR for the listed records', 'Does not satisfy measured interpretable AChE inhibition gate.'],
    ['CYP', 'The current workbook contains CYP outcomes for some ingredients, but PBO is NR and no CYP context columns are supplied', 'Does not satisfy strong CYP-inhibitor additive gate for a PBO pair.'],
    ['Comparability', 'No species, assay system, endpoint, relation, or assay method columns are present', 'CYP records cannot be fairly ranked across contexts.'],
    ['Traceability', 'PubChem AID values are present for some rows; ChEMBL/BindingDB/CompTox/DrugBank cells are query notes or restricted-status notes', 'Provenance is incomplete for the assignment gates.'],
    ['Synergy language', 'No combination assay results are present', 'This workbook can support at most a test hypothesis, never proven synergy or a safety claim.'],
    ['Required next evidence', 'Measured AChE record; strong CYP record with same isoform/species/system context; explicit pair occurrence; feasibility information', 'Obtain before nominating a Test First Candidate.'],
]
for row in notes_rows: notes.append(row)

for ws in wb.worksheets:
    ws.sheet_view.showGridLines = False
    for row in ws.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical='top')
            cell.font = Font(name='Arial', size=10)
    for cell in ws[1]:
        cell.font = Font(name='Arial', size=10, bold=True, color='FFFFFF')
        cell.fill = PatternFill('solid', fgColor='1F4E78')
    for col in range(1, ws.max_column + 1):
        max_len = min(55, max(12, max((len(str(ws.cell(r, col).value or '')) for r in range(1, ws.max_row+1)), default=10)))
        ws.column_dimensions[get_column_letter(col)].width = max_len
    ws.freeze_panes = 'A2'

summary.column_dimensions['A'].width = 42
summary.column_dimensions['B'].width = 120
screen.column_dimensions['A'].width = 28
screen.column_dimensions['B'].width = 48
screen.column_dimensions['C'].width = 48
screen.column_dimensions['D'].width = 28
screen.column_dimensions['E'].width = 24
screen.column_dimensions['F'].width = 14
screen.column_dimensions['G'].width = 45
screen.column_dimensions['H'].width = 38
notes.column_dimensions['A'].width = 24
notes.column_dimensions['B'].width = 80
notes.column_dimensions['C'].width = 70

wb.save(out)
print(out)
