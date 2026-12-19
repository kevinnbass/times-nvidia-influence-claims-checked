#!/usr/bin/env python3
"""Build tables/flow_edges.tsv: every dollar flow the chart draws, read from its source table at build time (never typed).

Sources (all read only):
  R329   the two-builder count of all federal gifts on lines naming one of 21 employers (x_payouts R-329), category table
  REPLAY the symmetric replay of gifts to the 533 sitting members (hc-nv-all), for named lobbyists and the company PACs
  LEDGER the Frontier Ledger release d00fd4739f08 tables (Public First Action chain, committees, ads)
  LDA    <nvidia project>/research/lobbying_filings.csv (both companies' own LD-2 expenses)
  EXTRA  tables/edges_extra.tsv: rows this session added after reading each at its source (company money to the
         President's projects and the like). Same columns as the output.
Usage: python3 -I scripts/build_edges.py [--write] [--r329 DIR]
"""
import csv, hashlib, sys
from decimal import Decimal as D
from pathlib import Path

P = Path('<this study>')
R329_DEFAULT = P / 'inputs/r329_freeze_1to7'   # this project's pin of the agreed freeze (scripts/pin_r329.py)
REPLAY = Path('<congress project>/research/money-trace-20261126/special/house-china-huang-20261201/nvidia-side/lanes/hc-nv-all/tables')
LEDGER = P / 'inputs/ledger_tables'
LDA = Path('<nvidia project>/research/lobbying_filings.csv')
COLS = ['id', 'side', 'src', 'dst', 'usd', 'label', 'counts', 'window', 'through', 'kind', 'source', 'ref']


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def tsv(p, **kw):
    return list(csv.DictReader(open(p, encoding=kw.get('enc', 'utf-8')), delimiter=kw.get('d', '\t')))


def main():
    r329 = R329_DEFAULT
    if '--r329' in sys.argv:
        r329 = Path(sys.argv[sys.argv.index('--r329') + 1])
    cat_file = r329 / 'out2/by_employer_category.tsv'
    frozen_at = (r329 / 'FROZEN_AT.txt').read_text().split()[0]
    want = [l.split()[0] for l in (r329 / 'FROZEN.sha256').read_text().splitlines() if l.strip().endswith('by_employer_category.tsv')]
    assert want and sha(cat_file) == want[0], 'the category table does not match the freeze checksum file'
    cats = {(r['employer'], r['category']): r for r in tsv(cat_file)}
    edges = []

    def add(id, side, src, dst, usd, label, counts, window, through, kind, source, ref):
        edges.append(dict(id=id, side=side, src=src, dst=dst, usd=f'{D(usd):.2f}', label=label, counts=counts, window=window,
                          through=through, kind=kind, source=str(source), ref=ref))

    # 1. People who name the company as employer, by where the gift went (R-329)
    dest = {'members': 'MEMBERS', 'candidates': 'CANDS', 'party': 'PARTY', 'super_hybrid': 'OUTSIDE', 'company_pac': '{S}_PAC'}
    names = {'members': "members' committees", 'candidates': 'candidates not in Congress', 'party': 'party committees',
             'super_hybrid': 'super PACs and hybrid PACs', 'company_pac': 'the company PAC'}
    for emp, S in (('nvidia', 'NV'), ('anthropic', 'AN')):
        for c, d in dest.items():
            r = cats[(emp, c)]
            add(f'{S}-EMP-{c}', S, f'{S}_EMP', d.replace('{S}', S), r['dollars'], names[c],
                f"gifts on FEC lines naming the company as the giver's employer, dated 2025-01-01 on, refunds out; {r['lines']} lines, {r['names']} names",
                'since 2025-01-01', f'count frozen {frozen_at}', 'RECORD', cat_file, f'employer={emp} category={c}')
        other = sum(D(cats[(emp, c)]['dollars']) for c in ('joint_other', 'other_pacs', 'conduit_self', 'not_mapped', 'not_in_master'))
        add(f'{S}-EMP-other', S, f'{S}_EMP', 'OTHER', other, 'other PACs and joint committees',
            'joint fundraising committees not tied to one member, other PACs, the conduit itself, destinations not mapped',
            'since 2025-01-01', f'count frozen {frozen_at}', 'RECORD', cat_file, f'employer={emp} categories joint_other+other_pacs+conduit_self+not_mapped+not_in_master')
        r = cats[(emp, 'ALL')]
        add(f'{S}-EMP-ALL', S, f'{S}_EMP', 'ALL', r['dollars'], 'all federal giving',
            f"{r['lines']} lines, {r['names']} names; refunds taken out {r['refund_dollars']}", 'since 2025-01-01',
            f'count frozen {frozen_at}', 'RECORD', cat_file, f'employer={emp} category=ALL')

    # 1b. Split the super PAC gifts: to the seven committees Public First Action paid, and to all others (R-329 lines)
    pfa_ids = {r['committee_id'] for r in tsv(LEDGER / 'capitol-ledger-signals-chain.csv', d=',', enc='utf-8-sig') if r['committee_id']}
    assert len(pfa_ids) == 7, pfa_ids
    split = {('nvidia', True): D(0), ('nvidia', False): D(0), ('anthropic', True): D(0), ('anthropic', False): D(0)}
    # seven committees the frozen count classes as super or hybrid PACs were candidates' own committees when these gifts were made (tables/committee_kind_corrections.tsv)
    then_cand = {r['committee_id']: r for r in tsv(P / 'tables/committee_kind_corrections.tsv')}
    moved = {'nvidia': D(0), 'anthropic': D(0)}
    rnc = {}
    with open(r329 / 'out2/lines.tsv', encoding='utf-8') as f:
        for x in csv.DictReader(f, delimiter='\t'):
            if x['employer'] in ('nvidia', 'anthropic') and x['counted'] == '1':
                if x['category'] == 'super_hybrid' and x['destination_id'] in then_cand and x['date'] < then_cand[x['destination_id']]['candidate_committee_until']:
                    moved[x['employer']] += D(x['amount'])
                elif x['category'] == 'super_hybrid':
                    split[(x['employer'], x['destination_id'] in pfa_ids)] += D(x['amount'])
                if x['employer'] == 'nvidia' and x['category'] == 'party' and x['destination_name'] == 'REPUBLICAN NATIONAL COMMITTEE' and x['date'] == '2026-06-24' and D(x['amount']) >= 40000:
                    rnc.setdefault(x['name_as_filed'], D(0)); rnc[x['name_as_filed']] += D(x['amount'])
    for emp, S in (('nvidia', 'NV'), ('anthropic', 'AN')):
        assert split[(emp, True)] + split[(emp, False)] + moved[emp] == D(cats[(emp, 'super_hybrid')]['dollars']), (emp, split, moved)
        for e in edges:
            if e['id'] == f'{S}-EMP-candidates' and moved[emp]:
                e['usd'] = f"{D(e['usd']) + moved[emp]:.2f}"
                e['counts'] += f"; with {moved[emp]:.2f} to committees that were candidates’ own committees when the gifts were made and are PACs now (tables/committee_kind_corrections.tsv)"
        edges[:] = [e for e in edges if e['id'] != f'{S}-EMP-super_hybrid']
        add(f'{S}-EMP-super_other', S, f'{S}_EMP', 'OUTSIDE', split[(emp, False)], 'other super PACs and hybrid PACs',
            "gifts on lines naming the company as employer to super PACs and hybrid PACs other than the seven committees Public First Action paid",
            'since 2025-01-01', f'count frozen {frozen_at}', 'RECORD', r329 / 'out2/lines.tsv', f'employer={emp} category=super_hybrid counted=1 destination not in the seven committee ids')
        add(f'{S}-EMP-super_pfa7', S, f'{S}_EMP', 'PFA_COMMITTEES', split[(emp, True)], 'the seven committees Public First Action paid',
            "gifts on lines naming the company as employer to the seven committees that also report money from Public First Action",
            'since 2025-01-01', f'count frozen {frozen_at}', 'RECORD', r329 / 'out2/lines.tsv', f'employer={emp} category=super_hybrid counted=1 destination in ' + ' '.join(sorted(pfa_ids)))
    add('NV-NOTE-rnc-20260624', 'NV', 'NV_EMP', 'NOTE', sum(rnc.values()), 'of the party money: two vice presidents to the Republican National Committee on 2026-06-24',
        '; '.join(f'{k} {v:.2f}' for k, v in sorted(rnc.items())) + ' (file 2000590; part of NV-EMP-party, not added to it)', '2026-06-24', f'count frozen {frozen_at}', 'RECORD',
        r329 / 'out2/lines.tsv', 'employer=nvidia category=party destination REPUBLICAN NATIONAL COMMITTEE date 2026-06-24 amount>=40000')

    # 2. Company PACs and named lobbyists to sitting members (symmetric replay)
    win = {(r['company'], r['channel'], r['window']): r for r in tsv(REPLAY / 'windows_all.tsv')}
    for comp, S in (('nvidia', 'NV'), ('anthropic', 'AN')):
        r = win[(comp, 'company PAC', 'since_2025')]
        add(f'{S}-PAC-members', S, f'{S}_PAC', 'MEMBERS', r['dollars'], 'company PAC to members',
            f"the PAC's own reports, to serving members, net of reversals; {r['gifts']} gifts to {r['members']} members",
            'since 2025-01-01', f"on file through {r['on_file_through']}", 'RECORD', REPLAY / 'windows_all.tsv', f'company={comp} channel=company PAC window=since_2025')
        r = win[(comp, 'lobbyists', 'since_2025')]
        add(f'{S}-LOB-members', S, f'{S}_LOB', 'MEMBERS', r['dollars'], 'named lobbyists to members',
            f"LD-203 gifts by lobbyists named for the company on the gift's date; {r['gifts']} gifts to {r['members']} members by {r['givers_or_lobbyists']} lobbyists",
            f"{r['first_date']} to {r['last_date']}", f"LD-203 reports through {r['on_file_through']}", 'RECORD', REPLAY / 'windows_all.tsv', f'company={comp} channel=lobbyists window=since_2025')
    out = {(r['company'], r['channel'], r['window']): r for r in tsv(REPLAY / 'outside_same_basis.tsv')}
    for comp, S in (('nvidia', 'NV'), ('anthropic', 'AN')):
        r = out[(comp, 'company PAC', 'since_2025')]
        # who received them: the replay's own lines (pac_other_frozen.tsv). The four national party committees by committee id;
        # the rest are caucus and group PACs and one joint fundraiser. None is a candidate's committee (helper H12, point 6).
        national = {'C00075820': 'NRCC', 'C00042366': 'DSCC', 'C00027466': 'NRSC', 'C00000935': 'DCCC'}
        lines = [x for x in tsv(REPLAY / 'pac_other_frozen.tsv') if x['company'] == comp and x['channel'] == 'company PAC']
        party = sum((D(x['dollars']) for x in lines if x['committee_id'] in national), D(0))
        rest = sum((D(x['dollars']) for x in lines if x['committee_id'] not in national), D(0))
        assert party + rest == D(r['dollars']) and len(lines) == int(r['lines']), (comp, party, rest, r['dollars'])
        add(f'{S}-PAC-party', S, f'{S}_PAC', 'PARTY', f'{party:.2f}', 'company PAC to the national party committees',
            f"the PAC's payments to NRCC, NRSC, DSCC and DCCC; {sum(1 for x in lines if x['committee_id'] in national)} lines", 'since 2025-01-01',
            'as the replay of 2026-12-04', 'RECORD', REPLAY / 'pac_other_frozen.tsv', f'company={comp} channel=company PAC, committee_id of a national party committee')
        add(f'{S}-PAC-others', S, f'{S}_PAC', 'OTHER', f'{rest:.2f}', 'company PAC to other PACs',
            f"the PAC's payments to caucus and group PACs and one joint fundraiser; {sum(1 for x in lines if x['committee_id'] not in national)} lines; none to a candidate's committee",
            'since 2025-01-01', 'as the replay of 2026-12-04', 'RECORD', REPLAY / 'pac_other_frozen.tsv', f'company={comp} channel=company PAC, every other line')

    # 3. Anthropic's company money through Public First Action (ledger)
    chain = tsv(LEDGER / 'capitol-ledger-signals-chain.csv', d=',', enc='utf-8-sig')
    a2p = [r for r in chain if r['step'] == 'Anthropic to Public First Action']
    add('AN-CORP-PFA', 'AN', 'AN_CORP', 'PFA', sum(D(r['amount_usd']) for r in a2p), 'Anthropic to Public First Action',
        'two company announcements of $20 million each: ' + ' and '.join(r['date'] for r in a2p) + '. Anthropic says the donations cannot be used to influence the election of any candidate. Public First Action is a 501(c)(4) and files no list of its donors', ' and '.join(r['date'] for r in a2p), 'company announcements', 'ANNOUNCED',
        LEDGER / 'capitol-ledger-signals-chain.csv', 'step=Anthropic to Public First Action (2 rows): ' + ' ; '.join(r['source'] for r in a2p))
    p2c = [r for r in chain if r['step'].startswith('Public First Action to ')]
    add('PFA-COMMITTEES', 'PFA', 'PFA', 'PFA_COMMITTEES', sum(D(r['amount_usd']) for r in p2c), 'Public First Action to seven committees',
        f"receipts the {len(p2c)} committees report from Public First Action; {sum(int(r['lines']) for r in p2c)} lines", 'to the committees\' latest reports', '2026-11-23 to 2026-11-30', 'RECORD',
        LEDGER / 'capitol-ledger-signals-chain.csv', 'steps Public First Action to <committee> (7 rows)')
    com = tsv(LEDGER / 'capitol-ledger-signals-committees.csv', d=',', enc='utf-8-sig')
    ads = sum(D(r['ads_for_usd']) + D(r['ads_against_usd']) for r in com)
    add('COMMITTEES-ADS', 'PFA', 'PFA_COMMITTEES', 'OUTSIDE', ads, 'ads for and against candidates by those committees',
        f"independent expenditures the seven committees report, for {sum(D(r['ads_for_usd']) for r in com):.2f} and against {sum(D(r['ads_against_usd']) for r in com):.2f}; the committees have other donors",
        'to the committees\' latest reports', '2026-11-23 to 2026-11-30', 'RECORD', LEDGER / 'capitol-ledger-signals-committees.csv', 'sum of ads_for_usd and ads_against_usd, 7 rows')
    raised = sum(D(r['raised_usd']) for r in com)
    emp7 = split[('anthropic', True)] + split[('nvidia', True)]
    # money that moved between two of the seven is in their receipts twice (checker H15, at the filings): tables/edges_from_checks.tsv
    internal = sum((D(r['usd']) for r in tsv(P / 'tables/edges_from_checks.tsv') if r['id'] == 'COMMITTEES-INTERNAL'), D(0))
    add('COMMITTEES-OTHER-DONORS', 'PFA', 'OTHER_DONORS', 'PFA_COMMITTEES', raised - sum(D(r['amount_usd']) for r in p2c) - emp7 - internal, 'the committees\' other donors',
        f"raised by the seven committees ({raised:.2f}) less what they report from Public First Action, less the gifts on lines naming Anthropic or Nvidia as employer ({emp7:.2f}) and less {internal:.2f} that one of the seven passed to two of the others",
        'the committees\' receipt periods', '2026-11-23 to 2026-11-30', 'RECORD',
        LEDGER / 'capitol-ledger-signals-committees.csv', 'sum of raised_usd less sum of from_public_first_action_usd less the employer-line gifts of edge AN-EMP-super_pfa7')

    # 3b. Anthropic the company at state level (ledger table of state gifts; payments to its own state PACs left out)
    st = [r for r in tsv(LEDGER / 'capitol-ledger-state-gifts.csv', d=',', enc='utf-8-sig') if r['source'] == 'Company']
    own = [r for r in st if r['company_to_own_pac'].strip()]
    net = [r for r in st if not r['company_to_own_pac'].strip()]
    bycat = {}
    for r in net:
        bycat[r['category']] = bycat.get(r['category'], D(0)) + D(r['amount_usd'])
    add('AN-CORP-state', 'AN', 'AN_CORP', 'STATE', sum(D(r['amount_usd']) for r in net), 'to state parties and candidates, governors’ and attorneys general associations, ballot measures',
        f"Anthropic the company's own gifts on state and IRS filings, {len(net)} lines: " + '; '.join(f'{k} {v:.2f}' for k, v in sorted(bycat.items())) +
        f". Left out: {sum(D(r['amount_usd']) for r in own):.2f} it paid into its own state PACs ({len(own)} lines)",
        min(r['date'] for r in net) + ' to ' + max(r['date'] for r in net), 'as tabled in the Frontier Ledger release d00fd4739f08', 'RECORD',
        LEDGER / 'capitol-ledger-state-gifts.csv', 'source=Company, company_to_own_pac blank')

    # 4. Lobbying: the company's own LD-2 expenses (not money to politicians)
    lda = tsv(LDA, d=',')
    for side, S in (('nvidia', 'NV'), ('anthropic', 'AN')):
        for year in ('2025', '2026'):
            rows = [r for r in lda if r['side'] == side and r['year'] == year and r['in_house'] == 'yes' and r['current'] == 'yes' and r['expenses']]
            add(f'{S}-LOBBYING-{year}', S, f'{S}_CORP', 'LOBBYING', sum(D(r['expenses']) for r in rows), f'lobbying expenses {year}',
                "the company's own quarterly reports (they include what it paid its outside firms): " + ', '.join(sorted(r['quarter'] for r in rows)),
                year, 'reports posted to 2026-10-20', 'RECORD', LDA, f'side={side} year={year} in_house=yes current=yes ({len(rows)} reports)')

    # 4b. 2024, from helper H2's table of the LD-2 reports (checked by this session against lake.lda_filings, 2026-12-18)
    h2 = P / 'helpers/h2_lobbying/lobbying_by_year.tsv'
    if h2.exists():
        rows = tsv(h2)
        nv = [r for r in rows if r['side'] == 'nvidia' and r['year'] == '2024' and r['line'].startswith('SUM OF OUTSIDE FIRMS')]
        an = [r for r in rows if r['side'] == 'anthropic' and r['year'] == '2024' and r['line'].startswith('IN-HOUSE')]
        nvin = [r for r in rows if r['side'] == 'nvidia' and r['year'] == '2024' and r['line'].startswith('IN-HOUSE')]
        assert len(nv) == 1 and len(an) == 1 and len(nvin) == 1 and not nvin[0]['year_total_on_file'], 'H2 2024 rows not as expected'
        add('NV-LOBBYING-2024', 'NV', 'NV_CORP', 'LOBBYING', nv[0]['year_total_on_file'], 'lobbying 2024: fees its two outside firms reported',
            'Nvidia filed no report of its own in 2024; this is the income The Nickles Group and Tiber Creek Group reported from it', '2024', 'reports posted to 2025-01-21', 'RECORD', h2,
            'side=nvidia year=2024 line=SUM OF OUTSIDE FIRMS income; lake.lda_filings filing_year 2024 client NVIDIA CORPORATION, 8 reports of 80000.00')
        add('AN-LOBBYING-2024', 'AN', 'AN_CORP', 'LOBBYING', an[0]['year_total_on_file'], 'lobbying expenses 2024',
            "the company's own quarterly reports: Q1 to Q4", '2024', 'reports posted to 2025-01-21', 'RECORD', h2,
            'side=anthropic year=2024 line=IN-HOUSE; lake.lda_filings filing_year 2024 registrant ANTHROPIC, 4 reports')

    # 5. Rows added by hand-in after reading each at its source
    extra = P / 'tables/edges_extra.tsv'
    if extra.exists():
        for r in tsv(extra):
            if r.get('id') and not r['id'].startswith('#'):
                edges.append({c: r.get(c, '') for c in COLS})
    ids = [e['id'] for e in edges]
    assert len(ids) == len(set(ids)), 'repeated edge id'
    print(f'R-329 category table sha256 {sha(cat_file)[:16]} frozen {frozen_at}')
    for e in edges:
        print(f"{e['id']:26s} {e['src']:15s} -> {e['dst']:15s} {D(e['usd']):>16,.2f}  {e['kind']}")
    if '--write' in sys.argv:
        with open(P / 'tables/flow_edges.tsv', 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=COLS, delimiter='\t')
            w.writeheader()
            w.writerows(edges)
        print('wrote', P / 'tables/flow_edges.tsv', len(edges), 'edges')


if __name__ == '__main__':
    main()
