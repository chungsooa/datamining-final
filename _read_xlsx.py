import openpyxl, glob, os
files = sorted(glob.glob(r"C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom*.xlsx"))
for f in files:
    wb = openpyxl.load_workbook(f, data_only=True)
    print("="*90)
    print(os.path.basename(f))
    for ws in wb.worksheets:
        print(f"  SHEET '{ws.title}' dims={ws.dimensions} max_row={ws.max_row} max_col={ws.max_column}")
        for r in ws.iter_rows(min_row=1, max_row=min(3, ws.max_row), values_only=True):
            vals = [("" if v is None else str(v)[:40]) for v in r]
            print("     ", " | ".join(vals))
    wb.close()
