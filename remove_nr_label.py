from openpyxl import load_workbook
from pathlib import Path

src=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_IC50_clarified.xlsx')
out=Path(r'C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_final.xlsx')
wb=load_workbook(src)

replacement='No numerical IC50 reported or available; do not use for potency comparison'
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for cell in row:
            if isinstance(cell.value,str):
                text=cell.value
                text=text.replace('Not reported (NR; no usable IC50)', replacement)
                text=text.replace('Not reported/Not available', replacement)
                text=text.replace('NR', replacement)
                cell.value=text

wb['Assignment Summary']['B2']='No numerical IC50 was reported or is available. This is not zero, not less than 1 uM, and not an estimated value.'
wb['Evidence Notes'].append(['Plain-language rule','Whenever an assay does not provide a numerical IC50, write: No numerical IC50 reported or available; do not use for potency comparison.','This wording is used throughout this final workbook.'])
wb.save(out)
print(out)
