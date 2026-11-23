"""증거 상태(Evidence State) 판정 및 신뢰도(Confidence) 산출.

목적
----
히트맵의 칸 하나 = (화합물, 타겟) 쌍에 대해

* **무엇이 알려졌는가**  -> EvidenceState (활성/약한/판정불가/비활성/미검출)
* **얼마나 믿을 수 있는가** -> confidence 0~1

를 함께 계산한다. 이 두 축을 분리해야 결측 패턴과 근거 강도가
시각적으로 혼재되지 않는다.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import (
    RETRIEVAL_GLOSS,
    RETRIEVAL_GLYPH,
    THRESHOLDS,
    EvidenceState,
    RetrievalStatus,
    Thresholds,
)


# --------------------------------------------------------------------------- #
# 개별 (compound, target) 판정
# --------------------------------------------------------------------------- #
def classify_pair(
    row: pd.Series,
    thr: Thresholds = THRESHOLDS,
) -> tuple[EvidenceState, float, str]:
    """한 쌍의 상태 / 신뢰도 / 판정 근거 문자열을 반환.

    판정 규칙 (우선순위 순)
    -----------------------
    1. 측정 자체가 없음                      -> MISSING
    2. 활성이나 최대반응 % 미달 / 곡선품질 저하 -> INCONCLUSIVE
    3. 활성 방향 불일치                        -> INCONCLUSIVE
    4. pAC50 >= strong                        -> ACTIVE
    5. pAC50 >= weak                          -> WEAK
    6. 명시적 비활성                          -> INACTIVE
    7. 그 외                                  -> INCONCLUSIVE
    """
    pac = row.get("optimal_pac50")
    pac = float(pac) if pac is not None and np.isfinite(pac) else np.nan
    method = str(row.get("method", "none"))
    n_assays = int(row.get("n_assays", 0) or 0)
    r2 = float(row.get("r2", 0.0) or 0.0)
    cons = float(row.get("direction_consistency", 0.0) or 0.0)
    is_est = bool(row.get("is_estimated", False))

    # 1) 결측
    if n_assays == 0 and not np.isfinite(pac):
        return EvidenceState.MISSING, 0.0, "시험 기록 없음"

    # 2) 활성으로 부를 근거 부족
    if method == "inactive_declared":
        return EvidenceState.INACTIVE, _confidence(1, 0.9, 1.0, False, thr), "명시적 비활성 기록"

    reasons: list[str] = []
    if not np.isfinite(pac):
        return EvidenceState.INCONCLUSIVE, 0.15, "수치 potency 없음"

    if method == "ar_imputed":
        reasons.append("AR 기반 추정")
    if r2 > 0 and r2 < thr.min_fit_r2:
        reasons.append(f"곡선품질 저하(R2={r2:.2f})")
    if n_assays < thr.min_assays_for_active:
        reasons.append(f"반복 {n_assays}회(<{thr.min_assays_for_active})")
    if 0 < cons < thr.min_direction_consistency:
        reasons.append(f"방향 불일치({cons:.0%})")

    # 3) 판정불가 판정
    #    주의: '활성' 주장과 '비활성' 주장의 비대칭성.
    #    활성은 오탐 비용이 크므로 반복 수·방향 일관성·곡선 품질을 모두 요구한다.
    #    비활성은 양성 대조가 갖춰지면 1회 측정으로도 성립하므로 동일한
    #    반복 요건을 적용하면 안 된다(음성 결과가 과도하게 사라지는 역전).
    if method == "ar_imputed" and r2 == 0 and n_assays < 2:
        return EvidenceState.INCONCLUSIVE, 0.25, "screening 단독 측정, 곡선 미확보"

    strong_claim_failed = (
        n_assays < thr.min_assays_for_active
        or (0 < cons < thr.min_direction_consistency)
        or (r2 > 0 and r2 < thr.min_fit_r2)
    )
    if strong_claim_failed and pac >= thr.pAC50_weak:
        return EvidenceState.INCONCLUSIVE, _confidence(n_assays, r2, cons, is_est, thr), "; ".join(reasons)

    # 4~5) 활성 / 약한 활성 / 비활성
    if pac >= thr.pAC50_strong:
        state = EvidenceState.ACTIVE
    elif pac >= thr.pAC50_weak:
        state = EvidenceState.WEAK
    else:
        state = EvidenceState.INACTIVE

    conf = _confidence(n_assays, r2, cons, is_est, thr)
    note = f"pAC50={pac:.2f} ({method})"
    if reasons:
        note += " | " + "; ".join(reasons)
    return state, conf, note


def _confidence(n_assays: int, r2: float, consistency: float, is_estimated: bool, thr: Thresholds) -> float:
    """신뢰도 0~1.

    - 반복 수: 포화 함수 (2회로 대부분 확보, 5회 이상 추가 이득 소폭)
    - 곡선 품질: R2
    - 방향 일관성: 활성 assay 비중
    - 추정값 여부: 강하게 감점
    """
    rep = min(n_assays, 5) / 5.0
    rep = 0.35 + 0.65 * rep
    curve = 0.5 + 0.5 * float(np.clip(r2, 0, 1)) if r2 > 0 else 0.45
    cons = 0.4 + 0.6 * float(np.clip(consistency, 0, 1))
    score = float(np.sqrt(rep * curve * cons))
    if is_estimated:
        score *= 0.75
    return float(np.clip(score, 0.0, 1.0))


# --------------------------------------------------------------------------- #
# 테이블 전체 판정
# --------------------------------------------------------------------------- #
def classify_activity(
    activity: pd.DataFrame,
    thr: Thresholds = THRESHOLDS,
    retrieval_status: dict[tuple[str, str], str] | None = None,
    request_status: dict[tuple[str, str], str] | None = None,
) -> pd.DataFrame:
    """summarize_activity() 결과에 evidence_state / confidence / note 를 붙인다.

    Parameters
    ----------
    retrieval_status : 선택. {(compound_id, target_id): RetrievalStatus 값}
        검색 상태 축. W4-2 s13 "No exact ChEMBL ID is not absent" 를 지키려면
        '결측' 하나로는 부족하다. 신원 미해결 / 다운로드 대기 / 수치 없음 을
        별도 상태로 유지해야 한다.
    request_status : 선택. {(compound_id, target_id): "ok"|"error"|"partial"|...}
    """
    if activity.empty:
        out = activity.copy()
        for c in ("evidence_state", "confidence", "note", "retrieval_status",
                  "status_gloss", "retrieval_glyph", "request_status"):
            out[c] = pd.Series(dtype=object)
        return out

    out = activity.copy()
    res = [classify_pair(r, thr) for _, r in out.iterrows()]
    out["evidence_state"] = [r[0] for r in res]
    out["confidence"] = [r[1] for r in res]
    out["note"] = [r[2] for r in res]

    # 방향 부호: 억제(-1) vs 활성화(+1). 화합물 간 시너지 부호 해석에 사용
    out["direction"] = np.where(
        out["evidence_state"].isin([EvidenceState.ACTIVE, EvidenceState.WEAK]), -1.0,
        np.where(out["evidence_state"] == EvidenceState.INACTIVE, 0.0, np.nan),
    )

    # --- 검색 상태 축 (EvidenceState 와 직교) -----------------------------
    if retrieval_status:
        out["retrieval_status"] = [
            retrieval_status.get((c, t), RetrievalStatus.HAS_RECORD.value)
            for c, t in zip(out["compound_id"], out["target_id"])]
    else:
        out["retrieval_status"] = np.where(
            out["evidence_state"] == EvidenceState.MISSING.value,
            RetrievalStatus.NO_RECORD.value, RetrievalStatus.HAS_RECORD.value)
    out["request_status"] = (
        [request_status.get((c, t), "ok") for c, t in zip(out["compound_id"], out["target_id"])]
        if request_status else "ok")

    out["retrieval_glyph"] = [
        RETRIEVAL_GLYPH.get(s, "?") for s in out["retrieval_status"]]
    # W4-2 s24: 상태 의미를 셀에 병기 (0 은 '비활성' 이 아니다)
    out["status_gloss"] = [
        f"{state.value} / {RETRIEVAL_GLYPH.get(rs,'')} = {RETRIEVAL_GLOSS.get(rs,'')}"
        for state, rs in zip(out["evidence_state"], out["retrieval_status"])]
    return out


def coverage_summary(classified: pd.DataFrame) -> pd.DataFrame:
    """화합물별 데이터 커버리지 — '무엇을 몰랐는가'의 정량화."""
    if classified.empty:
        return pd.DataFrame(columns=["compound_id", "n_pairs", "n_active", "n_weak",
                                     "n_inconclusive", "n_inactive", "n_missing",
                                     "coverage", "mean_confidence", "median_pac50"])
    g = classified.groupby("compound_id")
    rows = []
    for cid, d in g:
        cnt = d["evidence_state"].value_counts()
        n = len(d)
        rows.append({
            "compound_id": cid,
            "n_pairs": n,
            "n_active": int(cnt.get(EvidenceState.ACTIVE, 0)),
            "n_weak": int(cnt.get(EvidenceState.WEAK, 0)),
            "n_inconclusive": int(cnt.get(EvidenceState.INCONCLUSIVE, 0)),
            "n_inactive": int(cnt.get(EvidenceState.INACTIVE, 0)),
            "n_missing": int(cnt.get(EvidenceState.MISSING, 0)),
            # 커버리지 = 미검출이 아닌 쌍의 비중 (판정불가는 커버리지에 포함)
            "coverage": float(1.0 - cnt.get(EvidenceState.MISSING, 0) / n),
            "mean_confidence": float(d["confidence"].mean()),
            "median_pac50": float(d["optimal_pac50"].median()) if d["optimal_pac50"].notna().any() else np.nan,
        })
    return pd.DataFrame(rows).sort_values("coverage", ascending=False).reset_index(drop=True)
