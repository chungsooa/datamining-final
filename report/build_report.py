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
    "abstract": (150, 250),
    "summary": (200, 300),
    "databases": (600, 900),
    "link": (600, 900),
    "combination": (1000, 1400),
    "psychiatric": (450, 600),
    "variation": (450, 600),
    "attempt": (550, 700),
    # Limitations is 120 words of prose, not 600. The caveats go in a table,
    # which this script does not count, because 18 caveats written out as
    # sentences overran the old cap in every draft (SKILL.md section 6).
    "limitation": (100, 120),
}

BANNED = ["proves", "proven", "demonstrates", "demonstrate", "confirms",
          "confirm", "establishes", "clearly shows", "safe", "dangerous",
          "causes", "caused by",
          # ranking language: all three methods route through CTD, so no
          # ordering is endorsed (SKILL.md 5.2 rule 3)
          "rank", "ranks", "ranked", "ranking", "top-ranked",
          "highest-ranked", "best candidate",
          # effect-size language: no database here holds an observation of the
          # two compounds measured together, so no combined effect can be
          # sized or classified (SKILL.md 5.1 rules 0.3 and 2). A negated use
          # is allowed and is in fact required, and NEGATED below lets it by.
          "greater than additive", "more than additive", "supra-additive",
          "sub-additive", "synergistic", "synergism", "synergise",
          "synergize", "potentiate", "potentiates", "potentiation",
          "enhances the effect of"]

# The section headings the report must carry, in this order and spelled this
# way. Without them the word budget below matches nothing and a report can run
# to any length unchecked, which is what happened to the first draft.
HEADINGS = [
    "## Abstract",
    "## 1. Summary",
    "## 2. Databases and what was extracted",
    "## 3. How the data were linked",
    "## 4. Combination and plausibility",
    "## 5. Psychiatric association",
    "## 6. Interindividual variation",
    "## 7. Attempts and corrections",
    "## 8. Limitations",
    "## 9. References",
]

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
    (r"fig_08_method_comparison_v1",
     "R3: the three-method comparison figure is missing. It is half of the "
     "required content and belongs in section 4, right after the combination "
     "is proposed (SKILL.md section 3.1)"),
    (r"five places|5 places",
     "R3: say that a pair's position changes by up to five places between the "
     "three methods (SKILL.md 5.1 rule 1)"),
    (r"six of the ten|6 of the 10|six of ten",
     "R3: say that six of the ten pairs tie under method 3, and write a tie "
     "as a tie (SKILL.md 5.1 rule 1)"),
    (r"fig_10_docking_two_enzymes_v1",
     "R3: the docking figure is missing. It is the only calculation this "
     "project ran itself and belongs in section 4 (SKILL.md 5.1.2)"),
    (r"fig_09_ctd_sensitivity_v1",
     "section 7: the sensitivity test that removes CTD has a figure and it "
     "belongs with the attempts and corrections"),
    (r"fig_11_docking_score_vs_size_v1",
     "R3: the score-versus-size figure is the evidence that a docking score "
     "may not be used as an ordering, and it belongs right after the docking "
     "passage (SKILL.md section 3.1, Figure 8)"),
    (r"fig_12_assay_roles_v1",
     "R3: the assay-role figure has to come before any compound is called an "
     "inhibitor, because the same label Active means a different claim on an "
     "inhibition, a gene-expression and a receptor assay (SKILL.md 5.1)"),
    (r"fig_13_cpic_populations_v1",
     "section 6: the CPIC population figure is the extra-credit evidence for "
     "interindividual variation (SKILL.md section 3.1, Figure 13)"),
    (r"fig_15_pxr_cyp_measurements_v1",
     "R3: the PXR and CYP3A4 concentrations belong in a figure, not in a "
     "sentence. Insert it where the mechanism is described and write 'the "
     "values are in Figure N' (SKILL.md 5.1.3)"),
    (r"fig_14_y_confound_v1",
     "section 2: the Y-linked confound check has a figure, and the reason the "
     "seven Y genes are set aside has to be shown, not asserted"),
    (r"49|forty-nine",
     "section 2: give both Reactome counts, 49 significant pathways on all 24 "
     "genes and 5 on the 17 that are not Y-linked"),
    (r"CYP2C19",
     "R3: the second docking target has to be named, with the reason it was "
     "added (SKILL.md 5.1.2 rule 6)"),
    (r"predicted",
     "R3: a docking score is predicted, not measured, and the report must "
     "use that verb for it (SKILL.md 5.1.2 rule 0)"),
    (r"re-dock|redock|RMSD",
     "R3: the re-docking check is what says how far the docking can be "
     "trusted, and it must be reported beside the scores"),
    (r"ketoconazole|ticlopidine",
     "R3: the positive controls and their measured evidence belong beside "
     "the compounds (SKILL.md 5.1.2 rule 3)"),
    (r"not .{0,40}compar|cannot .{0,40}compar|separately",
     "R3: the report must say that the two enzymes' scores are not "
     "comparable with each other (SKILL.md 5.1.2 rule 1)"),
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
        raw = re.findall(r"\d[\d,.]*", f.read())
        # a number written 18,376 in the report is 18376 in report_facts, so
        # both sides are compared without thousands separators
        return {t for t in raw} | {t.replace(",", "") for t in raw}


def check(text, strict):
    problems, notes = [], []

    secs = sections(text)
    # A check that silently skips what it cannot match reports "no problem"
    # for a section it never looked at. That is how the first draft's section
    # 8 passed at six times its cap (attempt_log.md rows 3 and 33), so the
    # count of what was actually checked is printed beside the result.
    checked = 0
    for head, body in secs:
        low = head.lower()
        # Only a report section carries a budget. The title is a heading too,
        # and "A shared clearance route links ..." should not be read as the
        # linking section.
        if not (low.startswith("abstract") or low[:1].isdigit()):
            continue
        for key, (target, cap) in BUDGET.items():
            if key in low:
                n = words(body)
                mark = "OVER" if n > cap else "ok"
                notes.append(f"  {mark:5} {head[:38]:40} {n:>5} words "
                             f"(target {target}, cap {cap})")
                checked += 1
                if n > cap:
                    problems.append(
                        f"section '{head}' is {n} words, over its {cap} cap. "
                        f"Cut sentences and move the content into a table; do "
                        f"not delete a table to keep prose.")
                break

    low_text = text.lower()
    # A banned word used to deny the thing is fine, and is in fact required:
    # the figure captions say "it is coverage, not a ranking". Only an
    # affirmative use is a problem.
    NEGATED = re.compile(r"(not|never|no|without|neither|nor|rather than|"
                         r"instead of|cannot|can't|is not a|are not)\W+(\w+\W+){0,3}$")
    for w in BANNED:
        for m in re.finditer(r"\b" + re.escape(w) + r"\b", low_text):
            if NEGATED.search(low_text[max(0, m.start() - 60):m.start()]):
                continue
            line = text[:m.start()].count("\n") + 1
            problems.append(f"line {line}: banned word '{w}' "
                            f"(SKILL.md section 6)")

    for h in HEADINGS:
        if h not in text:
            problems.append(f"missing section heading '{h}'. The headings are "
                            f"fixed so the word budget can be applied "
                            f"(SKILL.md section 6)")
    unbudgeted = [head for head, _ in secs
                  if head.startswith(tuple("123456789"))
                  and not any(k in head.lower() for k in BUDGET)]
    for head in unbudgeted:
        problems.append(f"section '{head}' matches no entry in the word "
                        f"budget, so its length was never checked. Use the "
                        f"headings in SKILL.md section 6.")

    for pat, why in REQUIRED:
        if not re.search(pat, text, re.IGNORECASE):
            problems.append(f"missing required content - {why}")

    # Exactly one combination. A second candidate beside the first makes both
    # look weak and leaves the reader without an answer (SKILL.md 5.1 rule 0.2).
    second = re.compile(r"\b(deltamethrin|bifenthrin|prallethrin)\s+"
                        r"(?:plus|and|\+|with)\s+(?:piperonyl butoxide|PBO)\b",
                        re.IGNORECASE)
    for m in second.finditer(text):
        line = text[:m.start()].count("\n") + 1
        problems.append(
            f"line {line}: '{m.group(0)}' reads as a second proposed "
            f"combination. Exactly one is proposed, permethrin + piperonyl "
            f"butoxide (SKILL.md 5.1 rule 0.2). Another pair may appear only "
            f"in the method comparison, named as a position and not as a "
            f"candidate.")

    # No run of bare concentrations in the prose. The first draft wrote
    # "11.2 uM, 7.94, 39.8, 44.7, 50.1 ..." which no reader can hold; those
    # records are fig_15 now (SKILL.md 5.1.3).
    runs = re.compile(r"\d+(?:\.\d+)?\s*(?:uM|µM)?\s*,\s*"
                      r"\d+(?:\.\d+)?\s*(?:uM|µM)?\s*,\s*"
                      r"\d+(?:\.\d+)?\s*(?:uM|µM)?\s*,\s*"
                      r"\d+(?:\.\d+)?")
    for m in runs.finditer(text):
        before = text[:m.start()]
        if before.rstrip().endswith("|") or "\n|" in text[m.start():m.end()]:
            continue                      # a table row is where numbers belong
        line = before.count("\n") + 1
        if text.split("\n")[line - 1].lstrip().startswith("|"):
            continue
        problems.append(
            f"line {line}: '{m.group(0)[:40]}...' is a run of four or more "
            f"values in prose. Concentrations go in "
            f"fig_15_pxr_cyp_measurements_v1.png and the sentence says where "
            f"to look (SKILL.md 5.1.3)")

    # fig_07 pools inhibition records with gene-expression records in one
    # bar, which is the error attempt_log.md row 21 corrected. Using it as
    # evidence would put the report at odds with its own correction
    # (SKILL.md section 3.1).
    for m in re.finditer(r"fig_07_combination_axes", text):
        line = text[:m.start()].count("\n") + 1
        problems.append(
            f"line {line}: fig_07_combination_axes.png is not used in the "
            f"report. It counts inhibition records and gene-expression "
            f"records in one bar, which is the error corrected in "
            f"attempt_log.md row 21. The role split is "
            f"fig_12_assay_roles_v1.png (SKILL.md section 3.1)")

    # Caption numbers run in order of appearance (SKILL.md section 3.1).
    caps = [int(n) for n in re.findall(r"(?:\*\*)?Figure (\d+)\.", text)]
    if caps != sorted(set(caps)) or (caps and caps[0] != 1):
        problems.append(
            f"figure caption numbers are {caps}, which is not 1, 2, 3 ... in "
            f"order of appearance. Keep the file names and renumber the "
            f"captions (SKILL.md section 3.1)")

    # The caveats belong in a table, which is why the prose cap is 120 words.
    for head, body in secs:
        if "limitation" in head.lower():
            if not any(l.strip().startswith("|") for l in body.splitlines()):
                problems.append(
                    "section 8 has no table. The caveats go in a table with "
                    "columns # / caveat / what it affects, and only the "
                    "reading of it is prose (SKILL.md section 6)")

    # every number in the report should trace to report_facts.md
    known = facts_numbers()
    if known is None:
        notes.append("  note  report_facts.md not found; number check skipped")
    else:
        unknown = []
        for m in re.finditer(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])", text):
            tok = m.group(0)
            if (tok in known or tok.replace(",", "") in known
                    or len(tok.replace(",", "")) <= 1):
                continue
            line_start = text.rfind("\n", 0, m.start()) + 1
            if text[line_start:line_start + 6].lstrip().startswith("#"):
                continue  # a heading number is not a claim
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
            if before.endswith(("-", "/", ".")) or after.startswith(("-", "/")):
                continue
            unknown.append((text[:m.start()].count("\n") + 1, tok))
        for line, tok in unknown[:40]:
            problems.append(f"line {line}: number '{tok}' is not in "
                            f"report_facts.md (SKILL.md section 2, G3)")
        if len(unknown) > 40:
            problems.append(f"... and {len(unknown) - 40} more numbers not in "
                            f"report_facts.md")

    report_sections = [h for h, _ in secs
                       if h.lower().startswith("abstract") or h[:1].isdigit()]
    notes.append(f"  budget applied to {checked} of {len(report_sections)} "
                 f"report sections (a section the budget cannot match is a "
                 f"section whose length was never checked)")
    total = sum(words(b) for _, b in secs)
    notes.append(f"  total prose: {total} words "
                 f"(target about 3,950; cap 5,520)")
    if total > 5520:
        problems.append(f"total is {total} words, over the 5,520 cap")

    print("word budget")
    print("\n".join(notes))
    if problems:
        print(f"\n{len(problems)} problem(s):")
        for p in problems:
            print("  - " + p)
    else:
        print("\nno problems found by the mechanical checks")
    return problems


# A figure at full body width eats most of a page, and the brief gives a
# tie-break to the shorter report. Every image is therefore inserted at
# FIG_WIDTH_IN inches, about three quarters of the 6.3 inch body width of a
# default A4 page with 1 inch margins. Captions stay full width.
FIG_WIDTH_IN = 4.5
PAGE_CAP = 20

IMG = re.compile(r"(!\[[^\]]*\]\([^)]+\))(\{[^}]*\})?")


def size_images(text):
    """Give every image an explicit width, keeping one it already has."""
    n = [0]

    def sub(m):
        attr = m.group(2)
        if attr and "width" in attr:
            return m.group(0)
        n[0] += 1
        if attr:
            return m.group(1) + attr[:-1] + f" width={FIG_WIDTH_IN}in}}"
        return m.group(1) + f"{{width={FIG_WIDTH_IN}in}}"

    out = IMG.sub(sub, text)
    return out, n[0]


def page_count(pdf):
    """Pages in a pdf, or None when pdfinfo is not installed."""
    if not shutil.which("pdfinfo"):
        return None
    r = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True)
    m = re.search(r"^Pages:\s+(\d+)", r.stdout, re.M)
    return int(m.group(1)) if m else None


def convert(src=SRC, stem="report"):
    if not shutil.which("pandoc"):
        print("pandoc not found; cannot convert. Install pandoc or convert "
              "report.md by hand.")
        return 1
    with open(src, encoding="utf-8") as f:
        sized, n_sized = size_images(f.read())
    tmp = os.path.join(HERE, f".{stem}.sized.md")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(sized)
    print(f"figures given an explicit width of {FIG_WIDTH_IN} in: {n_sized}")

    docx = os.path.join(HERE, f"{stem}.docx")
    pdf = os.path.join(HERE, f"{stem}.pdf")
    base = ["pandoc", tmp, "--resource-path",
            os.pathsep.join([HERE, os.path.join(ROOT, "experiment")]),
            "--toc", "--toc-depth=2"]
    subprocess.run(base + ["-o", docx], check=True, cwd=ROOT)
    print(f"wrote {os.path.relpath(docx, ROOT)}")
    os.remove(tmp)
    # LibreOffice gives a pdf that matches the docx, which is what gets read
    if shutil.which("soffice"):
        subprocess.run(["soffice", "--headless", "--convert-to", "pdf",
                        "--outdir", HERE, docx],
                       check=False, stdout=subprocess.DEVNULL)
        if os.path.exists(pdf):
            print(f"wrote {os.path.relpath(pdf, ROOT)}")
            pages = page_count(pdf)
            if pages is None:
                print("pdfinfo not installed; page count not measured")
            else:
                print(f"pages: {pages} (cap {PAGE_CAP})")
                if pages > PAGE_CAP:
                    print(f"OVER: the report is {pages - PAGE_CAP} page(s) "
                          "over the cap. Do not shrink the figures or the "
                          "type. Look first for two figures that show the "
                          "same comparison and drop one (SKILL.md section "
                          "3.1), then move prose into a table.")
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
