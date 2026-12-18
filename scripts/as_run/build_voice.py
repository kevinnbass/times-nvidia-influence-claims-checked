#!/usr/bin/env python3
"""Which statements does the article make ITSELF about an ACT of Nvidia? Four readings made apart, one rule, no ruling by hand.

Four readers who did not build this study each read the article and the list of statements (id, lines, paraphrase) and
answered, for every statement, who asserts it and whose act it is. None saw another's answers. Readers a, b and d saw
none of this study's tables; reader c had seen the 27 rows of the count it was checking (its file carries those columns),
so the sensitivity table also gives the count without it.
  reader_a, reader_b   helpers of this project (brief: inputs/readings/brief_readers_a_b.md)
  reader_c             the first checker of the X payouts supervisor (its table BLIND_27.tsv)
  reader_d             the supervisor's second blind reader (brief: inputs/readings/brief_reader_d.md)
A reader counts a statement IN when it reads it as: said by the article in its own voice (no source in the sentence or
tied to it), an act of Nvidia, Mr. Huang or Nvidia's staff, and not hedged by the article.
THE RULE: a statement is counted when at least three of the four readers count it IN. Nothing here is decided by hand.
Writes tables/claims_voice.tsv (every statement, the four readings, the votes) and tables/claims_count_sensitivity.tsv
(the size of the set and how many of it stand, under each reader alone, all four, and the rule) when run with --write;
the second needs tables/claims_final.tsv for the standings and is written by --sensitivity after build_claims.py.
Usage: python3 -I scripts/build_voice.py --write ; python3 -I scripts/build_claims.py --write ; python3 -I scripts/build_voice.py --sensitivity"""
import csv, sys
from pathlib import Path
P = Path('<this study>')
R = P / 'inputs/readings'


def rd(p):
    return {r['id']: r for r in csv.DictReader(open(p, encoding='utf-8'), delimiter='\t')}


def readings():
    a, b, c, d = (rd(R / f'reader_{x}.tsv') for x in 'abcd')
    ids = list(a)
    assert set(ids) == set(b) == set(c) == set(d) and len(ids) == 69, 'the four readings do not cover the same 69 statements'
    out = {}
    for i in ids:
        ab = [(x[i]['voice'], x[i]['actor'], x[i]['hedged']) for x in (a, b)]
        say = [f'{v}/{w}' + ('/hedged' if h == 'y' else '') for v, w, h in ab]
        say.append(c[i]['my_reading'])
        say.append(f"{d[i]['who_says_it']}/{d[i]['what_is_asserted_of_nvidia']}" + ('/hedged' if d[i]['hedged'] == 'yes' else ''))
        ins = [t == ('own', 'nvidia', 'n') for t in ab]
        ins.append(c[i]['my_reading'] == 'stated as fact')
        ins.append((d[i]['who_says_it'], d[i]['what_is_asserted_of_nvidia'], d[i]['hedged']) == ('the_article_itself', 'an_act_of_nvidia', 'no'))
        # the columns the cards' source line does not use, kept for the table: the majority voice of readers a, b, d
        out[i] = dict(id=i, reader_a=say[0], reader_b=say[1], reader_c=say[2], reader_d=say[3], in_a='y' if ins[0] else 'n', in_b='y' if ins[1] else 'n',
                      in_c='y' if ins[2] else 'n', in_d='y' if ins[3] else 'n', readers_in=str(sum(ins)), counted='y' if sum(ins) >= 3 else 'n',
                      split='y' if 0 < sum(ins) < 4 else 'n')
    return out


def main():
    v = readings()
    if '--write' in sys.argv:
        with open(P / 'tables/claims_voice.tsv', 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(next(iter(v.values())).keys()), delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(sorted(v.values(), key=lambda r: int(r['id'][1:])))
    from collections import Counter
    print('readers counting a statement IN:', dict(sorted(Counter(r['readers_in'] for r in v.values()).items())))
    print('counted (three or more of four):', sum(r['counted'] == 'y' for r in v.values()), ' '.join(i for i, r in v.items() if r['counted'] == 'y'))
    print('split rows:', ' '.join(f"{i}({r['readers_in']})" for i, r in v.items() if r['split'] == 'y'))
    if '--sensitivity' in sys.argv:
        claims = rd(P / 'tables/claims_final.tsv')
        rows = []
        for name, test in (('reader a alone', lambda r: r['in_a'] == 'y'), ('reader b alone', lambda r: r['in_b'] == 'y'), ('reader c alone', lambda r: r['in_c'] == 'y'),
                           ('reader d alone', lambda r: r['in_d'] == 'y'), ('all four readers', lambda r: r['readers_in'] == '4'),
                           ('THE RULE: three or more of four', lambda r: r['counted'] == 'y'), ('any two or more', lambda r: int(r['readers_in']) >= 2),
                           ('without reader c: two or more of a, b, d', lambda r: sum(r[k] == 'y' for k in ('in_a', 'in_b', 'in_d')) >= 2),
                           ('any reader', lambda r: int(r['readers_in']) >= 1)):
            s = [i for i, r in v.items() if test(r)]
            st = [i for i in s if claims[i]['verdict_key'] in ('rec', 'named')]
            rows.append(dict(basis=name, statements=len(s), stand_on_record_or_named_person=len(st), percent=f'{100 * len(st) / len(s):.0f}', ids_that_stand=' '.join(st)))
            print(f'  {name:34s} {len(s):3d} statements, {len(st)} stand ({100 * len(st) / len(s):.0f}%)')
        with open(P / 'tables/claims_count_sensitivity.tsv', 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), delimiter='\t', lineterminator='\n')
            w.writeheader()
            w.writerows(rows)


if __name__ == '__main__':
    main()
