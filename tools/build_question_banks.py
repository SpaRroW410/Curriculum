#!/usr/bin/env python3
"""Build chapter question banks and their new Self-Check slides from tools/qbank/*.txt.

    python3 tools/build_question_banks.py && python3 tools/qb_explanations.py   # then render with Quarto

Each data file makes one bank page. Its format:

    %out environment/genetics-question-bank.qmd
    %title Genetics and Health (CM8)
    %intro One paragraph shown under the title.
    ## Section title | path/to/deck.qmd | CM code
    LE: long essay          SE: short essay        SN: short note
    R: reasoning            CS: case scenario
    S: stem | CORRECT option | wrong | wrong | wrong | explanation
    M: stem | *correct | *correct | wrong | wrong | explanation
    A: assertion | reason | a-d | explanation

The bank lists the deck's existing Self-Check MCQs first (read from the deck), then the new ones.
New MCQs are also added to the deck as Self-Check slides, between qb-new markers, and the
descriptive questions as practice slides without answers, between practice markers (safe to re-run).
To add questions later, append lines to the data file and run again.
"""
import difflib, glob, html, os, random, re, zlib

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
os.chdir(ROOT)
AR = ["Both A and R are true, and R is the correct explanation of A",
      "Both A and R are true, but R is NOT the correct explanation of A",
      "A is true, R is false", "A is false, R is true"]
LET = "abcdefgh"
START, END = "<!-- qb-new:start -->", "<!-- qb-new:end -->"
DESC = [("LE", "Long Essay"), ("SE", "Short Essay"), ("SN", "Short Notes"), ("R", "Reasoning"), ("CS", "Case Scenario")]


def norm(t):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\*\*|\*|`|\\", "", t).lower())


def repeats(q, listed):
    """True if a near-identical question (same answer, almost the same wording) is already listed.

    Revision quizzes restate earlier questions; the bank shows each once. Decks are not changed."""
    def like(a, b):
        return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    key = lambda x: (norm(x["stem"]), "".join(sorted(norm(x["options"][i]) for i in x["correct"])))
    stem, ans = key(q)
    return any(like(stem, s2) >= 0.72 and like(ans, a2) >= 0.8 for s2, a2 in map(key, listed))


def parse(path):
    bank = {"sections": []}
    sec = None
    for n, line in enumerate(open(path, encoding="utf-8"), 1):
        line = line.strip()
        if not line:
            continue
        if line.startswith("%"):
            k, v = line[1:].split(" ", 1)
            bank[k] = v.strip()
            continue
        if line.startswith("## "):
            t, deck, code = [x.strip() for x in line[3:].split("|")]
            sec = {"title": t, "deck": deck, "code": code, "desc": {}, "new": []}
            bank["sections"].append(sec)
            continue
        kind, body = line.split(": ", 1)
        where = f"{path}:{n}"
        if kind in dict(DESC):
            sec["desc"].setdefault(kind, []).append(body)
            continue
        p = [x.strip() for x in body.split(" | ")]
        if kind == "S":
            assert len(p) == 6, f"{where}: SBA needs stem, 4 options, explanation ({len(p)})"
            q = {"kind": "sba", "stem": p[0], "options": p[1:5], "correct": [0], "expl": p[5]}
        elif kind == "M":
            opts = p[1:-1]
            cor = [i for i, o in enumerate(opts) if o.startswith("*")]
            assert len(opts) >= 4 and 2 <= len(cor) < len(opts), f"{where}: MCMA needs 2+ correct and 1+ wrong"
            q = {"kind": "mcma", "stem": p[0], "options": [o.lstrip("*") for o in opts], "correct": cor, "expl": p[-1]}
        elif kind == "A":
            assert len(p) == 4 and p[2] in "abcd", f"{where}: A-R needs assertion, reason, a-d, explanation"
            q = {"kind": "ar", "stem": f"**Assertion (A):** {p[0]} **Reason (R):** {p[1]}",
                 "options": list(AR), "correct": [LET.index(p[2])], "expl": p[3]}
        else:
            raise ValueError(f"{where}: unknown line type {kind}")
        assert not any(c in o for o in q["options"] for c in "[]"), f"{where}: no square brackets in options"
        sec["new"].append(q)
    return bank


def balance(bank):
    """Deterministically place correct answers: SBA cycles a-d; MCMA options are shuffled."""
    pos = []
    rng = random.Random(zlib.crc32(bank["out"].encode()))
    for sec in bank["sections"]:
        for q in sec["new"]:
            if q["kind"] == "sba":
                if not pos:
                    pos = [0, 1, 2, 3]
                    rng.shuffle(pos)
                k = pos.pop()
                opts = q["options"][1:]
                rng.shuffle(opts)
                opts.insert(k, q["options"][0])
                q["options"], q["correct"] = opts, [k]
            elif q["kind"] == "mcma":
                order = list(range(len(q["options"])))
                rng.shuffle(order)
                q["options"] = [q["options"][i] for i in order]
                q["correct"] = sorted(order.index(i) for i in q["correct"])


def deck_questions(src):
    """Existing Self-Check questions in a deck, outside our own marked block."""
    src = re.sub(re.escape(START) + r".*?" + re.escape(END), "", src, flags=re.S)
    out = []
    for m in re.finditer(r"^::: *(?:\{\.quiz-question([^}]*)\}|quiz-question)[ \t]*\n(.*?)^:::\s*$", src, flags=re.S | re.M):
        attrs, block = m.group(1) or "", m.group(2)
        block = re.sub(r"^### [^\n]*\n", "", block.lstrip("\n"), count=1).strip("\n")
        lines = block.split("\n")
        first = None
        for i in range(len(lines) - 1, -1, -1):          # options = last top-level list
            if lines[i].startswith("- "):
                first = i
            elif first is not None and lines[i].strip() and not lines[i].startswith(" "):
                break
        if first is None:
            continue
        stem = "\n".join(lines[:first]).strip()
        items = []
        for ln in lines[first:]:
            if ln.startswith("- "):
                items.append(ln[2:])
            elif ln.strip():
                items[-1] += " " + ln.strip()
        opts, cor = [], []
        for i, it in enumerate(items):
            c = re.match(r"^\[(.*)\]\{([^}]*)\}\s*$", it.strip(), flags=re.S)
            if c and ".correct" in c.group(2):
                cor.append(i)
                it = c.group(1)
            opts.append(it.strip())
        if not cor or len(opts) < 2:
            continue
        kind = "mcma" if "quiz-multiple" in attrs or len(cor) > 1 else ("ar" if "Assertion" in stem else "sba")
        out.append({"kind": kind, "stem": stem, "options": opts, "correct": cor})
    return out


def numbered(n, text):
    pad = " " * (len(str(n)) + 2)
    return f"{n}. " + text.replace("\n", "\n" + pad)


def render_section(sec, qs, deck_link):
    out = [f"## {sec['title']}", "", f"*{sec['code']} · slides and interactive versions: [open the deck]({deck_link})*", ""]
    if sec["desc"]:
        out += ["### Descriptive Questions", ""]
        n = 1
        for key, label in DESC:
            if key in sec["desc"]:
                out += [f"**{label}**", ""]
                for t in sec["desc"][key]:
                    out.append(numbered(n, t))
                    n += 1
                out.append("")
    out += ["### Multiple Choice Questions", ""]
    n, key = 1, []
    for letter, kind, label in (("A", "sba", "Single Best Answer (SBA)"),
                                ("B", "mcma", "Multiple Correct Answer (MCMA) — select all that apply"),
                                ("C", "ar", "Assertion–Reason (A-R)")):
        group = [q for q in qs if q["kind"] == kind]
        if not group:
            continue
        out += [f"**{letter}. {label}**", ""]
        for q in group:
            pad = " " * (len(str(n)) + 2)
            stem = q["stem"].replace("**Reason (R):**", "\n\n**Reason (R):**") if kind == "ar" and "\n" not in q["stem"] else q["stem"]
            out += [numbered(n, stem), ""]
            for i, o in enumerate(q["options"]):
                out.append(f"{pad}{LET[i]}. {o}")
            out.append("")
            key.append(f"{n}-{''.join(LET[i] for i in q['correct'])}")
            n += 1
    out += ["### Answers", "", "**MCQs:** " + ", ".join(key), ""]
    return "\n".join(out), n - 1


def slide(n, q):
    multi = q["kind"] == "mcma"
    badge = "🧡 **QUESTION (select ALL that apply)**" if multi else "🧡 **QUESTION**"
    cls = "{.quiz-question .quiz-multiple}" if multi else "{.quiz-question}"
    stem = q["stem"].replace(" **Reason (R):**", "\n\n**Reason (R):**")
    out = [f'## Self-Check: Question {n} {{background-color="#FDE8E8"}}', "", badge, "",
           f"::: {cls}", f"### Question {n}", "", stem, ""]
    for i, o in enumerate(q["options"]):
        if i in q["correct"]:
            ex = f' data-explanation="{html.escape(q["expl"], quote=True)}"' if i == q["correct"][0] else ""
            out.append(f"- [{o}]{{.correct{ex}}}")
        else:
            out.append(f"- {o}")
    out += [":::", "", "---", ""]
    return "\n".join(out)


def update_deck(path, new):
    src = open(path, encoding="utf-8").read()
    src = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n+", "", src, flags=re.S)
    if not new:
        open(path, "w", encoding="utf-8").write(src)
        return
    last = max([int(x) for x in re.findall(r"^### Question (\d+)", src, flags=re.M)] or [0])
    block = START + "\n\n" + "\n".join(slide(last + i + 1, q) for i, q in enumerate(new)) + "\n" + END + "\n\n"
    m = re.search(r"^## (References|Thank You|Next Steps|Assessment Summary|Summary)\b", src, flags=re.M)
    if m:
        src = src[:m.start()] + block + src[m.start():]
    else:
        src = src.rstrip("\n") + "\n\n---\n\n" + block
    open(path, "w", encoding="utf-8").write(src)


PSTART, PEND = "<!-- practice:start -->", "<!-- practice:end -->"
MAX_WEIGHT = 9


def practice_slides(sec):
    """Descriptive questions as deck slides, with no answers; split so each slide fits."""
    slides, cur, used, n, last = [], [], 0, 1, None
    for key, label in DESC:
        for t in sec["desc"].get(key, []):
            w = 1 + len(t) // 95
            head = 0 if key == last else 1
            if cur and used + w + head > MAX_WEIGHT:
                slides.append(cur)
                cur, used, last, head = [], 0, None, 1
            if key != last:
                cur += ["", f"**{label}**", ""]
                last = key
            cur.append(numbered(n, t))
            used += w + head
            n += 1
    if cur:
        slides.append(cur)
    out = []
    for i, body in enumerate(slides):
        title = "Practice Questions: Descriptive" + (f" (part {i + 1})" if i else "")
        out.append("\n".join([f'## {title} {{background-color="#FFF6DA"}}', "",
                              "**For written practice — work through these on paper; no auto-check for this slide.**"]
                             + body + ["", "---", ""]))
    return "\n".join(out)


def update_practice(sec):
    path = sec["deck"]
    src = open(path, encoding="utf-8").read()
    src = re.sub(re.escape(PSTART) + r".*?" + re.escape(PEND) + r"\n+", "", src, flags=re.S)
    has_own = re.search(r"^## (Practice Questions|Long Answer|Short Answer)", src, flags=re.M)
    if sec["desc"] and not has_own:
        block = PSTART + "\n\n" + practice_slides(sec) + "\n" + PEND + "\n\n"
        m = (re.search(r"^(?:<!-- qb-new:start -->\n\n)?## Self-Check", src, flags=re.M)
             or re.search(r"^## (References|Thank You)\b", src, flags=re.M))
        src = src[:m.start()] + block + src[m.start():] if m else src.rstrip("\n") + "\n\n---\n\n" + block
    open(path, "w", encoding="utf-8").write(src)


def build(datafile):
    bank = parse(datafile)
    balance(bank)
    out_dir = os.path.dirname(bank["out"])
    seen, parts, total, added, listed = set(), [], 0, 0, []
    for sec in bank["sections"]:
        old = deck_questions(open(sec["deck"], encoding="utf-8").read())
        qs = []
        rel = os.path.relpath(os.path.dirname(sec["deck"]), out_dir or ".")
        fix = lambda t: re.sub(r"\]\((?!https?:|#|/)([^)\s]+\.(?:svg|png|jpe?g|webp))", lambda m: "](" + os.path.normpath(os.path.join(rel, m.group(1))), t)
        for q in old:
            q["stem"], q["options"] = fix(q["stem"]), [fix(o) for o in q["options"]]
            if norm(q["stem"]) not in seen and not repeats(q, listed):
                seen.add(norm(q["stem"]))
                qs.append(q)
                listed.append(q)
        new = []
        for q in sec["new"]:
            assert norm(q["stem"]) not in seen, f"{datafile}: duplicate stem: {q['stem'][:60]}"
            seen.add(norm(q["stem"]))
            new.append(q)
        update_deck(sec["deck"], new)
        update_practice(sec)
        qs += new
        link = os.path.relpath(sec["deck"], out_dir or ".")
        text, n = render_section(sec, qs, link)
        parts.append(text)
        total += n
        added += len(new)
    qb_inc = os.path.relpath("assets/qb_test.html", out_dir or ".")
    head = f'''---
title: "{bank['title']} — Question Bank"
format:
  html:
    include-after-body: {qb_inc}
    toc: true
    toc-depth: 2
    page-layout: full
---

# {bank['title']}: Question Bank

{bank['intro']}

Descriptive questions are for written practice. MCQs are followed by a lettered
answer key; try them before checking. The same {total} MCQs appear as interactive
Self-Check slides in the deck(s).

**Assertion–reason options:** a. Both A and R are true, and R is the correct
explanation of A · b. Both A and R are true, but R is NOT the correct
explanation of A · c. A is true, R is false · d. A is false, R is true.

------------------------------------------------------------------------

'''
    open(bank["out"], "w", encoding="utf-8").write(head + "\n------------------------------------------------------------------------\n\n".join(parts))
    print(f"{bank['out']}: {total} MCQs ({added} new)")
    return total


if __name__ == "__main__":
    print("total MCQs:", sum(build(f) for f in sorted(glob.glob("tools/qbank/*.txt"))))
