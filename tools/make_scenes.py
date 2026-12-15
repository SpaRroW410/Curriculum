#!/usr/bin/env python3
"""Generate the chapter scene SVGs used by the slide decks.

  python3 tools/make_scenes.py          # writes assets/scene-<name>.svg and strip-<name>.svg

Each scene is 1600x560 (title-slide background). Each strip is 1600x70 and is
drawn along the bottom of every slide; props sit only in x=170..500 and
x=1100..1480 so they never collide with the footer, toolbar icons or slide number.
"""
import random, os
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets')
W, H = 1600, 560

# ---------- shared drawing helpers ----------
def sky(a, c0, c1, c2, sun=("#f6b04a", 1280, 150, True)):
    a(f'<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c0}"/><stop offset=".6" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>'
      '<radialGradient id="sun"><stop offset="0" stop-color="#ffe3a0"/><stop offset="1" stop-color="#ffe3a0" stop-opacity="0"/></radialGradient></defs>')
    a(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
    if sun:
        col, x, y, glow = sun
        if glow: a(f'<circle cx="{x}" cy="{y}" r="150" fill="url(#sun)"/>')
        a(f'<circle cx="{x}" cy="{y}" r="52" fill="{col}"/>')

def clouds(a, pts=((220, 90, 1), (620, 60, .8), (980, 120, .7), (1450, 70, .6)), op=.7):
    for x, y, s in pts:
        a(f'<g fill="#fff" opacity="{op}" transform="translate({x},{y}) scale({s})"><ellipse cx="0" cy="0" rx="70" ry="20"/><ellipse cx="40" cy="-14" rx="40" ry="20"/><ellipse cx="-36" cy="-10" rx="32" ry="16"/></g>')

def birds(a, pts=((420, 170), (450, 155), (480, 172), (800, 130), (830, 118)), col="#6a5a4a"):
    for x, y in pts:
        a(f'<path d="M{x} {y} q8 -9 16 0 q8 -9 16 0" fill="none" stroke="{col}" stroke-width="2.2" opacity=".6"/>')

def hills(a, c1, c2, c3, y0=330):
    a(f'<path d="M0 {y0} Q200 {y0-80} 420 {y0-20} T820 {y0-40} T1220 {y0-30} T1600 {y0-60} V560 H0Z" fill="{c1}" opacity=".9"/>')
    a(f'<path d="M0 {y0+40} Q260 {y0-30} 520 {y0+30} T1020 {y0+10} T1600 {y0+20} V560 H0Z" fill="{c2}"/>')
    a(f'<path d="M0 {y0+80} Q400 {y0+30} 800 {y0+70} T1600 {y0+55} V560 H0Z" fill="{c3}"/>')

def ground(a, c1, c2):
    a(f'<path d="M0 480 Q300 450 640 478 T1300 470 T1600 480 V560 H0Z" fill="{c1}"/>')
    a(f'<path d="M0 520 Q400 495 900 518 T1600 510 V560 H0Z" fill="{c2}"/>')

def tree(a, x, y, s=1, c1="#5f8a3a", c2="#4a7230"):
    a(f'<g transform="translate({x},{y}) scale({s})"><rect x="-6" y="-10" width="12" height="60" rx="4" fill="#6b4a2f"/><circle cx="0" cy="-40" r="44" fill="{c1}"/><circle cx="-34" cy="-18" r="30" fill="{c2}"/><circle cx="34" cy="-20" r="30" fill="{c2}"/><circle cx="0" cy="-70" r="26" fill="{c1}"/></g>')

def palm(a, x, y, s=1):
    a(f'<g transform="translate({x},{y}) scale({s})"><path d="M0 0 Q8 -60 -4 -120" stroke="#7b5a3a" stroke-width="9" fill="none" stroke-linecap="round"/>'
      + ''.join(f'<path d="M-4 -120 q{dx} {dy} {ex} {ey}" stroke="#4f7d2f" stroke-width="7" fill="none" stroke-linecap="round"/>' for dx, dy, ex, ey in [(-40, -22, -62, 10), (40, -26, 64, 8), (-20, -40, -30, -6), (24, -40, 36, -4), (0, -46, 2, -14)]) + '</g>')

def hut(a, x, y, s=1, wall="#d9a56b", roof="#b9843f", door="#6b4a2f"):
    a(f'<g transform="translate({x},{y}) scale({s})"><rect x="-60" y="-70" width="120" height="70" fill="{wall}"/><rect x="-60" y="-14" width="120" height="14" fill="#c48b52" opacity=".6"/>'
      f'<path d="M-82 -66 L0 -140 L82 -66 Z" fill="{roof}"/>'
      + ''.join(f'<path d="M{-70+i*22} -70 L{-40+i*14} -116" stroke="#9a6a2c" stroke-width="2" opacity=".6"/>' for i in range(7)) +
      f'<rect x="-16" y="-50" width="32" height="50" rx="14 14 0 0" fill="{door}"/><rect x="30" y="-52" width="20" height="20" fill="#f5e2b8" stroke="{door}" stroke-width="3"/></g>')

def person(a, x, y, s, cloth, skin="#7b4b2a", coat=False):
    extra = '<path d="M-4 -48 L0 -30 L4 -48Z" fill="#fff" opacity=".9"/>' if coat else ''
    a(f'<g transform="translate({x},{y}) scale({s})"><circle cx="0" cy="-58" r="9" fill="{skin}"/><path d="M-12 -48 h24 l8 48 h-40Z" fill="{cloth}"/>{extra}<rect x="-7" y="0" width="5" height="12" fill="{skin}"/><rect x="2" y="0" width="5" height="12" fill="{skin}"/></g>')

def tufts(a, seed, colr="#5f8a3a", flowers=("#e0653a", "#f2b134", "#d94f7a")):
    r = random.Random(seed)
    for _ in range(40):
        x = r.randint(0, W); y = r.randint(525, 552)
        a(f'<path d="M{x} {y} l-4 -14 M{x} {y} l0 -18 M{x} {y} l4 -14" stroke="{colr}" stroke-width="2" fill="none" opacity=".8"/>')
    for _ in range(18):
        x = r.randint(0, W); y = r.randint(528, 552)
        a(f'<circle cx="{x}" cy="{y-18}" r="3.2" fill="{r.choice(flowers)}"/>')

def svg(name, body):
    path = os.path.join(OUT, name)
    open(path, 'w').write(body)
    print('wrote', os.path.normpath(path))

def scene(fn):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMax slice">']
    fn(o.append); o.append('</svg>')
    return '\n'.join(o)

def strip(fn, hill1, hill2, g1, g2):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 70">']
    a = o.append
    a(f'<path d="M0 38 Q260 8 520 34 T1040 28 T1600 22 V70 H0Z" fill="{hill1}"/>')
    a(f'<path d="M0 50 Q320 28 700 48 T1320 42 T1600 46 V70 H0Z" fill="{hill2}"/>')
    fn(a)
    a(f'<path d="M0 58 Q400 50 800 58 T1600 55 V70 H0Z" fill="{g1}"/><path d="M0 65 Q500 60 1000 65 T1600 63 V70 H0Z" fill="{g2}"/></svg>')
    return '\n'.join(o)

# strip props (drawn at y=52 baseline)
def s_hut(a, x, y=52): a(f'<g transform="translate({x},{y})"><rect x="-16" y="-18" width="32" height="18" fill="#d9a56b"/><path d="M-23 -17 L0 -38 L23 -17Z" fill="#b9843f"/><rect x="-4" y="-13" width="8" height="13" rx="4 4 0 0" fill="#6b4a2f"/></g>')
def s_tree(a, x, y=52, c1="#5f8a3a", c2="#4a7230"): a(f'<g transform="translate({x},{y})"><rect x="-2" y="-2" width="4" height="16" fill="#6b4a2f"/><circle cx="0" cy="-11" r="12" fill="{c1}"/><circle cx="-9" cy="-4" r="8" fill="{c2}"/><circle cx="9" cy="-5" r="8" fill="{c2}"/></g>')
def s_palm(a, x, y=52): a(f'<g transform="translate({x},{y})"><path d="M0 0 Q3 -16 -1 -32" stroke="#7b5a3a" stroke-width="3" fill="none" stroke-linecap="round"/>' + ''.join(f'<path d="M-1 -32 q{dx} {dy} {ex} {ey}" stroke="#4f7d2f" stroke-width="2.5" fill="none" stroke-linecap="round"/>' for dx, dy, ex, ey in [(-11, -6, -17, 3), (11, -7, 17, 2), (-5, -11, -8, -2), (6, -11, 10, -1)]) + '</g>')
def s_reeds(a, x, y=54, c="#5f8a3a"): a(f'<g transform="translate({x},{y})" stroke="{c}" stroke-width="2.5" fill="none" stroke-linecap="round"><path d="M0 0 q-2 -14 -6 -26"/><path d="M6 0 q0 -18 3 -32"/><path d="M12 0 q3 -12 8 -22"/></g><ellipse cx="{x+8}" cy="{y-26}" rx="2.4" ry="5" fill="#8a5a2a" transform="rotate(-8 {x+8} {y-26})"/>')
def s_pump(a, x, y=54): a(f'<g transform="translate({x},{y})"><rect x="-6" y="-24" width="12" height="24" fill="#4b6a7a"/><path d="M-6 -24 h22 v5 h-22Z" fill="#37505e"/><path d="M-6 -30 l-14 -6" stroke="#37505e" stroke-width="3" stroke-linecap="round"/><path d="M12 -19 v10" stroke="#3b82c4" stroke-width="2.5" stroke-linecap="round"/></g>')
def s_bars(a, x, y=56, c="#e2674a"):
    hs = [6, 10, 18, 28, 36, 30, 20, 12, 7]
    for i, h in enumerate(hs): a(f'<rect x="{x+i*9}" y="{y-h}" width="7" height="{h}" fill="{c}" opacity=".92"/>')
def s_lens(a, x, y=40): a(f'<g transform="translate({x},{y})" fill="none" stroke="#1e3a5f" stroke-width="3"><circle cx="0" cy="0" r="9" fill="#fff" fill-opacity=".5"/><path d="M7 7 l11 11" stroke-linecap="round" stroke-width="4"/></g>')
def s_house(a, x, y=52, wall="#e8c9a0", roof="#b5533c"): a(f'<g transform="translate({x},{y})"><rect x="-14" y="-16" width="28" height="16" fill="{wall}"/><path d="M-19 -15 L0 -32 L19 -15Z" fill="{roof}"/><rect x="-3" y="-10" width="6" height="10" fill="#6b4a2f"/></g>')
def s_heart(a, x, y=36, c="#d6336c"): a(f'<g transform="translate({x},{y}) scale(.9)"><path d="M0 12 C-18 -2 -12 -18 0 -8 C12 -18 18 -2 0 12Z" fill="{c}"/></g>')
def s_bench(a, x, y=54): a(f'<g transform="translate({x},{y})"><rect x="-22" y="-14" width="44" height="5" fill="#8a5a2a"/><rect x="-18" y="-9" width="4" height="9" fill="#6b4a2f"/><rect x="14" y="-9" width="4" height="9" fill="#6b4a2f"/><rect x="-22" y="-26" width="44" height="4" fill="#8a5a2a"/></g>')
def s_fig(a, x, y, cloth, s=.5, skin="#7b4b2a"): a(f'<g transform="translate({x},{y}) scale({s})"><circle cx="0" cy="-58" r="9" fill="{skin}"/><path d="M-12 -48 h24 l8 48 h-40Z" fill="{cloth}"/><rect x="-7" y="0" width="5" height="12" fill="{skin}"/><rect x="2" y="0" width="5" height="12" fill="{skin}"/></g>')

# ========== 1. ENVIRONMENT (water) ==========
def env_scene(a):
    sky(a, "#cfe9f5", "#e6f4f1", "#f3f8ee", sun=("#f7c25a", 1290, 140, True)); clouds(a); birds(a, col="#4a6a7a")
    hills(a, "#bcd8c2", "#9fc7a4", "#86b98a", 320)
    # distant factory & chimney
    a('<g transform="translate(250,338)"><rect x="0" y="-40" width="90" height="40" fill="#b8c4cc"/><rect x="62" y="-96" width="16" height="60" fill="#a2afb8"/><rect x="10" y="-50" width="20" height="10" fill="#a2afb8"/></g>')
    a('<path d="M334 244 q-10 -24 8 -44 q18 -20 0 -44" stroke="#fff" stroke-width="9" fill="none" opacity=".55" stroke-linecap="round"/>')
    ground(a, "#8cb872", "#78a65c")
    # river
    a('<path d="M860 330 Q820 380 880 410 Q960 450 880 490 Q800 530 760 560 L1130 560 Q1100 520 1060 490 Q1010 450 1090 420 Q1150 395 1010 335 Z" fill="#6bb5d6"/>')
    a('<path d="M890 420 Q960 440 905 480" stroke="#bfe6f5" stroke-width="3" fill="none" opacity=".8"/><path d="M960 380 q30 10 10 25" stroke="#bfe6f5" stroke-width="3" fill="none" opacity=".8"/><path d="M930 520 q40 6 70 -4" stroke="#bfe6f5" stroke-width="3" fill="none" opacity=".7"/>')
    # trees & huts
    palm(a, 120, 455, 1.0); tree(a, 330, 455, .8, "#4f8a52", "#3d6f42"); hut(a, 560, 455, .85)
    tree(a, 1250, 450, .9, "#4f8a52", "#3d6f42"); hut(a, 1440, 458, .9, "#e0b07a"); palm(a, 1560, 460, .9)
    # hand pump (tube well)
    a('<g transform="translate(700,498)"><rect x="-9" y="-58" width="18" height="58" fill="#4b6a7a"/><rect x="-14" y="-64" width="54" height="12" fill="#37505e"/><path d="M-14 -76 l-34 -14" stroke="#37505e" stroke-width="7" stroke-linecap="round"/><path d="M30 -52 v30" stroke="#3b82c4" stroke-width="5" stroke-linecap="round"/><ellipse cx="0" cy="2" rx="40" ry="9" fill="#8a8a82"/></g>')
    person(a, 770, 516, 1.0, "#c2410c"); a('<ellipse cx="735" cy="508" rx="12" ry="9" fill="#b9663a"/>')
    person(a, 640, 512, .8, "#2f6b8a")
    # reeds
    for x in (850, 1075, 1100, 840):
        a(f'<g stroke="#4f7d2f" stroke-width="3" fill="none" stroke-linecap="round"><path d="M{x} 520 q-4 -26 -10 -46"/><path d="M{x+8} 520 q0 -32 6 -58"/><path d="M{x+16} 520 q5 -22 14 -40"/></g>')
    tufts(a, 11, "#4f7d2f", ("#7fc4e8", "#f2b134", "#ffffff"))

def env_strip():
    return strip(lambda a: (s_reeds(a, 190), s_pump(a, 260), s_hut(a, 345), s_palm(a, 430), s_reeds(a, 480), s_palm(a, 1130), s_hut(a, 1210), s_reeds(a, 1290), s_tree(a, 1360, c1="#4f8a52", c2="#3d6f42"), s_reeds(a, 1440)),
                 "#c4dfd0", "#a5cfae", "#8cb872", "#78a65c")

# ========== 2. EPIDEMIOLOGY ==========
def epi_scene(a):
    sky(a, "#d7e6f5", "#e9f0f7", "#f6f6f2", sun=("#f7c25a", 1300, 140, True)); clouds(a); birds(a, col="#58708a")
    hills(a, "#c5d6ca", "#a9c3b4", "#8fb09f", 330)
    # town skyline
    bl = [(200, 70, 120, "#c9d3de"), (275, 60, 90, "#d6dde6"), (340, 90, 150, "#bcc8d6"), (440, 70, 105, "#d1d9e3"), (1020, 80, 130, "#c9d3de"), (1110, 60, 95, "#d6dde6"), (1175, 85, 145, "#bcc8d6")]
    for x, w, h, c in bl:
        a(f'<rect x="{x}" y="{360-h}" width="{w}" height="{h}" fill="{c}"/>' + ''.join(f'<rect x="{x+8+(i%3)*(w//3)}" y="{360-h+10+(i//3)*22}" width="9" height="11" fill="#eef3f8"/>' for i in range(min(12, (h//22)*3))))
    # hospital with red cross
    a('<g transform="translate(700,360)"><rect x="-90" y="-110" width="180" height="110" fill="#f4f1ea"/><rect x="-100" y="-120" width="200" height="14" fill="#c9d3de"/><rect x="-14" y="-96" width="28" height="64" fill="#d64545"/><rect x="-32" y="-78" width="64" height="28" fill="#d64545"/>'
      '<rect x="-60" y="-40" width="26" height="40" fill="#9db4c9"/><rect x="34" y="-40" width="26" height="40" fill="#9db4c9"/></g>')
    ground(a, "#8fb59a", "#7aa38a")
    # epidemic curve as foreground bars
    hs = [8, 14, 26, 44, 70, 104, 130, 118, 92, 64, 40, 24, 14, 8]
    x0 = 330
    for i, h in enumerate(hs):
        a(f'<rect x="{x0+i*68}" y="{540-h}" width="58" height="{h}" rx="4" fill="#e2674a" opacity=".92"/><rect x="{x0+i*68}" y="{540-h}" width="58" height="6" rx="3" fill="#f08a6e"/>')
    a('<path d="M300 540 H1300" stroke="#4a5a6a" stroke-width="3"/><path d="M300 540 V380" stroke="#4a5a6a" stroke-width="3"/>')
    # magnifier over peak
    a('<g transform="translate(1000,420)" fill="none" stroke="#1e3a5f"><circle cx="0" cy="0" r="46" stroke-width="9" fill="#ffffff" fill-opacity=".35"/><path d="M33 33 l52 52" stroke-width="14" stroke-linecap="round"/></g>')
    # map pins
    for x, y in [(560, 300), (820, 285), (1230, 310), (140, 320)]:
        a(f'<g transform="translate({x},{y})"><path d="M0 0 C-14 -20 -14 -38 0 -38 C14 -38 14 -20 0 0Z" fill="#d64545"/><circle cx="0" cy="-26" r="5" fill="#fff"/></g>')
    person(a, 180, 528, .9, "#2f6b8a"); person(a, 1420, 524, 1.0, "#b8336a"); person(a, 1490, 528, .8, "#c2410c")
    tufts(a, 12, "#5f8a6a", ("#e2674a", "#f2b134", "#ffffff"))

def epi_strip():
    return strip(lambda a: (s_house(a, 190), s_bars(a, 235), s_house(a, 345, wall="#cfd9e3", roof="#6a7f95"), s_lens(a, 430), s_bars(a, 1110), s_house(a, 1215), s_lens(a, 1290), s_house(a, 1370, wall="#cfd9e3", roof="#6a7f95"), s_tree(a, 1440)),
                 "#cfdde0", "#b3cdc4", "#8fb59a", "#7aa38a")

# ========== 3. AETCOM (doctor-patient) ==========
def aet_scene(a):
    sky(a, "#f7d9df", "#fbe9e2", "#fdf3e7", sun=("#f4a261", 300, 170, True)); clouds(a, ((700, 80, .9), (1100, 130, .7), (1450, 70, .8))); birds(a, ((900, 150), (930, 138)), "#8a5a6a")
    hills(a, "#e3cfc3", "#d3c3a6", "#b7c392", 340)
    # PHC building
    a('<g transform="translate(1180,400)"><rect x="-130" y="-120" width="260" height="120" fill="#f6ede0"/><path d="M-146 -118 L0 -190 L146 -118Z" fill="#b5533c"/><rect x="-20" y="-80" width="40" height="80" rx="18 18 0 0" fill="#6b4a2f"/>'
      '<rect x="-100" y="-90" width="44" height="40" fill="#cfe3ee" stroke="#6b4a2f" stroke-width="4"/><rect x="56" y="-90" width="44" height="40" fill="#cfe3ee" stroke="#6b4a2f" stroke-width="4"/>'
      '<circle cx="0" cy="-130" r="20" fill="#fff"/><path d="M0 -116 C-16 -126 -12 -142 0 -134 C12 -142 16 -126 0 -116Z" fill="#d64545"/></g>')
    ground(a, "#a9bd7c", "#93aa66")
    # big tree with bench
    tree(a, 300, 470, 1.4, "#6a9a4a", "#547f3a")
    a('<g transform="translate(565,520)"><rect x="-70" y="-26" width="140" height="8" fill="#8a5a2a"/><rect x="-60" y="-18" width="8" height="18" fill="#6b4a2f"/><rect x="52" y="-18" width="8" height="18" fill="#6b4a2f"/></g>')
    # doctor (white coat) and patient (sari), facing, with speech hearts
    person(a, 520, 506, 1.5, "#f8f8f8", "#8a5a3a", coat=True)
    a('<circle cx="520" cy="436" r="3" fill="#3b82c4"/><path d="M508 470 q12 18 24 0" stroke="#3b82c4" stroke-width="3" fill="none"/>')  # stethoscope
    person(a, 615, 506, 1.4, "#b8336a")
    for x, y, s, c in [(560, 380, 1.4, "#d6336c"), (590, 340, .9, "#f08a6e"), (480, 350, .8, "#d6336c")]:
        a(f'<g transform="translate({x},{y}) scale({s})"><path d="M0 12 C-18 -2 -12 -18 0 -8 C12 -18 18 -2 0 12Z" fill="{c}" opacity=".9"/></g>')
    # speech bubbles
    a('<g fill="#fff" opacity=".92"><rect x="430" y="360" width="76" height="40" rx="14"/><path d="M470 400 l10 14 l6 -14Z"/><rect x="620" y="330" width="86" height="40" rx="14"/><path d="M640 370 l-8 16 l18 -16Z"/></g>')
    a('<g fill="#b5a28f"><circle cx="452" cy="380" r="4"/><circle cx="468" cy="380" r="4"/><circle cx="484" cy="380" r="4"/><circle cx="645" cy="350" r="4"/><circle cx="662" cy="350" r="4"/><circle cx="679" cy="350" r="4"/></g>')
    palm(a, 80, 470, 1.0); palm(a, 1500, 480, .9)
    tufts(a, 13, "#6a9a4a", ("#d6336c", "#f2b134", "#ffffff"))

def aet_strip():
    return strip(lambda a: (s_bench(a, 195), s_heart(a, 250), s_tree(a, 330, c1="#6a9a4a", c2="#547f3a"), s_heart(a, 400, 30), s_fig(a, 480, 58, "#b8336a"), s_house(a, 1130, wall="#f6ede0"), s_heart(a, 1200), s_bench(a, 1285), s_fig(a, 1350, 58, "#f8f8f8", skin="#8a5a3a"), s_palm(a, 1440)),
                 "#ecd9cc", "#d9cfae", "#a9bd7c", "#93aa66")

# ========== 4. DEMOGRAPHY ==========
def demo_scene(a):
    sky(a, "#fde2b8", "#fdeccf", "#fdf6e6", sun=("#f08a3a", 1280, 150, True)); clouds(a); birds(a)
    hills(a, "#e4d9a8", "#cdd08e", "#b4c277", 330)
    # growing-population curve across the sky
    a('<path d="M120 300 C400 290 700 270 900 210 S1250 80 1500 40" fill="none" stroke="#b45309" stroke-width="6" stroke-dasharray="14 10" stroke-linecap="round" opacity=".7"/>')
    for x, y in [(120, 300), (500, 285), (900, 210), (1250, 110), (1500, 40)]:
        a(f'<circle cx="{x}" cy="{y}" r="9" fill="#b45309"/>')
    # dense houses stepping up the hill
    for i, (x, y, s) in enumerate([(300, 420, .6), (380, 410, .55), (460, 425, .6), (540, 415, .55), (620, 430, .65), (1000, 420, .6), (1080, 412, .55), (1160, 425, .6), (1240, 415, .55), (1320, 430, .65), (1400, 420, .6)]):
        hut(a, x, y, s, wall=["#e0b07a", "#d9a56b", "#e8c28f"][i % 3], roof=["#b9843f", "#a8582f", "#b9843f"][i % 3])
    ground(a, "#a9bd5f", "#93a94d")
    # population pyramid signboard
    a('<g transform="translate(800,440)"><rect x="-8" y="0" width="16" height="80" fill="#6b4a2f"/><rect x="-120" y="-90" width="240" height="96" rx="8" fill="#fff8e8" stroke="#6b4a2f" stroke-width="6"/>')
    rows = [200, 176, 150, 120, 90, 60]
    for i, w in enumerate(rows):
        a(f'<rect x="{-w//2+0}" y="{-80+i*14}" width="{w//2.2}" height="11" fill="#2f8f9d"/><rect x="0" y="{-80+i*14}" width="{w//2.2}" height="11" fill="#e2674a"/>')
    a('</g>')
    # family
    person(a, 540, 520, 1.3, "#2f6b8a"); person(a, 600, 520, 1.25, "#c2410c"); person(a, 566, 524, .7, "#f2b134"); person(a, 592, 526, .6, "#b8336a")
    person(a, 960, 520, 1.0, "#b8336a"); person(a, 1020, 524, .8, "#2f8f9d")
    palm(a, 100, 470, 1.0); tree(a, 220, 470, .75, "#7a9a3a", "#5f7f2a"); palm(a, 1540, 470, 1.0)
    tufts(a, 14, "#7a9a3a", ("#e2674a", "#f2b134", "#ffffff"))

def demo_strip():
    return strip(lambda a: (s_hut(a, 190), s_hut(a, 235), s_fig(a, 285, 58, "#2f6b8a"), s_fig(a, 305, 58, "#c2410c"), s_fig(a, 322, 58, "#f2b134", .35), s_hut(a, 400), s_palm(a, 470), s_palm(a, 1130), s_hut(a, 1205), s_hut(a, 1250), s_fig(a, 1330, 58, "#b8336a"), s_fig(a, 1350, 58, "#2f8f9d", .4), s_hut(a, 1420)),
                 "#e8dfb4", "#d1d396", "#a9bd5f", "#93a94d")

# ========== 5. CAMP (diseases) ==========
def camp_scene(a):
    sky(a, "#d9eee6", "#ecf5ee", "#f8f6ec", sun=("#f7c25a", 1290, 140, True)); clouds(a); birds(a, col="#5a7a6a")
    hills(a, "#c3dcc4", "#a7cba9", "#8fbb92", 330)
    # bunting
    a('<path d="M60 120 Q400 190 760 120" stroke="#8a6a4a" stroke-width="3" fill="none"/>')
    cols = ["#d64545", "#f2b134", "#fff", "#2f8f9d", "#d64545", "#f2b134", "#fff", "#2f8f9d", "#d64545"]
    for i, c in enumerate(cols):
        x = 100 + i * 72; y = 120 + 70 * (1 - ((x - 410) / 350) ** 2) * .62 + 0
        a(f'<path d="M{x} {y:.0f} l24 0 l-12 28Z" fill="{c}" opacity=".95"/>')
    # big tent with red cross
    a('<g transform="translate(470,430)"><path d="M-190 0 L-150 -110 L0 -170 L150 -110 L190 0Z" fill="#f4efe4"/><path d="M-150 -110 L0 -170 L150 -110" fill="none" stroke="#d64545" stroke-width="10"/>'
      '<path d="M-60 0 L-60 -70 Q0 -100 60 -70 L60 0Z" fill="#6b4a2f"/><rect x="-16" y="-150" width="32" height="12" fill="#d64545"/><rect x="-6" y="-160" width="12" height="32" fill="#d64545"/></g>')
    # ambulance
    a('<g transform="translate(1180,452)"><rect x="-120" y="-80" width="170" height="80" rx="10" fill="#fff"/><path d="M50 -80 h46 l24 34 v46 h-70Z" fill="#f1f1ec"/><rect x="64" y="-70" width="30" height="28" fill="#cfe3ee"/><rect x="-56" y="-60" width="22" height="46" fill="#d64545"/><rect x="-68" y="-48" width="46" height="22" fill="#d64545"/>'
      '<circle cx="-70" cy="2" r="19" fill="#3a3a3a"/><circle cx="76" cy="2" r="19" fill="#3a3a3a"/><circle cx="-70" cy="2" r="8" fill="#bbb"/><circle cx="76" cy="2" r="8" fill="#bbb"/><rect x="-20" y="-96" width="30" height="14" rx="5" fill="#d64545"/></g>')
    ground(a, "#93bf86", "#7eac72")
    # mosquito-net cot
    a('<g transform="translate(860,500)"><rect x="-70" y="-26" width="140" height="12" fill="#8a5a2a"/><rect x="-66" y="-14" width="8" height="22" fill="#6b4a2f"/><rect x="58" y="-14" width="8" height="22" fill="#6b4a2f"/>'
      '<path d="M-80 -120 L0 -140 L80 -120 L66 -26 H-66Z" fill="#ffffff" opacity=".6" stroke="#b9c9d4" stroke-width="3"/><path d="M-60 -110 L-48 -28 M-30 -118 L-24 -28 M0 -122 L0 -28 M30 -118 L24 -28 M60 -110 L48 -28" stroke="#b9c9d4" stroke-width="2" opacity=".8"/></g>')
    # queue of villagers
    for i, (x, c) in enumerate([(290, "#2f6b8a"), (340, "#c2410c"), (392, "#b8336a"), (440, "#2f8f9d")]):
        person(a, x, 520 - (i % 2) * 4, 1.05, c)
    person(a, 620, 516, 1.2, "#f8f8f8", "#8a5a3a", coat=True)
    a('<g transform="translate(700,520)"><rect x="-26" y="-38" width="52" height="38" rx="6" fill="#2f8f9d"/><rect x="-26" y="-44" width="52" height="8" rx="3" fill="#1f6b78"/><rect x="-5" y="-30" width="10" height="22" fill="#fff"/><rect x="-11" y="-24" width="22" height="10" fill="#fff"/></g>')
    palm(a, 90, 470, 1.0); tree(a, 1500, 470, .8, "#5f9a5a", "#4a7f46")
    tufts(a, 21, "#5f9a5a", ("#d64545", "#f2b134", "#ffffff"))

def camp_strip():
    def cross(a, x, y=40): a(f'<g transform="translate({x},{y})"><rect x="-10" y="-10" width="20" height="20" rx="3" fill="#fff" stroke="#d64545" stroke-width="2"/><rect x="-6" y="-2" width="12" height="4" fill="#d64545"/><rect x="-2" y="-6" width="4" height="12" fill="#d64545"/></g>')
    def tent(a, x, y=54): a(f'<g transform="translate({x},{y})"><path d="M-26 0 L-18 -22 L0 -32 L18 -22 L26 0Z" fill="#f4efe4"/><path d="M-18 -22 L0 -32 L18 -22" fill="none" stroke="#d64545" stroke-width="2.5"/><path d="M-8 0 V-12 Q0 -17 8 -12 V0Z" fill="#6b4a2f"/></g>')
    def syringe(a, x, y=44): a(f'<g transform="translate({x},{y}) rotate(-35)"><rect x="-14" y="-4" width="26" height="8" rx="2" fill="#eaf4f6" stroke="#2f8f9d" stroke-width="2"/><rect x="12" y="-1" width="12" height="2" fill="#2f8f9d"/><rect x="-20" y="-5" width="4" height="10" fill="#2f8f9d"/></g>')
    return strip(lambda a: (tent(a, 200), cross(a, 255), s_fig(a, 310, 58, "#2f6b8a"), s_fig(a, 345, 58, "#c2410c"), syringe(a, 410), s_tree(a, 475, c1="#5f9a5a", c2="#4a7f46"), s_tree(a, 1130, c1="#5f9a5a", c2="#4a7f46"), cross(a, 1200), tent(a, 1270), s_fig(a, 1345, 58, "#f8f8f8", skin="#8a5a3a"), syringe(a, 1410), s_palm(a, 1470)),
                 "#cfe5d4", "#b3d4b5", "#93bf86", "#7eac72")

# ========== 6. ASHA (health programmes) ==========
def asha_scene(a):
    sky(a, "#e6dcf5", "#f1e9f7", "#faf3ee", sun=("#f6b04a", 1290, 150, True)); clouds(a); birds(a, col="#7a5a8a")
    # pennant bunting in programme colours
    a('<path d="M40 90 Q420 170 800 90 T1560 100" stroke="#7a5a8a" stroke-width="3" fill="none"/>')
    cols = ["#e5243b", "#dda63a", "#4c9f38", "#c5192d", "#ff3a21", "#26bde2", "#fcc30b", "#a21942", "#fd6925", "#dd1367", "#fd9d24", "#bf8b2e", "#3f7e44", "#0a97d9", "#56c02b", "#00689d", "#19486a"]
    for i, c in enumerate(cols):
        x = 70 + i * 90
        y = 90 + (80 * (1 - ((x % 760) - 380) ** 2 / 380 ** 2) * .85 if x < 800 else 80 * (1 - (((x - 800) % 760) - 380) ** 2 / 380 ** 2) * .85) + 6
        a(f'<path d="M{x} {y:.0f} l26 0 l-13 30Z" fill="{c}"/>')
    hills(a, "#d9cdea", "#c8c9a5", "#aebf86", 340)
    # anganwadi building
    a('<g transform="translate(1180,420)"><rect x="-140" y="-120" width="280" height="120" fill="#fde68a"/><path d="M-156 -118 L0 -182 L156 -118Z" fill="#c2410c"/><rect x="-22" y="-84" width="44" height="84" rx="20 20 0 0" fill="#6b4a2f"/>'
      '<rect x="-112" y="-92" width="48" height="42" fill="#cfe3ee" stroke="#6b4a2f" stroke-width="4"/><rect x="64" y="-92" width="48" height="42" fill="#cfe3ee" stroke="#6b4a2f" stroke-width="4"/>'
      '<rect x="-70" y="-148" width="140" height="22" rx="4" fill="#fff" stroke="#6b4a2f" stroke-width="3"/><circle cx="-44" cy="-137" r="6" fill="#e2674a"/><circle cx="-24" cy="-137" r="6" fill="#4c9f38"/><circle cx="-4" cy="-137" r="6" fill="#26bde2"/></g>')
    ground(a, "#a8bf7a", "#94ab66")
    # kids playing
    for x, c in [(1000, "#e5243b"), (1050, "#26bde2"), (1100, "#fcc30b")]:
        person(a, x, 524, .62, c)
    a('<circle cx="1075" cy="478" r="14" fill="#e5243b"/><path d="M1061 478 h28 M1075 464 v28" stroke="#fff" stroke-width="2"/>')
    # ASHA with bag, mother with baby
    person(a, 520, 514, 1.5, "#7e22ce", "#8a5a3a")
    a('<rect x="540" y="466" width="22" height="26" rx="4" fill="#2f8f9d"/><rect x="547" y="474" width="8" height="10" fill="#fff"/>')
    person(a, 640, 514, 1.4, "#e5243b")
    a('<g transform="translate(662,470)"><ellipse cx="0" cy="0" rx="14" ry="10" fill="#fff"/><circle cx="-8" cy="-6" r="7" fill="#8a5a3a"/></g>')
    # bicycle
    a('<g transform="translate(330,520)" stroke="#444" stroke-width="4" fill="none"><circle cx="-34" cy="0" r="22"/><circle cx="34" cy="0" r="22"/><path d="M-34 0 L-6 -34 L24 -34 L34 0 M-6 -34 L8 0 L-34 0 M24 -34 L20 -48 L34 -48 M-8 -38 L-14 -40"/></g>')
    tree(a, 140, 470, .9, "#8aa94a", "#6f8f3a"); palm(a, 1520, 470, .9)
    tufts(a, 22, "#7f9a4a", ("#7e22ce", "#f2b134", "#ffffff"))

def asha_strip():
    def flag(a, x, y=30, cols=("#e5243b", "#fcc30b", "#4c9f38")):
        a(f'<g transform="translate({x},{y})"><path d="M0 0 V26" stroke="#7a5a8a" stroke-width="2"/>' + ''.join(f'<rect x="{1+i*0}" y="{i*5}" width="18" height="5" fill="{c}"/>' for i, c in enumerate(cols)) + '</g>')
    def bike(a, x, y=54): a(f'<g transform="translate({x},{y})" stroke="#555" stroke-width="2" fill="none"><circle cx="-12" cy="-8" r="8"/><circle cx="12" cy="-8" r="8"/><path d="M-12 -8 L-2 -20 L9 -20 L12 -8 M-2 -20 L3 -8 L-12 -8"/></g>')
    return strip(lambda a: (flag(a, 190), s_fig(a, 245, 58, "#7e22ce"), s_fig(a, 280, 58, "#e5243b"), s_heart(a, 320, 24, "#a21942"), bike(a, 395), flag(a, 450), flag(a, 1130, cols=("#26bde2", "#a21942", "#fd9d24")), s_house(a, 1200, wall="#fde68a", roof="#c2410c"), s_fig(a, 1280, 58, "#e5243b"), s_fig(a, 1310, 58, "#26bde2", .4), bike(a, 1370), s_tree(a, 1440, c1="#8aa94a", c2="#6f8f3a")),
                 "#e1d7ee", "#cfcbae", "#a8bf7a", "#94ab66")

# ========== 7. LEARN (education / planning / global) ==========
def learn_scene(a):
    sky(a, "#d9def7", "#e9ecf9", "#f6f4ee", sun=("#f7c25a", 300, 150, True)); clouds(a, ((700, 80, .9), (1100, 120, .7), (1450, 60, .8))); birds(a, ((900, 150), (930, 138)), "#5a5a8a")
    hills(a, "#cfd3ea", "#b6c3c9", "#9fb89a", 340)
    # school building with bell tower
    a('<g transform="translate(1150,420)"><rect x="-150" y="-110" width="300" height="110" fill="#fbe7a8"/><rect x="-24" y="-190" width="48" height="84" fill="#f2d57a"/><path d="M-34 -188 L0 -222 L34 -188Z" fill="#b5533c"/><circle cx="0" cy="-150" r="10" fill="#8a6a2a"/>'
      '<rect x="-132" y="-84" width="48" height="40" fill="#cfe3ee" stroke="#6b4a2f" stroke-width="4"/><rect x="84" y="-84" width="48" height="40" fill="#cfe3ee" stroke="#6b4a2f" stroke-width="4"/><rect x="-22" y="-76" width="44" height="76" rx="20 20 0 0" fill="#6b4a2f"/>'
      '<path d="M-160 -108 H160 V-96 H-160Z" fill="#b5533c"/></g>')
    ground(a, "#9cb98a", "#86a674")
    # blackboard on easel with chart
    a('<g transform="translate(560,500)"><path d="M-70 0 L-50 -150 M70 0 L50 -150 M0 0 V-80" stroke="#6b4a2f" stroke-width="7"/><rect x="-92" y="-250" width="184" height="124" rx="6" fill="#2f4a3f" stroke="#8a5a2a" stroke-width="8"/>'
      '<rect x="-66" y="-100" width="22" height="-26" fill="#fff"/>' + ''.join(f'<rect x="{-70+i*30}" y="{-140-h}" width="20" height="{h}" fill="{c}"/>' for i, (h, c) in enumerate([(22, "#f2b134"), (40, "#e2674a"), (56, "#7fd1c8"), (34, "#fff")])) + '<path d="M-70 -138 H66" stroke="#fff" stroke-width="3"/></g>')
    # globe on stand
    a('<g transform="translate(860,500)"><path d="M0 0 V-60" stroke="#6b4a2f" stroke-width="8"/><ellipse cx="0" cy="2" rx="40" ry="9" fill="#6b4a2f"/><circle cx="0" cy="-110" r="56" fill="#4f9fd6"/>'
      '<path d="M-30 -140 q14 -12 30 -2 q8 16 -6 26 q-14 -2 -24 -10Z M6 -100 q18 -4 26 12 q-6 22 -22 20 q-10 -14 -4 -32Z M-40 -96 q8 -4 12 6 q-4 14 -12 8Z" fill="#6fbf6a"/>'
      '<path d="M-56 -110 H56 M0 -166 V-54" stroke="#fff" stroke-width="2" opacity=".6"/></g>')
    # teacher + learners
    person(a, 400, 518, 1.5, "#3730a3", "#8a5a3a")
    for x, c in [(700, "#e5243b"), (750, "#fcc30b"), (1000, "#26bde2"), (1050, "#2f8f4a")]:
        person(a, x, 526, .7, c)
    # book stack
    a('<g transform="translate(1000,538)"><rect x="-30" y="-10" width="60" height="10" fill="#d64545"/><rect x="-26" y="-20" width="52" height="10" fill="#2f8f9d"/><rect x="-22" y="-30" width="44" height="10" fill="#f2b134"/></g>')
    palm(a, 90, 470, 1.0); tree(a, 220, 470, .8, "#6a9a5a", "#4f7f46")
    tufts(a, 23, "#6a9a5a", ("#3730a3", "#f2b134", "#ffffff"))

def learn_strip():
    def book(a, x, y=54): a(f'<g transform="translate({x},{y})"><rect x="-14" y="-6" width="28" height="6" fill="#d64545"/><rect x="-11" y="-12" width="22" height="6" fill="#2f8f9d"/><rect x="-8" y="-18" width="16" height="6" fill="#f2b134"/></g>')
    def globe(a, x, y=54): a(f'<g transform="translate({x},{y})"><path d="M0 0 V-10" stroke="#6b4a2f" stroke-width="3"/><circle cx="0" cy="-22" r="13" fill="#4f9fd6"/><path d="M-6 -26 q4 -4 8 0 q2 6 -3 7Z" fill="#6fbf6a"/></g>')
    def board(a, x, y=54): a(f'<g transform="translate({x},{y})"><rect x="-20" y="-34" width="40" height="24" rx="2" fill="#2f4a3f" stroke="#8a5a2a" stroke-width="3"/><rect x="-12" y="-22" width="5" height="8" fill="#f2b134"/><rect x="-4" y="-27" width="5" height="13" fill="#e2674a"/><rect x="4" y="-19" width="5" height="5" fill="#fff"/><path d="M-12 -4 L-16 0 M12 -4 L16 0" stroke="#6b4a2f" stroke-width="2"/></g>')
    return strip(lambda a: (board(a, 200), s_fig(a, 255, 58, "#3730a3"), book(a, 310), globe(a, 370), s_tree(a, 440, c1="#6a9a5a", c2="#4f7f46"), s_house(a, 1130, wall="#fbe7a8", roof="#b5533c"), board(a, 1210), globe(a, 1280), s_fig(a, 1340, 58, "#e5243b"), book(a, 1400), s_palm(a, 1460)),
                 "#d3d9ef", "#bcc8cd", "#9cb98a", "#86a674")

# ========== 8. STATS (information / biostatistics / research) ==========
def stats_scene(a):
    sky(a, "#dde5ef", "#ebeff5", "#f7f6f1", sun=("#f7c25a", 1300, 130, True)); clouds(a); birds(a, col="#5a6a7a")
    # bell curve as the big hill
    a('<path d="M0 520 C300 515 480 500 600 400 C700 320 740 200 800 190 C860 200 900 320 1000 400 C1120 500 1300 515 1600 520 V560 H0Z" fill="#c4d3dd"/>')
    a('<path d="M560 520 C640 470 730 250 800 190 C870 250 960 470 1040 520Z" fill="#9db8c9"/>')
    a('<path d="M800 190 V520" stroke="#334155" stroke-width="3" stroke-dasharray="10 8"/>')
    for x, lab in [(560, "-1"), (800, "0"), (1040, "+1")]:
        a(f'<circle cx="{x}" cy="520" r="6" fill="#334155"/>')
    ground(a, "#9fb6a3", "#8aa38f")
    a('<path d="M180 540 H1420" stroke="#334155" stroke-width="3"/>')
    # scatter plot on right
    a('<g transform="translate(1180,300)"><rect x="0" y="0" width="300" height="190" rx="10" fill="#fff" opacity=".85" stroke="#334155" stroke-width="3"/>')
    pts = [(30, 150), (55, 130), (70, 140), (95, 110), (120, 100), (140, 105), (165, 75), (190, 80), (215, 50), (245, 40), (265, 30)]
    for x, y in pts: a(f'<circle cx="{x}" cy="{y}" r="7" fill="#e2674a"/>')
    a('<path d="M20 160 L280 20" stroke="#334155" stroke-width="4" stroke-linecap="round"/></g>')
    # bar chart signboard on left
    a('<g transform="translate(260,300)"><rect x="0" y="0" width="300" height="190" rx="10" fill="#fff" opacity=".85" stroke="#334155" stroke-width="3"/>' + ''.join(f'<rect x="{26+i*52}" y="{170-h}" width="38" height="{h}" fill="{c}"/>' for i, (h, c) in enumerate([(60, "#2f8f9d"), (110, "#f2b134"), (80, "#e2674a"), (140, "#475569"), (100, "#2f8f9d")])) + '</g>')
    # researcher with clipboard
    person(a, 640, 534, 1.3, "#475569", "#8a5a3a")
    a('<rect x="654" y="470" width="30" height="40" rx="3" fill="#fff" stroke="#334155" stroke-width="3"/><path d="M660 482 h18 M660 492 h18 M660 502 h12" stroke="#334155" stroke-width="2"/>')
    person(a, 960, 534, 1.1, "#f59e0b")
    palm(a, 90, 480, 1.0); tree(a, 200, 485, .7, "#6a9a7a", "#4f7f60")
    tufts(a, 24, "#6a9a7a", ("#f59e0b", "#e2674a", "#ffffff"))

def stats_strip():
    def curve(a, x, y=56): a(f'<g transform="translate({x},{y})"><path d="M-30 0 C-16 -2 -10 -34 0 -34 C10 -34 16 -2 30 0Z" fill="#9db8c9"/><path d="M0 -34 V0" stroke="#334155" stroke-width="2" stroke-dasharray="3 3"/></g>')
    def scat(a, x, y=52):
        a(f'<g transform="translate({x},{y})"><path d="M-24 0 L24 -28" stroke="#334155" stroke-width="2.5"/>' + ''.join(f'<circle cx="{px}" cy="{py}" r="3" fill="#e2674a"/>' for px, py in [(-20, -4), (-10, -10), (0, -12), (8, -22), (18, -24)]) + '</g>')
    return strip(lambda a: (curve(a, 200), s_bars(a, 250, c="#2f8f9d"), s_fig(a, 330, 58, "#475569"), scat(a, 400), s_tree(a, 470, c1="#6a9a7a", c2="#4f7f60"), s_bars(a, 1120, c="#f59e0b"), curve(a, 1230), s_fig(a, 1290, 58, "#f59e0b"), scat(a, 1360), s_palm(a, 1440)),
                 "#d3deea", "#b8c8cf", "#9fb6a3", "#8aa38f")

if __name__ == '__main__':
    for name, sc, st in [('env', env_scene, env_strip), ('epi', epi_scene, epi_strip), ('aetcom', aet_scene, aet_strip), ('demog', demo_scene, demo_strip), ('camp', camp_scene, camp_strip), ('asha', asha_scene, asha_strip), ('learn', learn_scene, learn_strip), ('stats', stats_scene, stats_strip)]:
        svg(f'scene-{name}.svg', scene(sc)); svg(f'strip-{name}.svg', st())
