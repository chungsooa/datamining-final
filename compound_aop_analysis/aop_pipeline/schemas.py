"""데이터 계약(Schema) — 각 테이블의 필수 컬럼과 규칙.

설계 원칙
----------
1. **장(long) 포맷**: 모든 측정/관계는 (subject_id, timepoint) 또는
   (compound_id, target_id) 키로 펼친다. wide 매트릭스는 파이프라인 입구에서만 허용.
2. **전후 비교(paired)**: 정상/환자 대조가 아니라 동일 개체의
   `pre` vs `post` 노출 비교를 1차 설계로 삼는다.
3. **부재는 명시**: 결측은 NaN이 아니라 `EvidenceState.MISSING` 또는
   `assay_id is null` 로 표현해 "미검출"과 "음성"을 구분한다.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

# --------------------------------------------------------------------------- #
# Table 1. 화합물 (Mixture panel)
# --------------------------------------------------------------------------- #
COMPOUND_COLS = [
    "compound_id",       # 내부 ID (예: "CPD-017")
    "case_id",           # 워크북 케이스/제품 행. 역할은 이 행의 속성이다
    "name",              # IUPAC 또는 상표명
    "role",              # "active" | "additive" | "vehicle"  (행 단위!)
    "cas_number",
    "chembl_id",         # 해석된 ChEMBL ID (없으면 NaN — 부재 뜻 아님)
    "pubchem_cid",
    "inchi_key",
    "molar_mass",
    "logp",
    "nominal_dose_uM",   # 혼합물 내 개별 성분 투여 농도
    "dose_fraction",     # 총량 대비 비율, 0~1, 합=1
    "is_neurotoxic_flag",  # 알려진 신경독성 여부 (외부 지식 기반)
]

# --------------------------------------------------------------------------- #
# Table 2. Bioactivity (ChEMBL 유사)
# --------------------------------------------------------------------------- #
BIOACTIVITY_COLS = [
    "assay_id",
    "compound_id",
    "target_id",         # UniProt 또는 HGNC 심볼
    "target_type",       # "protein" | "gene"
    "standard_type",     # IC50 / EC50 / Ki / Kd / % Inhibition / AC50 ...
    "standard_value",    # nM 단위로 정규화
    "standard_units",    # "nM"
    "standard_relation", # "=" / ">" / "<"
    "activity_comment",  # "Not Active" / "Active" / ""
    "assay_chembl_id",
    "target_chembl_id",
    "assay_type",        # "B" binding / "F" functional / "T" toxicity
    "assay_organism",
    "relationship_score",
    "pchembl_value",     # 원본 존재 시 그대로 (없으면 NaN)
    "target_tax_id",
    "bao_label",         # BAO assay ontology (근거 분류용)
]

# --------------------------------------------------------------------------- #
# Table 3. Target annotation
# --------------------------------------------------------------------------- #
TARGET_COLS = [
    "target_id",
    "gene_symbol",
    # --- 신원 (W5-1 s9: 심볼은 단백질 신원이 아니다) -----------------------
    "uniprot_accession",   # P00533 형태. reviewed/ortholog 구분의 근거
    "node_type",           # gene | protein | phosphosite
    "is_reviewed",         # UniProt reviewed 여부
    # ---------------------------------------------------------------
    "protein_class",     # "kinase" | "receptor" | "oxidoreductase" | ...
    "family",            # EGFR / MAPK / PI3K-AKT ...
    "is_neuro_relevant", # 신경계 관련 표적 여부
    "nervous_expression",  # 0~1, 뇌/신경 조직 발현 비율
]

# --------------------------------------------------------------------------- #
# Table 4. Pathway membership + 내부 간 관계 (KEGG / Reactome / OmniPath)
# --------------------------------------------------------------------------- #
PATHWAY_COLS = ["pathway_id", "pathway_name", "category", "source"]  # KEGG/Reactome
PATHWAY_MEMBERSHIP_COLS = ["target_id", "pathway_id", "is_hub", "direction_in_pathway"]
#: 내부 target -> target 활성/억제 관계 (OmniPath/DoRothEA 스타일)
INTERACTION_COLS = [
    "source_id",        #上游 target
    "target_id",        #下游 target
    "interaction",      # InteractionType
    "evidence_level",   # A/B/C 등
    "n_publications",
    "confidence_raw",   # 0~1 원시 신뢰도
    # --- 계층/출처 (W5-1 s3, s11) ---------------------------------------
    # CTD 같은 발현 레벨 관계를 단백질 관계로 승격하지 않기 위해 계층을 명시
    "node_type",        # 이 엣지가 말하는 대상의 층: gene | protein | phosphosite
    "source_db",        # ChEMBL / CTD / OmniPath / KEGG ...
    "source_id_ref",    # 원 레코드 식별자 (PMID 등)
    "evidence_status",  # supported | inferred | no_evidence
]

# --------------------------------------------------------------------------- #
# Table 5. 전후 생물학 측정 (multi-omics, paired)
# --------------------------------------------------------------------------- #
OMICS_COLS = [
    "subject_id",
    "timepoint",        # "pre" | "post" | "post_washout"
    "assay",            # "proteomics" | "transcriptomics" | "phosphoproteomics"
    "feature_id",       # target_id 또는 gene
    "feature_type",     # "protein" | "phosphosite" | "transcript"
    "value",            # 로그 변환 후 log2 발현량/강도
    "unit",
    "n_replicates",
    "qvalue",           # 검정 또는 FDR (없으면 NaN)
    "batch_id",
]

# --------------------------------------------------------------------------- #
# Table 6. AOP 정의 (Adverse Outcome Pathway)
# --------------------------------------------------------------------------- #
AOP_COLS = [
    "aop_id",
    "aop_name",
    "mke_id",           # MIKE/MIE ToxCast 용어
    "ke_id",            # Key Event
    "ao_id",            # Adverse Outcome
    "aop_wiki_link",
]
AOP_ELEMENT_COLS = [
    "aop_id",
    "step_type",        # "MIE" | "KE" | "AO"
    "step_label",       # 자유 텍스트
    "target_id",        # 연결 타겟 (KE 단계)
    "pathway_id",
    "assays_evidence",  # "QAR" | "Wehi-KE" | "NR-KE" | "Expert"
    "temporal_requirement",
    "dose_responsiveness",
    "domain_of_evidence",
]


# --------------------------------------------------------------------------- #
# 구조화된 레코드
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class TargetRef:
    target_id: str
    gene_symbol: str
    protein_class: str


def require_columns(df: pd.DataFrame, cols: list[str], name: str) -> None:
    """스키마 검증 — 없는 컬럼을 즉시 알려준다(조용한 오류 방지)."""
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"[{name}] 필수 컬럼 누락: {missing}\n현재 컬럼: {list(df.columns)}")


def validate(
    bioactivity: pd.DataFrame,
    interactions: pd.DataFrame,
    omics: pd.DataFrame,
    aop_elements: pd.DataFrame,
) -> None:
    """파이프라인 입구에서 1회 검증."""
    require_columns(bioactivity, BIOACTIVITY_COLS, "bioactivity")
    require_columns(interactions, INTERACTION_COLS, "interactions")
    require_columns(omics, OMICS_COLS, "omics")
    require_columns(aop_elements, AOP_ELEMENT_COLS, "aop_elements")

    if bioactivity.duplicated(["assay_id"]).any():
        raise ValueError("bioactivity: assay_id 중복 — assay_id는 고유해야 합니다.")

    bad = set(bioactivity["standard_units"].dropna().unique()) - {"nM", "uM", "µM", "uM/L"}
    if bad:
        raise ValueError(f"bioactivity: 지원하지 않는 단위 {bad} — nM으로 정규화 필요")

    if not {"pre", "post"} <= set(omics["timepoint"].dropna().unique()):
        raise ValueError("omics: 전후 비교이므로 timepoint에 'pre'와 'post'가 모두 필요합니다.")

    pair_n = omics.groupby(["subject_id", "feature_id", "assay"])["timepoint"].nunique()
    if (pair_n < 2).any():
        n_unpaired = int((pair_n < 2).sum())
        raise ValueError(
            f"omics: 짝이 없는 (subject, feature) 조합 {n_unpaired}건 — "
            "전후 비교는 동일 개체 데이터만 사용해야 합니다."
        )
