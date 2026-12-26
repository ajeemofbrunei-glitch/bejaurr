"""Named places within 1 km of each store, from OpenStreetMap by way of data-poi.js -> tools/places/inventory/landmarks.csv. Run from the repo folder: python3 tools/places/landmarks.py"""
import csv, math, re
KX, KY = 111320 * math.cos(math.radians(4.605)), 110574
S = dict(kb=(-9919, 1741), seria=(864, -1097), jerudong=(57291.3, -36840.2), gadong=(66450, -33367), airport=(69010, -37066), lambak=(70350.2, -39812.6), tilong=(73009.1, -39493.2))
K = dict(sight='sight', park='park', mosque='mosque or surau', school='school', hospital='clinic or hospital', public='public building', market='market', mall='shopping centre', fuel='petrol station', bus='bus stop or station', bank='bank', worship='place of worship', tower='tower')
rows = []
for l in open('data-poi.js', encoding='utf-8'):
    m = re.search(r'(\w+)\|(.+?)\|(-?[\d.]+),(-?[\d.]+)', l)
    if not m: continue
    x, y = float(m[3]), float(m[4])
    for s, (a, b) in S.items():
        d = math.hypot(x - a, y - b)
        if d <= 1000: rows.append([s, round(d), m[2], K.get(m[1], m[1]), f'{4.605 - y / KY:.6f}', f'{114.3175 + x / KX:.6f}', 'yes' if d <= 350 else 'no'])
rows.sort(key=lambda r: (list(S).index(r[0]), r[1]))
with open('tools/places/inventory/landmarks.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['store', 'metres from store', 'name', 'kind', 'latitude', 'longitude', 'inside the rebuilt 350 m']); w.writerows(rows)
print(len(rows))
