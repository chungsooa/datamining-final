"""공개 데이터베이스 어댑터.

실제 분석 시 mock_data 를 이 모듈로 교체한다. 각 함수는 스키마(schemas.py)의
컬럼을 그대로 만족하는 DataFrame 을 반환해야 한다.

커버 대상
----------
- ChEMBL        : 화합물-타겟 활성 (pChEMBL)
- CTD           : 화합물-유전자 간 유해성/작용 관계
- KEGG / Reactome: pathway membership
- OmniPath / DoRothEA : 표적 간 활성·억제 사인 관계
- GEO / PRIDE / ProteomeXchange : 전후 omics

각 함수는 네트워크 접근이 필요하며, 호출자는 credentials 를 준비해야 한다.
"""
from __future__ import annotations

import time
from typing import Any, Callable

import numpy as np
import pandas as pd

from .activity import normalize_bioactivity
from .schemas import (
    BIOACTIVITY_COLS,
    COMPOUND_COLS,
    INTERACTION_COLS,
    PATHWAY_COLS,
    PATHWAY_MEMBERSHIP_COLS,
    TARGET_COLS,
)

REQUEST_SLEEP = 0.15  # rate limit 준수


# --------------------------------------------------------------------------- #
# 요청 상태 로그 (W4-2 s20)
# --------------------------------------------------------------------------- #
REQUEST_LOG: list[dict] = []


def log_request(source_id: str, source_db: str, url: str, status: str,
                n_records: int | None = None, page: int | None = None,
                note: str | None = None) -> dict:
    """모든 외부 요청을 기록한다.

    W4-2 s20: "Show request status and pagination before calling a cell zero."

    실패(HTTP 500 등)를 '레코드 없음'으로 기록하면 안 된다는 뜻이며,
    그 방지를 위해 상태를 남기고 나중에 결측 판정에 사용한다.
    """
    rec = {"source_id": source_id, "source_db": source_db, "url": url,
           "request_status": status, "n_records": n_records, "page": page,
           "note": note}
    REQUEST_LOG.append(rec)
    return rec


def request_log_table() -> pd.DataFrame:
    """누적 요청 로그를 DataFrame 으로. 빈 경우에도 정해진 컬럼을 갖는다."""
    cols = ["source_id", "source_db", "url", "request_status", "n_records",
            "page", "note"]
    if not REQUEST_LOG:
        return pd.DataFrame(columns=cols)
    return pd.DataFrame(REQUEST_LOG)[cols]


def retrieval_status_from_request(
    request_status: str,
    has_record: bool,
    has_numeric: bool = False,
    described_only: bool = False,
    proxy: bool = False,
) -> str:
    """요청 상태 + 레코드 유무 -> RetrievalStatus 문자열.

    이 함수가 '없음' 을 한 종류로 뭉개지 않게 하는 핵심 지점이다.
    """
    from .config import RetrievalStatus

    if proxy:
        return RetrievalStatus.PROXY.value
    if request_status in ("error", "timeout"):
        return RetrievalStatus.PENDING.value
    if request_status == "partial":
        return RetrievalStatus.PENDING.value
    if not has_record:
        return RetrievalStatus.NO_RECORD.value
    if described_only or not has_numeric:
        return (RetrievalStatus.DESCRIBED_ONLY.value
                if described_only else RetrievalStatus.NO_NUMERIC.value)
    return RetrievalStatus.HAS_RECORD.value


# --------------------------------------------------------------------------- #
# 공통: 재시도 + 레이트리밋
# --------------------------------------------------------------------------- #
def _retry(fn: Callable[[], Any], n: int = 3, backoff: float = 1.5) -> Any:
    last: Exception | None = None
    for i in range(n):
        try:
            out = fn()
            time.sleep(REQUEST_SLEEP)
            return out
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(REQUEST_SLEEP * backoff ** (i + 1))
    raise RuntimeError(f"요청 실패 ({n}회 재시도): {last}")


# --------------------------------------------------------------------------- #
# ChEMBL
# --------------------------------------------------------------------------- #
def fetch_chembl_activity(chembl_ids: list[str], assay_type: str | None = None) -> pd.DataFrame:
    """ChEMBL webresource_client 로 활성 데이터 수집.

    예:
        df = fetch_chembl_activity(["CHEMBL939"], assay_type="B")
    """
    from chembl_webresource_client.new_client import new_client as ch

    frames: list[pd.DataFrame] = []
    for cid in chembl_ids:
        q = f'molecule_chembl_id="{cid}"'
        if assay_type:
            q += f' AND assay_type="{assay_type}"'
        act = _retry(lambda: ch.activity.filter(q).only(
            "molecule_chembl_id", "target_chembl_id", "assay_chembl_id",
            "standard_type", "standard_value", "standard_units", "standard_relation",
            "pchembl_value", "target_organism", "assay_type", "data_validity_comment",
        ))
        for a in act:
            frames.append({
                "assay_id": a.get("assay_chembl_id"),
                "compound_id": a.get("molecule_chembl_id"),
                "target_id": a.get("target_chembl_id"),
                "target_type": "protein",
                "standard_type": a.get("standard_type"),
                "standard_value": a.get("standard_value"),
                "standard_units": a.get("standard_units"),
                "standard_relation": a.get("standard_relation"),
                "activity_comment": a.get("data_validity_comment") or "",
                "assay_chembl_id": a.get("assay_chembl_id"),
                "target_chembl_id": a.get("target_chembl_id"),
                "assay_type": a.get("assay_type"),
                "assay_organism": a.get("target_organism"),
                "relationship_score": 8 if a.get("pchembl_value") else 5,
                "pchembl_value": a.get("pchembl_value"),
                "target_tax_id": 9606,
                "bao_label": "",
            })
    df = pd.DataFrame(frames)
    for c in BIOACTIVITY_COLS:
        if c not in df.columns:
            df[c] = None
    return df[BIOACTIVITY_COLS]


def fetch_chembl_targets(target_chembl_ids: list[str]) -> pd.DataFrame:
    """target_chembl_id -> UniProt accession (target_id 통일용)."""
    from chembl_webresource_client.new_client import new_client as ch

    rows = []
    for tid in target_chembl_ids:
        for t in _retry(lambda: ch.target.filter(target_chembl_id=t).only(
                "target_chembl_id", "pref_name", "target_type", "organism")):
            rows.append({"target_chembl_id": t.get("target_chembl_id"),
                         "gene_symbol": t.get("pref_name"),
                         "target_type": t.get("target_type"),
                         "organism": t.get("organism")})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- #
# CTD (Comparative Toxicogenomics Database)
# --------------------------------------------------------------------------- #
def fetch_ctd_chemical_gene(chem_ids: list[str], actions: tuple[str, ...] = ("affects", "decreases", "increases")) -> pd.DataFrame:
    """CTD chemical-gene interaction.

    **W5-1 s11 compliance**: CTD 는 *유전자 발현* 레벨 큐레이션이다.
    따라서 반환 관계는 반드시 GENE 레이어에 ``affects_expression`` /
    ``increases_expression`` / ``decreases_expression`` 로 기록하고,
    단백질 결속·활성화 언어로 승격하지 않는다. 그렇게 하면
    "Do not turn 'affects expression' into 'binds protein'" 를 정면으로 위반한다.

    반환 테이블은 INTERACTION_COLS + (node_type, source_db, evidence_status) 구조.
    """
    import requests

    base = "https://ctdbase.org/tools/batchQuery.go"
    rows: list[dict] = []
    for cid in chem_ids:
        q = {"inputType": "chem", "report": "genes.tsv",
             "chemicalName": cid, "interaction": actions}
        r = _retry(lambda: requests.post(base, data=q, timeout=90))
        r.raise_for_status()
        tmp = pd.read_csv(pd.io.common.StringIO(r.text), sep="\t")
        for t in tmp.itertuples(index=False):
            action = str(getattr(t, "Interaction", "")).strip().lower()
            # CTD action -> 유전자 발현 레벨 관계 (단백질 관계로 승격 금지)
            if "increases" in action:
                rel = "increases_expression"
            elif "decreases" in action:
                rel = "decreases_expression"
            else:
                rel = "affects_expression"
            rows.append({
                "source_id": f"CPD::{cid}",
                "target_id": getattr(t, "GeneSymbol", ""),
                # 발현 레벨 관계는 별도 열로. interaction 열에 binds/activates 를
                # 넣지 않는 것이 이 규칙의 핵심이다.
                "interaction": rel,
                "node_type": "gene",
                "evidence_level": "CTD-curated",
                "n_publications": 0,
                "confidence_raw": 0.45,  # 큐레이션 큐 → 보수적
                "source_db": "CTD",
                "source_id_ref": getattr(t, "PMID", ""),
                "evidence_status": "supported",
            })
    df = pd.DataFrame(rows)
    cols = INTERACTION_COLS + ["node_type", "source_db", "source_id_ref", "evidence_status"]
    for c in cols:
        if c not in df.columns:
            df[c] = None
    return df[cols]


# --------------------------------------------------------------------------- #
# 신원 해석 (W4-2 s13–s17)
# --------------------------------------------------------------------------- #
def resolve_identity(
    compound_df: pd.DataFrame,
    match_rule: str = "standardized_smiles",
) -> pd.DataFrame:
    """PubChem 구조 -> ChEMBL ID 매칭 + 중복 감지.

    W4-2 s13: "No exact ChEMBL ID means ... absent?" → 아니오.
    완전 InChIKey 매칭 규칙은 입체화학 때문에 실패할 수 있고, 그 실패는
    'ChEMBL 에 없다'는 뜻이 아니다. 규칙을 명시하고, 규칙별 실패 사유를 남긴다.

    W4-2 s16: 하나의 ChEMBL ID 가 여러 화합물 행에 매핑될 수 있으므로
    합산 전에 반드시 중복을 검사한다.

    Parameters
    ----------
    compound_df : cas_number 또는 InChIKey/SMILES 를 가진 화합물 테이블
    match_rule  : "inchikey_strict" | "standardized_smiles" | "connectivity"

    반환: compound_id, chembl_id, match_method, match_status, is_shared_id, note
    """
    rows = []
    for r in compound_df.itertuples(index=False):
        cid = getattr(r, "compound_id", None)
        chembl = getattr(r, "chembl_id", None)
        # 데모/스텁: 실제 네트워크 호출은 resolve_with_pubchem() 을 사용
        rows.append({
            "compound_id": cid,
            "chembl_id": chembl,
            "pubchem_cid": getattr(r, "pubchem_cid", None),
            "match_method": match_rule if chembl else None,
            "match_status": "MATCHED" if chembl else "UNRESOLVED",
            "note": None if chembl else "no candidate under this rule (≠ absent)",
        })
    out = pd.DataFrame(rows)
    if out.empty:
        out["is_shared_id"] = []
        return out
    # 중복 ID 표시 (같은 chembl_id 를 쓰는 화합물 행 개수)
    dup = (out[out["chembl_id"].notna()]
           .groupby("chembl_id")["compound_id"].transform("nunique"))
    out["is_shared_id"] = out["chembl_id"].map(dup).fillna(0).gt(1)
    return out


def dedup_by_identity(identity_map: pd.DataFrame) -> pd.DataFrame:
    """공유 ChEMBL ID 를 가진 행에 중복 집계 표지를 붙인다.

    W4-2 s16: "These are shared records, not 274 unique experiments."
    """
    if identity_map.empty or "chembl_id" not in identity_map.columns:
        return identity_map
    out = identity_map.copy()
    key = out["chembl_id"].astype(str)
    grp = out.groupby(key)["compound_id"].transform("nunique")
    out["is_shared_id"] = grp > 1
    out["counting_rule"] = np.where(
        out["is_shared_id"],
        "shared ChEMBL ID — this row must not be summed again",
        "unique record",
    )
    return out


# --------------------------------------------------------------------------- #
# KEGG / Reactome
# --------------------------------------------------------------------------- #
def fetch_kegg_pathway_members(gene_symbols: list[str], species: str = "hsa") -> pd.DataFrame:
    """KEGG REST: gene -> pathway link."""
    import requests

    rows: list[dict] = []
    for g in gene_symbols:
        r = _retry(lambda: requests.get(
            f"https://rest.kegg.jp/link/pathway/{g}", timeout=60))
        if r.status_code != 200 or not r.text.strip():
            continue
        for line in r.text.strip().splitlines():
            parts = line.split("\t")
            if len(parts) == 2 and parts[1].startswith(species):
                rows.append({"target_id": g, "pathway_id": parts[1],
                             "is_hub": False, "direction_in_pathway": "unknown"})
    df = pd.DataFrame(rows)
    return df[PATHWAY_MEMBERSHIP_COLS] if len(df) else df


def fetch_kegg_pathway_names(pathway_ids: list[str]) -> pd.DataFrame:
    import requests

    rows = []
    for p in pathway_ids:
        r = _retry(lambda: requests.get(
            f"https://rest.kegg.jp/get/{p}", timeout=60))
        if r.status_code != 200:
            continue
        name, cat = "", ""
        for line in r.text.splitlines():
            if line.startswith("NAME"):
                name = line[12:].split(" - ")[0].strip()
            if line.startswith("CLASS"):
                cat = line[17:].strip()
        rows.append({"pathway_id": p, "pathway_name": name, "category": cat, "source": "KEGG"})
    return pd.DataFrame(rows)[PATHWAY_COLS]


# --------------------------------------------------------------------------- #
# OmniPath / DoRothEA (표적 간 활성·억제)
# --------------------------------------------------------------------------- #
def fetch_omnipath_interactions(genes: list[str], min_score: float = 0.4) -> pd.DataFrame:
    """OmniPath intercellular / intracellular interactions → INTERACTION_COLS.

    OmniPath 는 signed, directed 관계를 주므로 그대로 활성화/억제 사인으로 쓴다.
    """
    import requests

    url = "https://omnipathdb.org/interactions"
    params = {
        "genesymbols": "|".join(genes),
        "fields": "source_genesymbol,target_genesymbol,is_stimulation,is_inhibition,evidence_count,references",
        "datasets": "omnipathdb",
        "min_score": min_score,
    }
    r = _retry(lambda: requests.get(url, params=params, timeout=120))
    r.raise_for_status()
    js = r.json()
    rows = []
    for e in js:
        stim, inhib = bool(e.get("is_stimulation")), bool(e.get("is_inhibition"))
        if stim and inhib:
            kind = "unknown"
        elif stim:
            kind = "activates"
        elif inhib:
            kind = "inhibits"
        else:
            continue
        rows.append({
            "source_id": e.get("source_genesymbol"), "target_id": e.get("target_genesymbol"),
            "interaction": kind,
            "evidence_level": "OmniPath",
            "n_publications": int(e.get("references") or 0),
            "confidence_raw": float(e.get("evidence_count", 0)) and
                              min(1.0, float(e.get("evidence_count", 0)) / 10.0) or 0.5,
        })
    df = pd.DataFrame(rows)
    return df[INTERACTION_COLS] if len(df) else df


# --------------------------------------------------------------------------- #
# 전후 omics
# --------------------------------------------------------------------------- #
def load_omics_matrix(path: str, value_col: str = "value") -> pd.DataFrame:
    """PRIDE/GEO MatrixProteinExpression + sample annotation join.

    path: tidy TSV (feature_id, subject_id, timepoint, assay, value, ...)
    실제 전처리(정규화, 결측 대체, 배치 보정)는 up/downstream 이 아니라
    이 함수 호출 전 단계에서 수행한다.
    """
    df = pd.read_csv(path, sep="\t")
    df = df.rename(columns={value_col: "value"})
    return df


# --------------------------------------------------------------------------- #
# 편의 정리 함수
# --------------------------------------------------------------------------- #
def harmonize_target_ids(
    bio: pd.DataFrame,
    chembl_to_gene: pd.DataFrame,
) -> pd.DataFrame:
    """target_chembl_id -> gene symbol 로 통일해 타겟 레이어가 조인되게 한다."""
    m = dict(zip(chembl_to_gene["target_chembl_id"], chembl_to_gene["gene_symbol"]))
    out = bio.copy()
    out["target_id"] = out["target_id"].map(lambda v: m.get(v, v))
    return out


def add_target_annotation(
    targets: pd.DataFrame,
    class_map: dict[str, str] | None = None,
    family_map: dict[str, str] | None = None,
) -> pd.DataFrame:
    """수동/외부 사전으로 protein_class·family 채우기 (HGNC 등)."""
    t = targets.copy()
    if class_map:
        t["protein_class"] = t["gene_symbol"].map(class_map).fillna(t.get("protein_class", "other"))
    if family_map:
        t["family"] = t["gene_symbol"].map(family_map).fillna(t.get("family", "other"))
    for c in TARGET_COLS:
        if c not in t.columns:
            t[c] = None
    return t[TARGET_COLS]


def quick_check(bio: pd.DataFrame) -> pd.DataFrame:
    """수집 직후 품질 확인 — 파이프라인 통과 전 빠르게 확인."""
    norm = normalize_bioactivity(bio)
    return (norm.groupby(["compound_id", "target_id"])
            .agg(n_assays=("assay_id", "count"),
                 n_numeric=("value_nm", lambda s: int(s.notna().sum())),
                 best_pac50=("pchembl_value", "max"))
            .reset_index())
