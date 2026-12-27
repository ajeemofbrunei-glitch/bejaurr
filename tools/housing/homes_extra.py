# Puts the housing areas and better positions of stage3/housing-extra.json into data-homes.js (the saved-home search). Safe to run again; new areas go last, so the numbers in its road and house lists stay right.
# usage: python3 tools/housing/homes_extra.py <game folder>
import json, os, re, sys
P = sys.argv[1] + '/data-homes.js'; s = open(P, encoding='utf8').read(); m = re.search(r'(BEJ_HOMES=)(.*?)(;?\s*)$', s, re.S); H = json.loads(m.group(2))
X = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'stage3', 'housing-extra.json')))
for a in H['a']:
    a[0] = a[0].replace('STRKJ', 'STKRJ')
    if a[0] in X['fix'] and a[1] != 'k': a[4], a[5] = X['fix'][a[0]][:2]
    if not a[3] and 'Mentiri' in a[0]: a[3] = 'Brunei-Muara'
have = {a[0] for a in H['a']}
for n, k, d, x, y, by, also in X['add']:
    if n not in have: H['a'].append([n, k, '', d, x, y])
open(P, 'w', encoding='utf8').write(s[:m.start(2)] + json.dumps(H, ensure_ascii=False, separators=(',', ':')) + m.group(3)); print(len(H['a']), 'areas')
