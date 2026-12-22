"""Join impostor views into one WebP strip per plant and write assets/trees/manifest.json."""
import json, os, sys
import numpy as np
from PIL import Image

src, out = '/tmp/imp', 'assets/trees'
os.makedirs(out, exist_ok=True)
man = json.load(open(f'{out}/manifest.json')) if os.path.exists(f'{out}/manifest.json') else {'credit': 'Plant pictures rendered from free 3D models', 'plants': {}}
man['credit'] = 'Plant pictures rendered from Poly Haven models (CC0) and vinish.dev jungle models (CC BY 4.0)'
for aid in sys.argv[1:]:
    jf = f'{src}/{aid}.json'
    if not os.path.exists(jf): print('missing', aid); continue
    info = json.load(open(jf))
    ims = [np.asarray(Image.open(f'{src}/{aid}_{k}.png').convert('RGBA')).astype(np.float32) for k in range(info['frames'])]
    strip = np.concatenate(ims, axis=1)
    # bleed leaf colour into the see-through pixels so mipmaps don't get dark edges
    rgb, a = strip[..., :3], strip[..., 3:] / 255.
    acc, wsum = rgb * a, a.copy()
    for _ in range(12):
        acc = (acc + np.roll(acc, 1, 0) + np.roll(acc, -1, 0) + np.roll(acc, 1, 1) + np.roll(acc, -1, 1)) / 5
        wsum = (wsum + np.roll(wsum, 1, 0) + np.roll(wsum, -1, 0) + np.roll(wsum, 1, 1) + np.roll(wsum, -1, 1)) / 5
    fill = acc / np.maximum(wsum, 1e-4)
    rgb = np.where(a > .5, rgb, fill)
    img = Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), strip[..., 3:]], -1).astype(np.uint8), 'RGBA')
    img.save(f'{out}/{aid}.webp', 'WEBP', quality=88, method=6)
    man['plants'][aid] = {'file': aid + '.webp', 'w': round(info['w'], 3), 'h': round(info['h'], 3), 'frames': info['frames']}
    print(aid, man['plants'][aid], img.size)
json.dump(man, open(f'{out}/manifest.json', 'w'), indent=1)
