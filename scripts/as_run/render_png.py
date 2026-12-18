#!/usr/bin/env python3
"""Render an SVG figure (wrapped in a bare page) to PNG with headless Chromium, and cut crops to look at.
Usage: python3 scripts/render_png.py figure/flow.svg [--scale 1] [--crops 3]"""
import sys, re
from pathlib import Path
from playwright.sync_api import sync_playwright
src = Path(sys.argv[1]).resolve()
scale = float(sys.argv[sys.argv.index('--scale') + 1]) if '--scale' in sys.argv else 2.0
svg = src.read_text(encoding='utf-8')
w, h = [int(float(x)) for x in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups()]
FACES = ('@font-face{font-family:"Newsreader";src:url("fonts/newsreader.woff2") format("woff2");font-weight:200 800}'
         '@font-face{font-family:"Inter";src:url("fonts/inter.woff2") format("woff2");font-weight:100 900}')
page_html = f'<!doctype html><meta charset="utf-8"><style>{FACES}html,body{{margin:0;background:#faf9f5}}svg{{display:block}}</style>{svg}'
wrap = src.with_suffix('.wrap.html'); wrap.write_text(page_html, encoding='utf-8')
out = src.with_suffix('.png')
with sync_playwright() as p:
    b = p.chromium.launch(args=['--disable-lcd-text'])   # grey antialiasing: no colour fringes on the type
    pg = b.new_page(viewport={'width': w, 'height': min(h, 2000)}, device_scale_factor=scale)
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.goto(wrap.as_uri())
    pg.evaluate("() => Promise.all(['650 36px Newsreader', '400 16px Inter', '700 16px Inter'].map(f => document.fonts.load(f))).then(() => document.fonts.ready)")
    pg.wait_for_timeout(300)
    pg.screenshot(path=str(out), full_page=True, timeout=120000)
    # machine check: overlapping text labels
    ov = pg.evaluate("""() => { const L=[...document.querySelectorAll('svg text')].map(e=>[e.textContent.slice(0,40),e.getBoundingClientRect()]); const o=[];
      for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const a=L[i][1],b=L[j][1];const w=Math.min(a.right,b.right)-Math.max(a.left,b.left),h=Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top);
      if(w>2&&h>3)o.push(L[i][0]+' || '+L[j][0]+' ('+Math.round(w)+'x'+Math.round(h)+')');} 
      const off=L.filter(x=>x[1].left<0||x[1].right>window.innerWidth).map(x=>x[0]); return {o,off}; }""")
    b.close()
print('png', out, w, 'x', h, 'scale', scale)
print('overlapping labels:', len(ov['o'])); [print('  ', x) for x in ov['o'][:30]]
print('labels off the canvas:', ov['off'][:20]); print('console errors:', errs[:5])
