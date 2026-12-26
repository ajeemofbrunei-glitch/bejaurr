#!/usr/bin/env python3
"""Smooths the surface of a long bridge. The game adds a road's height to the ground under it, so a deck over uneven banks comes out in waves.
Reads "way s ground height" lines (metres) and rewrites those ways' lines in the heights file so that ground + height runs evenly.
The ends stay where they are. Where the bridge passes over another road it keeps at least `need` metres. Heights stay estimates.
Usage: smooth_deck.py heights.js samples.txt [way:s:need ...]"""
import math, re, sys
path, samples = sys.argv[1], sys.argv[2]
need = [(int(a), float(b), float(c)) for a, b, c in (q.split(':') for q in sys.argv[3:])]
W = {}
for l in open(samples):
    w, s, g, z = l.split(); W.setdefault(int(w), []).append((float(s), float(g), float(z)))
text = open(path, encoding='utf8').read()
for w, P in W.items():
    n = len(P); base = [g + z for _, g, z in P]; T = base[:]
    line = [base[0] + (base[-1] - base[0]) * i / (n - 1) for i in range(n)]
    # smooth what differs from the straight line between the ends, so that the ends don't move
    D = [t - q for t, q in zip(T, line)]
    low = [-1e9] * n
    for ww, s, m in need:
        if ww == w:
            for i, (si, g, _) in enumerate(P):
                if abs(si - s) < 14: low[i] = g + m - line[i]
    for i, (_, g, _z) in enumerate(P): low[i] = max(low[i], g + .35 - line[i])  # the deck never sinks into the bank
    for _ in range(6000):
        D = [0] + [max(low[i], (D[i - 1] + 2 * D[i] + D[i + 1]) / 4) if low[i] > -1e8 else D[i] for i in range(1, n - 1)] + [0]
        if _ == 1200: break
    T = [a + b for a, b in zip(D, line)]
    step = P[1][0] - P[0][0]; gr = [abs(T[i + 1] - T[i]) / (P[i + 1][0] - P[i][0]) for i in range(n - 1)]
    print(w, 'steepest %.1f%% -> %.1f%%' % (100 * max(abs(base[i + 1] - base[i]) / (P[i + 1][0] - P[i][0]) for i in range(n - 1)), 100 * max(gr)))
    row = '%d|' % w + ' '.join('%d:%d' % (round(P[i][0] * 10), round((T[i] - P[i][1]) * 100)) for i in range(n) if i % 2 == 0 or i == n - 1)
    text, k = re.subn(r'(?m)^(?:%d)\|0:[^\n`]*' % w, row, text); assert k == 1, (w, k)
open(path, 'w', encoding='utf8').write(text)
