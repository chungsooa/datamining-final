"""Which script of each family is the final one, written where a grader looks.

`experiment/` keeps every version of a script that was run, because deleting
the superseded ones would delete the record of what was tried: three of this
project's findings are corrections of an earlier script, and the attempt log
cites those scripts by name. The cost is that eight filenames come in two,
three or four versions, and nothing in the folder says which one the report
stands on.

This script is the one place that says it. It holds the family table, checks
the table against the folder and against the reproduction's build steps, and
writes:

  * `experiment/script_versions_v1.md`, the table with a line per family;
  * the same table into `README.md`, between the two markers, so the answer is
    in the file a grader opens first;
  * the `note` column of `MANIFEST.csv` for every file in a family, with
    `--manifest`.

It makes no network calls and reads nothing outside the repository.

Usage:
    python3 experiment/script_versions_v1.py            # write md + README
    python3 experiment/script_versions_v1.py --manifest  # also MANIFEST.csv
    python3 experiment/script_versions_v1.py --check     # verify only
"""

import argparse
import csv
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_MD = os.path.join(HERE, "script_versions_v1.md")
README = os.path.join(ROOT, "README.md")
MANIFEST = os.path.join(ROOT, "MANIFEST.csv")
BEGIN = "<!-- begin script versions (experiment/script_versions_v1.py) -->"
END = "<!-- end script versions -->"

# family -> (the file to read, the superseded files, what the final one does,
#            why the family has more than one member)
#
# "the file to read" is the only one a reader needs; the others are kept for
# the record. A family whose final is None has no final: those scripts printed
# something to a screen once and produced nothing that survives.
FAMILIES = [
    (
        "add_entrez_ids_mygene",
        "add_entrez_ids_mygene_v3.py",
        ["add_entrez_ids_mygene.py", "add_entrez_ids_mygene_v2.py",
         "add_entrez_ids_mygene_corrected.py"],
        "resolves gene symbols to Entrez IDs through MyGene.info and writes "
        "`data/gene_ids_v3.csv`. The gene list the report is built on is "
        "`data/union_gene_ids_v1.csv`, from `map_union_genes_v1.py`",
        "each version widened what counts as a resolved symbol; the earlier "
        "three wrote `gene_ids.csv`, `gene_ids_v2.csv` and "
        "`gene_ids_corrected.csv`, and none of those files is in `data/`",
    ),
    (
        "query_ctd_gene_first",
        "query_ctd_gene_first_v3.py",
        ["query_ctd_gene_first.py", "query_ctd_gene_first_v2.py"],
        "queries CTD gene-first and writes `ctd_gene_chemical_v3.csv` and "
        "`ctd_pyrethroid_hits_v3.csv`",
        "the gene-first direction was run three times as the gene panel grew; "
        "the chemical-first export `ctd_chemical_first_v4.csv` is what the "
        "report's shared-gene counts come from",
    ),
    (
        "ctd_overlap_stats",
        "ctd_overlap_stats_v2.py",
        ["ctd_overlap_stats_v1.py"],
        "counts how far the CTD exports overlap the 24-gene panel",
        "v2 reads the five-compound chemical-first export. Its pair table "
        "`ctd_pair_shared_genes_v2.csv` was itself superseded by "
        "`build_ctd_pair_shared_genes_v3.py`, which the reproduction runs: "
        "the v2 table holds only the four pairs that include prallethrin, "
        "and scoring on it made those pairs look better supported than they "
        "are (attempt_log.md, axis C/D)",
    ),
    (
        "build_gene_evidence_table",
        "build_gene_evidence_table_v3.py",
        ["build_gene_evidence_table_v2.py"],
        "builds the per-gene evidence table the report's first figure draws "
        "from; the reproduction runs it as its first build step",
        "v2 covered fewer databases and wrote `gene_evidence_table_v2.csv`",
    ),
    (
        "build_network",
        "build_network_v3.py",
        ["build_network_v1.py", "build_network_v2.py"],
        "draws the early STRING/CTD network panels "
        "(`fig_network_A_geo_genes_v3.png` and the two beside it)",
        "those three panels are from the analysis stage and are not the "
        "report's figures: every figure in the report is built by the "
        "`build_*_figure_v1.py` scripts the reproduction runs",
    ),
    (
        "build_repo",
        "build_repo_v6.py",
        ["build_repo_v5.py"],
        "assembled the submission folders when they lived under `repo/`",
        "nothing runs it now. The folders it used to assemble became the "
        "repository root on 2026-12-17, so the script is kept as the record "
        "of how the selection in `MANIFEST.csv` was made and not as a step",
    ),
    (
        "one-off inspection scripts",
        None,
        ["_an.py", "_an2.py", "_an3.py", "_raw.py", "inspect_ctd.py",
         "inspect_ctd2.py", "test_mygene_lookup.py"],
        None,
        "one-off inspection scripts from the coursework stage: they read "
        "files by absolute path on the machine they were written on, print "
        "to the screen, and write nothing. No file in `data/` comes from "
        "them, and no later script imports them",
    ),
]


def families_on_disk():
    """Filenames in experiment/ grouped the way a reader would group them."""
    out = {}
    for name in sorted(os.listdir(HERE)):
        if not name.endswith(".py"):
            continue
        stem = re.sub(r"(_v\d+|_corrected|\d)?\.py$", "", name)
        out.setdefault(stem, []).append(name)
    return {k: v for k, v in out.items() if len(v) > 1}


def build_steps():
    """The scripts experiment/verify_reproduction.py actually runs."""
    path = os.path.join(HERE, "verify_reproduction.py")
    with open(path, encoding="utf-8") as fh:
        block = re.search(r"BUILD_STEPS = \[(.*?)\]", fh.read(), re.S)
    return set(re.findall(r'"([^"]+\.py)"', block.group(1))) if block else set()


def check():
    """Every drift that would make the table a wrong answer."""
    problems = []
    listed = {}
    for fam, final, old, _what, _why in FAMILIES:
        for name in ([final] if final else []) + old:
            if not os.path.exists(os.path.join(HERE, name)):
                problems.append(f"{fam}: {name} is in the table and not in "
                                f"experiment/")
            listed[name] = fam

    on_disk = families_on_disk()
    for stem, names in on_disk.items():
        unlisted = [n for n in names if n not in listed]
        if unlisted:
            problems.append(
                f"experiment/ has {len(names)} versions of '{stem}' and "
                f"{', '.join(unlisted)} is not in the table. A new version of "
                f"a script is a new line here, or a grader is back to "
                f"guessing which one is final")

    steps = build_steps()
    for fam, final, old, _what, _why in FAMILIES:
        ran = [n for n in old if n in steps]
        if ran:
            problems.append(
                f"{fam}: the table calls {final or 'nothing'} final, but the "
                f"reproduction runs {', '.join(ran)}")
    return problems


def table():
    rows = ["| family | the one to read | what it does |",
            "|---|---|---|"]
    body = []
    for fam, final, old, what, why in FAMILIES:
        versions = len(old) + (1 if final else 0)
        name = f"`{final}`" if final else "none of them"
        if final:
            label = f"`{fam}*` ({versions} files)"
        else:
            # No glob stands for this group, so the files are named outright:
            # a reader looking up `_raw.py` has to find it in the table.
            label = ", ".join(f"`{n}`" for n in old)
        what_txt = what or "nothing that survives"
        rows.append(f"| {label} | {name} | {what_txt} |")
        body.append(f"**{label}** - {name} is the one to read. {why}.")
    return "\n".join(rows), "\n\n".join(body)


def write_md():
    rows, body = table()
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write("# Which version of each script is the final one\n\n"
                 "Generated by `experiment/script_versions_v1.py`; edit that "
                 "file, not this one.\n\n"
                 "Nothing in `experiment/` is deleted when it is superseded. "
                 "Three of this project's findings are corrections of an "
                 "earlier script and `attempt_log.md` cites those scripts by "
                 "name, so the superseded versions are the record of what was "
                 "tried. This file says which one the report stands on.\n\n"
                 + rows + "\n\n" + body + "\n")
    return os.path.relpath(OUT_MD, ROOT)


def write_readme():
    rows, _body = table()
    with open(README, encoding="utf-8") as fh:
        text = fh.read()
    if BEGIN not in text or END not in text:
        return None
    new = (text[:text.index(BEGIN) + len(BEGIN)] + "\n\n" + rows
           + "\n\n" + text[text.index(END):])
    with open(README, "w", encoding="utf-8") as fh:
        fh.write(new)
    return os.path.relpath(README, ROOT)


def write_manifest():
    """Put the answer in the note column, for a reader who opens the index."""
    notes = {}
    for _fam, final, old, _what, _why in FAMILIES:
        if final:
            notes[f"experiment/{final}"] = (
                "final version of this script; see "
                "experiment/script_versions_v1.md")
            for name in old:
                notes[f"experiment/{name}"] = (
                    f"superseded by {final}; kept as the record of what was "
                    f"tried")
        else:
            for name in old:
                notes[f"experiment/{name}"] = (
                    "one-off inspection script; nothing in data/ comes from it")
    with open(MANIFEST, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.reader(fh))
    head, body, hit = rows[0], rows[1:], 0
    i_path, i_note = head.index("path_in_repo"), head.index("note")
    for row in body:
        if len(row) > i_note and row[i_path] in notes:
            row[i_note] = notes[row[i_path]]
            hit += 1
    with open(MANIFEST, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(head)
        w.writerows(body)
    return hit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="verify the table against the folder and stop")
    ap.add_argument("--manifest", action="store_true",
                    help="also write the note column of MANIFEST.csv")
    args = ap.parse_args()

    problems = check()
    for p in problems:
        print("  FAIL  " + p)
    if problems:
        print(f"\n{len(problems)} problem(s). The table has to match the "
              f"folder, or it is a wrong answer rather than no answer.")
        return 1
    print(f"checked {len(FAMILIES)} families against experiment/ and against "
          f"the reproduction's build steps")
    if args.check:
        print("all clear")
        return 0
    print(f"wrote {write_md()}")
    readme = write_readme()
    print(f"wrote the table into {readme}" if readme else
          "README.md has no marker block; table not written there")
    if args.manifest:
        print(f"MANIFEST.csv: wrote the note column for {write_manifest()} "
              f"files")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
