#!/usr/bin/env python3
"""Wire every slide deck to its chapter scene (idempotent).  python3 tools/apply_scenes.py"""
import os, re, subprocess
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
os.chdir(ROOT)
# scene -> (title sky colour, paper, head, accent, accent2, line, quote)  ('village' has no css file; uses slide_village defaults)
PAL = {
 'village': ('#fde7c8',),
 'epi':    ('#d7e6f5', '#f5f8fb', '#14304f', '#1d4e89', '#c2410c', '#c3d3e3', '#e6eef7'),
 'env':    ('#cfe9f5', '#f4faf8', '#0b4a5a', '#0e7490', '#2f855a', '#b9d8d4', '#e3f3ee'),
 'aetcom': ('#f7d9df', '#fdf6f4', '#4a1d3d', '#9d174d', '#4d7c0f', '#e6c9d0', '#fbe8ee'),
 'demog':  ('#fde2b8', '#fffaf0', '#5b3a0a', '#b45309', '#2f8f9d', '#e6d3a8', '#e4f3f4'),
 'camp':   ('#d9eee6', '#fdf7f5', '#4a1414', '#b91c1c', '#0f766e', '#e8cfc8', '#fbe9e6'),
 'asha':   ('#e6dcf5', '#faf7ff', '#2e1a5c', '#7e22ce', '#4c9f38', '#dccbee', '#f1e8fb'),
 'learn':  ('#d9def7', '#f6f6ff', '#1e1b4b', '#3730a3', '#b45309', '#cfd2ef', '#e8eafb'),
 'stats':  ('#dde5ef', '#f8fafc', '#1e293b', '#475569', '#f59e0b', '#d3dbe4', '#e8eef5'),
}
MAP = {}
def put(scene, *files):
    for f in files: MAP[f] = scene
put('village', 'foundations/man-and-medicine.qmd', 'foundations/concept-health-disease.qmd')
put('epi', 'foundations/principles-epidemiology.qmd', 'foundations/epidemiologic-methods.qmd', 'foundations/screening.qmd', 'diseases/communicable-diseases.qmd')
put('camp', 'diseases/ncd.qmd', 'diseases/essential-medicines.qmd', 'diseases/nutrition.qmd', 'diseases/mental-health.qmd')
for d in ('diseases/cd', 'diseases/ncd'):
    for f in sorted(os.listdir(d)):
        if f.endswith('.qmd'): MAP[f'{d}/{f}'] = 'camp'
put('asha', 'programs/health-programmes.qmd', 'programs/mdg-sdg.qmd', 'programs/preventive-medicine.qmd', 'programs/tribal-health.qmd')
put('demog', 'programs/demography.qmd')
for d in ('environment', 'environment/env_health', 'environment/env_health/water'):
    for f in sorted(os.listdir(d)):
        p = f'{d}/{f}'
        if f.endswith('.qmd') and 'revealjs' in open(p).read(): MAP[p] = 'env'
put('learn', 'global/health-education.qmd', 'global/social-sciences.qmd', 'global/health-planning.qmd', 'global/community-health.qmd', 'global/international-health.qmd')
put('stats', 'global/health-information.qmd', 'foundations/biostatistics.qmd', 'post_graduate/dissertation-guide.qmd')
put('aetcom', 'global/aetcom.qmd', 'global/health-talks.qmd')

def write_css(name):
    if name == 'village': return
    sky, paper, head, acc, acc2, line, quote = PAL[name]
    open(f'assets/scene-{name}.css', 'w').write(f'''/* Chapter look: {name}. Loaded after slide_village.css; overrides colours and the bottom strip. */
.reveal {{
  --v-paper: {paper};
  --v-head: {head};
  --v-accent: {acc};
  --v-accent2: {acc2};
  --v-line: {line};
  --v-quote: {quote};
}}
.reveal .slide-background::after {{ background-image: url("strip-{name}.svg"); }}
''')

def apply(path, scene):
    t = open(path).read()
    rel = os.path.relpath('assets', os.path.dirname(path)) + '/'
    m = re.search(r'^---\n(.*?)\n---\n', t, re.S)
    fm, body = m.group(1), t[m.end():]
    # 1. theme + css block (replace whatever is there)
    css = [f'{rel}slide_deck.css', f'{rel}slide_village.css'] + ([] if scene == 'village' else [f'{rel}scene-{scene}.css'])
    css_yaml = '    css:\n' + ''.join(f'      - {c}\n' for c in css)
    fm = re.sub(r'    css:\n(?:      - .*\n)+', '', fm + '\n')            # drop list css
    fm = re.sub(r'    css: .*\n', '', fm)                                  # drop single css
    fm = re.sub(r'    theme: \w+\n', '    theme: serif\n' + css_yaml, fm, 1)
    # 2. slide numbers
    if 'slide-number:' not in fm:
        fm = fm.replace('    theme: serif\n', '    theme: serif\n    slide-number: true\n', 1)
    # 3. title slide scene
    fm = re.sub(r'    title-slide-attributes:\n(?:      .*\n)+', '', fm)
    ts = (f'    title-slide-attributes:\n      data-background-image: {rel}' + ('village-bg.svg' if scene == 'village' else f'scene-{scene}.svg') +
          f'\n      data-background-size: 100% auto\n      data-background-position: center bottom\n      data-background-color: "{PAL[scene][0]}"\n')
    fm = fm.replace('    slide-number: true\n', '    slide-number: true\n' + ts, 1)
    fm = fm.rstrip('\n')
    open(path, 'w').write('---\n' + fm + '\n---\n' + body)

for name in PAL: write_css(name)
for path, scene in MAP.items(): apply(path, scene)
print(len(MAP), 'decks wired')
# the Welcome slide of the pilot village deck no longer carries a background image
