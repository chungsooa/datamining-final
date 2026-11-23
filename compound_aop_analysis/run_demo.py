"""데모 실행 스크립트.

    python run_demo.py            # 전체 파이프라인 + 도표 8종 생성
    python run_demo.py --list     # 생성된 파일 목록만 확인

실제 데이터로 돌릴 때는 load_all() 을 본인의 로더로 교체하세요
(스키마는 aop_pipeline/schemas.py 참고).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from aop_pipeline import mock_data, schemas
from aop_pipeline.config import THRESHOLDS
from aop_pipeline.pipeline import run_analysis

# Windows 콘솔(cp949) 한글 깨짐 방지
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8")
    except Exception:
        pass

pd.set_option("display.width", 220)
pd.set_option("display.max_columns", 60)
pd.set_option("display.max_colwidth", 48)


def main() -> int:
    ap = argparse.ArgumentParser(description="화합물 노출 전후 → 신경독성 AOP 분석")
    ap.add_argument("--outdir", default="figures", help="도표 출력 디렉터리")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--list", action="store_true", help="생성 파일 목록만 출력")
    args = ap.parse_args()

    outdir = Path(args.outdir)
    if args.list:
        for p in sorted(outdir.glob("*")):
            print(f"{p.stat().st_size / 1024:8.1f} KB  {p}")
        return 0

    print("1/5 합성 데이터 생성 ...")
    data = mock_data.load_all(args.seed)
    for k, v in data.items():
        print(f"      {k:14s} {v.shape}")

    print("2/5 스키마 검증 ...")
    schemas.validate(data["bioactivity"], data["interactions"],
                     data["omics"], data["aop_elements"])
    print("      OK")

    print("3/5 분석 실행 ...")
    res = run_analysis(
        bioactivity=data["bioactivity"],
        targets=data["targets"],
        pathways=data["pathways"],
        membership=data["membership"],
        interactions=data["interactions"],
        omics=data["omics"],
        dose_response=data["dose_response"],
        aop_elements=data["aop_elements"],
        compounds=data["compounds"],
        single_omics=data["single_omics"],
        pair_omics=data["pair_omics"],
        outdir=outdir,
    )

    print("4/5 주요 결과 출력 ...")
    print()
    print("[A] 화합물 x 타겟 최적 활성값 (상위 15)")
    cols = ["compound_id", "target_id", "gene_symbol", "optimal_pac50", "method",
            "n_assays", "r2", "confidence", "evidence_state", "note"]
    top = res.classified[res.classified["evidence_state"].isin(["Active", "Weak"])] \
        .sort_values("optimal_pac50", ascending=False)
    print(top[cols].head(15).to_string(index=False))

    print()
    print("[B] 증거 상태 분포 (화합물별)")
    print(res.coverage.to_string(index=False))

    print()
    print("[C] 전후 유의 변화 (FDR 기준 통과, 상위 12)")
    ch = res.change[res.change["is_changed"]][
        ["feature_id", "feature_type", "assay", "log2fc", "se_log2fc", "q",
         "n_subjects", "n_changed_frac"]]
    print(ch.head(12).to_string(index=False))

    print()
    print("[D-1] 생화학 층위 시너지 예측 (타겟 억제율, Bliss/Loewe/HSA)")
    if not res.effects.empty:
        print(res.effects[["compound_id", "target_id", "exposure_nm", "ec50_nm",
                           "hill", "effect", "pEC50"]].head(8).to_string(index=False))
    print()
    print("[D-2] 관측 층위 supra-additivity (단독 노출 합 vs 혼합 노출, 상위 12)")
    if not res.supra.empty:
        s = res.supra
        print(s[["compound_a", "compound_b", "feature_id", "single_a_log2fc",
                 "single_b_log2fc", "additive_log2fc", "observed_log2fc",
                 "excess_log2fc", "fold_excess", "verdict"]].head(12).to_string(index=False))
        print()
        print("    판정 집계:", s["verdict"].value_counts().to_dict())

    print()
    print("[E] 화합물 → AO 경로 상위 6 (WoE)")
    if not res.trace.empty:
        t = res.trace
        show = t.copy()
    show["pathway_id"] = show["pathway_id"].str.replace("p::", "", regex=False)
    print(show[["compound_id", "pathway_id", "woe_weakest", "woe_product", "path"]]
          .head(6).to_string(index=False))

    print()
    print(res.summary_text())

    print()
    print("5/5 완료")
    return 0


if __name__ == "__main__":
    sys.exit(main())
