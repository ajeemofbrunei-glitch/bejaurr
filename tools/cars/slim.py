# Makes the picked cars (assets/cars2) and the car pack (assets/cars) smaller and cleaner. Run once on the files of commit df6d407:  python3 -B tools/cars/slim.py <folder with that commit's assets>
# - takes out the models' own wheels (wheels.js makes better ones), number plates, and every maker's badge, name and logo
# - takes out pictures nothing uses, and turns roughness pictures into small JPEGs
# - Cruiser '53: its panels were painted black in the picture and only the chrome took the paint; now the panels take it and the chrome stays chrome
import sys, os, json, io, re, struct, numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import glbx; from glbx import load, acc, worlds, comps
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); SRC = sys.argv[1]
def pic(im, mode, size=None, q=86):
    if size and max(im.size) > size: im = im.resize((size, im.size[1] * size // im.size[0]), Image.LANCZOS)
    b = io.BytesIO()
    if mode == 'png': im.save(b, 'PNG', optimize=True); return b.getvalue(), 'image/png'
    im.convert('RGB').save(b, 'JPEG', quality=q, optimize=True); return b.getvalue(), 'image/jpeg'
def write(path, prims, mats, texs, extras):
    # prims: (name, material index, {attribute: array}, indices); texs: [(bytes, mime)]
    J = {'asset': {'version': '2.0', 'generator': 'tools/cars/slim.py', 'extras': extras}, 'scene': 0, 'scenes': [{'nodes': list(range(len(prims)))}], 'nodes': [], 'meshes': [], 'accessors': [], 'bufferViews': [], 'materials': mats, 'buffers': [{}]}; out = bytearray()
    def view(b, tgt=None):
        while len(out) % 4: out.append(0)
        J['bufferViews'].append({'buffer': 0, 'byteOffset': len(out), 'byteLength': len(b), **({'target': tgt} if tgt else {})}); out.extend(b); return len(J['bufferViews']) - 1
    for name, m, A, I in prims:
        at = {}
        for k, a in A.items():
            t = {2: 'VEC2', 3: 'VEC3', 4: 'VEC4'}[a.shape[1]]
            if k == 'NORMAL': d = np.zeros((len(a), 4), 'i1'); d[:, :3] = np.round(np.clip(a, -1, 1) * 127); v = view(d.tobytes(), 34962); J['bufferViews'][v]['byteStride'] = 4; J['accessors'].append({'bufferView': v, 'componentType': 5120, 'normalized': True, 'count': len(a), 'type': t})
            else: J['accessors'].append({'bufferView': view(a.astype('<f4').tobytes(), 34962), 'componentType': 5126, 'count': len(a), 'type': t, **({'min': a.min(0).tolist(), 'max': a.max(0).tolist()} if k == 'POSITION' else {})})
            at[k] = len(J['accessors']) - 1
        J['accessors'].append({'bufferView': view(I.astype('<u2' if len(A['POSITION']) < 65536 else '<u4').tobytes(), 34963), 'componentType': 5123 if len(A['POSITION']) < 65536 else 5125, 'count': I.size, 'type': 'SCALAR'})
        J['meshes'].append({'name': name, 'primitives': [{'attributes': at, 'indices': len(J['accessors']) - 1, 'material': m}]}); J['nodes'].append({'name': name, 'mesh': len(J['meshes']) - 1})
    if texs: J['images'] = [{'bufferView': view(b), 'mimeType': mt} for b, mt in texs]; J['textures'] = [{'source': i, 'sampler': 0} for i in range(len(texs))]; J['samplers'] = [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}]
    while len(out) % 4: out.append(0)
    J['buffers'][0]['byteLength'] = len(out); js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(js) + 8 + len(out)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(out), 0x004E4942) + out)
def tidy(A, I): # only the corners that are used
    u, inv = np.unique(I, return_inverse=True); return {k: a[u] for k, a in A.items()}, inv.reshape(-1, 3)
DROP = {'stinger96': r'WheelStock|CaliperStock|Carbadges|Numberplates', 'phoenix93': r'^Wheel_', 'muscle': None, 'cruiser53': None, 'lowrider64': None, 'box4x4': r'Material\.015'}
TURN = {'stinger96': ('x', 1, 4.4), 'phoenix93': ('x', -1, 4.75), 'muscle': ('z', 1, 4.85), 'cruiser53': ('z', 1, 5.6), 'lowrider64': ('z', 1, 5.4), 'box4x4': ('z', 1, 4.85)}
ONLY = sys.argv[2:] # one or two of the six cars by name, and then the car pack is left alone
for car in ONLY or DROP:
    j, B = load(f'{SRC}/assets/cars2/{car}.glb'); W = worlds(j); P0 = []; wheels = []
    names = {}; par = {c: i for i, n in enumerate(j['nodes']) for c in n.get('children', [])}
    for i, n in enumerate(j['nodes']):
        if 'mesh' not in n: continue
        chain = []; k = i
        while True:
            chain.append(j['nodes'][k].get('name', ''))
            if k not in par: break
            k = par[k]
        for p in j['meshes'][n['mesh']]['primitives']:
            mn = j['materials'][p['material']]['name']; A = {k: acc(j, B, a).astype('f8') for k, a in p['attributes'].items() if k in ('POSITION', 'NORMAL', 'TEXCOORD_0')}; M = W[i]; A['POSITION'] = A['POSITION'] @ M[:3, :3].T + M[:3, 3]; q = A['NORMAL'] @ np.linalg.inv(M[:3, :3]); A['NORMAL'] = q / (np.linalg.norm(q, axis=1)[:, None] + 1e-12); I = acc(j, B, p['indices']).reshape(-1, 3).astype('i8')
            if np.linalg.det(M[:3, :3]) < 0: I = I[:, ::-1]
            P0.append([chain, mn, p['material'], A, I])
    allP = np.concatenate([x[3]['POSITION'] for x in P0]); lo, hi = allP.min(0), allP.max(0); S = hi - lo; ax = 0 if S[0] > S[2] else 2; other = 2 - ax; Lm = S[ax]
    keep = []
    for ch, mn, m, A, I in P0:
        P = A['POSITION']; a, b = P.min(0), P.max(0); d = b - a; c = (a + b) / 2
        isw = any(re.search('WheelStock|^Wheel_', x) for x in ch) or (car in ('muscle', 'lowrider64', 'box4x4') and .045 * Lm < d[1] < .2 * Lm and abs(d[ax] / d[1] - 1) < .2 and d[other] < .75 * d[1] and abs(c[other] - (lo + hi)[other] / 2) > .22 * S[other] and c[1] < lo[1] + .4 * S[1])
        if car == 'cruiser53' and mn == 'Interior':
            C = comps(P, I); rest = np.ones(len(I), bool)
            for q in np.unique(C):
                k = C == q; Q = P[np.unique(I[k])]
                if k.sum() == 1312: wheels.append((Q.min(0), Q.max(0))); rest &= ~k
            I = I[rest]; isw = False
        if isw: wheels.append((a, b)); continue
        if DROP[car] and (re.search(DROP[car], mn) or any(re.search(DROP[car], x) for x in ch)): continue
        keep.append([mn, m, A, I])
    # the four wheels, joined from their parts
    q = {}
    for a, b in wheels: k = ((a + b)[ax] > (lo + hi)[ax], (a + b)[other] > (lo + hi)[other]); q[k] = (np.minimum(q[k][0], a), np.maximum(q[k][1], b)) if k in q else (a, b)
    assert len(q) == 4, (car, len(q))
    # turned and scaled as the game wants it: nose along +x, real length in metres, the wheels on y = 0, the middle at 0
    AX, FR, LEN = TURN[car]; Pk = np.concatenate([x[2]['POSITION'][np.unique(x[3])] for x in keep] + [np.array(v) for v in q.values()]); lo, hi = Pk.min(0), Pk.max(0); sc = LEN / (hi - lo)[ax]; mid = (lo + hi) / 2; mid[1] = lo[1]
    Rm = {('x', 1): np.eye(3), ('x', -1): np.diag([-1., 1, -1]), ('z', 1): np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]), ('z', -1): np.array([[0, 0, -1.], [0, 1, 0], [1, 0, 0]])}[AX, FR]; go = lambda P: ((P - mid) * sc) @ Rm.T
    for x in keep: x[2]['POSITION'] = go(x[2]['POSITION']); x[2]['NORMAL'] = x[2]['NORMAL'] @ Rm.T
    whl = []
    for a, b in q.values(): u, v = go(a), go(b); c = (u + v) / 2; whl.append([round(float(t), 4) for t in (c[0], c[1], c[2], c[1], .26 if car == 'phoenix93' else abs(v - u)[2])]) # x, y, z, radius, width; the Phoenix's front wheels were modelled turned, so their own width is not in the file
    ext = {'wheels': sorted(whl, key=lambda w: (-w[0], w[2])), 'height': round(float((hi - lo)[1] * sc), 4), 'width': round(float((hi - lo)[2 - ax] * sc), 4)}
    mats, texs, done = [], [], {}; prims = []
    def tex(i, kind, edit=None):
        key = (i, kind, edit)
        if key in done: return done[key]
        src = j['images'][j['textures'][i]['source']]; v = j['bufferViews'][src['bufferView']]; im = Image.open(io.BytesIO(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])); im.load()
        if edit: im = EDIT[edit](im)
        a = im.mode in ('RGBA', 'LA', 'P') and np.asarray(im.convert('RGBA'))[..., 3].min() < 250
        texs.append(pic(im, 'png' if a and kind == 'base' else 'jpg', 1024 if kind == 'base' else 512, 88 if kind == 'base' else 84)); done[key] = len(texs) - 1; return done[key]
    def material(m, edit=None, name=None):
        s = j['materials'][m]; o = {k: s[k] for k in ('alphaMode', 'alphaCutoff', 'doubleSided', 'emissiveFactor') if k in s}; o['name'] = name or s['name']; p = s.get('pbrMetallicRoughness', {}); r = {k: p[k] for k in ('baseColorFactor', 'metallicFactor', 'roughnessFactor') if k in p}
        if 'baseColorTexture' in p: r['baseColorTexture'] = {'index': tex(p['baseColorTexture']['index'], 'base', edit)}
        if 'metallicRoughnessTexture' in p: r['metallicRoughnessTexture'] = {'index': tex(p['metallicRoughnessTexture']['index'], 'mr')}
        if 'normalTexture' in s and name != 'Body': o['normalTexture'] = {'index': tex(s['normalTexture']['index'], 'n')}
        o['pbrMetallicRoughness'] = r; mats.append(o); return len(mats) - 1
    def script(o, v): # the name written over the chrome strip on both front wings, and the web address on the number plates
        for y in range(192, 274):
            x = 104 - (y - 200) * .175
            for a, b in ((x + 2.6, x + 16), (608 - x - 16, 608 - x - 2.6)): o[y, int(round(a)):int(round(b))] = v
        o[662:708, 760:948] = 1.
    def cruiser(im): # panels light, so that they take the paint; names, emblems and the maker's web address gone
        a = np.asarray(im.convert('L').filter(ImageFilter.MedianFilter(3)), 'f4') / 255; o = np.where((a > .08) & (a < .32), .86 + (a - .13) * .6, np.where(a <= .08, a * .3, .7)); script(o, .86); o[int(.835 * a.shape[0]):int(.91 * a.shape[0]), int(.25 * a.shape[1]):int(.34 * a.shape[1])] = .86; o[int(.05 * a.shape[0]):int(.085 * a.shape[0]), int(.27 * a.shape[1]):int(.33 * a.shape[1])] = .86; g = Image.fromarray((np.clip(o, 0, 1) * 255).astype('u1')); return g
    def chrome(im): # the chrome alone: everything else is cut out; its colour spreads a few dots over the edge
        a = np.asarray(im.convert('L').filter(ImageFilter.MedianFilter(3))).copy(); script(a, 33); a[662:708, 760:948] = 250; h = len(a); a[int(.835 * h):int(.91 * h), int(.25 * h):int(.34 * h)] = 33; a[int(.05 * h):int(.085 * h), int(.27 * h):int(.33 * h)] = 33; c = Image.fromarray(a); m = Image.fromarray(np.clip((a / 255. - .42) * 3 + .5, 0, 1).__mul__(255).astype('u1')); return Image.merge('RGBA', [c.filter(ImageFilter.MaxFilter(9))] * 3 + [m])
    def phoenix(im): # the emblem on both doors and the tail
        im = im.convert('RGB'); W, H = im.size
        for x0, y0, x1, y1 in [(.585, .29, .65, .345), (.585, .905, .65, .965), (.012, .575, .05, .665)]:
            b = [int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)]; a = np.asarray(im).copy(); c = np.median(np.concatenate([a[b[1]:b[3], b[0] - 4:b[0]].reshape(-1, 3), a[b[1]:b[3], b[2]:b[2] + 4].reshape(-1, 3)]), 0); a[b[1]:b[3], b[0]:b[2]] = c; im = Image.fromarray(a)
        return im
    EDIT = {'cruiser': cruiser, 'chrome': chrome, 'phoenix': phoenix}; cache = {}
    for mn, m, A, I in keep:
        if car == 'cruiser53' and mn == 'Body':
            t = j['images'][j['textures'][j['materials'][m]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; v = j['bufferViews'][t['bufferView']]; g = np.asarray(Image.open(io.BytesIO(B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).convert('L'), 'f4') / 255
            g = g.copy(); h_ = len(g); g[int(.835 * h_):int(.91 * h_), int(.25 * h_):int(.34 * h_)] = .13; g[int(.05 * h_):int(.085 * h_), int(.27 * h_):int(.33 * h_)] = .13; g = np.asarray(Image.fromarray((g * 255).astype('u1')).filter(ImageFilter.MedianFilter(3)), 'f4') / 255; script(g, .13) # where the emblems were
            # chrome or panel: a triangle that holds both is in both, and the chrome lies a millimetre above the paint with the rest of it cut out by the picture, so its edge is as sharp as the picture
            bary = np.array([[a, b, 12 - a - b] for a in range(13) for b in range(13 - a)], 'f8') / 12; uv = np.einsum('sc,tcd->tsd', bary, A['TEXCOORD_0'][I]); ch_ = (g[np.clip((uv[..., 1] % 1 * h_).astype(int), 0, h_ - 1), np.clip((uv[..., 0] % 1 * h_).astype(int), 0, h_ - 1)] > .42).mean(1)
            for sel, e, nm in ((ch_ < .97, 'cruiser', 'Body'), (ch_ > .003, 'chrome', 'Chrome')):
                a, i2 = tidy(A, I[sel]); print(nm, len(i2), 'triangles')
                if e == 'chrome': a['POSITION'] = (a['POSITION'] + a['NORMAL'] * .0015).astype('f4')
                o = material(m, e, nm); prims.append((nm, o, a, i2))
                if e == 'chrome': mats[o].update(alphaMode='MASK', alphaCutoff=.5)
            continue
        e = 'phoenix' if mn == 'Body_Phoenix93' else None; key = (m, e)
        if key not in cache: cache[key] = material(m, e)
        if 'baseColorTexture' not in j['materials'][m].get('pbrMetallicRoughness', {}): A = {k: v for k, v in A.items() if k != 'TEXCOORD_0'}
        a, i2 = tidy(A, I); prims.append((mn, cache[key], a, i2))
    out = f'{HERE}/assets/cars2/{car}.glb'; write(out, prims, mats, texs, ext); print(car, os.path.getsize(f'{SRC}/assets/cars2/{car}.glb') // 1024, 'KB ->', os.path.getsize(out) // 1024, 'KB', len(prims), 'pieces', ext)

if ONLY: sys.exit()

# ---------- the car pack: its wheels go, with their pictures; cars.json gets each tyre's width ----------
G = json.load(open(f'{SRC}/assets/cars/scene.gltf')); B = open(f'{SRC}/assets/cars/scene.bin', 'rb').read(); info = json.load(open(f'{SRC}/assets/cars/cars.json')); W = worlds(G); gone = set()
def under(i): return [i] + [k for c in G['nodes'][i].get('children', []) for k in under(c)]
for e in info:
    M = np.array(e['toLocal']).reshape(4, 4).T
    for w in e['wheels']:
        z = [];
        for k in under(w['node']):
            if 'mesh' in G['nodes'][k]:
                gone.add(k)
                for p in G['meshes'][G['nodes'][k]['mesh']]['primitives']: P = acc(G, B, p['attributes']['POSITION']); T = M @ W[k]; z += [(P @ T[:3, :3].T + T[:3, 3])[:, 2]]
        z = np.concatenate(z); w['w'] = round(float(z.max() - z.min()), 4); del w['node']
for k in gone: del G['nodes'][k]['mesh']
def packed(L, users): # keep only the entries that are used, and point the users at their new places
    used = sorted({u[k] for u, k in users}); at = {o: n for n, o in enumerate(used)}
    for u, k in users: u[k] = at[u[k]]
    return [L[o] for o in used]
G['meshes'] = packed(G['meshes'], [(n, 'mesh') for n in G['nodes'] if 'mesh' in n]); pr = [p for m in G['meshes'] for p in m['primitives']]
for p in pr: p['attributes'].pop('TANGENT', None)
G['materials'] = packed(G['materials'], [(p, 'material') for p in pr]); refs = []
def find(o):
    for k, v in o.items():
        if k.endswith('Texture'): refs.append((v, 'index'))
        elif isinstance(v, dict): find(v)
for m in G['materials']: find(m)
G['textures'] = packed(G['textures'], refs); G['images'] = packed(G['images'], [(t, 'source') for t in G['textures']]); G['accessors'] = packed(G['accessors'], [(p['attributes'], k) for p in pr for k in p['attributes']] + [(p, 'indices') for p in pr])
out = bytearray(); views = []
for a in G['accessors']:
    v = G['bufferViews'][a['bufferView']]; d = np.dtype(glbx.CT[a['componentType']]); n = glbx.NC[a['type']]; x = np.array(np.ndarray((a['count'], n), d, B, v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', d.itemsize * n), d.itemsize)))
    while len(out) % 4: out.append(0)
    views.append({'buffer': 0, 'byteOffset': len(out), 'byteLength': x.nbytes, **({'target': v['target']} if 'target' in v else {})}); out.extend(x.tobytes()); a['bufferView'] = len(views) - 1; a.pop('byteOffset', None)
while len(out) % 4: out.append(0)
G['bufferViews'] = views; G['buffers'] = [{'uri': 'scene.bin', 'byteLength': len(out)}]; D = f'{HERE}/assets/cars'
open(D + '/scene.bin', 'wb').write(out); json.dump(G, open(D + '/scene.gltf', 'w'), separators=(',', ':')); json.dump(info, open(D + '/cars.json', 'w')); used = {os.path.basename(i['uri']) for i in G['images']}
for f in os.listdir(D + '/textures'):
    if f not in used: os.remove(D + '/textures/' + f); print('out:', f)
print('pack', len(B) // 1024, 'KB ->', len(out) // 1024, 'KB', len(G['meshes']), 'pieces')
