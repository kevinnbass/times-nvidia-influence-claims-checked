#!/usr/bin/env python3
"""Build report/index.html from report/report.src.html, the three figures and the tables.

The prose is in report/report.src.html. Every number in it is a placeholder filled from a table at build time:
  {{E:edge-id}}        dollars of that row of tables/flow_edges.tsv, whole dollars      {{EC:edge-id}} with cents
  {{ES:id+id+...}}     sum of several rows, whole dollars
  {{M:name}}           a value computed from tables/member_money_both_sides.tsv (see member_values())
  {{C:name}}           a count computed from tables/claims_final.tsv (see claim_values())
  {{FIG:name}}         the inline SVG figure/name.svg
  {{CLAIMS_TABLE}}     the claim-by-claim table        {{SOURCES_TABLE}}  the table of the article's sources and their funders
The build stops on a placeholder it cannot fill, and on a quotation in claims_final.tsv that is not in the saved article text.
Usage: python3 -I scripts/build_report.py [--write]"""
import csv, html, re, sys, hashlib
from decimal import Decimal as D
from pathlib import Path

P = Path('<this study>')


def tsv(p):
    return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))


def tsv_c(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def usd(x, cents=False):
    x = D(x)
    return f'${x:,.2f}' if cents else f'${x.quantize(D(1)):,}'


def esc(s):
    return html.escape(str(s), quote=True)


def norm(s):
    return re.sub(r'\s+', ' ', s.replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"')).strip()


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
    """Values read from helper tables and the replay at build time: lobbyist counts by year, in-house split of lobbyists' gifts."""
    v = {}
    for r in tsv(P / 'helpers/h2_lobbying/lobbying_by_year.tsv'):
        if r['line'] == 'LOBBYISTS' and r['year'] in ('2024', '2025', '2026'):
            m = re.search(r'all distinct (\d+)', r['registrant_or_note'])
            v[f"{r['side']}_{r['year']}_lobbyists"] = m.group(1)
    rows = tsv('<congress project>/research/money-trace-20261126/special/house-china-huang-20261201/nvidia-side/lanes/hc-nv-all/tables/lobbyist_lines.tsv')
    for comp in ('nvidia', 'anthropic'):
        mine = [r for r in rows if r['company'] == comp and r['date'] >= '2025-01-01']
        inh = [r for r in mine if r['registrant'].upper().startswith(('NVIDIA', 'ANTHROPIC'))]
        tot = sum(D(r['dollars']) for r in mine)
        v[f'{comp}_inhouse_usd'] = usd(sum(D(r['dollars']) for r in inh))
        v[f'{comp}_outside_usd'] = usd(tot - sum(D(r['dollars']) for r in inh))
        v[f'{comp}_outside_pct'] = f"{(tot - sum(D(r['dollars']) for r in inh)) / tot * 100:.0f}"
    cats = {(r['employer'], r['category']): r for r in tsv(P / 'inputs/r329_freeze_1to7/out2/by_employer_category.tsv')}
    races = tsv_c(P / 'inputs/ledger_tables/capitol-ledger-signals-races.csv')
    tot = {}
    for r in races:
        k = (r['race'], r['candidate'], r['side'])
        tot[k] = tot.get(k, D(0)) + D(r['amount_usd'])
    top = max(tot, key=lambda k: tot[k])
    assert top == ('H-NY-12', 'BORES, ALEXANDER', 'for'), top          # the caption names him; stop if the table changes
    v['top_ad_usd'] = usd(tot[top])
    mrows = tsv(P / 'tables/member_money_both_sides.tsv')
    f3 = [r['name'] for r in sorted(mrows, key=lambda r: -D(r['pfa_ads_for']))[:3]]
    ag = sorted(r['name'] for r in mrows if D(r['pfa_ads_against']) > 0)
    assert f3 == ['Valerie P. Foushee', 'Celeste Maloy', 'the owner Hern'] and ag == ['Gabe Evans', 'Seth Moulton'], (f3, ag)
    # timing, concentration and head count, from the frozen lines of the count
    R329 = P / 'inputs/r329_freeze_1to7'
    tot_all, before_all, tot_mem, before_mem, by_person = {}, {}, {}, {}, {}
    with open(R329 / 'out2/lines.tsv', encoding='utf-8') as f:
        for x in csv.DictReader(f, delimiter='\t'):
            e = x['employer']
            if e not in ('nvidia', 'anthropic') or x['counted'] != '1':
                continue
            a = D(x['amount'])
            tot_all[e] = tot_all.get(e, D(0)) + a
            if x['date'] < '2026-10-29':
                before_all[e] = before_all.get(e, D(0)) + a
            if x['category'] == 'members':
                tot_mem[e] = tot_mem.get(e, D(0)) + a
                if x['date'] < '2026-10-29':
                    before_mem[e] = before_mem.get(e, D(0)) + a
                by_person.setdefault(e, {})
                by_person[e][x['person_key']] = by_person[e].get(x['person_key'], D(0)) + a
    heads = {'anthropic': (5300, '<nvidia project>/research/primary/ea-ln-r5relay1-24/text.txt', 'approximately 5,300 employees'),
             'nvidia': (42000, '<nvidia project>/research/primary/man-ms-sec-10k-fy2026/text.txt', 'approximately 42,000 employees')}
    for e in ('nvidia', 'anthropic'):
        v[f'{e}_before_pct_all'] = f'{before_all[e] / tot_all[e] * 100:.0f}'
        v[f'{e}_before_pct_members'] = f'{before_mem[e] / tot_mem[e] * 100:.0f}'
        top5 = sum(sorted(by_person[e].values(), reverse=True)[:5])
        v[f'{e}_top5_pct'] = f'{top5 / tot_mem[e] * 100:.0f}'
        n, path, phrase = heads[e]
        assert phrase in re.sub(r'\s+', ' ', open(path, encoding='utf-8').read()), f'head count phrase not in {path}'
        v[f'{e}_heads'] = f'{n:,}'
        v[f'{e}_per_head_members'] = usd(tot_mem[e] / n, cents=(tot_mem[e] / n < 100))
    v['per_head_ratio'] = f"{(tot_mem['anthropic'] / 5300) / (tot_mem['nvidia'] / 42000):.0f}"
    # the ledger's own employee series, same window (gifts dated 2025 on)
    led = [r for r in tsv_c(P / 'inputs/ledger_tables/capitol-ledger-contributions.csv') if r['source'].lower().startswith('employee')]
    assert led, 'no employee rows in the ledger contributions table'
    v['ledger_employees_2025on'] = usd(sum(D(r['amount_usd']) for r in led if r['date'] >= '2025-01-01'))
    v['frozen_at'] = (R329 / 'FROZEN_AT.txt').read_text().split()[0]
    for emp in ('nvidia', 'anthropic'):
        v[f'{emp}_names'] = f"{int(cats[(emp, 'ALL')]['names']):,}"
        v[f'{emp}_member_names'] = f"{int(cats[(emp, 'members')]['names']):,}"
    return v


def claim_values(claims):
    v = {'n': str(len(claims))}
    fact = [c for c in claims if c['counted'] == 'y']   # three or more of four blind readers (scripts/build_voice.py)
    sens = {r['basis']: r for r in tsv(P / 'tables/claims_count_sensitivity.tsv')}
    alone = [sens[f'reader {x} alone'] for x in 'abcd']
    assert int(sens['THE RULE: three or more of four']['statements']) == len(fact), 'claims_count_sensitivity.tsv is older than the claims table'
    v.update(reader_min=str(min(int(r['statements']) for r in alone)), reader_max=str(max(int(r['statements']) for r in alone)),
             pct_min=min((r['percent'] for r in alone), key=int), pct_max=max((r['percent'] for r in alone), key=int))
    v['fact_n'] = str(len(fact))
    for k in ('rec', 'named', 'unnamed', 'role', 'qual', 'wrong', 'nocheck'):
        v[f'key:{k}'] = str(sum(1 for c in claims if c['verdict_key'] == k))
        v[f'fact:{k}'] = str(sum(1 for c in fact if c['verdict_key'] == k))
    assert v['key:wrong'] == '0', 'a row is ruled contradicted: the summary sentence in report.src.html must say so'
    v['fact:rec+named'] = str(sum(1 for c in fact if c['verdict_key'] in ('rec', 'named')))
    v['key:rec+named'] = str(sum(1 for c in claims if c['verdict_key'] in ('rec', 'named')))
    for col in ('attribution', 'verdict'):
        for val in sorted({c[col] for c in claims}):
            v[f'{col}:{val}'] = str(sum(1 for c in claims if c[col] == val))
    return v


def main():
    E = {e['id']: e for e in tsv(P / 'tables/flow_edges.tsv')}
    M, mrows = member_values()
    X = extra_values()
    cf = P / 'tables/claims_final.tsv'
    claims = tsv(cf) if cf.exists() else []
    article = norm((P / 'sources/nyt_20261217_nvidia_influence.txt').read_text(encoding='utf-8'))
    bad = [c['id'] for c in claims if c.get('quote') and norm(c['quote']) not in article]
    if bad:
        sys.exit(f'build stopped: quotation not found in the saved article for claims {bad}')
    C = claim_values(claims) if claims else {}
    src = (P / 'report/report.src.html').read_text(encoding='utf-8')

    def claims_table():
        if not claims:
            return '<p>(claims table not built)</p>'
        o = ['<table class="claims"><thead><tr><th>No.</th><th>What the article says</th><th>How the article has it</th><th>What the record shows</th><th>Standing</th></tr></thead><tbody>']
        topic = None
        for c in claims:
            if c['topic'] != topic:
                topic = c['topic']
                o.append(f'<tr class="topic"><td colspan="5">{esc(topic)}</td></tr>')
            hedge = f'<div class="hedge">The article itself: “{esc(c["hedge"])}”</div>' if c.get('hedge') else ''
            deny = f'<div class="deny">Response in the article: {esc(c["response"])}</div>' if c.get('response') else ''
            o.append(f'<tr class="v-{esc(c["verdict_key"])}"><td>{esc(c["id"])}</td><td><div class="claim">{esc(c["claim"])}</div><div class="q">“{esc(c["quote"])}” <span class="ln">lines {esc(c["lines"])}</span></div></td>'
                     f'<td>{esc(c["attribution"])}<div class="det">{esc(c["attribution_detail"])}</div>{hedge}{deny}</td><td>{esc(c["record"])}' + (f'<div class="note">{esc(c["note"])}</div>' if c.get("note") else '') + '</td>'
                     f'<td><span class="tag t-{esc(c["verdict_key"])}">{esc(c["verdict"])}</span></td></tr>')
        o.append('</tbody></table>')
        return '\n'.join(o)

    def sources_table():
        f = P / 'tables/sources_final.tsv'
        if not f.exists():
            return '<p>(sources table not built)</p>'
        rows = tsv(f)
        o = ['<table class="sources"><thead><tr><th>Person or group</th><th>Its part in the article</th><th>What the article tells the reader of its stake</th><th>What the record shows</th></tr></thead><tbody>']
        for r in rows:
            o.append(f'<tr><td><b>{esc(r["who"])}</b></td><td>{esc(r["role"])}</td><td>{esc(r["article_discloses"])}</td><td>{esc(r["record"])}<div class="det">{esc(r["record_source"])}</div></td></tr>')
        o.append('</tbody></table>')
        return '\n'.join(o)

    def members_table():
        cols = [('name', 'Member', ''), ('party', 'Party', ''), ('state', 'State', ''), ('chamber', 'Chamber', ''),
                ('n_employees', 'Nvidia: employees', 'num'), ('n_lobbyists', 'Nvidia: its lobbyists', 'num'), ('n_direct', 'Nvidia’s side, total', 'num'),
                ('a_employees', 'Anthropic: employees', 'num'), ('a_pac', 'AnthroPAC', 'num'), ('a_lobbyists', 'Anthropic: its lobbyists', 'num'), ('a_direct', 'Anthropic’s side, total', 'num'),
                ('pfa_ads_for', 'Ads for, by the seven committees', 'num'), ('pfa_ads_against', 'Ads against', 'num')]
        o = ['<table class="members sortable"><thead><tr>' + ''.join(f'<th class="{c}" data-k="{k}">{esc(t)}</th>' for k, t, c in cols) + '</tr></thead><tbody>']
        for r in sorted(mrows, key=lambda r: (-r['a_direct'], r['name'])):
            o.append('<tr>' + ''.join(f'<td class="num" data-v="{r[k]}">{usd(r[k]) if r[k] else "—"}</td>' if c == 'num' else f'<td>{esc(r[k])}</td>' for k, t, c in cols) + '</tr>')
        o.append('</tbody></table>')
        return '\n'.join(o)

    def edges_table():
        names = {'NV_CORP': 'Nvidia, the company', 'NV_EMP': 'People who name Nvidia as employer', 'NV_LOB': 'Lobbyists named on Nvidia’s reports', 'NV_PAC': 'Nvidia’s PAC',
                 'AN_CORP': 'Anthropic, the company', 'AN_EMP': 'People who name Anthropic as employer', 'AN_LOB': 'Lobbyists named on Anthropic’s reports', 'AN_PAC': 'AnthroPAC',
                 'PFA': 'Public First Action', 'PFA_COMMITTEES': 'The seven committees Public First Action paid', 'OTHER_DONORS': 'Those committees’ other donors',
                 'MEMBERS': 'Sitting members of Congress', 'CANDS': 'Candidates not in Congress', 'PARTY': 'Party committees', 'OTHER': 'Other PACs and joint committees',
                 'OUTSIDE': 'Super PACs and hybrid PACs', 'PRES': 'The inaugural committee and the ballroom', 'STATE': 'State parties and candidates, governors’ groups, ballot measures', 'LOBBYING': 'Lobbying (not money to politicians)', 'ALL': 'All federal committees',
                 'NOTE': '(a note, not a flow)'}
        o = ['<table class="edges"><thead><tr><th>From</th><th>To</th><th class="num">Dollars</th><th>What it counts</th><th>Window</th><th>Standing</th></tr></thead><tbody>']
        for e in E.values():
            o.append(f'<tr><td>{esc(names[e["src"]])}</td><td>{esc("(part of the party figure)" if e["id"].startswith("NV-NOTE-rnc") else names[e["dst"]])}</td><td class="num">{usd(e["usd"], True)}</td><td>{esc(e["counts"])}<div class="det">{esc(e["source"])} · {esc(e["ref"])}</div></td>'
                     f'<td>{esc(e["window"])}<div class="det">{esc(e["through"])}</div></td><td>{ {"RECORD": "on a filing", "ANNOUNCED": "the company’s or the group’s own announcement", "REPORTED": "reported in the press; on no filing"}[e["kind"]]}</td></tr>')
        o.append('</tbody></table>')
        return '\n'.join(o)

    missing = []

    def fill(m):
        kind, _, key = m.group(1).partition(':')
        try:
            if kind == 'E':
                return usd(E[key]['usd'])
            if kind == 'EC':
                return usd(E[key]['usd'], True)
            if kind == 'ES':
                return usd(sum(D(E[k]['usd']) for k in key.split('+')))
            if kind == 'M':
                return esc(M[key])
            if kind == 'C':
                return esc(C[key])
            if kind == 'X':
                return esc(X[key])
            if kind == 'R':
                a, b = key.split('/')
                return f"{D(E[a]['usd']) / D(E[b]['usd']):.0f}"

            if kind == 'FIG':
                return (P / f'figure/{key}.svg').read_text(encoding='utf-8')
            if kind == 'CLAIMS_TABLE':
                return claims_table()
            if kind == 'SOURCES_TABLE':
                return sources_table()
            if kind == 'STATE_SENTENCE':
                return (P / 'report/state_sentence.txt').read_text(encoding='utf-8').strip()
            if kind == 'STATE_EMPLOYEES':
                return (P / 'report/state_employees.txt').read_text(encoding='utf-8').strip()
            if kind == 'MEMBERS_TABLE':
                return members_table()
            if kind == 'EDGES_TABLE':
                return edges_table()
        except KeyError:
            pass
        missing.append(m.group(1))
        return m.group(0)

    out = re.sub(r'\{\{([^{}]+)\}\}', fill, src)
    out = re.sub(r'\{\{([^{}]+)\}\}', fill, out)      # second pass: placeholders inside the tables' own cells
    if missing:
        sys.exit(f'build stopped: placeholders with no value: {sorted(set(missing))}')
    print('report bytes', len(out.encode()), '| claims', len(claims), '| sha256', hashlib.sha256(out.encode()).hexdigest()[:16])
    if '--write' in sys.argv:
        (P / 'report/index.html').write_text(out, encoding='utf-8')
        print('wrote', P / 'report/index.html')


if __name__ == '__main__':
    main()
