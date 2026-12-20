#!/usr/bin/env python3
"""Check the instruction files against the values they are supposed to quote.

Three times now a number has been changed in one file and left stale in
another: the word caps in SKILL.md section 6 against outline.md against
build_report.py (attempt_log.md rows 74 and 84), and section 9's cap in three
places (row 91). Every one of those was found by a person reading, which is
not a check.

This script fails if:
  * the cap table in SKILL.md section 6 disagrees with build_report.py's BUDGET
  * the cap table in outline.md disagrees with it
  * a totals row disagrees with the sum of its own column
  * an instruction file states a number for n_databases, n_build_steps_rerun
    or n_tracked_outputs_identical that disagrees with report_facts.md

It does not try to read every number in prose. It checks the ones that have
actually gone stale, and the tables are the place numbers are supposed to live.

Usage: python3 experiment/check_instructions_v1.py
"""
import importlib.util
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def _build_report():
    spec = importlib.util.spec_from_file_location(
        "build_report", os.path.join(ROOT, "report", "build_report.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_budget():
    return _build_report().BUDGET


def load_required():
    return _build_report().REQUIRED


# Heading text in each table -> BUDGET key. Both tables name the same eleven
# sections, in the same order, in two languages.
KEYS = ["abstract", "summary", "databases", "link", "mechanism",
        "combination", "psychiatric", "variation", "attempt", "limitation",
        "reference"]


def table_rows(text, start_pattern):
    """The (target, cap) pairs of the first cap table after start_pattern."""
    m = re.search(start_pattern, text)
    if not m:
        return None
    rows = []
    for line in text[m.end():].splitlines():
        st = line.strip()
        if not st.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip().strip("*_` ") for c in st.strip("|").split("|")]
        nums = [c.replace(",", "") for c in cells if
                re.fullmatch(r"\*{0,2}[\d,]+\*{0,2}", c.strip())]
        if len(nums) >= 2:
            rows.append((int(nums[0]), int(nums[1])))
    return rows


def main():
    budget = load_budget()
    want = [budget[k] for k in KEYS]
    total = (sum(lo for lo, _ in want), sum(hi for _, hi in want))
    problems = []

    checks = [
        ("skill/evidence-report/SKILL.md", r"\| 절 \| 목표 단어 \| 상한 단어"),
        # Anchor on the header row, not on the first row: an anchor that
        # matches a data row silently drops it, and the count then looks like
        # a missing section.
        ("skill/outline.md", r"\| heading \| target \| cap \|"),
    ]
    for rel, pat in checks:
        path = os.path.join(ROOT, rel)
        text = io.open(path, encoding="utf-8").read()
        rows = table_rows(text, pat)
        if rows is None:
            problems.append(f"{rel}: the word-cap table was not found. If it "
                            f"moved, this check has to move with it")
            continue
        body = [r for r in rows if r != total][:len(KEYS)]
        if len(body) < len(KEYS):
            problems.append(f"{rel}: the cap table has {len(body)} section "
                            f"rows, build_report.py has {len(KEYS)}")
            continue
        for key, got, exp in zip(KEYS, body, want):
            if got != exp:
                problems.append(
                    f"{rel}: section '{key}' reads target {got[0]}, cap "
                    f"{got[1]}; build_report.py's BUDGET says {exp[0]} and "
                    f"{exp[1]}. build_report.py is the one that enforces it")
        if total in rows:
            pass
        else:
            sums = [r for r in rows if r not in body]
            if sums:
                problems.append(
                    f"{rel}: the totals row reads {sums[0]}; the columns of "
                    f"this very table sum to {total}")

    # Facts that instruction files are allowed to name, and must get right.
    facts_path = os.path.join(ROOT, "skill", "report_facts.md")
    facts_text = io.open(facts_path, encoding="utf-8").read()
    facts = {}
    for m in re.finditer(r"\|\s*`([a-z0-9_:]+)`\s*\|\s*([\d,]+)\s*\|",
                         facts_text):
        facts[m.group(1)] = int(m.group(2).replace(",", ""))
    watched = ["n_databases", "n_build_steps_rerun",
               "n_tracked_outputs_identical"]
    # A quantity written as a word goes stale just as silently as a digit,
    # and the title example in outline.md carried "eleven public databases"
    # long after the count reached 18 (attempt_log.md row 91). The style rule
    # forbids word-numbers in the report, which is exactly why the
    # instruction files are where one survives.
    WORDNUM = {"eight": 8, "nine": 9, "ten": 10, "eleven": 11, "twelve": 12,
               "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
               "seventeen": 17, "eighteen": 18, "nineteen": 19, "twenty": 20}
    # Korean puts the counter after the number, so "빌드 17단계" and "바이트
    # 동일 28개" carry a count in a shape none of the first patterns matched.
    # Both were stale in the SKILL.md checklist - in the very line that tells
    # the model which reproduction numbers it may write (attempt_log.md row
    # 101). A phrase list per key, not one pattern, is what caught them.
    PHRASE = {
        "n_databases": [r"(\d{1,3}|" + "|".join(WORDNUM) +
                        r")\s*(?:개의?\s*)?(?:public\s+)?"
                        r"(?:데이터베이스|databases)"],
        "n_build_steps_rerun": [
            r"(\d{1,3})\s*(?:개의?\s*)?(?:빌드 단계|build steps)",
            r"빌드\s*(\d{1,3})\s*단계"],
        "n_tracked_outputs_identical": [
            r"(\d{1,3})\s*(?:개의?\s*)?(?:추적 산출물|tracked outputs)",
            r"바이트\s*동일(?:한)?\s*(?:산출물\s*)?(\d{1,3})\s*개",
            r"(\d{1,3})\s*개(?:의)?\s*산출물이?\s*바이트"],
    }
    # figure_notes_v1.md is in the reading list and the report is told to take
    # the wording of each figure's limit from it, so a stale count there
    # reaches the report as if it were a fact. One did: its first entry said
    # "the ten databases" long after the count was 18, and a generated report
    # wrote "10 databases" (attempt_log.md row 96).
    SCANNED = ["skill/evidence-report/SKILL.md", "skill/outline.md",
               "skill/prompt.md", "skill/style.md",
               "experiment/figure_notes_v1.md"]
    for rel in SCANNED:
        text = io.open(os.path.join(ROOT, rel), encoding="utf-8").read()
        # A table row is a cap table or a style table, where a bare number is
        # a column value and not a statement about the project; a quoted
        # phrase is a past draft's mistake being shown as one. Both produced
        # false alarms, and a check that cries wolf gets switched off.
        prose = "\n".join("" if ln.lstrip().startswith("|") else ln
                          for ln in text.splitlines())
        for key in watched:
            if key not in facts:
                continue
            for m in re.finditer("|".join(PHRASE[key]), prose,
                                 re.IGNORECASE):
                before = prose[max(0, m.start() - 2):m.start()]
                after = prose[m.end():m.end() + 2]
                if ('"' in before or "\u201c" in before) and \
                        ('"' in after or "\u201d" in after or
                         '"' in prose[m.end():m.end() + 30]):
                    continue
                tok = next(g for g in m.groups() if g).lower()
                if tok in WORDNUM:
                    # A style-rule example deliberately spells a number out to
                    # show what not to do. Those sit beside the word "not".
                    # The window has to be tight. At 90 characters it was
                    # swallowing a real stale count whose sentence happened to
                    # contain the word "not" further along - which is exactly
                    # the case this check exists for (attempt_log.md row 96).
                    around = prose[max(0, m.start() - 34):m.end() + 12].lower()
                    if re.search(r"\bnot\b|아니라", around):
                        continue
                said = WORDNUM.get(tok, int(tok) if tok.isdigit() else None)
                if said is None:
                    continue
                if said != facts[key]:
                    line = prose[:m.start()].count("\n") + 1
                    problems.append(
                        f"{rel} line {line}: '{m.group(0).strip()}' but "
                        f"report_facts.md's {key} is {facts[key]}")

    # Every number the figure notes state has to be in the fact sheet, because
    # the report is told to take its wording from the notes and its numbers
    # from the fact sheet - a number in one and not the other puts the model
    # where both rules cannot be kept (attempt_log.md row 98).
    notes_path = os.path.join(ROOT, "experiment", "figure_notes_v1.md")
    if os.path.exists(notes_path):
        notes_text = io.open(notes_path, encoding="utf-8").read()
        known = set(re.findall(r"\d[\d,.]*", facts_text))
        known |= {s.replace(",", "") for s in known}
        for m in re.finditer(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?![\w])",
                             notes_text):
            tok = m.group(0)
            if tok in known or tok.replace(",", "") in known:
                continue
            before = notes_text[max(0, m.start() - 40):m.start()]
            if re.search(r"(pmid|pmcid|cid|sid|aid|cas|doi|gse|nct|dtxsid|"
                         r"chembl|pdb|r-hsa-)[\s:.\-/]*$", before,
                         re.IGNORECASE):
                continue
            line = notes_text[:m.start()].count("\n") + 1
            problems.append(
                f"experiment/figure_notes_v1.md line {line}: '{tok}' is not "
                f"in report_facts.md. The report takes wording from the "
                f"notes and numbers from the fact sheet, so a number here "
                f"that is not there cannot legally be written down")

    # A page count written into an instruction file is a measurement of a
    # layout that keeps changing - a figure, a table or the Word template
    # moves it - and five files were still saying 17 pages after the template
    # fixed the body size at 11 pt and the real count became 20
    # (attempt_log.md row 102). Only the cap may be written down; the current
    # count is read from estimate_pages.py. Single digits are left alone:
    # those are statements about part of a page, not about the report.
    cap = _build_report().PAGE_CAP
    for rel in SCANNED:
        text = io.open(os.path.join(ROOT, rel), encoding="utf-8").read()
        for m in re.finditer(r"(?<![\w.,])(\d{2})\s*(?:쪽|pages)", text):
            if int(m.group(1)) == cap:
                continue
            line = text[:m.start()].count("\n") + 1
            problems.append(
                f"{rel} line {line}: '{m.group(0).strip()}' - only the cap "
                f"({cap}) may be written into an instruction file. The "
                f"current count comes from report/estimate_pages.py")

    # outline.md now carries each section's target as an instruction with the
    # number in it, and each figure's image line in full. Both are copies of
    # something else - the target of BUDGET, the file name of a file on disk -
    # so both can go stale, which is the failure this script exists for
    # (attempt_log.md row 100).
    out_path = os.path.join(ROOT, "skill", "outline.md")
    out_text = io.open(out_path, encoding="utf-8").read()

    HEADS = {"## Abstract": "abstract", "## 1.": "summary", "## 2.": "databases",
             "## 3.": "link", "## 4.": "mechanism", "## 5.": "combination",
             "## 6.": "psychiatric", "## 7.": "variation", "## 8.": "attempt",
             "## 9.": "limitation", "## 10.": "reference"}
    cur, seen = None, {}
    figs = []
    in_comment = False
    for raw in out_text.splitlines():
        st = raw.strip()
        was_comment = in_comment
        if st.startswith("<!--"):
            in_comment = True
        if "-->" in st:
            in_comment = False
        was_comment = was_comment or st.startswith("<!--")
        if st.startswith("## "):
            cur = None
            for pre, key in HEADS.items():
                if st.startswith(pre):
                    cur = key
                    break
        m = re.match(r"Write this section in ([\d,]+) words", st)
        if m:
            if not was_comment:
                problems.append(
                    f"skill/outline.md: the length rule '{st[:40]}' is not "
                    f"inside an HTML comment. A bold declarative sentence in "
                    f"the body of a section reads as report prose, and Solar "
                    f"has copied one into the report and looped on it "
                    f"(attempt_log.md row 114)")
            if cur is None:
                problems.append(f"skill/outline.md: a word-target line sits "
                                f"outside a numbered section: '{st[:60]}'")
            else:
                seen[cur] = int(m.group(1).replace(",", ""))
        m = re.match(r"`!\[Figure (\d+)\. CAPTION\]\(([^)]+)\)`$", st)
        if m:
            figs.append((int(m.group(1)), m.group(2)))
    for key in KEYS:
        if key not in seen:
            problems.append(f"skill/outline.md: section '{key}' has no "
                            f"'Write this section in N words' line. The "
                            f"target in the table alone reads as background")
        elif seen[key] != budget[key][0]:
            problems.append(
                f"skill/outline.md: section '{key}' is told to write "
                f"{seen[key]} words; BUDGET's target is {budget[key][0]}")

    nums = [n for n, _ in figs]
    if nums != list(range(1, len(nums) + 1)):
        problems.append(f"skill/outline.md: the image lines are numbered "
                        f"{nums}, not 1 to {len(nums)} in the order they "
                        f"appear")
    for _, rel in figs:
        if not os.path.exists(os.path.join(ROOT, rel)):
            problems.append(f"skill/outline.md: the image line points at "
                            f"{rel}, which is not in the repository")
    given = {os.path.basename(rel) for _, rel in figs}
    needed = set()
    for pat, _why in load_required():
        needed |= {f"{n}.png" for n in re.findall(r"fig_[a-z0-9_]+", pat)}
    for name in sorted(needed - given):
        problems.append(f"skill/outline.md: build_report.py refuses a report "
                        f"without {name}, and no image line in the outline "
                        f"prints it")
    if "fig_07_combination_axes.png" in given:
        problems.append("skill/outline.md: an image line prints "
                        "fig_07_combination_axes.png, which build_report.py "
                        "refuses (attempt_log.md row 21)")

    # The caption cap is one number in build_report.py and a sentence in
    # three instruction files. Every other value this project wrote in two
    # places ended up differing in one of them (attempt_log.md rows 74, 84,
    # 91, 101), so it is compared here too.
    cap = _build_report().CAPTION_WORDS
    cap_pat = re.compile(r"(\d+)\s*(?:단어|words)[^.\n]{0,24}?"
                         r"(?:이하|at the most|cap)|caption[^.\n]{0,60}?"
                         r"(?:over|at most|이하)\s*(\d+)")
    caption_seen = 0
    for rel in SCANNED:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        for line in io.open(path, encoding="utf-8").read().splitlines():
            if "캡션" not in line and "caption" not in line.lower():
                continue
            for m in cap_pat.finditer(line):
                value = int(m.group(1) or m.group(2))
                caption_seen += 1
                if value != cap:
                    problems.append(
                        f"{rel}: a caption rule says {value} where "
                        f"build_report.py caps a caption at {cap} words")

    print(f"checked {caption_seen} caption-length statements, "
          f"{len(figs)} image lines, {len(checks)} cap tables and "
          f"{len(watched)} derived facts across {len(SCANNED)} files the report reads")
    if problems:
        for p in problems:
            print(f"  FAIL  {p}")
        print(f"\n{len(problems)} problem(s). The instruction files and the "
              f"script that enforces them have to say the same thing.")
        return 1
    print("\nall clear - the instruction files agree with build_report.py "
          "and report_facts.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
