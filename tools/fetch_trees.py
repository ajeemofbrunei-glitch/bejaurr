"""Download CC0 plant models (glTF, 1k textures) from Poly Haven for impostor rendering."""
import json, os, sys, urllib.request
UA = {'User-Agent': 'bejaurr-build/1.0'}
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=300) as r:
        return r.read()
for aid in sys.argv[1:]:
    f = json.loads(get('https://api.polyhaven.com/files/' + aid))['gltf']
    res = '1k' if '1k' in f else sorted(f)[0]
    g = f[res]['gltf']
    d = f'/tmp/models/{aid}'
    os.makedirs(d, exist_ok=True)
    open(f'{d}/{aid}.gltf', 'wb').write(get(g['url']))
    for rel, inc in g.get('include', {}).items():
        p = os.path.join(d, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, 'wb').write(get(inc['url']))
    print('downloaded', aid, res)
