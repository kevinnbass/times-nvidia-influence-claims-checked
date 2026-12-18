#!/usr/bin/env python3
"""Render the card sets (figure/cards/set_*.html) with headless Chromium: one PNG and one frozen HTML per card.

Each set page splits its rows over cards itself (its own script, after the fonts load). This script waits for that,
then for every card: checks the shape (at most 1.25 times as tall as wide), that nothing overflows its box, and that no
text is under 35 CSS px (70 px at 3000 wide); writes NAME.png at scale 2 (3000 px wide), NAME.html (the card as laid
out, no script) and reduced views at 1200, 430 and 390 px wide in looks/cards_views/. Exit 1 when a check fails.
Usage: python3 scripts/render_cards.py (needs playwright with Chromium, and Pillow) [set_main set_all] [--scale 2]"""
import json, re, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
P = Path(__file__).resolve().parent.parent   # release copy: the folder that holds scripts/
d = P / 'figure/cards'
views = P / 'looks/cards_views'
scale = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 2.0
names = [a for a in sys.argv[1:] if not a.startswith('--') and not re.fullmatch(r'[\d.]+', a)] or ['set_main', 'set_all']
MAXR, MINPX = 1.25, 35
CHECK = """() => [...document.querySelectorAll('.card')].map(c => { const r = c.getBoundingClientRect();
  const small = [], over = [];
  for (const e of c.querySelectorAll('*')) {
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (own && parseFloat(getComputedStyle(e).fontSize) < %d - 0.01) small.push(e.textContent.trim().slice(0, 40) + ' @' + getComputedStyle(e).fontSize);
    const b = e.getBoundingClientRect();
    if (b.width && (b.right > r.right - 60 || b.left < r.left + 60) && !e.matches('.card')) over.push(e.className + ':' + e.textContent.trim().slice(0, 30));
  }
  const foot = c.querySelector('.foot').getBoundingClientRect();
  return {name: c.dataset.name, w: r.width, h: r.height, natural: +c.dataset.natural, rows: [...c.querySelectorAll('.row')].map(x => x.dataset.id),
          small, over, clipped: foot.bottom > r.bottom - 40, text: c.innerText}; })""" % MINPX
fail, report = [], []
views.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch()
    for n in names:
        f = d / f'{n}.html'
        pg = b.new_page(viewport={'width': 1600, 'height': 1200}, device_scale_factor=scale)
        errs = []
        pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
        pg.on('requestfailed', lambda r: errs.append('failed ' + r.url))
        pg.goto(f.as_uri())
        pg.wait_for_function('window.__done === true', timeout=60000)
        fonts = pg.evaluate("() => [...document.fonts].filter(x => x.status === 'loaded').map(x => x.family + ' ' + x.style)")
        if len(fonts) < 2 or errs:
            fail.append(f'{n}: fonts loaded {fonts}; errors {errs[:3]}')
        css = pg.evaluate("() => document.querySelector('style').textContent")
        cards = pg.evaluate(CHECK)
        els = pg.query_selector_all('.card')
        for c, el in zip(cards, els):
            ratio = c['h'] / c['w']
            png = d / f"{c['name']}.png"
            el.screenshot(path=str(png), timeout=120000)
            (d / f"{c['name']}.html").write_text(
                f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{c["name"]}</title><style>{css}</style></head>'
                f'<body>{el.evaluate("e => e.outerHTML")}</body></html>', encoding='utf-8')
            (d / f"{c['name']}.txt").write_text(c['text'] + '\n', encoding='utf-8')
            im = Image.open(png)
            for w in (1200, 430, 390):
                im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(views / f"{c['name']}_{w}.png")
            bad = []
            if ratio > MAXR + 1e-6:
                bad.append(f'too tall {ratio:.3f}')
            if c['small']:
                bad.append(f'small text {c["small"][:3]}')
            if c['over']:
                bad.append(f'outside the margins {c["over"][:3]}')
            if c['clipped'] or c['natural'] > c['h'] + 1:
                bad.append(f'content clipped (natural {c["natural"]}, box {c["h"]:.0f})')
            line = f"{c['name']}: {im.width} x {im.height} px, ratio {ratio:.3f}, natural height {c['natural']} css px, rows {len(c['rows'])} {' '.join(c['rows'])}"
            print(line + ('  FAIL ' + '; '.join(bad) if bad else ''))
            report.append({'name': c['name'], 'width': im.width, 'height': im.height, 'ratio': round(ratio, 4), 'rows': c['rows'], 'problems': bad})
            if bad:
                fail.append(f"{c['name']}: " + '; '.join(bad))
        pg.close()
    b.close()
(d / 'RENDER.json').write_text(json.dumps(report, indent=1) + '\n', encoding='utf-8')
print(f'{len(report)} cards; problems: {len(fail)}')
for x in fail:
    print('  ', x)
sys.exit(1 if fail else 0)
