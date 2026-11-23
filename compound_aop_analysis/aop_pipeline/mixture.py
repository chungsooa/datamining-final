"""전후(paired) 비교와 혼합물 시너지 모델.

두 층위에서 시너지를 계산한다
----------------------------
1. **분자 층위 (분명함수)** : 개별 화합물의 Hill 곡선으로 결합 억제율을 계산한 뒤
   Bliss / Loewe / HSA 로 혼합 기대효과를 예측. 관측 신호가 기대보다 크면 시너지.
2. **관측 전후 층위**      : 각 성분 단독 노출 시 pathway 점수의 log2FC 와
   혼합 노출 시 log2FC 를 비교. "가산 예측선(1:1)" 위/아래 = supra-/sub-additive.
   이 층위는 in vitro potency 와 무관하게 실제 생물학 반응을 담는다.
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd

from .activity import fit_hill, to_pac50
from .config import THRESHOLDS, Thresholds

# --------------------------------------------------------------------------- #
# 1. 전후 paired 변화량
# --------------------------------------------------------------------------- #
def paired_change(
    omics: pd.DataFrame,
    thr: Thresholds = THRESHOLDS,
    baseline: str = "pre",
    target: str = "post",
    min_abs_log2fc: float | None = None,
    extra_keys: tuple[str, ...] = (),
) -> pd.DataFrame:
    """동일 개체의 baseline -> target 변화량.

    Parameters
    ----------
    extra_keys : paired 계산 후에도 보존할 추가 그룹 키 (예: ``("compound_id",)``).
                 단독 노출 표처럼 성분별로 묶어야 할 때 사용한다.

    반환 컬럼: [extra_keys,] feature_id, feature_type, assay, log2fc, se_log2fc,
              t, p, q, n_subjects, is_changed, direction, n_changed_frac
    """
    min_abs_log2fc = thr.pre_post_min_abs_log2fc if min_abs_log2fc is None else min_abs_log2fc
    extra = [k for k in extra_keys if k in omics.columns]

    keys = ["feature_id", "feature_type", "assay", "subject_id", *extra]
    w = omics.pivot_table(index=keys, columns="timepoint", values="value", aggfunc="mean").reset_index()
    w = w.dropna(subset=[baseline, target])
    if w.empty:
        return pd.DataFrame()

    w["log2fc"] = w[target] - w[baseline]
    rows = []
    for gkey, d in w.groupby(["feature_id", "feature_type", "assay", *extra], sort=True):
        gkey = gkey if isinstance(gkey, tuple) else (gkey,)
        gvals = dict(zip(["feature_id", "feature_type", "assay", *extra], gkey))
        d = d.dropna(subset=["log2fc"])
        n = len(d)
        base = {**gvals, "n_subjects": n}
        if n < 2:
            rows.append({**base, "log2fc": np.nan, "se_log2fc": np.nan, "t": np.nan,
                         "p": np.nan, "q": np.nan, "is_changed": False,
                         "direction": 0, "n_changed_frac": 0.0})
            continue
        lfc = d["log2fc"].to_numpy(float)
        mean = float(lfc.mean())
        se = float(lfc.std(ddof=1) / np.sqrt(n)) or 1e-9
        t = mean / se
        dfree = n - 1
        try:
            from scipy import stats

            p = float(2 * stats.t.sf(abs(t), dfree))
        except Exception:
            p = float(2 * (1 - _norm_cdf(abs(t))))
        frac = float(np.mean(np.abs(lfc) >= min_abs_log2fc))
        rows.append({**base, "log2fc": mean, "se_log2fc": se, "t": t, "p": p, "q": np.nan,
                     "is_changed": bool(abs(mean) >= min_abs_log2fc and n >= 3),
                     "direction": int(np.sign(mean)), "n_changed_frac": frac})

    out = pd.DataFrame(rows)
    if out.empty:
        return out
    out["q"] = _bh_fdr(out["p"].to_numpy(float))
    out["is_changed"] &= out["q"] < thr.pre_post_fdr_cut
    return out.sort_values("q").reset_index(drop=True)


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + np.vectorize(_erf)(x / np.sqrt(2.0)))


def _erf(x: float) -> float:
    try:
        from math import erf

        return erf(x)
    except Exception:  # pragma: no cover
        return 0.0


def _bh_fdr(p: np.ndarray) -> np.ndarray:
    """Benjamini-Hochberg FDR."""
    p = np.asarray(p, dtype=float)
    ok = np.isfinite(p)
    q = np.full_like(p, np.nan)
    if not ok.any():
        return q
    idx = np.argsort(p[ok])
    n = idx.size
    adj = np.empty(n)
    prev = 1.0
    for rank in range(n - 1, -1, -1):
        val = p[ok][idx[rank]] * n / (rank + 1)
        prev = min(prev, val)
        adj[rank] = prev
    q[ok] = np.clip(adj, 0, 1)
    return q


# --------------------------------------------------------------------------- #
# 2. Hill 곡선 기반 단독 노출 효과 (활성비 0~1, inhibition)
# --------------------------------------------------------------------------- #
def single_exposure_effects(
    dose_response: pd.DataFrame,
    exposure_dose_nm: dict[str, float],
) -> pd.DataFrame:
    """성분별 단독 노출 농도에서 예상 결합 억제율 f_i (0~1).

    dose_response: [compound_id, target_id, concentration_nm, response]
    (response 는 억제율 0~1 또는 0~100 모두 허용, 내부에서 0~1로 정규화)
    """
    rows = []
    dr = dose_response.copy()
    if dr["response"].max() > 1.5:
        dr["response"] = dr["response"] / 100.0

    for (cid, tid), d in dr.groupby(["compound_id", "target_id"]):
        c = d["concentration_nm"].to_numpy(float)
        r = d["response"].to_numpy(float)
        f = fit_hill(c, r)
        dose = float(exposure_dose_nm.get(cid, np.nan))
        if f is None or not np.isfinite(dose):
            # 곡선 없으면 최대 관측 억제율을 보수적 상한으로 사용
            eff = float(np.clip(r.max(), 0, 1)) if np.isfinite(r).max() else np.nan
            ec50, hill = np.nan, np.nan
        else:
            ec50, hill = f["ac50_nm"], f["hill"]
            eff = float(np.clip(1.0 / (1.0 + (ec50 / max(dose, 1e-9)) ** hill), 0, 1))
        rows.append({"compound_id": cid, "target_id": tid, "exposure_nm": dose,
                     "ec50_nm": ec50, "hill": hill, "effect": eff,
                     "pEC50": to_pac50(ec50) if np.isfinite(ec50) else np.nan})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# 3. 시너지 모델
# --------------------------------------------------------------------------- #
def _bliss(fa: float, fb: float) -> float:
    return 1.0 - (1.0 - fa) * (1.0 - fb)


def _hsa(fa: float, fb: float) -> float:
    return max(fa, fb)


def _loewe(fa: float, fb: float, ec50a: float, ec50b: float, hill: float = 1.0) -> float:
    """등용량(iso-effect) 가정 Loewe additivity. 부동소수점 보호 포함."""
    if not all(np.isfinite(v) for v in (fa, fb, ec50a, ec50b)) or ec50a <= 0 or ec50b <= 0:
        return np.nan
    fa = float(np.clip(fa, 1e-6, 1 - 1e-6))
    fb = float(np.clip(fb, 1e-6, 1 - 1e-6))
    # f -> c  역변환
    ca = ec50a * ((1 - fa) / fa) ** (1.0 / max(hill, 1e-6))
    cb = ec50b * ((1 - fb) / fb) ** (1.0 / max(hill, 1e-6))
    denom = ca / ec50a + cb / ec50b
    if denom <= 0:
        return np.nan
    fe = 1.0 / (1.0 + denom ** max(hill, 1e-6))
    return float(np.clip(fe, 0, 1))


def _to_log2fc(effect: float) -> float:
    """억제율 f -> log2 fold-change.

    포화(1.0 근처)에서 정보가 사라지는 문제를 막기 위해 0.9999 에서 절단한다.
    절단 한계가 하한 floor 를 겸하므로 과도한 보정이 생기지 않는다.
    """
    f = float(np.clip(effect, 0.0, 0.9999))
    return float(np.log2(max(1.0 - f, 1e-4)))


def _from_log2fc(l2: float) -> float:
    return float(np.clip(1.0 - 2.0 ** l2, 0.0, 0.9999))


def synergy_models(
    effects: pd.DataFrame,
    observed: pd.DataFrame | None = None,
    thr: Thresholds = THRESHOLDS,
) -> pd.DataFrame:
    """성분 쌍별 시너지 지표 산출 (1차: 생화학적 타겟 억제율 기준).

    Parameters
    ----------
    effects : single_exposure_effects() 결과 — 성분별 단독 노출 시 억제율
    observed : 선택. [compound_a, compound_b, target_id, observed_effect]
               **동일한 축의** 혼합 노출 실측 억제율(0~1). omics log2FC 를
               넣으면 안 된다(축이 달라 비교가 성립하지 않음).
    """
    rows: list[dict] = []
    idx = {(r.compound_id, r.target_id): r for r in effects.itertuples(index=False)}
    comps = sorted({c for c, _ in idx})

    obs_map: dict[tuple[str, str, str], float] = {}
    if observed is not None and len(observed):
        for r in observed.itertuples(index=False):
            pair = tuple(sorted([r.compound_a, r.compound_b]))
            obs_map[(pair[0], pair[1], r.target_id)] = float(r.observed_effect)

    for a, b in itertools.combinations(comps, 2):
        shared = sorted({t for (c, t) in idx if c == a} & {t for (c, t) in idx if c == b})
        for tid in shared:
            ra, rb = idx[(a, tid)], idx[(b, tid)]
            fa, fb = float(ra.effect), float(rb.effect)
            if not (np.isfinite(fa) and np.isfinite(fb)):
                continue
            bliss = _bliss(fa, fb)
            loewe = _loewe(fa, fb, float(ra.ec50_nm), float(rb.ec50_nm),
                           float(ra.hill if np.isfinite(ra.hill) else 1.0))
            hsa = _hsa(fa, fb)
            obs = obs_map.get((a, b, tid), np.nan)

            add_bliss_l2 = _to_log2fc(bliss)
            add_hsa_l2 = _to_log2fc(hsa)
            add_loewe_l2 = _to_log2fc(loewe) if np.isfinite(loewe) else np.nan

            # 기준선: 관측값에 가장 가까운 가산 모델을 채택
            add_l2, driver, excess, verdict = add_bliss_l2, "bliss", np.nan, "예측만(관측없음)"
            if np.isfinite(obs):
                obs_l2 = _to_log2fc(obs)
                valid = {"bliss": add_bliss_l2, "hsa": add_hsa_l2, "loewe": add_loewe_l2}
                valid = {k: v for k, v in valid.items() if np.isfinite(v)}
                if valid:
                    driver = min(valid, key=lambda k: abs(obs_l2 - valid[k]))
                    add_l2 = valid[driver]
                    excess = obs_l2 - add_l2
                    # 관측이 더 억제(더 음수)이면 supra-additive = 시너지
                    verdict = ("시너지" if excess < -0.30 else
                               "길항" if excess > 0.30 else "가산")
            else:
                obs_l2 = np.nan
            rows.append({
                "compound_a": a, "compound_b": b, "target_id": tid,
                "effect_a": fa, "effect_b": fb,
                "additive_bliss": bliss, "additive_loewe": loewe, "additive_hsa": hsa,
                "observed_effect": obs, "observed_log2fc": obs_l2,
                "additive_log2fc": add_l2, "excess_log2fc": excess,
                "model": driver, "verdict": verdict,
                # W5-1 s1: 무작용(null) 모델을 명시한다. 기준선이 기록되지 않으면
                # '시너지' 라는 단어가 정의를 잃는다.
                "null_model": ("closest_additive:" + driver) if np.isfinite(obs) else "none",
                "null_model_gloss": ("선언된 무작용 모델 — 관측에 가장 가까운 가산 모델"
                                     if np.isfinite(obs) else "관측 없음: 예측 전용"),
            })
    return pd.DataFrame(rows)


def observed_supra_additivity(
    single_change: pd.DataFrame,
    pair_change: pd.DataFrame,
    tol: float = 0.30,
) -> pd.DataFrame:
    """2차: 관측 omics 기반 supra-additivity (실제 지표, 모델 비의존).

    비교 축을 동일하게 맞춘다:
        혼합 쌍 군의 관측 log2FC  vs  해당 두 성분의 단독 노출 log2FC 합

    excess = 관측 − (단독_a + 단독_b)
      excess < -tol  → 시너지 (억제 증폭)
      excess > +tol  → 길항 (억제 완화)
      |excess| ≤ tol → 가산

    Parameters
    ----------
    single_change : paired_change(..., extra_keys=("compound_id",)) 결과
    pair_change   : paired_change(..., extra_keys=("compound_a","compound_b","pair_id")) 결과

    **주의**: 모든 성분쌍을 하나의 혼합 군과 비교하면 안 된다. 배합은
    단독보다 항상 크므로 전부 시너지로 판정되어 판별력이 사라진다.
    쌍마다 별도의 배합 군이 필요하다.
    """
    need_s = {"compound_id", "feature_id", "log2fc"}
    need_p = {"compound_a", "compound_b", "feature_id", "log2fc"}
    if single_change.empty or pair_change.empty:
        return pd.DataFrame()
    if not need_s <= set(single_change.columns):
        raise ValueError(f"single_change 에 {need_s - set(single_change.columns)} 필요")
    if not need_p <= set(pair_change.columns):
        raise ValueError(f"pair_change 에 {need_p - set(pair_change.columns)} 필요")

    # feature 만으로 조인하면 phosphosite 값과 protein 값이 섞인다.
    # (feature_id, assay) 로 조인해 축을 고정한다.
    lk = ["feature_id", "assay"] if "assay" in single_change.columns else ["feature_id"]

    rows: list[dict] = []
    for (a, b, pair_id), m in pair_change.groupby(["compound_a", "compound_b", "pair_id"]):
        da = single_change[single_change["compound_id"] == a].set_index(lk)["log2fc"]
        db = single_change[single_change["compound_id"] == b].set_index(lk)["log2fc"]
        mix = m.drop_duplicates(lk).set_index(lk)
        for k in mix.index:
            if k not in da.index or k not in db.index:
                continue
            if not (np.isfinite(da[k]) and np.isfinite(db[k]) and np.isfinite(mix.loc[k, "log2fc"])):
                continue
            single_sum = float(da[k] + db[k])
            obs = float(mix.loc[k, "log2fc"])
            excess = obs - single_sum
            rec = {
                "compound_a": a, "compound_b": b, "pair_id": pair_id,
                "single_a_log2fc": float(da[k]), "single_b_log2fc": float(db[k]),
                "additive_log2fc": single_sum, "observed_log2fc": obs,
                "excess_log2fc": excess,
                "fold_excess": float(2.0 ** abs(excess)),
                "verdict": ("시너지" if excess < -tol else "길항" if excess > tol else "가산"),
                # W5-1 s1: 이 층위의 기준선은 '단독 노출 log2FC 의 선형 합'.
                # W5-1 s6: 경로 공유가 아니라 matched 측정 기반이다.
                "null_model": "linear_sum_of_singles",
                "null_model_gloss": ("선언된 무작용 모델: 단독 노출 log2FC 합(선형 가산). "
                                     "동일 축·동일 assay 비교"),
                "basis": "matched_single_vs_pair_measurement",
            }
            for i, c in enumerate(lk):
                rec[c] = k[i] if isinstance(k, tuple) else k
            rows.append(rec)
    out = pd.DataFrame(rows)
    return out.sort_values("excess_log2fc").reset_index(drop=True) if len(out) else out


def score_mixture_risk(
    classified: pd.DataFrame,
    synergy: pd.DataFrame,
    thr: Thresholds = THRESHOLDS,
) -> pd.DataFrame:
    """성분별 "혼합 기여 위험 점수".

    = 활성 강도(pAC50 정규화) x 신뢰도 x 신경계 관련성 x (1 + 시너지 가산분)
    시너지가 발견된 성분에는 "동반 성분 목록"을 함께 붙여 해석을 돕는다.
    """
    if classified.empty:
        return pd.DataFrame()

    d = classified.copy()
    d["pac_score"] = np.clip(d["optimal_pac50"].fillna(0) / 9.0, 0, 1)
    d["contrib"] = d["pac_score"] * d["confidence"]

    extra: dict[str, list[str]] = {}
    if synergy is not None and len(synergy):
        hits = synergy[synergy["verdict"] == "시너지"]
        # 두 시너지 층위는 대상 키 이름이 다르다(target_id vs feature_id)
        key_col = "target_id" if "target_id" in hits.columns else "feature_id"
        for r in hits.itertuples(index=False):
            loc = getattr(r, key_col)
            extra.setdefault(r.compound_a, []).append(f"{r.compound_b}@{loc}")
            extra.setdefault(r.compound_b, []).append(f"{r.compound_a}@{loc}")

    rows = []
    for cid, g in d.groupby("compound_id"):
        neuro = g.get("is_neuro_relevant")
        nr = float(g["is_neuro_relevant"].mean()) if neuro is not None and "is_neuro_relevant" in g else np.nan
        base = float(g["contrib"].sum())
        syn = len(extra.get(cid, []))
        rows.append({
            "compound_id": cid,
            "n_active": int((g["evidence_state"] == "Active").sum()),
            "sum_contribution": base,
            "mean_confidence": float(g["confidence"].mean()),
            "neuro_fraction": nr,
            "n_synergy_partners": syn,
            "synergy_partners": ",".join(sorted(extra.get(cid, []))[:8]),
            "risk_score": base * (1.0 + 0.15 * syn) * (1.0 + (nr if np.isfinite(nr) else 0.0)),
        })
    return pd.DataFrame(rows).sort_values("risk_score", ascending=False).reset_index(drop=True)
