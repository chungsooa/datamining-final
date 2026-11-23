import sys; sys.path.insert(0, r"C:\Users\DS\data-mining\w4-2-rebuild")
import re, openpyxl, pandas as pd
exec(open(r"C:\Users\DS\data-mining\w4-2-rebuild\build_figures.py",encoding="utf-8").read().split("# ---------------------------------------------------------------- console")[0].replace('fig.savefig','#fig.savefig').replace('plt.close(fig)','#plt.close(fig)'))
print("rec rows:", len(rec))
print(rec.target.value_counts().to_string())
print("\nAChE rows:", (rec.target=='AChE').sum())
print("AChE ingredients:", rec[rec.target=='AChE'].ingredient.nunique())
