# Fetch street-level photos of Brunei town centres from Mapillary (CC BY-SA 4.0) for shop-front textures.
# The access token comes from the MAPILLARY_TOKEN Actions secret and is never written anywhere.
import os, json, urllib.request, urllib.parse, io, time
from PIL import Image
TOK = os.environ['MLY']
TOWNS = {'kb': (114.1922, 4.5847), 'seria': (114.3188, 4.6120), 'tutong': (114.6510, 4.8058)}
os.makedirs('mapillary', exist_ok=True)
meta = []
def get(url):
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOK, 'User-Agent': 'bejaurr-build'})
    with urllib.request.urlopen(req, timeout=60) as r: return r.read()
for town, (lon, lat) in TOWNS.items():
    seen = 0
    for dx, dy in [(0, 0), (-.003, 0), (.003, 0), (0, -.003), (0, .003)]:
        d = .0015
        bbox = f'{lon+dx-d},{lat+dy-d},{lon+dx+d},{lat+dy+d}'
        q = urllib.parse.urlencode({'fields': 'id,thumb_1024_url,computed_compass_angle,captured_at,creator,is_pano,camera_type,geometry', 'bbox': bbox, 'limit': 60})
        try: j = json.loads(get('https://graph.mapillary.com/images?' + q))
        except Exception as e: print('query failed', town, type(e).__name__); continue
        for im in j.get('data', []):
            if im.get('is_pano') or seen >= 40: continue
            try:
                b = get(im['thumb_1024_url']); pic = Image.open(io.BytesIO(b)).convert('RGB')
            except Exception as e: print('img failed', type(e).__name__); continue
            fn = f'{town}_{len([m for m in meta if m["town"]==town]):03d}.jpg'
            pic.save('mapillary/' + fn, quality=86)
            meta.append({'file': fn, 'town': town, 'id': im['id'], 'creator': (im.get('creator') or {}).get('username', ''), 'captured_at': im.get('captured_at'), 'compass': im.get('computed_compass_angle'), 'lonlat': im.get('geometry', {}).get('coordinates'), 'page': 'https://www.mapillary.com/app/?pKey=' + str(im['id'])})
            seen += 1
            time.sleep(.2)
    print(town, seen)
json.dump(meta, open('mapillary/meta.json', 'w'), indent=1)
# contact sheets, 4x5 per sheet
from PIL import ImageDraw
for k in range(0, len(meta), 20):
    sheet = Image.new('RGB', (4 * 330, 5 * 270), 'white'); dr = ImageDraw.Draw(sheet)
    for i, m in enumerate(meta[k:k + 20]):
        im = Image.open('mapillary/' + m['file']); im.thumbnail((320, 240)); x, y = (i % 4) * 330, (i // 4) * 270
        sheet.paste(im, (x, y)); dr.text((x + 2, y + 245), m['file'], fill=(0, 0, 0))
    sheet.save(f'mapillary/sheet{k // 20:02d}.jpg', quality=80)
