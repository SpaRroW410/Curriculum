#!/usr/bin/env python3
"""Embed explanations into the question-bank pages for their "Random test" mode.

Each question bank lists MCQs with an answer key only. The chapter decks hold the same questions as
Self-Check slides with an explanation (data-explanation). This script matches them by question text
and writes the explanations into the bank page as a JSON block that assets/qb_test.html reads.
It also makes sure each bank's YAML loads assets/qb_test.html.

Run from the repository root after changing a bank or a deck:   python3 tools/qb_explanations.py
Then re-render the bank pages with Quarto.
"""
import html
import json
import re
import sys

BANKS = [
    "foundations/man-and-medicine-question-bank.qmd",
    "foundations/concept-health-disease-question-bank.qmd",
    "foundations/epidemiology-question-bank.qmd",
    "global/aetcom-question-bank.qmd",
]
DECKS = [
    "foundations/man-and-medicine.qmd",
    "foundations/concept-health-disease.qmd",
    "foundations/principles-epidemiology.qmd",
    "foundations/epidemiologic-methods.qmd",
    "foundations/screening.qmd",
    "diseases/communicable-diseases.qmd",
    "global/aetcom.qmd",
]
START, END = "<!-- qb-expl:start -->", "<!-- qb-expl:end -->"
INCLUDE = "    include-after-body: ../assets/qb_test.html\n"


def norm(text):
    text = re.sub(r"\*\*|\*|`|\\", "", text)
    return re.sub(r"[^a-z0-9]", "", text.lower())


def deck_explanations():
    out = {}
    for path in DECKS:
        src = open(path, encoding="utf-8").read()
        for m in re.finditer(r"::: \{\.quiz-question[^}]*\}\n(.*?)\n:::\n", src, flags=re.S):
            block = m.group(1)
            q = re.search(r"^### Question[^\n]*\n\n(.*?)\n\n- ", block, flags=re.S | re.M)
            e = re.findall(r'data-explanation="([^"]*)"', block)
            if q and e:
                out.setdefault(norm(q.group(1)), html.unescape(e[0]))
    return out


def bank_stems(src):
    stems = []
    for sec in re.split(r"^## ", src, flags=re.M)[1:]:
        if "### Multiple Choice Questions" not in sec:
            continue
        mc = sec.split("### Multiple Choice Questions", 1)[1].split("### Answers", 1)[0]
        stems += [norm(m.group(1)) for m in re.finditer(r"^\d+\. (.+)$", mc, flags=re.M)]
    return stems


def process(path, expl):
    src = open(path, encoding="utf-8").read()
    src = re.sub(r"\n*" + re.escape(START) + r".*?" + re.escape(END) + r"\n*", "\n", src, flags=re.S).rstrip("\n") + "\n"
    if "include-after-body: ../assets/qb_test.html" not in src:
        src = src.replace("  html:\n", "  html:\n" + INCLUDE, 1)
        assert "qb_test.html" in src, f"could not add the include to {path}"
    stems = bank_stems(src)
    mine = {k: expl[k] for k in stems if k in expl}
    blob = json.dumps(mine, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    src += f'\n{START}\n```{{=html}}\n<script type="application/json" id="qb-expl">{blob}</script>\n```\n{END}\n'
    open(path, "w", encoding="utf-8").write(src)
    print(f"{path}: {len(stems)} MCQs, {len(mine)} with an explanation")


if __name__ == "__main__":
    expl = deck_explanations()
    for bank in BANKS:
        process(bank, expl)
    sys.exit(0)
