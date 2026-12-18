"""Turn the written report into the file the brief asks for, and refuse to do
it while the report breaks the rules in skill/evidence-report/SKILL.md.

The brief wants a docx or pdf of at most 20 pages. The model writes Markdown,
so this script does two jobs:

  --check    count words per section against the budget in SKILL.md §6 and
             run the mechanical checks that do not need judgement
  (default)  run the checks, then convert report.md to report.docx and
             report.pdf with the figures embedded

The checks are deliberately mechanical. They cannot tell whether a sentence
is true; they can tell whether a banned word was used, whether a section ran
over budget, and whether a number appears that is not in report_facts.md.

Usage:
    python3 report/build_report.py --check
    python3 report/build_report.py
"""

import argparse
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SKILL = os.path.join(ROOT, "skill")
SRC = os.path.join(HERE, "report.md")

# SKILL.md section 6. Keys are matched against the heading text, lowercased.
BUDGET = {
    "summary": (200, 300),
    "databases": (600, 900),
    "link": (600, 900),
    "combination": (900, 1200),
    "psychiatric": (450, 600),
    "variation": (450, 600),
    "attempt": (450, 600),
    "limitation": (450, 600),
}

BANNED = ["proves", "proven", "demonstrates", "demonstrate", "confirms",
          "confirm", "establishes", "clearly shows", "safe", "dangerous",
          "causes", "caused by",
          # ranking language: all three methods route through CTD, so no
          # ordering is endorsed (SKILL.md 5.2 rule 3)
          "rank", "ranks", "ranked", "ranking", "top-ranked",
          "highest-ranked", "best candidate"]

# Claims the brief requires. Each is a pattern that must appear somewhere.
REQUIRED = [
    (r"method", "R3: the three-method comparison must be described"),
    (r"position", "R3: results must be described as positions, not ranks"),
    (r"decamethrin", "R1: say that decamethrin was merged into deltamethrin"),
    (r"cypermethrin", "R1: say why cypermethrin is not a study compound"),
    (r"additive|synergis|antagonis",
     "R3: must say that additive/synergistic/antagonistic was not classified"),
    (r"piperonyl butoxide", "R3: piperonyl butoxide and its counter-example"),
    (r"Entrez", "R2: the join identifier must be named"),
    (r"doi|DOI|PMID", "R4: external literature needs DOI or PMID"),
    # R3 must actually propose a combination. Withdrawing the ranking changed
    # how the combination is chosen, not whether one is given; a report that
    # only says no ordering is possible leaves a required item empty.
    (r"permethrin", "R3: the proposed combination is permethrin + piperonyl "
                    "butoxide and must be named (SKILL.md 5.1 rule 0.1)"),
    (r"inhibit", "R3: the roles must be separated - piperonyl butoxide is the "
                 "measured inhibitor (SKILL.md 5.1 rule 0.1)"),
    (r"substrate", "R3: the other role is substrate, and the report must say "
                   "that substrate status was not measured here"),
    (r"29779438|24548679",
     "R3: the substrate leg must be cited by PMID, from papers that were "
     "read, not by how many articles a search returns (SKILL.md 5.1.1)"),
    (r"induc",
     "R3: piperonyl butoxide has induction records on the enzyme it "
     "inhibits; that counter-evidence belongs in the same section"),
    (r"19249324",
     "R3: the paper reporting that pyrethroids themselves induce CYP3A4 is "
     "counter-evidence and must be cited beside the supporting papers"),
    (r"29537356",
     "R3: the paper reporting that human clearance of these pyrethroids runs "
     "mainly through carboxylesterases must be cited where the combination "
     "is proposed"),
    (r"carboxylesterase|\bCES\b",
     "R3: CYP3A4 is not the only human clearance route and the report must "
     "say so in the section that proposes the combination"),
    (r"cis-|trans-|isomer",
     "R3: the clearance route depends on the permethrin isomer, and this "
     "project's extracts do not distinguish them"),
    (r"propose|proposed|rationale",
     "R3: the combination must be proposed explicitly, on a mechanistic "
     "rationale rather than on an ordering"),
    (r"[Ii]nactive",
     "R3: the Inactive records are counter-evidence and must be reported "
     "beside the Active ones (SKILL.md 5.1 rule 3)"),
    (r"52918-63-5", "R1: the canonical CAS behind the decamethrin merge"),
    (r"stereochem",
     "R1: the merge is a curation decision; the stereochemistry difference "
     "between the two CAS records must be stated"),
]


def sections(text):
    """Split on level-1 and level-2 headings, returning (heading, body)."""
    parts, cur, buf = [], "(before first heading)", []
    for line in text.splitlines():
        if re.match(r"^#{1,2}\s+\S", line):
            parts.append((cur, "\n".join(buf)))
            cur, buf = line.lstrip("# ").strip(), []
        else:
            buf.append(line)
    parts.append((cur, "\n".join(buf)))
    return [p for p in parts if p[1].strip() or p[0] != "(before first heading)"]


def words(body):
    """Words of prose. Table rows and image lines are not prose and the page
    budget already accounts for them separately."""
    out = []
    for line in body.splitlines():
        st = line.strip()
        if st.startswith("|") or st.startswith("!["):
            continue
        out += re.findall(r"[A-Za-z][A-Za-z'-]*", st)
    return len(out)


def facts_numbers():
    path = os.path.join(SKILL, "report_facts.md")
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return set(re.findall(r"\d[\d,.]*", f.read()))


def check(text, strict):
    problems, notes = [], []

    secs = sections(text)
    for head, body in secs:
        low = head.lower()
        for key, (target, cap) in BUDGET.items():
            if key in low:
                n = words(body)
                mark = "OVER" if n > cap else "ok"
                notes.append(f"  {mark:5} {head[:38]:40} {n:>5} words "
                             f"(target {target}, cap {cap})")
                if n > cap:
                    problems.append(
                        f"section '{head}' is {n} words, over its {cap} cap. "
                        f"Cut sentences and move the content into a table; do "
                        f"not delete a table to keep prose.")
                break

    low_text = text.lower()
    for w in BANNED:
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", low_text):
            line = text[:m.start()].count("\n") + 1
            problems.append(f"line {line}: banned word '{w}' "
                            f"(SKILL.md section 6)")

    for pat, why in REQUIRED:
        if not re.search(pat, text, re.IGNORECASE):
            problems.append(f"missing required content - {why}")

    # every number in the report should trace to report_facts.md
    known = facts_numbers()
    if known is None:
        notes.append("  note  report_facts.md not found; number check skipped")
    else:
        unknown = []
        for m in re.finditer(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])", text):
            tok = m.group(0)
            if tok in known or len(tok.replace(",", "")) <= 1:
                continue
            # years and figure numbers are not claims
            if re.fullmatch(r"(19|20)\d\d", tok) or tok in {"0", "1", "2"}:
                continue
            # neither is an identifier: a PMID, a DOI, a CAS number, a
            # database accession or anything inside a URL points at a record,
            # it does not assert a quantity
            before = text[max(0, m.start() - 40):m.start()]
            after = text[m.end():m.end() + 2]
            if re.search(r"(pmid|pmcid|pmc|doi|cas|cid|sid|aid|r-hsa-|hsa|"
                         r"gse|chembl|efo|mondo|ensg|rs)[\s:.\-/]*$",
                         before, re.IGNORECASE):
                continue
            if re.search(r"https?://\S*$|\]\(\S*$", before):
                continue
            # part of a hyphenated identifier such as 52918-63-5
            if before.endswith("-") or after.startswith("-"):
                continue
            unknown.append((text[:m.start()].count("\n") + 1, tok))
        for line, tok in unknown[:40]:
            problems.append(f"line {line}: number '{tok}' is not in "
                            f"report_facts.md (SKILL.md section 2, G3)")
        if len(unknown) > 40:
            problems.append(f"... and {len(unknown) - 40} more numbers not in "
                            f"report_facts.md")

    total = sum(words(b) for _, b in secs)
    notes.append(f"  total prose: {total} words "
                 f"(target about 4,100; cap 5,700)")
    if total > 5700:
        problems.append(f"total is {total} words, over the 5,700 cap")

    print("word budget")
    print("\n".join(notes))
    if problems:
        print(f"\n{len(problems)} problem(s):")
        for p in problems:
            print("  - " + p)
    else:
        print("\nno problems found by the mechanical checks")
    return problems


def convert():
    if not shutil.which("pandoc"):
        print("pandoc not found; cannot convert. Install pandoc or convert "
              "report.md by hand.")
        return 1
    docx = os.path.join(HERE, "report.docx")
    pdf = os.path.join(HERE, "report.pdf")
    base = ["pandoc", SRC, "--resource-path",
            os.pathsep.join([HERE, os.path.join(ROOT, "experiment")]),
            "--toc", "--toc-depth=2"]
    subprocess.run(base + ["-o", docx], check=True, cwd=ROOT)
    print(f"wrote {os.path.relpath(docx, ROOT)}")
    # LibreOffice gives a pdf that matches the docx, which is what gets read
    if shutil.which("soffice"):
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf",
                        "--outdir", HERE, docx],
                       check=False, stdout=subprocess.DEVNULL)
        if os.path.exists(pdf):
            print(f"wrote {os.path.relpath(pdf, ROOT)}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="run the checks and stop")
    ap.add_argument("--force", action="store_true",
                    help="convert even though checks failed")
    a = ap.parse_args()

    if not os.path.exists(SRC):
        print(f"{os.path.relpath(SRC, ROOT)} does not exist yet. Solar Pro4 "
              f"writes it by following skill/evidence-report/SKILL.md.")
        return 1
    with open(SRC, encoding="utf-8") as f:
        text = f.read()

    problems = check(text, strict=not a.check)
    if a.check:
        return 1 if problems else 0
    if problems and not a.force:
        print("\nnot converting while the checks fail. Fix the rules in "
              "skill/evidence-report/SKILL.md and regenerate the report; do "
              "not edit report.md by hand. Use --force only to see the "
              "layout.")
        return 1
    return convert()


if __name__ == "__main__":
    sys.exit(main())
