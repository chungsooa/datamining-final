import openpyxl
wb = openpyxl.load_workbook(r"C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_final.xlsx", data_only=True)
ws = wb['Lookup results']
for i, r in enumerate(ws.iter_rows(min_row=2, max_row=8, values_only=True), 2):
    print(f"--- row {i}: {r[1]}")
    print("  D:", str(r[3])[:400])
    print("  F:", str(r[5])[:400])
