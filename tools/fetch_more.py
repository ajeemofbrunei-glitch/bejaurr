"""Download more CC0 textures: plaster walls and clay roof tiles (Poly Haven) and a lawn (ambientCG)."""
import io, json, os, urllib.request, zipfile
UA = {'User-Agent': 'bejaurr-build/1.0'}
OUT = 'assets/tex2'
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
        return r.read()
os.makedirs(OUT, exist_ok=True)
man = {'credit': 'Wall, roof and lawn textures from Poly Haven and ambientCG (CC0)', 'slots': {}}
for slot, aid in [('wall', 'painted_plaster_wall'), ('roof', 'clay_roof_tiles_02'), ('flat', 'concrete_wall_008')]:
    f = json.loads(get('https://api.polyhaven.com/files/' + aid))
    e = {}
    for key, name in [('Diffuse', 'diff'), ('nor_gl', 'nor'), ('Rough', 'rough')]:
        if key in f and '1k' in f[key] and 'jpg' in f[key]['1k']:
            fn = f'{slot}_{name}.jpg'; open(f'{OUT}/{fn}', 'wb').write(get(f[key]['1k']['jpg']['url'])); e[name] = fn
    man['slots'][slot] = e; print(slot, aid, e)
# ambientCG lawn
z = zipfile.ZipFile(io.BytesIO(get('https://ambientcg.com/get?file=Grass004_1K-JPG.zip')))
e = {}
for n in z.namelist():
    low = n.lower()
    for tag, name in [('_color', 'diff'), ('_normalgl', 'nor'), ('_roughness', 'rough')]:
        if tag in low and low.endswith('.jpg'):
            fn = f'lawn_{name}.jpg'; open(f'{OUT}/{fn}', 'wb').write(z.read(n)); e[name] = fn
man['slots']['lawn'] = e; print('lawn', e)
json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=1)
