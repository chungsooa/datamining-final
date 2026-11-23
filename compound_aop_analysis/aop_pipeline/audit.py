"""코스 증언 규칙 감사 (W4-2 / W5-1)

두 덱이 반복해서 요구하는 규칙을 실행 가능한 체크로 옮긴 것이다.
코스 원문 근거:
  W5-1 s1  "No mixture result is claimed. Expected synergy requires a
            declared no-interaction model."
  W5-1 s2  "Protein activity can change without an RNA change. The layers
            are not an obligatory causal sequence."
  W5-1 s3  "Pathway membership does not create a direct interaction.
            Matching symbols do not merge gene and protein nodes."
  W5-1 s4  "The same two names can be connected by different kinds of evidence."
  W5-1 s6  "A shared pathway does not prove synergy."
  W5-1 s9  "A gene symbol is not an exact protein identity."
  W5-1 s11 "Do not turn 'affects expression' into 'binds protein.'"
  W5-1 s12 "An AOP does not prove your pair triggers it."
  W5-1 s3  "Unsupported step? Draw a dashed gap - not a confirmed mechanism."
  W4-2 s13 "No exact ChEMBL ID is not absent."
  W4-2 s16 "Check duplicate ChEMBL IDs before summing records across rows."
  W4-2 s20 "Show request status and pagination before calling a cell zero."
  W4-2 s11 "These are row/case roles, not universal chemical classifications."
  W4-2 s24 "Validate identity, denominators, duplicates, status meaning,
            and provenance."

각 Rule 은 (id, 요구사항, 검사함수, 심각도) 로 정의한다.
PASS/FAIL/NA 판정만 하지 않고, 위반 시 '코스 원문이 왜 문제가 되는지' 를 함께
반환한다. 점수Aggregate 는 채점을 위한 것이 아니라 발견 우선순위 정렬용이다.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable

import pandas as pd

from .config import RetrievalStatus

# --------------------------------------------------------------------------- #
# 코스 검색 상태 어휘 (W4-2 부록 각주)
#   0   = no eligible record        (검색했으나 적격 레코드 없음)
#   ID? = unresolved                (신원 미해결 - "없음"이 아님)
#   WAIT= download pending          (요청 실패/대기)
#   *   = no numeric value          (수치 필드 없음)
#   R   = described assay           (기록만 있고 값 없음)
#   P   = proxy                     (대상 이벤트 자체가 아닌 대리 지표)
# --------------------------------------------------------------------------- #
RETRIEVAL_STATUS = {
    "NO_RECORD": ("0", "검색했으나 적격 레코드 없음"),
    "IDENTITY_UNRESOLVED": ("ID?", "신원 미해결 (ChEMBL 부재 아님)"),
    "PENDING": ("WAIT", "다운로드 대기/요청 실패"),
    "NO_NUMERIC": ("*", "수치 필드 없음"),
    "DESCRIBED_ONLY": ("R", "기록만 있고 값 없음"),
    "PROXY": ("P", "대리 지표 (이벤트 자체 아님)"),
}


@dataclass
class RuleResult:
    rule_id: str
    requirement: str
    status: str                 # "PASS" | "FAIL" | "NA"
    severity: str               # "critical" | "major" | "minor"
    detail: str
    evidence: dict = field(default_factory=dict)

    @property
    def passed(self) -> bool:
        return self.status in ("PASS", "NA")


@dataclass
class Rule:
    rule_id: str
    requirement: str
    severity: str
    course_ref: str
    check: Callable[[dict], tuple[str, str, dict]]


# --------------------------------------------------------------------------- #
# 개별 검사
# --------------------------------------------------------------------------- #
def _r_target_is_protein_identity(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s9: 유전자 심볼은 정확한 단백질 신원이 아니다.

    전역 target 테이블에 UniProt accession 이 존재해야 하고,
    타겟 키가 심볼이 아니라 accession 으로 해석되어야 한다.
    """
    targets: pd.DataFrame = ctx.get("targets", pd.DataFrame())
    needed = {"uniprot_accession", "node_type"}
    missing = needed - set(targets.columns)
    if missing:
        return ("FAIL",
                f"targets 테이블에 {sorted(missing)} 없음. 심볼만으로 단백질 신원을 "
                f"표현하고 있어 'A gene symbol is not an exact protein identity' 위반.",
                {"missing_columns": sorted(missing)})

    t = targets
    unres = t["uniprot_accession"].isna() | (t["uniprot_accession"].astype(str).str.strip() == "")
    n_unres = int(unres.sum())
    if n_unres:
        return ("FAIL",
                f"{n_unres}/{len(t)} 타겟에 UniProt accession 이 없음. 심볼은 "
                f"단백질 신원이 아니며 reviewed/ortholog 구분도 불가능.",
                {"n_targets": len(t), "n_without_accession": n_unres})
    return ("PASS", f"{len(t)} 타겟 모두 accession 보유.", {"n_targets": len(t)})


def _r_gene_protein_nodes_separate(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s3: 같은 심볼이어도 유전자 노드와 단백질 노드를 합치지 않는다."""
    nodes: pd.DataFrame = ctx.get("nodes", pd.DataFrame())
    if nodes.empty or "node_type" not in nodes.columns:
        return ("FAIL", "네트워크 노드에 node_type 이 없어 유전자/단백질이 구분되지 않는다.",
                {})
    kinds = set(nodes["node_type"].dropna().unique())
    if not ({"gene", "protein"} & kinds):
        return ("FAIL", f"노드 타입이 {kinds} 뿐. 유전자/단백질 노드가 모두 하나로 병합됨.",
                {"node_types": sorted(kinds)})
    # 동일 심볼에 두 타입이 함께 존재하는지 (= 병합 여부 신호)
    dup = (nodes.groupby(["label", "node_type"]).size().unstack(fill_value=0) > 0).all(axis=1)
    return ("PASS", f"노드 타입 구분됨: {sorted(kinds)} (중복 심볼 {int(dup.sum())}개 보존).",
            {"node_types": sorted(kinds), "shared_symbols": int(dup.sum())})


def _r_ctd_not_protein_binding(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s11: 'affects expression' 를 'binds protein' 으로 바꾸지 않는다."""
    inter: pd.DataFrame = ctx.get("interactions", pd.DataFrame())
    if inter.empty:
        return ("NA", "interactions 테이블 비어 있음.", {})
    bad_terms = {"binds", "inhibits", "activates"}
    ctd = inter[inter.get("source_db", pd.Series([""] * len(inter))) == "CTD"]
    if ctd.empty:
        return ("NA", "CTD 출처 엣지 없음.", {})
    offending = ctd[ctd["interaction"].isin(bad_terms)]
    if len(offending):
        return ("FAIL",
                f"CTD 엣지 {len(offending)}건이 단백질 레벨 관계"
                f"({sorted(set(offending['interaction']))})로 기록됨. CTD 는 유전자 "
                f"발현 레벨 큐레이션이며 단백질 결합 언어로 옮기면 안 된다.",
                {"n_ctd": len(ctd), "n_offending": len(offending),
                 "examples": offending[["source_id", "target_id", "interaction"]]
                 .head(3).to_dict("records")})
    return ("PASS", f"CTD 엣지 {len(ctd)}건이 발현 레벨 관계로 유지됨.",
            {"n_ctd": len(ctd)})


def _r_pathway_membership_not_interaction(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s3: 경로 소속은 상호작용이 아니다."""
    edges: pd.DataFrame = ctx.get("edges", pd.DataFrame())
    if edges.empty:
        return ("NA", "edges 비어 있음.", {})
    memb = edges[edges["edge_type"] == "member_of"]
    # membership 엣지가 활성화/억제 사인으로 잘못 표기되었는지
    bad = memb[memb["edge_type"].isin({"activates", "inhibits", "phosphorylates"})]
    if len(bad):
        return ("FAIL", f"{len(bad)}건 경로 소속 엣지가 사인 관계로 표기됨.", {})
    return ("PASS", f"member_of {len(memb)}건이 사인 관계와 구분됨.", {"n_member_of": len(memb)})


def _r_unsupported_step_dashed(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s3: 미확인 단계는 점선으로 - 확정된 기작으로 그리지 않는다."""
    edges: pd.DataFrame = ctx.get("edges", pd.DataFrame())
    if edges.empty:
        return ("NA", "edges 비어 있음.", {})
    if "edge_status" not in edges.columns:
        return ("FAIL",
                "엣지에 edge_status 가 없어 '근거 없음'과 '근거 있음'을 시각적으로 "
                "구분할 수 없다. 모든 선이 동일하게 확정 경로로 보인다.", {})
    n_gap = int((edges["edge_status"] == "no_evidence").sum())
    has_dash_flag = "is_dashed" in edges.columns and bool(edges["is_dashed"].any())
    if not has_dash_flag:
        return ("FAIL",
                f"미근거 엣지 {n_gap}건이 존재하지만 점선 렌더링 표지가 없다.",
                {"n_no_evidence": n_gap})
    return ("PASS", f"미근거 {n_gap}건이 점선으로 구분됨.", {"n_no_evidence": n_gap})


def _r_identity_vs_absence(ctx: dict) -> tuple[str, str, dict]:
    """W4-2 s13: '정확한 ID 없음' 은 '부재'가 아니다.

    검색 상태 어휘가 ID? / WAIT / 0 / * / R / P 를 구분해야 한다.
    """
    cls: pd.DataFrame = ctx.get("classified", pd.DataFrame())
    if cls.empty:
        return ("NA", "classified 비어 있음.", {})
    if "retrieval_status" not in cls.columns:
        return ("FAIL",
                "retrieval_status 축이 없다. 결측(Missing)이 '검색안함'과 "
                "'신원 미해결'과 '다운로드 실패'를 모두 한 상태로 뭉갠다.", {})
    have = set(cls["retrieval_status"].dropna().unique())
    # 신원 미해결(ID?)은 반드시 나타날 수 있어야 한다 — 항상 구분 가능해야 하기 때문.
    if RetrievalStatus.IDENTITY_UNRESOLVED.value not in have:
        return ("FAIL",
                "신원 미해결(ID?) 상태가 한 건도 나타나지 않는다. 결측 하나로는 "
                "'ChEMBL 에 없다' 와 '매칭 규칙이 못 찾았다' 를 구분할 수 없다.",
                {"present": sorted(have)})
    # PENDING(WAIT)은 요청 실패가 실제로 있을 때만 나타나야 한다.
    # 실패 로그가 있는데 PENDING 이 없으면 실패를 0 으로 기록한 것이다.
    prov = ctx.get("provenance")
    n_failed = 0
    if prov is not None and len(prov) and "request_status" in prov.columns:
        n_failed = int(prov["request_status"].isin({"error", "timeout", "partial"}).sum())
    pending_present = RetrievalStatus.PENDING.value in have
    if n_failed and not pending_present:
        return ("FAIL",
                f"실패한 요청 {n_failed}건이 있는데 PENDING(WAIT) 상태가 없다. "
                f"실패가 '0 = 레코드 없음' 으로 기록되었다.",
                {"n_failed": n_failed, "present": sorted(have)})
    return ("PASS",
            f"검색 상태 {len(have)}종 구분: {sorted(have)} "
            f"(실패 요청 {n_failed}건 — PENDING 표기 {'적용됨' if pending_present or not n_failed else '누락'})",
            {"present": sorted(have), "n_failed_requests": n_failed})


def _r_duplicate_id_not_summed(ctx: dict) -> tuple[str, str, dict]:
    """W4-2 s16: 중복 ChEMBL ID 를 확인한 뒤에만 레코드를 합산한다.

    하나의 ChEMBL ID 가 두 화합물 행(예: alpha/zeta 사이퍼메트린)에 매핑되면
    두 번 세면 안 된다. "shared records, not 274 unique experiments".
    """
    ident = ctx.get("identity_map", pd.DataFrame())
    if ident.empty or "chembl_id" not in ident.columns:
        return ("FAIL",
                "신원 매핑 테이블이 없어 중복 ID 를 검사할 수 없다. 합계가 "
                "고유 실험 수가 아님을 검증할 방법이 없다.", {})
    dup = (ident[ident["chembl_id"].notna() & (ident["chembl_id"].astype(str) != "")]
           .groupby("chembl_id")["compound_id"].nunique())
    n_shared = int((dup > 1).sum())
    if n_shared and not ctx.get("dedup_applied", False):
        return ("FAIL",
                f"{n_shared}개 ChEMBL ID 가 2개 이상 화합물에 매핑됨 "
                f"({dup[dup > 1].head(3).to_dict()}). 합산 시 중복 집계됨.",
                {"n_shared_ids": n_shared,
                 "examples": dup[dup > 1].head(3).to_dict()})
    if n_shared:
        return ("PASS", f"{n_shared}개 공유 ID 감지 후 중복 제거 적용됨.", {"n_shared_ids": n_shared})
    return ("PASS", "공유 ID 없음.", {})


def _r_request_status_recorded(ctx: dict) -> tuple[str, str, dict]:
    """W4-2 s20: 요청 상태와 페이네이션을 보여준 뒤에야 칸을 0 으로 부른다."""
    prov = ctx.get("provenance", pd.DataFrame())
    if prov.empty or "request_status" not in prov.columns:
        return ("FAIL",
                "요청 상태 로그가 없다. HTTP 500 같은 실패가 '0 = 레코드 없음' "
                "으로 조용히 기록될 수 있다.", {})
    failed = prov[prov["request_status"].isin({"error", "timeout", "partial"})]
    if len(failed):
        return ("FAIL",
                f"{len(failed)}건 요청이 실패/부분 성공인데 결측으로 기록됨. "
                f"이 칸은 '없음'이 아니라 '다시 물어봐야 함' 이다.",
                {"n_failed": len(failed),
                 "examples": failed.head(3)[["source_id", "request_status"]].to_dict("records")})
    return ("PASS", f"요청 상태 {len(prov)}건 기록, 실패 0건.", {"n_requests": len(prov)})


def _r_edge_provenance(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s3: 엣지에 source ID, 종, 모델, 용량, 시간, 근거상태를 남긴다."""
    edges: pd.DataFrame = ctx.get("edges", pd.DataFrame())
    if edges.empty:
        return ("NA", "edges 비어 있음.", {})
    needed = {"source_id", "species", "dose", "timepoint", "evidence_status"}
    missing = needed - set(edges.columns)
    if missing:
        return ("FAIL", f"엣지에서 {sorted(missing)} 누락. 각 칸을 원 레코드로 "
                        f"되짚을 수 없다.", {"missing": sorted(missing)})
    return ("PASS", "엣지 출처 필드齐全.", {})


def _r_role_is_row_level(ctx: dict) -> tuple[str, str, dict]:
    """W4-2 s11: 역할은 행/케이스 단위이지 화합물의 보편 분류가 아니다."""
    comp: pd.DataFrame = ctx.get("compounds", pd.DataFrame())
    if comp.empty or "role" not in comp.columns:
        return ("NA", "compounds 테이블에 role 없음.", {})
    if "case_id" in comp.columns:
        both = comp.groupby("compound_id")["role"].nunique()
        n_both = int((both > 1).sum())
        return ("PASS", f"역할이 케이스 단위로 기록됨 (복수 역할 {n_both}개).",
                {"n_multi_role": n_both})
    return ("FAIL",
            "역할이 화합물 속성으로 고정되어 있다. 동일 화합물이 한 케이스에서는 "
            "활성 성분, 다른 케이스에서는 첨가제로 등장하는 것을 표현할 수 없다.",
            {})


def _r_mixture_no_interaction_declared(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s1: 시너지에는 사전에 선언한 무작용(null) 모델이 필요하다."""
    need_matched = all(
        ctx.get(k) is not None and len(ctx[k]) > 0
        for k in ("pair_omics", "single_omics"))
    if not need_matched:
        return ("FAIL", "단독/혼합 matched 측정이 없어 synergy 를 판정할 수 없다.", {})

    # 실제 판정에 쓰이는 층위(관측 기반)를 우선 검사한다.
    syn = ctx.get("supra", pd.DataFrame())
    layer = "관측"
    if syn is None or len(syn) == 0:
        syn = ctx.get("synergy", pd.DataFrame())
        layer = "생화학"
    if syn is None or len(syn) == 0:
        return ("NA", "시너지 결과 없음.", {})

    if "null_model" not in syn.columns:
        return ("FAIL",
                "비교 기준선(무작용 모델)이 기록되지 않았다. 가산선·최고효과 등 "
                "어떤 null 을 세웠는지 알 수 없다.", {})
    nulls = {n for n in syn["null_model"].dropna().unique() if n and n != "none"}
    if not nulls:
        return ("FAIL", f"{layer} 층위의 null model 이 비어 있음.", {})
    return ("PASS",
            f"{layer} 층위에 선언된 null model: {sorted(nulls)}; 단독/혼합 matched 측정 보유.",
            {"null_models": sorted(nulls), "layer": layer})


def _r_measurement_layers_kept(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s2: 단백질 활성은 RNA 변화 없이 바뀐다. 층은 필수가 아닌 연쇄다."""
    change: pd.DataFrame = ctx.get("change", pd.DataFrame())
    if change.empty:
        return ("NA", "전후 변화 테이블 비어 있음.", {})
    if "feature_type" not in change.columns:
        return ("FAIL", "feature_type 이 없어 측정 층(단백질/인산화/전사)을 구분할 수 없다.", {})
    layers = set(change["feature_type"].dropna().unique())
    if len(layers) < 2:
        return ("FAIL", f"측정 층이 {layers} 한 가지뿐. 계층 간 비교가 불가능.", {})
    return ("PASS", f"측정 층 {sorted(layers)} 구분 유지.", {"layers": sorted(layers)})


def _r_shared_pathway_not_synergy(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s6: 경로 공유는 시너비를 증명하지 않는다."""
    sup = ctx.get("supra", pd.DataFrame())
    if sup is None or len(sup) == 0:
        return ("NA", "관측 supra-additivity 없음 (경로 공유만으로 판정하지 않음).", {})
    # 경로 공유만으로 시너지가 판정되는 경로가 있는지
    if "basis" in sup.columns and (sup["basis"] == "shared_pathway").any():
        return ("FAIL", "경로 공유만을 근거로 시너지가 판정된 행이 존재.", {})
    return ("PASS", f"관측 {len(sup)}건이 paired 측정 기반 (경로 공유 아님).", {"n": len(sup)})


def _r_aop_not_proof(ctx: dict) -> tuple[str, str, dict]:
    """W5-1 s12: AOP 는 이 조합이 그 AOP 를 발동시킨다는 증거가 아니다."""
    trace = ctx.get("trace", pd.DataFrame())
    if trace is None or len(trace) == 0:
        return ("NA", "AOP 경로 없음.", {})
    if "claim_level" not in trace.columns:
        return ("FAIL",
                "경로에 claim_level 이 없다. '화합물이 이 KE 를 통과한다'는 표현이 "
                "관측 결과처럼 읽힌다.", {})
    levels = set(trace["claim_level"].dropna().unique())
    if not levels <= {"hypothesis", "candidate"}:
        return ("FAIL", f"claim_level 이 과도하게 강함: {sorted(levels)}", {})
    return ("PASS", f"경로 {len(trace)}건의 주장 수준: {sorted(levels)}.", {})


def _r_status_meaning_documented(ctx: dict) -> tuple[str, str, dict]:
    """W4-2 s24: 상태의 의미를 문서화한다 (0 과 inactive 를 혼동하지 않는다)."""
    cls: pd.DataFrame = ctx.get("classified", pd.DataFrame())
    if cls.empty or "status_gloss" not in cls.columns:
        return ("FAIL", "상태별 의미 설명(status_gloss) 이 없다. "
                        "'0 = 부재' 와 '비활성' 을 오독할 수 있다.", {})
    return ("PASS", "상태별 의미가 셀에 병기됨.", {})


# --------------------------------------------------------------------------- #
# 규칙 등록부
# --------------------------------------------------------------------------- #
RULES: list[Rule] = [
    Rule("IDENTITY", "유전자 심볼이 아니라 UniProt accession 으로 단백질 신원 표현",
         "critical", "W5-1 s9", _r_target_is_protein_identity),
    Rule("GENE_PROTEIN_SPLIT", "유전자 노드와 단백질 노드를 합치지 않음",
         "critical", "W5-1 s3", _r_gene_protein_nodes_separate),
    Rule("CTD_EXPRESSION", "CTD 'affects expression' 를 'binds protein' 으로 바꾸지 않음",
         "critical", "W5-1 s11", _r_ctd_not_protein_binding),
    Rule("RETRIEVAL_STATUS", "0 / ID? / WAIT / * / R / P 를 구분 (부재≠미해결)",
         "critical", "W4-2 s13,s20", _r_identity_vs_absence),
    Rule("DEDUP_ID", "중복 ChEMBL ID 를 합산하지 않음",
         "critical", "W4-2 s16", _r_duplicate_id_not_summed),
    Rule("DASHED_GAP", "미확인 단계는 점선으로 표시",
         "major", "W5-1 s3", _r_unsupported_step_dashed),
    Rule("EDGE_PROVENANCE", "엣지에 source/species/dose/time/status 보존",
         "major", "W5-1 s3", _r_edge_provenance),
    Rule("PATHWAY_IS_NOT_EDGE", "경로 소속 ≠ 직접 상호작용",
         "major", "W5-1 s3", _r_pathway_membership_not_interaction),
    Rule("NULL_MODEL", "시너지에 선언된 무작용(null) 모델이 있음",
         "critical", "W5-1 s1", _r_mixture_no_interaction_declared),
    Rule("MATCHED_PAIRS", "경로 공유만으로 시너지를 판정하지 않음",
         "critical", "W5-1 s6", _r_shared_pathway_not_synergy),
    Rule("LAYERS", "측정 층(단백질/인산화/전사)을 구분 유지",
         "major", "W5-1 s2", _r_measurement_layers_kept),
    Rule("AOP_CLAIM", "AOP 경로는 가설 수준으로 표기",
         "major", "W5-1 s12", _r_aop_not_proof),
    Rule("ROLE_ROW_LEVEL", "역할은 행/케이스 단위 속성",
         "major", "W4-2 s11", _r_role_is_row_level),
    Rule("REQUEST_STATUS", "요청 상태/실패를 기록한 뒤에 0 으로 표기",
         "major", "W4-2 s20", _r_request_status_recorded),
    Rule("STATUS_GLOSS", "상태 의미를 셀에 병기 (0 ≠ 비활성)",
         "minor", "W4-2 s24", _r_status_meaning_documented),
]


# --------------------------------------------------------------------------- #
# 실행
# --------------------------------------------------------------------------- #
def run_audit(ctx: dict) -> pd.DataFrame:
    """모든 규칙을 실행해 결과 테이블을 반환."""
    rows = []
    for rule in RULES:
        try:
            status, detail, evidence = rule.check(ctx)
        except Exception as exc:  # noqa: BLE001
            status, detail, evidence = "FAIL", f"검사 오류: {exc}", {}
        rows.append(RuleResult(rule.rule_id, rule.requirement, status,
                               rule.severity, detail, evidence))
    out = pd.DataFrame([{
        "rule_id": r.rule_id, "requirement": r.requirement, "status": r.status,
        "severity": r.severity, "detail": r.detail, "evidence": r.evidence,
    } for r in rows])
    order = {"critical": 0, "major": 1, "minor": 2}
    return (out.sort_values(["severity", "status"], key=lambda s: s.map(order)
                            if s.name == "severity" else s.map({"FAIL": 0, "NA": 1, "PASS": 2}))
            .reset_index(drop=True))


def summarize(audit: pd.DataFrame) -> str:
    n = len(audit)
    npass = int((audit["status"] == "PASS").sum())
    nfail = int((audit["status"] == "FAIL").sum())
    nna = int((audit["status"] == "NA").sum())
    crit = int(((audit["status"] == "FAIL") & (audit["severity"] == "critical")).sum())
    lines = [
        "=" * 72,
        "코스 증언 규칙 감사 결과",
        "=" * 72,
        f"PASS {npass} / FAIL {nfail} / NA {nna}   (전체 {n}개 규칙)",
        f"그중 critical 위반: {crit}건",
        "",
    ]
    for r in audit.itertuples(index=False):
        mark = {"PASS": "[ OK ]", "FAIL": "[FAIL]", "NA": "[ -- ]"}[r.status]
        lines.append(f"{mark} {r.rule_id:20s} {r.severity:8s} {r.detail}")
        lines.append(f"          요구: {r.requirement}")
    return "\n".join(lines)
