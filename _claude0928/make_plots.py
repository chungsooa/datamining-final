# -*- coding: utf-8 -*-
"""
Insecticide ingredient x target 최적값(best potency) 시각화
- 입력 : Insecticide_Ingredient_Combinations_Classroom.xlsx (Lookup results 시트)
- 출력 : tidy CSV 2개 + 그림 3개 (heatmap / bubble matrix / ranked dot plot)
- 라이브러리 : pandas, numpy, matplotlib (수업 슬라이드 권장)
"""
import re, os, textwrap
import numpy as np
import pandas as pd
import openpyxl
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.patches import Rectangle, Patch
from matplotlib.lines import Line2D

SRC = '/mnt/user-data/uploads/Insecticide_Ingredient_Combinations_Classroom.xlsx'
OUT = '/mnt/user-data/outputs'
os.makedirs(OUT, exist_ok=True)

CORE = ['AChE', 'CYP1A2', 'CYP2C9', 'CYP2C19', 'CYP2D6', 'CYP3A4']  # 그림에 쓸 핵심 타겟
plt.rcParams['font.family'] = ['Noto Sans CJK JP', 'DejaVu Sans']    # 한글 이름(페퍼민트오일) 표시용

# ---------------------------------------------------------------- 1) 파싱 (wide 문자열 -> long 레코드)
def parse(cell):
    if cell is None or str(cell).strip() in ('NR', ''):
        return []
    recs = []
    for rec in str(cell).split(';'):
        p = [x.strip() for x in rec.split('|')]
        if len(p) < 4:
            continue
        m = re.search(r'\(([^)]+)\)\s*$', p[0])
        v = re.match(r'([\d.]+)\s*uM', p[2])
        recs.append(dict(target=m.group(1) if m else p[0], outcome=p[1],
                         value_uM=float(v.group(1)) if v else np.nan,
                         aid=p[3].replace('AID', '').strip()))
    return recs

ws = openpyxl.load_workbook(SRC, data_only=True).worksheets[0]
entries, rows = [], []
for i, r in enumerate(ws.iter_rows(min_row=2, values_only=True), 1):
    cas, name, cid = r[0], r[1], r[2]
    entries.append(dict(order=i, cas=cas, ingredient=name, cid=cid, has_cid=(cid != 'NR')))
    for rec in parse(r[3]) + parse(r[5]):
        rows.append(dict(order=i, ingredient=name, cid=cid, **rec))
entries = pd.DataFrame(entries)
rec = pd.DataFrame(rows)
rec['pAC50'] = np.where(rec.value_uM.notna(), 6 - np.log10(rec.value_uM), np.nan)  # 클수록 강함

# ---------------------------------------------------------------- 2) 물질 x 타겟 요약 (최적 = Active 중 최소 AC50)
def summarize(g):
    act = g[g.outcome == 'Active']
    inc = g[g.outcome == 'Inconclusive']
    best = act.value_uM.min() if act.value_uM.notna().any() else np.nan
    return pd.Series(dict(
        n_records=len(g), n_active=len(act), n_inconclusive=len(inc),
        n_inactive=(g.outcome == 'Inactive').sum(),
        best_uM=best, worst_active_uM=act.value_uM.max() if len(act) else np.nan,
        best_pAC50=6 - np.log10(best) if pd.notna(best) else np.nan))

core = rec[rec.target.isin(CORE)]
summ = core.groupby(['order', 'ingredient', 'target']).apply(summarize, include_groups=False).reset_index()

def status(row):
    if row.n_active > 0:       return 'Active'
    if row.n_inconclusive > 0: return 'Inconclusive'
    return 'Inactive'
summ['status'] = summ.apply(status, axis=1)

# 워크북 역할 (W4-2 슬라이드 기준: Ingredient 1 = active, 나머지 = additive, 6개는 양쪽 등장)
ACTIVE = {'Bifenthrin','Cyphenothrin','Imiprothrin','d-Phenothrin','Prallethrin','Deltamethrin','Etofenprox',
          'Zeta-Cypermethrin','Lambda-cyhalothrin','Methofluthrin','Permethrin','Pyrethrins','Transfluthrin','α-Cypermethrin'}
BOTH = {'Cyphenothrin','Imiprothrin','d-Phenothrin','Prallethrin','Zeta-Cypermethrin','Permethrin'}
entries['role'] = entries.ingredient.map(lambda n: 'Active + Additive' if n in BOTH
                                         else ('Active' if n in ACTIVE else 'Additive'))
entries['data_status'] = np.where(~entries.has_cid, 'ID? (no PubChem CID)',
                          np.where(entries.ingredient.isin(rec.ingredient.unique()), 'Records found',
                                   'CID found, 0 records'))

# 저장 (변환 결과)
rec.merge(entries[['order', 'role']], on='order').to_csv(f'{OUT}/tidy_records.csv', index=False, encoding='utf-8-sig')
summ.merge(entries[['order', 'role', 'data_status']], on='order').to_csv(
    f'{OUT}/best_per_compound_target.csv', index=False, encoding='utf-8-sig')

# ---------------------------------------------------------------- 3) 그림용 행렬
have = entries[entries.data_status == 'Records found'].copy()
# 행 정렬: 전체 타겟 중 가장 강한 pAC50 순 (강한 물질이 위로)
top = summ.groupby('ingredient').best_pAC50.max().reindex(have.ingredient).fillna(-9)
have['top'] = have.ingredient.map(top)
have = have.sort_values('top', ascending=False).reset_index(drop=True)
names = have.ingredient.tolist()
S = {(r.ingredient, r.target): r for r in summ.itertuples()}

C_INACT, C_INCON = '#e8e8e8', '#f3d9a4'
cmap = plt.get_cmap('YlOrRd')
norm = Normalize(vmin=4.5, vmax=6.0)   # 약함(30 uM) -> 강함(1 uM)

def note_unresolved(ax_or_fig, x, y, fontsize=8, width=135):
    grp = entries[entries.data_status != 'Records found']
    zero = grp[grp.data_status == 'CID found, 0 records'].ingredient.tolist()
    unres = grp[grp.data_status == 'ID? (no PubChem CID)'].ingredient.tolist()
    short = lambda n: n if len(n) < 24 else n[:22] + '…'
    t1 = f'CID found but 0 PubChem records ({len(zero)}): ' + ', '.join(zero)
    t2 = (f'ID? = no PubChem CID, NOT the same as absent ({len(unres)}): ' + ', '.join(short(n) for n in unres))
    txt = textwrap.fill(t1, width) + '\n' + textwrap.fill(t2, width)
    ax_or_fig.text(x, y, txt, fontsize=fontsize, va='top', color='#444')

# ---------------------------------------------------------------- FIGURE A : heatmap
fig, ax = plt.subplots(figsize=(9.5, 8.8))
for i, n in enumerate(names):
    for j, t in enumerate(CORE):
        r = S.get((n, t))
        if r is None:
            fc, txt = 'white', 'no rec.'
        elif r.status == 'Active':
            fc, txt = cmap(norm(r.best_pAC50)), f'{r.best_uM:.1f}'
        elif r.status == 'Inconclusive':
            fc, txt = C_INCON, 'inc.'
        else:
            fc, txt = C_INACT, '—'
        ax.add_patch(Rectangle((j, i), 1, 1, fc=fc, ec='white', lw=1.5))
        if r is not None and r.status == 'Active':
            ax.text(j + .5, i + .42, txt, ha='center', va='center', fontsize=9,
                    color='white' if r.best_pAC50 > 5.4 else 'black', fontweight='bold')
            ax.text(j + .5, i + .75, f'{int(r.n_active)}/{int(r.n_records)} active', ha='center', va='center',
                    fontsize=6.5, color='white' if r.best_pAC50 > 5.4 else '#333')
        else:
            ax.text(j + .5, i + .5, txt, ha='center', va='center', fontsize=8, color='#777')
ax.set_xlim(0, len(CORE)); ax.set_ylim(len(names), 0)
ax.set_xticks(np.arange(len(CORE)) + .5); ax.set_xticklabels(CORE, fontsize=10)
ax.xaxis.tick_top()
roles = have.set_index('ingredient').role
ax.set_yticks(np.arange(len(names)) + .5)
ax.set_yticklabels([f'{n}' for n in names], fontsize=9)
for lab, n in zip(ax.get_yticklabels(), names):
    lab.set_color({'Active': '#b2182b', 'Additive': '#2166ac', 'Active + Additive': '#762a83'}[roles[n]])
for s in ax.spines.values(): s.set_visible(False)
ax.tick_params(length=0)
ax.set_title('Best (lowest AC50, µM) measured value per ingredient × target\n'
             'PubChem assay records in the class workbook — only outcome = Active counts as "best"',
             fontsize=11, pad=38, loc='left')
sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
cb = fig.colorbar(sm, ax=ax, fraction=.03, pad=.02, extend='min')
cb.set_label('pAC50 = 6 − log10(AC50 µM)   (darker = stronger)')
cb.set_ticks([4.5, 5.0, 5.5, 6.0]); cb.set_ticklabels(['4.5\n(32 µM)', '5.0\n(10 µM)', '5.5\n(3 µM)', '6.0\n(1 µM)'])
leg = [Patch(fc=C_INACT, label='Inactive only  (—)'), Patch(fc=C_INCON, label='Inconclusive only (inc.)'),
       Line2D([], [], marker='s', ls='', mfc=cmap(.75), mec='none', label='Active: best µM (n active / n records below)'),
       Line2D([], [], ls='', label='label color: red = active role, blue = additive role, purple = both')]
ax.legend(handles=leg, loc='upper left', bbox_to_anchor=(0, -0.02), ncol=2, fontsize=8, frameon=False)
note_unresolved(fig, 0.02, 0.105, 7.5)
fig.subplots_adjust(left=.30, right=.92, top=.86, bottom=.24)
fig.savefig(f'{OUT}/figA_heatmap_best_potency.png', dpi=200); plt.close(fig)

# ---------------------------------------------------------------- FIGURE B : bubble matrix (evidence depth + potency)
fig, ax = plt.subplots(figsize=(9.5, 7.2))
for i, n in enumerate(names):
    for j, t in enumerate(CORE):
        r = S.get((n, t))
        if r is None: continue
        if r.status == 'Active':
            ax.scatter(j, i, s=120 + 260 * r.n_active, c=[r.best_pAC50], cmap=cmap, norm=norm,
                       edgecolor='k', lw=.8, zorder=3)
        elif r.status == 'Inconclusive':
            ax.scatter(j, i, s=90, fc=C_INCON, ec='#a67c00', lw=1, marker='D', zorder=3)
        else:
            ax.scatter(j, i, s=40, fc='white', ec='#999', lw=1, zorder=3)
ax.set_xticks(range(len(CORE))); ax.set_xticklabels(CORE)
ax.set_yticks(range(len(names))); ax.set_yticklabels(names, fontsize=9)
ax.invert_yaxis(); ax.grid(True, color='#eee', zorder=0); ax.set_xlim(-.6, len(CORE) - .4)
ax.set_title('Bubble matrix: color = best potency, size = number of Active records\n(open circle = inactive only, diamond = inconclusive only)',
             fontsize=11, loc='left')
fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=ax, fraction=.03, pad=.02,
             label='pAC50 (darker = stronger)')
fig.tight_layout(); fig.savefig(f'{OUT}/figB_bubble_matrix.png', dpi=200); plt.close(fig)

# ---------------------------------------------------------------- FIGURE C : target별 순위 dot plot (best + Active 범위)
targets = [t for t in CORE if summ[(summ.target == t) & (summ.status == 'Active')].shape[0] > 0]
nmax = max(summ[(summ.target == t) & (summ.status == 'Active')].shape[0] for t in targets)
fig, axes = plt.subplots(1, len(targets), figsize=(3.3 * len(targets), 5.0), sharex=True)
for ax, t in zip(np.atleast_1d(axes), targets):
    d = summ[(summ.target == t) & (summ.status == 'Active')].sort_values('best_uM').reset_index(drop=True)
    for k, r in d.iterrows():
        ax.hlines(k, r.best_uM, r.worst_active_uM, color='#999', lw=2, zorder=2)
        ax.scatter(r.best_uM, k, s=90 if k else 170, c=[r.best_pAC50], cmap=cmap, norm=norm,
                   edgecolor='k', marker='*' if k == 0 else 'o', zorder=3)
    ax.set_yticks(range(len(d))); ax.set_yticklabels(d.ingredient, fontsize=8)
    ax.set_ylim(nmax - 0.5, -0.5); ax.set_xscale('log'); ax.set_xlim(1, 100)  # 행 간격 통일
    ax.set_title(t, fontsize=11); ax.grid(True, axis='x', color='#eee')
    ax.set_xlabel('AC50 (µM, log)')
fig.suptitle('Ranked best potency per target (★ = best; bar = range across Active records). AChE: no Active record for any ingredient', x=.01, ha='left', fontsize=11)
fig.tight_layout(rect=(0, 0, 1, .95)); fig.savefig(f'{OUT}/figC_ranked_dotplot_by_target.png', dpi=200); plt.close(fig)

# ---------------------------------------------------------------- 콘솔 요약
print(entries.data_status.value_counts().to_string())
best_t = (summ[summ.status == 'Active'].sort_values('best_uM').groupby('target').head(1)[['target', 'ingredient', 'best_uM']])
print('\n타겟별 최적 물질:\n', best_t.to_string(index=False))
best_c = (summ[summ.status == 'Active'].sort_values('best_uM').groupby('ingredient').head(1)[['ingredient', 'target', 'best_uM']])
print('\n물질별 최적 타겟:\n', best_c.to_string(index=False))
print('\nAChE Active 수:', int(summ[summ.target == 'AChE'].n_active.sum()))
