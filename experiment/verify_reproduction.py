"""Reproduction check: rebuild everything downstream of the collected data and
report whether it comes out the same.

The grader will clone this repository and try to reproduce the report. This
script is the same check, run in advance. It does three things:

  1. runs every build script, in order, from the committed data;
  2. compares the SHA-256 of each regenerated output against the committed one,
     so a silent change is caught rather than assumed away;
  3. scans every log for a self-check row that says FAIL.

It makes no network calls. Collection scripts (`query_*.py`) are not run.

    python3 verify_reproduction.py            # rebuild and compare
    python3 verify_reproduction.py --no-build # only check the logs
"""

import argparse
import hashlib
import io
import importlib.metadata
import os
import re
import subprocess
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
SKILL = os.path.join(HERE, "..", "skill")

# (folder, script, extra arguments). The two method-comparison scripts refuse
# to overwrite their own output unless asked, which is what makes them safe to
# run by hand; here the overwrite is the point of the check.
BUILD_STEPS = [
    (HERE, "build_gene_evidence_table_v3.py", []),
    (HERE, "build_ctd_pair_shared_genes_v3.py", []),
    (HERE, "classify_assay_roles_v1.py", ["--overwrite"]),
    (HERE, "build_shared_nodes_v1.py", ["--overwrite"]),
    (HERE, "build_combination_candidates_v1.py", []),
    (HERE, "build_report_figures_v1.py", []),
    (HERE, "build_method_comparison_figure_v1.py", ["--overwrite"]),
    (HERE, "build_ctd_sensitivity_v1.py", ["--overwrite"]),
    (HERE, "build_ctd_sensitivity_figure_v1.py", ["--overwrite"]),
    (HERE, "build_assay_roles_figure_v1.py", ["--overwrite"]),
    (HERE, "build_cpic_population_figure_v1.py", ["--overwrite"]),
    (HERE, "build_y_confound_figure_v1.py", ["--overwrite"]),
    (HERE, "build_upset_figure_v1.py", ["--overwrite"]),
    (HERE, "build_docking_figure_v1.py", ["--overwrite"]),
    (HERE, "build_docking_size_figure_v1.py", ["--overwrite"]),
    (HERE, "build_pxr_measurements_figure_v1.py", ["--overwrite"]),
    (SKILL, "build_report_facts.py", []),
    (SKILL, "build_data_dictionary.py", []),
]

# The docking step is deliberately left out of BUILD_STEPS. It takes about
# half an hour and it calls an external binary, AutoDock Vina, whose output
# depends on the build and the processor as well as on the seed. Re-running it
# here would make this check fail for a reason that has nothing to do with the
# analysis. `experiment/run_docking_v1.py` rebuilds the docking outputs when
# they are wanted, and `experiment/docking_log_v1.md` records the engine
# version and settings so that a reader can tell what produced them. The
# The two docking FIGURES are checked, because they are drawn by matplotlib
# from the committed csv files and do not call Vina; only the csv files
# themselves are left out. The docking csv files are therefore not in TRACKED: they are reproducible
# in the sense that the procedure is fixed and written down, not in the sense
# that the bytes come back identical on another machine. The report says so.

# outputs whose bytes should not change when rebuilt from the same inputs
TRACKED = [
    (DATA, "gene_evidence_table_v3.csv"),
    (DATA, "gene_evidence_db_coverage_v3.csv"),
    (DATA, "ctd_pair_shared_genes_v3.csv"),
    (DATA, "ctd_pair_shared_genes_long_v3.csv"),
    (DATA, "combination_candidates_v1.csv"),
    (DATA, "pubchem_assay_roles_v1.csv"),
    (DATA, "pubchem_role_summary_v1.csv"),
    (DATA, "chemical_node_sets_v1.csv"),
    (DATA, "pair_shared_nodes_v1.csv"),
    (DATA, "method_comparison_v1.csv"),
    (DATA, "ctd_sensitivity_v1.csv"),
    (DATA, "compound_enzyme_links_v1.csv"),
    (HERE, "fig_01_db_coverage.png"),
    (HERE, "fig_02_psychiatric_landscape.png"),
    (HERE, "fig_03_variability.png"),
    (HERE, "fig_04_mechanism_chain.png"),
    (HERE, "fig_05_integration_map.png"),
    (HERE, "fig_06_literature_support.png"),
    (HERE, "fig_07_combination_axes.png"),
    (HERE, "fig_08_method_comparison_v1.png"),
    (HERE, "fig_09_ctd_sensitivity_v1.png"),
    (HERE, "fig_12_assay_roles_v1.png"),
    (HERE, "fig_13_cpic_populations_v1.png"),
    (HERE, "fig_14_y_confound_v1.png"),
    (HERE, "fig_16_gene_set_overlap_v1.png"),
    (HERE, "fig_10_docking_two_enzymes_v1.png"),
    (HERE, "fig_11_docking_score_vs_size_v1.png"),
    (HERE, "fig_15_pxr_cyp_measurements_v1.png"),
    (SKILL, "report_facts.md"),
]

LOGS = [
    (HERE, "opentargets_log_v1.md"),
    (HERE, "gwas_catalog_log_v1.md"),
    (HERE, "uniprot_variation_log_v1.md"),
    (HERE, "chembl_log_v1.md"),
    (HERE, "europepmc_log_v1.md"),
    (HERE, "gene_evidence_v3_log.md"),
    (HERE, "ctd_pair_shared_genes_log_v3.md"),
    (HERE, "cpic_log_v1.md"),
    (HERE, "pubchem_bioassay_log_v1.md"),
    (HERE, "reactome_log_v1.md"),
    (HERE, "aopwiki_log_v1.md"),
    (HERE, "combination_candidates_log_v1.md"),
    (HERE, "report_figures_log_v1.md"),
    (HERE, "method_notes_v1.md"),
    (HERE, "assay_roles_log_v1.md"),
    (HERE, "substrate_literature_log_v1.md"),
    (HERE, "docking_inputs_log_v1.md"),
    (HERE, "docking_log_v1.md"),
]


# report_facts.md quotes this very check's two results, and report_facts.md is
# itself one of the outputs this check compares. That is a loop: one failed run
# writes "28 identical, 1 changed" into the fact sheet, the next run writes 29
# and 0, and the file differs from the run before for ever, alternating between
# the two. The two lines that come out of this file are blanked before the
# fact sheet is hashed, so the check measures the build and not its own last
# verdict (attempt_log.md row 98).
SELF_REFERENTIAL = re.compile(
    r"^\| `n_tracked_outputs_(?:identical|changed)` \|.*$",
    re.MULTILINE)


def sha(path):
    if not os.path.exists(path):
        return None
    if os.path.basename(path) == "report_facts.md":
        with io.open(path, encoding="utf-8") as f:
            body = SELF_REFERENTIAL.sub("| (this check's own result) |",
                                        f.read())
        return hashlib.sha256(body.encode("utf-8")).hexdigest()
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# The pinned versions, read from requirements.txt so there is one copy of
# them, and the versions actually installed. A figure rebuilt by another
# matplotlib differs by a byte or two in its metadata and compression while
# showing the same thing, so a version mismatch is the first thing to say
# when a png comes back CHANGED: a grader on matplotlib 3.10.9 saw
# "PROBLEMS: 16" and the explanation was eight lines down in the README
# (attempt_log.md row 111).
def versions():
    """({package: pinned}, {package: installed or None}) for the two pins."""
    pinned, installed = {}, {}
    req = os.path.join(HERE, "..", "requirements.txt")
    if os.path.exists(req):
        for line in open(req, encoding="utf-8"):
            m = re.match(r"^([A-Za-z0-9_.-]+)==([0-9][^\s#]*)", line.strip())
            if m and m.group(1).lower() in ("matplotlib", "numpy"):
                pinned[m.group(1).lower()] = m.group(2)
    for name in pinned:
        try:
            installed[name] = importlib.metadata.version(name)
        except Exception:
            installed[name] = None
    return pinned, installed


def version_note(pinned, installed):
    """One line naming what is installed against what is pinned."""
    parts = []
    for name, want in sorted(pinned.items()):
        have = installed.get(name)
        mark = "" if have == want else "  <- not the pinned version"
        parts.append(f"{name} {have or 'not installed'} "
                     f"(pinned {want}){mark}")
    return "; ".join(parts)


def off_pin(pinned, installed):
    return [n for n, want in pinned.items() if installed.get(n) != want]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-build", action="store_true")
    args = ap.parse_args()

    problems = []
    lines = ["# Reproduction check", "",
             f"Run {date.today().isoformat()} by `experiment/verify_reproduction.py`.",
             "", "No network calls. Collection scripts were not run; the committed "
             "tables in `data/` are the inputs.", ""]

    pinned, installed = versions()
    note = version_note(pinned, installed)
    stale = off_pin(pinned, installed)
    print(note)
    if stale:
        print("the figure step is pinned to those versions; png rows below "
              "may read CHANGED for that reason alone")

    before = {(d, n): sha(os.path.join(d, n)) for d, n in TRACKED}

    if not args.no_build:
        lines.append("## Build steps\n")
        lines.append("| step | result |")
        lines.append("|---|---|")
        for folder, script, extra in BUILD_STEPS:
            path = os.path.join(folder, script)
            if not os.path.exists(path):
                lines.append(f"| `{script}` | MISSING |")
                problems.append(f"{script} is missing")
                continue
            r = subprocess.run([sys.executable, "-I", script] + extra, cwd=folder,
                               capture_output=True, text=True)
            ok = r.returncode == 0
            lines.append(f"| `{script}` | {'ok' if ok else 'FAILED'} |")
            if not ok:
                problems.append(f"{script} exited {r.returncode}: "
                                f"{r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ''}")
            print(f"{'ok  ' if ok else 'FAIL'} {script}")

        lines.append("\n## Byte-level comparison of rebuilt outputs\n")
        lines.append(f"Running under {note}.\n")
        lines.append("| output | status |")
        lines.append("|---|---|")
        for key in TRACKED:
            folder, name = key
            after = sha(os.path.join(folder, name))
            old = before[key]
            if after is None:
                status = "NOT PRODUCED"
                problems.append(f"{name} was not produced")
            elif old is None:
                status = "new (no committed copy to compare)"
            elif old == after:
                status = "identical"
            else:
                status = "CHANGED"
                why = ""
                if name.endswith(".png") and stale:
                    why = (f" - expected on this machine: {note}. A figure "
                           f"rebuilt by another matplotlib differs in its "
                           f"metadata and compression while showing the same "
                           f"thing. The tables and the fact sheet rebuild "
                           f"byte for byte on the standard library alone, so "
                           f"a run where only the png rows are CHANGED has "
                           f"reproduced everything the report's numbers come "
                           f"from")
                problems.append(f"{name} changed when rebuilt{why}")
            lines.append(f"| `{name}` | {status} |")
            print(f"{status:>12}  {name}")

    lines.append("\n## Self-checks reported by each log\n")
    lines.append("| log | FAIL rows | CHECK rows |")
    lines.append("|---|---|---|")
    for folder, name in LOGS:
        path = os.path.join(folder, name)
        if not os.path.exists(path):
            lines.append(f"| `{name}` | - | log absent |")
            continue
        text = open(path, encoding="utf-8").read()
        fails = len(re.findall(r"\|\s*FAIL\s*\|", text))
        checks = len(re.findall(r"\|\s*CHECK\s*\|", text))
        lines.append(f"| `{name}` | {fails} | {checks} |")
        if fails:
            problems.append(f"{name} reports {fails} failed self-check(s)")

    # The instruction files are part of what is being reproduced: a grader
    # hands the repository to a model and the model follows them. A stale cap
    # or a stale count in there breaks the run just as surely as a bad CSV,
    # and three of those were found by a person reading rather than by a
    # check (attempt_log.md row 91). This is a check, not a build step, so it
    # does not change the build-step count.
    lines.append("\n## Instruction files against the scripts that enforce them\n")
    rc = subprocess.run([sys.executable,
                         os.path.join(HERE, "check_instructions_v1.py")],
                        capture_output=True, text=True)
    out = (rc.stdout or "").strip()
    lines.append("```")
    lines.append(out if out else "(no output)")
    lines.append("```")
    print(("ok   " if rc.returncode == 0 else "FAIL ")
          + "check_instructions_v1.py")
    if rc.returncode != 0:
        problems.append("the instruction files disagree with "
                        "build_report.py or report_facts.md; see above")

    lines.append("\n## Verdict\n")
    if problems:
        lines.append(f"**{len(problems)} problem(s) found.**\n")
        for p in problems:
            lines.append(f"- {p}")
    else:
        lines.append("Everything rebuilt from the committed data, byte for byte, "
                     "and no self-check reported a failure.")

    with open(os.path.join(HERE, "reproduction_check.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    pngs = [p for p in problems if ".png changed when rebuilt" in p]
    if problems and stale and len(pngs) == len(problems):
        tail = (f"\nEvery one of them is a figure, and this machine is not on "
                f"the pinned versions: {note}. Install them "
                f"(`pip install -r requirements.txt`) to compare the figures "
                f"byte for byte. Everything the report's numbers come from - "
                f"the tables and the fact sheet - rebuilt identically here "
                f"without them.")
        lines.append(tail)
        print(tail)

    print(f"\n{'PROBLEMS: ' + str(len(problems)) if problems else 'all clear'}"
          f" - written to experiment/reproduction_check.md")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
