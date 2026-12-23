"""Pack rendered person views into one sheet per model: columns are views, rows are walk frames (frame 0 at the bottom)."""
import json, os, sys
from PIL import Image
out = 'assets/people'; os.makedirs(out, exist_ok=True)
man = {}
for name in sys.argv[1:]:
    p = f'/tmp/ppl/{name}'
    if not os.path.exists(p + '.json'): print('missing', name); continue
    info = json.load(open(p + '.json')); V, F = info['views'], info['frames']
    im0 = Image.open(f'{p}_f0_v0.png'); w, h = im0.size
    sheet = Image.new('RGBA', (w * V, h * F), (0, 0, 0, 0))
    for f in range(F):
        for v in range(V):
            im = Image.open(f'{p}_f{f}_v{v}.png').convert('RGBA')
            sheet.paste(im, (v * w, (F - 1 - f) * h))
    # keep colour under clear pixels so mipmaps don't fringe
    sheet.save(f'{out}/{name}.webp', 'WEBP', quality=88, method=6)
    man[name] = {'file': f'{name}.webp', 'w': info['w'], 'h': info['h'], 'views': V, 'frames': F}
    print(name, sheet.size, info)
json.dump(man, open(f'{out}/manifest.json', 'w'), indent=1)
