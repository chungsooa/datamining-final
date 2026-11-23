"""전역 설정 및 증거 상태(Evidence State) 정의.

이 모듈은 파이프라인 전체에서 공유하는 임계값과 열거형만 정의한다.
-science panel: pAC50 = -log10(AC50[M]) = 9 - log10(AC50[nM])
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum

# --------------------------------------------------------------------------- #
# 증거 상태 (Evidence State)
# --------------------------------------------------------------------------- #
class EvidenceState(str, Enum):
    """화합물-타겟 간 관계의 데이터 가용 상태.

    단순 hit/miss 이진이 아니라, "얼마나 강한가 / 얼마나 믿을 수 있는가"를
    함께 표현하기 위해 4단계 + 결측으로 구성한다.
    """

    ACTIVE = "Active"            # pAC50 >= strong_thr, 방향 확립
    WEAK = "Weak"                # 활성이나 약함
    INACTIVE = "Inactive"        # 시험되었으나 활성 없음 (음성 대조 유효)
    INCONCLUSIVE = "Inconclusive"  # 시험되었으나 판정 불가 (컬럼 불완전/이상 아웃라인)
    MISSING = "Missing"          # 시험 자체가 없음 (결측)


#: 도표/색상 매핑 (colorblind-safe: Okabe-Ito 계열)
STATE_COLORS: dict[EvidenceState, str] = {
    EvidenceState.ACTIVE: "#0072B2",       # 파랑
    EvidenceState.WEAK: "#E69F00",         # 주황
    EvidenceState.INACTIVE: "#999999",     # 회색
    EvidenceState.INCONCLUSIVE: "#CC79A7",  # 자주
    EvidenceState.MISSING: "#F0E442",      # 노랑
}

STATE_ORDER: list[EvidenceState] = [
    EvidenceState.ACTIVE,
    EvidenceState.WEAK,
    EvidenceState.INCONCLUSIVE,
    EvidenceState.INACTIVE,
    EvidenceState.MISSING,
]

STATE_LABELS_KO: dict[EvidenceState, str] = {
    EvidenceState.ACTIVE: "활성",
    EvidenceState.WEAK: "약한 활성",
    EvidenceState.INCONCLUSIVE: "판정불가",
    EvidenceState.INACTIVE: "비활성",
    EvidenceState.MISSING: "미검출(결측)",
}

# --------------------------------------------------------------------------- #
# 경로 상호작용
# --------------------------------------------------------------------------- #
class InteractionType(str, Enum):
    ACTIVATES = "activates"
    INHIBITS = "inhibits"
    BINDS = "binds"
    PHOSPHORYLATES = "phosphorylates"  # kin-akt 신호의 축
    UNKNOWN = "unknown"


INTERACTION_COLORS: dict[InteractionType, str] = {
    InteractionType.ACTIVATES: "#009E73",
    InteractionType.INHIBITS: "#D55E00",
    InteractionType.BINDS: "#0072B2",
    InteractionType.PHOSPHORYLATES: "#56B4E9",
    InteractionType.UNKNOWN: "#BBBBBB",
}

INTERACTION_STYLES: dict[InteractionType, str] = {
    InteractionType.ACTIVATES: "-",
    InteractionType.INHIBITS: "--",
    InteractionType.BINDS: "-",
    InteractionType.PHOSPHORYLATES: (0, (1, 1.6)),  # 점선
    InteractionType.UNKNOWN: ":",
}


# --------------------------------------------------------------------------- #
# 검색 상태 (W4-2 부록 각주) — 활성 상태와 '직교'하는 축
# --------------------------------------------------------------------------- #
class RetrievalStatus(str, Enum):
    """'데이터가 없다' 의 여섯 가지 서로 다른 이유.

    W4-2 s13 "No exact ChEMBL ID is not absent" /
    W4-2 s20 "Show request status and pagination before calling a cell zero."

    EvidenceState(무엇이 측정되었는가) 와 RetrievalStatus(왜 없는가)는
    독립 축이다. 둘을 합치면 '0 = 부재' 라는 잘못된 결론이 나온다.
    """

    HAS_RECORD = "HAS_RECORD"              # 적격 레코스를 확보함
    NO_RECORD = "NO_RECORD"                # 0   검색했으나 적격 레코드 없음
    IDENTITY_UNRESOLVED = "IDENTITY_UNRESOLVED"  # ID? 신원 미해결 (부재 아님)
    PENDING = "PENDING"                    # WAIT 다운로드 대기/실패
    NO_NUMERIC = "NO_NUMERIC"              # *   수치 필드 없음
    DESCRIBED_ONLY = "DESCRIBED_ONLY"      # R   기록만 있고 값 없음
    PROXY = "PROXY"                        # P   대리 지표 (이벤트 자체 아님)


RETRIEVAL_GLYPH: dict[RetrievalStatus, str] = {
    RetrievalStatus.HAS_RECORD: "",
    RetrievalStatus.NO_RECORD: "0",
    RetrievalStatus.IDENTITY_UNRESOLVED: "ID?",
    RetrievalStatus.PENDING: "WAIT",
    RetrievalStatus.NO_NUMERIC: "*",
    RetrievalStatus.DESCRIBED_ONLY: "R",
    RetrievalStatus.PROXY: "P",
}

RETRIEVAL_GLOSS: dict[RetrievalStatus, str] = {
    RetrievalStatus.HAS_RECORD: "레코 확보",
    RetrievalStatus.NO_RECORD: "검색했으나 적격 레코드 없음 (부재 아님)",
    RetrievalStatus.IDENTITY_UNRESOLVED: "신원 미해결 — ChEMBL 부재가 아님",
    RetrievalStatus.PENDING: "다운로드 대기/요청 실패 — 다시 물어봐야 함",
    RetrievalStatus.NO_NUMERIC: "기록은 있으나 수치 필드 없음",
    RetrievalStatus.DESCRIBED_ONLY: "assay 서술만 있고 값 없음",
    RetrievalStatus.PROXY: "대리 지표 — 대상 이벤트 자체가 아님",
}

RETRIEVAL_COLORS: dict[RetrievalStatus, str] = {
    RetrievalStatus.HAS_RECORD: "#0072B2",
    RetrievalStatus.NO_RECORD: "#9E9E9E",
    RetrievalStatus.IDENTITY_UNRESOLVED: "#E69F00",
    RetrievalStatus.PENDING: "#CC79A7",
    RetrievalStatus.NO_NUMERIC: "#56B4E9",
    RetrievalStatus.DESCRIBED_ONLY: "#6F6F6F",
    RetrievalStatus.PROXY: "#F0E442",
}


class NodeType(str, Enum):
    """노드 종류. W5-1 s3 "Matching symbols do not merge gene and protein nodes."

    같은 심볼이어도 유전자 발현 노드와 단백질 노드는 별개다.
    """

    GENE = "gene"
    PROTEIN = "protein"
    PHOSPHOSITE = "phosphosite"
    COMPOUND = "compound"
    PATHWAY = "pathway"
    EVENT = "event"


#: 엣지 근거 상태 — 미확인 단계를 점선으로 그리기 위한 축
class EdgeStatus(str, Enum):
    SUPPORTED = "supported"        # 레코드로 뒷받침됨
    INFERRED = "inferred"          # 파생/주장 (직접 레코드 없음)
    NO_EVIDENCE = "no_evidence"    # 근거 없음 → 반드시 점선(빈 간격)



# --------------------------------------------------------------------------- #
# 임계값 설정
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class Thresholds:
    """판정 임계값. 데이터셋에 맞춰 여기만 바꾸면 전체 파이프라인이 재현된다."""

    # --- 활성 강도 ---
    pAC50_strong: float = 6.0        # >= 6.0 이면 "Active" (IC50 <= 1 uM)
    pAC50_weak: float = 4.5          # >= 4.5 이면 "Weak"  (IC50 <= 30 uM)
    #: 활성 판정에 최소한의 곡선 품질을 요구 (Hill 적합 R2, 0~1)
    min_fit_r2: float = 0.80
    #: 단일 측정만으로 활성 판정을 허용할지 (False면 재현성 강제)
    min_assays_for_active: int = 2
    #: 활성 방향 일관성 하한 (활성/비활성 assay 비율)
    min_direction_consistency: float = 0.6

    # --- 품질 필터 ---
    min_relationship_score: float = 5.0   # ChEMBL relationship_score
    min_max_response_pct: float = 30.0     # efficacy % (50% 미만은 미달)

    # --- 동시 노출 / 전후 비교 ---
    pre_post_min_abs_log2fc: float = 0.585  # ~1.5배 변화미만은 노이즈 취급
    pre_post_fdr_cut: float = 0.05
    #: 혼합물 시너지 판정 시 사용할 최소 신뢰도
    min_confidence_for_synergy: float = 0.35

    #: 네트워크에서 그릴 최소 신뢰도
    min_edge_confidence: float = 0.25


@dataclass(frozen=True)
class MixConfig:
    """혼합물(mixture) 분석 설정."""

    #: 개별 성분 용량 비율 -> 실제로 투여된 총량 대비
    normalized_dose: dict[str, float] = field(default_factory=dict)
    #: 단일 성분 단독 노출 데이터가 있는가 (True: synergy 계산, False: 노출비만 사용)
    has_single_exposure: bool = True
    synergy_methods: tuple[str, ...] = ("bliss", "loewe", "hsa")


THRESHOLDS = Thresholds()
