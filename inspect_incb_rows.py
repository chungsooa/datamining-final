import openpyxl,glob
path=[p for p in glob.glob('*.xlsx') if 'INCB' in p][0]
wb=openpyxl.load_workbook(path,read_only=True,data_only=True)
for ws in wb.worksheets:
 print(ws.title)
 for i,row in enumerate(ws.iter_rows(values_only=True)):
  if i<5: print(repr(row[:8]))
