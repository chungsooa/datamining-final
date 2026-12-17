"""대안 시각화 모듈.

히트맵을 의도적으로 피한다. 대신 6개 패널로 '값 + 상태 + 신뢰도 + 경로'를
동시에 읽히게 한다.

1. ``plot_evidence_bubble``  : 화합물 x 타겟 버블. 크기=pAC50, 색=증거상태,
                              테두리 굵기/알파=신뢰도, X표시=추정치
2. ``plot_state_matrix``     : 상태 전용 매트릭스(인类是 색이 아니라 글자로도 구분)
3. ``plot_network``          : 4레이어 네트워크. 엣선 색=활성/억제, 굵기=신뢰도,
                              노드 크기=pAC50, 반투명도=상태
4. ``plot_pre_post_slope``   : 개체별 pre->post 꺾은선 + 그룹 평균
5. ``plot_synergy``          : 관측 vs 가산예측 산점(1:1선) + Bliss/Loewe/HSA 비교
6. ``plot_aop_chain``        : AOP 연쇄 도식 + WoE 병목 표시
7. ``plot_coverage``         : 데이터 커버리지/신뢰도 요약
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from .config import (
    INTERACTION_COLORS,
    INTERACTION_STYLES,
    STATE_COLORS,
    STATE_LABELS_KO,
    STATE_ORDER,
    EvidenceState,
    InteractionType,
)
from .network import layered_layout

# 한글 폰트 설정
plt.rcParams["font.family"] = ["Malgun Gothic", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

_MARK = {  # 비색각 보조 표식
    EvidenceState.ACTIVE: "o",
    EvidenceState.WEAK: "^",
    EvidenceState.INCONCLUSIVE: "s",
    EvidenceState.INACTIVE: "o",
    EvidenceState.MISSING: "x",
}


def _save(fig, path: str | None) -> str | None:
    if path is None:
        return None
    fig.savefig(path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


# --------------------------------------------------------------------------- #
# 1. 증거 상태 버블 매트릭스
# --------------------------------------------------------------------------- #
def plot_evidence_bubble(
    classified: pd.DataFrame,
    out_path: str | None = None,
    max_targets: int = 26,
    title: str = "화합물 x 타겟 활성 프로파일 (버블 = pAC50, 색 = 증거상태)",
) -> str | None:
    """핵심 시각화 1.

    버블 반지름  : max pAC50 (해당 화합물-타겟 쌍의 최적값)
    버블 색      : EvidenceState (활성/약한/판정불가/비활성/미검출)
    원 테두리 굵기: confidence (신뢰도가 높을수록 두꺼운 검은 테두리)
    중심 작은 X   : 곡선 미적합 추정값(is_estimated) → 실측과 구분
    회색 배경 사각: 미검출(Missing) 칸을 빈칸 대신 명시
    """
    df = classified.copy()
    if df.empty:
        return None

    # 타겟 선택: 활성 쌍이 많은 순, 그 다음 신경계 관련
    score = df.groupby("target_id")["confidence"].sum().sort_values(ascending=False)
    keep = list(score.index[:max_targets])
    df = df[df["target_id"].isin(keep)]
    if df.empty:
        return None

    compounds = sorted(df["compound_id"].unique())
    targets = [t for t in keep if t in set(df["target_id"])]
    ci = {c: i for i, c in enumerate(compounds)}
    ti = {t: i for i, t in enumerate(targets)}

    n_c, n_t = len(compounds), len(targets)
    fig_w = max(9.0, n_t * 0.42 + 3.0)
    fig_h = max(4.0, n_c * 0.55 + 2.2)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))

    for j, t in enumerate(targets):
        for i, c in enumerate(compounds):
            ax.add_patch(Rectangle((j - 0.48, i - 0.46), 0.96, 0.92,
                                   facecolor="#FAFAFA" if (i + j) % 2 == 0 else "#FFFFFF",
                                   edgecolor="none", zorder=0))

    for r in df.itertuples(index=False):
        if r.compound_id not in ci or r.target_id not in ti:
            continue
        x, y = ti[r.target_id], ci[r.compound_id]
        state = r.evidence_state
        color = STATE_COLORS.get(state, "#CCCCCC")
        pac = r.optimal_pac50 if r.optimal_pac50 is not None else np.nan
        if state == EvidenceState.MISSING or not np.isfinite(pac):
            # 결측: 얇은 십자 + 옅은 원
            ax.plot(x, y, marker="x", ms=9, mew=1.6, color="#BBBBBB", zorder=2)
            ax.add_patch(Circle((x, y), 0.20, facecolor="none", edgecolor="#DDDDDD",
                                lw=1.0, ls=(0, (2, 2)), zorder=1))
            continue

        size = 40 + 620 * float(np.clip(pac, 0, 9) / 9.0) ** 1.6
        conf = float(r.confidence)
        ax.scatter(x, y, s=size, c=color, alpha=0.35 + 0.55 * conf,
                   marker=_MARK.get(state, "o"), zorder=3 + conf,
                   edgecolors="#1A1A1A", linewidths=0.5 + 3.2 * conf)
        if r.is_estimated:
            ax.plot(x, y, marker="x", ms=4.5, mew=1.2, color="white", zorder=6)

    ax.set_xticks(range(n_t))
    ax.set_xticklabels(targets, rotation=60, ha="right", fontsize=8)
    ax.set_yticks(range(n_c))
    ax.set_yticklabels(compounds, fontsize=9)
    ax.set_xlim(-0.6, n_t - 0.4)
    ax.set_ylim(-0.6, n_c - 0.4)
    ax.set_xlabel("타겟 (target_id)")
    ax.set_ylabel("화합물")
    ax.set_title(title, fontsize=11, pad=14)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)

    handles = [
        Line2D([], [], marker=_MARK[s], ls="", color=STATE_COLORS[s], markersize=9,
               markeredgecolor="#1A1A1A", markeredgewidth=0.8,
               label=f"{STATE_LABELS_KO[s]} ({s.value})")
        for s in STATE_ORDER
    ]
    handles += [
        Line2D([], [], marker="o", ls="", mfc="#888888", mec="#1A1A1A", ms=11, label="버블 크기 = 최대 pAC50"),
        Line2D([], [], marker="o", ls="", mfc="none", mec="#1A1A1A", ms=13, mew=3.0, label="테두리 = 신뢰도(0→1)"),
        Line2D([], [], marker="o", ls="", mfc="#888888", mec="white", ms=9, label="✕ = 추정값(곡선 미적합)"),
    ]
    ax.legend(handles=handles, loc="upper left", bbox_to_anchor=(1.01, 1.0),
              frameon=False, fontsize=8, labelspacing=0.9)
    fig.tight_layout()
    return _save(fig, out_path)


# --------------------------------------------------------------------------- #
# 2. 상태 전용 매트릭스 (색 대신 문자)
# --------------------------------------------------------------------------- #
def plot_state_matrix(
    classified: pd.DataFrame,
    out_path: str | None = None,
    max_targets: int = 30,
) -> str | None:
    """인类是 문자로, 농도(pAC50)는 숫자로 — 히트맵이 아닌 표 형태.

    각 칸: 상태 문자(A/w/?/-/·) + pAC50 값.
    검색 상태 축을 겹쳐서, 신원 미해결(ID?)이 '미검출(·)' 과 구분되도록 한다.
    W4-2 s13 "No exact ChEMBL ID is not absent" 를 시각적으로 강제한다.
    """
    sym = {EvidenceState.ACTIVE: "A", EvidenceState.WEAK: "w", EvidenceState.INCONCLUSIVE: "?",
           EvidenceState.INACTIVE: "-", EvidenceState.MISSING: "·"}
    df = classified.copy()
    if df.empty:
        return None
    piv_s = df.pivot_table(index="compound_id", columns="target_id",
                           values="evidence_state", aggfunc="first")
    piv_p = df.pivot_table(index="compound_id", columns="target_id",
                           values="optimal_pac50", aggfunc="max")
    piv_c = df.pivot_table(index="compound_id", columns="target_id",
                           values="confidence", aggfunc="first")
    has_rs = "retrieval_status" in df.columns
    piv_r = (df.pivot_table(index="compound_id", columns="target_id",
                            values="retrieval_status", aggfunc="first")
             if has_rs else None)

    # 타겟 선택: 미해결 상태가 있는 열도 함께 보기 위해 신원 미해결 비율 우선
    if piv_r is not None:
        weight = piv_c.sum() + 100 * (piv_r == "IDENTITY_UNRESOLVED").sum()
    else:
        weight = piv_c.sum()
    keep = weight.sort_values(ascending=False).head(max_targets).index
    # 세 피벗의 컬럼 집합이 다를 수 있으므로 교집합만 사용한다.
    keep = [c for c in keep if c in piv_s.columns and c in piv_p.columns and c in piv_c.columns]
    if not keep:
        return None
    piv_s, piv_p, piv_c = piv_s[keep], piv_p[keep], piv_c[keep]
    if piv_r is not None:
        piv_r = piv_r[keep]
    comps = piv_s.index.tolist()
    targets = list(keep)
    n_c, n_t = len(comps), len(targets)

    fig_w = max(10.0, n_t * 0.30 + 3.4)
    fig, ax = plt.subplots(figsize=(fig_w, 0.42 * n_c + 2.6))

    n_idq = 0
    for i, c in enumerate(comps):
        for j, t in enumerate(targets):
            st = piv_s.loc[c, t]
            pac = piv_p.loc[c, t]
            conf = piv_c.loc[c, t]
            rs = piv_r.loc[c, t] if piv_r is not None else None
            bg = STATE_COLORS.get(st, "#FFFFFF")
            if rs == "IDENTITY_UNRESOLVED":
                # 신원 미해결은 활성 상태와 무관하게 주황(코스 ID? 색)로 고정한다.
                bg = "#E69F00"
            ax.add_patch(Rectangle((j, i), 1, 1, facecolor=bg,
                                   alpha=0.18 + 0.55 * float(conf if np.isfinite(conf) else 0),
                                   edgecolor="#DDDDDD", lw=0.5))
            if rs == "IDENTITY_UNRESOLVED":
                txt = "ID?"
                n_idq += 1
            else:
                txt = sym.get(st, "?")
            ax.text(j + 0.5, i + 0.33, txt, ha="center", va="center", fontsize=10,
                    fontweight="bold", color="#1A1A1A")
            if pac is not None and np.isfinite(pac):
                ax.text(j + 0.5, i + 0.72, f"{pac:.1f}", ha="center", va="center", fontsize=6.2,
                        color="#333333")

    ax.set_xlim(0, n_t)
    ax.set_ylim(0, n_c)
    ax.set_xticks(np.arange(n_t) + 0.5)
    ax.set_xticklabels(targets, rotation=90, fontsize=7)
    ax.set_yticks(np.arange(n_c) + 0.5)
    ax.set_yticklabels(comps, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_title(
        "증거 상태 매트릭스  (A=활성, w=약한, ?=판정불가, -=비활성, ·=검색했으나 레코드 없음)\n"
        f"ID? = 신원 미해결 {n_idq}칸  ←  'ChEMBL 부재'가 아니라 '매칭 규칙이 못 찾음'"
        "  ·  아래 숫자 = 최대 pAC50",
        fontsize=10, pad=12)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    fig.tight_layout()
    return _save(fig, out_path)


# --------------------------------------------------------------------------- #
# 3. 네트워크 그래프
# --------------------------------------------------------------------------- #
def plot_network(
    nodes: pd.DataFrame,
    edges: pd.DataFrame,
    out_path: str | None = None,
    max_nodes_per_layer: int = 14,
    title: str = "화합물 → 타겟 → 경로 → AOP 연결 네트워크",
    seed: int = 0,
) -> str | None:
    """4레이어 네트워크.

    엣지 색 : 활성(초록)/억제(빨강)/결합(파랑)/인신경(PKS 점선)
    엣선 굵기 : confidence
    노드 크기 : max pAC50 (타겟) 또는 참여 성분 수
    노드 알파 : 증거 상태 (비활성/미검상은 흐리게)
    """
    if nodes.empty or edges.empty:
        return None

    n = nodes.copy()
    # 레이어별 상위 N개만 (연결성 기준)
    deg = edges.groupby("target").size()
    n["deg"] = n["node_id"].map(deg).fillna(0) + n["node_id"].map(edges.groupby("source").size()).fillna(0)
    keep: list[str] = []
    for layer, g in n.groupby("layer"):
        g = g.sort_values(["deg", "label"], ascending=[False, True]).head(max_nodes_per_layer)
        keep += g["node_id"].tolist()
    n = n[n["node_id"].isin(keep)].copy()
    e = edges[edges["source"].isin(set(n["node_id"])) & edges["target"].isin(set(n["node_id"]))].copy()
    if e.empty:
        return None

    pos = layered_layout(n, seed=seed)
    n_by_layer = n["layer"].value_counts()
    height = max(8.0, 0.34 * int(n_by_layer.get("target", 12)) + 3.0)

    fig, ax = plt.subplots(figsize=(17.0, height))

    # 엣지
    for r in e.itertuples(index=False):
        x1, y1 = pos[r.source]
        x2, y2 = pos[r.target]
        dashed = bool(getattr(r, "is_dashed", False))
        if r.edge_type in ("member_of", "leads_to"):
            # W5-1 s3: 근거 없는 단계는 '빈 간격 점선' + 별도 색으로 그린다.
            # 실선과 같은 색/굵기로 그리면 확정 기작으로 오독된다.
            color = "#2C6E49" if dashed else "#C8C8C8"
            style = (0, (1.5, 2.2)) if dashed else "-"
        else:
            itype = InteractionType(r.edge_type) if r.edge_type in {
                i.value for i in InteractionType} else InteractionType.UNKNOWN
            style = INTERACTION_STYLES.get(itype, "-")
            color = INTERACTION_COLORS.get(itype, "#BBBBBB")
            if dashed:
                style = (0, (1.5, 2.2))
        rad = 0.09 if r.edge_type in ("inhibits", "phosphorylates") else 0.0
        ax.add_patch(FancyArrowPatch(
            (x1, y1), (x2, y2), arrowstyle="-", linestyle=style, color=color,
            lw=(0.4 + 3.0 * float(r.confidence)) * (0.6 if dashed else 1.0),
            alpha=(0.20 + 0.65 * float(r.confidence)) * (0.55 if dashed else 1.0),
            connectionstyle=f"arc3,rad={rad}", zorder=1, shrinkA=6, shrinkB=6,
        ))

    # 레이어 배경 라벨 + 타겟 레이어 2열 중심선
    layer_names = {"compound": "화합물\n(Mixture)", "target": "타겟\n(단백질/유전자)",
                   "pathway": "Pathway", "event": "Key Event", "ao": "Adverse Outcome"}
    for li, (layer, lname) in enumerate(layer_names.items()):
        if (n["layer"] == layer).any():
            ax.text(li, 1.15, lname, ha="center", va="bottom", fontsize=10, fontweight="bold")
    tpos = [pos[i][0] for i in n.loc[n["layer"] == "target", "node_id"]]
    if tpos:
        li_target = float(np.mean(tpos))

    # 노드
    for r in n.itertuples(index=False):
        x, y = pos[r.node_id]
        if r.layer == "compound":
            size, color, alpha = 480, "#444444", 0.92
        elif r.layer == "target":
            pac = r.pac50 if np.isfinite(r.pac50) else 0.0
            size = 130 + 900 * float(np.clip(pac, 0, 9) / 9.0) ** 1.7
            # W5-1 s3: 유전자 노드와 단백질 노드는 같은 심볼이어도 별개다.
            ntype = str(getattr(r, "node_type", "protein"))
            if ntype == "gene":
                color = "#7B68A6"
            else:
                color = STATE_COLORS.get(EvidenceState(r.state), "#999999")
            alpha = 0.95 if r.state in ("Active", "Weak") else 0.30
        elif r.layer == "pathway":
            size, color, alpha = 420, "#FFF3B0", 0.95
        elif r.layer in ("event", "ao"):
            size = 150 + 700 * float(r.confidence)
            color = "#F4A9A0" if r.layer == "ao" else "#CFE8CF"
            alpha = 0.35 + 0.6 * float(r.confidence)
        else:
            size, color, alpha = 200, "#CCCCCC", 0.6
        ax.scatter(x, y, s=size, c=color, alpha=alpha, edgecolors="#333333",
                   linewidths=0.8, zorder=3)
        if r.layer in ("pathway", "event", "ao", "target"):
            txt = str(r.label)
            # 레이어 접두어("KE: ", "AO: ") 제거 후 축약
            for pre in ("KE: ", "AO: ", "MIE: "):
                if txt.startswith(pre):
                    txt = txt[len(pre):]
            if len(txt) > 22:
                txt = txt[:21] + "…"
            if r.layer == "target":
                # 2열로 펼쳐진 레이어에서는 바깥쪽으로 라벨을 밀어 겹침 회피
                side = -1 if (x < li_target) else 1
                ax.annotate(txt, (x, y), textcoords="offset points",
                            xytext=(side * 9, 0), ha="right" if side < 0 else "left",
                            va="center", fontsize=7.6, zorder=5, color="#222222")
            elif r.layer == "compound":
                ax.annotate(txt.replace("CPD-", ""), (x, y), textcoords="offset points",
                            xytext=(-11, 0), ha="right", va="center", fontsize=8.6,
                            zorder=6, fontweight="bold", color="#111111")
            else:
                ax.annotate(txt, (x, y), textcoords="offset points", xytext=(0, -7),
                            ha="center", va="top", fontsize=7.2, zorder=5,
                            color="#B00000" if r.layer == "ao" else "#222222",
                            fontweight="bold" if r.layer == "ao" else "normal")

    ax.set_xlim(-1.05, 4.75)
    ax.set_ylim(-1.28, 1.30)
    ax.axis("off")
    ax.set_title(title, fontsize=12, pad=26)

    handles = [
        Line2D([], [], color=INTERACTION_COLORS[InteractionType.ACTIVATES], lw=2, label="활성화 (kin-akt 등)"),
        Line2D([], [], color=INTERACTION_COLORS[InteractionType.INHIBITS], lw=2, ls="--", label="억제"),
        Line2D([], [], color=INTERACTION_COLORS[InteractionType.PHOSPHORYLATES], lw=2, ls=(0, (1, 1.6)), label="인산화"),
        Line2D([], [], color="#2C6E49", lw=2, ls=(0, (1.5, 2.2)),
               label="근거 없음 (가설 — 점선)"),
        Line2D([], [], color="#C8C8C8", lw=2, label="경로/AOP 소속"),
        Line2D([], [], marker="o", ls="", mfc=STATE_COLORS[EvidenceState.ACTIVE], mec="#333", ms=11, label="타겟 노드 크기 = pAC50"),
        Line2D([], [], marker="o", ls="", mfc="#7B68A6", mec="#333", ms=11,
               label="유전자 노드 (발현 레벨)"),
    ]
    ax.legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, -0.03), ncol=3,
              frameon=False, fontsize=8.5)
    fig.tight_layout()
    return _save(fig, out_path)


# --------------------------------------------------------------------------- #
# 4. 전후(pre/post) paired 변화
# --------------------------------------------------------------------------- #
def plot_pre_post_slope(
    omics: pd.DataFrame,
    change: pd.DataFrame,
    features: list[str] | None = None,
    out_path: str | None = None,
    title: str = "노출 전후 개체별 변화 (paired)",
) -> str | None:
    """개체별 꺾은선 + 그룹 평균.

    변화가 유의한 feature 는 평균에 오차막대를 굵게 표시하고 FDR 을 함께 표기.
    """
    if features is None:
        # 같은 표적이 여러 assay 에서 유의하면 중복 패널이 되므로 de-duplicate
        features = (change.loc[change["is_changed"]]
                    .sort_values("q")["feature_id"].drop_duplicates().head(6).tolist())
    if not features:
        return None

    # feature+subject+assay 로 피벗 (같은 feature 가 다른 assay 에서 측정될 수 있음)
    idx = ["feature_id", "subject_id", "assay"]
    w = omics.pivot_table(index=idx, columns="timepoint", values="value",
                          aggfunc="mean").reset_index()
    w = w[w["feature_id"].isin(features)]
    # pivot 후 timepoint 값은 'pre'/'post' 컬럼이 된다
    if w.empty or not {"pre", "post"} <= set(w.columns):
        return None

    feats = [f for f in features if f in set(w["feature_id"])]
    n = len(feats)
    fig, axes = plt.subplots(1, n, figsize=(3.1 * n, 3.4), sharex=False)
    axes = np.atleast_1d(axes)

    for ax, feat in zip(axes, feats):
        d = w[w["feature_id"] == feat]
        assays = d["assay"].unique()
        assay = "proteomics" if "proteomics" in assays else assays[0]
        d = d[d["assay"] == assay]
        for _, r in d.iterrows():
            ax.plot([0, 1], [r["pre"], r["post"]], color="#9DB7D5", lw=0.9, alpha=0.75, zorder=1)
        pre, post = d["pre"].to_numpy(float), d["post"].to_numpy(float)
        for arr, pos, col in ((pre, 0, "#6B7C93"), (post, 1, "#D1495B")):
            if arr.size == 0:
                continue
            m, s = float(np.mean(arr)), float(np.std(arr, ddof=1)) if arr.size > 1 else 0.0
            ax.scatter(np.full(arr.size, pos) + np.random.default_rng(0).normal(0, 0.045, arr.size),
                       arr, s=18, color=col, alpha=0.85, zorder=3, edgecolors="white", linewidths=0.5)
            if s > 0:
                ax.errorbar(pos, m, yerr=1.96 * s / np.sqrt(arr.size), fmt="_", ms=18,
                            color="black", capsize=5, zorder=4, lw=2)

        # (feature_id, assay) 로 정확히 매칭해야 한다. feature 만으로 찾으면
        # 같은 표적이 다른 assay 에서 측정된 경우 제목을 잘못 붙인다.
        row = change[(change["feature_id"] == feat) & (change["assay"] == assay)]
        if row.empty:
            row = change[change["feature_id"] == feat]
        lfc = float(row["log2fc"].iloc[0]) if len(row) else np.nan
        q = float(row["q"].iloc[0]) if len(row) and np.isfinite(row["q"].iloc[0]) else np.nan
        sig = bool(len(row) and row["is_changed"].iloc[0])
        short = {"phosphoproteomics": "phospho", "proteomics": "protein",
                 "transcriptomics": "RNA"}.get(str(assay), str(assay))
        ax.set_title(f"{feat}  ({short})\nΔlog2={lfc:+.2f}  q={q:.3f}" + ("  ★" if sig else ""),
                     fontsize=9, fontweight="bold" if sig else "normal",
                     color="#B00000" if sig else "#333333")
        ax.set_xticks([0, 1])
        ax.set_xticklabels(["pre", "post"], fontsize=9)
        ax.grid(axis="y", ls=":", lw=0.6, alpha=0.5)
        ax.set_axisbelow(True)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.set_ylabel("발현량 (log2)" if n <= 3 else "", fontsize=8)

    fig.suptitle(title, fontsize=11, y=1.04)
    fig.tight_layout()
    return _save(fig, out_path)


# --------------------------------------------------------------------------- #
# 5. 혼합물 시너지
# --------------------------------------------------------------------------- #
def plot_synergy(
    synergy: pd.DataFrame,
    out_path: str | None = None,
    title: str = "혼합물 시너지: 관측 신호 vs 단독 노출 가산 기준선",
) -> str | None:
    """왼쪽: 관측 log2FC vs 단독 노출 log2FC 합 (1:1선)
    오른쪽: 성분쌍 x 표적별 시너지 지수(excess log2FC)

    주의: 좌측 기준선은 '단독 노출 두 성분의 합'이다. 타겟 억제율 모델
    (Bliss/Loewe/HSA)과는 단위·축이 달라 같은 그래프에 섞지 않는다.
    """
    if synergy is None or synergy.empty:
        return None

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14.0, 5.6),
                                   gridspec_kw={"width_ratios": [1, 1.15]})
    fig.subplots_adjust(wspace=0.42)

    loc_col = "target_id" if "target_id" in synergy.columns else "feature_id"
    ok = synergy[np.isfinite(synergy["observed_log2fc"]) & np.isfinite(synergy["additive_log2fc"])]
    VC = {"시너지": "#0072B2", "길항": "#D55E00", "가산": "#999999"}

    if not ok.empty:
        lo = min(ok["observed_log2fc"].min(), ok["additive_log2fc"].min()) - 0.35
        hi = max(ok["observed_log2fc"].max(), ok["additive_log2fc"].max()) + 0.35
        lim = [lo, hi]

        ax1.plot(lim, lim, ls="--", lw=1.2, color="#888888", zorder=1)
        # 1:1 선 아래 = 관측이 더 억제 = 시너지
        ax1.fill_between(lim, lim, [lo] * 2, color="#0072B2", alpha=0.07, zorder=0)
        ax1.fill_between(lim, [hi] * 2, lim, color="#D55E00", alpha=0.08, zorder=0)
        ax1.text(lim[0] + 0.08, lo + 0.10, "시너지 (supra-additive)", fontsize=8.5,
                 color="#0072B2", fontweight="bold")
        ax1.text(lim[0] + 0.08, hi - 0.10, "길항 (sub-additive)", fontsize=8.5,
                 color="#D55E00", fontweight="bold", va="top")

        ax1.scatter(ok["additive_log2fc"], ok["observed_log2fc"],
                    s=[95 if v == "가산" else 165 for v in ok["verdict"]],
                    c=[VC.get(v, "#999999") for v in ok["verdict"]],
                    edgecolors="#333", linewidths=0.7, zorder=3)
        # 라벨은 |excess| 가 가장 큰 일부에만 (전부 붙이면 밀집 구간에서 겹쳐 읽히지 않음)
        notable = ok[ok["verdict"] != "가산"].reindex(
            ok[ok["verdict"] != "가산"]["excess_log2fc"].abs().sort_values(ascending=False).index
        ).head(4)
        for r in notable.itertuples(index=False):
            ax1.annotate(f"{r.compound_a.split('-')[-1]}+{r.compound_b.split('-')[-1]}·{getattr(r, loc_col)}",
                         (r.additive_log2fc, r.observed_log2fc),
                         textcoords="offset points", xytext=(7, 5), fontsize=7.2,
                         color="#111111", zorder=4)

        ax1.set_xlabel("가산 기준선: 단독 노출 log2FC 합", fontsize=9)
        ax1.set_ylabel("관측 혼합 노출 log2FC", fontsize=9)
        ax1.set_title(f"관측 vs 예측  (n={len(ok)} 쌍-표적)", fontsize=10, fontweight="bold")
        ax1.set_xlim(*lim)
        ax1.set_ylim(*lim)
        ax1.set_aspect("equal", adjustable="box")
        ax1.grid(ls=":", lw=0.6, alpha=0.6)
        for s in ("top", "right"):
            ax1.spines[s].set_visible(False)
        ax1.legend(handles=[Line2D([], [], marker="o", ls="", color=c, markersize=8,
                                   label=f"{k} ({int((ok['verdict'] == k).sum())})")
                            for k, c in VC.items() if (ok["verdict"] == k).any()],
                   loc="lower right", frameon=False, fontsize=8)

    e = synergy[np.isfinite(synergy["excess_log2fc"])].copy()
    if not e.empty:
        e = e.sort_values("excess_log2fc")
        top = pd.concat([e.head(12), e.tail(4)])
        top = top.drop_duplicates([loc_col, "compound_a", "compound_b"])
        labels = [f"{r.compound_a.split('-')[-1]}+{r.compound_b.split('-')[-1]}·{getattr(r, loc_col)}"
                  for r in top.itertuples(index=False)]
        ypos = np.arange(len(top))
        ax2.barh(ypos, top["excess_log2fc"],
                 color=[VC.get(v, "#999999") for v in top["verdict"]],
                 edgecolor="#333", lw=0.6)
        ax2.set_yticks(ypos)
        ax2.set_yticklabels(labels, fontsize=7.6)
        ax2.axvline(0, color="#333", lw=1.2)
        ax2.axvline(-0.30, color="#0072B2", ls=":", lw=1.0)
        ax2.axvline(0.30, color="#D55E00", ls=":", lw=1.0)
        ax2.set_xlabel("excess log2FC  (관측 − 가산 기준선)", fontsize=9)
        ax2.set_title(f"성분쌍 × 표적별 시너지 지수  (extremes of {len(e)})",
                      fontsize=10, fontweight="bold")
        ax2.grid(axis="x", ls=":", lw=0.6, alpha=0.6)
        ax2.set_axisbelow(True)
        for s in ("top", "right"):
            ax2.spines[s].set_visible(False)

    fig.suptitle(title, fontsize=12)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    return _save(fig, out_path)


# --------------------------------------------------------------------------- #
# 6. AOP 연쇄 도식
# --------------------------------------------------------------------------- #
def plot_aop_chain(
    aop_elements: pd.DataFrame,
    trace: pd.DataFrame | None = None,
    aop_id: str | None = None,
    out_path: str | None = None,
    topology: str = "parallel",
    title: str = "신경독성 AOP 연쇄",
) -> str | None:
    """AOP 도식. 네트워크와 동일한 ``topology`` 로 그린다.

    - ``parallel`` (기본): MIE -> 각 KE -> AO. KE 는 병렬이며 AO 로 수렴.
    - ``chain``: KE 를 순차 인과로 연결.

    trace 가 주어지면 각 단계 옆에 "어떤 화합물이 이 단계를 통과시키는가"를 표시.
    """
    if aop_elements is None or aop_elements.empty:
        return None
    if aop_id is None:
        aop_id = aop_elements["aop_id"].iloc[0]
    g = aop_elements[aop_elements["aop_id"] == aop_id]
    if g.empty:
        return None
    order = {"MIE": 0, "KE": 1, "AO": 2}
    g = g.assign(_o=g["step_type"].map(order).fillna(1)).sort_values("_o").reset_index(drop=True)

    # 화합물 통과 정보: 경로가 통과한 Key Event 별로 화합물을 모은다
    reach: dict[str, set] = {}
    if trace is not None and len(trace):
        t = trace[trace["aop_id"] == aop_id] if "aop_id" in trace.columns else trace
        for _, r in t.iterrows():
            comp = str(r["compound_id"])
            kes = [k.strip() for k in str(r.get("key_events", "")).split(",") if k.strip()]
            for k in (kes or [str(r.get("end_node", "")).split("::")[-1]]):
                reach.setdefault(k, set()).add(comp)
    reach = {k: sorted(v) for k, v in reach.items()}

    cmap = {"MIE": "#FFD966", "KE": "#CFE8CF", "AO": "#F4A9A0"}
    conf_of = lambda s: {"QAR": 0.9, "Wehi-KE": 0.8, "NR-KE": 0.6, "Expert": 0.4}.get(str(s), 0.5)

    def draw_box(ax, r, x, y, w=3.3, h=0.78):
        conf = conf_of(r["assays_evidence"])
        ax.add_patch(Rectangle((x, y - h / 2), w, h,
                               facecolor=cmap.get(r["step_type"], "#EEEEEE"),
                               alpha=0.35 + 0.6 * conf, edgecolor="#333", lw=1.0, zorder=2))
        label = str(r["step_label"])
        for pre in ("KE: ", "AO: ", "MIE: "):
            if label.startswith(pre):
                label = label[len(pre):]
        # 한글은 공백 기준 줄바꿈이 없으므로 글자 수로 자른다
        if len(label) > 26:
            cut = label.rfind(" ", 0, 26)
            if cut < 10:
                cut = 26
            label = label[:cut] + "\n" + label[cut:].lstrip()
            if len(label.splitlines()[-1]) > 26:
                lines = label.splitlines()
                lines[-1] = lines[-1][:25] + "…"
                label = "\n".join(lines)
        ax.text(x + w / 2, y + 0.16, label, ha="center", va="center", fontsize=7.6,
                zorder=3, linespacing=1.35,
                fontweight="bold" if r["step_type"] == "AO" else "normal")
        meta = f"{r['assays_evidence']} · 신뢰도 {conf:.1f}"
        if pd.notna(r.get("target_id")) and str(r["target_id"]) not in ("", "nan"):
            meta += f" · {r['target_id']}"
        ax.text(x + w / 2, y - 0.18, meta, ha="center", va="center", fontsize=6.3,
                color="#0B5394", zorder=3)
        comps = reach.get(str(r["step_label"]), [])
        if comps:
            ax.text(x + w / 2, y - h / 2 - 0.10, "통과: " + ", ".join(c.replace("CPD-", "") for c in comps),
                    ha="center", va="top", fontsize=6.2, color="#B00000", zorder=3)
        return (x, y, w, h)

    if topology == "chain":
        n = len(g)
        fig, ax = plt.subplots(figsize=(max(8.0, 2.7 * n), 3.2))
        boxes = [draw_box(ax, r, i * 2.4, 0.0) for i, r in g.iterrows()]
        for (x1, y1, w1, _), (x2, _, _, _) in zip(boxes, boxes[1:]):
            ax.annotate("", xy=(x2 - 0.05, y1), xytext=(x1 + w1 + 0.05, y1),
                        arrowprops=dict(arrowstyle="-|>", color="#555", lw=1.6))
        ax.set_xlim(-0.3, (n - 1) * 2.4 + 2.3)
        ax.set_ylim(-1.0, 0.62)
    else:
        mies = g[g["step_type"] == "MIE"]
        kes = g[g["step_type"] == "KE"]
        aos = g[g["step_type"] == "AO"]
        n_ke = max(len(kes), 1)
        fig, ax = plt.subplots(figsize=(12.4, max(3.4, 1.05 * n_ke + 2.2)))
        col_x = {"MIE": 0.0, "KE": 4.6, "AO": 10.2}
        ys = np.linspace(0, -(n_ke - 1) * 1.05, n_ke) if n_ke > 1 else np.array([0.0])

        m_box = draw_box(ax, mies.iloc[0], col_x["MIE"], 0.0) if len(mies) else None
        k_boxes = [draw_box(ax, r, col_x["KE"], y) for (_, r), y in zip(kes.iterrows(), ys)]
        a_box = draw_box(ax, aos.iloc[0], col_x["AO"], ys.mean() if n_ke else 0.0) if len(aos) else None

        for kb in k_boxes:
            ky = kb[1]
            if m_box:
                ax.annotate("", xy=(kb[0] - 0.05, ky), xytext=(m_box[0] + m_box[2] + 0.05, 0.0),
                            arrowprops=dict(arrowstyle="-|>", color="#777", lw=1.3,
                                            connectionstyle="arc3,rad=0.12"))
            if a_box:
                ax.annotate("", xy=(a_box[0] - 0.05, a_box[1]), xytext=(kb[0] + kb[2] + 0.05, ky),
                            arrowprops=dict(arrowstyle="-|>", color="#777", lw=1.3,
                                            connectionstyle="arc3,rad=0.12"))
        for layer, x in col_x.items():
            ax.text(x + 1.65, ys.max() + 0.75,
                    {"MIE": "MIE (직접 작용점)", "KE": "Key Event (병렬)",
                     "AO": "Adverse Outcome (신경독성)"}[layer],
                    ha="center", fontsize=9.5, fontweight="bold")
        ax.set_xlim(-0.5, 14.2)
        ax.set_ylim(ys.min() - 0.85, ys.max() + 1.05)

    ax.axis("off")
    name = g["step_label"].iloc[0] if len(g) else ""
    ax.set_title(f"{title}  [{topology}]\nAOP: {aop_id} — {name}", fontsize=10.5, pad=12)
    fig.tight_layout()
    return _save(fig, out_path)


# --------------------------------------------------------------------------- #
# 7. 커버리지 요약
# --------------------------------------------------------------------------- #
def plot_coverage(
    coverage: pd.DataFrame,
    classified: pd.DataFrame | None = None,
    out_path: str | None = None,
) -> str | None:
    """스택형 막대로 화합물별 상태 분포 + 신뢰도 산점 오버레이.

    "데이터가 없는 화합물"과 "데이터는 있으나 판정 불가한 화합물"을 분리해 보인다.
    """
    if coverage.empty:
        return None
    c = coverage.sort_values("coverage").reset_index(drop=True)
    y = np.arange(len(c))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.0, max(3.2, 0.62 * len(c) + 2.2)),
                                   gridspec_kw={"width_ratios": [1.5, 1]})
    cols = [("n_active", "활성"), ("n_weak", "약한 활성"), ("n_inconclusive", "판정불가"),
            ("n_inactive", "비활성"), ("n_missing", "미검출(결측)")]
    colors = ["#0072B2", "#E69F00", "#CC79A7", "#999999", "#F0E442"]
    left = np.zeros(len(c))
    for (key, label), col in zip(cols, colors):
        vals = c[key].to_numpy(float)
        ax1.barh(y, vals, left=left, color=col, edgecolor="white", lw=0.7, label=label)
        left += vals
    ax1.set_yticks(y)
    ax1.set_yticklabels(c["compound_id"], fontsize=8.5)
    ax1.set_xlabel("화합물-타겟 쌍 수")
    ax1.set_title("증거 상태 분포", fontsize=10, fontweight="bold")
    ax1.legend(fontsize=7.5, frameon=False, ncol=2, loc="lower right")
    ax1.grid(axis="x", ls=":", lw=0.6, alpha=0.6)
    for s in ("top", "right"):
        ax1.spines[s].set_visible(False)

    sizes = 40 + 600 * c["median_pac50"].fillna(0).clip(0, 9) / 9.0
    sc = ax2.scatter(c["coverage"], c["mean_confidence"], s=sizes, c=c["n_active"],
                     cmap="viridis", edgecolors="#333", linewidths=0.8, zorder=3)
    # 같은 위치에 겹치는 라벨을 피하기 위해 인덱스별로 오프셋을 번갈아 준다
    for i, r in enumerate(c.itertuples(index=False)):
        dy = 11 if i % 2 == 0 else -17
        ax2.annotate(r.compound_id, (r.coverage, r.mean_confidence),
                     textcoords="offset points", xytext=(0, dy), ha="center", fontsize=7,
                     arrowprops=dict(arrowstyle="-", lw=0.5, color="#999")
                     if dy < 0 else None)
    ax2.axvline(0.5, ls=":", color="#888")
    ax2.text(0.5, ax2.get_ylim()[1], " 커버리지 50%", fontsize=7, color="#666", va="top")
    ax2.set_xlabel("데이터 커버리지 (미검출 아님)")
    ax2.set_ylabel("평균 신뢰도")
    ax2.set_title("커버리지 vs 신뢰도 (크기 = 중앙 pAC50, 색 = 활성 수)", fontsize=9.5, fontweight="bold")
    ax2.grid(ls=":", lw=0.6, alpha=0.6)
    ax2.set_ylim(-0.06, 1.06)
    for s in ("top", "right"):
        ax2.spines[s].set_visible(False)
    cb = fig.colorbar(sc, ax=ax2, pad=0.02)
    cb.set_label("활성 타겟 수", fontsize=8)
    cb.ax.tick_params(labelsize=7)

    fig.tight_layout()
    return _save(fig, out_path)


# --------------------------------------------------------------------------- #
# 9. 코스 감사 대시보드
# --------------------------------------------------------------------------- #
def plot_compliance_dashboard(
    audit: pd.DataFrame,
    out_path: str | None = None,
    title: str = "코스 증언 규칙 감사 (W4-2 / W5-1)",
) -> str | None:
    """규칙별 PASS/FAIL 을 심각도 순으로 나열한 감사 대시보드.

    W4-2 s23 의 검토 루프(질문 → 커버리지 → 역할 → 신원 → 근거)를 축으로 삼는다.
    """
    if audit is None or audit.empty:
        return None
    a = audit.copy()
    n = len(a)
    height = max(5.0, 0.44 * n + 2.6)
    fig, (ax, axr) = plt.subplots(
        1, 2, figsize=(15.0, height), gridspec_kw={"width_ratios": [2.3, 1]})
    fig.subplots_adjust(wspace=0.06)

    SC = {"PASS": "#0072B2", "FAIL": "#D55E00", "NA": "#BBBBBB"}
    y = np.arange(n)[::-1]
    for yi, r in zip(y, a.itertuples(index=False)):
        c = SC.get(r.status, "#BBBBBB")
        ax.add_patch(Rectangle((0, yi - 0.42), 1.0, 0.84, facecolor=c, alpha=0.16,
                               edgecolor="none"))
        ax.text(0.012, yi, r.rule_id, va="center", ha="left", fontsize=8.2,
                fontweight="bold", family="monospace")
        ax.text(0.30, yi, r.requirement, va="center", ha="left", fontsize=7.8)
        ax.text(1.012, yi, r.status, va="center", ha="left", fontsize=8.2,
                fontweight="bold", color=c)
        if r.severity == "critical" and r.status == "FAIL":
            ax.add_patch(Rectangle((-0.012, yi - 0.42), 0.012, 0.84,
                                   facecolor="#D55E00", edgecolor="none"))

    ax.set_xlim(-0.02, 1.16)
    ax.set_ylim(-0.7, n - 0.3)
    ax.axis("off")
    ax.set_title("규칙별 판정  (빨은 = critical 위반)", fontsize=11, loc="left", pad=12)

    # 우측: 심각도 x 상태 매트릭스
    sev = ["critical", "major", "minor"]
    states = ["FAIL", "NA", "PASS"]
    grid = np.zeros((len(sev), len(states)))
    for s in states:
        for i, sv in enumerate(sev):
            grid[i, states.index(s)] = int(
                ((a["status"] == s) & (a["severity"] == sv)).sum())
    im = axr.imshow(grid, cmap="Blues", vmin=0, aspect="auto")
    for i in range(len(sev)):
        for j in range(len(states)):
            v = grid[i, j]
            axr.text(j, i, str(v), ha="center", va="center", fontsize=13,
                     fontweight="bold", color="white" if v > grid.max() * 0.6 else "#222")
    axr.set_xticks(range(len(states)))
    axr.set_xticklabels(states, fontsize=9.5)
    axr.set_yticks(range(len(sev)))
    axr.set_yticklabels(sev, fontsize=9.5)
    axr.set_title("심각도 × 판정", fontsize=10, fontweight="bold")
    nfail = int((a["status"] == "FAIL").sum())
    ncrit = int(((a["status"] == "FAIL") & (a["severity"] == "critical")).sum())
    axr.text(0.5, -0.62, f"위반 {nfail}건 (critical {ncrit}건)",
             transform=axr.transAxes, ha="center", fontsize=10.5,
             fontweight="bold", color="#D55E00" if ncrit else "#2C5F2D")
    for s in axr.spines.values():
        s.set_visible(False)
    axr.tick_params(length=0)

    fig.suptitle(title, fontsize=13, y=0.985)
    fig.tight_layout(rect=(0, 0, 1, 0.955))
    return _save(fig, out_path)


def plot_status_taxonomy(
    classified: pd.DataFrame,
    out_path: str | None = None,
    title: str = "검색 상태 어휘: '없음' 과 '미해결' 은 다르다",
) -> str | None:
    """W4-2 부록 각주(0 / ID? / WAIT / * / R / P) 와 EvidenceState 의 대응.

    코스가 요구하는 2축(검색 상태 × 활성 상태)을 한 화면에 겹쳐 보여준다.
    """
    from .audit import RETRIEVAL_STATUS

    df = classified.copy()
    if df.empty or "retrieval_status" not in df.columns:
        return None

    piv = (df.pivot_table(index="compound_id", columns="retrieval_status",
                          values="confidence", aggfunc="count", fill_value=0)
           .sort_index())
    if piv.empty:
        return None

    order = ["NO_RECORD", "IDENTITY_UNRESOLVED", "PENDING", "NO_NUMERIC",
             "DESCRIBED_ONLY", "PROXY", "HAS_RECORD"]
    cols = [c for c in order if c in piv.columns] + \
           [c for c in piv.columns if c not in order]
    piv = piv[cols]

    cmap = {"NO_RECORD": "#999999", "IDENTITY_UNRESOLVED": "#E69F00",
            "PENDING": "#CC79A7", "NO_NUMERIC": "#56B4E9",
            "DESCRIBED_ONLY": "#8F8F8F", "PROXY": "#F0E442", "HAS_RECORD": "#0072B2"}

    fig, ax = plt.subplots(figsize=(max(8.0, 1.5 * len(cols) + 3.0),
                                    max(3.0, 0.62 * len(piv) + 2.6)))
    y = np.arange(len(piv))[::-1]
    for yi, (cid, row) in zip(y, piv.iterrows()):
        left = 0
        for c in piv.columns:
            v = int(row[c])
            if v == 0:
                continue
            ax.barh(yi, v, left=left, color=cmap.get(c, "#CCCCCC"),
                    edgecolor="white", lw=1.0, height=0.66)
            if v >= 1:
                ax.text(left + v / 2, yi, str(v), ha="center", va="center",
                        fontsize=8.5, color="white", fontweight="bold")
            left += v
    ax.set_yticks(y)
    ax.set_yticklabels(list(piv.index), fontsize=8.5)
    ax.set_xlabel("화합물-타겟 쌍 수", fontsize=9)
    ax.set_xlim(0, max(piv.sum(axis=1).max(), 1) * 1.02)
    ax.set_title(title, fontsize=11, pad=12)

    handles = [Line2D([], [], marker="s", ls="", markersize=10,
                      color=cmap.get(c, "#CCCCCC"),
                      label=(f"{RETRIEVAL_STATUS[c][0]}  {RETRIEVAL_STATUS[c][1]}"
                             if c in RETRIEVAL_STATUS
                             else f"레코드 확보 ({c})"))
               for c in cols]
    ax.legend(handles=handles, fontsize=7.6, frameon=False,
              loc="center left", bbox_to_anchor=(1.01, 0.5))
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)
    fig.tight_layout()
    return _save(fig, out_path)


def plot_audit_before_after(
    before: pd.DataFrame,
    after: pd.DataFrame,
    out_path: str | None = None,
    title: str = "코드 리비전: 코스 증언 규칙 감사 전후",
) -> str | None:
    """W4-2 "A real revision story" 형식의 전후 비교.

    각 규칙을 한 줄로 두고, 이전 판정 → 현재 판정 화살표로 보여준다.
    코스가 가장 강조하는 '추적 가능한 개선'을 시각적으로 남기는 것이 목적.
    """
    if before is None or after is None or before.empty or after.empty:
        return None
    b = before.set_index("rule_id")
    a = after.set_index("rule_id")
    # status 는 문자열이어야 한다. pandas 는 'NA' 를 결측으로 읽으므로
    # fillna 로 먼저 처리한 뒤 문자열 변환한다.
    for frame in (b, a):
        for c in ("status", "severity"):
            if c in frame.columns:
                frame[c] = (frame[c].fillna("NA").astype(str).str.strip()
                            .replace({"nan": "NA", "None": "NA", "": "NA"}))
    rules = [r for r in a.index if r in b.index]
    n = len(rules)
    if n == 0:
        return None

    fig, ax = plt.subplots(figsize=(13.6, max(5.6, 0.44 * n + 2.4)))
    SC = {"PASS": "#0072B2", "FAIL": "#D55E00", "NA": "#BBBBBB"}
    y = np.arange(n)[::-1]

    for yi, rid in zip(y, rules):
        sb, sa = b.loc[rid, "status"], a.loc[rid, "status"]
        sev = a.loc[rid, "severity"]
        # 이전 → 현재 연결선
        if sb != sa:
            ax.plot([0.30, 0.70], [yi, yi], color="#BBBBBB", lw=1.8, zorder=1,
                    solid_capstyle="butt")
            ax.annotate("", xy=(0.705, yi), xytext=(0.68, yi),
                        arrowprops=dict(arrowstyle="-|>", color="#888", lw=1.6), zorder=2)
        else:
            ax.plot([0.30, 0.70], [yi, yi], color="#EEEEEE", lw=1.0, zorder=1)
        # 상태 점: 데이터 좌표 Circle 은 축 스케일이 다르면 타원이 되므로
        # 마커(scatter)로 그려 종횡비를 보장한다.
        ax.scatter([0.22], [yi], s=300, c=SC.get(sb, "#BBB"), zorder=3,
                   edgecolors="none")
        ax.text(0.22, yi, sb[0], ha="center", va="center", fontsize=9.5,
                color="white", fontweight="bold", zorder=4)
        ax.scatter([0.78], [yi], s=430, c=SC.get(sa, "#BBB"), zorder=3,
                   edgecolors="#1A1A1A" if sa == "FAIL" else "none",
                   linewidths=1.3)
        ax.text(0.78, yi, sa[0], ha="center", va="center", fontsize=10.5,
                color="white", fontweight="bold", zorder=4)

        ax.text(0.045, yi, rid, va="center", ha="left", fontsize=8.0,
                family="monospace", fontweight="bold",
                color="#B00000" if (sev == "critical" and sa == "FAIL") else "#222")
        label = str(a.loc[rid, "requirement"])
        if len(label) > 46:
            label = label[:45] + "…"
        ax.text(0.90, yi, label, va="center", ha="left", fontsize=7.4, color="#333")

    ax.text(0.22, n - 0.35, "이전", ha="center", fontsize=10, fontweight="bold")
    ax.text(0.78, n - 0.35, "현재", ha="center", fontsize=10, fontweight="bold")
    nb = int((before["status"] == "FAIL").sum())
    na = int((after["status"] == "FAIL").sum())
    ax.text(0.22, -0.95, f"FAIL {nb}건", ha="center", fontsize=10,
            fontweight="bold", color="#D55E00")
    ax.text(0.78, -0.95, f"FAIL {na}건", ha="center", fontsize=10,
            fontweight="bold", color="#D55E00" if na else "#2C5F2D")

    ax.set_xlim(0.0, 1.02)
    ax.set_ylim(-1.5, n + 0.1)
    ax.axis("off")
    ax.set_title(title, fontsize=12.5, pad=16)
    ax.text(0.0, -1.35,
            "P=통과  F=위반  N=해당없음 · 빨간 규칙명은 아직 남은 critical 위반",
            fontsize=7.6, color="#666", transform=ax.transData)
    fig.tight_layout()
    return _save(fig, out_path)


# --------------------------------------------------------------------------- #
# 8. 시너지 레이더 (성분 프로필 비교)
# --------------------------------------------------------------------------- #
def plot_synergy_radar(
    classified: pd.DataFrame,
    out_path: str | None = None,
    pathways: pd.DataFrame | None = None,
    title: str = "성분별 활성 프로필 레이더 (시너지 관점)",
) -> str | None:
    """각 성분이 덮는 pathway 축별 최대 pAC50. 겹쳐 그리면 공통 표적 축이 드러난다.

    두 성분이 같은 축에서 모두 활성 -> 그 축이 시너지 후보 영역.
    축 라벨은 pathway ID 가 아니라 사람이 읽을 수 있는 이름으로 표기한다.
    """
    df = classified.copy()
    if df.empty or "pathway_id" not in df.columns:
        return None
    df = df[df["evidence_state"].isin([EvidenceState.ACTIVE.value, EvidenceState.WEAK.value])]
    if df.empty:
        return None

    name_map: dict[str, str] = {}
    if pathways is not None and len(pathways):
        name_map = dict(zip(pathways["pathway_id"], pathways["pathway_name"]))

    piv = (df.pivot_table(index="compound_id", columns="pathway_id",
                          values="optimal_pac50", aggfunc="max")
             .fillna(0.0).sort_index())
    if piv.empty:
        return None
    piv = piv.loc[:, piv.max(axis=0) > 0]
    labels = []
    for c in piv.columns:
        nm = str(name_map.get(c, c)).replace(" signaling pathway", "").replace(" pathway", "")
        labels.append(nm[:20])
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]

    fig = plt.figure(figsize=(7.6, 7.0))
    ax = fig.add_subplot(111, polar=True)
    cmap = plt.get_cmap("tab10")
    for i, (cid, row) in enumerate(piv.iterrows()):
        v = row.to_numpy(float).tolist()
        v = [x if x > 0 else 0.35 for x in v]  # 0 구간도 표시
        v += v[:1]
        ax.plot(angles, v, lw=1.8, label=cid, color=cmap(i % 10))
        ax.fill(angles, v, alpha=0.10, color=cmap(i % 10))

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_yticklabels([])
    ax.set_ylim(0, 9.2)
    ax.set_title(title, fontsize=11, pad=22)
    ax.legend(loc="upper right", bbox_to_anchor=(1.22, 1.12), fontsize=8, frameon=False)
    fig.tight_layout()
    return _save(fig, out_path)
