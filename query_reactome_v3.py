import sys
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
sys.stderr.reconfigure(encoding="utf-8", errors="replace")

import csv
import io
import json
import os
import re
import time
import traceback
from datetime import date
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError

UA = "Mozilla/5.0 (compatible; reactome-query/1.0)"
OUT = [
    "reactome_enrichment_17_v3.csv",
    "reactome_compare_24_vs_17_v3.csv",
    "reactome_compound_search_v3.csv",
    "reactome_summary_v3.md",
    "reactome_log_v3.md",
]
last_request = 0.0
events = []


def request(url, data=None, content_type=None):
    global last_request
    wait = 1.0 - (time.time() - last_request)
    if wait > 0:
        time.sleep(wait)
    headers = {"User-Agent": UA}
    if content_type:
        headers["Content-Type"] = content_type
    req = Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with urlopen(req, timeout=60) as r:
            body = r.read()
            code = getattr(r, "status", 200)
        last_request = time.time()
        events.append((url, code, len(body), "ok"))
        return body, code, "ok"
    except HTTPError as e:
        body = e.read() if hasattr(e, "read") else b""
        last_request = time.time()
        if e.code == 404:
            events.append((url, 404, len(body), "no_entry"))
            return body, 404, "no_entry"
        first = f"HTTPError {e.code}: {e.reason}"
    except Exception as e:
        last_request = time.time()
        first = f"{type(e).__name__}: {e}"
    time.sleep(3)
    req = Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    try:
        with urlopen(req, timeout=60) as r:
            body = r.read()
            code = getattr(r, "status", 200)
        last_request = time.time()
        events.append((url, code, len(body), "ok_after_retry"))
        return body, code, "ok"
    except HTTPError as e:
        body = e.read() if hasattr(e, "read") else b""
        last_request = time.time()
        err = f"{first}; retry HTTPError {e.code}: {e.reason}"
        events.append((url, e.code, len(body), "error"))
        return body, e.code, "error"
    except Exception as e:
        last_request = time.time()
        err = f"{first}; retry {type(e).__name__}: {e}"
        events.append((url, "", 0, "error"))
        return err.encode("utf-8", "replace"), None, "error"


def csv_text(header, rows):
    s = io.StringIO(newline="")
    w = csv.writer(s)
    w.writerow(header)
    w.writerows(rows)
    return s.getvalue()


def parse_nf(value):
    if isinstance(value, list):
        return "list", value, "; ".join(str(x) for x in value) if value else "none"
    if isinstance(value, int):
        return "int", value, "unknown" if value else "none"
    return type(value).__name__, value, "unknown" if value else "none"


def main():
    if any(os.path.exists(x) for x in OUT):
        raise RuntimeError("output already exists: " + ", ".join(x for x in OUT if os.path.exists(x)))
    with open("enrichr_input_genes_v2.txt", encoding="utf-8") as f:
        genes = [x.strip() for x in f if x.strip()]
    if len(genes) != 17:
        raise RuntimeError(f"expected 17 input genes, got {len(genes)}")
    today = date.today().isoformat()
    body, code, status = request("https://reactome.org/ContentService/data/database/version")
    if status != "ok":
        raise RuntimeError(f"Reactome release request failed: {status} {code}")
    release = body.decode("utf-8", "replace").strip()
    if not re.fullmatch(r"\d+(?:\.\d+)?", release):
        raise RuntimeError("Reactome release was not numeric: " + release)

    payload = "\n".join(genes).encode("utf-8")
    body, code, status = request("https://reactome.org/AnalysisService/identifiers/projection", payload, "text/plain")
    if status != "ok":
        raise RuntimeError(f"Reactome projection failed: {status} {code}: {body[:1000]!r}")
    obj = json.loads(body.decode("utf-8"))
    paths = obj.get("pathways")
    token_value = obj.get("token", obj.get("summary", {}).get("token"))
    if not isinstance(paths, list) or not token_value:
        raise RuntimeError("unexpected projection response: " + body.decode("utf-8", "replace")[:1000])
    nf_type, nf_value, nf_text = parse_nf(obj.get("identifiersNotFound", []))
    token = str(token_value)
    rows17 = []
    candidates = [p for p in paths if isinstance(p, dict) and isinstance(p.get("entities", {}).get("fdr"), (int, float)) and p["entities"]["fdr"] < 0.05]
    candidates += [p for p in sorted(paths, key=lambda p: p.get("entities", {}).get("fdr", 1))[:20] if p not in candidates]
    seen = set()
    for p in candidates:
        stid = p.get("stId", "")
        if stid in seen:
            continue
        seen.add(stid)
        found_symbols = ""
        note = ""
        if p.get("entities", {}).get("found", 0) >= 1:
            u = f"https://reactome.org/AnalysisService/token/{quote(token, safe='')}/found/entities/{quote(str(stid), safe='')}?resource=TOTAL"
            b2, c2, s2 = request(u)
            if s2 == "ok":
                try:
                    x = json.loads(b2.decode("utf-8"))
                    vals = x if isinstance(x, list) else x.get("entities", x.get("found", [])) if isinstance(x, dict) else []
                    syms = []
                    if isinstance(vals, list):
                        for v in vals:
                            if isinstance(v, str): syms.append(v)
                            elif isinstance(v, dict): syms.append(str(v.get("displayName", v.get("name", v.get("identifier", "")))))
                    found_symbols = ";".join(x for x in syms if x)
                except Exception as e:
                    note = f"found_symbols parse error: {type(e).__name__}: {e}"
            else:
                note = f"found_symbols request status={s2}"
        ent = p.get("entities", {})
        rows17.append([p.get("name", ""), stid, ent.get("pValue", ""), ent.get("fdr", ""), ent.get("found", ""), ent.get("total", ""), found_symbols, note])
    if not rows17:
        raise RuntimeError("empty Reactome enrichment response")
    if any(not isinstance(r[3], (int, float)) or not 0 <= r[3] <= 1 for r in rows17):
        raise RuntimeError("FDR outside 0..1 or missing")

    with open("reactome_enrichment_v1.csv", encoding="utf-8-sig", newline="") as f:
        old = list(csv.DictReader(f))
    oldsig = {r.get("stId", "") for r in old if r.get("stId") and r.get("FDR", "") not in ("", "NA") and float(r["FDR"]) < 0.05}
    newmap = {r[1]: r for r in rows17}
    allids = sorted(oldsig | set(newmap))
    comp = []
    for sid in allids:
        o = next((r for r in old if r.get("stId") == sid), None)
        n = newmap.get(sid)
        f24 = float(o["FDR"]) if o and o.get("FDR") not in ("", "NA") else None
        f17 = n[3] if n else None
        a, b = f24 is not None and f24 < .05, f17 is not None and f17 < .05
        comp.append([sid, o.get("pathway_name", "") if o else (n[0] if n else ""), "NA" if f24 is None else f24, "NA" if f17 is None else f17, "both_sig" if a and b else "only_24" if a else "only_17" if b else "neither"])
    if sum(r[4] in ("both_sig", "only_24") for r in comp) != 49:
        raise RuntimeError("comparison validation failed: expected 49 significant 24-input pathways")

    chemicals = ["permethrin", "deltamethrin", "decamethrin", "bifenthrin", "cypermethrin", "prallethrin", "piperonyl butoxide"]
    crows = []
    for chem in chemicals:
        u = "https://reactome.org/ContentService/search/query?query=" + quote(chem) + "&species=Homo%20sapiens"
        b, c, s = request(u)
        count, names = 0, []
        if s == "ok":
            try:
                x = json.loads(b.decode("utf-8"))
                vals = x.get("results", []) if isinstance(x, dict) else x if isinstance(x, list) else []
                count = len(vals)
                for v in vals[:5]:
                    names.append(str(v.get("name", v)) if isinstance(v, dict) else str(v))
                if count == 0: s = "no_entry"
            except Exception:
                s = "error"
        crows.append([chem, count, ";".join(names), s, today])

    e17 = csv_text(["pathway_name","stId","p_value","FDR","found_genes","total_genes","found_symbols","note"], rows17)
    ec = csv_text(["stId","pathway_name","fdr_24","fdr_17","status"], comp)
    es = csv_text(["keyword","hit_count","top_names","status","date"], crows)
    sig17 = [r for r in rows17 if r[3] < .05]
    counts = {k: sum(r[4] == k for r in comp) for k in ("both_sig", "only_24", "only_17")}
    summary = "# Reactome v3 summary\n\n" + f"- Date: {today}\n- Reactome release: {release}\n- Input genes: {len(genes)}\n- identifiersNotFound type: {nf_type}\n- identifiersNotFound value: {nf_value}\n- Unmapped symbols: {nf_text}\n\n"
    summary += f"## 17-gene significant pathways ({len(sig17)})\n\n|Pathway|FDR|Found symbols|\n|---|---:|---|\n" + "\n".join(f"|{r[0]}|{r[3]}|{r[6]}|" for r in sig17) + "\n\n"
    summary += f"## Comparison\n\n- both_sig: {counts['both_sig']}\n- only_24: {counts['only_24']}\n- only_17: {counts['only_17']}\n\n"
    summary += "## Compound search\n\n|Keyword|Hits|Status|Top names|\n|---|---:|---|---|\n" + "\n".join(f"|{r[0]}|{r[1]}|{r[3]}|{r[2]}|" for r in crows) + "\n"
    log = f"# Reactome v3 log\n\nDate: {today}\n\n" + "\n".join(f"- {u} | HTTP {c} | {n} bytes | {s}" for u,c,n,s in events)
    bad = [(u,c,s) for u,c,n,s in events if s in ("no_entry", "error")]
    log += "\n\n## no_entry/error requests\n" + ("\n".join(f"- {u} | {c} | {s}" for u,c,s in bad) if bad else "none") + "\n"
    contents = {OUT[0]: e17, OUT[1]: ec, OUT[2]: es, OUT[3]: summary, OUT[4]: log}
    created = []
    try:
        for path, text in contents.items():
            with open(path, "w", encoding="utf-8-sig" if path.endswith(".csv") else "utf-8", newline="" if path.endswith(".csv") else None) as f:
                f.write(text)
            created.append(path)
    except Exception:
        for path in created:
            try: os.remove(path)
            except OSError: pass
        raise
    print("Reactome release:", release)
    print("identifiersNotFound:", nf_type, nf_value, "=>", nf_text)
    print("17-gene FDR<0.05 pathways:", len(sig17))
    print("comparison:", counts)
    print("compound statuses:", [(r[0], r[1], r[3]) for r in crows])
    print("wrote:", ", ".join(OUT))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        traceback.print_exc()
        raise
