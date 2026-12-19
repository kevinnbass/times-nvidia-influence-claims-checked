#!/usr/bin/env python3
"""Build the report page and its figures from tables/ (flow_edges.tsv, member_money_both_sides.tsv, channel rows).
Every number drawn is read from those tables at build time. Usage: python3 -I scripts/build_figures.py --write
Writes figure/report.html (the page), figure/flow.svg, figure/members.svg."""
import csv, html, json, sys
from decimal import Decimal as D
from pathlib import Path

P = Path('<this study>')
BLUE, ORANGE = '#3b4a5e', '#c96442'          # Nvidia's side, Anthropic's side: the comparison slate and the clay accent of the look (LOOK.md, 2026-12-18)
BLUE_L, BLUE_D = '#93a0b3', '#1d2633'        # lobbyists, company PAC (shades of the side's hue)
ORANGE_L, ORANGE_D = '#e3ac96', '#8a3518'
INK, INK2, GRID, BASE, GRAY = '#141413', '#4a4843', '#e1dcd0', '#cfc8b8', '#77736a'
PAPER = '#faf9f5'
SERIF = 'Newsreader, Georgia, serif'
FONT = 'Inter, system-ui, -apple-system, "Segoe UI", Roboto, sans-serif'


def tsv(p):
    return list(csv.DictReader(open(p, encoding='utf-8'), delimiter='\t'))


def usd(x, cents=False):
    x = D(x)
    return f'${x:,.2f}' if cents else f'${x.quantize(D(1)):,}'


def short(x):
    x = D(x)
    if x >= 1000000:
        return f'${x / 1000000:.2f} million'.replace('.00 million', ' million')
    return usd(x)


def esc(s):
    return html.escape(str(s), quote=True)


E = {e['id']: e for e in tsv(P / 'tables/flow_edges.tsv')}
if (P / 'tables/flow_edges_spending.tsv').is_file():      # the ads: drawn only by the all-spending versions (flow_all, members_all)
    for _e in tsv(P / 'tables/flow_edges_spending.tsv'):
        assert _e['id'] not in E, _e['id']
        E[_e['id']] = _e


def val(i):
    return D(E[i]['usd']) if i in E else D(0)


def tip(i, extra=''):
    e = E[i]
    return esc(f"{usd(e['usd'], True)} · {e['label']}. Counts: {e['counts']}. Window: {e['window']}; {e['through']}. Kind: {e['kind']}." + extra)


# ------------------------------------------------------------------ figure B: the flow chart
PFA_GRAY = '#77736a'
LOBBY_LINE_ON_GIFTS_ONLY_FLOW = True       # the gifts-only flow chart also states each company's lobbying bill and names the lobbyists' node "Gifts by the lobbyists" (the owner's yes, 2026-12-19T01:54Z)


def flow_svg(allv=False):
    """allv: the all-spending version (the owner's request of Dec. 18, 2026): the committees Public First Action funded become a node of their own,
    and what they and Public First Action spent on advertising is drawn as ribbons into boxes of its own (no politician received an ad)."""
    W, SC = (2000 if allv else 1800), D(100000)                      # dollars per pixel of ribbon width
    XLO, XLI, CX, XRI, XRO, NW = 350, 580, 900, 1236, 1450, 14
    XCM = 1130
    if allv:
        XRI, XRO = 1400, 1640
    LOB = allv or LOBBY_LINE_ON_GIFTS_ONLY_FLOW
    TOP = (228 if allv else 244) if LOB else 196      # the gifts-only flow's lobbyists' label has one line more

    def hh(v):
        v = D(v)
        return 0.0 if v <= 0 else max(float(v / SC), 1.2)

    out = []
    A = out.append
    pres_l = [i for i in E if E[i]['dst'] == 'PRES' and E[i]['side'] == 'NV']
    pres_r = [i for i in E if E[i]['dst'] == 'PRES' and E[i]['side'] == 'AN']
    state_r = [i for i in E if E[i]['dst'] == 'STATE' and E[i]['side'] == 'AN']
    state_l = [i for i in E if E[i]['dst'] == 'STATE' and E[i]['side'] == 'NV']
    # (key, title, left edges, right edges of the side, gray edges that belong to neither side)
    centre = [
        ('MEMBERS', 'Sitting members of Congress (533)', ['NV-LOB-members', 'NV-EMP-members', 'NV-PAC-members'], ['AN-LOB-members', 'AN-PAC-members', 'AN-EMP-members'], []),
        ('CANDS', 'Candidates not in Congress', ['NV-EMP-candidates'], ['AN-EMP-candidates'], []),
        ('PARTY', 'Party committees', ['NV-EMP-party', 'NV-PAC-party'], ['AN-PAC-party', 'AN-EMP-party'], []),
        ('OTHER', 'Other PACs and joint committees', ['NV-EMP-other', 'NV-PAC-others'], ['AN-PAC-others', 'AN-EMP-other'], []),
        ('SUPER', 'Super PACs and hybrid PACs, which run ads for and against candidates', ['NV-EMP-super_other', 'NV-EMP-super_pfa7'], ['AN-EMP-super_other', 'AN-EMP-super_pfa7'], ['PFA-COMMITTEES']),
        ('STATE', 'State parties and candidates, governors’ groups, ballot measures', state_l, state_r, []),
        ('PRES', 'The President’s inaugural committee and ballroom', pres_l, pres_r, []),
    ]
    if allv:
        k = next(n for n, c in enumerate(centre) if c[0] == 'SUPER')
        centre[k:k + 1] = [('SUPER', 'Other super PACs and hybrid PACs', ['NV-EMP-super_other'], ['AN-EMP-super_other'], []),
                           ('ADS_FOR', 'Ads for candidates for Congress', [], [], ['ADS-FOR-MEMBERS', 'ADS-FOR-CANDS']),
                           ('ADS_AGAINST', 'Ads against candidates', [], [], ['ADS-AGAINST']),
                           ('ADS_OWN', 'Public First Action’s own TV buys', [], [], ['PFA-OWN-ADS-INVOICED', 'PFA-OWN-ADS-ORDERED'])]
    LAST_GRAY = 'ADS_OWN' if allv else 'SUPER'
    HALO_ALL = f' stroke="{PAPER}" stroke-width="5" stroke-linejoin="round" paint-order="stroke"'
    y = float(TOP)
    pos, cbox = {}, {}
    for key, title, L, R, G in centre:
        top = y + 52
        yl = top
        for i in L:
            h = hh(val(i)); pos[i] = (yl, yl + h); yl += h + (1.0 if h else 0)
        yr = top
        for i in R:
            h = hh(val(i)); pos[i] = (yr, yr + h); yr += h + (1.0 if h else 0)
        yg = yr + (3 if G else 0)
        for i in G:
            h = hh(val(i)); pos[i] = (yg, yg + h); yg += h + 1.0
        bot = max(yl, yr, yg, top + 4)
        cbox[key] = (y, top, bot, sum((val(i) for i in L), D(0)), sum((val(i) for i in R), D(0)), title, L, R, G)
        y = bot + ((170 if allv else 142) if key == LAST_GRAY else (48 if (allv and key == 'SUPER') else 30))
    centre_bottom = y
    src, nodes = {}, {}

    def stack(ids, y0, slot_label=19, gap=7):
        yy = y0
        for i in ids:
            h = hh(val(i))
            if not h:
                continue
            src[i] = (yy + slot_label, yy + slot_label + h)
            yy += slot_label + h + gap
        return y0, max(yy - gap, y0)

    nv_emp_ids = ['NV-EMP-members', 'NV-EMP-company_pac', 'NV-EMP-candidates', 'NV-EMP-party', 'NV-EMP-other', 'NV-EMP-super_other']
    an_emp_ids = ['AN-EMP-company_pac', 'AN-EMP-members', 'AN-EMP-candidates', 'AN-EMP-party', 'AN-EMP-other', 'AN-EMP-super_other', 'AN-EMP-super_pfa7']
    nodes['NV_LOB'] = (XLO,) + stack(['NV-LOB-members'], cbox['MEMBERS'][1] - 44)
    nodes['NV_EMP'] = (XLO,) + stack(nv_emp_ids, nodes['NV_LOB'][2] + 76)
    nodes['NV_CORP'] = (XLO,) + stack(pres_l, max(nodes['NV_EMP'][2] + 90, cbox['PRES'][1] + 4))
    nodes['AN_LOB'] = (XRO,) + stack(['AN-LOB-members'], cbox['MEMBERS'][1] - 36)
    nodes['AN_EMP'] = (XRO,) + stack(an_emp_ids, nodes['AN_LOB'][2] + 44)
    dstpos = {}
    h40, h30 = hh(val('AN-CORP-PFA')), hh(val('PFA-COMMITTEES'))
    if allv:                                     # the committees' node: what it took in on its right face, its ads out of its left face
        cm_y = pos['ADS-AGAINST'][0] - (hh(val('ADS-FOR-MEMBERS')) + 1.0 + hh(val('ADS-FOR-CANDS')) + 1.0)
        yy = cm_y
        for i in ('ADS-FOR-MEMBERS', 'ADS-FOR-CANDS', 'ADS-AGAINST'):
            src[i] = (yy, yy + hh(val(i)))
            yy = src[i][1] + 1.0
        hin = hh(val('AN-EMP-super_pfa7'))
        dstpos['AN-EMP-super_pfa7'] = (cm_y, cm_y + hin)
        pfa_y = cm_y + hin + 1.0
        dstpos['PFA-COMMITTEES'] = (pfa_y, pfa_y + h30)
        nodes['COM'] = (XCM, cm_y, max(yy - 1.0, pfa_y + h30))
    else:
        pfa_y = pos['PFA-COMMITTEES'][0] + 30
    nodes['PFA'] = (XRI, pfa_y, pfa_y + h40)
    dstpos['AN-CORP-PFA'] = (pfa_y, pfa_y + h40)
    src['PFA-COMMITTEES'] = (pfa_y, pfa_y + h30)
    if allv:
        own_h = hh(val('PFA-OWN-ADS-INVOICED')) + 1.0 + hh(val('PFA-OWN-ADS-ORDERED'))
        src['PFA-OWN-ADS-INVOICED'] = (pfa_y + h40 - own_h, pfa_y + h40 - own_h + hh(val('PFA-OWN-ADS-INVOICED')))
        src['PFA-OWN-ADS-ORDERED'] = (src['PFA-OWN-ADS-INVOICED'][1] + 1.0, pfa_y + h40)
    corp_y = max(nodes['AN_EMP'][2] + 64, pfa_y - 19)
    nodes['AN_CORP'] = (XRO,) + stack(['AN-CORP-PFA'] + state_r + pres_r, corp_y)
    nv_pac_y = cbox['MEMBERS'][1] + 40
    hin = hh(val('NV-EMP-company_pac'))
    dstpos['NV-EMP-company_pac'] = (nv_pac_y, nv_pac_y + hin)
    nodes['NV_PAC'] = (XLI, nv_pac_y - 3, nv_pac_y + max(hin, 6) + 3)
    an_pac_y = cbox['MEMBERS'][1] - 30
    hin = hh(val('AN-EMP-company_pac'))
    dstpos['AN-EMP-company_pac'] = (an_pac_y, an_pac_y + hin)
    src['AN-PAC-members'] = (an_pac_y, an_pac_y + hh(val('AN-PAC-members')))
    src['AN-PAC-party'] = (src['AN-PAC-members'][1] + 1, src['AN-PAC-members'][1] + 1 + hh(val('AN-PAC-party')))
    src['AN-PAC-others'] = (src['AN-PAC-party'][1] + 1, src['AN-PAC-party'][1] + 1 + hh(val('AN-PAC-others')))
    nodes['AN_PAC'] = (XRI, an_pac_y - 2, max(dstpos['AN-EMP-company_pac'][1], src['AN-PAC-others'][1]) + 2)

    H = int(max(centre_bottom, nodes['PFA'][2] + 70, nodes['AN_CORP'][2] + 50, nodes['NV_CORP'][2] + 50) + (380 if allv else 366))
    A(f'<svg xmlns="http://www.w3.org/2000/svg" id="flow" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family=\'{FONT}\' role="img" aria-label="Flow chart: money on record from Nvidia\'s side and from Anthropic\'s side to politicians">')
    if allv:
        A('<defs><pattern id="hatchG" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#faf9f5"/><rect width="3.2" height="8" fill="%s" opacity="0.6"/></pattern>'
          '<pattern id="hatchD" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#faf9f5"/><rect width="3.2" height="8" fill="%s" opacity="0.6"/></pattern></defs>' % (PFA_GRAY, INK2))
    A('<defs><pattern id="hatchB" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#faf9f5"/><rect width="3.2" height="8" fill="%s" opacity="0.6"/></pattern></defs>' % BLUE)
    A(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    A(f'<text x="{W / 2}" y="46" text-anchor="middle" font-size="36" font-family="{SERIF}" font-weight="650" fill="{INK}">{"Money on record to politicians, and the ads beside it: Nvidia’s side and Anthropic’s side" if allv else "Money on record to politicians: Nvidia’s side and Anthropic’s side"}</text>')
    A(f'<text x="{W / 2}" y="78" text-anchor="middle" font-size="17.5" fill="{INK2}">Filings and the companies’ own announcements; gifts dated Jan. 1, 2025 on. Each ribbon’s width is proportional to its dollars. A person’s gift is that person’s own money.{" No politician received an ad." if allv else ""}</text>')
    kx = W / 2 - (690 if allv else 520)
    A(f'<text x="{kx - 8}" y="112" font-size="15" fill="{INK2}">Ribbon width:</text>')
    A(f'<rect x="{kx + 98}" y="{112 - 5 - 5}" width="46" height="10" fill="{GRAY}" opacity="0.6"/><text x="{kx + 152}" y="112" font-size="15" fill="{INK2}">$1 million</text>')
    A(f'<rect x="{kx + 246}" y="{112 - 5 - 25}" width="46" height="50" fill="{GRAY}" opacity="0.6"/><text x="{kx + 300}" y="112" font-size="15" fill="{INK2}">$5 million</text>')
    A(f'<rect x="{kx + 392}" y="100" width="46" height="14" fill="url(#hatchB)" stroke="{BLUE}" stroke-width="1" stroke-dasharray="5 3"/><text x="{kx + 446}" y="112" font-size="15" fill="{INK2}">reported in the press, on no filing</text>')
    A(f'<rect x="{kx + 700}" y="100" width="46" height="14" fill="{ORANGE}" fill-opacity="0.13" stroke="{ORANGE}" stroke-width="1.6" stroke-dasharray="5 3"/><text x="{kx + 754}" y="112" font-size="15" fill="{INK2}">announced; the giver says not for any candidate’s election</text>')
    if allv:
        A(f'<rect x="{kx + 1180}" y="100" width="46" height="14" fill="{PFA_GRAY}" fill-opacity="0.42"/><text x="{kx + 1234}" y="112" font-size="15" fill="{INK2}">gray: counted on neither side</text>')
        A(f'<rect x="{kx + 1180}" y="122" width="46" height="14" fill="url(#hatchG)" stroke="{PFA_GRAY}" stroke-width="1.2" stroke-dasharray="6 4"/><text x="{kx + 1234}" y="134" font-size="15" fill="{INK2}">hatched gray: ads against; TV time ordered, no invoice found</text>')
    A(f'<text x="{XLO + NW}" y="162" text-anchor="end" font-size="21" font-weight="700" fill="{INK}">NVIDIA’S SIDE</text><rect x="{XLO + NW + 10}" y="146" width="34" height="16" rx="3" fill="{BLUE}"/>')
    A(f'<text x="{XRO}" y="162" font-size="21" font-weight="700" fill="{INK}">ANTHROPIC’S SIDE</text><rect x="{XRO - 44}" y="146" width="34" height="16" rx="3" fill="{ORANGE}"/>')
    A(f'<text x="{CX}" y="162" text-anchor="middle" font-size="21" font-weight="700" fill="{INK}">WHO RECEIVED IT</text>')
    if LOB:      # what each company paid for lobbying, said before the lobbyists' own gifts (a reader took those gifts for the lobbying bill)
        lob_yrs = [y_ for y_ in ('2025', '2026') if f'NV-LOBBYING-{y_}' in E and f'AN-LOBBYING-{y_}' in E]
        assert lob_yrs == ['2025', '2026']
        for side, who, x, anc in (('NV', 'Nvidia', 48, 'start'), ('AN', 'Anthropic', W - 48, 'end')):
            paid = sum((val(f'{side}-LOBBYING-{y_}') for y_ in lob_yrs), D(0))
            A(f'<text x="{x}" y="188" text-anchor="{anc}" font-size="16" font-weight="700" fill="{INK}">{who} paid {usd(paid)} for lobbying, Jan. 2025 to Sept. 2026</text>')
            A(f'<text x="{x}" y="207" text-anchor="{anc}" font-size="15" fill="{INK2}">to lobbyists and staff, not to politicians: not drawn as a ribbon</text>')

    def ribbon(i, x0, a, x1, b, color, op=0.42, extra='', hatch_id=None):
        (a0, a1), (b0, b1) = a, b
        xm = (x0 + x1) / 2
        d = f'M{x0:.1f},{a0:.1f} C{xm:.1f},{a0:.1f} {xm:.1f},{b0:.1f} {x1:.1f},{b0:.1f} L{x1:.1f},{b1:.1f} C{xm:.1f},{b1:.1f} {xm:.1f},{a1:.1f} {x0:.1f},{a1:.1f} Z'
        hatch = E[i]['kind'] == 'REPORTED'
        ann = E[i]['kind'] == 'ANNOUNCED'
        fill = 'url(#hatchB)' if hatch else color
        if hatch_id:
            hatch, fill = True, f'url(#{hatch_id})'
        st = f' stroke="{color}" stroke-width="{1.6 if ann else 1.2}" stroke-dasharray="6 4"' if (hatch or ann) else ''
        A(f'<path class="rb" d="{d}" fill="{fill}" fill-opacity="{1 if hatch else (0.13 if ann else op)}"{st} data-tip="{tip(i, extra)}"><title>{tip(i, extra)}</title></path>')

    for key, (y0, top, bot, tl, tr, title, L, R, G) in cbox.items():
        for i in L:
            if val(i) > 0:
                ribbon(i, (XLI if E[i]['src'] == 'NV_PAC' else XLO) + NW, src[i], CX - NW - 2, pos[i], BLUE)
        for i in R:
            if val(i) > 0:
                ribbon(i, XRI if E[i]['src'] == 'AN_PAC' else XRO, src[i], CX + NW + 2, pos[i], ORANGE)
        for i in G:
            if allv:
                own_tv = i.startswith('PFA-OWN-ADS')
                ribbon(i, XRI if own_tv else XCM, src[i], CX + NW + 2, pos[i], PFA_GRAY if own_tv else INK2, op=(0.55 if own_tv else 0.45), hatch_id={'ADS-AGAINST': 'hatchD', 'PFA-OWN-ADS-ORDERED': 'hatchG'}.get(i))
            else:
                ribbon(i, XRI, src[i], CX + NW + 2, pos[i], PFA_GRAY, op=0.30)
    if allv:
        ribbon('PFA-COMMITTEES', XRI, src['PFA-COMMITTEES'], XCM + NW, dstpos['PFA-COMMITTEES'], PFA_GRAY, op=0.30)
        ribbon('AN-EMP-super_pfa7', XRO, src['AN-EMP-super_pfa7'], XCM + NW, dstpos['AN-EMP-super_pfa7'], ORANGE)
    ribbon('NV-EMP-company_pac', XLO + NW, src['NV-EMP-company_pac'], XLI, dstpos['NV-EMP-company_pac'], BLUE)
    ribbon('AN-EMP-company_pac', XRO, src['AN-EMP-company_pac'], XRI + NW, dstpos['AN-EMP-company_pac'], ORANGE)
    ribbon('AN-CORP-PFA', XRO, src['AN-CORP-PFA'], XRI + NW, dstpos['AN-CORP-PFA'], ORANGE)

    def bar(x, y0, y1, color):
        A(f'<rect x="{x}" y="{y0:.1f}" width="{NW}" height="{max(y1 - y0, 3):.1f}" rx="3" fill="{color}"/>')

    for k, col in (('NV_LOB', BLUE), ('NV_EMP', BLUE), ('NV_CORP', BLUE), ('AN_LOB', ORANGE), ('AN_EMP', ORANGE), ('AN_CORP', ORANGE)):
        x, a, b = nodes[k]
        if b > a:
            bar(x, a + 19, b, col)
    for k, col in (('NV_PAC', BLUE), ('AN_PAC', ORANGE), ('PFA', PFA_GRAY)) + ((('COM', PFA_GRAY),) if allv else ()):
        x, a, b = nodes[k]
        bar(x, a, b, col)

    for key, (y0, top, bot, tl, tr, title, L, R, G) in cbox.items():
        hl = max((pos[i][1] for i in L if val(i) > 0), default=top) - top
        hr = max((pos[i][1] for i in R if val(i) > 0), default=top) - top
        none = 'none found' if key in ('PRES', 'STATE') else '$0'

        def tot(ids, t):
            rec = sum((val(i) for i in ids if E[i]['kind'] != 'REPORTED'), D(0))
            if t > 0 and rec != t:
                return f'{usd(rec)} filed; {usd(t - rec)} reported'
            return usd(t) if t > 0 else none
        A(f'<text x="{CX}" y="{y0 + 20:.1f}" text-anchor="middle" font-size="19" font-weight="700" fill="{INK}">{esc(title)}</text>')
        ltxt, rtxt = tot(L, tl) + (' *' if key == 'STATE' and tl == 0 else ''), tot(R, tr)
        if allv and G and not L and not R:            # advertising: gray, on neither side; nothing of the kind was found on Nvidia's side
            ltxt, rtxt = 'none found', usd(sum((val(i) for i in G), D(0)))
        A(f'<text x="{CX - 26}" y="{y0 + 43:.1f}" text-anchor="end" font-size="17.5" fill="{INK}" font-weight="600">{ltxt}</text>')
        A(f'<text x="{CX + 26}" y="{y0 + 43:.1f}" font-size="17.5" fill="{INK}" font-weight="600"{HALO_ALL if (allv and G and not L and not R) else ""}>{rtxt}</text>')
        if hl > 0:
            A(f'<rect x="{CX - NW - 1}" y="{top:.1f}" width="{NW}" height="{max(hl, 3):.1f}" rx="2" fill="{BLUE}"/>')
        if hr > 0:
            A(f'<rect x="{CX + 1}" y="{top:.1f}" width="{NW}" height="{max(hr, 3):.1f}" rx="2" fill="{ORANGE}"/>')
        for i in G:
            A(f'<rect x="{CX + 1}" y="{pos[i][0]:.1f}" width="{NW}" height="{pos[i][1] - pos[i][0]:.1f}" rx="2" fill="{INK2 if (allv and i.startswith("ADS-")) else PFA_GRAY}"/>')
            if allv and i in ('ADS-FOR-MEMBERS', 'ADS-FOR-CANDS'):      # each ribbon named inside itself
                words = E[i]['label'].replace('ads for ', 'for ')
                parts = [f'{usd(val(i))} {words}'.replace(' sitting members', ' members')] if i == 'ADS-FOR-MEMBERS' else [usd(val(i)), words.replace(' not in Congress', ''), 'not in Congress']
                xm, ym = (CX + NW + 2 + XCM) / 2, (pos[i][0] + pos[i][1] + src[i][0] + src[i][1]) / 4
                for n, t in enumerate(parts):
                    A(f'<text x="{xm:.1f}" y="{ym + 5 + 19 * (n - (len(parts) - 1) / 2):.1f}" text-anchor="middle" font-size="15" fill="{INK}">{esc(t)}</text>')
        A(f'<line x1="{CX}" y1="{y0 + 28:.1f}" x2="{CX}" y2="{max(bot, top + 6):.1f}" stroke="{BASE}" stroke-width="1"/>')
    if allv:
        A(f'<text x="{CX}" y="{cbox["ADS_FOR"][0] - 6:.1f}" text-anchor="middle" font-size="21" font-weight="700" fill="{INK}">ADVERTISING: NO POLITICIAN RECEIVED IT</text>')
    # Public First Action: its own body, in gray
    y0, top, bot = cbox[LAST_GRAY][0], cbox[LAST_GRAY][1], cbox[LAST_GRAY][2]
    lines = [f'Gray is counted on neither side: {usd(val("PFA-COMMITTEES"))} that Public First Action paid to seven political committees.',
             f'The group does not disclose its donors and says it has raised over {short(val("PFA-NOTE-raised"))}. Anthropic announced {usd(val("AN-CORP-PFA"))}',
             'for it and says that money cannot be used to influence the election of any candidate.',
             f'The seven committees also took {usd(val("AN-EMP-super_pfa7"))} from Anthropic employees, and they report',
             f'{usd(val("COMMITTEES-ADS"))} of ads for or against candidates for Congress.']
    if allv:
        sn = {r['key']: r['value'] for r in tsv(P / 'tables/spending_numbers.tsv')}
        sc = tsv(P / 'tables/spending_committees.tsv')
        pf = next(c for c in sc if c['committee_id'] == 'C00930503')
        n_ads = sum(1 for c in sc if c['passes_with_public_first_action'] == 'y' and D(c['ads_for_usd']) + D(c['ads_against_usd']) > 0)
        assert n_ads == 4 and len(sc) == 7 and sn['nvidia_side_committees_passing'] == '0', 'the typed words of the flow chart no longer fit the tables'
        lines = [f'Gray is counted on neither side. Public First Action names no donors and says it has raised over {short(val("PFA-NOTE-raised"))}.',
                 f'Anthropic announced {usd(val("AN-CORP-PFA"))} for it and says that money cannot be used',
                 'to influence the election of any candidate. No politician received an ad.',
                 'Four of the seven committees got half or more of their money from it; their ads from its first payment on are drawn.',
                 f'All seven report {usd(val("COMMITTEES-ADS"))} of ads. Public First, one of the seven, got {D(pf["share_lines_naming_anthropic_pct"]):.0f}% of its money',
                 f'from Anthropic employees and passed {usd(sn["public_first_to_two_committees"])} to two of the others.',
                 f'Its own TV buys under the names or district of Hawley, Banks and Mast: {usd(val("PFA-OWN-ADS-INVOICED"))} billed by invoice,',
                 f'{usd(val("PFA-OWN-ADS-ORDERED"))} more ordered with no invoice found (it may not all have run).']
    for n, t in enumerate(lines):
        A(f'<text x="{CX + NW + 1}" y="{bot + 24 + 19 * n:.1f}" text-anchor="end" font-size="15" fill="{INK2}">{esc(t)}</text>')

    def label(k, side, bold, sub):
        x, a, b = nodes[k]
        m = (a + 19 + b) / 2 if b > a else a + 30
        tx, anc = (x - 12, 'end') if side == 'L' else (x + NW + 12, 'start')
        y0 = m - 9 * (len(bold) + len(sub)) + 14
        for n, t in enumerate(bold):
            A(f'<text x="{tx}" y="{y0 + 21 * n:.1f}" text-anchor="{anc}" font-size="18" font-weight="700" fill="{INK}">{esc(t)}</text>')
        for n, t in enumerate(sub):
            A(f'<text x="{tx}" y="{y0 + 21 * len(bold) + 18 * n - 2:.1f}" text-anchor="{anc}" font-size="15" fill="{INK2}">{esc(t)}</text>')

    en, ea = E['NV-EMP-ALL'], E['AN-EMP-ALL']
    names_n = int(en['counts'].split(',')[1].split()[0])
    names_a = int(ea['counts'].split(',')[1].split()[0])
    lob_n = E['NV-LOB-members']['counts'].split(' by ')[-1]
    lob_a = E['AN-LOB-members']['counts'].split(' by ')[-1]
    if LOB:
        label('NV_LOB', 'L', ['Gifts by the lobbyists on', 'Nvidia’s lobbying reports'], [f'their own money; {lob_n},', 'nearly all at outside firms'] + ([] if allv else ['with other clients']))
    else:
        label('NV_LOB', 'L', ['Lobbyists named on', 'Nvidia’s lobbying reports'], [f'{lob_n}, nearly all at outside', 'firms with other clients'])
    label('NV_EMP', 'L', ['People who name Nvidia', 'as their employer'], [f'{names_n:,} names; their own money', f'all federal giving {usd(en["usd"])}'])
    if LOB:
        label('AN_LOB', 'R', ['Gifts by the lobbyists on', 'Anthropic’s lobbying reports'], [f'their own money; {lob_a},', 'nearly all at outside firms'] + ([] if allv else ['with other clients']))
    else:
        label('AN_LOB', 'R', ['Lobbyists named on', 'Anthropic’s lobbying reports'], [f'{lob_a}, nearly all at outside', 'firms with other clients'])
    label('AN_EMP', 'R', ['People who name Anthropic', 'as their employer'], [f'{names_a:,} names; their own money', f'all federal giving {usd(ea["usd"])}'])
    label('AN_CORP', 'R', ['Anthropic, the company'], ['its announcements and', 'its filed gifts'])
    label('NV_CORP', 'L', ['Nvidia, the company'], (['$1 million is on the inaugural', 'committee’s filing. The ballroom', 'figure is from a press report;', 'Nvidia confirms a gift, no amount.'] if pres_l else ['no payment to a political committee', 'found on any filing']))

    short_dst = {'members': 'to members', 'candidates': 'to candidates', 'party': 'to parties', 'company_pac': 'to its PAC', 'other': 'to other PACs',
                 'super_other': 'to other super PACs', 'super_pfa7': 'to the seven committees (below)'}

    def rl(i, x, anchor, text=None):
        if i not in src or val(i) <= 0:
            return
        t = text or (usd(val(i)) + ' ' + short_dst.get(i.split('-')[-1], ''))
        A(f'<text x="{x}" y="{src[i][0] - 4:.1f}" text-anchor="{anchor}" font-size="15" fill="{INK}" stroke="{PAPER}" stroke-width="4" stroke-linejoin="round" paint-order="stroke">{esc(t)}</text>')

    for i in nv_emp_ids:
        rl(i, XLO + NW + 8, 'start', (usd(val(i)) + ' to parties †') if i == 'NV-EMP-party' and 'NV-NOTE-rnc-20260624' in E else None)
    rl('NV-LOB-members', XLO + NW + 8, 'start', (usd(val('NV-LOB-members')) + ' in gifts') if LOB else None)
    for i in an_emp_ids:
        rl(i, XRO - 8, 'end')
    rl('AN-LOB-members', XRO - 8, 'end', (usd(val('AN-LOB-members')) + ' in gifts') if LOB else None)
    rl('AN-CORP-PFA', XRO - 8, 'end', usd(val('AN-CORP-PFA')) + ' announced for Public First Action')
    says = ['Anthropic says it cannot', 'be used to influence the', 'election of any candidate'] if allv else ['Anthropic says it cannot be used to', 'influence the election of any candidate']
    for n, t in enumerate(says):
        A(f'<text x="{XRO - 8}" y="{src["AN-CORP-PFA"][0] + 24 + 19 * n:.1f}" text-anchor="end" font-size="15" fill="{INK}">{t}</text>')
    for i in state_r:
        rl(i, XRO - 8, 'end', usd(val(i)) + ' to state-level politics')
    for i in pres_l:
        rl(i, XLO + NW + 8, 'start', usd(val(i)) + ' ' + E[i]['label'].replace('the 2025 inaugural committee', 'the inaugural committee'))
    for i in pres_r:
        rl(i, XRO - 8, 'end', usd(val(i)) + ' ' + E[i]['label'].replace('the 2025 inaugural committee', 'the inaugural committee'))

    x, a, b = nodes['NV_PAC']
    halo = f'stroke="{PAPER}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"'
    A(f'<text x="{x + NW + 10}" y="{a + 2:.1f}" font-size="16" font-weight="700" fill="{INK}" {halo}>Nvidia’s PAC</text>')
    for n, t in enumerate(('registered Aug. 27, 2026;', f'took in {usd(val("NV-NOTE-pac-receipts"))};', 'has given candidates $0')):
        A(f'<text x="{x + NW + 10}" y="{a + 21 + 18 * n:.1f}" font-size="15" fill="{INK2}" {halo}>{esc(t)}</text>')
    x, a, b = nodes['AN_PAC']
    A(f'<text x="{x + NW / 2}" y="{a - 27:.1f}" text-anchor="middle" font-size="16" font-weight="700" fill="{INK}">AnthroPAC</text>')
    A(f'<text x="{x + NW / 2}" y="{a - 9:.1f}" text-anchor="middle" font-size="15" fill="{INK2}">{usd(val("AN-PAC-members"))} to members, {usd(val("AN-PAC-party") + val("AN-PAC-others"))} elsewhere</text>')
    x, a, b = nodes['PFA']
    my = a + hh(val('PFA-COMMITTEES')) / 2
    A(f'<text x="{x - 14}" y="{my - 12:.1f}" text-anchor="end" font-size="16" font-weight="700" fill="{INK}">Public First Action</text>')
    pfa_words = [f'says it raised over {short(val("PFA-NOTE-raised"))};', 'names no donors', f'to seven committees: {usd(val("PFA-COMMITTEES"))}'] if allv else ['its own payments to', f'seven committees: {usd(val("PFA-COMMITTEES"))}']
    for n, t in enumerate(pfa_words):
        A(f'<text x="{x - 14}" y="{my + 8 + 19 * n:.1f}" text-anchor="end" font-size="15" fill="{INK}">{esc(t)}</text>')
    if allv:
        x, a, b = nodes['COM']
        A(f'<text x="{x + NW / 2}" y="{b + 22:.1f}" text-anchor="middle" font-size="16" font-weight="700" fill="{INK}" {halo}>Seven committees</text>')

    ly = H - (372 if allv else 328)
    A(f'<line x1="60" y1="{ly - 28}" x2="{W - 60}" y2="{ly - 28}" stroke="{GRID}" stroke-width="1"/>')
    A(f'<text x="{CX}" y="{ly + 4}" text-anchor="middle" font-size="19" font-weight="700" fill="{INK}">For comparison: what each company reported spending on lobbying</text>')
    A(f'<text x="{CX}" y="{ly + 26}" text-anchor="middle" font-size="15" fill="{INK2}">From its own quarterly lobbying reports. This is paid to lobbyists and staff, not to politicians. Public-relations firms are on no filing.</text>')
    yrs = [(y_, l_) for y_, l_ in (('2024', '2024 ‡'), ('2025', '2025'), ('2026', 'Jan.–Sept. 2026')) if f'NV-LOBBYING-{y_}' in E]
    for n, (yr, lab) in enumerate(yrs):
        yy = ly + 46 + n * 31
        vn, va = val(f'NV-LOBBYING-{yr}'), val(f'AN-LOBBYING-{yr}')
        A(f'<text x="{CX}" y="{yy + 15}" text-anchor="middle" font-size="16" fill="{INK}">{lab}</text>')
        wn, wa = float(vn / 20000), float(va / 20000)
        A(f'<path d="M{CX - 80},{yy} h{-wn + 4:.1f} a4,4 0 0 0 -4,4 v12 a4,4 0 0 0 4,4 h{wn - 4:.1f} Z" fill="{BLUE}" data-tip="{tip(f"NV-LOBBYING-{yr}")}"/>')
        A(f'<path d="M{CX + 80},{yy} h{wa - 4:.1f} a4,4 0 0 1 4,4 v12 a4,4 0 0 1 -4,4 h{-wa + 4:.1f} Z" fill="{ORANGE}" data-tip="{tip(f"AN-LOBBYING-{yr}")}"/>')
        A(f'<text x="{CX - 80 - wn - 8:.1f}" y="{yy + 15}" text-anchor="end" font-size="16" fill="{INK}">{usd(vn)}</text>')
        A(f'<text x="{CX + 80 + wa + 8:.1f}" y="{yy + 15}" font-size="16" fill="{INK}">{usd(va)}</text>')
    fy = H - (210 if allv else 166)
    notes = []
    mrows = tsv(P / 'tables/member_money_both_sides.tsv')
    jn = val('NV-EMP-members') - sum(D(r['n_employees']) for r in mrows)
    ja = val('AN-EMP-members') - sum(D(r['a_employees']) for r in mrows)
    notes.append(f'Sitting members: the totals include {usd(jn)} (Nvidia) and {usd(ja)} (Anthropic) that employees gave to joint committees shared by several members.')
    if state_r and not state_l:
        notes += STATE_LINES
    if 'NV-NOTE-rnc-20260624' in E:
        notes.append(f'† {usd(val("NV-NOTE-rnc-20260624"))} of Nvidia’s party money is two vice presidents’ gifts to the Republican National Committee on June 24, 2026.')
    if 'NV-LOBBYING-2024' in E:
        notes.append('‡ In 2024 Nvidia filed no lobbying report of its own; the figure is what its two outside firms reported being paid. Anthropic’s 2024 figure is from its own reports.')
    if any(E[i]['kind'] == 'REPORTED' for i in pres_l):
        notes.append('Hatched: the Washington Post reported on Oct. 15, 2026, from a donor list it obtained, that Nvidia committed $25 million to the ballroom (paid to a charity, the Trust for the National Mall). No filing shows the amount.')
    notes += EXTRA_NOTES
    if allv:
        notes.append('Ads: independent expenditures (ads, mail, texts, canvassing) on the committees’ own FEC reports; counted for a committee that got half or more of its receipts from Public First Action, from its first receipt from it on.')
        notes.append(f'Public First Action’s own TV buys: gross orders and invoices in stations’ files at the FCC under the names or district of Hawley, Banks and Mast, on no FEC filing; read for these three only; orders without an invoice may not all have run. Of {sn["committees_read"]} committees read, none gets half its money from Nvidia’s side.')
    notes.append('Sources: Federal Election Commission filings received to Dec. 9, 2026 (gifts on lines that name the company as the giver’s employer, refunds taken out; each company PAC’s own reports; the inaugural committee’s Form 13);')
    notes.append('lobbyists’ own contribution reports (LD-203) through June 30, 2026; Anthropic’s and Public First Action’s announcements; the seven committees’ reports to Nov. 23–30, 2026; state and IRS filings as tabled in the Frontier Ledger; Senate lobbying reports.')
    for n, t in enumerate(notes):
        A(f'<text x="60" y="{fy + 18 * n}" font-size="13.5" fill="{INK2}">{esc(t)}</text>')
    A('</svg>')
    return '\n'.join(out), W, H


EXTRA_NOTES = []
STATE_NOTE = (P / 'report/state_note.txt').read_text(encoding='utf-8').strip()
_a, _b = STATE_NOTE.rsplit('. ', 1)           # two sentences, one line each: the note is too long for one line of a figure
STATE_LINES = [_a + '.', '   ' + _b]


# ------------------------------------------------------------------ figure C: member by member
def members_svg():
    rows = tsv(P / 'tables/member_money_both_sides.tsv')
    for r in rows:
        for c in ('a_employees', 'a_pac', 'a_lobbyists', 'a_direct', 'n_employees', 'n_pac', 'n_lobbyists', 'n_direct'):
            r[c] = D(r[c])
    by = {r['member_key']: r for r in rows}
    quoted = [by[k] for k in ('hawley', 'banks', 'mast')]
    topa = sorted(rows, key=lambda r: -r['a_direct'])[:20]
    # each block is its own true ranking: a member who stands in two blocks is printed in both (the owner's correction of
    # Dec. 18, 2026; the record of his words is in ROUNDS.md, round 8)
    topn = sorted(rows, key=lambda r: -r['n_direct'])[:10]
    blocks = [('The three members the article quotes against Nvidia', quoted),
              ('The 20 members who received the most from Anthropic’s side', topa),
              ('The 10 members who received the most from Nvidia’s side', topn)]
    W, CX, HALF, RH = 1800, 900, 150, 30
    mx = max(r['a_direct'] for r in rows)
    SC = float(mx) / 640.0                         # dollars per pixel, both directions
    H = 160 + sum(52 + RH * len(b) for _, b in blocks) + 130
    o = []
    A = o.append
    A(f'<svg xmlns="http://www.w3.org/2000/svg" id="members" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family=\'{FONT}\' role="img" aria-label="Gifts to members of Congress from each side">')
    A(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    A(f'<text x="{CX}" y="44" text-anchor="middle" font-size="36" font-family="{SERIF}" font-weight="650" fill="{INK}">Politician by politician: gifts to members’ own committees since Jan. 1, 2025</text>')
    A(f'<text x="{CX}" y="74" text-anchor="middle" font-size="17" fill="{INK2}">Both sides counted by the same rules. One scale in both directions. The figure at each bar’s end is that side’s total for the member.</text>')
    lg = 108
    items = [(BLUE, 'Nvidia: employees'), (BLUE_L, 'Nvidia: lobbyists on its reports'), (ORANGE, 'Anthropic: employees'), (ORANGE_D, 'Anthropic: its PAC'), (ORANGE_L, 'Anthropic: lobbyists on its reports')]
    x = 190
    for col, name in items:
        A(f'<rect x="{x}" y="{lg - 13}" width="16" height="16" rx="3" fill="{col}"/><text x="{x + 23}" y="{lg}" font-size="15.5" fill="{INK}">{esc(name)}</text>')
        x += 46 + 8.6 * len(name)
    A(f'<text x="{x}" y="{lg}" font-size="15.5" fill="{INK2}">(Nvidia’s PAC has given $0)</text>')
    A(f'<text x="{CX - HALF}" y="146" text-anchor="end" font-size="17" font-weight="700" fill="{INK}">← from Nvidia’s side</text>')
    A(f'<text x="{CX + HALF}" y="146" font-size="17" font-weight="700" fill="{INK}">from Anthropic’s side →</text>')
    y = 160
    for title, block in blocks:
        A(f'<text x="{CX}" y="{y + 22}" text-anchor="middle" font-size="18" font-weight="700" fill="{INK}">{esc(title)}</text>')
        y += 40
        for r in block:
            cy = y + RH / 2
            A(f'<text x="{CX}" y="{cy + 5:.1f}" text-anchor="middle" font-size="15.5" fill="{INK}">{esc(r["name"])} ({r["party"]}-{r["state"]})</text>')
            # Nvidia side, leftward
            xx = CX - HALF
            for v, col, nm in ((r['n_employees'], BLUE, 'employees'), (r['n_lobbyists'], BLUE_L, 'named lobbyists')):
                w = float(v) / SC
                if w > 0:
                    w = max(w, 1.5)
                    t = esc(f"{r['name']}: {usd(v, True)} from Nvidia {nm}")
                    A(f'<rect x="{xx - w:.1f}" y="{cy - 9:.1f}" width="{w:.1f}" height="18" rx="2" fill="{col}" data-tip="{t}"><title>{t}</title></rect>')
                    xx -= w + 2
            A(f'<text x="{xx - 6:.1f}" y="{cy + 5:.1f}" text-anchor="end" font-size="15" fill="{INK}">{usd(r["n_direct"])}</text>')
            xx = CX + HALF
            for v, col, nm in ((r['a_employees'], ORANGE, 'employees'), (r['a_pac'], ORANGE_D, 'PAC'), (r['a_lobbyists'], ORANGE_L, 'named lobbyists')):
                w = float(v) / SC
                if w > 0:
                    w = max(w, 1.5)
                    t = esc(f"{r['name']}: {usd(v, True)} from Anthropic {nm}")
                    A(f'<rect x="{xx:.1f}" y="{cy - 9:.1f}" width="{w:.1f}" height="18" rx="2" fill="{col}" data-tip="{t}"><title>{t}</title></rect>')
                    xx += w + 2
            A(f'<text x="{xx + 6:.1f}" y="{cy + 5:.1f}" font-size="15" fill="{INK}">{usd(r["a_direct"])}</text>')
            y += RH
        y += 12
    tn = sum(r['n_direct'] for r in rows)
    ta = sum(r['a_direct'] for r in rows)
    A(f'<text x="{CX}" y="{y + 26}" text-anchor="middle" font-size="17" font-weight="600" fill="{INK}">All 533 members: {usd(tn)} from Nvidia’s side, {usd(ta)} from Anthropic’s side. {sum(1 for r in rows if r["a_direct"] >= 50000)} members received $50,000 or more from Anthropic’s side; none did from Nvidia’s (largest {usd(max(r["n_direct"] for r in rows))}).</text>')
    jn = val('NV-EMP-members') - sum(r['n_employees'] for r in rows)
    ja = val('AN-EMP-members') - sum(r['a_employees'] for r in rows)
    A(f'<text x="{CX}" y="{y + 48}" text-anchor="middle" font-size="14.5" fill="{INK2}">Not in any member’s row: {usd(jn)} (Nvidia) and {usd(ja)} (Anthropic) that employees gave to joint committees shared by several members.</text>')
    A(f'<text x="{CX}" y="{y + 74}" text-anchor="middle" font-size="13.5" fill="{INK2}">Source: Federal Election Commission filings received to Dec. 9, 2026, and lobbyists’ contribution reports (LD-203) to June 30, 2026, counted by the same rules for both companies;</text>')
    A(f'<text x="{CX}" y="{y + 92}" text-anchor="middle" font-size="13.5" fill="{INK2}">roster of Nov. 26, 2026. Employees are people who name the company as employer on the filing line.</text>')
    A('</svg>')
    return '\n'.join(o), W, H


# ------------------------------------------------------------------ figure C2: member by member, gifts and ads
ADS_FOR, ADS_OWN = '#4a4843', '#77736a'         # ads for a candidate filed with the FEC; Public First Action's own advertising


def members_all_svg():
    """The members figure with the advertising drawn into the bars (the owner's request of Dec. 18, 2026): the same
    drawing as members.svg; beside the gifts, as segments in their own tones, the ads for a candidate by committees that
    pass the rule of tables/spending_committees.tsv and Public First Action's own advertising; candidates who are not
    members in a block of their own; ads against a candidate apart. Every number from tables/member_money_both_sides.tsv
    and tables/spending_*.tsv. No figure adds gifts and ads into one number."""
    rows = tsv(P / 'tables/member_money_both_sides.tsv')
    for r in rows:
        for c in ('a_employees', 'a_pac', 'a_lobbyists', 'a_direct', 'n_employees', 'n_pac', 'n_lobbyists', 'n_direct'):
            r[c] = D(r[c])
    pol = tsv(P / 'tables/spending_politicians.tsv')
    num = {r['key']: r['value'] for r in tsv(P / 'tables/spending_numbers.tsv')}
    com = tsv(P / 'tables/spending_committees.tsv')
    n_ads = sum(1 for c in com if c['passes_with_public_first_action'] == 'y' and D(c['ads_for_usd']) + D(c['ads_against_usd']) > 0)
    assert all(D(c['share_public_first_action_pct']) >= 50 for c in com if c['passes_with_public_first_action'] == 'y' and D(c['ads_for_usd']) + D(c['ads_against_usd']) > 0), 'a committee with counted ads is under half from Public First Action alone'
    assert num['nvidia_side_committees_passing'] == '0', 'a committee passes on Nvidia’s side: the figure has no place for its ads'
    pk = {q['member_key']: q for q in pol if q['member_key']}
    for r in rows:
        q = pk.get(r['member_key'])
        r['ads_for'] = D(q['ads_for_counted_usd']) if q else D(0)
        r['own_inv'] = D(q['issue_ad_station_invoices_usd']) if q else D(0)
        r['own_ord'] = D(q['issue_ad_station_orders_without_invoice_usd']) if q else D(0)
        r['own'] = r['own_inv'] + r['own_ord']
        r['label'] = f"{r['name']} ({r['party']}-{r['state']})"
        r['tot'] = r['a_direct'] + r['ads_for'] + r['own']
        r['rank'] = r['a_direct'] + r['ads_for'] + r['own_inv']      # TV time on order only is drawn, not ranked
    cands = []
    for q in pol:
        if q['member_key'] or D(q['ads_for_counted_usd']) <= 0:
            continue
        g = D(q['gifts_anthropic_side_usd'])
        cands.append(dict(name=q['name'], label=f"{q['name']} ({q['role'].replace('candidate, ', '')})", a_employees=g, a_pac=D(0), a_lobbyists=D(0), a_direct=g,
                          n_employees=D(q['gifts_nvidia_side_usd']), n_lobbyists=D(0), n_direct=D(q['gifts_nvidia_side_usd']), ads_for=D(q['ads_for_counted_usd']), own=D(0), own_inv=D(0), own_ord=D(0),
                          tot=g + D(q['ads_for_counted_usd'])))
    cands.sort(key=lambda r: -r['tot'])
    against = sorted(((D(q['ads_against_counted_usd']), q) for q in pol if D(q['ads_against_counted_usd']) > 0), key=lambda t: -t[0])
    by = {r['member_key']: r for r in rows}
    quoted = [by[k] for k in ('hawley', 'banks', 'mast')]
    topa = sorted(rows, key=lambda r: -r['rank'])[:20]
    topn = sorted(rows, key=lambda r: -r['n_direct'])[:10]
    blocks = [('The three members the article quotes against Nvidia', quoted),
              ('The 20 members ranked by gifts from Anthropic’s side and the ads drawn beside them', topa),
              (f'Candidates who are not members: the {len(cands)} with ads for them', cands),
              ('The 10 members who received the most from Nvidia’s side', topn)]
    W, CX, HALF, RH, BAR = 1800, 610, 170, 29, 600
    MID = W / 2
    drawn = [r for _, b in blocks for r in b]
    tops = sorted({r['name']: r['tot'] for r in drawn}.values(), reverse=True)
    SC = float(tops[1]) / BAR                     # dollars per pixel: the second-longest bar fills the width; the longest is cut and marked
    cut_name = next(r['name'] for r in drawn if r['tot'] == tops[0])
    cut_times = float(tops[0]) / float(tops[1])
    next_name = next(r['name'] for r in drawn if r['tot'] == tops[1])
    assert max(float(v) for _, q in against for v in [D(q['ads_against_counted_usd'])]) / SC <= BAR + 1, 'an ads-against bar is longer than the scale'
    H = 224 + sum(52 + RH * len(b) for _, b in blocks) + 52 + RH * len(against) + 264
    o = []
    A = o.append
    A(f'<svg xmlns="http://www.w3.org/2000/svg" id="members_all" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family=\'{FONT}\' role="img" aria-label="Gifts to politicians from each side, and the advertising beside them">')
    A(f'<defs><pattern id="hatchA" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="{PAPER}"/><rect width="2.6" height="7" fill="{ADS_FOR}" opacity="0.55"/></pattern>'
      f'<pattern id="hatchO" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)"><rect width="6" height="6" fill="{PAPER}"/><rect width="2.6" height="6" fill="{ADS_OWN}"/></pattern></defs>')
    A(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    A(f'<text x="{MID}" y="44" text-anchor="middle" font-size="36" font-family="{SERIF}" font-weight="650" fill="{INK}">Politician by politician: gifts since Jan. 1, 2025, and the ads beside them</text>')
    A(f'<text x="{MID}" y="74" text-anchor="middle" font-size="17" fill="{INK2}">Both sides counted by the same rules. One scale in both directions. A gift went to the politician’s committee; an ad is the spending of the group that bought it.</text>')
    lg = 108
    items = [(BLUE, 'Nvidia employees'), (BLUE_L, 'lobbyists on Nvidia’s reports'), (ORANGE, 'Anthropic employees'), (ORANGE_D, 'Anthropic’s PAC'), (ORANGE_L, 'lobbyists on Anthropic’s reports')]
    x = 300
    A(f'<text x="{x - 14}" y="{lg}" text-anchor="end" font-size="15.5" font-weight="700" fill="{INK}">Gifts by:</text>')
    for col, name in items:
        A(f'<rect x="{x}" y="{lg - 13}" width="16" height="16" rx="3" fill="{col}"/><text x="{x + 23}" y="{lg}" font-size="15.5" fill="{INK}">{esc(name)}</text>')
        x += 46 + 8.6 * len(name)
    A(f'<text x="{x}" y="{lg}" font-size="15.5" fill="{INK2}">(Nvidia’s PAC has given $0)</text>')
    rows2 = [[(ADS_FOR, None, f'ads for the candidate, on the FEC reports of {n_ads} committees that got half or more of their money from Public First Action'),
              ('url(#hatchA)', ADS_FOR, 'ads against a candidate, by the same committees')],
             [(ADS_OWN, None, 'Public First Action’s own TV buys, on no FEC filing: billed by invoice'), ('url(#hatchO)', ADS_OWN, 'more ordered, no invoice found (it may not all have run)')]]
    for n, items2 in enumerate(rows2):
        lg2 = 138 + 28 * n
        x = (W - sum(46 + 7.55 * len(name) for _, _, name in items2)) / 2
        for col, stroke, name in items2:
            st = f' stroke="{stroke}" stroke-width="1"' if stroke else ''
            A(f'<rect x="{x:.0f}" y="{lg2 - 13}" width="16" height="16" rx="3" fill="{col}"{st}/><text x="{x + 23:.0f}" y="{lg2}" font-size="15.5" fill="{INK}">{esc(name)}</text>')
            x += 46 + 7.55 * len(name)
    A(f'<text x="{CX - HALF}" y="206" text-anchor="end" font-size="17" font-weight="700" fill="{INK}">← from Nvidia’s side</text>')
    A(f'<text x="{CX + HALF}" y="206" font-size="17" font-weight="700" fill="{INK}">from Anthropic’s side, and the ads →</text>')
    y = 220
    for title, block in blocks:
        A(f'<text x="{MID}" y="{y + 22}" text-anchor="middle" font-size="18" font-weight="700" fill="{INK}">{esc(title)}</text>')
        y += 40
        for r in block:
            cy = y + RH / 2
            A(f'<text x="{CX}" y="{cy + 5:.1f}" text-anchor="middle" font-size="15.5" fill="{INK}">{esc(r["label"])}</text>')
            xx = CX - HALF
            for v, col, nm in ((r['n_employees'], BLUE, 'employees'), (r['n_lobbyists'], BLUE_L, 'named lobbyists')):
                w = float(v) / SC
                if w > 0:
                    w = max(w, 1.5)
                    t = esc(f"{r['name']}: {usd(v, True)} from Nvidia {nm}")
                    A(f'<rect x="{xx - w:.1f}" y="{cy - 9:.1f}" width="{w:.1f}" height="18" rx="2" fill="{col}" data-tip="{t}"><title>{t}</title></rect>')
                    xx -= w + 2
            A(f'<text x="{xx - 6:.1f}" y="{cy + 5:.1f}" text-anchor="end" font-size="15" fill="{INK}">{usd(r["n_direct"])}</text>')
            xx, x0, cut = CX + HALF, CX + HALF, False
            for v, col, nm in ((r['a_employees'], ORANGE, 'gifts from Anthropic employees'), (r['a_pac'], ORANGE_D, 'gifts from Anthropic’s PAC'), (r['a_lobbyists'], ORANGE_L, 'gifts from lobbyists on Anthropic’s reports'),
                               (r['ads_for'], ADS_FOR, 'ads for the candidate by committees that got half or more of their money from Public First Action (not money received)'),
                               (r['own_inv'], ADS_OWN, 'Public First Action’s own TV buy, billed by station invoice (not money received)'),
                               (r['own_ord'], 'url(#hatchO)', 'Public First Action’s own TV buy, ordered with no invoice in the files read (not money received)')):
                w = float(v) / SC
                if w > 0:
                    w = max(w, 1.5)
                    if xx + w > x0 + BAR + 36:
                        w, cut = x0 + BAR + 36 - xx, True
                    t = esc(f"{r['name']}: {usd(v, True)} {nm}")
                    st = f' stroke="{ADS_OWN}" stroke-width="1"' if col.startswith('url') else ''
                    A(f'<rect x="{xx:.1f}" y="{cy - 9:.1f}" width="{w:.1f}" height="18" rx="2" fill="{col}"{st} data-tip="{t}"><title>{t}</title></rect>')
                    xx += w + 2
            if cut:                                   # the mark of a cut bar: two slanted gaps near its end
                for k in (0, 9):
                    A(f'<path d="M{xx - 30 + k:.1f},{cy + 12:.1f} l8,-24" stroke="{PAPER}" stroke-width="4"/>')
            parts = [usd(r['a_direct'])] if not (r['ads_for'] or r['own']) else [f"gifts {usd(r['a_direct'])}"]
            if r['ads_for']:
                parts.append(f"ads {usd(r['ads_for'])}")
            if r['own']:
                parts.append(f"Public First Action’s TV buys: {usd(r['own_inv'])} billed; {usd(r['own_ord'])} more ordered, no invoice found")
            A(f'<text x="{xx + 6:.1f}" y="{cy + 5:.1f}" font-size="15" fill="{INK}">{esc(" · ".join(parts))}</text>')
            y += RH
        y += 12
    A(f'<text x="{MID}" y="{y + 22}" text-anchor="middle" font-size="18" font-weight="700" fill="{INK}">Ads against a candidate, by the same committees</text>')
    y += 40
    for v, q in against:
        cy = y + RH / 2
        lab = f"{q['name']} ({q['role'].replace('candidate, ', '')})" if not q['member_key'] else f"{q['name']} ({q['role'].split(', ')[1]})"
        A(f'<text x="{CX}" y="{cy + 5:.1f}" text-anchor="middle" font-size="15.5" fill="{INK}">{esc(lab)}</text>')
        w = max(float(v) / SC, 1.5)
        t = esc(f"{q['name']}: {usd(v, True)} of ads against, by committees that got half or more of their money from Public First Action")
        A(f'<rect x="{CX + HALF:.1f}" y="{cy - 9:.1f}" width="{w:.1f}" height="18" rx="2" fill="url(#hatchA)" stroke="{ADS_FOR}" stroke-width="1" data-tip="{t}"><title>{t}</title></rect>')
        A(f'<text x="{CX + HALF + w + 8:.1f}" y="{cy + 5:.1f}" font-size="15" fill="{INK}">{usd(v)} against</text>')
        y += RH
    y += 12
    tn = sum(r['n_direct'] for r in rows)
    ta = sum(r['a_direct'] for r in rows)
    n50a, n50n = sum(1 for r in rows if r['a_direct'] >= 50000), sum(1 for r in rows if r['n_direct'] >= 50000)
    assert n50n == 0, 'the foot says in typed words that no member received $50,000 or more from Nvidia’s side'
    A(f'<text x="{MID}" y="{y + 26}" text-anchor="middle" font-size="17" font-weight="600" fill="{INK}">Gifts to all 533 members: {usd(tn)} from Nvidia’s side, {usd(ta)} from Anthropic’s side. {n50a} members received $50,000 or more from Anthropic’s side; none did from Nvidia’s (largest {usd(max(r["n_direct"] for r in rows))}).</text>')
    A(f'<text x="{MID}" y="{y + 50}" text-anchor="middle" font-size="17" font-weight="600" fill="{INK}">Ads by the {n_ads} committees: {usd(num["ads_for_counted_total"])} for candidates, {usd(num["ads_against_counted_total"])} against.</text>')
    jn = val('NV-EMP-members') - sum(r['n_employees'] for r in rows)
    ja = val('AN-EMP-members') - sum(r['a_employees'] for r in rows)
    foot = ['Anthropic announced $40 million to Public First Action, which names no donors, and says that money cannot be used to influence the election of any candidate. No politician received an ad.',
            f'Ads: independent expenditures (ads, mail, texts, canvassing) on the committees’ FEC reports, from each one’s first receipt from Public First Action on. Of {num["committees_read"]} committees read, none gets half its money from Nvidia’s side.',
            'Public First Action’s own TV buys: gross amounts in stations’ files at the FCC under the member’s name or district, read for these three members only. Hatched: ordered, with no invoice found. Other markets, cable, radio, streaming and Meta were not read.',
            f'{cut_name}’s bar is cut: to scale it would be {cut_times:.1f} times as long as {next_name}’s, the next longest. Members are ranked by gifts, ads for them and billed TV buys; time on order only is drawn, not ranked.',
            f'Not in any member’s row: {usd(jn)} (Nvidia) and {usd(ja)} (Anthropic) that employees gave to joint committees shared by several members. Employees are people who name the company as employer on the filing line.',
            'Candidates who are not members: gifts on such lines only. Public First Action’s July 2026 campaign also featured Sens. Cotton and Moody and Rep. Donalds; their stations’ files were not read, so no buy is drawn for them.',
            'Source: Federal Election Commission filings received to Dec. 9, 2026, and lobbyists’ contribution reports (LD-203) to June 30, 2026, counted by the same rules for both companies; roster of Nov. 26, 2026.']
    for n, t in enumerate(foot):
        A(f'<text x="{MID}" y="{y + 78 + 22 * n}" text-anchor="middle" font-size="14.5" fill="{INK2}">{esc(t)}</text>')
    A('</svg>')
    return '\n'.join(o), W, H


# ------------------------------------------------------------------ figure E: who paid for which ad
def ads_svg():
    """The advertising in a figure of its own (the owner, Dec. 18, 2026, on the members figure with the ads in its bars:
    "much more difficult to understand than the first version ... that showed the bars going in different directions.
    cannot even tell who funded the nonelected folks. or the ads against."). One block a payer, named above its bars; one
    row a race; ads against a candidate run left, ads for a candidate run right, one scale. The chain from Anthropic's
    announcement to the committees is drawn once at the top. Every number from tables/spending_*.tsv and tables/flow_edges.tsv."""
    ads = tsv(P / 'tables/spending_ads_by_committee.tsv')
    com = {c['committee_id']: c for c in tsv(P / 'tables/spending_committees.tsv')}
    num = {r['key']: r['value'] for r in tsv(P / 'tables/spending_numbers.tsv')}
    iss = {r['member_key']: r for r in tsv(P / 'tables/spending_issue_ads.tsv')}
    mem = {r['member_key']: r for r in tsv(P / 'tables/member_money_both_sides.tsv')}
    assert num['nvidia_side_committees_passing'] == '0', 'a committee passes on Nvidia’s side: the figure says none was found'
    tag = {q['name']: ' (' + q['role'].split(', ')[1] + ')' for q in tsv(P / 'tables/spending_politicians.tsv') if q['member_key']}
    payers = {}
    for a in ads:
        v = D(a['counted_usd'])
        if v <= 0:
            continue
        pr = payers.setdefault(a['committee_id'], {})
        pr.setdefault(a['race'], dict(label=a['race_label'], f=[], a=[]))['f' if a['side'] == 'for' else 'a'].append((v, a['candidate']))
    order = sorted(payers, key=lambda c: -sum(v for r in payers[c].values() for v, _ in r['f'] + r['a']))
    for c in order:
        assert D(com[c]['share_public_first_action_pct']) >= 50, 'a payer drawn here is under half from Public First Action alone'
    assert len(order) == 4, 'the chain at the top says four committees'
    W, CX, HALF, RH, BAR = 1800, 560, 100, 30, 850
    top_v = max(v for c in order for r in payers[c].values() for v, _ in r['f'] + r['a'])
    SC = float(top_v) / BAR                       # dollars per pixel, both directions; nothing is cut
    FOR, OWN = INK2, GRAY
    o = ['', '']
    A = o.append
    A(f'<defs><pattern id="hatchX" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="7" height="7" fill="{PAPER}"/><rect width="2.8" height="7" fill="{FOR}" opacity="0.6"/></pattern>'
      f'<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="{INK2}"/></marker></defs>')
    A(f'<text x="{W / 2}" y="44" text-anchor="middle" font-size="36" font-family="{SERIF}" font-weight="650" fill="{INK}">Who paid for which ad: candidates for Congress since Jan. 1, 2025</text>')
    A(f'<text x="{W / 2}" y="75" text-anchor="middle" font-size="18" font-weight="650" fill="{INK}">Four committees that got most of their money from Public First Action: {usd(num["ads_for_counted_total"])} of ads for candidates, {usd(num["ads_against_counted_total"])} against. On Nvidia’s side: none found.</text>')
    # ---- the chain, once
    cy, bh = 140, 76
    boxes = [(60, 250, 'Anthropic', ['the company'], ORANGE), (640, 380, 'Public First Action', ['names no donors;', f'says it raised over {short(val("PFA-NOTE-raised"))}'], GRAY),
             (1330, 410, 'Four committees', ['each got half or more of its', 'money from Public First Action'], INK2)]
    for x, w, t, sub, col in boxes:
        A(f'<rect x="{x}" y="{cy - bh / 2}" width="{w}" height="{bh}" rx="6" fill="{PAPER}" stroke="{col}" stroke-width="2.5"/>')
        y0 = cy - 9 * len(sub) + 1
        A(f'<text x="{x + w / 2}" y="{y0}" text-anchor="middle" font-size="18" font-weight="700" fill="{INK}">{esc(t)}</text>')
        for n, t2 in enumerate(sub):
            A(f'<text x="{x + w / 2}" y="{y0 + 20 + 18 * n}" text-anchor="middle" font-size="15" fill="{INK2}">{esc(t2)}</text>')
    A(f'<line x1="316" y1="{cy}" x2="634" y2="{cy}" stroke="{ORANGE}" stroke-width="2.5" stroke-dasharray="7 5" marker-end="url(#arr)"/>')
    A(f'<text x="475" y="{cy - 12}" text-anchor="middle" font-size="16" font-weight="700" fill="{INK}">{usd(val("AN-CORP-PFA"))} announced</text>')
    A(f'<text x="475" y="{cy + 22}" text-anchor="middle" font-size="15" fill="{INK2}">Anthropic says it cannot be used to</text>')
    A(f'<text x="475" y="{cy + 41}" text-anchor="middle" font-size="15" fill="{INK2}">influence the election of any candidate</text>')
    A(f'<line x1="1026" y1="{cy}" x2="1324" y2="{cy}" stroke="{INK2}" stroke-width="2.5" marker-end="url(#arr)"/>')
    four = sum((D(com[c]['from_public_first_action_usd']) for c in order), D(0))
    A(f'<text x="1175" y="{cy - 12}" text-anchor="middle" font-size="16" font-weight="700" fill="{INK}">{usd(val("PFA-COMMITTEES"))} to seven committees</text>')
    A(f'<text x="1175" y="{cy + 22}" text-anchor="middle" font-size="15" fill="{INK2}">{usd(four)} of it to these four</text>')
    # ---- legend and the two directions
    lg = 232
    items = [(FOR, None, 'ads for a candidate'), ('url(#hatchX)', FOR, 'ads against a candidate'), (OWN, None, 'TV time billed by invoice'), (PAPER, OWN, 'TV time ordered, no invoice found')]
    x = (W - sum(46 + 8.6 * len(n_) for _, _, n_ in items)) / 2
    for col, stroke, name in items:
        st = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ''
        A(f'<rect x="{x:.0f}" y="{lg - 13}" width="16" height="16" rx="3" fill="{col}"{st}/><text x="{x + 23:.0f}" y="{lg}" font-size="15.5" fill="{INK}">{esc(name)}</text>')
        x += 46 + 8.6 * len(name)
    A(f'<text x="{CX - HALF}" y="270" text-anchor="end" font-size="17" font-weight="700" fill="{INK}">← ads against</text>')
    A(f'<text x="{CX}" y="270" text-anchor="middle" font-size="17" font-weight="700" fill="{INK}">the race</text>')
    A(f'<text x="{CX + HALF}" y="270" font-size="17" font-weight="700" fill="{INK}">ads for →</text>')
    y = 284

    def bar(v, cyy, side, col, stroke=None, x0=None):
        w = max(float(v) / SC, 1.5)
        xx = (CX + HALF if x0 is None else x0) if side == 'r' else CX - HALF - w
        st = f' stroke="{stroke}" stroke-width="1"' if stroke else ''
        A(f'<rect x="{xx:.1f}" y="{cyy - 9:.1f}" width="{w:.1f}" height="18" rx="2" fill="{col}"{st}/>')
        return xx, w

    for c in order:
        k = com[c]
        A(f'<line x1="60" y1="{y + 6}" x2="{W - 60}" y2="{y + 6}" stroke="{GRID}" stroke-width="1"/>')
        A(f'<text x="60" y="{y + 32}" font-size="19" font-weight="700" fill="{INK}">{esc(k["committee"])}</text>')
        A(f'<text x="{W - 60}" y="{y + 32}" text-anchor="end" font-size="15.5" fill="{INK2}">{usd(k["from_public_first_action_usd"])} from Public First Action, {D(k["share_public_first_action_pct"]):.0f}% of its money</text>')
        y += 46
        for race in sorted(payers[c], key=lambda r_: -sum(v for v, _ in payers[c][r_]['f'] + payers[c][r_]['a'])):
            r = payers[c][race]
            n = max(len(r['f']), len(r['a']), 1)
            A(f'<text x="{CX}" y="{y + RH / 2 + 5:.1f}" text-anchor="middle" font-size="15.5" fill="{INK}">{esc(r["label"])}</text>')
            for i, (v, name) in enumerate(sorted(r['f'], reverse=True)):
                cyy = y + RH * i + RH / 2
                xx, w = bar(v, cyy, 'r', FOR)
                A(f'<text x="{xx + w + 8:.1f}" y="{cyy + 5:.1f}" font-size="15.5" fill="{INK}">{esc(name + tag.get(name, ""))} <tspan font-weight="700">{usd(v)}</tspan></text>')
            for i, (v, name) in enumerate(sorted(r['a'], reverse=True)):
                cyy = y + RH * i + RH / 2
                xx, w = bar(v, cyy, 'l', 'url(#hatchX)', FOR)
                A(f'<text x="{xx - 8:.1f}" y="{cyy + 5:.1f}" text-anchor="end" font-size="15.5" fill="{INK}">{esc(name + tag.get(name, ""))} <tspan font-weight="700">{usd(v)}</tspan></text>')
            y += RH * n
        y += 12
    # ---- Public First Action's own TV time
    A(f'<line x1="60" y1="{y + 6}" x2="{W - 60}" y2="{y + 6}" stroke="{GRID}" stroke-width="1"/>')
    A(f'<text x="60" y="{y + 32}" font-size="19" font-weight="700" fill="{INK}">Public First Action itself</text>')
    A(f'<text x="{W - 60}" y="{y + 32}" text-anchor="end" font-size="15.5" fill="{INK2}">{usd(num["public_first_action_own_tv_three_members_invoiced"])} billed, {usd(num["public_first_action_own_tv_three_members_ordered_no_invoice"])} ordered; on no election filing</text>')
    A(f'<text x="{CX}" y="{y + 62}" text-anchor="middle" font-size="17" font-weight="700" fill="{INK}">the member</text>')
    A(f'<text x="{CX + HALF}" y="{y + 62}" font-size="17" font-weight="700" fill="{INK}">TV time bought under the member’s name or district →</text>')
    y += 76
    for mk in sorted(iss, key=lambda m_: -D(iss[m_]['tv_total_usd'])):
        r, m = iss[mk], mem[mk]
        cyy = y + RH / 2
        A(f'<text x="{CX}" y="{cyy + 5:.1f}" text-anchor="middle" font-size="15.5" fill="{INK}">{esc(m["name"])} ({m["party"]}-{m["state"]})</text>')
        xx, w = bar(D(r['tv_invoiced_usd']), cyy, 'r', OWN)
        xx2, w2 = bar(D(r['tv_ordered_no_invoice_usd']), cyy, 'r', PAPER, OWN, x0=xx + w + 2)
        A(f'<text x="{xx2 + w2 + 8:.1f}" y="{cyy + 5:.1f}" font-size="15.5" fill="{INK}"><tspan font-weight="700">{usd(r["tv_invoiced_usd"])}</tspan> billed · <tspan font-weight="700">{usd(r["tv_ordered_no_invoice_usd"])}</tspan> ordered</text>')
        y += RH
    y += 14
    A(f'<line x1="60" y1="{y}" x2="{W - 60}" y2="{y}" stroke="{GRID}" stroke-width="1"/>')
    foot = [f'Each block is one group that paid. One scale in both directions; the longest bar is {short(top_v)}. No politician received an ad. A name with a party and state is a sitting member.',
            'Ads: independent expenditures (ads, mail, texts, canvassing) on the committees’ own FEC reports, from each one’s first receipt from Public First Action on. The filings do not show whose money a given payment of Public First Action was.',
            f'Of {num["committees_read"]} committees read, none gets half its money from Nvidia’s side. TV time: gross amounts in stations’ files at the FCC, read for these three members only (the three the Times article quotes against Nvidia);',
            'the files give a label, not the ad’s words, so the picture does not say whether that time was for or against the member; time on order may not all have run.',
            'Sources: Federal Election Commission filings received to Dec. 9, 2026; stations’ political files at the FCC; Anthropic’s and Public First Action’s announcements.']
    for n, t in enumerate(foot):
        A(f'<text x="{W / 2}" y="{y + 28 + 21 * n}" text-anchor="middle" font-size="14.5" fill="{INK2}">{esc(t)}</text>')
    A('</svg>')
    H = int(y + 28 + 21 * (len(foot) - 1) + 30)
    o[0] = (f'<svg xmlns="http://www.w3.org/2000/svg" id="ads" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family=\'{FONT}\' role="img" '
            'aria-label="Who paid for which ad for or against candidates for Congress">')
    o[1] = f'<rect width="{W}" height="{H}" fill="{PAPER}"/>'
    return '\n'.join(o), W, H


def members_ads_svg():
    """Two clean panels: the gifts figure as published on the left, the ads figure on the right, each at its own size and
    scale; nothing is drawn again."""
    import re
    m, mw, mh = members_svg()
    a, aw, ah = ads_svg()
    gap, head = 80, 54
    H = max(mh, ah) + head

    def nest(svg, x, y, w, h):
        hd, rest = svg.split('>', 1)
        hd, n = re.subn(r' width="[\d.]+" height="[\d.]+"', f' x="{x}" y="{y}" width="{w}" height="{h}"', hd, count=1)
        assert n == 1
        return hd + '>' + rest
    W = mw + gap + aw
    rows = tsv(P / 'tables/member_money_both_sides.tsv')
    top_g = max(D(r['a_direct']) for r in rows)
    top_a = max(D(x['counted_usd']) for x in tsv(P / 'tables/spending_ads_by_committee.tsv'))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" id="members_ads" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family=\'{FONT}\' role="img" aria-label="Gifts to members of Congress from each side, beside who paid for which ad">',
         f'<rect width="{W}" height="{H}" fill="{PAPER}"/>',
         f'<text x="{mw / 2}" y="34" text-anchor="middle" font-size="20" font-weight="700" fill="{INK}">THE GIFTS · longest bar {usd(top_g)}</text>',
         f'<text x="{mw + gap + aw / 2}" y="34" text-anchor="middle" font-size="20" font-weight="700" fill="{INK}">THE ADS · longest bar {usd(top_a)}</text>',
         nest(m, 0, head, mw, mh), nest(a, mw + gap, head, aw, ah),
         f'<line x1="{mw + gap / 2}" y1="20" x2="{mw + gap / 2}" y2="{H - 40}" stroke="{GRID}" stroke-width="2"/>', '</svg>']
    return '\n'.join(o), W, H


# ------------------------------------------------------------------ figure A: channel by channel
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


def channels_svg():
    rows = channel_rows()
    W, RH, X0, BW = 1800, 92, 720, 590
    H = 150 + RH * len(rows) + 106
    o = []
    A = o.append
    A(f'<svg xmlns="http://www.w3.org/2000/svg" id="channels" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family=\'{FONT}\' role="img" aria-label="Channel by channel: Nvidia\'s side and Anthropic\'s side">')
    A('<defs><pattern id="hatchC" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#faf9f5"/><rect width="3.2" height="8" fill="%s" opacity="0.6"/></pattern></defs>' % BLUE)
    A(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    A(f'<text x="{W / 2}" y="46" text-anchor="middle" font-size="36" font-family="{SERIF}" font-weight="650" fill="{INK}">Alike in lobbying, far apart in money to politicians</text>')
    A(f'<text x="{W / 2}" y="78" text-anchor="middle" font-size="17.5" fill="{INK2}">Records since Jan. 1, 2025. Bars are scaled within each row, so compare the two bars of a row, not one row with another.</text>')
    A(f'<rect x="{X0}" y="102" width="16" height="16" rx="3" fill="{BLUE}"/><text x="{X0 + 24}" y="116" font-size="16.5" fill="{INK}">Nvidia’s side</text>')
    A(f'<rect x="{X0 + 160}" y="102" width="16" height="16" rx="3" fill="{ORANGE}"/><text x="{X0 + 184}" y="116" font-size="16.5" fill="{INK}">Anthropic’s side</text>')
    y = 140
    for key, name, sub, vn, va, flag in rows:
        A(f'<line x1="60" y1="{y}" x2="{W - 60}" y2="{y}" stroke="{GRID}" stroke-width="1"/>')
        A(f'<text x="60" y="{y + 36}" font-size="19" font-weight="700" fill="{INK}">{esc(name)}</text>')
        A(f'<text x="60" y="{y + 60}" font-size="15" fill="{INK2}">{esc(sub)}</text>')
        mx = max(vn, va, D(1))
        for n, (v, col) in enumerate(((vn, BLUE), (va, ORANGE))):
            yy = y + 20 + n * 30
            w = float(v / mx) * BW
            if v > 0:
                w = max(w, 2.0)
                fill = f'url(#hatchC)" stroke="{col}" stroke-width="1.2" stroke-dasharray="6 4' if flag == 'reported' else (f'{col}" fill-opacity="0.13" stroke="{col}" stroke-width="1.6" stroke-dasharray="6 4' if flag == 'undisclosed' else col)
                A(f'<path d="M{X0},{yy} h{max(w - 4, 0):.1f} a4,4 0 0 1 4,4 v12 a4,4 0 0 1 -4,4 h{-max(w - 4, 0):.1f} Z" fill="{fill}"/>')
            else:
                A(f'<line x1="{X0}" y1="{yy}" x2="{X0}" y2="{yy + 20}" stroke="{BASE}" stroke-width="2"/>')
            A(f'<text x="{X0 + w + 10:.1f}" y="{yy + 15.5}" font-size="16.5" fill="{INK}">{(usd(v) + (" (reported)" if flag == "reported" else (" announced" if flag == "undisclosed" else ""))) if v > 0 else (("none disclosed" if key == "CORP" else "none found") if key in ("CORP", "STATE", "INAUG", "BALLROOM") else "$0")}</text>')
        if vn > 0 and va > 0:
            r = va / vn
            if D('0.8') <= r <= D('1.25'):
                t1, t2 = 'similar', f'Anthropic’s is {r:.2f} times Nvidia’s'
            elif r > 1:
                t1, t2 = f'{r:.1f}×' if r < 10 else f'{r:.0f}×', 'Anthropic’s side is larger'
            else:
                t1, t2 = f'{1 / r:.1f}×' if 1 / r < 10 else f'{1 / r:.0f}×', 'Nvidia’s side is larger'
        else:
            t1, t2 = '—', (('only Anthropic’s is known' if flag == 'undisclosed' else 'only Anthropic’s side') if va > 0 else ('only Nvidia’s side' + (', as reported' if flag == 'reported' else '') if vn > 0 else 'neither'))
        A(f'<text x="{W - 60}" y="{y + 44}" text-anchor="end" font-size="26" font-weight="700" fill="{INK}">{esc(t1)}</text>')
        A(f'<text x="{W - 60}" y="{y + 66}" text-anchor="end" font-size="14.5" fill="{INK2}">{esc(t2)}</text>')
        y += RH
    A(f'<line x1="60" y1="{y}" x2="{W - 60}" y2="{y}" stroke="{GRID}" stroke-width="1"/>')
    A(f'<text x="60" y="{y + 30}" font-size="13.5" fill="{INK2}">{esc(STATE_LINES[0])}</text>')
    A(f'<text x="60" y="{y + 48}" font-size="13.5" fill="{INK2}">{esc(STATE_LINES[1])}</text>')
    A(f'<text x="60" y="{y + 66}" font-size="13.5" fill="{INK2}">Sources: Senate lobbying reports; lobbyists’ contribution reports (LD-203); Federal Election Commission filings received to Dec. 9, 2026; state and IRS filings as tabled in the Frontier Ledger; company announcements.</text>')
    A('</svg>')
    return '\n'.join(o), W, H


# ------------------------------------------------------------------ figure D: members and flow as one picture
def members_flow_svg(allv=False):
    """One picture: the members figure on the left, scaled to the flow chart's height, and the flow chart on the right
    (the owner's request of Dec. 18, 2026: "splicing flow.png (right side) to members.png (left side)"). Both are the
    drawings of members.svg and flow.svg, nested unchanged; nothing is drawn again here."""
    import re
    f, fw, fh = flow_svg(allv)
    m, mw, mh = members_all_svg() if allv else members_svg()
    lw, gap = round(mw * fh / mh), 60

    def nest(svg, x, w, h):
        head, rest = svg.split('>', 1)
        head, n = re.subn(r' width="[\d.]+" height="[\d.]+"', f' x="{x}" y="0" width="{w}" height="{h}"', head, count=1)
        assert n == 1, 'the nested figure has no width and height to replace'
        return head + '>' + rest
    W = lw + gap + fw
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" id="{"members_flow_all" if allv else "members_flow"}" viewBox="0 0 {W} {fh}" width="{W}" height="{fh}" font-family=\'{FONT}\' role="img" '
         'aria-label="Gifts to members of Congress from each side, politician by politician, beside the flow chart of money on record from Nvidia\'s side and from Anthropic\'s side">',
         f'<rect width="{W}" height="{fh}" fill="{PAPER}"/>', nest(m, 0, lw, fh), nest(f, lw + gap, fw, fh),
         f'<line x1="{lw + gap / 2}" y1="60" x2="{lw + gap / 2}" y2="{fh - 60}" stroke="{GRID}" stroke-width="2"/>']
    if allv:
        o.append(f'<text x="{lw + gap / 2}" y="42" text-anchor="middle" font-size="17" fill="{INK2}">The two panels are drawn to different scales.</text>')
    o.append('</svg>')
    return '\n'.join(o), W, fh


def main():
    f, fw, fh = flow_svg()
    m, mw, mh = members_svg()
    c, cw, ch = channels_svg()
    mf, mfw, mfh = members_flow_svg()
    ma, maw, mah = members_all_svg()
    fa, faw, fah = flow_svg(True)
    mfa, mfaw, mfah = members_flow_svg(True)
    ad, adw, adh = ads_svg()
    mad, madw, madh = members_ads_svg()
    if '--write' in sys.argv:
        (P / 'figure/ads.svg').write_text(ad, encoding='utf-8')
        (P / 'figure/members_ads.svg').write_text(mad, encoding='utf-8')
        (P / 'figure/members_all.svg').write_text(ma, encoding='utf-8')
        (P / 'figure/flow_all.svg').write_text(fa, encoding='utf-8')
        (P / 'figure/members_flow_all.svg').write_text(mfa, encoding='utf-8')
        (P / 'figure').mkdir(exist_ok=True)
        (P / 'figure/channels.svg').write_text(c, encoding='utf-8')
        (P / 'figure').mkdir(exist_ok=True)
        (P / 'figure/flow.svg').write_text(f, encoding='utf-8')
        (P / 'figure/members.svg').write_text(m, encoding='utf-8')
        (P / 'figure/members_flow.svg').write_text(mf, encoding='utf-8')
    print('flow', fw, fh, len(f), '| members', mw, mh, len(m), '| channels', cw, ch, len(c), '| members_flow', mfw, mfh, len(mf))
    print('members_all', maw, mah, len(ma), 'ratio', round(mah / maw, 3), '| flow_all', faw, fah, 'ratio', round(fah / faw, 3), '| members_flow_all', mfaw, mfah)
    print('ads', adw, adh, 'ratio', round(adh / adw, 3), '| members_ads', madw, madh)


if __name__ == '__main__':
    main()
