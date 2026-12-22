"""List and download free photos of buildings in Seria, Kuala Belait and Tutong from Wikimedia Commons, with licence and author."""
import json, urllib.request, urllib.parse, os, time, socket, sys
_gai = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _gai(*a, **k) if r[0] == socket.AF_INET] or _gai(*a, **k)
UA = {'User-Agent': 'bejaurr-build/1.0 (game textures; github.com/ajeemofbrunei-glitch/bejaurr)'}
API = 'https://commons.wikimedia.org/w/api.php'
def q(**p):
    p.update(format='json'); u = API + '?' + urllib.parse.urlencode(p)
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60) as r: return json.load(r)
        except Exception as e: print('retry', e); time.sleep(3)
    return {}
roots = sys.argv[1:] or ['Category:Kuala Belait', 'Category:Seria', 'Category:Pekan Tutong', 'Category:Tutong', 'Category:Shophouses in Brunei', 'Category:Buildings in Kuala Belait', 'Category:Jalan McKerron', 'Category:Jalan Pretty, Kuala Belait', 'Category:Jalan Bunga Raya', 'Category:Jalan Sultan', 'Category:Jalan Bendahari', 'Category:Jalan Dato Shahbandar', 'Category:Jalan Padang, Kuala Belait', 'Category:Jalan Jaya Negara']
seen, files, cats = set(), [], list(roots)
depth = {c: 0 for c in cats}
while cats:
    c = cats.pop(0)
    if c in seen: continue
    seen.add(c)
    cont = {}
    while True:
        r = q(action='query', list='categorymembers', cmtitle=c, cmtype='file|subcat', cmlimit=200, **cont)
        for m in r.get('query', {}).get('categorymembers', []):
            t = m['title']
            if t.startswith('Category:'):
                if depth[c] < 1 and any(w in t for w in ['Jalan', 'Buildings', 'Streets', 'Shophouse', 'Bandar', 'Pekan', 'Simpang']): depth[t] = depth[c] + 1; cats.append(t)
            elif t.lower().endswith(('.jpg', '.jpeg')) and not any(w in t.lower() for w in ['1945', '195', '196', 'dessert', 'rojak', 'porsche', 'sultan', 'majlis', 'dove', 'speciosa', 'map', 'aerial', 'night', 'ramah', 'acara', 'omar', 'bolkiah', 'yang_berhormat', 'pengiran']): files.append(t)
        if 'continue' in r: cont = {'cmcontinue': r['continue']['cmcontinue']}
        else: break
files = list(dict.fromkeys(files))[:160]; print('categories', len(seen), 'files', len(files), flush=True)
os.makedirs('facades', exist_ok=True)
meta = []
for i in range(0, len(files), 40):
    r = q(action='query', titles='|'.join(files[i:i + 40]), prop='imageinfo', iiprop='url|extmetadata|size', iiurlwidth=800)
    for pg in r.get('query', {}).get('pages', {}).values():
        ii = (pg.get('imageinfo') or [{}])[0]; em = ii.get('extmetadata', {})
        lic = em.get('LicenseShortName', {}).get('value', ''); art = em.get('Artist', {}).get('value', '')
        if not any(k in lic for k in ['CC BY', 'CC0', 'Public domain', 'CC-BY']) or 'NC' in lic or 'ND' in lic: continue
        meta.append({'title': pg['title'], 'thumb': ii.get('thumburl'), 'page': ii.get('descriptionurl'), 'licence': lic, 'author': art, 'w': ii.get('width'), 'h': ii.get('height')})
print('free', len(meta))
for k, m in enumerate(meta):
    fn = f'facades/{k:03d}.jpg'
    try:
        with urllib.request.urlopen(urllib.request.Request(m['thumb'], headers=UA), timeout=60) as r: open(fn, 'wb').write(r.read())
        m['file'] = fn
    except Exception as e: print('skip', m['title'], e)
json.dump(meta, open('facades/meta.json', 'w'), indent=1)
# contact sheets, 20 to a sheet, numbered
from PIL import Image, ImageDraw
ok = [m for m in meta if 'file' in m]
for s in range(0, len(ok), 20):
    sheet = Image.new('RGB', (5 * 300, 4 * 230), 'white'); d = ImageDraw.Draw(sheet)
    for j, m in enumerate(ok[s:s + 20]):
        im = Image.open(m['file']).convert('RGB'); im.thumbnail((296, 200)); x, y = (j % 5) * 300, (j // 5) * 230
        sheet.paste(im, (x + 2, y + 2)); d.text((x + 4, y + 206), m['file'][8:11] + ' ' + m['title'][5:45], fill='black')
    sheet.save(f'facades/sheet{s // 20:02d}.jpg', quality=80)
print('sheets', (len(ok) + 19) // 20)
