#!/usr/bin/env python3
"""Build the claim-by-claim cards as two HTML sets (PNG and one frozen HTML per card: scripts/render_cards.py).

  figure/cards/set_main.html    card 1 the count, card 2 all claims by standing, then the main claims
                                (tables/card_key_claims.tsv), split over squarish cards by the page's own script
  figure/cards/set_all.html     every claim of tables/claims_final.tsv by topic, split the same way

The look is the owner's standing rule of 2026-12-18 (squarish, one colour scheme, the Frontier Ledger's analysis figures):
the measured look of the Frontier Ledger figures (LOOK.md of the desk that set it; not in this folder). Cards are 1500 CSS px wide, rendered at
scale 2 (3000 px), at most 1.25 times as tall as wide, no text under 35 CSS px (70 px at 3000).

Nothing on a card is typed here that a table holds: standings, caveats and counts come from tables/claims_final.tsv, the
short texts from tables/card_key_claims.tsv, card_lead.tsv and card_texts.tsv, numbers through placeholders ({{E:..}} a
flow edge, {{M:..}} a member figure, {{X:..}} a helper value, {{C:..}} a count of claims). The build stops when a card
row names no claim, a placeholder has no value, a lead row is not in the set it is shown under, or a quotation on a card is not
one of the rows of quotations.tsv (each checked at its source when this folder was made).
Usage (in this folder): python3 -I scripts/build_cards.py [--write]

RELEASE COPY. This is the project's scripts/build_claim_cards.py (kept as run in scripts/as_run/), changed only so that it
reads this folder alone: P is the folder that holds scripts/; the functions it took from build_report.py, build_claims.py
and build_figures.py (tsv, usd, member_values, norm, channel_rows) are copied below unchanged; the one value it read from
another project's table ({{X:nvidia_2025_lobbyists}}, Nvidia's distinct lobbyists on its 2025 Senate lobbying reports) is
read from numbers.json; and the quotation check reads quotations.tsv instead of the saved pages, which are not here."""
import csv, html, json, re, sys
from decimal import Decimal as D
from pathlib import Path
from types import SimpleNamespace

P = Path(__file__).resolve().parent.parent      # the release folder (the one that holds scripts/)


# ---- copied from the project's scripts/build_report.py (tsv, usd, member_values)
def tsv(p):
    return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))


def usd(x, cents=False):
    x = D(x)
    return f'${x:,.2f}' if cents else f'${x.quantize(D(1)):,}'


def member_values():
    rows = tsv(P / 'tables/member_money_both_sides.tsv')
    num = ('a_employees', 'a_pac', 'a_lobbyists', 'a_direct', 'n_employees', 'n_pac', 'n_lobbyists', 'n_direct', 'pfa_ads_for', 'pfa_ads_against',
           'a_employees_replay', 'n_employees_replay', 'ledger_employees', 'ledger_anthropac', 'ledger_lobbyists')
    for r in rows:
        for c in num:
            r[c] = D(r[c])
    v = {}
    for c in num:
        v[f'sum_{c}'] = usd(sum(r[c] for r in rows))
        v[f'n_{c}'] = str(sum(1 for r in rows if r[c] > 0))
    for party in ('R', 'D', 'I'):
        rr = [r for r in rows if r['party'] == party]
        v[f'count_{party}'] = str(len(rr))
        for c in ('a_employees', 'a_direct', 'n_employees', 'n_lobbyists', 'n_direct', 'a_lobbyists', 'a_pac'):
            v[f'{party}_{c}'] = usd(sum(r[c] for r in rr))
    for th in (10000, 50000, 100000):
        v[f'a_ge_{th}'] = str(sum(1 for r in rows if r['a_direct'] >= th))
        v[f'n_ge_{th}'] = str(sum(1 for r in rows if r['n_direct'] >= th))
    v['more_from_a'] = str(sum(1 for r in rows if r['a_direct'] > r['n_direct']))
    v['more_from_n'] = str(sum(1 for r in rows if r['n_direct'] > r['a_direct']))
    v['neither'] = str(sum(1 for r in rows if r['a_direct'] == 0 and r['n_direct'] == 0))
    top_n = max(rows, key=lambda r: r['n_direct'])
    top_a = max(rows, key=lambda r: r['a_direct'])
    v['top_n_name'], v['top_n_usd'] = top_n['name'], usd(top_n['n_direct'])
    v['top_a_name'], v['top_a_usd'] = top_a['name'], usd(top_a['a_direct'])
    for k in ('hawley', 'banks', 'mast'):
        r = next(r for r in rows if r['member_key'] == k)
        for c in ('a_employees', 'a_pac', 'a_lobbyists', 'a_direct', 'n_employees', 'n_lobbyists', 'n_direct'):
            v[f'{k}_{c}'] = usd(r[c])
    ratio = sum(r['a_direct'] for r in rows) / sum(r['n_direct'] for r in rows)
    v['direct_ratio'] = f'{ratio:.0f}'
    return v, rows


def extra_values():
    """In the project this read other projects' tables; here it reads the values they gave, kept in numbers.json."""
    return {k: v['value'] for k, v in json.loads((P / 'numbers.json').read_text(encoding='utf-8'))['values_from_other_tables'].items()}


# ---- copied from the project's scripts/build_claims.py (norm)
def norm(s):
    s = html.unescape(s)
    s = s.replace('\u00ad', '').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('\u00a0', ' ').replace('—', '-').replace('–', '-')
    return re.sub(r'\s+', ' ', s).strip()


# ---- copied from the project's scripts/build_figures.py (channel_rows: the same rows as figure/channels.svg)
E = {e['id']: e for e in tsv(P / 'tables/flow_edges.tsv')}


def val(i):
    return D(E[i]['usd']) if i in E else D(0)


def channel_rows():
    def s(*ids):
        return sum((val(i) for i in ids), D(0))
    pres_n = [i for i in E if E[i]['dst'] == 'PRES' and E[i]['side'] == 'NV']
    pres_a = [i for i in E if E[i]['dst'] == 'PRES' and E[i]['side'] == 'AN']
    grp_n = [i for i in E if E[i]['dst'] == 'CORP_GROUPS' and E[i]['side'] == 'NV']
    state_n = [i for i in E if E[i]['dst'] == 'STATE' and E[i]['side'] == 'NV']
    rows = [
        ('LOBBY', 'Registered lobbying', 'each company’s own reports, January 2025 to September 2026', s('NV-LOBBYING-2025', 'NV-LOBBYING-2026'), s('AN-LOBBYING-2025', 'AN-LOBBYING-2026'), ''),
        ('LOBGIFT', 'Gifts to members of Congress by lobbyists on its reports', 'their own money; nearly all are at outside firms with other clients; 2025 to June 2026', s('NV-LOB-members'), s('AN-LOB-members'), ''),
        ('PAC', 'The company PAC’s gifts to members of Congress', f'AnthroPAC registered in April 2026; Nvidia’s PAC in August 2026, with {usd(val("NV-NOTE-pac-cash"))} unspent', s('NV-PAC-members'), s('AN-PAC-members'), ''),
        ('EMPMEM', 'Employees’ gifts to members of Congress', 'people who name the company as their employer; their own money', s('NV-EMP-members'), s('AN-EMP-members'), ''),
        ('EMPALL', 'Employees’ gifts to everything federal', 'members, candidates, parties, PACs and super PACs', s('NV-EMP-ALL'), s('AN-EMP-ALL'), ''),
        ('STATE', 'The company’s own gifts in state politics', 'state parties and candidates, governors’ groups, ballot measures *', s(*state_n), s('AN-CORP-state'), ''),
        ('CORP', 'The company’s donations to a group that hides its donors', 'Public First Action; by Anthropic’s word, not for any candidate’s election', s(*grp_n), s('AN-CORP-PFA'), 'undisclosed'),
    ]
    if pres_n or pres_a:
        rec = lambda ids: [i for i in ids if E[i]['kind'] == 'RECORD']
        rpt = lambda ids: [i for i in ids if E[i]['kind'] != 'RECORD']
        rows.append(('INAUG', 'The company’s gift to the 2025 inaugural committee', 'the committee’s own filing', s(*rec(pres_n)), s(*rec(pres_a)), ''))
        if rpt(pres_n) or rpt(pres_a):
            rows.append(('BALLROOM', 'The company’s gift to the White House ballroom', 'reported by the Washington Post from a donor list; on no filing', s(*rpt(pres_n)), s(*rpt(pres_a)), 'reported'))
    return rows


br = SimpleNamespace(tsv=tsv, usd=usd, member_values=member_values, extra_values=extra_values)
bc = SimpleNamespace(norm=norm)
bf = SimpleNamespace(channel_rows=channel_rows)

# standing: label on the cards, label in a tight place, colour of its square. Three tones, all from the look's own scheme:
# ink = stands (public record, named source); muted grey = in part or event documented; clay = unnamed or no source.
STAND = {'rec': ('On the public record', 'On the public record', '#141413'),
         'named': ('A named source, on the record', 'A named source', '#141413'),
         'qual': ('Supported in part', 'Supported in part', '#77736a'),
         'role': ('Event documented; Nvidia’s part is not', 'Event documented, Nvidia’s part not', '#77736a'),
         'unnamed': ('Unnamed sources only', 'Unnamed sources only', '#c96442'),
         'nocheck': ('No source; cannot be checked', 'No source; cannot be checked', '#c96442'),
         'wrong': ('Contradicted by the record', 'Contradicted by the record', '#9a3e20')}
ORDER = ['rec', 'named', 'qual', 'role', 'unnamed', 'nocheck', 'wrong']
ATTR = {"the Times's own assertion with no source given": 'No source given.', 'named person on the record': 'A named person.',
        'unnamed people': 'Unnamed people.', 'document or data': 'A document or data.', "the company's own statement": 'The company’s statement.',
        'another outlet or group': 'Another outlet or group.'}
KICK = 'The Times on Nvidia · {n} claims checked'
KICK_MONEY = 'Nvidia and Anthropic · money on the record'
SLATE, CLAY = '#3b4a5e', '#c96442'      # Nvidia's side, Anthropic's side: the comparison slate and the accent of the look

CSS = '''
@font-face{font-family:"Newsreader";src:url("../fonts/newsreader.woff2") format("woff2");font-weight:200 800;font-style:normal}
@font-face{font-family:"Newsreader";src:url("../fonts/newsreader-i.woff2") format("woff2");font-weight:200 800;font-style:italic}
@font-face{font-family:"Inter";src:url("../fonts/inter.woff2") format("woff2");font-weight:100 900;font-style:normal}
:root{--paper:#faf9f5;--ink:#141413;--ink2:#4a4843;--muted:#77736a;--line:#e1dcd0;--panel:#eeebe2;--accent:#c96442;--accent-text:#9a3e20}
*{box-sizing:border-box} html,body{margin:0} body{background:#cfccc4;padding:40px 0}
#pool{display:none}
.card{width:1500px;margin:0 auto 40px;background:var(--paper);color:var(--ink);padding:54px 68px 46px;display:flex;flex-direction:column;
  font:400 36px/1.36 Inter,sans-serif;overflow:hidden}
.kick{display:flex;justify-content:space-between;align-items:baseline;font-weight:600;font-size:35px;line-height:1;letter-spacing:.13em;
  text-transform:uppercase;color:var(--muted);padding-bottom:24px;border-bottom:2px solid var(--line);white-space:nowrap}
.kick b{font-weight:700;color:var(--ink2);letter-spacing:.06em}
h1{font:650 66px/1.07 Newsreader,serif;letter-spacing:-.012em;margin:28px 0 0;text-wrap:balance}
.sub{font-size:37px;line-height:1.32;color:var(--ink2);margin:14px 0 0}
p{margin:0;text-wrap:pretty}
.foot{margin-top:auto;padding-top:20px;border-top:2px solid var(--line);font-size:35px;line-height:1.3;color:var(--muted);text-wrap:balance}
.foot b{color:var(--ink2);font-weight:700}
.sq{display:inline-block;width:.62em;height:.62em;border-radius:.08em;margin-right:.36em;vertical-align:.01em}
.lab{font-weight:700;color:var(--ink2)}
em{font-style:normal;color:var(--accent-text)}
/* rows of the split cards */
.grp{font-weight:700;font-size:35px;line-height:1.1;letter-spacing:.13em;text-transform:uppercase;color:var(--muted);margin:26px 0 0}
.row{padding:18px 0 20px;border-bottom:2px solid var(--line)}
.rows>.row:last-child{border-bottom:none;padding-bottom:22px}
.grp+.row{padding-top:13px}
.says{font:600 44px/1.15 Newsreader,serif}
.all .says{font:600 37px/1.26 Inter,sans-serif}
.meta{margin-top:9px;font-size:35px;line-height:1.3;color:var(--ink2)}
.st{font-weight:700;color:var(--ink);white-space:nowrap;margin-right:.5em}
.cav{margin-top:7px;font:italic 500 38px/1.24 Newsreader,serif;color:var(--ink2)}
.cav .lab{font:700 35px/1.3 Inter,sans-serif} .cav .rep{font:400 35px/1.3 Inter,sans-serif;color:var(--muted)}
.rec{margin-top:7px}
/* the count */
.hero{display:flex;gap:44px;align-items:center;margin-top:40px}
.num{border-left:10px solid var(--accent);padding:0 0 6px 36px;flex:0 0 auto;font:700 212px/.92 Newsreader,serif;letter-spacing:-.02em;white-space:nowrap}
.num small{font-size:84px;font-weight:600;letter-spacing:0;margin-left:.12em}
.say{flex:1 1 auto;font-size:44px;line-height:1.2;font-weight:700}
.strip{display:flex;gap:7px;margin-top:24px} .strip i{flex:1 1 0;max-width:34px;aspect-ratio:1;border-radius:4px} .strip i.gap{flex:0 0 8px;background:none}
.rule{margin-top:6px;font-size:35px;line-height:1.3;color:var(--muted)}
.count .lrow{font-size:37px;padding:10px 0} .count .lrow .q{font-size:39px}
.nb{white-space:nowrap}
.dot{color:var(--muted);margin:0 .28em 0 -.2em}
.key{margin-top:22px;font-size:36px;line-height:1.34} .key div{padding-left:1.02em;text-indent:-1.02em}
.key b{font-weight:700}
.sec{font-weight:700;font-size:35px;line-height:1.1;letter-spacing:.13em;text-transform:uppercase;color:var(--muted);margin-top:18px;padding-top:18px;border-top:2px solid var(--line)}
.lrow{display:flex;padding:11px 0 11px;border-bottom:2px solid var(--line)} .lrow.last{border-bottom:none;padding-bottom:0}
.lrow .sq{flex:0 0 auto;width:24px;height:24px;margin:13px 20px 0 0}
.lrow b{font-weight:600} .lrow .q{font:italic 500 38px/1.22 Newsreader,serif;color:var(--ink2)} .lrow .s{color:var(--muted)}
/* money, side by side */
.mleg{margin-top:18px;font-size:37px;line-height:1.2} .mleg b{font-weight:700;margin-right:1.1em;white-space:nowrap}
.mkey{margin-top:16px;font-size:35px;line-height:1.3;color:var(--ink2)}
.mhead,.mrow{display:grid;grid-template-columns:590px minmax(0,1fr) minmax(0,1fr);column-gap:34px;align-items:center}
.mhead{margin-top:20px;padding-bottom:10px;border-bottom:2px solid var(--line);font-weight:700;font-size:35px;line-height:1.1;letter-spacing:0;color:var(--ink);white-space:nowrap}
.mhead span:nth-child(2)::before,.mhead span:nth-child(3)::before{content:'';display:inline-block;width:.62em;height:.62em;border-radius:.08em;margin-right:.36em}
.mhead span:nth-child(2)::before{background:#3b4a5e} .mhead span:nth-child(3)::before{background:#c96442}
.mrow{padding:8px 0;border-bottom:2px solid var(--line)} .mrow.last{border-bottom:none}
.mrow .l{font-weight:600;font-size:35px;line-height:1.22} .mrow .l small{display:block;font-size:35px;font-weight:400;color:var(--muted)}
.mrow .v{font-weight:700;font-size:39px;line-height:1.15;font-variant-numeric:tabular-nums;white-space:nowrap} .mrow .v.none{font-weight:400;color:var(--muted)}
.mrow .v small{font-size:35px;font-weight:400;color:var(--ink2)}
.track{height:14px;margin-top:8px;background:var(--line);border-radius:2px} .track i{display:block;height:14px;border-radius:2px} .track i.hollow{background:var(--paper)!important;border:3px solid}
/* all claims by standing */
.units{margin-top:26px} .u{display:flex;align-items:center;padding:9px 0;border-bottom:2px solid var(--line);white-space:nowrap} .u:last-child{border-bottom:none}
.u .n{flex:0 0 1.35em;margin-right:.3em;text-align:right;font:700 50px/1 Newsreader,serif} .u .l{flex:0 0 700px;font-weight:600} .u .sqs{display:flex;gap:6px} .u .sqs i{width:28px;height:28px;border-radius:3px}
.para{margin-top:20px;font-size:38px;line-height:1.34} .para b{font-weight:700}
'''

JS = r'''
const MAXH = 1875;
function layout(cap, keep) {
  const host = document.getElementById('flow'); host.innerHTML = '';
  const tpl = document.getElementById('tpl').innerHTML;
  const cards = [], seen = new Set();
  let card = null, last = null;
  const open = () => { card = document.createElement('section'); card.className = 'card flow ' + document.body.dataset.set; card.innerHTML = tpl;
    host.appendChild(card); cards.push(card); last = null; };
  const put = (r) => { const box = card.querySelector('.rows'), g = r.dataset.group; let h = null;
    if (g !== last) { h = document.createElement('div'); h.className = 'grp'; h.textContent = g + (seen.has(g) ? ', continued' : ''); box.appendChild(h); }
    // a caveat the card already shows is not printed again under the next row: it is named instead
    const cv = r.querySelector('.cav');
    if (cv) { if (!cv.dataset.full) cv.dataset.full = cv.innerHTML;
      const same = [...box.querySelectorAll('.cav')].some(x => x.dataset.full === cv.dataset.full);
      cv.innerHTML = same ? '<span class="lab">Its own caveat.</span> <span class="rep">The same sentence as above.</span>' : cv.dataset.full; }
    box.appendChild(r); return h; };
  for (const src of document.querySelectorAll('#pool > .row')) {
    const r = src.cloneNode(true);
    if (!card) open();
    const h = put(r);
    if (card.scrollHeight > cap && card.querySelectorAll('.row').length > 1) { r.remove(); if (h) h.remove(); open(); put(r); }
    last = r.dataset.group; seen.add(last);
  }
  return cards;
}
// load every face first: a face used only inside the hidden pool (the italic) would otherwise arrive after the split
Promise.all(['italic 500 38px Newsreader', '650 66px Newsreader', '400 36px Inter', '700 36px Inter'].map(f => document.fonts.load(f)))
  .then(() => document.fonts.ready).then(() => {
  let flow = [];
  if (document.querySelector('#pool > .row')) {
    const k = layout(MAXH).length; let lo = 500, hi = MAXH;
    for (let i = 0; i < 10; i++) { const mid = Math.round((lo + hi) / 2); if (layout(mid).length <= k) hi = mid; else lo = mid; }
    flow = layout(hi);
  }
  const all = [...document.querySelectorAll('.card')];
  const pre = document.body.dataset.prefix;
  // only the cards of a split list are numbered ("2 / 6"): a card that stands alone carries no number
  flow.forEach((c, i) => { c.querySelector('.kick b').textContent = (i + 1) + ' / ' + flow.length; c.dataset.name = pre + String(i + 1).padStart(2, '0'); });
  all.forEach(c => { const h = c.scrollHeight; c.dataset.natural = h; c.style.height = h + 'px'; });
  window.__done = true;
});
'''


def esc(s):
    return html.escape(str(s), quote=False)


def typo(t):
    """Straight quotes to typographic ones; line references in brackets out; first letter up."""
    t = re.sub(r'\s*\((?:lines? )?\d{3,4}(?:-\d{3,4})?(?:, ?\d{3,4}(?:-\d{3,4})?)*\)', '', t)
    t = re.sub(r'"([^"]*)"', r'“\1”', t).replace("'", '’')
    return (t[:1].upper() + t[1:]).strip()


def tx(s):
    """Escaped card text in which a hyphenated word (Mar-a-Lago, cutting-edge) is never broken across lines."""
    return re.sub(r'(?<![\w&;/-])([A-Za-z0-9’]+(?:-[A-Za-z0-9’]+)+)', r'<span class="nb">\1</span>', esc(s))


def sq(k):
    return f'<i class="sq" style="background:{STAND[k][2]}"></i>'


def in_set(c):
    """The count's rule (scripts/build_voice.py): at least three of four blind readers read the statement as the article's own,
    with no source in the sentence, about an act of Nvidia, Huang or Nvidia's staff."""
    return c['counted'] == 'y'


def main():
    claims = {r['id']: r for r in br.tsv(P / 'tables/claims_final.tsv')}
    E = {e['id']: e for e in br.tsv(P / 'tables/flow_edges.tsv')}
    M, _ = br.member_values()
    X = br.extra_values()
    T = {r['key']: r['text'] for r in br.tsv(P / 'tables/card_texts.tsv')}
    allc = list(claims.values())
    inset = [c for c in allc if in_set(c)]
    C = {'n': len(allc), 'set': len(inset), 'rest': len(allc) - len(inset),
         'set_stand': sum(1 for c in inset if c['verdict_key'] in ('rec', 'named')),
         'set_rest': sum(1 for c in inset if c['verdict_key'] not in ('rec', 'named')),
         'set_part': sum(1 for c in inset if c['verdict_key'] in ('qual', 'role')), 'set_thin': sum(1 for c in inset if c['verdict_key'] in ('unnamed', 'nocheck')),
         'all_stand': sum(1 for c in allc if c['verdict_key'] in ('rec', 'named'))}
    for k in ORDER:
        C[f'all:{k}'] = sum(1 for c in allc if c['verdict_key'] == k)
        C[f'set:{k}'] = sum(1 for c in inset if c['verdict_key'] == k)
    assert C['all:wrong'] == 0, 'a row is ruled contradicted: the cards have no place for it yet'
    sens = {r['basis']: r for r in br.tsv(P / 'tables/claims_count_sensitivity.tsv')}
    rule = sens['THE RULE: three or more of four']
    if (int(rule['statements']), int(rule['stand_on_record_or_named_person'])) != (C['set'], C['set_stand']):
        sys.exit('tables/claims_count_sensitivity.tsv is older than the claims table: run build_voice.py --sensitivity')
    alone = [sens[f'reader {x} alone'] for x in 'abcd']
    S = {'reader_min': min(int(r['statements']) for r in alone), 'reader_max': max(int(r['statements']) for r in alone),
         'pct_min': min(int(r['percent']) for r in alone), 'pct_max': max(int(r['percent']) for r in alone)}
    missing, texts = [], []

    def fill(m):
        kind, _, key = m.group(1).partition(':')
        try:
            return {'E': lambda: br.usd(E[key]['usd']), 'M': lambda: M[key], 'X': lambda: X[key], 'C': lambda: str(C[key]), 'S': lambda: str(S[key])}[kind]()
        except KeyError:
            missing.append(m.group(1))
            return m.group(0)

    def sub(s):
        s = re.sub(r'\{\{([^{}]+)\}\}', fill, s)
        texts.append(s)
        return s

    def rich(s):
        """Card text to HTML: *words* become the accent, the rest is escaped."""
        return re.sub(r'\*([^*]+)\*', r'<em>\1</em>', re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', tx(sub(s))))

    foot = f'<div class="foot"><b>{rich(T["foot_principle"])}</b> {rich(T["foot_sources"])}</div>'
    foot_long = f'<div class="foot"><b>{rich(T["foot_principle"])}</b> {rich(T["foot_sources_long"])}</div>'
    kick = f'<div class="kick"><span>{esc(KICK.format(n=C["n"]))}</span><b></b></div>'

    def strip(cs):
        out = []
        for k in ORDER:
            n = sum(1 for c in cs if c['verdict_key'] == k)
            if n:
                out.append(''.join(f'<i style="background:{STAND[k][2]}"></i>' for _ in range(n)))
        return '<div class="strip">' + '<i class="gap"></i>'.join(out) + '</div>'

    # ---- card 1: the count
    lead = br.tsv(P / 'tables/card_lead.tsv')
    parts = {'stands': [], 'not': [], 'implied': []}
    for r in lead:
        c = claims.get(r['id'])
        if c is None:
            sys.exit(f"lead row names no claim: {r['id']}")
        stands = c['verdict_key'] in ('rec', 'named')
        if r['part'] == 'implied':
            if in_set(c) or c['readers_in'] != '0' or c['h3_link'] != 'implied by placement':
                sys.exit(f"lead row {r['id']} is shown as implied only, and the table does not say so")
        elif not in_set(c):
            sys.exit(f"lead row {r['id']} is not in the counted set ({c['readers_in']} of 4 readers)")
        elif c['readers_in'] != '4':
            sys.exit(f"lead row {r['id']} is counted by {c['readers_in']} of 4 readers: show only rows all four count")
        elif (r['part'] == 'stands') != stands:
            sys.exit(f"lead row {r['id']} is shown under '{r['part']}' but its standing is {c['verdict_key']}")
        if r['second_kind'] == 'caveat':
            if not c['hedge']:
                sys.exit(f"lead row {r['id']} asks for the article's caveat and the table has none")
            second = f'<span class="s">The article adds:</span> <span class="q">“{tx(sub(c["hedge"]))}”</span>'
        elif r['second_kind'] == 'words':
            lab, _, q = r['second'].partition('|')
            second = f'<span class="s">{tx(sub(lab))}</span> <span class="q">{tx(sub(q))}</span>'
        else:
            second = f'<span class="s">{tx(sub(r["second"]))}</span>'
        label = '' if r['part'] == 'implied' else f'<span class="s">{esc(STAND[c["verdict_key"]][1])}.</span> '
        parts[r['part']].append(f'<div class="lrow">{sq(c["verdict_key"])}<div><b>{tx(sub(r["says"]))}</b><br>{label}{second}</div></div>')
    for v in parts.values():
        if v:
            v[-1] = v[-1].replace('class="lrow"', 'class="lrow last"')
    key = ''.join(f'<div>{sq(k)}{rich(T[t])}</div>' for k, t in (('rec', 'lead_key_stand'), ('qual', 'lead_key_part'), ('nocheck', 'lead_key_thin')))
    card1 = (f'<section class="card count" data-name="claims_1_count">{kick}<h1>{rich(T["lead_h1"])}</h1><p class="sub">{rich(T["lead_sub"])}</p>'
             f'<div class="hero"><div class="num">{C["set_stand"]}<small>of {C["set"]}</small></div><div class="say">{rich(T["lead_say"])}{strip(inset)}</div></div>'
             f'<div class="key">{key}</div><p class="rule">{rich(T["lead_range"])}</p>'
             f'<div class="sec">{rich(T["lead_sec_stands"])}</div>{"".join(parts["stands"])}'
             f'<div class="sec">{rich(T["lead_sec_not"])}</div>{"".join(parts["not"])}'
             + f'{foot_long}</section>')

    # ---- card 2: all claims by standing
    units = ''.join(f'<div class="u"><span class="n">{C[f"all:{k}"]}</span><span class="l">{esc(STAND[k][0])}</span>'
                    f'<span class="sqs">{"".join(f"<i style=background:{STAND[k][2]}></i>" for _ in range(C[f"all:{k}"]))}</span></div>'
                    for k in ORDER if C[f'all:{k}'])
    card2 = (f'<section class="card" data-name="claims_2_standing">{kick}<h1>{rich(T["tally_h1"])}</h1><p class="sub">{rich(T["tally_sub"])}</p>'
             f'<div class="units">{units}</div>'
             + ''.join(f'<p class="para"><b>{rich(T[k + "_head"])}</b> {rich(T[k])}</p>' for k in ('tally_stands', 'tally_thin', 'tally_central'))
             + f'{foot_long}</section>')

    # ---- the main claims, as rows the page splits over cards
    rows = []
    for k in br.tsv(P / 'tables/card_key_claims.tsv'):
        c = claims.get(k['id'])
        if c is None:
            sys.exit(f"card row names no claim: {k['id']}")
        cav = f'<p class="cav"><span class="lab">Its own caveat.</span> “{tx(sub(c["hedge"]))}”</p>' if c['hedge'] else ''
        rows.append(f'<section class="row" data-group="{esc(k["group"])}" data-id="{c["id"]}"><p class="says">{tx(sub(k["says"]))}</p>'
                    f'<p class="meta"><span class="st">{sq(c["verdict_key"])}{esc(STAND[c["verdict_key"]][0])}</span><span class="dot">·</span>'
                    f'<span class="lab">In the article:</span> {tx(sub(k["source"]))}</p>{cav}'
                    f'<p class="rec"><span class="lab">The record.</span> {tx(sub(k["record"]))}</p></section>')
    tpl = lambda h1, sub_: f'{kick}<h1>{h1}</h1>' + (f'<p class="sub">{sub_}</p>' if sub_ else '') + f'<div class="rows"></div>{foot}'  # noqa: E731
    out = {}
    page = lambda title, name, prefix, fixed, pool, t, after='': (  # noqa: E731
        f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(title)}</title><style>{CSS}</style></head>'
        f'<body data-set="{name}" data-prefix="{prefix}">{fixed}<div id="flow"></div>{after}<div id="pool">{"".join(pool)}</div>'
        f'<template id="tpl">{t}</template><script>{JS}</script></body></html>')
    # ---- the money, side by side: the same rows as figure/channels.svg, and the members table
    num = lambda x: float(str(x).replace('$', '').replace(',', ''))  # noqa: E731
    mkick = f'<div class="kick"><span>{esc(KICK_MONEY)}</span><b></b></div>'
    mfoot = f'<div class="foot"><b>{rich(T["money_principle"])}</b> {rich(T["money_sources"])}</div>'
    mleg = f'<p class="mleg"><b><i class="sq" style="background:{SLATE}"></i>Nvidia’s side</b><b><i class="sq" style="background:{CLAY}"></i>Anthropic’s side</b></p>'
    mkey = f'<p class="mkey">{rich(T["money_key"])}</p>'
    mkey2 = f'<p class="mkey">{rich(T["money2_key"])}</p>'
    mfoot2 = f'<div class="foot"><b>{rich(T["money_principle"])}</b> {rich(T["money2_sources"])}</div>'
    mhead = '<div class="mhead"><span></span><span>Nvidia’s side</span><span>Anthropic’s side</span></div>'

    def cell(v, other, col, text, hollow=False):
        w = 0 if v <= 0 else max(1.5, 100 * v / max(v, other))
        bar = f'<i class="{"hollow" if hollow else ""}" style="width:{w:.1f}%;background:{col};border-color:{col}"></i>' if v > 0 else ''
        return f'<div><div class="v{"" if v > 0 else " none"}">{text}</div><div class="track">{bar}</div></div>'

    def mrows(items, one_scale=False):
        """Rows of two bars. By default each row is drawn to its own larger figure; with one_scale, the whole block to its largest."""
        top = max(max(vn, va) for _, vn, va, _, _, _ in items)
        out_ = [f'<div class="mrow"><div class="l">{lab}</div>{cell(vn, top if one_scale else va, SLATE, tn, h)}{cell(va, top if one_scale else vn, CLAY, ta, h)}</div>'
                for lab, vn, va, tn, ta, h in items]
        out_[-1] = out_[-1].replace('class="mrow"', 'class="mrow last"')
        return ''.join(out_)

    labels = {r['key']: r for r in br.tsv(P / 'tables/card_money_rows.tsv')}
    items = []
    for key, _, _, vn, va, flag in bf.channel_rows():
        if key not in labels:
            sys.exit(f'money card: no label for channel {key} in tables/card_money_rows.tsv')
        zero = 'none disclosed' if key == 'CORP' else ('none found' if key in ('STATE', 'INAUG', 'BALLROOM') else '$0')
        txt = lambda v: br.usd(v) if v > 0 else zero  # noqa: E731  (a reported or announced figure says so in its label and has an outlined bar)
        lab = rich(labels[key]['label']) + (f'<small>{rich(labels[key]["note"])}</small>' if labels[key]['note'] else '')
        items.append((lab, float(vn), float(va), txt(vn), txt(va), False))   # a figure on no filing says so in its label
    money1 = (f'<section class="card" data-name="money_1_channels">{mkick}<h1>{rich(T["money1_h1"])}</h1>{mkey}{mhead}{mrows(items)}{mfoot}</section>')
    mem = br.tsv(P / 'tables/member_money_both_sides.tsv')
    top_n = max(mem, key=lambda r: float(r['n_direct']))
    C['members'] = len(mem)
    C['top_n_name'], C['top_n_usd'] = top_n['name'], br.usd(top_n['n_direct'])
    who = {r['member_key']: r for r in mem}
    quoted = []
    for k in ('hawley', 'banks', 'mast'):
        r = who[k]
        quoted.append((f'{esc(r["name"])}<small>{esc(r["chamber"])}, {esc(r["party"])}-{esc(r["state"])}</small>', float(r['n_direct']), float(r['a_direct']), br.usd(r['n_direct']), br.usd(r['a_direct']), False))
    totals = [(rich(lab), num(M[kn]), num(M[ka]), M[kn], M[ka], False) for lab, kn, ka in (
        (T['money2_all'], 'sum_n_direct', 'sum_a_direct'), (T['money2_rep'], 'R_n_direct', 'R_a_direct'), (T['money2_dem'], 'D_n_direct', 'D_a_direct'),
        (T['money2_ind'], 'I_n_direct', 'I_a_direct'))]
    assert abs(sum(t[1] for t in totals[1:]) - totals[0][1]) < 3 and abs(sum(t[2] for t in totals[1:]) - totals[0][2]) < 3, 'the party rows do not add to all members'
    money2 = (f'<section class="card" data-name="money_2_members">{mkick}<h1>{rich(T["money2_h1"])}</h1>'
              f'<div class="hero" style="margin-top:56px"><div class="num">{M["a_ge_50000"]}</div><div class="say" style="font-size:39px;font-weight:400;line-height:1.28;color:var(--ink2)">{rich(T["money2_say"])}</div></div>'
              f'{mkey2}<div class="sec">{rich(T["money2_sec_quoted"])}</div>{mhead}{mrows(quoted, True)}'
              f'<div class="sec">{rich(T["money2_sec_all"])}</div>{mrows(totals, True)}{mfoot2}</section>')
    if M['n_ge_50000'] != '0':
        sys.exit('money card 2 says no member received $50,000 or more from Nvidia’s side, and the table now says otherwise')
    out['set_main'] = page('The Times on Nvidia, checked claim by claim', 'main', 'claims_main_', card1 + card2, rows,
                           tpl(rich(T['main_h1']), ''), money1 + money2)
    # ---- every claim, by topic
    rows = []
    for c in allc:
        cav = f'<p class="cav"><span class="lab">Its own caveat.</span> “{tx(sub(c["hedge"]))}”</p>' if c['hedge'] else ''
        det = typo(c['attribution_detail']) if c['attribution_detail'] else ''
        src = ATTR[c['attribution']] + (' ' + det + ('' if det.endswith(('.', '”')) else '.') if det else '')
        rows.append(f'<section class="row" data-group="{esc(c["topic"])}" data-id="{c["id"]}"><p class="says">{tx(sub(typo(c["claim"])))}</p>'
                    f'<p class="meta"><span class="st">{sq(c["verdict_key"])}{esc(STAND[c["verdict_key"]][0])}</span><span class="dot">·</span>'
                    f'<span class="lab">In the article:</span> {tx(sub(src))}</p>{cav}</section>')
    out['set_all'] = page('The Times on Nvidia: every claim checked', 'all', 'claims_all_', '', rows, tpl(rich(T['all_h1']), ''))

    if missing:
        sys.exit(f'build stopped: placeholders with no value: {sorted(set(missing))}')
    # ---- every quotation on a card is one of the quotations checked at their source (quotations.tsv)
    known = {bc.norm(r['quotation']).rstrip('.,') for r in br.tsv(P / 'quotations.tsv')}
    bad = sorted({q for t in texts for q in re.findall(r'“([^“”]+)”', t) if bc.norm(q).rstrip('.,') not in known})
    if bad:
        sys.exit('build stopped: quotations not in quotations.tsv: ' + ' | '.join(bad))
    print(f"{len(out)} sets; claims {C['n']}; counted set {C['set']}, of which {C['set_stand']} stand; "
          f"all by standing {[C['all:' + k] for k in ORDER[:6]]}; set by standing {[C['set:' + k] for k in ORDER[:6]]}")
    if '--write' in sys.argv:
        d = P / 'figure/cards'
        d.mkdir(parents=True, exist_ok=True)
        for k, v in out.items():
            (d / f'{k}.html').write_text(v, encoding='utf-8')
        print('wrote', ', '.join(f'figure/cards/{k}.html' for k in out))


if __name__ == '__main__':
    main()
