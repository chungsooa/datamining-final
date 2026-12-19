import os
from datetime import date
import pandas as pd
import requests

TODAY = date.today().isoformat()

def ensembl_lookup_batch(gene_ids):
    url = "https://rest.ensembl.org/lookup/id"
    try:
        r = requests.post(url, json={"ids": gene_ids}, headers={"Content-Type": "application/json", "Accept": "application/json"}, timeout=120)
        if r.status_code == 200:
            data = r.json()
            out = {}
            for gid in gene_ids:
                x = data.get(gid, {})
                out[gid] = {"gene_symbol": x.get("display_name", "확인 못 함"), "gene_name": x.get("description", "확인 못 함"), "gene_function_summary": "확인 못 함", "annotation_source": "Ensembl REST API", "annotation_date": TODAY, "annotation_match": "yes" if x else "no"}
            return out
        return {gid: {"annotation_source": f"Ensembl REST API HTTP {r.status_code}", "annotation_date": TODAY, "annotation_match": "no"} for gid in gene_ids}
    except Exception as e:
        return {gid: {"annotation_source": f"Ensembl REST API request error: {repr(e)}", "annotation_date": TODAY, "annotation_match": "no"} for gid in gene_ids}

def main():
    ann = pd.read_csv("gene_annotation.csv", dtype=str).fillna("")
    a = pd.read_csv("results_group_only_selected.csv")
    b = pd.read_csv("results_platform_group_selected.csv")
    common_ids = sorted(set(a.gene_id) & set(b.gene_id))
    selected_ids = sorted(set(a.gene_id) | set(b.gene_id))
    failed_ids = set(ann.loc[ann.annotation_match == "no", "gene_id"])
    selected_failed = sorted(set(selected_ids) & failed_ids)
    retry_rows = []
    batch_results = ensembl_lookup_batch(selected_failed)
    for gid in selected_failed:
        result = batch_results[gid]
        result["gene_id"] = gid
        retry_rows.append(result)
        idx = ann.index[ann.gene_id == gid]
        for key, val in result.items():
            if key != "gene_id" and key in ann.columns:
                ann.loc[idx, key] = val
    ann.to_csv("gene_annotation.csv", index=False)
    pd.DataFrame(retry_rows).to_csv("selected_failed_annotation_ensembl_retry.csv", index=False)

    aa = a.set_index("gene_id")
    bb = b.set_index("gene_id")
    an = ann.set_index("gene_id")
    rows = []
    for gid in common_ids:
        rows.append({"gene_id": gid, "symbol": an.loc[gid, "gene_symbol"], "name": an.loc[gid, "gene_name"], "group_log2FC": aa.loc[gid, "log2FoldChange"], "group_padj": aa.loc[gid, "padj"], "group_direction": aa.loc[gid, "direction"], "platform_group_log2FC": bb.loc[gid, "log2FoldChange"], "platform_group_padj": bb.loc[gid, "padj"], "platform_group_direction": bb.loc[gid, "direction"], "annotation_source": an.loc[gid, "annotation_source"]})
    pd.DataFrame(rows).to_csv("common_35_annotated.csv", index=False)

    log_exists = os.path.exists("annotation_failure_log.txt")
    request_errors = "확인 못 함" if not log_exists else "확인 필요"
    with open("annotation_failure_breakdown.md", "w", encoding="utf-8") as f:
        f.write("# Annotation failure breakdown\n\n")
        f.write(f"접근일: {TODAY}\n\n")
        f.write(f"1. `annotation_failure_log.txt` 존재 여부: {'있음' if log_exists else '없음'}\n")
        f.write(f"- 파일 오류 내용: {'기록 없음' if not log_exists else '파일 내용 참조'}\n\n")
        f.write("2. 실패 원인 분류\n\n")
        f.write(f"- 요청 오류: {request_errors} (로그 파일이 없어 요청 오류가 있었는지 별도로 확인할 수 없음)\n")
        f.write(f"- MyGene.info에서 해당 ID를 찾지 못함으로 기록된 행: {len(failed_ids)}\n")
        f.write("- 이 수치는 `gene_annotation.csv`의 `annotation_match=no`와 요청 오류 로그 부재를 기준으로 기록한 것이며, 로그가 없으므로 요청 오류와 미조회 원인의 완전한 분리는 확인 못 함.\n\n")
        f.write("3. 선별 유전자 중 annotation 실패\n\n")
        f.write(f"- `~group` 선별 59개 중 실패: {len(set(a.gene_id) & failed_ids)}\n")
        f.write(f"- `~platform+group` 선별 53개 중 실패: {len(set(b.gene_id) & failed_ids)}\n")
        f.write(f"- 공통 35개 중 실패: {len(set(common_ids) & failed_ids)}\n\n")
        f.write(f"4. 선별 실패 ID Ensembl REST 재조회: {len(selected_failed)}개 시도, 성공 {sum(x.get('annotation_match') == 'yes' for x in retry_rows)}개\n")
        f.write("- 갱신된 출처는 `gene_annotation.csv`의 `annotation_source` 열에 기록함.\n\n")
        f.write("5. 공통 35개 표: `common_35_annotated.csv`\n")
    print("annotation log exists:", log_exists)
    print("failed total:", len(failed_ids))
    print("selected failed retry:", len(selected_failed), "success:", sum(x.get('annotation_match') == 'yes' for x in retry_rows))
    print("common table rows:", len(common_ids))

if __name__ == "__main__":
    main()
