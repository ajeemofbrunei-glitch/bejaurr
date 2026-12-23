# Print what OpenStreetMap says about each spot where a road meets a highway flat in the game: bridges, signals, roundabouts
import json, math, socket, time, urllib.parse, urllib.request
_orig = socket.getaddrinfo
socket.getaddrinfo = lambda *a, **k: [r for r in _orig(*a, **k) if r[0] == socket.AF_INET]
PTS = [(-10349,3786),(1698,980),(5060,10),(5037,67),(16937,-5252),(16917,-5387),(29086,-14251),(36778,-21895),(38828,-23875),(40159,-23897),(39793,-23827),(44598,-25007),(53363,-33263),(58594,-30043),(58833,-29203),(58625,-28476),(58559,-31542),(58248,-36737),(58587,-34712),(60648,-34993),(60809,-34948),(61852,-32713),(58130,-38462)]
for x, y in PTS:
    lat = 4.605 - y / 110574; lon = 114.3175 + x / (111320 * math.cos(math.radians(lat)))
    q = f'[out:json][timeout:25];(way(around:90,{lat:.6f},{lon:.6f})[highway];node(around:120,{lat:.6f},{lon:.6f})[highway~"traffic_signals|motorway_junction|stop|give_way"];);out tags;'
    EPS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://maps.mail.ru/osm/tools/overpass/api/interpreter']
    for tries in range(8):
        try:
            d = json.load(urllib.request.urlopen(EPS[tries % len(EPS)], urllib.parse.urlencode({'data': q}).encode(), timeout=30)); break
        except Exception as e:
            print('retry', EPS[tries % len(EPS)], e, flush=True); time.sleep(3)
    else:
        print('PT', x, y, 'FAILED'); continue
    print('PT', x, y, f'{lat:.5f},{lon:.5f}', flush=True)
    for e in d['elements']:
        t = e.get('tags', {})
        print('   ', e['type'], t.get('highway'), '|', t.get('name', ''), '|', 'bridge' if t.get('bridge') else '', 'layer=' + t['layer'] if 'layer' in t else '', t.get('junction', ''), 'oneway' if t.get('oneway') == 'yes' else '')
    time.sleep(2)
