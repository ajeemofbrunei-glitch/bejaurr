"""Take chosen ways, their points and every turn rule on them out of the OpenStreetMap planet file, reading only the blocks that hold them.
usage: python3 tools/planet_ways.py <index.json from planet_index.py> <ids.json: [way id, ...]> <out.json.gz> <what the source is called>
Writes the source format build_topology.py reads. Nothing is left out quietly: ways and points that aren't in the file are counted.
Map data (c) OpenStreetMap contributors, ODbL 1.0. Needs: requests, osmium.
"""
import gzip, json, os, sys, tempfile, threading, zlib
from concurrent.futures import ThreadPoolExecutor
import osmium, requests

IX = json.load(open(sys.argv[1])); URL, B = IX['url'], IX['blocks']
local = threading.local(); first = {}

def read(a, n):
    s = getattr(local, 's', None) or requests.Session(); local.s = s
    for attempt in range(6):
        try:
            r = s.get(URL, headers={'Range': f'bytes={a}-{a + n - 1}'}, timeout=60)
            if r.status_code == 206 and len(r.content) == n: return r.content
        except requests.RequestException: pass
    raise SystemExit(f'could not read {a}')

def varint(b, i):
    v = k = 0
    while True:
        c = b[i]; i += 1; v |= (c & 127) << k; k += 7
        if c < 128: return v, i

def fields(b, i=0):
    """The first fields of a message: number, value or (start, length)."""
    while i < len(b):
        key, i = varint(b, i)
        if key & 7 == 0: v, i = varint(b, i); yield key >> 3, v
        elif key & 7 == 2:
            n, i = varint(b, i); yield key >> 3, (i, n); i += n
        else: raise ValueError(key)

def first_id(k):
    """(0 point, 1 way, 2 relation; id) of the first thing in block k, unpacking only the block's beginning."""
    a, size = B[k]; want = 1 << 17
    while True:
        b = read(a, min(size, want)); n = int.from_bytes(b[:4], 'big'); i = 4 + n
        while True:
            key, i = varint(b, i)
            if key >> 3 == 3: _, i = varint(b, i); break
            _, i = varint(b, i)
        raw = zlib.decompressobj().decompress(b[i:])
        try:
            for f, v in fields(raw):
                if f != 2: continue
                g = v[0]; key, g = varint(raw, g); _, g = varint(raw, g); kind = key >> 3
                key, g = varint(raw, g); assert key >> 3 == 1
                if kind == 2: _, g = varint(raw, g); z, g = varint(raw, g); return 0, z >> 1 ^ -(z & 1)
                v, g = varint(raw, g); return {3: 1, 4: 2}[kind], v
        except IndexError: pass
        assert want < size, k
        want *= 4

def blocks_for(pool, keys):
    """The blocks these (kind, id) keys are in, found by halving."""
    lo = {q: 1 for q in keys}; hi = {q: len(B) for q in keys}
    while True:
        mid = {q: (lo[q] + hi[q]) // 2 for q in keys if hi[q] - lo[q] > 1}
        if not mid: return sorted(set(lo.values()))
        new = sorted(set(mid.values()) - first.keys()); first.update(zip(new, pool.map(first_id, new)))
        for q, m in mid.items():
            if first[m] <= q: lo[q] = m
            else: hi[q] = m

def objects(pool, ks, flt):
    """Everything the filter lets through in these blocks, a few hundred MB at a time."""
    for c in range(0, len(ks), 128):
        with tempfile.NamedTemporaryFile(suffix='.osm.pbf') as t:
            t.write(read(*B[0]))
            for part in pool.map(lambda k: read(*B[k]), ks[c:c + 128]): t.write(part)
            t.flush(); yield from osmium.FileProcessor(t.name).with_filter(flt)

if __name__ == '__main__':
    ids = set(json.load(open(sys.argv[2]))); ways, nodes, tags, rules = [], {}, {}, []
    with ThreadPoolExecutor(48) as pool:
        for w in objects(pool, blocks_for(pool, {(1, i) for i in ids}), osmium.filter.IdFilter(ids)):
            if w.is_way(): ways.append({'id': w.id, 'version': w.version, 'nodes': [n.ref for n in w.nodes], 'tags': dict(w.tags)})
        print('ways', len(ways), 'of', len(ids), flush=True)
        need = {n for w in ways for n in w['nodes']}; ks = blocks_for(pool, {(0, i) for i in need}); print('points', len(need), 'in', len(ks), 'blocks', flush=True)
        for n in objects(pool, ks, osmium.filter.IdFilter(need)):
            if n.is_node():
                nodes[n.id] = [n.location.lon, n.location.lat]
                if len(n.tags): tags[n.id] = dict(n.tags)
        print('points found', len(nodes), flush=True)
        rel = blocks_for(pool, {(2, 0)})[0]; got = {w['id'] for w in ways}
        for r in objects(pool, list(range(rel, len(B))), osmium.filter.TagFilter(('type', 'restriction'))):
            if r.is_relation() and any(m.type == 'w' and m.ref in got for m in r.members):
                rules.append({'id': r.id, 'tags': dict(r.tags), 'members': [[m.type, m.ref, m.role] for m in r.members]})
        print('turn rules', len(rules))
    out = {'source': sys.argv[4], 'note': 'Map data (c) OpenStreetMap contributors, ODbL 1.0', 'nodes': {str(k): nodes[k] for k in sorted(nodes)}, 'node_tags': {str(k): tags[k] for k in sorted(tags)},
           'ways': sorted(ways, key=lambda w: w['id']), 'restrictions': sorted(rules, key=lambda r: r['id'])}
    with gzip.GzipFile(sys.argv[3], 'wb', mtime=0) as f: f.write(json.dumps(out, ensure_ascii=False, separators=(',', ':')).encode())
