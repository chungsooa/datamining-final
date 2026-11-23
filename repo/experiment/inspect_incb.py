import glob,openpyxl
for path in glob.glob('*.xlsx'):
 try:
  wb=openpyxl.load_workbook(path,read_only=True,data_only=True)
  for ws in wb.worksheets:
   for row in ws.iter_rows(values_only=True):
    vals=[str(x) if x is not None else '' for x in row]
    if any('CAS Number (INCB' in x or x == 'IDS' or x == 'Schedule' for x in vals):
     print(path,ws.title,vals)
 except Exception: pass
