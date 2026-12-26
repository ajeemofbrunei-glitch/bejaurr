# Fetch street-level photos of Bandar Seri Begawan's town centre from Mapillary (CC BY-SA 4.0), to get its signs and shop fronts right.
# The access token comes from the MAPILLARY_TOKEN Actions secret and is never written anywhere. Every photo kept is credited in credits.json.
import os, json, urllib.request, urllib.parse, io, time
from PIL import Image
TOK = os.environ['MLY']
os.makedirs('mapillary_bsb', exist_ok=True)
meta, seen = [], set()
def get(url):
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOK, 'User-Agent': 'bejaurr-build'})
    with urllib.request.urlopen(req, timeout=60) as r: return r.read()
lon = lambda x: x / 110960.6 + 114.3175; lat = lambda y: 4.605 - y / 110574
pts = [(x, y) for x in range(68700, 70101, 200) for y in range(-32100, -30999, 200)]
for k, (x, y) in enumerate(pts):
    d = .0008; lo, la = lon(x), lat(y)
    q = urllib.parse.urlencode({'fields': 'id,thumb_1024_url,computed_compass_angle,compass_angle,captured_at,creator,is_pano,geometry,camera_type', 'bbox': f'{lo-d},{la-d},{lo+d},{la+d}', 'limit': 40})
    try: j = json.loads(get('https://graph.mapillary.com/images?' + q))
    except Exception as e: print('query failed', k, type(e).__name__); continue
    ims = sorted([i for i in j.get('data', []) if not i.get('is_pano') and i['id'] not in seen], key=lambda i: -(i.get('captured_at') or 0))[:4]
    for im in ims:
        try: pic = Image.open(io.BytesIO(get(im['thumb_1024_url']))).convert('RGB')
        except Exception as e: print('img failed', type(e).__name__); continue
        seen.add(im['id']); fn = f'b{k:03d}_{len(meta):03d}.jpg'; pic.save('mapillary_bsb/' + fn, quality=84)
        c = im.get('geometry', {}).get('coordinates') or [lo, la]
        meta.append({'file': fn, 'id': im['id'], 'creator': (im.get('creator') or {}).get('username', ''), 'captured_at': im.get('captured_at'), 'compass': im.get('computed_compass_angle') or im.get('compass_angle'),
                     'game_xy': [round((c[0] - 114.3175) * 110960.6), round(-(c[1] - 4.605) * 110574)], 'page': 'https://www.mapillary.com/app/?pKey=' + str(im['id']), 'licence': 'CC BY-SA 4.0'})
        time.sleep(.2)
    print(k, len(ims), flush=True)
json.dump(meta, open('mapillary_bsb/credits.json', 'w'), indent=1)
print('photos', len(meta))
