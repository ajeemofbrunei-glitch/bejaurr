"""Add the Jerudong to Bandar Seri Begawan map (data-bsb.raw.js) onto data-bn.js. Only what lies east of the old edge is added:
every main road, and side streets and buildings near the main roads and round the McDonald's restaurants there, so phones stay light.
Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import re, math, sys
BN, BSB = sys.argv[1:3]
EDGE = 62500
SPOTS = [(66450, -33367), (69010, -37066), (70351, -39817), (72991, -39499)]
def load(f):
    s = open(f).read()
    return s, re.search(r'SERIA_WAYS = `(.*?)`', s, re.S).group(1).strip().split('\n'), re.search(r'SERIA_BLD = "(.*?)"', s).group(1).split()
s0, w0, b0 = load(BN); _, w1, b1 = load(BSB)
P = lambda l: [tuple(map(float, p.split(','))) for p in l.split('|')[1].split()]
main = [l for l in w1 if l[0] in 'PS' or l.split('|')[3:4] == ['1']]
pts = []
for l in main:
    q = P(l)
    for (ax, ay), (bx, by) in zip(q, q[1:]):
        n = max(1, int(math.hypot(bx - ax, by - ay) / 40))
        pts += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n + 1)]
cells = {}
for x, y in pts: cells.setdefault((int(x // 200), int(y // 200)), []).append((x, y))
def nearMain(x, y, r):
    i, j = int(x // 200), int(y // 200)
    for a in range(i - 1, i + 2):
        for b in range(j - 1, j + 2):
            for px, py in cells.get((a, b), ()):
                if (px - x) ** 2 + (py - y) ** 2 < r * r: return True
    return False
nearSpot = lambda x, y, r: any(math.hypot(x - sx, y - sy) < r for sx, sy in SPOTS)
seen = set(w0); add = []
for l in w1:
    if l in seen: continue
    q = P(l)
    if max(x for x, _ in q) < EDGE: continue
    c = l[0]
    mx, my = q[len(q) // 2]
    if c in 'PS' or l.split('|')[3:4] == ['1'] or c in 'CWF' or (c == 'T' and nearMain(mx, my, 1500)) or (c in 'RG' and (nearSpot(mx, my, 1400) or nearMain(mx, my, 150))):
        add.append(l); seen.add(l)
addb = []
for b in b1:
    x, y = map(float, b.split(',')[:2])
    if x < EDGE: continue
    if nearSpot(x, y, 900) or nearMain(x, y, 110): addb.append(b)
print('ways added', len(add), 'buildings added', len(addb), 'of', len(b1))
ways = w0 + add; blds = b0 + addb
s = re.sub(r'SERIA_WAYS = `.*?`', lambda m: 'SERIA_WAYS = `' + '\n'.join(ways) + '`', s0, count=1, flags=re.S)
s = re.sub(r'SERIA_BLD = ".*?"', lambda m: 'SERIA_BLD = "' + ' '.join(blds) + '"', s, count=1)
s = s.replace('Kuala Belait to Jerudong, Brunei.', 'Kuala Belait to Bandar Seri Begawan, Brunei.', 1)
open(BN, 'w').write(s)
