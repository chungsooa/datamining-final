from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from pathlib import Path

src=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_IC50_corrected.xlsx')
out=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_IC50_clarified.xlsx')
wb=load_workbook(src)

for name in ['Assignment Summary','Candidate Screening','Evidence Notes','Existing_Product_Pairs','New_Combination_Candidates','Final_New_Candidate']:
    ws=wb[name]
    for row in ws.iter_rows():
        for cell in row:
            if isinstance(cell.value,str):
                cell.value=cell.value.replace('NR','Not reported (NR; no usable IC50)')

summary=wb['Assignment Summary']
summary.insert_rows(2,1)
summary['A2']='NR definition'
summary['B2']='NR = Not reported/Not available. It is not a numerical IC50, not zero, and not a censored value such as <1 uM.'
summary['A3']='Decision'
summary['B3']='NO TEST-FIRST CANDIDATE / KEEP SEARCHING: NO INTERPRETABLE AChE IC50 IS PRESENT'

notes=wb['Evidence Notes']
notes.append(['NR interpretation','Not reported/Not available; no usable IC50 value. Do not replace with 0, 1, or any estimated number.','Original Lookup results sheet is preserved exactly; this clarification applies to the added analysis sheets.'])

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
