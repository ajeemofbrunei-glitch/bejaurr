"""List where every block of the OpenStreetMap planet file starts, without downloading the file (about 96 GB).
usage: python3 tools/planet_index.py <planet url> <out.json>
The file is a chain of blocks: a length, a small header naming the block's size, then the block. Many chains are followed at once, each from the first block found
after its starting point to where the next chain began. Needs: requests.
"""
import json, re, struct, sys, threading
from concurrent.futures import ThreadPoolExecutor
import requests

URL, OUT, CHAINS = sys.argv[1], sys.argv[2], 128
local = threading.local()

def read(a, n):
    s = getattr(local, 's', None) or requests.Session(); local.s = s
    for attempt in range(6):
        try:
            r = s.get(URL, headers={'Range': f'bytes={a}-{a + n - 1}'}, timeout=30)
            if r.status_code == 206: return r.content
        except requests.RequestException: pass
    raise SystemExit(f'could not read {a}')

def varint(b, i):
    v = k = 0
    while True:
        c = b[i]; i += 1; v |= (c & 127) << k; k += 7
        if c < 128: return v, i

def header(b, i=0):
    """The kind of block, and how many bytes the whole block takes, from its first bytes."""
    n = struct.unpack('>I', b[i:i + 4])[0]
    if n > 200: return None
    j, end, kind, size = i + 4, i + 4 + n, None, None
    while j < end:
        key, j = varint(b, j)
        if key == 10: ln, j = varint(b, j); kind = b[j:j + ln]; j += ln
        elif key == 18: ln, j = varint(b, j); j += ln
        elif key == 24: size, j = varint(b, j)
        else: return None
    return (kind, 4 + n + size) if kind in (b'OSMHeader', b'OSMData') and size else None

def first_after(a):
    """The first block that starts at or after a: its name is looked for, then checked by stepping on to the next one."""
    while a < SIZE:
        b = read(a, 4 << 20)
        for m in re.finditer(rb'\x0a\x07OSMData', b[:-300]):
            i = m.start() - 4
            if i < 0: continue
            h = header(b, i)
            if h and (a + i + h[1] >= SIZE or header(read(a + i + h[1], 220))): return a + i
        a += (4 << 20) - 400
    return SIZE

def chain(k):
    a, end, o = STARTS[k], STARTS[k + 1], []
    while a < end:
        h = header(read(a, 220)); o.append((a, h[1])); a += h[1]
    assert a == end, (k, a, end)
    return o

if __name__ == '__main__':
    SIZE = int(requests.head(URL, timeout=30).headers['Content-Length'])
    with ThreadPoolExecutor(CHAINS) as p:
        STARTS = sorted({0, *p.map(first_after, [SIZE * k // CHAINS for k in range(1, CHAINS)])}) + [SIZE]
        blocks = [b for o in p.map(chain, range(len(STARTS) - 1)) for b in o]
    assert all(a + n == b for (a, n), (b, _) in zip(blocks, blocks[1:])) and sum(blocks[-1]) == SIZE
    json.dump({'url': URL, 'size': SIZE, 'blocks': blocks}, open(OUT, 'w')); print(len(blocks), 'blocks, whole file covered')
