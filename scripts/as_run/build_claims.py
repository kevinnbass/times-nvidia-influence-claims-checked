#!/usr/bin/env python3
"""Build tables/claims_final.tsv from helper H3's claims.tsv and the lead's rulings (tables/claims_rulings.tsv).

Rulings file columns: id, action (drop | set), field, value, why.   A 'set' replaces one field of the row.
Checks, each of which stops the build when it fails:
  1. every article quotation is in the saved article text (whitespace and quote marks normalised);
  2. every quoted passage in a row's record text is found in at least one file that row cites (same normalisation;
     passages are split at ellipses), unless the ruling file marks the row quote_check=skip with a reason.
Usage: python3 -I scripts/build_claims.py [--write]"""
import csv, html, re, sys
from pathlib import Path

P = Path('<this study>')
H3 = P / 'helpers/h3_claims'
VKEY = {'established by public record': 'rec', 'on the record from a named source': 'named', 'rests on unnamed sources only': 'unnamed',
        "the event is documented but Nvidia's role is not": 'role', 'supported in part by the record': 'qual',
        'contradicted by the record': 'wrong',
        'no source given and not checkable from outside': 'nocheck'}
TOPIC_ORDER = ['The central claim: the campaign changed policy', 'Lobbying and access to the President', 'Officials who left', 'Think tanks and analysts',
               'The online campaign and the three firms', 'Members of Congress', 'Policy events along the way']
TOPIC_MAP = {'policy outcome': 'Policy events along the way', 'lobbying spend': 'Lobbying and access to the President', 'access to Trump': 'Lobbying and access to the President',
             'personnel': 'Officials who left', 'think tanks': 'Think tanks and analysts', 'online campaign': 'The online campaign and the three firms',
             'Congress': 'Members of Congress', 'other': 'Policy events along the way'}
PATH = re.compile(r'(<home>/[^\s;)\]]+|<data>/[^\s;)\]]+|(?<![\w/])pages/[^\s;:)\]]+|megaspeed_dossier/[^\s;:)\]]+|OFFICIAL_RECORD\.md)')


def norm(s):
    s = html.unescape(s)
    s = s.replace('\u00ad', '').replace('’', "'").replace('‘', "'").replace('“', '"').replace('”', '"').replace('\u00a0', ' ').replace('—', '-').replace('–', '-')
    return re.sub(r'\s+', ' ', s).strip()


def read_any(p):
    p = str(p).rstrip('.,')
    p = re.sub(r':[\d, -]+$', '', p)
    for cand in ([Path(p)] if p.startswith('/') else [H3 / p, Path('<nvidia project>/research') / p, Path('<nvidia project>/research/megaspeed_dossier') / Path(p).name,
                                                    Path('<nvidia project>/research/cn_chip_policy_20261120') / p]):
        if cand.is_file():
            t = cand.read_text(encoding='utf-8', errors='replace')
            if cand.suffix in ('.html', '.htm'):
                t = re.sub(r'<[^>]+>', ' ', t)
            return norm(t)
    return None


def short_paths(s):
    s = re.sub(r'<nvidia project>/research/primary/([^/\s]+)/(?:text\.txt|body\.html)(?::[\d, -]+)?', r'saved page \1', s)
    s = re.sub(r'<congress project>/website/sources/edition-chips-20261217/pages/([^\s;:)]+)(?::[\d, -]+)?', r'chips record \1', s)
    s = re.sub(r'(?<![\w/])pages/([^\s;:)]+)(?::[\d, -]+)?', r'helper page \1', s)
    return s


def main():
    rows = list(csv.DictReader(open(H3 / 'claims.tsv', encoding='utf-8'), delimiter='\t'))
    rulings = list(csv.DictReader(open(P / 'tables/claims_rulings.tsv', encoding='utf-8'), delimiter='\t'))
    by = {r['id']: r for r in rows}
    skip = {}
    for u in rulings:
        if u['id'].startswith('#') or not u['id']:
            continue
        assert u['id'] in by, f"ruling names an unknown claim {u['id']}"
        if u['action'] == 'drop':
            by[u['id']]['_drop'] = u['why']
        elif u['action'] == 'set' and u['field'] == 'quote_check':
            skip[u['id']] = u['why']
        elif u['action'] == 'set':
            assert u['field'] in by[u['id']], (u['id'], u['field'])
            by[u['id']][u['field']] = u['value']
        else:
            sys.exit(f"bad ruling {u}")
    article = norm((P / 'sources/nyt_20261217_nvidia_influence.txt').read_text(encoding='utf-8'))
    out, problems = [], []
    # which statements the article makes itself about an act of Nvidia: four blind readings and one rule (scripts/build_voice.py)
    voice = {v['id']: v for v in csv.DictReader(open(P / 'tables/claims_voice.tsv', encoding='utf-8'), delimiter='\t')}
    for v in voice.values():
        assert v['counted'] == ('y' if int(v['readers_in']) >= 3 else 'n'), v
    for r in rows:
        if r.get('_drop'):
            continue
        if r['verdict'] == 'not checkable from outside':
            r['verdict'] = 'no source given and not checkable from outside'
        if r['id'] not in voice:
            problems.append(f"{r['id']}: no ruling of voice and actor in tables/claims_voice.tsv")
            continue
        if r['verdict'] not in VKEY:
            problems.append(f"{r['id']}: verdict not ruled: {r['verdict']}")
            continue
        if norm(r['quote']) not in article:
            problems.append(f"{r['id']}: article quotation not found")
        if r.get('hedge') and norm(r['hedge']) not in article:
            problems.append(f"{r['id']}: hedge not found in the article")
        rec = r['record_check']
        paths = PATH.findall(rec)
        texts = [(p, read_any(p)) for p in paths]
        missing_files = [p for p, t in texts if t is None]
        quotes = re.findall(r'"([^"]{14,})"', rec.replace('“', '"').replace('”', '"'))
        if r['id'] not in skip:
            for p in missing_files:
                problems.append(f"{r['id']}: cited file not found: {p}")
            for q in quotes:
                parts = [x.strip(' ,.;') for x in re.split(r'\.\.\.|…', q) if len(x.strip(' ,.;')) >= 14]
                for part in parts:
                    if not any(t and norm(part) in t for _, t in texts):
                        problems.append(f"{r['id']}: record passage not found in any cited file: {part[:70]!r}")
        out.append(dict(id=r['id'], lines=r['lines'], topic=TOPIC_MAP[r['topic']] if r['topic'] in TOPIC_MAP else r['topic'], claim=r['claim'], quote=r['quote'],
                        attribution=r['attribution'], attribution_detail='' if r['attribution_detail'].startswith('none') else r['attribution_detail'],
                        h3_link=r['causal_link_to_nvidia'], readers_in=voice[r['id']]['readers_in'], counted=voice[r['id']]['counted'], hedge=r['hedge'], response=r['denial_or_response'], record=short_paths(rec), record_source=r['record_kind'],
                        record_paths=' ; '.join(paths), verdict=r['verdict'], verdict_key=VKEY[r['verdict']], note=r['note'], quote_check='skip: ' + skip[r['id']] if r['id'] in skip else 'checked'))
    for r in out:
        assert r['topic'] in TOPIC_ORDER, (r['id'], r['topic'])
    out.sort(key=lambda r: (TOPIC_ORDER.index(r['topic']), int(r['lines'].split('-')[0].split(',')[0])))
    print(len(rows), 'rows in;', len(out), 'rows out;', len([r for r in rows if r.get('_drop')]), 'dropped;', len(skip), 'quote checks skipped by ruling')
    import collections
    for k, v in collections.Counter(r['verdict'] for r in out).most_common():
        print(f'  {v:3d}  {k}')
    for k, v in collections.Counter(r['attribution'] for r in out).most_common():
        print(f'  {v:3d}  ATTR {k}')
    fact = [r for r in out if r['counted'] == 'y']
    print(len(fact), 'rows counted (three or more of four readers: the article itself says Nvidia, Huang or its staff did it):', dict(collections.Counter(r['verdict_key'] for r in fact)))
    print('  ', ' '.join(r['id'] for r in fact))
    if problems:
        print('\n'.join(problems))
        sys.exit(f'build stopped: {len(problems)} problems')
    if '--write' in sys.argv:
        with open(P / 'tables/claims_final.tsv', 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys()), delimiter='\t')
            w.writeheader()
            w.writerows(out)
        print('wrote tables/claims_final.tsv')


if __name__ == '__main__':
    main()
