import pandas as pd
t = pd.read_csv(r"C:\Users\DS\data-mining\_claude0928\tidy_records.csv")
print("=== raw target strings found by the parser ===")
print(t.target.value_counts().to_string())
print("\n=== rows the CORE filter silently dropped ===")
drop = t[~t.target.isin(['AChE','CYP1A2','CYP2C9','CYP2C19','CYP2D6','CYP3A4'])]
print(drop.to_string(index=False))
print("\n=== AID 1671201 usage (the one producing Inactive+values) ===")
print(t[t.aid==1671201][['ingredient','target','outcome','value_uM']].to_string(index=False))
