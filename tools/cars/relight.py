# The car pack's body pictures have light and shade painted in: roofs white, doors nearly black, so a red car had black doors.
# This takes that painted light out again: every spot is compared with other spots of the same car that face the same way at the same height.
# Lines between doors, handles, grilles and vents stay, as they are darker than what lies round them.   python3 -I tools/cars/relight.py [original textures] (writes assets/cars/textures/Body*_baseColor.jpg)
import json, sys, os, numpy as np
from PIL import Image, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'cars'); SRC = sys.argv[1] if len(sys.argv) > 1 else R + '/textures'
# runs on the original pack or on the slimmed one
G = json.load(open(R + '/scene.gltf')); B = open(R + '/scene.bin', 'rb').read(); info = json.load(open(R + '/cars.json'))
def acc(i):
    a = G['accessors'][i]; v = G['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; d = np.dtype({5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]); o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', d.itemsize * n)
    return np.ndarray((a['count'], n), d, B, o, (st, d.itemsize)).astype('f8' if d.kind == 'f' else 'i8')
def local(n):
    if 'matrix' in n: return np.array(n['matrix']).reshape(4, 4).T
    M = np.eye(4); x, y, z, w = n.get('rotation', [0, 0, 0, 1]); M[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]) @ np.diag(n.get('scale', [1, 1, 1])); M[:3, 3] = n.get('translation', [0, 0, 0]); return M
par = {c: i for i, n in enumerate(G['nodes']) for c in n.get('children', [])}
def world(i):
    M = local(G['nodes'][i])
    while i in par: i = par[i]; M = local(G['nodes'][i]) @ M
    return M
def meshes(i, out):
    n = G['nodes'][i]
    if 'mesh' in n: out.append((i, n['mesh']))
    for c in n.get('children', []): meshes(c, out)
    return out
N = 1024
for e in info:
    T = np.array(e['toLocal']).reshape(4, 4).T
    for ni, mi in meshes(e['body'], []):
        for p in G['meshes'][mi]['primitives']:
            m = G['materials'][p['material']]
            if not m['name'].lower().startswith('body'): continue
            uri = G['images'][G['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri']; f = os.path.basename(uri)
            M = T @ world(ni); P = acc(p['attributes']['POSITION']) @ M[:3, :3].T + M[:3, 3]; Q = acc(p['attributes']['NORMAL']) @ np.linalg.inv(M[:3, :3]); Q /= np.linalg.norm(Q, axis=1)[:, None] + 1e-9; UV = acc(p['attributes']['TEXCOORD_0']) % 1.0000001 * N; I = acc(p['indices']).reshape(-1, 3)
            im = np.asarray(Image.open(SRC + '/' + f).convert('L').resize((N, N)), 'f4') / 255; ny = np.zeros((N, N)); az = np.zeros((N, N)); ax = np.zeros((N, N)); hh = np.zeros((N, N)); on = np.zeros((N, N), bool)
            H = P[:, 1].max()
            for t in I:
                u = UV[t]; x0, y0 = np.floor(u.min(0)).astype(int); x1, y1 = np.ceil(u.max(0)).astype(int); x1 = min(x1, N - 1); y1 = min(y1, N - 1)
                if x1 - x0 > 900 or y1 - y0 > 900 or x1 < x0 or y1 < y0: continue
                X, Y = np.meshgrid(np.arange(x0, x1 + 1) + .5, np.arange(y0, y1 + 1) + .5); a, b, c = u; d = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
                if abs(d) < 1e-6: continue
                w1 = ((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; w2 = ((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; w0 = 1-w1-w2; k = (w0 >= -.02) & (w1 >= -.02) & (w2 >= -.02)
                if not k.any(): continue
                s = (slice(y0, y1 + 1), slice(x0, x1 + 1)); n = w0[..., None]*Q[t[0]]+w1[..., None]*Q[t[1]]+w2[..., None]*Q[t[2]]
                for A, v in ((ny, n[..., 1]), (az, np.abs(n[..., 2])), (ax, n[..., 0]), (hh, (w0*P[t[0], 1]+w1*P[t[1], 1]+w2*P[t[2], 1])/H)): A[s][k] = v[k]
                on[s] |= k
            # what light fell on a spot: the usual brightness of paint (80th of 100) among spots that face the same way at the same height
            key = np.clip(((ny + 1) * 4).astype(int), 0, 7) * 100 + np.clip((hh * 9).astype(int), 0, 8) * 10 + np.where(az > np.abs(ax), 0, np.where(ax > 0, 1, 2)); light = np.full((N, N), np.nan)
            allp = im[on]
            for q in np.unique(key[on]):
                k = on & (key == q)
                if k.sum() < 150: continue
                light[k] = np.percentile(im[k], 80)
            light = np.where(np.isnan(light), np.median(allp), light); light = np.where(on, light, im)
            # smooth between groups, inside the painted parts only
            def blur(A, r):
                k = np.exp(-np.arange(-2*r, 2*r+1)**2/(2*r*r)); k /= k.sum(); A = np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 0, A); return np.apply_along_axis(lambda v: np.convolve(v, k, 'same'), 1, A)
            W = blur(on.astype('f8'), 8) + 1e-6; light = blur(np.where(on, light, 0), 8) / W
            soft = np.asarray(Image.fromarray((im * 255).astype('u1')).filter(ImageFilter.MedianFilter(5)), 'f4') / 255; dark = np.clip((.3 - light) / .2, 0, 1); src = im * (1 - dark) + soft * dark # dark parts hold little: less grain when lifted
            r = np.clip(src / np.maximum(light, .02), 0, 1.35); r = np.where(r > .8, .8 + (r - .8) * .35, r) # keep the lines, calm the shine
            # broad soft shadows that are left: lifted by up to 2.6 times. Thin lines hardly move the average round them, so they stay; parts that are black all over stay black
            for rad in (22, 12):
                av = blur(np.where(on, r, 0), rad) / (blur(on.astype('f8'), rad) + 1e-6); go = np.clip((av - .16) / .14, 0, 1); r = np.where(on, r * (1 + go * (np.clip(.88 / np.maximum(av, .05), 1, 2.6) - 1)), r); r = np.where(r > .9, .9 + (r - .9) * .2, r)
            under = np.clip((-ny - .35) / .4, 0, 1); val = .9 * r * (1 - .8 * under)
            val = np.clip(val, 0, 1); val = np.where(on, val, .55); out = Image.fromarray((val * 255).astype('u1')).filter(ImageFilter.GaussianBlur(.6)); out.convert('RGB').save(R + '/textures/' + f, quality=86, optimize=True); print(e['name'], f, 'light', round(float(light[on].min()), 3), 'size', os.path.getsize(R + '/textures/' + f) // 1024, 'KB')
