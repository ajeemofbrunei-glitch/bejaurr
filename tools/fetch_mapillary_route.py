# Fetch street-level photos along Bejaurr's highways and into Bandar from Mapillary (CC BY-SA 4.0), to learn what each stretch looks like.
# The access token comes from the MAPILLARY_TOKEN Actions secret and is never written anywhere.
import os, json, urllib.request, urllib.parse, io, time
from PIL import Image, ImageDraw
TOK = os.environ['MLY']
PTS = [[114.20732,4.55965],[114.225,4.57026],[114.22696,4.57196],[114.25407,4.58019],[114.28297,4.57882],[114.30035,4.58431],[114.32542,4.59275],[114.33293,4.59606],[114.35852,4.60467],[114.38046,4.60824],[114.39823,4.61561],[114.39987,4.61637],[114.42358,4.62892],[114.44153,4.63949],[114.4673,4.65126],[114.4885,4.65157],[114.51764,4.65817],[114.52939,4.67252],[114.53189,4.6741],[114.55377,4.68655],[114.56288,4.69376],[114.57691,4.70679],[114.57704,4.70672],[114.58358,4.73662],[114.60282,4.73757],[114.6251,4.75114],[114.62807,4.75233],[114.64568,4.763],[114.64895,4.80301],[114.6546,4.77558],[114.66021,4.82248],[114.66687,4.82124],[114.67483,4.81964],[114.68935,4.83009],[114.72215,4.83071],[114.74409,4.83221],[114.75727,4.83198],[114.77704,4.84537],[114.77953,4.85002],[114.78732,4.86914],[114.79444,4.89643],[114.82066,4.93266],[114.82398,4.93435],[114.83397,4.9394],[114.83687,4.89891],[114.83822,4.92658],[114.83883,4.88559],[114.84644,4.86467],[114.84748,4.87005],[114.84984,4.91786],[114.85247,4.96115],[114.86974,4.91274],[114.86989,4.97027],[114.87152,4.90962],[114.88373,4.93293],[114.88883,4.88706],[114.89052,4.97899],[114.89204,4.88479],[114.89222,4.93244],[114.89271,4.98012],[114.89585,4.93419],[114.91587,4.98752],[114.91785,4.95015],[114.92001,4.91085],[114.92089,4.89767],[114.92201,4.95837],[114.93995,4.94819],[114.94807,4.95554],[114.95475,4.98643],[114.95967,4.95268],[114.9601,4.98552]]
EXTRA = [(114.9270, 4.9050), (114.9400, 4.8900), (114.9480, 4.9100), (114.9600, 4.9300), (114.9300, 4.8800), (114.9100, 4.8700)]  # Gadong, Bandar centre, Kiulap, Berakas, Jalan Tutong, Kiarong
os.makedirs('mapillary_route', exist_ok=True)
meta = []
def get(url):
    req = urllib.request.Request(url, headers={'Authorization': 'OAuth ' + TOK, 'User-Agent': 'bejaurr-build'})
    with urllib.request.urlopen(req, timeout=60) as r: return r.read()
for k, (lon, lat) in enumerate(PTS + EXTRA):
    d = .0012
    q = urllib.parse.urlencode({'fields': 'id,thumb_1024_url,computed_compass_angle,captured_at,creator,is_pano,geometry', 'bbox': f'{lon-d},{lat-d},{lon+d},{lat+d}', 'limit': 20})
    try: j = json.loads(get('https://graph.mapillary.com/images?' + q))
    except Exception as e: print('query failed', k, type(e).__name__); continue
    ims = sorted([i for i in j.get('data', []) if not i.get('is_pano')], key=lambda i: -(i.get('captured_at') or 0))[:2]
    for im in ims:
        try: pic = Image.open(io.BytesIO(get(im['thumb_1024_url']))).convert('RGB')
        except Exception as e: print('img failed', type(e).__name__); continue
        fn = f'r{k:03d}_{len(meta):03d}.jpg'; pic.save('mapillary_route/' + fn, quality=84)
        meta.append({'file': fn, 'pt': k, 'id': im['id'], 'creator': (im.get('creator') or {}).get('username', ''), 'captured_at': im.get('captured_at'), 'compass': im.get('computed_compass_angle'), 'lonlat': im.get('geometry', {}).get('coordinates'), 'page': 'https://www.mapillary.com/app/?pKey=' + str(im['id'])})
        time.sleep(.2)
    print(k, len(ims), flush=True)
json.dump(meta, open('mapillary_route/meta.json', 'w'), indent=1)
for s in range(0, len(meta), 12):
    sheet = Image.new('RGB', (4 * 400, 3 * 320), 'white'); dr = ImageDraw.Draw(sheet)
    for i, m in enumerate(meta[s:s + 12]):
        im = Image.open('mapillary_route/' + m['file']); im.thumbnail((396, 296)); x, y = (i % 4) * 400, (i // 4) * 320
        sheet.paste(im, (x, y)); dr.text((x + 2, y + 300), m['file'], fill=(0, 0, 0))
    sheet.save(f'mapillary_route/sheet{s // 12:02d}.jpg', quality=78)
print('photos', len(meta))
