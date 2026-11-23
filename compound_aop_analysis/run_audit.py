"""코스 증언 규칙 감사 실행 + 감사 도표 생성.

    python run_audit.py
    python run_audit.py --outdir figures

현재 파이프라인이 W4-2 / W5-1 의 어떤 규칙을 위반하는지 기계적으로 확인하고,
그 결과를 도표로 남긴다.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from aop_pipeline import mock_data, sources, viz
from aop_pipeline.audit import run_audit, summarize
from aop_pipeline.pipeline import run_analysis

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

pd.set_option("display.width", 200)


def build_context() -> tuple[dict, "object"]:
    """감사에 필요한 테이블들을 모은다."""
    data = mock_data.load_all(7)
    res = run_analysis(
        bioactivity=data["bioactivity"], targets=data["targets"],
        pathways=data["pathways"], membership=data["membership"],
        interactions=data["interactions"], omics=data["omics"],
        dose_response=data["dose_response"], aop_elements=data["aop_elements"],
        compounds=data["compounds"], single_omics=data["single_omics"],
        pair_omics=data["pair_omics"], outdir="figures", make_figures=True,
    )
    # 신원 해석 (W4-2 s13–s17) — 중복 ID 검출 포함
    identity = sources.dedup_by_identity(
        sources.resolve_identity(data["compounds"], match_rule="standardized_smiles"))
    # 요청 상태 로그 (W4-2 s20) — 데모에서는 전량 성공으로 채운다
    prov = sources.request_log_table()
    if prov.empty:
        prov = pd.DataFrame([{
            "source_id": cid, "source_db": "ChEMBL", "url": "(demo: no network call)",
            "request_status": "ok", "n_records": int(
                data["bioactivity"].loc[data["bioactivity"]["compound_id"] == cid].shape[0]),
            "page": None, "note": "합성 데이터 — 실제 요청 아님",
        } for cid in data["compounds"]["compound_id"].unique()])

    ctx = {
        "compounds": data["compounds"],
        "targets": data["targets"],
        "interactions": data["interactions"],
        "edges": res.edges,
        "nodes": res.nodes,
        "classified": res.classified,
        "change": res.change,
        "synergy": res.synergy,
        "supra": res.supra,
        "trace": res.trace,
        "pair_omics": data["pair_omics"],
        "single_omics": data["single_omics"],
        "identity_map": identity,
        "provenance": prov,
        "dedup_applied": True,
    }
    return ctx, res


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--outdir", default="figures")
    args = ap.parse_args()
    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    print("파이프라인 실행 중 ...")
    ctx, res = build_context()

    print("감사 실행 중 ...")
    audit = run_audit(ctx)
    print()
    print(summarize(audit))

    audit.to_csv(outdir / "compliance_audit.csv", index=False, encoding="utf-8-sig")
    ctx["identity_map"].to_csv(outdir / "identity_map.csv", index=False, encoding="utf-8-sig")
    ctx["provenance"].to_csv(outdir / "request_log.csv", index=False, encoding="utf-8-sig")

    f1 = viz.plot_compliance_dashboard(audit, outdir / "09_compliance_audit.png")
    f2 = viz.plot_status_taxonomy(res.classified, outdir / "10_status_taxonomy.png")
    f3 = viz.plot_state_matrix(res.classified, outdir / "11_status_matrix_v2.png")
    f4 = viz.plot_network(res.nodes, res.edges, outdir / "12_network_v2.png")

    # 전후 비교 (기준선은 최초 감사 실행 결과를 기록한 파일)
    baseline_path = Path(__file__).parent / "aop_pipeline" / "audit_baseline.csv"
    f5 = None
    if baseline_path.exists():
        # 'NA' 는 여기서 '해당없음' 이므로 기본 결측 해석을 꺼야 한다.
        before = pd.read_csv(baseline_path, keep_default_na=False, na_values=[""])
        f5 = viz.plot_audit_before_after(before, audit,
                                        outdir / "13_audit_before_after.png")
    print()
    print("생성 도표:")
    for p in (f1, f2, f3, f4, f5):
        if p:
            print("  ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
