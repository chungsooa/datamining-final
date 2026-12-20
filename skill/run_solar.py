"""Generate the report with Solar Pro4 through the Upstage API.

This is the scripted half of `prompt.md`. It sends the same five skill files and
the same instruction block, so a report produced here and a report produced by
pasting into the playground are the same report.

    export UPSTAGE_API_KEY=...
    python3 run_solar.py                 # writes ../report/report_draft.md
    python3 run_solar.py --check         # word count per section vs outline.md
    python3 run_solar.py --dry-run       # print the assembled prompt, send nothing
    python3 run_solar.py --rounds 6      # up to six repair rounds

A round that comes back with fewer sections or fewer figures than the round
before it is a collapse, not a repair: that draft is thrown away, the earlier
one is kept, and the run stops. The draft left in report/ is the one with the
fewest problems, not the last one written.

Standard library only; no SDK to install. The API key is read from the
environment and never written to disk or to the log.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REPORT_DIR = os.path.join(ROOT, "report")
ENDPOINT = "https://api.upstage.ai/v1/chat/completions"
# Upstage chat-completions alias, from console.upstage.ai/docs/capabilities/generate/chat
# (checked 2026-12-17). The alias currently points at solar-pro4-260806. Pin the
# dated version here instead if the report ever needs to be byte-reproducible.
MODEL = "solar-pro4"

SKILL_FILES = ["SKILL.md", "outline.md", "report_facts.md", "style.md",
               "data_dictionary.md"]

INSTRUCTION = """You are writing the final report for a data-mining project. \
The report is in English, at most 20 pages, and will be graded on how well its \
figures and tables carry the argument, how clearly it explains the way separate \
databases were joined, and whether it stays short.

Follow SKILL.md as your instructions and outline.md as your structure. The word \
cap on each section is binding.

Four rules override anything else:

1. Every number you write must appear in report_facts.md. Do not compute, \
estimate, round or recall any other number. If a number you need is not there, \
write one sentence saying it is not available and continue.
2. Match the verb to the evidence. Use "measured" only for an assay value, \
"reported" for a curated database or a paper, and "consistent with" for a \
pattern across databases that was not measured end to end. Never write that this \
analysis proves, demonstrates, confirms or establishes anything.
3. Report what is absent. Zero hits, failed matches and empty databases go in the \
report. Every caveat in the last section of report_facts.md has to appear \
somewhere in your own words.
4. Follow style.md. No banned phrasings, sentences of 25 words or fewer, no em \
dashes, numbers stated once.

Write the complete report in Markdown, with the section headings from outline.md, \
figures referenced with the image lines outline.md prints inside each \
section, copied exactly, path and figure number included, and a numbered reference list at the end.

Before the report, output nothing and after it output nothing: the file holds \
the report alone. Every `<!-- ... -->` block in outline.md is a rule addressed \
to you and is never printed: write the section it governs, not the block. Do not write the per-section word counts into the file - they \
are not facts from report_facts.md, so the number check flags every one of them \
and the file cannot be made to pass. `--check` counts the sections for you."""


def build_prompt():
    parts = []
    for name in SKILL_FILES:
        path = os.path.join(HERE, name)
        if not os.path.exists(path):
            sys.exit(f"missing skill file: {name}. Run build_report_facts.py and "
                     f"build_data_dictionary.py first.")
        with open(path, encoding="utf-8") as f:
            parts.append(f"===== FILE: {name} =====\n{f.read()}")
    return "\n\n".join(parts) + "\n\n===== INSTRUCTION =====\n" + INSTRUCTION


SYSTEM = ("You write scientific reports. You follow the supplied "
          "instructions exactly and never state a number that is "
          "not in the supplied facts file.")


def call_api(prompt, key, history=None):
    """One turn. history is the earlier turns, so a repair round keeps them."""
    messages = [{"role": "system", "content": SYSTEM}]
    messages += history or []
    messages.append({"role": "user", "content": prompt})
    body = json.dumps({
        "model": MODEL,
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 16000,
    }).encode("utf-8")
    req = urllib.request.Request(
        ENDPOINT, data=body,
        headers={"Authorization": f"Bearer {key}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        data = json.loads(r.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"]


def checker_problems(path):
    """(problem lines, whole output) from report/build_report.py --check.

    The checker is the same one the conversion runs, so a draft that satisfies
    it here satisfies it there. Only problems come back: warnings are house
    style and a repair round spent on them is a round not spent on the report
    (attempt_log.md row 96).
    """
    script = os.path.join(ROOT, "report", "build_report.py")
    r = subprocess.run([sys.executable, "-I", script, "--check", path],
                       capture_output=True, text=True, cwd=ROOT)
    out = r.stdout + r.stderr
    problems = [ln.strip()[2:].strip() for ln in out.splitlines()
                if ln.strip().startswith("- ")]
    return problems, out


def shape(text):
    """(sections, figures, prose words) - what a round must not lose.

    A later round is allowed to be longer, shorter or differently worded. It
    is not allowed to come back with fewer sections or fewer figures: that is
    not a repair, it is a collapse. The second cold run answered round 5 with
    three sections, no figures and 203 words, and the loop wrote it over a
    draft that had one problem left (attempt_log.md row 114).
    """
    heads = [ln for ln in text.splitlines() if re.match(r"^#{1,3} ", ln)]
    figs = [ln for ln in text.splitlines() if ln.strip().startswith("![")]
    return len(heads), len(figs), len(text.split())


def repair_round(problems):
    """The message that sends a round of problems back to the model."""
    numbered = "\n".join(f"{i + 1}. {p}" for i, p in enumerate(problems))
    return (
        f"report/build_report.py --check reported {len(problems)} problem(s) "
        f"against the report you just wrote. Each one stops the conversion, "
        f"so the report is not finished until the checker reports none.\n\n"
        f"{numbered}\n\n"
        f"Write the complete report again with every one of these fixed, in "
        f"the same format and under the same rules. Output the report alone "
        f"and nothing else. Do not fix a problem by deleting a "
        f"counter-example, an absence or a limit. If one of these problems "
        f"contradicts the instructions you were given, do not write around "
        f"it: say which instruction and which problem, quote both, and stop.")


def section_word_counts(text):
    counts, current, words = [], None, 0
    for line in text.splitlines():
        if re.match(r"^#{1,3} ", line):
            if current:
                counts.append((current, words))
            current, words = line.lstrip("# ").strip(), 0
        elif current and not line.startswith("|") and not line.startswith("!["):
            words += len(line.split())
    if current:
        counts.append((current, words))
    return counts


def caps_from_outline():
    path = os.path.join(HERE, "outline.md")
    caps = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^#{2,3} (.+?) — (\d+) words", line)
            if m:
                caps[m.group(1).strip()] = int(m.group(2))
    return caps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true",
                    help="print the assembled prompt and exit")
    ap.add_argument("--check", action="store_true",
                    help="word-count an existing draft against outline.md")
    ap.add_argument("--out", default=os.path.join(REPORT_DIR, "report_draft.md"))
    ap.add_argument("--rounds", type=int, default=4,
                    help="how many times to send the checker's problems back "
                         "(default 4; the run that passed took four by hand)")
    args = ap.parse_args()

    if args.check:
        if not os.path.exists(args.out):
            sys.exit(f"no draft at {args.out}")
        with open(args.out, encoding="utf-8") as f:
            text = f.read()
        caps = caps_from_outline()
        total = 0
        print(f"{'section':52} {'words':>6} {'cap':>6}  status")
        for name, n in section_word_counts(text):
            total += n
            cap = None
            for k, v in caps.items():
                if name.lower().startswith(k.lower()[:18]):
                    cap = v
                    break
            status = "" if cap is None else ("OVER" if n > cap else "ok")
            print(f"{name[:52]:52} {n:>6} {str(cap or '-'):>6}  {status}")
        print(f"{'TOTAL':52} {total:>6}")
        return

    prompt = build_prompt()
    if args.dry_run:
        print(prompt)
        print(f"\n--- prompt is {len(prompt):,} characters ---", file=sys.stderr)
        return

    key = os.environ.get("UPSTAGE_API_KEY")
    if not key:
        sys.exit("UPSTAGE_API_KEY is not set. Either export it, or follow route A "
                 "in prompt.md and paste the files into the Solar Pro4 playground.")

    # Generate, check, send the problems back, check again - until the
    # checker reports none. One pass has never been enough: the run that
    # passed was a person doing this loop by hand four times, and a loop that
    # lives in a person's head is not in the folder being graded
    # (attempt_log.md row 106).
    os.makedirs(REPORT_DIR, exist_ok=True)
    history, text = [], None
    message = prompt
    kept = None          # the previous round: (text, shape, problem count)
    best = None          # fewest problems so far: (text, shape, count, round)
    candidate = args.out + ".round"
    for attempt in range(1, args.rounds + 1):
        text = call_api(message, key, history)
        with open(candidate, "w", encoding="utf-8") as f:
            f.write(text)
        now = shape(text)
        problems, _ = checker_problems(candidate)
        print(f"round {attempt}: {now[2]:,} words, {now[0]} headings, "
              f"{now[1]} figures, {len(problems)} problem(s)")
        if kept is not None:
            before, kept_problems = kept[1], kept[2]
            lost = []
            if now[0] < before[0]:
                lost.append(f"headings {before[0]} to {now[0]}")
            if now[1] < before[1]:
                lost.append(f"figures {before[1]} to {now[1]}")
            if not lost and len(problems) > 2 * max(kept_problems, 1):
                lost.append(f"problems {kept_problems} to {len(problems)}")
            if lost:
                os.remove(candidate)
                print(f"round {attempt} is worse than round {attempt - 1} "
                      f"({'; '.join(lost)}). Keeping the earlier draft and "
                      f"stopping: a round that loses a section or a figure is "
                      f"a collapse, not a repair, and the draft it would "
                      f"overwrite is the better one. Read the problems left "
                      f"on the kept draft below.")
                text, problems = kept[0], None
                with open(args.out, "w", encoding="utf-8") as f:
                    f.write(text)
                problems, _ = checker_problems(args.out)
                for p in problems:
                    print("  - " + p)
                break
        os.replace(candidate, args.out)
        if best is None or len(problems) < best[2]:
            best = (text, now, len(problems), attempt)
        kept = (text, now, len(problems))
        print(f"round {attempt}: wrote {args.out}")
        if not problems:
            print(f"round {attempt}: the checker reports no problems")
            break
        for p in problems:
            print("  - " + p)
        if attempt == args.rounds:
            print(f"stopping after {args.rounds} rounds with "
                  f"{len(problems)} problem(s) left. A problem that survives "
                  f"this many rounds is usually a contradiction between an "
                  f"instruction and the checker, not a fault in the writing: "
                  f"read the list above against SKILL.md before asking for "
                  f"another round.")
            break
        history += [{"role": "user", "content": message},
                    {"role": "assistant", "content": text}]
        message = repair_round(problems)
    # A later round can fix two problems and introduce one. The draft that
    # goes to report/ is the one with the fewest problems, not the last one
    # the model happened to write.
    if best is not None and best[0] != open(args.out, encoding="utf-8").read():
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(best[0])
        print(f"round {best[3]} had the fewest problems ({best[2]}), so that "
              f"draft is the one in {args.out}")
    print(f"generated {date.today().isoformat()} with model {MODEL}")
    print(f"now run:  python3 report/build_report.py --check {args.out}")


if __name__ == "__main__":
    main()
