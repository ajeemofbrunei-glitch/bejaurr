"""Clip data-kb.js to the play area, and join the coastline into one line running east to west."""
import sys, math
SRC = sys.argv[1]; X0, X1, Y0, Y1 = -15600, 5600, -2700, 5200
s = open(SRC).read(); a = s.index('`') + 1; b = s.index('`', a)
head, tail = s[:a], s[b:]
rows = [l.split('|') for l in s[a:b].split('\n') if l]
ways = [(r[0], [tuple(map(int, t.split(','))) for t in r[1].split(' ')], r[2:]) for r in rows]
inside = lambda p: X0 <= p[0] <= X1 and Y0 <= p[1] <= Y1
out = []
coast = [p for t, p, x in ways if t == 'C']
for t, p, x in ways:
    if t == 'C': continue
    closed = len(p) > 3 and p[0] == p[-1]
    if t in 'FGW' and closed:
        if all(inside(q) for q in p): out.append((t, p, x))
        continue
    cur = []
    for q in p:
        if inside(q): cur.append(q)
        else:
            if len(cur) >= 2: out.append((t, cur, x))
            cur = []
    if len(cur) >= 2: out.append((t, cur, x))
# join coastline pieces end to start
pieces = [list(p) for p in coast]
chain = max(pieces, key=len); pieces.remove(chain); grew = True
while grew:
    grew = False
    for q in pieces:
        if q[0] == chain[-1]: chain += q[1:]
        elif q[-1] == chain[0]: chain = q[:-1] + chain
        else: continue
        pieces.remove(q); grew = True; break
if chain[0][0] < chain[-1][0]: chain.reverse()
chain = [q for q in chain if X0 - 2000 <= q[0] <= X1 + 2000]
out.insert(0, ('C', chain, []))
order = 'PSTRCWFG'; out.sort(key=lambda w: order.index(w[0]))
body = '\n'.join('|'.join([t, ' '.join(f'{x},{y}' for x, y in p)] + list(e)) for t, p, e in out)
open(SRC, 'w').write(head + body + tail)
print('ways', len(out), 'coast points', len(chain), 'coast x', chain[0][0], '->', chain[-1][0], 'left over coast pieces', len(pieces))
