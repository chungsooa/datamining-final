"""활성값 최적화 — 화합물 x 타겟별 "최적값" 도출.

왜 단순 max(AC50)이 아니라 Hill 적합인가
--------------------------------------
ChEMBL에는 한 화합물-타겟 쌍에 여러 assay(반복/배치/실험실)가 있고 값이
10배 이상 흔들린다. 단순 max()는 잡음 아웃라인 하나에 지배되며 재현성을
무시한다. 따라서:

1. 농도-반응 곡선(Hill 4-파라미터)을 우선 적합 → K(=IC50/EC50)와 hill 계수,
   곡선 품질 R2 를 함께 얻는다.
2. 곡선이 없는 데이터(IC50 단일값, % inhibition 단일값)는 assay 품질
   가중 평균으로 축약하고 "추정치" 플래그를 단다.
3. 최종 최적값 = pAC50_hat 과 그 신뢰도(assay 수, 방향 일관성, R2).
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

import numpy as np
import pandas as pd

from .config import THRESHOLDS, Thresholds

# --------------------------------------------------------------------------- #
# pAC50 변환
# --------------------------------------------------------------------------- #
def to_pac50(ac50_nm: np.ndarray | float) -> np.ndarray | float:
    """nM 단위 AC50/IC50 -> pAC50.

    pAC50 = -log10(AC50[M]) = -log10(AC50_nM * 1e-9) = 9 - log10(AC50_nM)
    """
    return 9.0 - np.log10(np.asarray(ac50_nm, dtype=float))


def from_pac50(pac50: np.ndarray | float) -> np.ndarray | float:
    """pAC50 -> nM."""
    return np.power(10.0, 9.0 - np.asarray(pac50, dtype=float))


# --------------------------------------------------------------------------- #
# Hill 4-파라미터 적합
# --------------------------------------------------------------------------- #
def _sigmoid_logistic(x: np.ndarray, bottom: float, top: float, k: float, h: float) -> np.ndarray:
    """f(c) = bottom + (top - bottom) / (1 + (K/c)^h)   [c는 양수]"""
    c = np.clip(np.asarray(x, dtype=float), 1e-6, None)
    return bottom + (top - bottom) / (1.0 + np.power(k / c, h))


def fit_hill(conc_nm: np.ndarray, response: np.ndarray) -> dict | None:
    """농도-반응 곡선 적합. 실패 시 None.

    반환: k_nm(=IC50), hill, top, bottom, r2, n_points, converged
    """
    conc = np.asarray(conc_nm, dtype=float)
    resp = np.asarray(response, dtype=float)
    ok = np.isfinite(conc) & np.isfinite(resp) & (conc > 0)
    conc, resp = conc[ok], resp[ok]

    # 최소 데이터점: 곡선 판정 불가하므로 실패 처리 (이 경우 추정치 경로로 감)
    if conc.size < 4 or np.unique(conc).size < 4:
        return None

    order = np.argsort(conc)
    conc, resp = conc[order], resp[order]
    top0, bottom0 = float(np.nanmax(resp)), float(np.nanmin(resp))
    if not np.isfinite(top0) or not np.isfinite(bottom0) or top0 - bottom0 <= 1e-9:
        return None
    k0 = float(np.median(conc))

    def sse(params: np.ndarray) -> float:
        pred = _sigmoid_logistic(conc, *params)
        return float(np.nansum((resp - pred) ** 2))

    # (1) 로버스트 그리드 서치: K x hill
    ks = np.logspace(np.log10(max(k0 / 30, 1e-3)), np.log10(k0 * 30), 60)
    hs = np.array([0.4, 0.6, 0.8, 1.0, 1.4, 1.8, 2.5])
    best, best_cost = None, np.inf
    for k in ks:
        for h in hs:
            cost = sse([bottom0, top0, k, h])
            if cost < best_cost:
                best_cost, best = cost, (bottom0, top0, k, h)

    # (2) 가우스- 뉴턴 가벼운 정제 (Nelder-Mead 대신 수치 미분)
    try:
        from scipy.optimize import minimize

        res = minimize(
            sse,
            np.asarray(best, dtype=float),
            method="Nelder-Mead",
            options={"maxiter": 2000, "xatol": 1e-6, "fatol": 1e-12},
        )
        bottom, top, k, h = (float(v) for v in res.x)
        k = float(np.clip(k, 1e-4, 1e12))
        h = float(np.clip(h, 0.1, 10.0))
    except Exception:  # scipy 미설치/실패 → 그리드 결과 사용
        bottom, top, k, h = best  # type: ignore[misc]

    pred = _sigmoid_logistic(conc, bottom, top, k, h)
    ss_res = float(np.nansum((resp - pred) ** 2))
    ss_tot = float(np.nansum((resp - resp.mean()) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 1e-12 else 0.0

    return {
        "ac50_nm": k,
        "hill": h,
        "top": top,
        "bottom": bottom,
        "r2": float(np.clip(r2, 0.0, 1.0)),
        "n_points": int(conc.size),
        "converged": bool(ss_res < np.inf),
    }


# --------------------------------------------------------------------------- #
# 데이터 정리
# --------------------------------------------------------------------------- #
_NUMERIC_TYPES = {"IC50", "EC50", "Ki", "Kd", "AC50", "Potency"}
_TO_NM = {"nM": 1.0, "uM": 1e3, "µM": 1e3, "uM/L": 1e3, "M": 1e9}


def normalize_bioactivity(bio: pd.DataFrame) -> pd.DataFrame:
    """단위/relation/품질 필터 정규화.

    - 단위를 nM으로 통일
    - ``standard_relation`` '>'(우세 약물) → 상한값으로 기록
    - 품질 하한 미만 제거 (기재하에 개별 적용)
    """
    df = bio.copy()

    numeric = df["standard_type"].isin(_NUMERIC_TYPES)
    scale = df["standard_units"].map(_TO_NM).fillna(1.0)
    df["value_nm"] = np.where(numeric, pd.to_numeric(df["standard_value"], errors="coerce") * scale, np.nan)

    # % Inhibition -> 0~1 반응값으로 변환 (곡선 적합 전용)
    pct = df["standard_type"].eq("% Inhibition")
    df["response_pct"] = np.where(pct, pd.to_numeric(df["standard_value"], errors="coerce"), np.nan)

    # '>' 관계는 값이 하한이라는 뜻 → 신뢰도 하향 플래그
    df["is_ceiling"] = df["standard_relation"].fillna("=").ne("=")

    # activity_comment 기반 명시적 비활성 기록 보존
    df["comment_active"] = df["activity_comment"].fillna("").str.lower().eq("active")
    df["comment_not_active"] = df["activity_comment"].fillna("").str.lower().eq("not active")

    df = df[df["relationship_score"].fillna(0) >= THRESHOLDS.min_relationship_score].copy()
    return df.reset_index(drop=True)


# --------------------------------------------------------------------------- #
# 화합물 x 타겟별 최적값 집계
# --------------------------------------------------------------------------- #
@dataclass
class TargetActivity:
    """한 (compound, target) 쌍의 요약 레코드."""

    compound_id: str
    target_id: str
    gene_symbol: str
    optimal_pac50: float | None       # 핵심 최적값 (None이면 측정 자체 없음)
    optimal_ac50_nm: float | None
    method: str                      # "hill_fit" | "assay_weighted" | "ar_imputed" | "none"
    n_assays: int
    r2: float                        # 곡선 품질 (hill_fit일 때)
    hill: float
    direction_consistency: float     # 활성 assay 비중
    is_estimated: bool               # 곡선 미적합으로 추정된 값인지
    assay_ids: list[str]
    best_assay_id: str | None

    def as_dict(self) -> dict:
        d = asdict(self)
        d["assay_ids"] = ",".join(self.assay_ids[:12])
        return d


def _assay_quality(row: pd.Series) -> float:
    """assay 품질 0~1. functional assay > binding assay, 완전한 곡선 우대."""
    q = 0.35
    at = row.get("assay_type")
    q += {"F": 0.30, "B": 0.15, "T": 0.0}.get(str(at), 0.10)
    rel = row.get("relationship_score", 0) or 0
    q += 0.10 * float(np.clip(rel / 9.0, 0, 1))
    if row.get("is_ceiling", False):
        q -= 0.25          # '>' 하한값은 정확한 potency 아님
    if row.get("assay_organism") in ("Homo sapiens", None):
        q += 0.10
    return float(np.clip(q, 0.05, 1.0))


def _ar_to_pac50(ar: float, thr: Thresholds) -> float:
    """활성비(AR)만 있는 screening 데이터를 pAC50 추정치로 변환.

    AR 0.5 (50% 억제) -> pAC50 6, AR 0.8 -> pAC50 7 근처로 선형 로그 보간.
    **이는 실측값이 아니며** is_estimated=True 로 표기한다.
    """
    ar = float(np.clip(ar, 0.05, 0.99))
    pac = 3.5 + 5.0 * np.log10(ar / 0.05) / np.log10(0.99 / 0.05)
    return float(np.clip(pac, 3.0, 8.5))


def summarize_activity(
    bio_norm: pd.DataFrame,
    targets: pd.DataFrame,
    thr: Thresholds = THRESHOLDS,
    dose_response: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """화합물 x 타겟별 최적 활성값 요약.

    Parameters
    ----------
    bio_norm : normalize_bioactivity() 결과
    targets   : target annotation 테이블 (gene_symbol 매핑용)
    dose_response : 선택. long 포맷 농도-반응 데이터
        ``[assay_id, concentration_nm, response]``. 있으면 hill_fit 우선 사용.
    """
    gene_map = targets.set_index("target_id")["gene_symbol"].to_dict()
    records: list[TargetActivity] = []

    grouped = list(bio_norm.groupby(["compound_id", "target_id"], sort=True))
    keys = {(key[0], key[1]) for key, _ in grouped}
    for (cid, tid), g in grouped:
        records.append(_summarize_pair(cid, tid, g, gene_map, thr, dose_response))

    # 실제 bioactivity 에 없지만 캡처 스크린에 등장한 쌍 = Missing 으로 명시
    if dose_response is not None and len(dose_response):
        for (cid, tid) in dose_response[["compound_id", "target_id"]].drop_duplicates().itertuples(index=False):
            if (cid, tid) not in keys:
                records.append(
                    TargetActivity(cid, tid, gene_map.get(tid, tid), None, None, "none",
                                   0, 0.0, 0.0, 0.0, True, [], None)
                )

    out = pd.DataFrame([r.as_dict() for r in records])
    if out.empty:
        return out
    out["optimal_pac50"] = pd.to_numeric(out["optimal_pac50"], errors="coerce")
    return out.sort_values(["compound_id", "optimal_pac50"], ascending=[True, False]).reset_index(drop=True)


def _summarize_pair(
    cid: str,
    tid: str,
    g: pd.DataFrame,
    gene_map: dict[str, str],
    thr: Thresholds,
    dose_response: pd.DataFrame | None,
) -> TargetActivity:
    n_assays = int(len(g))
    assay_ids = g["assay_id"].astype(str).tolist()

    # --- 방향 일관성 -------------------------------------------------------
    pos = int(g["comment_active"].sum()) + int((g["value_nm"] < 1e5).sum())
    neg = int(g["comment_not_active"].sum())
    consistency = float(pos / max(pos + neg, 1))

    fit = None
    method = "none"
    n_curve = 0

    # --- 경로 1: 농도-반응 곡선 (있으면 가장 신뢰) --------------------------
    if dose_response is not None and len(dose_response):
        dr = dose_response[
            (dose_response["compound_id"] == cid) & (dose_response["target_id"] == tid)
        ]
        if len(dr):
            f = fit_hill(dr["concentration_nm"].to_numpy(), dr["response"].to_numpy())
            if f and f["r2"] >= thr.min_fit_r2:
                fit, method = f, "hill_fit"
                n_curve = 1

    # --- 경로 2: numeric potency 값의 품질가중 평균 ------------------------
    if fit is None:
        num = g[np.isfinite(g["value_nm"]) & (g["value_nm"] > 0)]
        num = num[num["value_nm"] <= 1e6]  # 1 mM 이상은 potency 아님
        if len(num):
            w = num.apply(_assay_quality, axis=1).to_numpy(dtype=float)
            # pAC50 공간에서 가중 평균 (기하평균에 해당)
            p = to_pac50(num["value_nm"].to_numpy(dtype=float))
            pac = float(np.exp(np.sum(w * np.log(p)) / np.sum(w)))
            fit = {"ac50_nm": float(from_pac50(pac)), "hill": np.nan, "r2": np.nan, "n_points": 0}
            method = "assay_weighted"

    # --- 경로 3: % inhibition 단독 측정 -> AR 기반 추정 ---------------------
    if fit is None:
        pct = g[np.isfinite(g["response_pct"])]
        pct = pct[pct["response_pct"] >= thr.min_max_response_pct]
        if len(pct):
            ar = float(np.average(pct["response_pct"] / 100.0, weights=np.ones(len(pct))))
            pac = _ar_to_pac50(ar, thr)
            fit = {"ac50_nm": float(from_pac50(pac)), "hill": np.nan, "r2": np.nan, "n_points": 0}
            method = "ar_imputed"

    # --- 경로 4: 명시적 비활성 -------------------------------------------
    if fit is None and n_assays:
        fit = {"ac50_nm": float("nan"), "hill": np.nan, "r2": np.nan, "n_points": 0}
        method = "inactive_declared"

    optimal_pac50 = None if fit is None or not np.isfinite(fit["ac50_nm"]) else float(to_pac50(fit["ac50_nm"]))
    ac50 = None if optimal_pac50 is None else float(fit["ac50_nm"])

    return TargetActivity(
        compound_id=cid,
        target_id=tid,
        gene_symbol=gene_map.get(tid, tid),
        optimal_pac50=optimal_pac50,
        optimal_ac50_nm=ac50,
        method=method,
        n_assays=n_assays,
        r2=float(fit["r2"]) if fit and np.isfinite(fit.get("r2", np.nan)) else 0.0,
        hill=float(fit["hill"]) if fit and np.isfinite(fit.get("hill", np.nan)) else 0.0,
        direction_consistency=consistency,
        is_estimated=(method in ("ar_imputed", "assay_weighted")) or bool(fit and fit.get("n_points", 0) == 0),
        assay_ids=assay_ids,
        best_assay_id=assay_ids[0] if assay_ids else None,
    )
