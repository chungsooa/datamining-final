import pandas as pd, openpyxl
t = pd.read_csv(r"C:\Users\DS\data-mining\_claude0928\tidy_records.csv")
b = pd.read_csv(r"C:\Users\DS\data-mining\_claude0928\best_per_compound_target.csv")

print("=== 1. Inactive rows that DO carry a numeric value (contradiction) ===")
print(t[(t.outcome=='Inactive') & t.value_uM.notna()].to_string(index=False))

print("\n=== 2. AChE: any numeric at all? ===")
a = t[t.target=='AChE']
print("n=",len(a),"| numeric values:", a.value_uM.notna().sum(), "| outcomes:", a.outcome.unique(), "| AIDs:", sorted(a.aid.unique()))

print("\n=== 3. 'best' selection bias: how many Active records per cell, and how big is the spread? ===")
g = t[t.outcome=='Active'].groupby(['ingredient','target'])['value_uM']
agg = g.agg(n='count', best='min', worst='max')
agg['ratio_worst_over_best'] = (agg.worst/agg.best).round(1)
print(agg.sort_values('best').to_string())

print("\n=== 4. duplicate AID reuse across targets (same assay, multiple endpoints) ===")
print(t.groupby('aid')['target'].nunique().sort_values(ascending=False).head(10).to_string())

print("\n=== 5. workbook coverage: 37 ingredients vs 11 with records ===")
wb = openpyxl.load_workbook(r"C:\Users\DS\data-mining\Insecticide_Ingredient_Combinations_Classroom_screened_extended_final.xlsx", data_only=True)
ws = wb['Lookup results']
rows = list(ws.iter_rows(min_row=2, values_only=True))
print("workbook ingredient rows:", len(rows))
names = [r[1] for r in rows]
have = set(t.ingredient.unique())
missing = [n for n in names if n not in have]
print("with numeric records:", len(have), "| without:", len(missing))
print("\n-- ingredients with NO records, by PubChem assay-record count col G --")
for n in missing:
    i = names.index(n)
    print(f"  {n[:46]:48s} G={rows[i][6]}")

print("\n=== 6. role of the 11 with records ===")
print(b.groupby('role')['ingredient'].nunique().to_string())
print("PBO / Piperonyl butoxide has records?", 'Piperonyl butoxide' in have)
