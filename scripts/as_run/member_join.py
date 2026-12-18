#!/usr/bin/env python3
"""Per sitting member (533, roster of 2026-11-26): both companies' money on record since 2025-01-01, same rules both sides.
  employees   R-329 two-builder count: lines naming the company as employer, category members, mapped to the member by
              rules_ruled/MEMBERS_SET.tsv (committees tied to ONE member; shared joint committees stay unallocated)
  PAC, named lobbyists   the symmetric replay hc-nv-all/tables/by_member_all.tsv
  cross-check columns    the replay's own employee figures (they allocate shared joint committees)
  ads         Frontier Ledger d00fd4739f08: ads naming the member by committees Public First Action paid
Writes tables/member_money_both_sides.tsv with --write. Reads only."""
import csv, sys, hashlib, collections
from pathlib import Path
from decimal import Decimal as D
P = Path('<this study>')
R329 = Path('<desk>/stories/r329_all_employers_whole_scope_20261218')
RC = P / 'inputs/r329_freeze_1to7'   # this project's pin of the agreed freeze (scripts/pin_r329.py)
if '--r329' in sys.argv: RC = Path(sys.argv[sys.argv.index('--r329') + 1])
REPLAY = Path('<congress project>/research/money-trace-20261126/special/house-china-huang-20261201/nvidia-side/lanes/hc-nv-all/tables/by_member_all.tsv')
LEDGER = P / 'inputs/ledger_tables'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
mset = {}
for r in csv.DictReader(open(RC / 'rules_ruled/MEMBERS_SET.tsv', encoding='utf-8'), delimiter='\t'):
    keys = [k for k in r['member_keys'].split(';') if k]
    mset[r['committee_id']] = keys
emp = collections.defaultdict(D); shared = collections.defaultdict(D); nomap = collections.defaultdict(D)
with open(RC / 'out2/lines.tsv', encoding='utf-8') as f:
    for x in csv.DictReader(f, delimiter='\t'):
        if x['employer'] in ('nvidia', 'anthropic') and x['counted'] == '1' and x['category'] == 'members':
            keys = mset.get(x['destination_id'])
            if keys and len(keys) == 1: emp[(x['employer'], keys[0])] += D(x['amount'])
            elif keys: shared[x['employer']] += D(x['amount'])
            else: nomap[x['employer']] += D(x['amount'])
rep = list(csv.DictReader(open(REPLAY, encoding='utf-8'), delimiter='\t'))
ma = {r['member_key']: r for r in csv.DictReader(open(LEDGER / 'capitol-ledger-money-and-actions.csv', encoding='utf-8-sig'))}
assert len(rep) == 533, len(rep)
known = {r['member_key'] for r in rep}
stray = {k for (_, k) in emp if k not in known}
out = []
for r in rep:
    k = r['member_key']; m = ma[k]
    row = dict(member_key=k, bioguide=r['bioguide'], name=r['name'], chamber=r['chamber'], state=r['state'], party=r['party'],
        a_employees=emp.get(('anthropic', k), D(0)), a_pac=D(r['anthropic_pac_since_2025_dollars']), a_lobbyists=D(r['anthropic_lobbyist_since_2025_dollars']),
        n_employees=emp.get(('nvidia', k), D(0)), n_pac=D(r['nvidia_pac_since_2025_dollars']), n_lobbyists=D(r['nvidia_lobbyist_since_2025_dollars']),
        a_employees_replay=D(r['anthropic_employee_since_2025_dollars']), n_employees_replay=D(r['nvidia_employee_since_2025_dollars']),
        pfa_ads_for=D(m['ads_for_member_usd'] or 0), pfa_ads_against=D(m['ads_against_member_usd'] or 0),
        ledger_employees=D(m['employees_gifts_usd'] or 0), ledger_anthropac=D(m['anthropac_usd'] or 0), ledger_lobbyists=D(m['lobbyists_gifts_usd'] or 0))
    row['a_direct'] = row['a_employees'] + row['a_pac'] + row['a_lobbyists']
    row['n_direct'] = row['n_employees'] + row['n_pac'] + row['n_lobbyists']
    out.append(row)
cols = ['member_key','bioguide','name','chamber','state','party','a_employees','a_pac','a_lobbyists','a_direct','n_employees','n_pac','n_lobbyists','n_direct',
        'pfa_ads_for','pfa_ads_against','a_employees_replay','n_employees_replay','ledger_employees','ledger_anthropac','ledger_lobbyists']
tot = lambda c, rows=out: sum((r[c] for r in rows), D(0))
summary = []
def say(*a):
    s = ' '.join(str(x) for x in a); print(s); summary.append(s)
say('R-329 lines sha256', sha(RC / 'out2/lines.tsv')[:16], 'frozen', (RC / 'FROZEN_AT.txt').read_text().split()[0], '| replay sha256', sha(REPLAY)[:16])
say('employee money in category members not in a single member row: shared joint committees', {k: str(v) for k, v in shared.items()}, '| committee not in MEMBERS_SET', {k: str(v) for k, v in nomap.items()}, '| member keys outside the roster:', sorted(stray))
for c in ['a_employees','a_pac','a_lobbyists','a_direct','n_employees','n_pac','n_lobbyists','n_direct','a_employees_replay','n_employees_replay','pfa_ads_for','pfa_ads_against','ledger_employees','ledger_anthropac','ledger_lobbyists']:
    say(f'{c:20s} {tot(c):>16,.2f}  members>0 {sum(1 for r in out if r[c] > 0)}')
for party in ('R', 'D', 'I'):
    rows = [r for r in out if r['party'] == party]
    say('party', party, len(rows), ' '.join(f"{c}={tot(c, rows):,.2f}" for c in ['a_employees','a_pac','a_lobbyists','a_direct','n_employees','n_lobbyists','n_direct']))
for ch in ('Senate', 'House'):
    rows = [r for r in out if r['chamber'] == ch]
    say('chamber', ch, len(rows), ' '.join(f"{c}={tot(c, rows):,.2f}" for c in ['a_direct', 'n_direct']))
say('members with more from Nvidia side:', sum(r['n_direct'] > r['a_direct'] for r in out), '| more from Anthropic side:', sum(r['a_direct'] > r['n_direct'] for r in out), '| equal and nonzero:', sum(r['a_direct'] == r['n_direct'] and r['a_direct'] > 0 for r in out), '| neither:', sum(r['a_direct'] == 0 and r['n_direct'] == 0 for r in out))
for th in (10000, 50000, 100000):
    say(f'members with >= ${th:,} from Anthropic side:', sum(r['a_direct'] >= th for r in out), '| from Nvidia side:', sum(r['n_direct'] >= th for r in out))
say('largest Nvidia-side member total:', max(out, key=lambda r: r['n_direct'])['name'], max(r['n_direct'] for r in out), '| largest Anthropic-side:', max(out, key=lambda r: r['a_direct'])['name'], max(r['a_direct'] for r in out))
for k in ('hawley', 'banks', 'mast'):
    r = next(r for r in out if r['member_key'] == k)
    say('quoted in the article:', r['name'], '| Anthropic side employees', r['a_employees'], 'PAC', r['a_pac'], 'lobbyists', r['a_lobbyists'], 'total', r['a_direct'], '| Nvidia side employees', r['n_employees'], 'lobbyists', r['n_lobbyists'], 'total', r['n_direct'], '| replay employees A', r['a_employees_replay'], 'N', r['n_employees_replay'])
if '--write' in sys.argv:
    with open(P / 'tables/member_money_both_sides.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, delimiter='\t'); w.writeheader()
        for r in sorted(out, key=lambda r: (-r['a_direct'], r['member_key'])): w.writerow({c: r[c] for c in cols})
    (P / 'tables/member_money_summary.txt').write_text('\n'.join(summary) + '\n', encoding='utf-8')
