#!/usr/bin/env python3
"""Gifts and ads, politician by politician, and the committees behind the ads: the tables of the all-spending cards.

FIRST VERSION (2026-12-18), from tables as they stand: the Frontier Ledger's signals tables (release d00fd4739f08: the
seven committees Public First Action paid and their independent expenditures in the races of the 533 seats), the
Congress study owner's count of gifts to super PACs on lines naming Anthropic, the study's issue-ad record for Sen.
Hawley (stations' FCC public files), this study's members table and the frozen gift lines. A helper is reading the
committees' filings afresh; this script is rerun when its table stands.

THE RULE (proposed by the X payouts supervisor, agreed with the Congress study's owner, 2026-12-18): a committee's
independent expenditures are counted beside the gifts when half or more of its receipts come from one side's sources,
and only from its first receipt from Public First Action on. Three kinds of source are kept apart: Public First Action
(a nonprofit that names no donors; Anthropic announced $40 million to it); another committee of this table (Public
First); people who name Anthropic as their employer. The share is given with and without Public First Action.
Usage: python3 -I scripts/build_spending.py [--write]"""
import csv, re, sqlite3, sys
from collections import defaultdict
from decimal import Decimal as D
from pathlib import Path
P = Path('<this study>')
LED = P / 'inputs/ledger_tables'
OWNER = Path('<congress project>/research/posts-vs-money-20261204/desk/check-20261218-r329-wide-comparison/r343/anthropic_lines_to_super_and_hybrid_pacs_by_committee.tsv')
DB = '<congress project>/research/money-trace-20261126/members.sqlite'
Z = D(0)


def tsv(p):
    return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))


def csvr(p):
    return list(csv.DictReader(open(p, encoding='utf-8-sig')))


def main():
    inp = tsv(P / 'tables/spending_inputs.tsv')
    through = {r['key']: D(r['value']) for r in inp if r['kind'] == 'through_public_first'}
    named = {r['committee_id']: r for r in tsv(OWNER)}
    com, num = [], []

    def N(key, value, what, source):
        num.append(dict(key=key, value=str(value), what=what, source=source))
    for r in csvr(LED / 'capitol-ledger-signals-committees.csv'):
        cid = r['committee_id']
        raised, pfa = D(r['raised_usd']), D(r['from_public_first_action_usd'])
        nm = D(named[cid]['usd']) if cid in named else Z
        thr = through.get(cid, Z)
        w, wo = (pfa + thr + nm) / raised * 100, nm / raised * 100
        com.append(dict(committee_id=cid, committee=r['committee'].title().replace('Pac', 'PAC').replace('Unidosus', 'UnidosUS').replace(' And ', ' and '), receipts_period=r['receipts_period'], receipts_usd=f'{raised:.2f}',
                        from_public_first_action_usd=f'{pfa:.2f}', share_public_first_action_pct=f'{pfa / raised * 100:.4f}', first_receipt_from_public_first_action=r['first_gift'],
                        through_public_first_usd=f'{thr:.2f}', share_through_public_first_pct=f'{thr / raised * 100:.4f}',
                        on_lines_naming_anthropic_usd=f'{nm:.2f}', share_lines_naming_anthropic_pct=f'{wo:.4f}',
                        share_with_public_first_action_pct=f'{w:.4f}', passes_with_public_first_action='y' if w >= 50 else 'n', passes_without_public_first_action='y' if wo >= 50 else 'n',
                        ads_for_usd=r['ads_for_usd'], ads_against_usd=r['ads_against_usd'], ads_on_or_after_first_receipt_usd=r['ads_on_or_after_first_gift_usd'],
                        source='Frontier Ledger release d00fd4739f08, capitol-ledger-signals-committees.csv; lines naming Anthropic: the Congress study owner, 2026-12-18; through Public First: tables/spending_inputs.tsv'))
    passing = {c['committee_id'] for c in com if c['passes_with_public_first_action'] == 'y'}
    # ---- ads by candidate (the ledger's race rows), counted only for passing committees and from the first receipt on
    members = tsv(P / 'tables/member_money_both_sides.tsv')
    bykey = {m['member_key']: m for m in members}
    last = lambda name: re.sub(r'[^a-z ]', '', name.lower().replace(' jr', '').replace(' iii', '')).split()[-1]  # noqa: E731
    pol = {}
    for r in csvr(LED / 'capitol-ledger-signals-races.csv'):
        cand = r['candidate']
        cl = re.sub(r'[^a-z ]', '', cand.split(',')[0].lower()).split()[-1]
        cf = re.sub(r'[^a-z ]', '', cand.split(',')[1].lower()).split()[0] if ',' in cand else ''
        seat = bykey.get(r['member_key'])
        mk = ''
        if seat and last(seat['name']) == cl:
            mk = seat['member_key']
        else:
            hit = [m for m in members if last(m['name']) == cl and m['name'].lower().split()[0][:3] == cf[:3]]
            if len(hit) == 1:
                mk = hit[0]['member_key']
        p = pol.setdefault(cand, dict(candidate=cand, race=r['race'], member_key=mk, committees=set(), f=Z, a=Z, f_not=Z, a_not=Z))
        cnt = D(r['on_or_after_first_gift_usd'] or 0) if r['committee_id'] in passing else Z
        rest = D(r['amount_usd'] or 0) - cnt
        k = 'f' if r['side'] == 'for' else 'a'
        p[k] += cnt
        p[k + '_not'] += rest
        if cnt:
            p['committees'].add(r['committee_id'])
    # ads against the other candidates of the same race by a committee that ran ads for this candidate
    race_against = defaultdict(lambda: defaultdict(lambda: Z))
    for r in csvr(LED / 'capitol-ledger-signals-races.csv'):
        if r['side'] == 'against' and r['committee_id'] in passing:
            race_against[(r['race'], r['committee_id'])][r['candidate']] += D(r['on_or_after_first_gift_usd'] or 0)
    # ---- gifts: members from the members table; other candidates from the frozen lines to their own committees
    lines = tsv(P / 'inputs/r329_freeze_1to7/out2/lines.tsv')
    ccom = defaultdict(set)
    for r in inp:
        if r['kind'] == 'candidate_committee':
            ccom[r['key']].add(r['value'])
    # ---- advertising Public First Action bought itself, on no FEC report: stations' FCC files and Google's list, as tabled
    # by a checker of this study (helpers/h19_announced) from the Congress study's record; Hawley's also read here from that record
    con = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
    rec = {k: D(str(g or 0)) for k, g in con.execute("select counted_as, sum(gross_usd) from issue_ad_placements where member_key='hawley' group by 1")}
    iss = {}
    for r in tsv(P / 'helpers/h19_announced/ran_ads_hawley_mast_banks.tsv'):
        d = iss.setdefault(r['member_key'], dict(member_key=r['member_key'], tv_invoiced_usd=Z, tv_ordered_no_invoice_usd=Z, google_low_usd=Z, google_high_usd=Z, label='', flight='', media=set()))
        if '-' in r['gross_usd']:
            lo_, hi_ = r['gross_usd'].split('-')
            d['google_low_usd'] += D(lo_)
            d['google_high_usd'] += D(hi_)
        elif r['kind'].lower().startswith(('invoice', 'station invoices')):
            d['tv_invoiced_usd'] += D(r['gross_usd'])
        else:
            d['tv_ordered_no_invoice_usd'] += D(r['gross_usd'])
        if 'TV' in r['medium']:
            d['label'] = d['label'] or r['product_label']
            d['flight'] = d['flight'] or r['flight']
    assert iss['hawley']['tv_invoiced_usd'] == rec['invoice'] and iss['hawley']['tv_ordered_no_invoice_usd'] == rec['order_without_invoice'], 'Hawley: the helper’s table and the study’s record differ'
    issue_rows = [dict(member_key=k, tv_invoiced_usd=f"{d['tv_invoiced_usd']:.2f}", tv_ordered_no_invoice_usd=f"{d['tv_ordered_no_invoice_usd']:.2f}",
                       tv_total_usd=f"{d['tv_invoiced_usd'] + d['tv_ordered_no_invoice_usd']:.2f}", google_low_usd=f"{d['google_low_usd']:.2f}", google_high_usd=f"{d['google_high_usd']:.2f}",
                       station_label=d['label'], flight=d['flight'], source='stations’ political files at the FCC and Google’s political-ads list; each document is a row of tables/station_documents.tsv')
                  for k, d in iss.items()]
    # the words of the two videos quoted on the cards: Hawley's from the Congress study's record, Mast's typed with its source
    creatives = []
    for mk, adv, vid, title, posted, secs, endw, paidw in con.execute("select member_key, advertiser, creative_id, title, posted, seconds, end_card_words, paid_for_words from issue_ad_creatives where member_key='hawley'"):
        creatives.append(dict(member_key=mk, advertiser=adv, video_id=vid, title=title, posted=posted, seconds=str(secs), words=endw, where_in_video='end card', paid_for_words=paidw,
                              address=f'https://www.youtube.com/watch?v={vid}', source='the Congress study’s members database, table issue_ad_creatives (not public)'))
    for r in inp:
        if r['kind'] == 'video_words':
            m = re.search(r'video (\S+), titled (.+?), uploaded (\d{4}-\d\d-\d\d), (\d+) seconds', r['note'])
            creatives.append(dict(member_key=r['key'], advertiser='Public First Action', video_id=m.group(1), title=m.group(2), posted=m.group(3), seconds=m.group(4), words=r['value'],
                                  where_in_video='on screen', paid_for_words='', address=f'https://www.youtube.com/watch?v={m.group(1)}', source=r['source']))
    # ---- one row a document: every station invoice, order and Google entry behind the three members' figures
    docs = []
    for r in con.execute("select advertiser_as_filed, product_as_filed, medium, market, outlet, doc_kind, flight_start, flight_end, gross_usd, low_usd, high_usd, counted_as, why, address "
                         "from issue_ad_placements where member_key='hawley' order by case counted_as when 'invoice' then 0 when 'order_without_invoice' then 1 when 'digital_range' then 2 "
                         "when 'order_superseded_by_invoice' then 3 else 4 end, market, outlet, flight_start"):
        adv, prod, med, market, outlet, kind, f0, f1, g, lo_, hi_, cas, why, addr = r
        docs.append(dict(member_key='hawley', advertiser_as_filed=adv or '', label_as_filed=prod or '', medium=('broadcast TV' if med == 'tv' else 'Google video'), market=market or '', station=outlet or '',
                         document=kind or '', flight_start=f0 or '', flight_end=f1 or '', gross_usd=('' if g is None else f'{D(str(g)):.2f}'),
                         range_low_usd=('' if lo_ is None else f'{D(str(lo_)):.2f}'), range_high_usd=('' if hi_ is None else f'{D(str(hi_)):.2f}'), counted_as=cas,
                         why=re.sub(r'\s+', ' ', why or ''), address=addr or '', read_by='the Congress study’s record of issue advertising (its table issue_ad_placements; not public)'))
    for r in tsv(P / 'helpers/h19_announced/ran_ads_hawley_mast_banks.tsv'):
        if r['member_key'] == 'hawley':
            continue
        f0, f1 = re.match(r'(\d{4}-\d\d-\d\d) to (\d{4}-\d\d-\d\d)', r['flight']).groups()
        url = re.search(r'https://\S+?\.pdf', r['source'])
        if 'TV' in r['medium']:
            m = re.match(r'broadcast TV, (.+?) \((\w+)(?: ([\w ]+))?\)$', r['medium'])
            market, station = (m.group(3) or m.group(1)), m.group(2)
            core, est = r['product_label'].split(' (')[0], re.search(r'estimate (\d+)', r['product_label']).group(1)
            saved = re.search(r'saved (\S+\.txt)', r['source']).group(1)
            text = Path(saved).read_text(encoding='utf-8', errors='replace')
            assert est in text, (station, 'estimate number not in the station’s document')
            if core in text:
                label = f'{core} (estimate {est})'
            else:                                # the document carries a generic product label; it is tied to the buy by its estimate number
                label = re.search(r'Product:\s+(.+?)(?:\s{2,}|$)', text, re.M).group(1).strip() + f' (estimate {est})'
            invoiced = r['kind'].lower().startswith('invoice')
            docs.append(dict(member_key=r['member_key'], advertiser_as_filed=r['advertiser'], label_as_filed=label, medium='broadcast TV', market=market, station=station,
                             document='invoice' if invoiced else 'order', flight_start=f0, flight_end=f1, gross_usd=f"{D(r['gross_usd']):.2f}", range_low_usd='', range_high_usd='',
                             counted_as='invoice' if invoiced else 'order_without_invoice', why=r['kind'], address=url.group(0),
                             read_by='helper H19 of this study, at the Congress study’s saved copy of the station’s file'))
        else:
            lo_, hi_ = r['gross_usd'].split('-')
            vid = re.search(r'video (\w+)', r['product_label']).group(1)
            docs.append(dict(member_key=r['member_key'], advertiser_as_filed=r['advertiser'], label_as_filed=re.sub(r'\s+', ' ', r['product_label']), medium='Google video', market=r['medium'].split(', ', 1)[1],
                             station='Google Ads Transparency Center', document='digital', flight_start=f0, flight_end=f1, gross_usd='', range_low_usd=f'{D(lo_):.2f}', range_high_usd=f'{D(hi_):.2f}',
                             counted_as='digital_range', why=r['kind'], address=f'https://www.youtube.com/watch?v={vid} (the video; the spend range is from Google’s list of political ads)',
                             read_by='helper H19 of this study, at the Congress study’s saved copy of Google’s list'))
    for k, d in iss.items():                     # the rows add up to the three members' figures, or the build stops
        mine = [x for x in docs if x['member_key'] == k]
        assert sum((D(x['gross_usd']) for x in mine if x['counted_as'] == 'invoice'), Z) == d['tv_invoiced_usd'], (k, 'invoices')
        assert sum((D(x['gross_usd']) for x in mine if x['counted_as'] == 'order_without_invoice'), Z) == d['tv_ordered_no_invoice_usd'], (k, 'orders')
        assert sum((D(x['range_low_usd']) for x in mine if x['counted_as'] == 'digital_range'), Z) == d['google_low_usd'], (k, 'google low')
        assert sum((D(x['range_high_usd']) for x in mine if x['counted_as'] == 'digital_range'), Z) == d['google_high_usd'], (k, 'google high')
    assert {x['member_key'] for x in docs} == set(iss)
    out = []
    names = {'hawley', 'banks', 'mast'}
    for m in members:                       # every member with a gift or among the three the article quotes is a candidate row
        if m['member_key'] in names and not any(p['member_key'] == m['member_key'] for p in pol.values()):
            pol[m['name']] = dict(candidate=m['name'], race='', member_key=m['member_key'], committees=set(), f=Z, a=Z, f_not=Z, a_not=Z)
    for p in pol.values():
        m = bykey.get(p['member_key']) if p['member_key'] else None
        if m:
            ga, gn, how = D(m['a_direct']), D(m['n_direct']), 'sitting member: tables/member_money_both_sides.tsv (employees, company PAC, lobbyists on its reports)'
            name = m['name']
            role = f"{m['chamber']}, {m['party']}-{m['state']}"
        else:
            cs = ccom.get(p['candidate'], set())
            ga = sum((D(r['amount']) for r in lines if r['employer'] == 'anthropic' and r['counted'] == '1' and r['destination_name'].upper() in cs), Z)
            gn = sum((D(r['amount']) for r in lines if r['employer'] == 'nvidia' and r['counted'] == '1' and r['destination_name'].upper() in cs), Z)
            how = ('not a sitting member: gifts on lines naming the company as employer to ' + '; '.join(sorted(cs))) if cs else 'not a sitting member: no committee of this candidate found on the frozen gift lines'
            ln, _, fn = p['candidate'].partition(',')
            suffix = re.search(r'\b(JR\.?|SR\.?|III|II)$', fn.strip(), re.I)
            first = re.sub(r'\s*\b(JR\.?|SR\.?|III|II)$', '', fn.strip(), flags=re.I).title()
            name = first + ' ' + ln.strip().title().replace(' La ', ' La ') + ((' ' + suffix.group(1).title().replace('Iii', 'III').replace('Ii', 'II')) if suffix else '')
            role = 'candidate, ' + re.sub(r'^H-', 'House ', re.sub(r'^S-', 'Senate ', p['race']))
        opp = Z
        for cid in p['committees']:
            opp += sum((v for c, v in race_against[(p['race'], cid)].items() if c != p['candidate']), Z)
        iss_inv = iss[p['member_key']]['tv_invoiced_usd'] if p['member_key'] in iss else Z
        iss_ord = iss[p['member_key']]['tv_ordered_no_invoice_usd'] if p['member_key'] in iss else Z
        out.append(dict(name=name, role=role, member_key=p['member_key'], candidate_as_filed=p['candidate'], race=p['race'],
                        gifts_anthropic_side_usd=f'{ga:.2f}', gifts_nvidia_side_usd=f'{gn:.2f}', gifts_how=how,
                        ads_for_counted_usd=f"{p['f']:.2f}", ads_against_counted_usd=f"{p['a']:.2f}", ads_against_opponents_counted_usd=f'{opp:.2f}',
                        ads_for_not_counted_usd=f"{p['f_not']:.2f}", ads_against_not_counted_usd=f"{p['a_not']:.2f}", committees_counted=' '.join(sorted(p['committees'])),
                        issue_ad_station_invoices_usd=f'{iss_inv:.2f}', issue_ad_station_orders_without_invoice_usd=f'{iss_ord:.2f}',
                        issue_ad_digital_low_usd=f"{iss[p['member_key']]['google_low_usd']:.2f}" if p['member_key'] in iss else '0.00',
                        issue_ad_digital_high_usd=f"{iss[p['member_key']]['google_high_usd']:.2f}" if p['member_key'] in iss else '0.00',
                        row_order_sum_usd=f"{ga + p['f'] + iss_inv + iss_ord:.2f}"))
    out.sort(key=lambda r: -D(r['row_order_sum_usd']))
    tot_for = sum((D(r['ads_for_counted_usd']) for r in out), Z)
    tot_against = sum((D(r['ads_against_counted_usd']) for r in out), Z)
    N('ads_for_counted_total', f'{tot_for:.2f}', 'independent expenditures FOR candidates by the committees that pass the rule with Public First Action counted, from each committee’s first receipt from it on, in the races of the 533 seats', 'sum of column ads_for_counted_usd, tables/spending_politicians.tsv')
    N('ads_against_counted_total', f'{tot_against:.2f}', 'the same, AGAINST candidates', 'sum of column ads_against_counted_usd')
    pre_for = sum((D(c['ads_for_usd']) for c in com if c['committee_id'] in passing), Z) - tot_for
    pre_against = sum((D(c['ads_against_usd']) for c in com if c['committee_id'] in passing), Z) - tot_against
    assert pre_for >= 0 and pre_against >= 0, 'counted ads exceed the passing committees’ own totals'
    assert pre_for + pre_against == sum((D(c['ads_for_usd']) + D(c['ads_against_usd']) - D(c['ads_on_or_after_first_receipt_usd']) for c in com if c['committee_id'] in passing), Z), 'ads before the first receipt: two ways of counting differ'
    N('ads_for_before_first_receipt', f'{pre_for:.2f}', 'ads FOR candidates by the passing committees dated before the committee’s first receipt from Public First Action: left out of the count', 'the passing committees’ ads_for_usd in tables/spending_committees.tsv less ads_for_counted_total')
    N('ads_against_before_first_receipt', f'{pre_against:.2f}', 'the same, AGAINST candidates', 'the passing committees’ ads_against_usd less ads_against_counted_total')
    N('committees_passing_with', len(passing), 'committees of the seven with half or more of receipts from Public First Action, Public First and lines naming Anthropic together', 'tables/spending_committees.tsv')
    N('committees_passing_without', sum(1 for c in com if c['passes_without_public_first_action'] == 'y'), 'committees of the seven with half or more of receipts on lines naming Anthropic alone', 'tables/spending_committees.tsv')
    N('candidates_with_counted_ads_for', sum(1 for r in out if D(r['ads_for_counted_usd']) > 0), 'candidates with counted ads for them', 'tables/spending_politicians.tsv')
    for r in issue_rows:
        for col, what in (('tv_invoiced_usd', 'station invoices'), ('tv_ordered_no_invoice_usd', 'station orders with no invoice in the files read'), ('tv_total_usd', 'invoices and orders together'),
                          ('google_low_usd', 'Google, low end of the range'), ('google_high_usd', 'Google, high end of the range')):
            N(f"{r['member_key']}_public_first_action_{col}", r[col], f"advertising Public First Action bought under the name of {r['member_key']} ({r['station_label']}; {r['flight']}): {what}", 'tables/spending_issue_ads.tsv')
    for m in members:
        if m['member_key'] in names:
            N(f"{m['member_key']}_gifts_anthropic_side", m['a_direct'], 'gifts since Jan. 1, 2025 to the member’s own committees from Anthropic’s side', 'tables/member_money_both_sides.tsv, column a_direct')
            N(f"{m['member_key']}_gifts_nvidia_side", m['n_direct'], 'the same from Nvidia’s side', 'tables/member_money_both_sides.tsv, column n_direct')
    for r in inp:
        if r['kind'] == 'announced':
            N(r['key'], r['value'], r['note'], r['source'])
    formal = {r['committee_id']: r for r in tsv(P / 'tables/committees_formal.tsv')}   # 146 committees read at the filings (checker H18)
    for cid, key in (('C00928069', 'dream_nyc'), ('C00871368', 'project_218')):
        N(f'{key}_share_named_anthropic_pct', formal[cid]['a_share_side_without_pfa'], f"{formal[cid]['name']}: share of net receipts on lines naming Anthropic as employer", 'tables/committees_formal.tsv, column a_share_side_without_pfa')
    N('nvidia_side_committees_passing', sum(1 for r in formal.values() if D(r['n_share_side'] or 0) >= 50 and D(r['net_receipts'] or 0) >= 1000), 'committees with half or more of net receipts from Nvidia’s side (of those with $1,000 or more of receipts)', 'tables/committees_formal.tsv, column n_share_side')
    N('committees_read', len(formal), 'committees read at the filings that run ads and received money from a source of either side', 'tables/committees_formal.tsv')
    byname = {r['candidate_as_filed']: r for r in out}
    for cand, key in (('WIENER, Scott', 'wiener'), ('RUTINEL, MANNY', 'rutinel')):
        N(f'{key}_ads_against_opponents', byname[cand]['ads_against_opponents_counted_usd'], f'ads against other candidates of the same race by the committee that ran ads for {cand}', 'tables/spending_politicians.tsv, column ads_against_opponents_counted_usd')
    N('abundant_future_from_public_first_action', next(c['from_public_first_action_usd'] for c in com if c['committee_id'] == 'C00922229'), 'Public First Action to Abundant Future', 'tables/spending_committees.tsv')
    N('candidates_in_table', len(out), 'politicians in the table', 'tables/spending_politicians.tsv')
    name_of = {r['candidate_as_filed']: r['name'] for r in out}
    cname = {c['committee_id']: c['committee'] for c in com}
    by_com = []
    for r in csvr(LED / 'capitol-ledger-signals-races.csv'):
        if r['committee_id'] not in passing:
            continue
        cnt, alld = D(r['on_or_after_first_gift_usd'] or 0), D(r['amount_usd'] or 0)
        by_com.append(dict(committee_id=r['committee_id'], committee=cname[r['committee_id']], race=r['race'], race_label=re.sub(r'^H-', 'House ', re.sub(r'^S-', 'Senate ', r['race'])),
                           candidate=name_of[r['candidate']], candidate_as_filed=r['candidate'], side=r['side'], counted_usd=f'{cnt:.2f}', before_first_receipt_usd=f'{alld - cnt:.2f}',
                           first_date=r['first'], last_date=r['last']))
    assert sum((D(x['counted_usd']) for x in by_com if x['side'] == 'for'), Z) == tot_for and sum((D(x['counted_usd']) for x in by_com if x['side'] == 'against'), Z) == tot_against, 'ads by committee do not add up to the totals'
    mem_for = sum((D(r['ads_for_counted_usd']) for r in out if r['member_key']), Z)
    n_mem = sum(1 for r in out if r['member_key'] and D(r['ads_for_counted_usd']) > 0)
    n_cand = sum(1 for r in out if not r['member_key'] and D(r['ads_for_counted_usd']) > 0)
    own = sum((D(r['tv_total_usd']) for r in issue_rows), Z)
    own_inv = sum((D(r['tv_invoiced_usd']) for r in issue_rows), Z)
    own_ord = sum((D(r['tv_ordered_no_invoice_usd']) for r in issue_rows), Z)
    assert own_inv + own_ord == own
    n_pass_ads = sum(1 for c in com if c['committee_id'] in passing and D(c['ads_for_usd']) + D(c['ads_against_usd']) > 0)
    what = ('independent expenditures (ads, mail, texts, canvassing) reported by the %d committees that got half or more of their receipts from Public First Action, '
            'from each committee’s first receipt from it on; ' % n_pass_ads)

    def edge(i, dst, usd_, label, counts, source, kind='RECORD', src='PFA_COMMITTEES', through='FEC filings received to 2026-12-09'):
        return dict(id=i, side='PFA', src=src, dst=dst, usd=f'{usd_:.2f}', label=label, counts=counts, window='since 2025-01-01', through=through, kind=kind, source=source, ref='')
    flow = [edge('ADS-FOR-MEMBERS', 'ADS_FOR', mem_for, f'ads for {n_mem} sitting members', what + 'for candidates who are sitting members. No politician received an ad',
                 'tables/spending_politicians.tsv, column ads_for_counted_usd, rows with a member_key'),
            edge('ADS-FOR-CANDS', 'ADS_FOR', tot_for - mem_for, f'ads for {n_cand} candidates not in Congress', what + 'for candidates who are not sitting members. No politician received an ad',
                 'tables/spending_politicians.tsv, column ads_for_counted_usd, rows without a member_key'),
            edge('ADS-AGAINST', 'ADS_AGAINST', tot_against, 'ads against candidates', what + 'against candidates',
                 'tables/spending_politicians.tsv, column ads_against_counted_usd'),
            edge('PFA-OWN-ADS-INVOICED', 'ADS_OWN', own_inv, 'Public First Action’s own TV buys under three members’ names or district: billed by invoice',
                 'gross amounts of station invoices in TV stations’ political files at the FCC for Sen. Hawley, Sen. Banks and Rep. Mast, the three members the article quotes against Nvidia; '
                 'on no FEC filing; other members, other markets, cable, radio, streaming and Meta were not read',
                 'tables/spending_issue_ads.tsv, column tv_invoiced_usd', src='PFA', through='stations’ files as saved in November and December 2026'),
            edge('PFA-OWN-ADS-ORDERED', 'ADS_OWN', own_ord, 'Public First Action’s own TV buys under three members’ names or district: ordered, no invoice on file',
                 'gross amounts of station orders and contracts with no invoice in the files read, for the same three members; they may not all have run or been billed; an order that an invoice replaced is not counted',
                 'tables/spending_issue_ads.tsv, column tv_ordered_no_invoice_usd', kind='ORDERED', src='PFA', through='stations’ files as saved in November and December 2026')]
    N('ads_for_members_counted', f'{mem_for:.2f}', f'counted ads for the {n_mem} sitting members among the candidates', 'tables/flow_edges_spending.tsv, row ADS-FOR-MEMBERS')
    N('ads_for_candidates_not_members_counted', f'{tot_for - mem_for:.2f}', f'counted ads for the {n_cand} candidates who are not sitting members', 'tables/flow_edges_spending.tsv, row ADS-FOR-CANDS')
    N('public_first_action_own_tv_three_members', f'{own:.2f}', 'TV time Public First Action ordered under the names or district of the three members, invoices and orders together', 'tables/spending_issue_ads.tsv, column tv_total_usd')
    N('public_first_action_own_tv_three_members_invoiced', f'{own_inv:.2f}', 'of it billed by station invoice', 'tables/spending_issue_ads.tsv, column tv_invoiced_usd')
    N('public_first_action_own_tv_three_members_ordered_no_invoice', f'{own_ord:.2f}', 'of it on station orders with no invoice in the files read', 'tables/spending_issue_ads.tsv, column tv_ordered_no_invoice_usd')
    N('public_first_to_two_committees', f"{sum(through.values(), Z):.2f}", 'Public First (C00930503) to Jobs and Democracy PAC and Defending Our Values PAC', 'tables/spending_inputs.tsv, kind through_public_first')
    print(len(com), 'committees; passing with Public First Action:', sorted(c['committee'] for c in com if c['passes_with_public_first_action'] == 'y'))
    for c in com:
        print(f"  {c['committee'][:26]:26s} receipts {D(c['receipts_usd']):>14,.0f}  PFA {c['share_public_first_action_pct']:>6}%  via PF {c['share_through_public_first_pct']:>6}%  named {c['share_lines_naming_anthropic_pct']:>6}%  with {c['share_with_public_first_action_pct']:>6}%  {c['passes_with_public_first_action']}/{c['passes_without_public_first_action']}")
    print(len(out), 'politicians; counted ads for', f'{tot_for:,.2f}', 'against', f'{tot_against:,.2f}')
    for r in out[:14]:
        print(f"  {r['name'][:24]:24s} {r['role'][:22]:22s} gifts A {D(r['gifts_anthropic_side_usd']):>10,.0f} N {D(r['gifts_nvidia_side_usd']):>8,.0f}  ads for {D(r['ads_for_counted_usd']):>12,.0f} against {D(r['ads_against_counted_usd']):>10,.0f} opp {D(r['ads_against_opponents_counted_usd']):>10,.0f} issue {D(r['issue_ad_station_invoices_usd']) + D(r['issue_ad_station_orders_without_invoice_usd']):>9,.0f}")
    if '--write' in sys.argv:
        for name, rows in (('spending_committees', com), ('spending_politicians', out), ('spending_numbers', num), ('spending_issue_ads', issue_rows), ('issue_ad_creatives', creatives), ('flow_edges_spending', flow), ('station_documents', docs), ('spending_ads_by_committee', by_com)):
            with open(P / f'tables/{name}.tsv', 'w', newline='', encoding='utf-8') as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter='\t', lineterminator='\n')
                w.writeheader()
                w.writerows(rows)
        print('wrote tables/spending_committees.tsv, spending_politicians.tsv, spending_numbers.tsv, spending_issue_ads.tsv, issue_ad_creatives.tsv')


if __name__ == '__main__':
    main()
