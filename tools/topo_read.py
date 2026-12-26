"""Reads a Stage 3 road file (data-*-topology.js) for the Python tools. Map data (c) OpenStreetMap contributors, ODbL 1.0."""
import re, json
def read(path):
    js = open(path, encoding='utf-8').read(); head = json.loads(re.search(r'Object\.assign\((\{.*?\}), \{\nnodes', js, re.S).group(1)); i36 = lambda s: int(s, 36)
    body = lambda k: re.search(r'^%s: `(.*?)(?<!\\)`' % k, js, re.S | re.M).group(1).replace('\\`', '`').replace('\\${', '${').replace('\\\\', '\\').split('\n'); N = {}; order = []; W = {}; a = x = y = 0
    for l in body('nodes'): p = l.split(','); a += i36(p[0]); x += i36(p[1]); y += i36(p[2]); N[a] = (x / 10, y / 10); order.append(a)
    a = 0
    for l in body('ways'):
        p = l.split('|'); a += i36(p[0]); k = 0; g = []
        for s in p[8].split(' '): k += i36(s); g.append(order[k])
        W[a] = {'id': a, 'cls': head['classes'][int(p[1])], 'name': head['names'][i36(p[2])] if p[2] else '', 'dir': 1 if '1' in p[3] else -1 if '-' in p[3] else 0, 'ring': 'r' in p[3], 'bridge': 'b' in p[3], 'tunnel': 't' in p[3], 'priv': 'p' in p[3], 'lanes': p[4], 'speed': p[5], 'layer': int(p[6]) if re.fullmatch(r'-?\d+', p[6]) else None, 'tags': dict((head['tags'][int(s.split('=', 1)[0])], s.split('=', 1)[1]) for s in p[7].split(';;')) if p[7] else {}, 'nodes': g}
    return head, N, W
level = lambda w: w['layer'] if w['layer'] is not None else 1 if w['bridge'] else -1 if w['tunnel'] else 0
