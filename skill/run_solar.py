"""Generate the report with Solar Pro4 through the Upstage API.

This is the scripted half of `prompt.md`. It sends the same five skill files and
the same instruction block, so a report produced here and a report produced by
pasting into the playground are the same report.

    export UPSTAGE_API_KEY=...
    python3 run_solar.py                 # writes ../report/report_draft.md
    python3 run_solar.py --check         # word count per section vs outline.md
    python3 run_solar.py --dry-run       # print the assembled prompt, send nothing

Standard library only; no SDK to install. The API key is read from the
environment and never written to disk or to the log.
"""

import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT_DIR = os.path.join(HERE, "..", "report")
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
figures referenced as ![Figure N](../experiment/fig_XX_name.png) at the point \
outline.md places them, and a numbered reference list at the end.

Before the report, output nothing and after it output nothing: the file holds \
the report alone. Do not write the per-section word counts into the file - they \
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


def call_api(prompt, key):
    body = json.dumps({
        "model": MODEL,
        "messages": [
            {"role": "system",
             "content": "You write scientific reports. You follow the supplied "
                        "instructions exactly and never state a number that is "
                        "not in the supplied facts file."},
            {"role": "user", "content": prompt},
        ],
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

    text = call_api(prompt, key)
    os.makedirs(REPORT_DIR, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {args.out} ({len(text.split()):,} words)")
    print(f"generated {date.today().isoformat()} with model {MODEL}")
    print("now run:  python3 run_solar.py --check")


if __name__ == "__main__":
    main()
