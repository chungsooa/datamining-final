"""분자-경로-AOP 연결 네트워크 구축.

레이어 구조 (좌측 → 우측)
-------------------------
    [화합물 Mixture] → [타겟 단백질/유전자] → [Pathway] → [Key Event] → [Adverse Outcome]

엣지 종류
---------
- compound --targets--> target   : ChEMBL 활성 (색 = evidence_state, 굵기 = pAC50)
- target --member_of--> pathway  : KEGG/Reactome 소속
- target --regulates--> target   : 내부 활성/억제 (OmniPath/DoRothEA)
- pathway --drives--> event      : AOP KE 단계
- event --leads_to--> AO         : AOP 최종 결과 (신경독성)

각 엣지는 confidence 를 갖고, AOP 전체 WoE(Weight of Evidence)는 경로상
최소 엣지 신뢰도와 누적 곱을 함께 보고한다.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import (
    INTERACTION_COLORS,
    INTERACTION_STYLES,
    THRESHOLDS,
    EdgeStatus,
    EvidenceState,
    InteractionType,
    NodeType,
    Thresholds,
)


# --------------------------------------------------------------------------- #
# 노드 테이블
# --------------------------------------------------------------------------- #
def build_nodes(
    classified: pd.DataFrame,
    targets: pd.DataFrame,
    pathways: pd.DataFrame,
    aop_elements: pd.DataFrame,
) -> pd.DataFrame:
    """4개 레이어의 노드를 하나의 테이블로."""
    rows: list[dict] = []

    best = classified.groupby("target_id")["optimal_pac50"].max()
    for r in classified.itertuples(index=False):
        rows.append({
            "node_id": f"c::{r.compound_id}", "layer": "compound", "label": r.compound_id,
            "state": r.evidence_state, "pac50": r.optimal_pac50, "confidence": r.confidence,
        })
    for r in targets.itertuples(index=False):
        pac = best.get(r.target_id, np.nan)
        meta = _target_meta(targets).get(r.target_id, {})
        rows.append({
            "node_id": _tn(r.target_id, meta), "layer": "target", "label": r.gene_symbol,
            "state": EvidenceState.ACTIVE.value if np.isfinite(pac) else EvidenceState.MISSING.value,
            "pac50": pac, "confidence": 1.0,
            "family": r.family, "protein_class": r.protein_class,
            "is_neuro_relevant": r.is_neuro_relevant,
            # --- 신원/층 (W5-1 s3, s9) -----------------------------------
            "node_type": meta.get("node_type", NodeType.PROTEIN.value),
            "uniprot_accession": meta.get("uniprot", ""),
            "identity_resolved": not str(meta.get("uniprot", "")).startswith("SYM::"),
        })
    for r in pathways.itertuples(index=False):
        rows.append({"node_id": f"p::{r.pathway_id}", "layer": "pathway", "label": r.pathway_name,
                     "state": EvidenceState.ACTIVE.value, "pac50": np.nan, "confidence": 0.8,
                     "node_type": NodeType.PATHWAY.value})
    for r in aop_elements.itertuples(index=False):
        conf = _ao_evidence_confidence(r.assays_evidence)
        # AO 는 최종 결과이므로 별도 레이어에 둔다 (KE 와 섞으면 의미가 흐려짐)
        layer = "ao" if str(r.step_type) == "AO" else "event"
        rows.append({"node_id": f"e::{r.aop_id}::{r.step_type}::{r.step_label}", "layer": layer,
                     "label": r.step_label, "state": EvidenceState.ACTIVE.value,
                     "pac50": np.nan, "confidence": conf, "aop_id": r.aop_id,
                     "step_type": r.step_type})

    out = pd.DataFrame(rows).drop_duplicates(subset=["node_id"]).reset_index(drop=True)
    return out


_AOP_CONF = {"QAR": 0.9, "Wehi-KE": 0.8, "NR-KE": 0.6, "Expert": 0.4, "Modelling": 0.7}


def _ao_evidence_confidence(label: str) -> float:
    return _AOP_CONF.get(str(label), 0.5)


# --------------------------------------------------------------------------- #
# 엣지 테이블
# --------------------------------------------------------------------------- #
def build_edges(
    classified: pd.DataFrame,
    interactions: pd.DataFrame,
    membership: pd.DataFrame,
    aop_elements: pd.DataFrame,
    thr: Thresholds = THRESHOLDS,
    aop_topology: str = "parallel",
    targets: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """엣지 테이블 구축.

    aop_topology : "parallel" (기본) | "chain"
        AOP 내부 KE 연결 방식. build_edges() 하단 주석 참조.
    """
    edges: list[dict] = []

    # 1) 화합물 -> 타겟 (활성)
    tgt_meta = _target_meta(targets)
    for r in classified.itertuples(index=False):
        if r.evidence_state not in (EvidenceState.ACTIVE, EvidenceState.WEAK):
            continue
        if r.confidence < thr.min_edge_confidence:
            continue
        strength = float(np.clip((r.optimal_pac50 or 0) / 9.0, 0, 1))
        meta = tgt_meta.get(r.target_id, {})
        edges.append({
            "source": f"c::{r.compound_id}", "target": _tn(r.target_id, meta),
            "edge_type": "binds", "weight": strength, "confidence": float(r.confidence),
            "evidence": f"{r.evidence_state} pAC50={r.optimal_pac50:.2f}",
            # --- provenance (W5-1 s3) -----------------------------------
            "source_id": (r.best_assay_id or ""),
            "species": meta.get("species", "Homo sapiens"),
            "dose": None, "timepoint": None,
            "evidence_status": "supported" if r.method == "hill_fit" else "inferred",
            "node_type": meta.get("node_type", NodeType.PROTEIN.value),
        })

    # 2) 타겟 -> Pathway  (소속 ≠ 상호작용)
    for r in membership.itertuples(index=False):
        meta = tgt_meta.get(r.target_id, {})
        edges.append({
            "source": _tn(r.target_id, meta), "target": f"p::{r.pathway_id}",
            "edge_type": "member_of", "weight": 1.0 if r.is_hub else 0.6,
            "confidence": 0.9 if r.is_hub else 0.75,
            "evidence": "KEGG/Reactome" + (" (hub)" if r.is_hub else ""),
            "source_id": "KEGG", "species": "Homo sapiens",
            "dose": None, "timepoint": None,
            "evidence_status": "supported",
            "node_type": meta.get("node_type", NodeType.PROTEIN.value),
        })

    # 3) 타겟 -> 타겟 (활성/억제). 발현 레벨 관계는 gene 노드로 분리한다.
    for r in interactions.itertuples(index=False):
        conf = float(r.confidence_raw)
        if conf < thr.min_edge_confidence:
            continue
        raw = str(r.interaction)
        layer = str(getattr(r, "node_type", "") or "") or _layer_from_interaction(raw)
        # W5-1 s11: 'increases/decreases/affects_expression' 는 유전자 발현 관계.
        # 단백질 노드에 binds/activates 로 붙이면 안 된다.
        expr = raw.endswith("_expression") or raw in (
            "affects_expression", "increases_expression", "decreases_expression")
        if expr:
            layer = NodeType.GENE.value
            etype, node_prefix = "affects_expression", "g::"
        else:
            it = _coerce_interaction(raw)
            etype, node_prefix = it.value, "t::"
        smeta = tgt_meta.get(r.source_id, {})
        tmeta = tgt_meta.get(r.target_id, {})
        edges.append({
            "source": f"{node_prefix}{r.source_id}", "target": f"{node_prefix}{r.target_id}",
            "edge_type": etype,
            "weight": float(np.clip(r.n_publications / 50.0, 0.2, 1.0)),
            "confidence": conf,
            "evidence": f"{r.evidence_level} (n={r.n_publications})",
            "source_id": str(getattr(r, "source_id_ref", "") or getattr(r, "source_db", "") or ""),
            "species": str(getattr(r, "source_id_ref", "") and "" or "Homo sapiens"),
            "dose": None, "timepoint": None,
            "evidence_status": str(getattr(r, "evidence_status", "supported") or "supported"),
            "node_type": layer,
        })

    # 4) Pathway -> Key Event -> AO
    #
    #    AOP 내부 위상(topology)을 명시적으로 선택해야 한다.
    #    - "parallel" (기본): MIE -> 각 KE, 각 KE -> AO.
    #      KE 는 서로 병렬이며 AO 로 수렴한다. AOP 도식의 표준 표현이고,
    #      "어떤 KE 하나만 확인되어도 AO 경로가 성립" 이라는 사실과 일치한다.
    #    - "chain": KE 를 순차 인과로 연결. 오직 AOP 저자가 실제로 순서를
    #      근거로 제시했을 때만 사용한다. 단일 경로로 만들면 다른 KE 를
    #      통과했다고 오인해 "강한 경로"가 부풀려진다.
    topology = aop_topology if aop_topology in ("parallel", "chain") else "parallel"

    for aop_id, g in aop_elements.groupby("aop_id"):
        order = {"MIE": 0, "KE": 1, "AO": 2}
        g = g.assign(_o=g["step_type"].map(order).fillna(1)).sort_values("_o")

        node_of: dict[str, str] = {}
        for _, r in g.iterrows():
            node = f"e::{r['aop_id']}::{r['step_type']}::{r['step_label']}"
            node_of[r["step_label"]] = node
            pw = r.get("pathway_id")
            if pw is not None and str(pw) not in ("", "nan"):
                edges.append({"source": f"p::{pw}", "target": node,
                              "edge_type": "member_of", "weight": 0.9, "confidence": 0.85,
                              "evidence": "AOP mapping", "source_id": f"AOPWIKI::{aop_id}",
                              "species": str(r.get("domain_of_evidence") or ""),
                              "dose": None,
                              "timepoint": str(r.get("temporal_requirement") or ""),
                              "evidence_status": "supported",
                              "node_type": NodeType.EVENT.value})

        mies = [n for lab, n in node_of.items() if lab.startswith("MIE")]
        kes = [n for lab, n in node_of.items() if lab.startswith("KE")]
        aos = [n for lab, n in node_of.items() if lab.startswith("AO")]

        # AOP 내부 인과는 저자의 주장(inferred)이며 관측이 아니다.
        # W5-1 s12: "An AOP does not prove your pair triggers it."
        def _aop_edge(s, t, ev_label, weight):
            conf = _ao_evidence_confidence(_evidence_of(g, t))
            ev = _evidence_of(g, t)
            # 근거 등급이 낮으면 '근거 없음'으로 표시해 점선 렌더링 대상이 되게 한다
            status = "supported" if conf >= 0.75 else ("inferred" if conf >= 0.5 else "no_evidence")
            return {"source": s, "target": t, "edge_type": "leads_to",
                    "weight": weight, "confidence": conf,
                    "evidence": f"AOP ({ev})", "source_id": f"AOPWIKI::{aop_id}",
                    "species": "Homo sapiens", "dose": None, "timepoint": None,
                    "evidence_status": status, "node_type": NodeType.EVENT.value}

        if topology == "chain":
            seq = mies + kes + aos
            for s, t in zip(seq, seq[1:]):
                edges.append(_aop_edge(s, t, _evidence_of(g, t), 0.7))
        else:
            for m in mies:
                for k in kes:
                    edges.append(_aop_edge(m, k, _evidence_of(g, k), 0.7))
            for k in kes:
                for a in aos:
                    edges.append(_aop_edge(k, a, _evidence_of(g, a), 0.8))

    out = pd.DataFrame(edges)
    for c in ("source_id", "species", "dose", "timepoint", "evidence_status", "node_type"):
        if c not in out.columns:
            out[c] = None
    # W5-1 s3: "Unsupported step? Draw a dashed gap - not a confirmed mechanism."
    out["edge_status"] = out["evidence_status"].fillna("supported")
    out["is_dashed"] = out["edge_status"].eq(EdgeStatus.NO_EVIDENCE.value)
    out = out.drop_duplicates(subset=["source", "target", "edge_type"])
    return out.reset_index(drop=True)


def _target_meta(targets: pd.DataFrame) -> dict[str, dict]:
    """target_id -> {node_type, uniprot, is_reviewed, species}.

    W5-1 s9: 심볼이 아니라 accession 으로 신원을 고정한다.
    W5-1 s3: 유전자/단백질 층을 구분한다.
    """
    out: dict[str, dict] = {}
    if targets is None or targets.empty:
        return out
    for r in targets.itertuples(index=False):
        acc = str(getattr(r, "uniprot_accession", "") or "")
        if acc in ("", "None", "nan"):
            acc = f"SYM::{r.target_id}"        # 미해결: 심볼은 신원이 아님을 명시
        out[r.target_id] = {
            "node_type": str(getattr(r, "node_type", "") or NodeType.PROTEIN.value),
            "uniprot": acc,
            "is_reviewed": bool(getattr(r, "is_reviewed", True)),
            "species": "Homo sapiens",
        }
    return out


def _tn(target_id: str, meta: dict) -> str:
    """타겟 노드 id. 층에 따라 접두어를 바꾼다 (유전자/단백질 분리)."""
    layer = (meta or {}).get("node_type", NodeType.PROTEIN.value)
    prefix = {"gene": "g::", "phosphosite": "ph::"}.get(layer, "t::")
    return f"{prefix}{target_id}"


def _layer_from_interaction(relation: str) -> str:
    """관계 문자열에서 대상 층을 추정."""
    r = str(relation).lower()
    if r.endswith("_expression") or "expression" in r or "transcript" in r:
        return NodeType.GENE.value
    if "phosph" in r:
        return NodeType.PHOSPHOSITE.value
    return NodeType.PROTEIN.value


def _evidence_of(aop_elements: pd.DataFrame, node_id: str) -> str:
    """'e::<aop>::<type>::<label>' -> 해당 단계의 assays_evidence."""
    label = node_id.split("::")[-1]
    row = aop_elements[aop_elements["step_label"] == label]
    return str(row["assays_evidence"].iloc[0]) if len(row) else "Expert"


def _coerce_interaction(v) -> InteractionType:
    try:
        return InteractionType(str(v).lower())
    except ValueError:
        return InteractionType.UNKNOWN


# --------------------------------------------------------------------------- #
# 경로 탐색 및 WoE
# --------------------------------------------------------------------------- #
def trace_pathways_to_ao(
    edges: pd.DataFrame,
    nodes: pd.DataFrame | None = None,
    min_conf: float = 0.15,
    max_hops: int = 10,
    skip_mie: bool = True,
) -> pd.DataFrame:
    """화합물 → 타겟 → pathway → KE → AO 모든 경로를 열거하고 WoE를 붙인다.

    경로 신뢰도 두 지표를 함께 반환:
    - ``woe_product`` : 경로 전체 누적곱 (고해상 경로가 낮아지는 경향)
    - ``woe_weakest`` : 병목(bottleneck) 신뢰도 — AOP 논문 관행상 더 해석 가능
    """
    if edges.empty:
        return pd.DataFrame()

    # AO(신경독성 결과) 노드 집합: layer=='ao' 이거나 step_type=='AO'
    if nodes is not None and len(nodes):
        layer_of = dict(zip(nodes["node_id"], nodes["layer"]))
        ao_nodes = {n for n, l in layer_of.items() if l == "ao" or "::AO::" in n}
    else:
        layer_of, ao_nodes = {}, set()
    if not ao_nodes:
        ao_nodes = {n for n in set(edges["target"]) if "::AO::" in n}

    # MIE(직접 작용점) 노드는 경로의 중간 정점으로 사용하지 않는다.
    # 화합물 -> MIE -> KE 로 우회하면 화합물-타겟 엣지를 통과하지 않아
    # 타겟 활성 근거가 경로 신뢰도에 반영되지 않는다.
    mie_nodes = {n for n in set(edges["source"]) | set(edges["target"]) if "::MIE::" in n}
    blocked = mie_nodes if skip_mie else set()

    adj: dict[str, list[tuple[str, float, str, str]]] = {}
    for r in edges.itertuples(index=False):
        if r.confidence < min_conf:
            continue
        if r.target in blocked:
            continue
        adj.setdefault(r.source, []).append((r.target, r.confidence, r.edge_type, r.evidence))

    results: list[dict] = []

    for comp in sorted({s for s in adj if s.startswith("c::")}):
        for tgt, c1, t1, e1 in adj[comp]:
            for pw, c2, t2, e2 in adj.get(tgt, []):
                if not pw.startswith("p::"):
                    continue
                for ev, c3, t3, e3 in adj.get(pw, []):
                    # path 는 '노드 목록'이어야 한다. 여기서 엣지 종류를 넣으면
                    # 경로 문자열에 binds/member_of 같은 타입이 섞여出台한다.
                    stack = [(ev, c1 * c2 * c3, min(c1, c2, c3), [ev], [e1, e2, e3])]
                    while stack:
                        node, prod, weak, path, evs = stack.pop()
                        nxt = adj.get(node, [])
                        if not nxt:
                            if node in ao_nodes:
                                nodes_on_path = [comp, tgt, pw, *path]
                                # 경로에 포함된 Key Event 를 별도 컬럼으로 (AOP 도식 강조용)
                                kes = [n.split("::")[-1] for n in nodes_on_path
                                       if n.startswith("e::") and "::KE::" in n]
                                results.append({
                                    "compound_id": comp[3:],
                                    "aop_id": (node.split("::")[1] if "::" in node else None),
                                    "pathway_id": pw,
                                    "end_node": node,
                                    "path": " -> ".join(nodes_on_path),
                                    "key_events": ",".join(kes),
                                    "edge_types": ",".join(evs),
                                    "evidence": " | ".join(evs),
                                    "n_steps": len(nodes_on_path),
                                    "woe_product": float(prod), "woe_weakest": float(weak),
                                    # W5-1 s12: AOP 는 이 조합이 발동했다는 증거가 아니다.
                                    # 병목 신뢰도가 낮으면 '가설'로 강등한다.
                                    "claim_level": ("candidate" if weak >= 0.6 else "hypothesis"),
                                    "claim_gloss": ("타겟 활성 근거로 후보 경로"
                                                    if weak >= 0.6 else
                                                    "근거 병목이 약한 가설 경로 — 시험 대상"),
                                })
                            continue
                        # max_hops 는 전체 홉 수 기준. AOP 는 KE 체인이 길기
                        # 때문에(compound->target->pathway->KE->..->AO 7+ 단계)
                        # 작은 상한을 걸면 AO 에 도달하지 못한 채 잘려나간다.
                        for nn, c4, t4, e4 in nxt:
                            if nn in (comp, tgt, pw) or len(path) >= max_hops:
                                continue
                            stack.append((nn, prod * c4, min(weak, c4), path + [nn], evs + [e4]))

    out = pd.DataFrame(results)
    if out.empty:
        return out
    return out.sort_values(["woe_weakest", "woe_product"], ascending=False).reset_index(drop=True)


def layered_layout(
    nodes: pd.DataFrame,
    layers: list[str] | None = None,
    seed: int = 0,
    sub_columns_above: int = 12,
) -> dict[str, tuple[float, float]]:
    """레이어별 좌→우 배치.

    노드가 많은 레이어(타겟은 수십 개)는 한 열에 넣으면 라벨이 겹치고
    엣지를 구분할 수 없다. 그래서 ``sub_columns_above`` 개를 넘으면
    레이어 폭 안에서 2열(지그재그)로 펼쳐 가독성을 확보한다.
    """
    layers = layers or ["compound", "target", "pathway", "event", "ao"]
    pos: dict[str, tuple[float, float]] = {}
    rng = np.random.default_rng(seed)
    span = {"compound": 0.30, "target": 0.32, "pathway": 0.30, "event": 0.30, "ao": 0.30}

    for li, layer in enumerate(layers):
        ids = sorted(nodes.loc[nodes["layer"] == layer, "node_id"].tolist())
        if not ids:
            continue
        n = len(ids)
        span_w = span.get(layer, 0.3)
        offsets = [-span_w if i % 2 == 0 else span_w for i in range(n)]
        n = len(ids)
        if n > sub_columns_above:
            # 2열 지그재그. 각 열은 y 범위를 '독립적으로' 전부 사용해야 한다.
            # (열마다 별도 linspace 를 쓰면 첫째 열이 위쪽 절반만 차지한다)
            cols = np.array_split(np.arange(n), 2)
            n_rows = max(len(c) for c in cols)
            ys = np.linspace(1, -1, n_rows) if n_rows > 1 else np.array([0.0])
            for col_nodes in cols:
                for k, i in enumerate(col_nodes):
                    pos[ids[i]] = (float(li) + float(offsets[i]) + float(rng.normal(0, 0.010)),
                                   float(ys[k]))
        else:
            ys = np.linspace(1, -1, n) if n > 1 else np.array([0.0])
            for nid, y in zip(ids, ys):
                pos[nid] = (float(li) + float(rng.normal(0, 0.012)), float(y))
    return pos


def network_summary(nodes: pd.DataFrame, edges: pd.DataFrame) -> pd.DataFrame:
    """노드별 연결성 요약 (허브 타겟, 다중 화합물 타겟 등)."""
    deg = edges.groupby("target").size().rename("n_in")
    outd = edges.groupby("source").size().rename("n_out")
    n_comp = (edges[edges["source"].str.startswith("c::")]
              .assign(t=lambda d: d["target"].str.replace("t::", "", regex=False))
              .groupby("target").size().rename("n_compounds"))
    n_path = (edges[edges["source"].str.startswith("t::") & edges["target"].str.startswith("p::")]
              .groupby("source").size().rename("n_pathways"))
    out = nodes.set_index("node_id").join([deg, outd, n_comp, n_path]).fillna(0)
    out["degree"] = out.get("n_in", 0) + out.get("n_out", 0)
    return out.reset_index()
