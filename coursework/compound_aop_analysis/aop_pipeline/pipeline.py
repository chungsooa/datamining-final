"""오케스트레이션: 원본 테이블 -> 분석 결과 -> 도표.

run_analysis() 하나로 전체를 재현 가능하게 실행한다. 각 중간 테이블을
모두 AnalysisResult 에 담아두므로, 도표를 다시 그리지 않고도 다른 분석을
할 수 있다 (예: 다른 cutoff 적용 후 재생성).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from . import activity, evidence, mixture, network, viz
from .config import THRESHOLDS, RetrievalStatus, Thresholds


@dataclass
class AnalysisResult:
    """전체 파이프라인 산출물."""

    activity: pd.DataFrame          # 화합물 x 타겟 최적 pAC50
    classified: pd.DataFrame        # + evidence_state / confidence
    coverage: pd.DataFrame          # 화합물별 커버리지
    change: pd.DataFrame            # pre->post paired 변화량
    single_change: pd.DataFrame     # 단독 노출 변화량
    effects: pd.DataFrame           # 성분별 단독 노출 효과
    synergy: pd.DataFrame           # 생화학 층위 시너지 (Bliss/Loewe/HSA 예측)
    supra: pd.DataFrame             # 관측 omics 층위 supra-additivity (실측)
    risk: pd.DataFrame              # 성분별 혼합 위험 점수
    nodes: pd.DataFrame             # 네트워크 노드
    edges: pd.DataFrame             # 네트워크 엣지
    trace: pd.DataFrame             # 화합물 → AO 경로 + WoE
    net_summary: pd.DataFrame       # 노드별 연결성
    figures: dict[str, str] = field(default_factory=dict)

    def summary_text(self) -> str:
        lines = [
            "=" * 68,
            "화합물 노출 전후 → 신경독성 AOP 분석 요약",
            "=" * 68,
            f"화합물-타겟 쌍          : {len(self.classified)}",
            f"  활성(Active)          : {int((self.classified['evidence_state'] == 'Active').sum())}",
            f"  약한 활성(Weak)       : {int((self.classified['evidence_state'] == 'Weak').sum())}",
            f"  판정불가(Inconclusive): {int((self.classified['evidence_state'] == 'Inconclusive').sum())}",
            f"  비활성(Inactive)      : {int((self.classified['evidence_state'] == 'Inactive').sum())}",
            f"  미검출(Missing)       : {int((self.classified['evidence_state'] == 'Missing').sum())}",
            "",
            f"전후 유의 변화 feature   : {int(self.change['is_changed'].sum())} / {len(self.change)}"
            f"  (FDR<{THRESHOLDS.pre_post_fdr_cut}, |log2FC|>{THRESHOLDS.pre_post_min_abs_log2fc})",
            "",
            "혼합물 위험 점수 (상위):",
        ]
        for r in self.risk.head(6).itertuples(index=False):
            lines.append(f"  {r.compound_id}: {r.risk_score:.2f}  "
                         f"(활성 {r.n_active}, 평균신뢰도 {r.mean_confidence:.2f}, "
                         f"시너지 상대 {r.n_synergy_partners})")
        if self.supra is not None and len(self.supra):
            syn = self.supra[self.supra["verdict"] == "시너지"]
            lines += ["", f"관측 supra-additivity 시너지 쌍: {len(syn)} (상위 5)"]
            for r in syn.head(5).itertuples(index=False):
                lines.append(f"  {r.compound_a} + {r.compound_b} @ {r.feature_id}: "
                             f"단독합 {r.additive_log2fc:+.2f} → 혼합 {r.observed_log2fc:+.2f} "
                             f"(excess {r.excess_log2fc:+.2f}, {r.fold_excess:.1f}배)")
        if self.synergy is not None and len(self.synergy):
            lines += ["", f"생화학 층위 시너지 예측 쌍: {len(self.synergy)}"]
        lines += ["", f"AO 도달 경로 수: {len(self.trace)}",
                  f"생성 도표 {len(self.figures)}개:"]
        for k, v in self.figures.items():
            lines.append(f"  {k:22s} → {v}")
        return "\n".join(lines)


def run_analysis(
    bioactivity: pd.DataFrame,
    targets: pd.DataFrame,
    pathways: pd.DataFrame,
    membership: pd.DataFrame,
    interactions: pd.DataFrame,
    omics: pd.DataFrame,
    dose_response: pd.DataFrame | None = None,
    aop_elements: pd.DataFrame | None = None,
    compounds: pd.DataFrame | None = None,
    single_omics: pd.DataFrame | None = None,
    pair_omics: pd.DataFrame | None = None,
    exposure_dose_nm: dict[str, float] | None = None,
    thr: Thresholds = THRESHOLDS,
    aop_topology: str = "parallel",
    outdir: str | Path = "figures",
    make_figures: bool = True,
) -> AnalysisResult:
    """전체 파이프라인 실행.

    aop_topology: "parallel"(기본) | "chain" — AOP 내부 KE 연결 방식.
    """
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    # --- 1. 활성값 최적화 -------------------------------------------------
    bio_norm = activity.normalize_bioactivity(bioactivity)
    act = activity.summarize_activity(bio_norm, targets, thr=thr, dose_response=dose_response)

    # 타겟 특성(신경계 관련성, family)을 붙여 리스크 스코어링에 사용
    tgt_cols = ["target_id", "is_neuro_relevant", "family", "protein_class"]
    for extra in ("node_type", "uniprot_accession", "is_reviewed"):
        if extra in targets.columns:
            tgt_cols.append(extra)
    if not act.empty:
        act = act.merge(targets[[c for c in tgt_cols if c in targets.columns]],
                        on="target_id", how="left")

    # --- 1b. 검색 상태 축 (W4-2 s13/s20) ---------------------------------
    # '결측' 하나로는 '검색 안 함' / '신원 미해결' / '다운로드 실패' 를 구분할 수 없다.
    retrieval_map, request_map = _build_retrieval_status(
        bioactivity, compounds, thr=thr)
    # 신원 미해결 화합물은 bioactivity 에 행이 없어 classified 에서 사라진다.
    # 그러면 'ID?' 상태가 화면에 아예 나타나지 않아 버그가 숨겨진다.
    act = _inject_unresolved_pairs(act, compounds, targets, retrieval_map, thr=thr)
    # 신원 상태를 별도 축으로 유지한다 (레코스가 있어도 신원은 미검증일 수 있다)
    if compounds is not None and "chembl_id" in compounds.columns and "compound_id" in act.columns:
        _unres = set(compounds.loc[
            compounds["chembl_id"].isna()
            | (compounds["chembl_id"].astype(str).str.strip().isin(["", "None", "nan"])),
            "compound_id"])
        act["identity_status"] = np.where(
            act["compound_id"].isin(_unres), "IDENTITY_UNRESOLVED", "RESOLVED")
    cls = evidence.classify_activity(act, thr=thr,
                                     retrieval_status=retrieval_map,
                                     request_status=request_map)
    cls = _attach_pathway(cls, membership, pathways)
    cov = evidence.coverage_summary(cls)

    # --- 2. 전후 paired 변화 ----------------------------------------------
    chg = mixture.paired_change(omics, thr=thr)
    single_chg = (mixture.paired_change(single_omics, thr=thr, extra_keys=("compound_id",))
                  if single_omics is not None else pd.DataFrame())
    pair_chg = (mixture.paired_change(pair_omics, thr=thr,
                                      extra_keys=("compound_a", "compound_b", "pair_id"))
                if pair_omics is not None else pd.DataFrame())

    # --- 3. 혼합 시너지 ---------------------------------------------------
    # 3a) 생화학 층위: 타겟 억제율 기준 Bliss/Loewe/HSA (예측 모델)
    if exposure_dose_nm is None and compounds is not None:
        exposure_dose_nm = dict(zip(compounds["compound_id"],
                                    compounds["nominal_dose_uM"] * 1000.0))
    eff = (mixture.single_exposure_effects(dose_response, exposure_dose_nm or {})
           if dose_response is not None else pd.DataFrame())
    syn = mixture.synergy_models(eff, observed=None, thr=thr) if not eff.empty else pd.DataFrame()

    # 3b) 관측 층위: 쌍별 혼합 군의 supra-additivity (모델 비의존 실측)
    sup = (mixture.observed_supra_additivity(single_chg, pair_chg)
           if not single_chg.empty and not pair_chg.empty else pd.DataFrame())

    risk = mixture.score_mixture_risk(cls, sup if not sup.empty else syn, thr=thr)

    # --- 4. 네트워크 ------------------------------------------------------
    aop_el = aop_elements if aop_elements is not None else pd.DataFrame(columns=["aop_id"])
    nodes = network.build_nodes(cls, targets, pathways, aop_el)
    edges = network.build_edges(cls, interactions, membership, aop_el, thr=thr,
                               aop_topology=aop_topology, targets=targets)
    # MIE 는 화합물의 직접 작용점이므로 경로 탐색에서 중간 정점으로 쓰지 않는다.
    # (경로가 "화합물 -> MIE -> KE" 가 되어 화합물-타겟 엣지를 우회하게 된다)
    trace = network.trace_pathways_to_ao(edges, nodes, min_conf=thr.min_edge_confidence,
                                          max_hops=12, skip_mie=True)
    nsum = network.network_summary(nodes, edges)

    res = AnalysisResult(
        activity=cls.drop(columns=["pathway_id"], errors="ignore"),
        classified=cls, coverage=cov, change=chg, single_change=single_chg,
        effects=eff, synergy=syn, supra=sup, risk=risk, nodes=nodes, edges=edges,
        trace=trace, net_summary=nsum,
    )

    # --- 5. 도표 ----------------------------------------------------------
    if make_figures:
        f = res.figures
        f["01_evidence_bubble"] = viz.plot_evidence_bubble(
            cls, outdir / "01_evidence_bubble.png") or ""
        f["02_state_matrix"] = viz.plot_state_matrix(
            cls, outdir / "02_state_matrix.png") or ""
        f["03_network"] = viz.plot_network(
            nodes, edges, outdir / "03_network.png") or ""
        f["04_pre_post"] = viz.plot_pre_post_slope(
            omics, chg, out_path=outdir / "04_pre_post_slope.png") or ""
        f["05_synergy"] = viz.plot_synergy(
            sup, outdir / "05_synergy.png") or ""
        f["06_aop_chain"] = viz.plot_aop_chain(
            aop_el, trace, out_path=outdir / "06_aop_chain.png",
            topology=aop_topology) or ""
        f["07_coverage"] = viz.plot_coverage(
            cov, cls, outdir / "07_coverage.png") or ""
        f["08_radar"] = viz.plot_synergy_radar(
            cls, outdir / "08_synergy_radar.png", pathways=pathways) or ""

        # 결과 테이블도 함께 저장
        cls.to_csv(outdir / "activity_classified.csv", index=False, encoding="utf-8-sig")
        cov.to_csv(outdir / "coverage.csv", index=False, encoding="utf-8-sig")
        chg.to_csv(outdir / "pre_post_change.csv", index=False, encoding="utf-8-sig")
        if not syn.empty:
            syn.to_csv(outdir / "synergy_biochemical.csv", index=False, encoding="utf-8-sig")
        if not sup.empty:
            sup.to_csv(outdir / "synergy_observed.csv", index=False, encoding="utf-8-sig")
        if not risk.empty:
            risk.to_csv(outdir / "mixture_risk.csv", index=False, encoding="utf-8-sig")
        if not trace.empty:
            trace.to_csv(outdir / "aop_trace.csv", index=False, encoding="utf-8-sig")
        edges.to_csv(outdir / "network_edges.csv", index=False, encoding="utf-8-sig")
        nodes.to_csv(outdir / "network_nodes.csv", index=False, encoding="utf-8-sig")

    return res


def _inject_unresolved_pairs(
    act: pd.DataFrame,
    compounds: pd.DataFrame | None,
    targets: pd.DataFrame,
    retrieval_map: dict | None = None,
    thr: Thresholds = THRESHOLDS,
) -> pd.DataFrame:
    """신원 미해결 화합물 x 타겟 쌍을 '명시적 미검출' 행으로 주입한다.

    W4-2 s13 "No exact ChEMBL ID means, the compounds are absent in ChEMBL?"
    → 아니오. 이 쌍들은 '없음'이 아니라 '신원 미해결' 상태로 존재해야 하며,
    그래야 대시보드에서 "ID?" 가 사용자에게 보인다.

    이미 레코드가 있는 쌍은 주입하지 않는다(신원 미해결이어도 확보한 데이터는 유효).
    """
    if compounds is None or "chembl_id" not in compounds.columns:
        return act
    unres = compounds.loc[
        compounds["chembl_id"].isna()
        | (compounds["chembl_id"].astype(str).str.strip().isin(["", "None", "nan"])),
        "compound_id"].unique()
    if not len(unres):
        return act

    gene_map = dict(zip(targets["target_id"], targets["gene_symbol"]))
    have = set(zip(act["compound_id"], act["target_id"])) if not act.empty else set()
    rows = []
    for cid in unres:
        for _, t in targets.iterrows():
            tid = t["target_id"]
            if (cid, tid) in have:
                continue
            rows.append({
                "compound_id": cid, "target_id": tid, "gene_symbol": gene_map.get(tid, tid),
                "optimal_pac50": None, "optimal_ac50_nm": None, "method": "none",
                "n_assays": 0, "r2": 0.0, "hill": 0.0, "direction_consistency": 0.0,
                "is_estimated": False, "assay_ids": "", "best_assay_id": None,
            })
    if not rows:
        return act
    extra = pd.DataFrame(rows)
    return pd.concat([act, extra], ignore_index=True)


def _build_retrieval_status(
    bioactivity: pd.DataFrame,
    compounds: pd.DataFrame | None,
    thr: Thresholds = THRESHOLDS,
) -> tuple[dict, dict]:
    """(화합물, 타겟) -> (RetrievalStatus, request_status) 맵.

    W4-2 s13 "No exact ChEMBL ID is not absent" /
    W4-2 s20 "Show request status ... before calling a cell zero".

    판정 순서:
      1. 화합물 신원이 미해결이면 신원 문제가 数据 부재의 원인 → IDENTITY_UNRESOLVED
      2. 요청 실패/대기 → PENDING  (이 경우 '0 = 레코드 없음' 이라고 쓰면 안 된다)
      3. 레코드는 있으나 수치 필드 없음 → NO_NUMERIC
      4. 검색했으나 적격 레코드 없음 → NO_RECORD
      5. 그 외 → HAS_RECORD
    """
    retrieval: dict[tuple[str, str], str] = {}
    request: dict[tuple[str, str], str] = {}

    # 신원 미해결 화합물 집합 (chembl_id 가 없는 행)
    unresolved: set[str] = set()
    if compounds is not None and "chembl_id" in compounds.columns:
        unresolved = set(compounds.loc[
            compounds["chembl_id"].isna()
            | (compounds["chembl_id"].astype(str).str.strip().isin(["", "None", "nan"])),
            "compound_id"])

    if bioactivity is None or bioactivity.empty:
        return retrieval, request

    # 신원 미해결 화합물은 bioactivity 에 아예 행이 없으므로 위 루프에서
    # 잡히지 않는다. 하지만 그 사실 자체가 'ID?' 라는 결과다.
    # 신원 미해결 화합물이 bioactivity 에 등장하면 상태를 IDENTITY_UNRESOLVED 로
    # 강제하고, 목표 타겟 집합에 대해서는 미해결 상태를 명시적으로 등록한다.
    if unresolved:
        seen_targets = sorted(bioactivity["target_id"].dropna().unique())
        for cid in sorted(unresolved):
            for tid in seen_targets:
                retrieval.setdefault((cid, tid), RetrievalStatus.IDENTITY_UNRESOLVED.value)
                request.setdefault((cid, tid), "ok")

    for (cid, tid), g in bioactivity.groupby(["compound_id", "target_id"]):
        key = (cid, tid)
        numeric = g["value_nm"].notna().any() if "value_nm" in g.columns else g["standard_value"].notna().any()
        # 요청 상태는 sources.REQUEST_LOG 에 기록된 것이 우선.
        # (데모에서는 미기록이므로 'ok' 으로 두되, 커버리지 필터에 걸린 쌍은
        #  '검색했으나 적격 없음' 으로 명시한다)
        filtered = len(g) == 0
        if filtered:
            retrieval[key] = RetrievalStatus.NO_RECORD.value
            request[key] = "ok"
            continue
        if cid in unresolved:
            # 신원이 미해결이어도 실제로 확보한 레코드가 있으면 그 레코드는 유효하다.
            # 'ID?' 는 '�OOK아 봤는데 매칭이 안 됐다' 는 의미이므로, 레코드가 없는
            # 쌍에만 적용한다. 레코드가 있는 쌍은 신원 상태를 별도 축으로 남긴다.
            if numeric:
                retrieval[key] = RetrievalStatus.HAS_RECORD.value
                request[key] = "ok"
                continue
            retrieval[key] = RetrievalStatus.IDENTITY_UNRESOLVED.value
            request[key] = "ok"
            continue
        if not numeric:
            retrieval[key] = RetrievalStatus.NO_NUMERIC.value
        else:
            retrieval[key] = RetrievalStatus.HAS_RECORD.value
        request[key] = "ok"
    return retrieval, request


def _attach_pathway(cls: pd.DataFrame, membership: pd.DataFrame,
                    pathways: pd.DataFrame) -> pd.DataFrame:
    """활성 쌍에 pathway_id 를 붙인다 (레이더/네트워크용)."""
    if cls.empty or membership.empty:
        if "pathway_id" not in cls.columns:
            cls["pathway_id"] = None
        return cls
    hub = (membership[membership["is_hub"]]
           .sort_values("is_hub", ascending=False)[["target_id", "pathway_id"]]
           .drop_duplicates("target_id"))
    any_p = membership[["target_id", "pathway_id"]].drop_duplicates("target_id")
    out = cls.merge(hub, on="target_id", how="left")
    out["pathway_id"] = out["pathway_id"].fillna(
        out["target_id"].map(dict(zip(any_p["target_id"], any_p["pathway_id"])))
    )
    return out
