#!/usr/bin/env python3
"""Pin the two-builder count R-329 as this project reads it: copy the category table whole and extract the Nvidia and
Anthropic lines, after checking the builder's own checksum file. Nothing in the count's folders is changed.
Usage: python3 -I scripts/pin_r329.py DEST_NAME   (writes inputs/DEST_NAME/)"""
import csv, hashlib, json, shutil, subprocess, sys
from pathlib import Path
SRC = Path('<desk>/stories/r329_all_employers_whole_scope_20261218')
A = SRC / 'count_A'
dest = Path('<this study>/inputs') / sys.argv[1]
if dest.exists():
    sys.exit(f'{dest} exists: one pin is one folder')
def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()
want = {l.split()[1].lstrip('*'): l.split()[0] for l in (A / 'FROZEN.sha256').read_text().splitlines() if l.strip()}
got = {k: sha(A / k) for k in ('out2/by_employer_category.tsv', 'out2/lines.tsv')}
for k, v in got.items():
    assert want.get(k) == v, f'{k} does not match the builder\'s FROZEN.sha256'
compare = sorted((SRC / 'compare').glob('run_addenda1234567_*'))[-1] / 'COMPARISON.md'
ctext = compare.read_text()
assert 'AGREEMENT: all four tables equal.' in ctext and got['out2/by_employer_category.tsv'][:16] in ctext and got['out2/lines.tsv'][:16] in ctext, 'the comparison is not of these bytes, or is not an agreement'
(dest / 'out2').mkdir(parents=True)
(dest / 'rules_ruled').mkdir()
shutil.copyfile(A / 'out2/by_employer_category.tsv', dest / 'out2/by_employer_category.tsv')
shutil.copyfile(A / 'FROZEN.sha256', dest / 'FROZEN.sha256')
shutil.copyfile(A / 'FROZEN_AT.txt', dest / 'FROZEN_AT.txt')
shutil.copyfile(compare, dest / 'COMPARISON.md')
shutil.copyfile(SRC / 'rules_ruled/MEMBERS_SET.tsv', dest / 'rules_ruled/MEMBERS_SET.tsv')
n = 0
with open(A / 'out2/lines.tsv', encoding='utf-8', newline='') as f, open(dest / 'out2/lines.tsv', 'w', encoding='utf-8', newline='') as g:
    r = csv.reader(f, delimiter='\t'); w = csv.writer(g, delimiter='\t', lineterminator='\n')
    head = next(r); w.writerow(head); e = head.index('employer')
    for row in r:
        if row[e] in ('nvidia', 'anthropic'):
            w.writerow(row); n += 1
when = subprocess.run(['date', '-u', '+%Y-%m-%dT%H:%M:%SZ'], capture_output=True, text=True).stdout.strip()
(dest / 'PIN.json').write_text(json.dumps({'pinned_utc': when, 'source': str(A), 'frozen_at': (A / 'FROZEN_AT.txt').read_text().split()[0],
    'sha256_of_source': got, 'comparison': str(compare), 'comparison_verdict': 'AGREEMENT: all four tables equal.',
    'lines_extract': 'out2/lines.tsv holds only the rows of employers nvidia and anthropic', 'rows_extracted': n,
    'members_set_sha256': sha(SRC / 'rules_ruled/MEMBERS_SET.tsv')}, indent=1) + '\n')
print('pinned', dest, 'rows', n, 'frozen', (A / 'FROZEN_AT.txt').read_text().split()[0], 'at', when)
