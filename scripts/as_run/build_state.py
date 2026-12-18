#!/usr/bin/env python3
"""Read California's Power Search result pages saved by helper H8 (2025-26 cycle, contributor NVIDIA and ANTHROPIC) and
write the state-level wording the report and the charts use, with the figures parsed from the pages (never typed).
Writes tables/state_ca_search.tsv, report/state_sentence.txt, report/state_employees.txt, report/state_note.txt."""
import csv, hashlib, html, re, sys
from decimal import Decimal as D
from pathlib import Path
P = Path('<this study>')
H8 = P / 'helpers/h8_states'
def usd(x): return f'${D(x).quantize(D(1)):,}'
rows = []
got = {}
for who in ('NVIDIA', 'ANTHROPIC'):
    f = H8 / f'pages/powersearch_post_{who}_2025cycle.html'
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', f.read_text(encoding='utf-8', errors='replace'))))
    m = re.search(r'Results Summary \$([\d,.]+) in ([\d,]+) contributions', t)
    emp = re.search(r'Employee Contributions \$([\d,.]+) to candidates \$([\d,.]+) to other committees', t)
    org = re.search(r'Organizational Contributions \$([\d,.]+) to candidates \$([\d,.]+) to other committees', t)
    assert m and emp, f'{who}: the page does not read as expected'
    n = lambda s: D(s.replace(',', ''))
    got[who] = dict(total=n(m.group(1)), lines=m.group(2), employees=n(emp.group(1)) + n(emp.group(2)), company=(n(org.group(1)) + n(org.group(2))) if org else D(0))
    rows.append(dict(contributor=who, cycle='2025-2026', total_usd=got[who]['total'], contributions=m.group(2), employee_usd=got[who]['employees'], organizational_usd=got[who]['company'],
                     organizational_section_on_page='yes' if org else 'no', page=str(f), sha256=hashlib.sha256(f.read_bytes()).hexdigest(), fetched_utc='2026-12-18T21:04:25Z (helper H8, pages/index.tsv)'))
assert got['NVIDIA']['company'] == 0 and got['ANTHROPIC']['company'] > 0, 'the control (Anthropic shows organizational money) no longer holds'
cov = list(csv.DictReader(open(H8 / 'state_coverage.tsv', encoding='utf-8'), delimiter='\t'))
searched = sum(1 for r in cov if r.get('searched', '').startswith('yes'))
# how many of the searched tables could show a company gift made since 2025 at all, and how many of those end before July 2026
KEY = 'can_show_company_gift(any date / since 2025)'
can = [r for r in cov if r[KEY] == 'yes / yes']
early = sum(1 for r in can if r['last_date'][:7] < '2026-07')
assert len(can) < searched and early * 2 > len(can), ('the wording "only N could ... and most of those end in the first half of 2026" no longer holds', len(can), early)
# what Anthropic's state figure leaves out: its payments into its own state PACs (Frontier Ledger table, column company_to_own_pac)
gifts = list(csv.DictReader(open(P / 'inputs/ledger_tables/capitol-ledger-state-gifts.csv', encoding='utf-8-sig')))
own_pac = sum((D(r['amount_usd']) for r in gifts if r['company_to_own_pac']), D(0))
state_total = next(D(r['usd']) for r in csv.DictReader(open(P / 'tables/flow_edges.tsv', encoding='utf-8'), delimiter='\t') if r['id'] == 'AN-CORP-state')
sent = (f'no gift by Nvidia the company was found in the state and local filings held in the lake ({searched} tables searched, among them copies of the same states’ tables and the '
        f'IRS’s Form 8872 for 527 groups; only {len(can)} could have shown a company gift made since 2025, and most of those end in the first half of 2026) or in California’s own '
        f'search of its 2025–26 filings, which shows {usd(got["ANTHROPIC"]["company"])} from Anthropic as an organization and none from Nvidia.')
empl = (f'by California’s own search of 2025–26 filings, people who name Nvidia as employer gave {usd(got["NVIDIA"]["employees"])} there and people who name Anthropic {usd(got["ANTHROPIC"]["employees"])}')
note = (f'* No gift by Nvidia the company was found in the {len(can)} state and local tables in the lake that could show a 2025–26 company gift (of {searched} searched) or in California’s '
        f'own search of 2025–26 filings, which shows {usd(got["ANTHROPIC"]["company"])} from Anthropic as an organization. Anthropic’s {usd(state_total)} leaves out {usd(own_pac)} it paid into its own state PACs.')
print(sent); print(empl); print(note)
if '--write' in sys.argv:
    with open(P / 'tables/state_ca_search.tsv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter='\t'); w.writeheader(); w.writerows(rows)
    (P / 'report/state_sentence.txt').write_text(sent + '\n', encoding='utf-8')
    (P / 'report/state_employees.txt').write_text(empl + '\n', encoding='utf-8')
    (P / 'report/state_note.txt').write_text(note + '\n', encoding='utf-8')
