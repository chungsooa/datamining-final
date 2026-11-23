import re, openpyxl
RECORD_RE = re.compile(
    r"(?P<target>[^;|]+?)\s*\|\s*(?P<outcome>[^;|]+?)\s*\|\s*(?P<value>[^;|]*?)\s*\|\s*(?:AID\s*(?P<aid>\d+))"
)
wb = openpyxl.load_workbook(r"C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_final.xlsx", data_only=True)
ws = wb["Lookup results"]
d = ws.cell(row=2, column=4).value
print("CELL D raw:"); print(repr(d))
print("matches:", len(RECORD_RE.findall(str(d))))
for m in RECORD_RE.finditer(str(d)):
    print("  ", m.groupdict())
f = ws.cell(row=2, column=6).value
print("\nCELL F matches:", len(RECORD_RE.findall(str(f))))
