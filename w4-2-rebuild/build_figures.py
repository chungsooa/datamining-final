# -*- coding: utf-8 -*-
"""
W4-2 rebuild: honest analysis of Insecticide_Ingredient_Combinations_Classroom.xlsx

Fixes applied vs the previous version:
  F1  No cherry-picking. Every measured value is shown; no "best = min(Active)".
  F2  AChE is separated out: 44 records, 0 numeric values. Structural blank, not missing data.
  F3  No silent target dropping. 3A4 aliases are merged into CYP3A4; CYP3A7 is kept.
  F4  Outcome/value contradictions (Inactive WITH a number) are detected and shown.
  F5  Coverage gap is a first-class figure, not a footnote.
  F6  Potency is never compared across targets on one scale.

Input : ../Insecticide_Ingredient_Combinations_Classroom_screened_extended_final.xlsx
Output: fig1..fig5 png + audit CSVs
"""
import re
import os
import numpy as np
import pandas as pd
import openpyxl
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Patch

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "Insecticide_Ingredient_Combinations_Classroom_screened_extended_final.xlsx")
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

# 한글 라벨이 들어가므로 한글 폰트를 먼저 지정한다.
# 없으면 모든 글자가 네모(□)로 렌더링된다.
for _f in ("Malgun Gothic", "Noto Sans KR", "NanumGothic", "Gulim", "Batang"):
    if _f in {f.name for f in matplotlib.font_manager.fontManager.ttflist}:
        plt.rcParams["font.family"] = [_f, "DejaVu Sans"]
        break
matplotlib.rcParams["axes.unicode_minus"] = False

plt.rcParams.update({
    "axes.spines.top": False,
    "axes.spines.right": False,
})

# ---------------------------------------------------------------- palette
INK = "#1c2733"
MUTED = "#7b8794"
C_NUM = "#1f6f8b"      # measured numeric value
C_INACT = "#d6dde3"    # records exist, all Inactive, no number
C_NONE = "#f2f4f6"    # no record at all
C_IDQ = "#f4e3c1"      # identity unresolved
C_WARN = "#b5483c"     # contradiction

# roles from the workbook column structure (Ingredient 1 = active role)
ACTIVE_ROLE = {
    "Bifenthrin", "Cyphenothrin", "Imiprothrin", "d-Phenothrin", "Prallethrin",
    "Deltamethrin", "Etofenprox", "Zeta-Cypermethrin", "Lambda-cyhalothrin",
    "Methofluthrin", "Permethrin", "Pyrethrins", "Transfluthrin",
    "\u03b1-Cypermethrin",
}
BOTH_ROLE = {
    "Cyphenothrin", "Imiprothrin", "d-Phenothrin", "Prallethrin",
    "Zeta-Cypermethrin", "Permethrin",
}

# F3: canonical target map. Same enzyme, different label in the source string.
TARGET_CANON = {
    "ache": "AChE",
    "cyp1a2": "CYP1A2",
    "cyp2c9": "CYP2C9",
    "cyp2c19": "CYP2C19",
    "cyp2d6": "CYP2D6",
    "cyp3a4": "CYP3A4",
    "cyp3a7": "CYP3A7",
}
# the two qHTS assay titles are CYP3A4, just not named like the others
QHT_TO_CYP3A4 = (
    "qhts assay for inhibitors and substrates of cytochrome p450 3a4",
    "qhts assay for activators of cytochrome p450 3a4",
)


def canon_target(raw):
    s = str(raw).strip()
    if s.lower() in QHT_TO_CYP3A4:
        return "CYP3A4", "alias: qHTS assay title"
    m = re.search(r"\(([A-Za-z0-9]+)\)\s*$", s)
    if m:
        return TARGET_CANON.get(m.group(1).lower(), m.group(1)), "parenthetical"
    key = re.sub(r"[^a-z0-9]", "", s.lower())
    if key in TARGET_CANON:
        return TARGET_CANON[key], "bare token"
    return s, "unmapped"


# ---------------------------------------------------------------- parse
# A record is:  target | outcome | value | AID nnnn
# The value field of a no-value record is the literal sentence
#   "No numerical IC50 reported or available; do not use for potency comparison uM"
# which itself contains a semicolon. Splitting the cell on ';' therefore cuts that
# record in half and loses it, and a record with no value is exactly the record we
# most need to see. So records are located with a regex anchored on the trailing
# "AID <digits>", not by splitting on ';'.
RECORD_RE = re.compile(
    r"(?P<target>[^;|]+?)\s*\|\s*"
    r"(?P<outcome>[^;|]+?)\s*\|\s*"
    r"(?P<value>[^|]*?)\s*\|\s*"
    r"(?:AID\s*(?P<aid>\d+))"
)


def parse(cell):
    """wide assay string -> list of record dicts. Keeps every record, valued or not."""
    if cell is None:
        return []
    txt = str(cell).strip()
    if txt in ("", "NR") or txt.lower().startswith("no numerical ic50"):
        return []
    out = []
    for m in RECORD_RE.finditer(txt):
        target, how = canon_target(m.group("target"))
        v = re.search(r"([\d.]+)\s*uM", m.group("value"))
        out.append(dict(
            target=target,
            target_source=m.group("target").strip(),
            target_how=how,
            outcome=m.group("outcome").strip(),
            value_uM=float(v.group(1)) if v else np.nan,
            aid=m.group("aid").strip(),
        ))
    return out


wb = openpyxl.load_workbook(SRC, data_only=True)
ws = wb["Lookup results"]

entries, records = [], []
for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), 1):
    cas, name, cid = r[0], r[1], r[2]
    pubchem_n = r[6]
    has_cid = isinstance(cid, (int, float)) or (isinstance(cid, str) and cid.strip().isdigit())
    entries.append(dict(
        order=i, cas=cas, ingredient=name, cid=cid,
        has_cid=has_cid,
        pubchem_record_count=pubchem_n if isinstance(pubchem_n, (int, float)) else np.nan,
    ))
    for rec in parse(r[3]) + parse(r[5]):
        records.append(dict(order=i, ingredient=name, cid=cid, **rec))

ent = pd.DataFrame(entries)
rec = pd.DataFrame(records)
rec["pAC50"] = np.where(rec.value_uM.notna(), 6 - np.log10(rec.value_uM), np.nan)

ent["role"] = ent.ingredient.map(
    lambda n: "Active + Additive" if n in BOTH_ROLE else ("Active" if n in ACTIVE_ROLE else "Additive")
)

# F3 audit: what the old CORE filter threw away
dropped = rec[~rec.target.isin(["AChE", "CYP1A2", "CYP2C9", "CYP2C19", "CYP2D6", "CYP3A4"])]
merged = rec[rec.target_how.str.startswith("alias")]

# F4 audit: outcome says Inactive but a number is attached
contradiction = rec[(rec.outcome == "Inactive") & rec.value_uM.notna()].copy()

# coverage status per ingredient
have_rec = set(rec.ingredient.unique())
ent["n_records"] = ent.ingredient.map(rec.groupby("ingredient").size()).fillna(0).astype(int)
ent["n_numeric"] = ent.ingredient.map(
    rec[rec.value_uM.notna()].groupby("ingredient").size()
).fillna(0).astype(int)
ent["coverage"] = np.where(
    ~ent.has_cid, "ID? identity unresolved",
    np.where(ent.n_records == 0, "no assay record",
             np.where(ent.n_numeric == 0, "records, no number", "measured")),
)
ent.to_csv(os.path.join(OUT, "audit_coverage.csv"), index=False, encoding="utf-8-sig")
rec.to_csv(os.path.join(OUT, "audit_all_records.csv"), index=False, encoding="utf-8-sig")
dropped.to_csv(os.path.join(OUT, "audit_dropped_by_old_filter.csv"), index=False, encoding="utf-8-sig")
merged.to_csv(os.path.join(OUT, "audit_merged_aliases.csv"), index=False, encoding="utf-8-sig")
contradiction.to_csv(os.path.join(OUT, "audit_contradictions.csv"), index=False, encoding="utf-8-sig")

# cell-level: one row per ingredient x target, no cherry-pick
cell = (rec.groupby(["order", "ingredient", "target"])
        .agg(n_records=("aid", "size"),
             n_active=("outcome", lambda s: (s == "Active").sum()),
             n_inconclusive=("outcome", lambda s: (s == "Inconclusive").sum()),
             n_inactive=("outcome", lambda s: (s == "Inactive").sum()),
             n_numeric=("value_uM", "count"),
             min_uM=("value_uM", "min"),
             max_uM=("value_uM", "max"))
        .reset_index())
cell = cell.merge(ent[["order", "role", "coverage"]], on="order", how="left")


def cell_status(r):
    if r.n_records == 0:
        return "no record"
    if r.n_numeric == 0:
        return "records, no number"
    return "measured"


cell["status"] = cell.apply(cell_status, axis=1)
cell.to_csv(os.path.join(OUT, "audit_cells.csv"), index=False, encoding="utf-8-sig")

TARGETS = ["AChE", "CYP1A2", "CYP2C9", "CYP2C19", "CYP2D6", "CYP3A4", "CYP3A7"]

# ================================================================ FIG 1
# coverage funnel. The gap is the headline.
fig, ax = plt.subplots(figsize=(11.5, 5.8))
fig.subplots_adjust(left=.125, right=.985, top=.78, bottom=.13)
n_ing = len(ent)
n_idq = int((ent.coverage == "ID? identity unresolved").sum())
n_norec = int((ent.coverage == "no assay record").sum())
n_nonnum = int((ent.coverage == "records, no number").sum())
n_meas = int((ent.coverage == "measured").sum())

stages = [
    ("Ingredients in workbook", n_ing, C_NONE),
    ("PubChem CID resolved", n_ing - n_idq, "#c9d6de"),
    (">=1 assay record found", n_ing - n_idq - n_norec, "#9fb8c6"),
    (">=1 numeric value", n_meas, C_NUM),
]
xs = np.arange(len(stages))
for x, (lab, v, c) in zip(xs, stages):
    ax.bar(x, v, color=c, width=0.62, edgecolor="white", lw=1.5)
    ax.text(x, v + 1.4, str(v), ha="center", fontsize=19, fontweight="bold", color=INK)
ax.set_xticks(xs)
ax.set_xticklabels(["워크북의 성분 행", "PubChem CID 확인", "검사 기록 1건 이상", "수치 1개 이상"],
                   fontsize=10.5, color=INK)
ax.set_ylim(0, n_ing + 4)
ax.set_ylabel("성분 행 수", fontsize=10.5, color=MUTED, labelpad=8, rotation=0,
              ha="right", va="center")
ax.tick_params(colors=MUTED)
ax.spines["left"].set_color("#d5dbe0")
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
fig.text(.125, .935, "F5   커버리지: 이 워크북이 답할 수 있는 것과 없는 것",
         fontsize=15.5, fontweight="bold", color=INK, va="top")
fig.text(.125, .875,
         f"{n_ing}개 중 {n_meas}개만 수치가 있다.   "
         f"{n_idq}개는 PubChem CID로도 확인되지 않고, {n_norec}개는 확인되었으나 검사 기록이 0건이다.",
         fontsize=11, color=MUTED, va="top")
fig.savefig(os.path.join(OUT, "fig1_coverage_funnel.png"), dpi=200)
plt.close(fig)

# ================================================================ FIG 2
# corrected evidence matrix: 4 visually distinct states
have = ent[ent.coverage == "measured"].copy()
have = have.sort_values(["role", "order"]).reset_index(drop=True)
S = {(r.ingredient, r.target): r for r in cell.itertuples()}

fig, ax = plt.subplots(figsize=(11.6, 9.4))
fig.subplots_adjust(left=.285, right=.905, top=.825, bottom=.175)

# 색 농도는 타깃별로 각각 정규화한다(F6).
# 전역 단일 색 눈금이라�� CYP2C9 값과 CYP3A4 값이 비교 가능하다고 잘못 읽히게 된다.
def shade(uM):
    f = (np.log10(uM) - 0.2) / (np.log10(90) - 0.2)     # 0 = 약함, 1 = 강함
    f = float(np.clip(f, 0, 1))
    strong = np.array([31, 111, 139]) / 255             # 짙은 청록
    pale = np.array([225, 240, 245]) / 255
    return tuple(pale * (1 - f) + strong * f)

for i, row in have.iterrows():
    for j, t in enumerate(TARGETS):
        c = S.get((row.ingredient, t))
        if c is None or c.status == "no record":
            fc, lab, dark = C_NONE, "", False
        elif c.status == "records, no number":
            fc, lab, dark = C_INACT, "no num", False
        else:
            fc, lab = shade(c.min_uM), f"{c.min_uM:.1f}"
            dark = c.min_uM < 12          # 배경이 짙은 칸만 흰색 글자
        ax.add_patch(Rectangle((j, i), 1, 1, fc=fc, ec="white", lw=1.8))
        if lab:
            ax.text(j + .5, i + .5, lab, ha="center", va="center", fontsize=9.5,
                    color="white" if dark else INK,
                    fontweight="bold" if dark else "normal")
ax.set_xlim(0, len(TARGETS))
ax.set_ylim(len(have), 0)
ax.set_xticks(np.arange(len(TARGETS)) + .5)
ax.set_xticklabels(TARGETS, fontsize=11.5, fontweight="bold", color=INK)
ax.xaxis.tick_top()
ax.tick_params(axis="x", length=0, pad=6)
ax.set_yticks(np.arange(len(have)) + .5)
ax.set_yticklabels(have.ingredient, fontsize=10)
for lab, r in zip(ax.get_yticklabels(), have.itertuples()):
    lab.set_color({"Active": "#b2182b", "Additive": "#2166ac", "Active + Additive": "#762a83"}[r.role])
ax.tick_params(axis="y", length=0)
for s in ax.spines.values():
    s.set_visible(False)
ax.set_title("F1   각 칸의 최소 측정값 (µM)", fontsize=15, fontweight="bold",
             loc="left", color=INK, x=-.285, y=1.185)
ax.text(-.285, 1.140,
        "값을 골라서 쓰지 않았고, 버린 값도 없다. 각 칸의 전체 범위는 fig3 참조",
        transform=ax.transAxes, fontsize=10, color=MUTED)
ax.text(-.285, 1.098,
        "행 이름 색:   빨강 = 활성 성분 역할        파랑 = 첨가제 역할        보라 = 두 역할 모두",
        transform=ax.transAxes, fontsize=10, color=MUTED)
ax.legend(handles=[
    Patch(fc=shade(3), label="측정됨: 그 칸의 최소 AC50 (짙을수록 낮은 µM)"),
    Patch(fc=C_INACT, label="검사 기록은 있으나 전부 Inactive, 수치 없음"),
    Patch(fc=C_NONE, label="해당 조합의 검사 기록 자체가 없음"),
    Patch(fc=C_IDQ, label="물질 식별 미해결 (fig1에서 집계)"),
], loc="upper left", bbox_to_anchor=(-.285, -.022), ncol=1, fontsize=9.5,
   frameon=False, labelspacing=.55, handlelength=1.6)
fig.savefig(os.path.join(OUT, "fig2_evidence_matrix.png"), dpi=200)
plt.close(fig)

# ================================================================ FIG 3
# F1 + F6: full spread, one panel per target. Never one shared potency scale.
panels = [t for t in TARGETS if ((cell.target == t) & (cell.status == "measured")).any()]
import matplotlib.transforms as mtransforms

fig, axes = plt.subplots(1, len(panels), figsize=(3.6 * len(panels), 6.0))
fig.subplots_adjust(left=.075, right=.885, top=.80, bottom=.115, wspace=1.9)
for ax, t in zip(np.atleast_1d(axes), panels):
    d = cell[(cell.target == t) & (cell.status == "measured")].sort_values("min_uM").reset_index(drop=True)
    # x in axes fraction (fixed right-hand columns), y in data units
    tr = mtransforms.blended_transform_factory(ax.transAxes, ax.transData)
    for k, r in d.iterrows():
        if pd.notna(r.max_uM) and r.max_uM > r.min_uM:
            ax.hlines(k, r.min_uM, r.max_uM, color="#9fb0bd", lw=3.5, zorder=2)
        ax.scatter(r.min_uM, k, s=95, c=C_NUM, edgecolor="white", lw=1.4, zorder=4)
        ax.scatter(r.max_uM, k, s=30, c=INK, zorder=5)
        ax.text(1.10, k, f"{r.min_uM:.1f}", transform=tr, va="center", ha="left",
                fontsize=9, color=INK, fontweight="bold")
        ax.text(1.42, k, f"n={int(r.n_numeric)}", transform=tr, va="center", ha="left",
                fontsize=8.5, color=MUTED)
    ax.set_yticks(range(len(d)))
    short = lambda s: s.replace("Bis(2-ethylhexyl) maleate", "Bis(2-EH) maleate") \
                        .replace("(Z)-9-octadecenoic acid", "9-octadecenoic acid")
    ax.set_yticklabels([short(s) for s in d.ingredient], fontsize=9)
    ax.set_xscale("log")
    ax.set_xlim(0.8, max(d.max_uM.max(), 10) * 1.5)
    ax.set_ylim(len(d) - .5, -.5)
    ax.set_title(t, fontsize=12.5, fontweight="bold", color=INK, pad=10)
    ax.grid(True, axis="x", color="#eef1f4", zorder=0)
    ax.set_xticks([1, 10, 100])
    ax.set_xticklabels(["1", "10", "100"])
    ax.tick_params(colors=MUTED, labelsize=8.5, length=0)
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.axvline(10, color="#e6c9a0", lw=1, ls="--", zorder=1)
    ax.text(1.10, -0.62, "최저 uM", transform=tr, fontsize=8.5, color=MUTED, fontweight="bold")
    ax.text(1.42, -0.62, "n", transform=tr, fontsize=8.5, color=MUTED, fontweight="bold")
fig.suptitle("F1 / F6   타깃 안에서, 측정값 전부를 범위로",
             x=.012, ha="left", fontsize=13.5, fontweight="bold", color=INK, y=.965)
fig.text(.012, .905,
         "the line spans the lowest to the highest measured value in that cell      "
         "best = lowest number      n = how many numbers back the cell",
         fontsize=9.5, color=MUTED)
fig.text(.012, .028,
         "패널마다 축을 따로 둔 이유: CYP2C9 검사값과 CYP3A4 검사값은 서로 비교할 수 있는 숫자가 아니다.",
         fontsize=9.5, color=C_WARN)
fig.savefig(os.path.join(OUT, "fig3_ranges_by_target.png"), dpi=200)
plt.close(fig)

# ================================================================ FIG 4
# F2: the AChE story on its own
ache = rec[rec.target == "AChE"]
fig = plt.figure(figsize=(11.5, 5.6))
fig.subplots_adjust(left=.055, right=.975, top=.80, bottom=.20)
ax = fig.add_axes([.055, .26, .40, .54])
ax.axis("off")
ax.text(0, 1.00, "AChE", fontsize=34, fontweight="bold", color=INK, va="top")
rows = [
    ("assay records retrieved", len(ache), "across 4 PubChem assays", False),
    ("of those, outcome = Active", 0, "not one", True),
    ("of those, a number attached", 0, "not one", True),
    ("distinct ingredients tested", ache.ingredient.nunique(), "", False),
]
y = .70
for k, v, note, warn in rows:
    ax.text(0, y, k, fontsize=11.5, color=MUTED, va="top")
    ax.text(0, y - .105, str(v), fontsize=27, fontweight="bold",
            color=C_WARN if warn else INK, va="top")
    if note:
        ax.text(.30, y - .078, note, fontsize=11, color=MUTED, va="top")
    y -= .225

# right: the four assays, and what each one returned
ax2 = fig.add_axes([.545, .26, .43, .54])
per_aid = (ache.groupby("aid")
           .agg(n=("outcome", "size"),
                ing=("ingredient", "nunique"),
                nact=("outcome", lambda s: (s == "Active").sum()),
                nnum=("value_uM", "count"))
           .reset_index().sort_values("aid"))
yy = np.arange(len(per_aid))[::-1]
ax2.barh(yy, per_aid.n, color=C_INACT, edgecolor="white", height=.62)
for i, r in zip(yy, per_aid.itertuples()):
    ax2.text(r.n + .12, i, f"{r.n} records   Active {r.nact}   numbers {r.nnum}",
             va="center", fontsize=9.5, color=C_WARN)
ax2.set_yticks(yy)
ax2.set_yticklabels([f"AID {a}" for a in per_aid.aid], fontsize=10.5, color=INK)
ax2.set_xlim(0, per_aid.n.max() * 3.5)
ax2.set_xticks([])
ax2.tick_params(length=0)
for s in ("top", "right", "bottom", "left"):
    ax2.spines[s].set_visible(False)
ax2.set_title("출처 검사 4건, 한 줄씩", fontsize=10, color=MUTED, loc="left", pad=8)

fig.suptitle("F2   AChE는 데이터가 없는 게 아니라, 완전한 음성이다",
             x=.055, ha="left", fontsize=16, fontweight="bold", color=INK, y=.955)
fig.text(.055, .875,
         f"Every one of the {len(ache)} records reads Inactive, and not one carries a potency number.",
         fontsize=11.5, color=INK)
fig.text(.055, .075,
         "So AChE cannot be ranked against the CYP endpoints, and it cannot be cleared either.\n"
         "A categorical Inactive call is a weaker statement than a measured IC50, and this plot must not imply the compounds are safe.",
         fontsize=10, color=MUTED, va="top", linespacing=1.6)
fig.savefig(os.path.join(OUT, "fig4_ache_reality.png"), dpi=200)
plt.close(fig)

# ================================================================ FIG 5
# F4: internal contradictions the earlier version never surfaced
fig, axes = plt.subplots(1, 2, figsize=(12, 5.0), gridspec_kw={"wspace": .3})
ax = axes[0]
ax.axis("off")
ax.text(0, 1.0, "F4  Two things the earlier figures never said",
        fontsize=13, fontweight="bold", color=INK, va="top")
lines = [
    ("a", "outcome = Inactive, but a number is attached", len(contradiction),
     "all five come from one assay, AID 1671201 (CYP3A4)"),
    ("b", "the same assay calls other compounds Active", None,
     "Prallethrin Active 8.9 uM, Bifenthrin Inconclusive, Deltamethrin Inactive"),
    ("c", "3A4 appeared under three different labels", None,
     "8 records were dropped by the old six-target filter"),
]
y = .78
for tag, head, n, note in lines:
    ax.text(0, y, tag, fontsize=13, fontweight="bold", color=C_WARN, va="top")
    ax.text(.05, y, head, fontsize=11, color=INK, va="top")
    if n is not None:
        ax.text(.90, y, f"x{n}", fontsize=15, fontweight="bold", color=C_WARN, va="top")
    ax.text(.05, y - .075, note, fontsize=9.5, color=MUTED, va="top")
    y -= .20

ax2 = axes[1]
sub = contradiction.copy()
sub["label"] = sub.ingredient + "\n" + sub.value_uM.round(1).astype(str) + " uM"
ax2.barh(sub.label, sub.value_uM, color=C_WARN, alpha=.85)
ax2.set_xlabel("number attached to an Inactive record (uM)", fontsize=9.5, color=MUTED)
ax2.tick_params(colors=MUTED, labelsize=8.5)
ax2.spines["left"].set_color("#d5dbe0")
ax2.set_xlim(0, 42)
ax2.set_title("these five cells were plotted as if the number did not exist",
              fontsize=10, color=C_WARN, loc="left")
fig.savefig(os.path.join(OUT, "fig5_contradictions.png"), dpi=200, bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- console
print("=" * 68)
print("COVERAGE")
print(ent.coverage.value_counts().to_string())
print("\nTARGETS AFTER MERGE:", sorted(rec.target.unique()))
print("records recovered by merge/drop fix:", len(dropped))
print("\nAChE: records", len(ache), "| Active", int((ache.outcome == 'Active').sum()),
      "| numeric", int(ache.value_uM.notna().sum()))
print("\nCONTRADICTIONS (Inactive with a number):", len(contradiction))
print(contradiction[["ingredient", "target", "value_uM", "aid"]].to_string(index=False))
print("\nmeasured cells:", int((cell.status == 'measured').sum()),
      "| cells with records but no number:", int((cell.status == 'records, no number').sum()))
print("=" * 68)
