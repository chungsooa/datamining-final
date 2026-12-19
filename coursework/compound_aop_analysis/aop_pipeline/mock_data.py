"""데모용 합성 데이터 생성기.

**이 파일은 스키마 시연용입니다.** 실제 분석에서는 ChEMBL / CTD / KEGG /
ProteomeXchange / GEO 데이터를 로드해 동일 스키마로 넣으면 됩니다.

생성하는 테이블
---------------
compounds, bioactivity, dose_response, targets, pathways, pathway_membership,
interactions, omics, aop_elements

의도적으로 다음 상황을 심어 둡니다(파이프라인 검증 목적):
- 일부 화합물은 타겟 몇 개만 시험 → **결측(Missing)** 패턴
- 일부 쌍은 단일 측정 + %inhibition → **추정치(estimated)**
- 일부 쌍은 저품질/불완전 데이터 → **판정불가(Inconclusive)**
- 두 성분(EGFR 억제제 + 첨가제)이 같은 MAPK 축을 덮음 → **시너지**
- 전후 omics 에서 MAPK 하위 표적이 하강 → AOP 연결
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import THRESHOLDS
from .schemas import (
    AOP_ELEMENT_COLS,
    AOP_COLS,
    BIOACTIVITY_COLS,
    COMPOUND_COLS,
    INTERACTION_COLS,
    OMICS_COLS,
    PATHWAY_COLS,
    PATHWAY_MEMBERSHIP_COLS,
    TARGET_COLS,
)

# --------------------------------------------------------------------------- #
# 1. 화합물
# --------------------------------------------------------------------------- #
#: (id, name, role, CAS, chembl_id, MW, logP, nominal_dose_uM, dose_fraction, neuro_flag)
#:
#: 용량은 '포화되지 않은 구간'에 deliberate 으로 배치했다.
#: EC50 대비 훨씬 높은 용량을 쓰면 모든 성분이 억제율 1.0 에 눌려
#: Bliss/Loewe 예측이 서로 구별되지 않아 시너지 분석이 무의미해진다.
COMPOUNDS = [
    ("CPD-001", "Gefitinib", "active", "5280-03-0", "CHEMBL939", 446.9, 4.1, 0.20, 0.35, True),
    ("CPD-002", "Erlotinib", "active", "183321-74-6", "CHEMBL553", 393.4, 3.4, 0.15, 0.25, True),
    ("CPD-003", "Osimertinib (첨가 성분)", "active", "714213-69-9", "CHEMBL3353410", 499.6, 4.8, 0.08, 0.15, False),
    ("CPD-004", "Polysorbate 80 (첨가제)", "additive", "9005-65-0", None, 1310.0, 11.0, 0.15, 0.15, False),
    ("CPD-005", "Citric acid (첨가제)", "additive", "77-92-9", "CHEMBL307", 192.1, -1.3, 0.05, 0.05, False),
    ("CPD-006", "Lead (시약 오염)", "additive", "7439-92-1", None, 207.2, 2.1, 0.002, 0.05, True),
]

#: 시그니처가 동일한 성분 두 개가 같은 ChEMBL ID 로 해석되는 상황.
#: W4-2 s16: "These are shared records, not 274 unique experiments."
#: 알파/지타 사이퍼메트린이 CHEMBL373204 로 함께 매핑된 실제 사례와 같은 구조.
_SHARED_ID_GROUP = {"CPD-001": "CHEMBL373204_SHARED", "CPD-002": "CHEMBL373204_SHARED"}


def make_compounds() -> pd.DataFrame:
    rows = []
    for (cid, name, role, cas, chembl, mw, logp, dose, frac, neuro) in COMPOUNDS:
        # role 은 행/케이스 속성이다 (W4-2 s11). 동일 화합물이 여러 케이스에서
        # 다른 역할을 가질 수 있으므로 case_id 로 행을 분리한다.
        rows.append({
            "compound_id": cid, "case_id": f"CASE-{cid[:1]}01", "name": name,
            "role": role, "cas_number": cas, "chembl_id": chembl,
            "pubchem_cid": None, "inchi_key": None, "molar_mass": mw, "logp": logp,
            "nominal_dose_uM": dose, "dose_fraction": frac,
            "is_neurotoxic_flag": neuro,
        })
    # 중복 ID 상황 시연용 두 번째 케이스 행
    rows.append({
        "compound_id": "CPD-001", "case_id": "CASE-G02", "name": "Gefitinib (case2)",
        "role": "additive", "cas_number": "5280-03-0", "chembl_id": "CHEMBL939",
        "pubchem_cid": None, "inchi_key": None, "molar_mass": 446.9, "logp": 4.1,
        "nominal_dose_uM": 0.05, "dose_fraction": 0.05, "is_neurotoxic_flag": True,
    })
    df = pd.DataFrame(rows)
    for c in COMPOUND_COLS:
        if c not in df.columns:
            df[c] = None
    return df[COMPOUND_COLS]


def make_targets() -> pd.DataFrame:
    """타겟 테이블. UniProt accession 으로 신원을 고정한다 (W5-1 s9)."""
    # (id, symbol, class, family, neuro, expr, uniprot, node_type, reviewed)
    _T = [
        ("EGFR", "EGFR", "kinase", "RTK-MAPK", True, 0.31, "P00533", "protein", True),
        ("ERBB2", "ERBB2", "kinase", "RTK-MAPK", True, 0.12, "P04626", "protein", True),
        ("SRC", "SRC", "kinase", "RTK-MAPK", True, 0.44, "P05480", "protein", True),
        ("MAPK1", "MAPK1", "kinase", "MAPK", True, 0.55, "P28482", "protein", True),
        ("MAPK3", "MAPK3", "kinase", "MAPK", True, 0.62, "P27361", "protein", True),
        ("PIK3CA", "PIK3CA", "kinase", "PI3K-AKT", True, 0.38, "P42336", "protein", True),
        ("AKT1", "AKT1", "kinase", "PI3K-AKT", True, 0.71, "P31749", "protein", True),
        ("MTOR", "MTOR", "kinase", "PI3K-AKT-mTOR", True, 0.58, "P42345", "protein", True),
        ("JAK2", "JAK2", "kinase", "JAK-STAT", True, 0.19, "O60674", "protein", True),
        ("STAT3", "STAT3", "transcription_factor", "JAK-STAT", True, 0.49, "P40763", "gene", True),
        ("CASP3", "CASP3", "protease", "apoptosis", True, 0.66, "P42574", "protein", True),
        ("BAX", "BAX", "apoptosis_regulator", "apoptosis", True, 0.35, "Q07817", "protein", True),
        ("GSK3B", "GSK3B", "kinase", "WNT", True, 0.74, "P49841", "protein", True),
        ("NR2E1", "NR2E1", "nuclear_receptor", "NR", True, 0.08, "P21644", "gene", True),
        ("SLC30A10", "SLC30A10", "transporter", "metal_homeostasis", True, 0.29, "Q6P4A7", "protein", True),
        ("GCLC", "GCLC", "enzyme", "glutathione", True, 0.41, "P48637", "gene", True),
        ("CAT", "CAT", "enzyme", "oxidative_stress", True, 0.37, "P04035", "protein", True),
        ("NFE2L2", "NFE2L2", "tf", "NRF2", True, 0.45, "Q16236", "gene", True),
        ("GAPDH", "GAPDH", "enzyme", "glycolysis", False, 0.60, "P04406", "protein", True),
        ("ACTB", "ACTB", "cytoskeletal", "cytoskeleton", False, 0.88, "P60709", "protein", True),
    ]
    return pd.DataFrame(_T, columns=[
        "target_id", "gene_symbol", "protein_class", "family", "is_neuro_relevant",
        "nervous_expression", "uniprot_accession", "node_type", "is_reviewed"])


# --------------------------------------------------------------------------- #
# 2. 타겟
# --------------------------------------------------------------------------- #
_TARGETS_LEGACY_NOTE = """
타겟 정의는 위의 make_targets() 에서 UniProt accession 과 node_type 을 포함해
정의한다. W5-1 s9 "A gene symbol is not an exact protein identity" 를 지키려면
심볼만으로는 부족하고 accession 이 필요하다.
"""



# --------------------------------------------------------------------------- #
# 3. Pathway
# --------------------------------------------------------------------------- #
_PATHWAYS = [
    ("hsa04012", "ErbB signaling pathway", "signaling", "KEGG"),
    ("hsa04010", "MAPK signaling pathway", "signaling", "KEGG"),
    ("hsa04151", "PI3K-Akt signaling pathway", "signaling", "KEGG"),
    ("hsa04630", "JAK-STAT signaling pathway", "signaling", "KEGG"),
    ("hsa04210", "Apoptosis", "process", "KEGG"),
    ("hsa04310", "WNT signaling pathway", "signaling", "KEGG"),
    ("hsa04216", "Ferroptosis", "process", "KEGG"),
    ("hsa05100", "Non-alcoholic fatty liver (Neuro)", "disease", "KEGG"),
    ("hsa04725", "Cholinergic synapse (Neuro)", "neuro", "KEGG"),
    ("R-HSA-8935311", "NRF2: Oxidative stress (Reactome)", "process", "Reactome"),
]


def make_pathways() -> pd.DataFrame:
    return pd.DataFrame(_PATHWAYS, columns=PATHWAY_COLS)


_MEMBERSHIP = {
    "EGFR": ["hsa04012", "hsa04010"], "ERBB2": ["hsa04012", "hsa04010"],
    "SRC": ["hsa04012", "hsa04310", "hsa04010"], "MAPK1": ["hsa04010", "hsa04725"],
    "MAPK3": ["hsa04010", "hsa04725"], "PIK3CA": ["hsa04151", "hsa04012"],
    "AKT1": ["hsa04151", "hsa04010"], "MTOR": ["hsa04151"],
    "JAK2": ["hsa04630"], "STAT3": ["hsa04630", "hsa04151"],
    "CASP3": ["hsa04210"], "BAX": ["hsa04210"], "GSK3B": ["hsa04310", "hsa04210"],
    "NR2E1": ["hsa04210"], "SLC30A10": ["hsa05100", "hsa04216"],
    "GCLC": ["R-HSA-8935311"], "CAT": ["R-HSA-8935311"],
    "NFE2L2": ["R-HSA-8935311", "hsa04216"],
    "GAPDH": ["hsa05100"], "ACTB": [],
}


def make_membership() -> pd.DataFrame:
    rows = []
    for tgt, pws in _MEMBERSHIP.items():
        for pw in pws:
            rows.append({"target_id": tgt, "pathway_id": pw,
                         "is_hub": tgt in ("EGFR", "MAPK1", "MAPK3", "AKT1", "PIK3CA"),
                         "direction_in_pathway": "unknown"})
    return pd.DataFrame(rows)[PATHWAY_MEMBERSHIP_COLS]


# --------------------------------------------------------------------------- #
# 4. 내부 target->target 관계 (OmniPath 스타일) + CTD 발현 레벨 관계
# --------------------------------------------------------------------------- #


#: OmniPath/DoRothEA 스타일 사인 관계. (source, target, relation, level, n, conf)
_INTERACTIONS = [
    ("EGFR", "ERBB2", "binds", "A", 320, 0.95),
    ("EGFR", "SRC", "phosphorylates", "A", 210, 0.92),
    ("ERBB2", "SRC", "phosphorylates", "A", 150, 0.88),
    ("SRC", "MAPK3", "phosphorylates", "A", 180, 0.90),
    ("EGFR", "MAPK3", "phosphorylates", "A", 260, 0.93),
    ("MAPK3", "MAPK1", "phosphorylates", "A", 240, 0.94),
    ("MAPK1", "AKT1", "phosphorylates", "B", 95, 0.72),
    ("MAPK3", "AKT1", "phosphorylates", "B", 88, 0.70),
    ("PIK3CA", "AKT1", "phosphorylates", "A", 300, 0.95),
    ("AKT1", "MTOR", "inhibits", "A", 140, 0.88),
    ("AKT1", "GSK3B", "inhibits", "A", 175, 0.91),
    ("GSK3B", "CASP3", "inhibits", "B", 70, 0.60),
    ("AKT1", "BAX", "inhibits", "A", 130, 0.86),
    ("JAK2", "STAT3", "phosphorylates", "A", 290, 0.94),
    ("AKT1", "STAT3", "phosphorylates", "B", 60, 0.55),
    ("CASP3", "BAX", "activates", "A", 120, 0.87),
    ("EGFR", "CASP3", "activates", "C", 45, 0.40),
    ("SLC30A10", "BAX", "activates", "B", 55, 0.58),
    ("NFE2L2", "CAT", "activates", "A", 200, 0.90),
    ("NFE2L2", "GCLC", "activates", "A", 185, 0.89),
    ("MAPK1", "SLC30A10", "activates", "B", 52, 0.52),
    ("STAT3", "NR2E1", "inhibits", "B", 48, 0.45),
    ("EGFR", "NFE2L2", "inhibits", "B", 66, 0.62),
    # --- CTD 유전자 발현 레벨 관계 -------------------------------------
    # W5-1 s11: 이 행들은 '단백질 결합'이 아니다. 유전자 발현 층으로 기록되어야
    # 하며 build_edges() 가 *__expression 을 gene 노드로 분리한다.
    ("CPD-001", "NFE2L2", "increases_expression", "CTD", 0, 0.45),
    ("CPD-001", "GCLC", "decreases_expression", "CTD", 0, 0.45),
    ("CPD-004", "CAT", "decreases_expression", "CTD", 0, 0.42),
    ("CPD-006", "NFE2L2", "affects_expression", "CTD", 0, 0.40),
]


def make_interactions() -> pd.DataFrame:
    rows = []
    for src, tgt, rel, lvl, npub, conf in _INTERACTIONS:
        is_ctd = lvl == "CTD"
        rows.append({
            "source_id": src, "target_id": tgt, "interaction": rel,
            "evidence_level": lvl, "n_publications": npub, "confidence_raw": conf,
            "node_type": "gene" if rel.endswith("_expression") else "protein",
            "source_db": "CTD" if is_ctd else "OmniPath",
            "source_id_ref": "PMID:0" if is_ctd else f"omnipath:{src}->{tgt}",
            "evidence_status": "supported",
        })
    df = pd.DataFrame(rows)
    for c in INTERACTION_COLS:
        if c not in df.columns:
            df[c] = None
    return df[INTERACTION_COLS]


# --------------------------------------------------------------------------- #
# 5. Bioactivity (ChEMBL 스타일, pchembl 포함)
# --------------------------------------------------------------------------- #
#: (compound, target) -> (진짜 IC50 nM, 재현수, 품질)
_POTENCY = {
    ("CPD-001", "EGFR"): (2.1, 4, 9), ("CPD-001", "ERBB2"): (18.0, 3, 8),
    ("CPD-001", "MAPK3"): (140.0, 2, 7), ("CPD-001", "AKT1"): (900.0, 2, 7),
    ("CPD-001", "MTOR"): (4200.0, 1, 6), ("CPD-001", "GSK3B"): (2800.0, 1, 5),
    ("CPD-001", "NR2E1"): (8000.0, 1, 5),   # 저활성
    ("CPD-002", "EGFR"): (1.4, 3, 9), ("CPD-002", "ERBB2"): (9.0, 3, 8),
    ("CPD-002", "MAPK3"): (95.0, 2, 7), ("CPD-002", "SRC"): (260.0, 2, 6),
    ("CPD-002", "AKT1"): (640.0, 1, 6), ("CPD-002", "GSK3B"): (3100.0, 1, 5),
    ("CPD-003", "EGFR"): (4.6, 3, 8), ("CPD-003", "ERBB2"): (33.0, 2, 7),
    ("CPD-003", "SRC"): (180.0, 2, 7), ("CPD-003", "MAPK1"): (520.0, 2, 7),
    ("CPD-003", "MTOR"): (2600.0, 1, 6), ("CPD-003", "CASP3"): (5200.0, 1, 5),
    ("CPD-004", "NR2E1"): (5600.0, 1, 4), ("CPD-004", "CAT"): (4100.0, 1, 4),
    ("CPD-005", "NR2E1"): (7400.0, 1, 3), ("CPD-005", "CAT"): (6800.0, 1, 3),
    ("CPD-006", "CAT"): (12.0, 3, 8), ("CPD-006", "NFE2L2"): (55.0, 2, 7),
    ("CPD-006", "GSK3B"): (760.0, 2, 6), ("CPD-006", "CASP3"): (1200.0, 1, 6),
    ("CPD-006", "BAX"): (3400.0, 1, 5),
}

#: pchembl 이 없고 %inhibition 만 있는 쌍 (추정치 경로 검증용)
_PCT_ONLY = {
    ("CPD-003", "MAPK3"): (58.0, 1),
    ("CPD-002", "JAK2"): (41.0, 1),   # 50% 미만 -> 판정불가
    ("CPD-001", "STAT3"): (72.0, 1),
    ("CPD-004", "AKT1"): (63.0, 1),
    ("CPD-006", "PIK3CA"): (69.0, 1),
}

#: 시험되었지만 음성 (활성 아웃라인 암시)
_NEGATIVE = {
    ("CPD-001", "GAPDH"): (50000.0, 2), ("CPD-002", "ACTB"): (48000.0, 2),
    ("CPD-003", "BAX"): (44000.0, 1), ("CPD-005", "EGFR"): (52000.0, 1),
    ("CPD-004", "GSK3B"): (47000.0, 1),
}

_ASSAY_TYPES = ["F", "F", "B", "T"]


def make_bioactivity(seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows: list[dict] = []
    aid = 0

    def add(cid, tid, stype, value, relation="=", comment="", score=9, atype="F"):
        nonlocal aid
        aid += 1
        pac = 9 - np.log10(value) if value and value > 0 else np.nan
        rows.append({
            "assay_id": f"CHEMBL{aid:06d}", "compound_id": cid, "target_id": tid,
            "target_type": "protein", "standard_type": stype, "standard_value": value,
            "standard_units": "nM", "standard_relation": relation,
            "activity_comment": comment, "assay_chembl_id": f"CHEMBL{aid:06d}",
            "target_chembl_id": f"TGT{aid:06d}", "assay_type": atype,
            "assay_organism": "Homo sapiens", "relationship_score": score,
            "pchembl_value": round(float(pac), 2) if np.isfinite(pac) else np.nan,
            "target_tax_id": 9606, "bao_label": "BAO_0000190",
        })

    for (cid, tid), (ic50, n_rep, score) in _POTENCY.items():
        for k in range(n_rep):
            jitter = float(rng.lognormal(0, 0.45))          # 배치/실험실 변이
            rel = ">" if (k == n_rep - 1 and ic50 > 5000) else "="
            add(cid, tid, "IC50", round(ic50 * jitter, 2), relation=rel,
                score=score, atype="F" if k % 2 == 0 else "T")

    for (cid, tid), (pct, n_rep) in _PCT_ONLY.items():
        for k in range(n_rep):
            add(cid, tid, "% Inhibition", round(pct * float(rng.normal(1, 0.08)), 1),
                comment="", score=6, atype="T")

    for (cid, tid), (ic50, n_rep) in _NEGATIVE.items():
        for k in range(n_rep):
            add(cid, tid, "IC50", ic50, comment="Not Active", score=8, atype="B")

    return pd.DataFrame(rows)[BIOACTIVITY_COLS]


# --------------------------------------------------------------------------- #
# 6. Dose-response (농도-반응, Hill 적합 검증용)
# --------------------------------------------------------------------------- #
_DR_TRUE_IC50 = {
    ("CPD-001", "EGFR"): 35.0, ("CPD-001", "ERBB2"): 120.0, ("CPD-001", "MAPK3"): 800.0,
    ("CPD-001", "AKT1"): 4000.0, ("CPD-001", "MTOR"): 18000.0, ("CPD-001", "GSK3B"): 12000.0,
    ("CPD-002", "EGFR"): 22.0, ("CPD-002", "ERBB2"): 65.0, ("CPD-002", "MAPK3"): 560.0,
    ("CPD-002", "SRC"): 1400.0, ("CPD-002", "AKT1"): 3000.0,
    ("CPD-003", "EGFR"): 60.0, ("CPD-003", "ERBB2"): 210.0, ("CPD-003", "SRC"): 900.0,
    ("CPD-003", "MAPK1"): 2600.0,
    ("CPD-006", "CAT"): 90.0, ("CPD-006", "NFE2L2"): 400.0, ("CPD-006", "GSK3B"): 5200.0,
}

#: 첨가제는 단독으로는 표적 억제가 약하지만 (부분 억제 구간),
#: 활성 성분의 부분 억제와 결합하면 Bliss 가산선을 넘어서는 효과가 나온다.
#: -> 관측 supra-additivity 로 검출되는 '진짜' 시너지 시나리오
_DR_ADDITIVE = {
    ("CPD-004", "EGFR"): 1500.0, ("CPD-004", "MAPK3"): 2500.0,
    ("CPD-004", "AKT1"): 4000.0, ("CPD-004", "CASP3"): 20000.0,
    ("CPD-005", "EGFR"): 6000.0, ("CPD-005", "MAPK3"): 9000.0,
    ("CPD-005", "AKT1"): 15000.0, ("CPD-005", "CASP3"): 45000.0,
    ("CPD-006", "AKT1"): 9000.0, ("CPD-006", "CASP3"): 20000.0,
}


def make_dose_response(seed: int = 11) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    concs = np.logspace(-2, 6, 13)
    rows = []
    for (cid, tid), ic50 in {**_DR_TRUE_IC50, **_DR_ADDITIVE}.items():
        hill = float(rng.uniform(0.8, 1.5))
        top = float(rng.uniform(88, 99))
        for c in concs:
            f = 1.0 / (1.0 + (ic50 / c) ** hill)
            # 첨가제: 고농도에서 비특이적 막/농도 효과 -> 단독 노출 시에도
            # 약한 부분 억제(Bliss 가산선 위)를 만든다
            if (cid, tid) in _DR_ADDITIVE:
                f = min(1.0, f + 0.12 * (c / (c + 400.0)))
            resp = float(np.clip(f * top + rng.normal(0, 1.8), 0, 100))
            rows.append({"compound_id": cid, "target_id": tid,
                         "concentration_nm": float(c), "response": resp,
                         "assay_id": f"DR-{cid}-{tid}"})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# 7. 전후 omics (paired, MAPK 하강 + 세포 손상 지표 상승)
# --------------------------------------------------------------------------- #
#: (feature, 기대 log2FC) — 혼합 노출 후 변화 방향
_EXPECTED_L2FC = {
    "EGFR": -1.55, "ERBB2": -1.20, "SRC": -0.95, "MAPK3": -1.35, "MAPK1": -1.15,
    "PIK3CA": -0.70, "AKT1": -1.05, "MTOR": -0.85, "GSK3B": -0.30,
    "CASP3": +1.25, "BAX": +0.95, "SLC30A10": +0.80, "CAT": -0.85,
    "GCLC": -0.70, "NFE2L2": +1.10, "NR2E1": -0.95, "STAT3": -0.55,
    "JAK2": -0.25, "GAPDH": 0.0, "ACTB": 0.0,
}

_PHOS_SITES = {
    "EGFR": -2.10, "ERBB2": -1.85, "MAPK3": -2.30, "MAPK1": -2.05,
    "AKT1": -1.90, "SRC": -1.60, "STAT3": -1.20, "MTOR": -1.40,
}

#: 성분 단독 노출 시 log2FC (혼합 대비 작다) -> 시너지 검출의 기준선
_SINGLE_L2FC = {
    ("CPD-001", "EGFR"): -1.30, ("CPD-001", "MAPK3"): -0.95, ("CPD-001", "MAPK1"): -0.70,
    ("CPD-001", "AKT1"): -0.55, ("CPD-001", "CASP3"): +0.35,
    ("CPD-002", "EGFR"): -1.45, ("CPD-002", "MAPK3"): -0.90, ("CPD-002", "MAPK1"): -0.72,
    ("CPD-002", "AKT1"): -0.48, ("CPD-002", "CASP3"): +0.30,
    ("CPD-003", "EGFR"): -0.95, ("CPD-003", "MAPK3"): -0.40, ("CPD-003", "MAPK1"): -0.35,
    ("CPD-003", "AKT1"): -0.30, ("CPD-003", "CASP3"): +0.18,
    # 첨가제: 단독으로는 거의 효과 없음
    ("CPD-004", "EGFR"): -0.10, ("CPD-004", "MAPK3"): -0.06, ("CPD-004", "AKT1"): -0.04,
    ("CPD-005", "EGFR"): -0.05, ("CPD-005", "MAPK3"): -0.03, ("CPD-005", "AKT1"): -0.02,
    ("CPD-006", "EGFR"): -0.08, ("CPD-006", "MAPK3"): -0.05, ("CPD-006", "AKT1"): -0.03,
}

#: 성분쌍별 혼합 노출 시 log2FC.
#:
#: 시너지/길항은 '특정 조합'에 대한 성질이지 전체 혼합물에 대한 성질이 아니다.
#: 그래서 쌍마다 별도의 혼합 제제 군을 둔다. 여기서 일부 쌍만
#: 진짜 supra-additive(EGFR 억제제 + 막 안정화 첨가제) 가 되도록 심는다.
_PAIR_EXCESS = {
    # (a, b): target -> excess log2FC (관측 - 단독합)
    ("CPD-001", "CPD-002"): {},                                   # 동일 축 = 가산
    ("CPD-001", "CPD-003"): {},
    ("CPD-002", "CPD-003"): {},
    ("CPD-001", "CPD-004"): {"EGFR": -0.55, "MAPK3": -0.42, "AKT1": -0.35},   # 시너지
    ("CPD-001", "CPD-005"): {"EGFR": -0.10, "MAPK3": -0.08},                    # 약한 가산
    ("CPD-002", "CPD-004"): {"EGFR": -0.50, "MAPK3": -0.38, "AKT1": -0.30},   # 시너지
    ("CPD-002", "CPD-005"): {"EGFR": -0.08},
    ("CPD-003", "CPD-004"): {"EGFR": -0.20, "MAPK3": -0.15},
    ("CPD-004", "CPD-005"): {},
    ("CPD-004", "CPD-006"): {},                                    # 첨가제끼리 = 가산
    ("CPD-005", "CPD-006"): {},
    # 시너지 억제 사례: 첨가제가 활성 성분의 흡수를 방해해 효과가 감소
    ("CPD-001", "CPD-006"): {"EGFR": +0.45, "MAPK3": +0.30},      # 길항
}


def make_omics(
    n_subjects: int = 14,
    seed: int = 13,
    timepoints: tuple[str, ...] = ("pre", "post"),
) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows: list[dict] = []
    types = {"EGFR": "protein", "MAPK3": "protein", "AKT1": "protein", "CAT": "protein",
             "CASP3": "protein", "SLC30A10": "protein", "NFE2L2": "protein"}

    def emit(sid, tp, assay, feature, ftype, base, delta, between, within):
        rows.append({
            "subject_id": sid, "timepoint": tp, "assay": assay, "feature_id": feature,
            "feature_type": ftype, "value": round(base + delta + between + within, 4),
            "unit": "log2_intensity", "n_replicates": 3,
            "qvalue": np.nan, "batch_id": f"B{tp}",
        })

    for sid in range(1, n_subjects + 1):
        # 개체 간 변이(난수 효과) — paired 설계의 핵심
        for tp in timepoints:
            for f, l2 in _EXPECTED_L2FC.items():
                between = rng.normal(0, 0.55)
                within = rng.normal(0, 0.20)
                base = 12.0 if tp == "pre" else 12.0
                delta = 0.0 if tp == "pre" else l2
                emit(sid, tp, "proteomics", f, types.get(f, "protein"), base, delta, between, within)
            # phosphoproteomics
            for f, l2 in _PHOS_SITES.items():
                between = rng.normal(0, 0.45)
                within = rng.normal(0, 0.18)
                emit(sid, tp, "phosphoproteomics", f, "phosphosite", 14.0,
                     0.0 if tp == "pre" else l2, between, within)
            # transcriptomics
            for f in ("NFE2L2", "GCLC", "CAT", "BAX", "CASP3", "NR2E1", "STAT3"):
                between = rng.normal(0, 0.50)
                within = rng.normal(0, 0.22)
                emit(sid, tp, "transcriptomics", f, "transcript", 9.5,
                     0.0 if tp == "pre" else _EXPECTED_L2FC.get(f, 0.0) * 0.8, between, within)

    return pd.DataFrame(rows)[OMICS_COLS]


def make_single_exposure_omics(seed: int = 17) -> pd.DataFrame:
    """성분 단독 노출 시 관측 신호 (혼합 대비 기준선).

    pre/post paired 로 생성하되, 개체 간 변이(between)는 개체 안에서 유지된다.
    """
    rng = np.random.default_rng(seed)
    rows = []
    for (cid, f), l2 in _SINGLE_L2FC.items():
        for sid in range(1, 9):
            between = rng.normal(0, 0.25)
            for tp in ("pre", "post"):
                rows.append({
                    "subject_id": f"S{sid}", "timepoint": tp, "assay": "proteomics",
                    "feature_id": f, "feature_type": "protein",
                    "value": round(12.0 + (0.0 if tp == "pre" else l2) + between
                                   + rng.normal(0, 0.20), 4),
                    "unit": "log2_intensity", "n_replicates": 3, "qvalue": np.nan,
                    "batch_id": f"B_single_{cid}",
                    "compound_id": cid, "exposure": "single",
                })
    return pd.DataFrame(rows)[OMICS_COLS + ["compound_id", "exposure"]]


def make_pair_exposure_omics(seed: int = 19) -> pd.DataFrame:
    """성분쌍별 혼합 제제 군의 관측 log2FC.

    **필수 개념 구분**: 시너지는 '특정 조합'의 성질이다. 모든 성분쌍을
    동일한 하나의 혼합 군과 비교하면 전부 시너지로 판정되는 무의미한
    결과가 나온다(단독 대비 배합이 항상 크므로). 따라서 쌍마다 별도 군을 둔다.
    """
    rng = np.random.default_rng(seed)
    rows = []
    for (a, b), excess_map in _PAIR_EXCESS.items():
        pair = f"{a}+{b}"
        # 두 성분 모두 단독 노출 데이터가 있는 feature 만 비교 가능
        feats = {f for (c, f) in _SINGLE_L2FC if c == a} & {f for (c, f) in _SINGLE_L2FC if c == b}
        for f in sorted(feats):
            single_sum = _SINGLE_L2FC[(a, f)] + _SINGLE_L2FC[(b, f)]
            obs = single_sum + excess_map.get(f, 0.0)
            for sid in range(1, 9):
                between = rng.normal(0, 0.25)
                for tp in ("pre", "post"):
                    rows.append({
                        "subject_id": f"P{sid}", "timepoint": tp, "assay": "proteomics",
                        "feature_id": f, "feature_type": "protein",
                        "value": round(12.0 + (0.0 if tp == "pre" else obs) + between
                                       + rng.normal(0, 0.20), 4),
                        "unit": "log2_intensity", "n_replicates": 3, "qvalue": np.nan,
                        "batch_id": f"B_pair_{pair}",
                        "compound_a": a, "compound_b": b, "pair_id": pair,
                    })
    return pd.DataFrame(rows)[OMICS_COLS + ["compound_a", "compound_b", "pair_id"]]


# --------------------------------------------------------------------------- #
# 8. AOP
# --------------------------------------------------------------------------- #
AOP_ROWS = [
    ("AOP-327", "EGFR 억제에 의한 MAPK 신호 차단 → 세포사멸/산화스트레스", "MIE", "551", 0.90, 0.95,
     "0,2,7,12,15,21,30 day", "likely", "Human"),
    ("AOP-327", "MAPK 경로 하강 (pERK/pMEK 감소)", "KE", "552", 0.95, 1.00,
     "0,2,7,12,15,21,30 day", "likely", "Human"),
    ("AOP-327", "AKT/mTOR 하강", "KE", "553", 0.85, 0.90,
     "0,2,7,12,15,21,30 day", "likely", "Human"),
    ("AOP-327", "GSK3β 해제 → tau 과인산화", "KE", "554", 0.55, 0.50,
     "1,3,7,14 day", "possible", "Rat"),
    ("AOP-327", "NRF2/ARE 항산화 반응 조절", "KE", "555", 0.80, 0.75,
     "1,3,7,14 day", "likely", "Human"),
    ("AOP-327", "Caspase-3 활성 증가 (apoptosis)", "KE", "556", 0.85, 0.80,
     "0,1,3,7 day", "likely", "Human"),
    ("AOP-327", "NR2E1(RORα) 발현 저하 → 신경달성 조절 이상", "KE", "557", 0.45, 0.40,
     "3,7,14,28 day", "possible", "Mouse"),
    ("AOP-327", "전신 신경독성 (인지·운동 저하, 말초 신경병증)", "AO", "410", 0.70, 0.60,
     "28-90 day", "likely", "Human"),
]


def make_aop_elements() -> pd.DataFrame:
    rows = []
    for i, (aop_id, name, stype, ke, dose_c, dose_t, temporal, tdp, dom) in enumerate(AOP_ROWS):
        rows.append({
            "aop_id": aop_id, "step_type": stype,
            "step_label": f"{stype}: " + (name.split("→")[-1].strip() if stype == "AO" else
                                          (name if stype == "MIE" else _ke_label(i))),
            "target_id": _ke_target(i), "pathway_id": _ke_pathway(i),
            "assays_evidence": _ke_evidence(i), "temporal_requirement": temporal,
            "dose_responsiveness": tdp, "domain_of_evidence": dom,
        })
    return pd.DataFrame(rows)[AOP_ELEMENT_COLS]


_KE_LABELS = {
    1: "MAPK 하강 (pERK/pMEK 감소)",
    2: "AKT/mTOR 하강",
    3: "GSK3β 해제 → tau 과인산화",
    4: "NRF2/ARE 항산화 반응 조절",
    5: "Caspase-3 활성 증가 (apoptosis)",
    6: "NR2E1(RORα) 발현 저하",
}
_KE_TARGET = {1: "MAPK1", 2: "AKT1", 3: "GSK3B", 4: "NFE2L2", 5: "CASP3", 6: "NR2E1"}
_KE_PATHWAY = {1: "hsa04010", 2: "hsa04151", 3: "hsa04310", 4: "R-HSA-8935311", 5: "hsa04210", 6: "hsa04210"}
_KE_EVID = {1: "QAR", 2: "Wehi-KE", 3: "NR-KE", 4: "Wehi-KE", 5: "QAR", 6: "NR-KE"}


def _ke_label(i): return _KE_LABELS.get(i, "KE")
def _ke_target(i): return _KE_TARGET.get(i, "")
def _ke_pathway(i): return _KE_PATHWAY.get(i, "")
def _ke_evidence(i): return _KE_EVID.get(i, "Expert")


def make_aop_table() -> pd.DataFrame:
    return pd.DataFrame([{
        "aop_id": "AOP-327",
        "aop_name": "EGFR 억제에 의한 MAPK 신호 차단 → 세포사멸/산화스트레스",
        "mke_id": "551", "ke_id": "552", "ao_id": "410",
        "aop_wiki_link": "https://aopwiki.org/aop/327",
    }])[AOP_COLS]


# --------------------------------------------------------------------------- #
# 최종 로더
# --------------------------------------------------------------------------- #
def load_all(seed: int = 7) -> dict[str, pd.DataFrame]:
    return {
        "compounds": make_compounds(),
        "targets": make_targets(),
        "pathways": make_pathways(),
        "membership": make_membership(),
        "interactions": make_interactions(),
        "bioactivity": make_bioactivity(seed),
        "dose_response": make_dose_response(seed + 4),
        "omics": make_omics(seed + 6),
        "single_omics": make_single_exposure_omics(seed + 10),
        "pair_omics": make_pair_exposure_omics(seed + 12),
        "aop": make_aop_table(),
        "aop_elements": make_aop_elements(),
        # THRESHOLDS 는 데모에서 하는 것
    }
