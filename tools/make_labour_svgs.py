#!/usr/bin/env python3
"""Draw the Chapter 19 labour-law timeline and the 29-laws-to-4-Codes chart.

Sources for the groupings: section 143 of the OSH Code, 2020 and section 164 of the
Code on Social Security, 2020 (repeal lists); Code on Wages and IR Code repeal sections.
"""
import html, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
F = 'font-family="Arial, Helvetica, sans-serif"'
INK, BROWN, TERRA, SAGE, LINE = "#2b2320", "#44281d", "#c2410c", "#3f6b0f", "#d6c3a5"


def text(x, y, t, size=20, fill=INK, weight=400, anchor="middle"):
    return (f'<text x="{x}" y="{y}" {F} font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}">{html.escape(t)}</text>')


def svg(path, w, h, body, title):
    open(path, "w", encoding="utf-8").write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(title)}">'
        f'<title>{html.escape(title)}</title>'
        f'<defs><marker id="a" markerWidth="12" markerHeight="12" refX="9" refY="5" orient="auto" markerUnits="userSpaceOnUse">'
        f'<path d="M0 0 L10 5 L0 10Z" fill="{BROWN}"/></marker></defs>' + "".join(body) + "</svg>")


# ---------- 1. timeline flowchart (snake: left to right, right to left, left to right) ----------
steps = [
    ("1923–26", ["Workmen's Compensation", "Trade Unions Act"], 0),
    ("1936", ["Payment of Wages", "Act"], 0),
    ("1948", ["Factories · ESI", "Minimum Wages Acts"], 0),
    ("1951–52", ["Plantations Labour ·", "Mines · EPF Acts"], 0),
    ("1961–72", ["Maternity Benefit ·", "Contract Labour · Gratuity"], 0),
    ("1976–79", ["Equal Remuneration ·", "Inter-State Migrant Act"], 0),
    ("1986", ["Dock Workers Act", "(Child Labour Act too*)"], 0),
    ("1996", ["BOCW: two Acts", "(conditions and cess)"], 1),
    ("2008", ["Unorganised Workers'", "Social Security Act"], 0),
    ("2019", ["Code on Wages", "(August)"], 2),
    ("2020", ["IR · Social Security ·", "OSH Codes (September)"], 2),
    ("21 Nov 2025", ["All four Codes", "come into force"], 3),
]
W, BW, BH, GX, GY = 1100, 242, 108, 37, 42
body = []
fills = {0: ("#fffaf0", LINE, TERRA), 1: ("#ffe8d6", TERRA, TERRA), 2: ("#eef5e1", SAGE, SAGE), 3: (BROWN, BROWN, "#ffffff")}
pos = []
for i, _ in enumerate(steps):
    r, c = divmod(i, 4)
    if r == 1:
        c = 3 - c
    pos.append((8 + c * (BW + GX), 8 + r * (BH + GY)))
for i in range(len(steps) - 1):
    (x1, y1), (x2, y2) = pos[i], pos[i + 1]
    if y1 == y2:
        a, b = (x1 + BW, x2) if x2 > x1 else (x1, x2 + BW)
        body.append(f'<line x1="{a}" y1="{y1+BH/2}" x2="{b}" y2="{y1+BH/2}" stroke="{BROWN}" stroke-width="3" marker-end="url(#a)"/>')
    else:
        body.append(f'<line x1="{x1+BW/2}" y1="{y1+BH}" x2="{x1+BW/2}" y2="{y2}" stroke="{BROWN}" stroke-width="3" marker-end="url(#a)"/>')
for (year, lines, kind), (x, y) in zip(steps, pos):
    bg, stroke, yc = fills[kind]
    tc = "#ffffff" if kind == 3 else INK
    body.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="12" fill="{bg}" stroke="{stroke}" stroke-width="3"/>')
    body.append(text(x + BW / 2, y + 36, year, 27, yc, 700))
    for j, ln in enumerate(lines):
        body.append(text(x + BW / 2, y + 66 + j * 25, ln, 19, tc, 600 if kind else 400))
body.append(text(W / 2, 470, "*The Child and Adolescent Labour Act, 1986 remains a separate law; it is not part of the four Codes.", 19, INK))
svg("images/occupational/labour-law-timeline.svg", W, 485, body, "Timeline of major labour laws in India, 1923 to 2025")

# ---------- 2. 29 laws -> 4 Codes ----------
codes = [
    ("Code on Wages", "2019 · 4 laws", ["Payment of Wages, 1936", "Minimum Wages, 1948", "Payment of Bonus, 1965", "Equal Remuneration, 1976"]),
    ("Industrial Relations", "Code 2020 · 3 laws", ["Trade Unions, 1926", "Standing Orders, 1946", "Industrial Disputes, 1947"]),
    ("Social Security", "Code 2020 · 9 laws", ["Employees' Comp., 1923", "ESI, 1948", "EPF, 1952", "Employment Exchanges, 1959",
                                             "Maternity Benefit, 1961", "Payment of Gratuity, 1972", "Cine Workers' Fund, 1981",
                                             "*BOCW Welfare Cess, 1996", "Unorganised Workers, 2008"]),
    ("OSH and Working", "Conditions 2020 · 13 laws", ["Factories, 1948", "Plantations Labour, 1951", "Mines, 1952", "Working Journalists, 1955",
                                                    "Journalists' Wages, 1958", "Motor Transport, 1961", "Beedi and Cigar, 1966",
                                                    "Contract Labour, 1970", "Sales Promotion, 1976", "Inter-State Migrant, 1979",
                                                    "Cine and Theatre, 1981", "Dock Workers, 1986", "*BOCW (RE&CS), 1996"]),
]
W, CW, G = 1100, 261, 13
body = [f'<rect x="250" y="4" width="600" height="46" rx="10" fill="{BROWN}"/>', text(550, 35, "29 central labour laws  →  4 Labour Codes", 25, "#fff", 700)]
body.append(f'<path d="M550 50 V66 M{8+CW/2} 66 H{8+3*(CW+G)+CW/2}" stroke="{BROWN}" stroke-width="3" fill="none"/>')
for i, (a, b, laws) in enumerate(codes):
    x = 8 + i * (CW + G)
    body.append(f'<line x1="{x+CW/2}" y1="66" x2="{x+CW/2}" y2="82" stroke="{BROWN}" stroke-width="3" marker-end="url(#a)"/>')
    body.append(f'<rect x="{x}" y="86" width="{CW}" height="62" rx="10" fill="{TERRA}"/>')
    body.append(text(x + CW / 2, 112, a, 22, "#fff", 700) + text(x + CW / 2, 137, b, 19, "#fff", 600))
    body.append(f'<rect x="{x}" y="156" width="{CW}" height="{13*27+16}" rx="10" fill="#fffaf0" stroke="{LINE}" stroke-width="2"/>')
    for j, law in enumerate(laws):
        y = 180 + j * 27
        if law.startswith("*"):
            body.append(f'<rect x="{x+6}" y="{y-20}" width="{CW-12}" height="27" rx="6" fill="#ffe8d6" stroke="{TERRA}" stroke-width="2"/>')
            body.append(text(x + CW / 2, y, law[1:], 19, TERRA, 700))
        else:
            body.append(text(x + CW / 2, y, law, 19))
svg("images/occupational/labour-codes-29-to-4.svg", W, 525, body, "29 central labour laws subsumed into four Labour Codes, with the two BOCW Acts highlighted")
print("written")
