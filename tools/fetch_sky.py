"""Download CC0 sky HDRIs from Poly Haven and turn them into JPG skies for Bejaurr.

Each sky is tone-mapped to a 2048x1024 equirectangular JPG. The manifest records where
the sun is in the image (u, v from the top left), the horizon colour for the fog, and
the brightness used, so the game can line its sun light up with the picture.
"""
import json, os, urllib.request
import numpy as np, cv2

SKIES = {
    'day_clear': ('kloofendal_48d_partly_cloudy_puresky', .62),
    'day_cloudy': ('kloofendal_overcast_puresky', .62),
    'day_rain': ('overcast_soil_puresky', .40),
    'sunset_clear': ('belfast_sunset_puresky', .48),
    'sunset_cloudy': ('kloppenheim_01_puresky', .42),
    'night_clear': ('kloppenheim_02_puresky', .05),
    'night_cloudy': ('kloppenheim_07_puresky', .04),
}
OUT = 'assets/sky'
UA = {'User-Agent': 'bejaurr-build/1.0'}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()

def aces(x):
    a, b, c, d, e = 2.51, .03, 2.43, .59, .14
    return np.clip(x * (a * x + b) / (x * (c * x + d) + e), 0, 1)

def srgb(x):
    return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - .055)

os.makedirs(OUT, exist_ok=True)
man = {'credit': 'Skies from Poly Haven (CC0)', 'skies': {}}
for slot, (aid, target) in SKIES.items():
    files = json.loads(get('https://api.polyhaven.com/files/' + aid))
    url = files['hdri']['2k']['hdr']['url']
    path = '/tmp/' + aid + '.hdr'
    open(path, 'wb').write(get(url))
    img = cv2.imread(path, cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32)  # RGB, linear
    h, w, _ = img.shape
    lum = img @ np.array([.2126, .7152, .0722], np.float32)
    upper = lum[: h // 2]
    # sun: centroid of the brightest 0.02% of the upper half
    thr = np.quantile(upper, .9998)
    ys, xs = np.nonzero(upper >= thr)
    su, sv = float(xs.mean() / w), float(ys.mean() / h)
    sun_strength = float(upper.max() / max(np.median(upper), 1e-6))
    # exposure so the median sky lands on the target brightness after tone mapping
    med = float(np.median(upper))
    lo, hi = 1e-4, 1e4
    for _ in range(60):
        mid = (lo * hi) ** .5
        if float(np.median(srgb(aces(upper * mid)))) < target: lo = mid
        else: hi = mid
    k = (lo * hi) ** .5
    ldr = srgb(aces(img * k))
    out = cv2.resize(ldr, (2048, 1024), interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'{OUT}/{slot}.jpg', (out[:, :, ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 86])
    band = ldr[int(h * .44): int(h * .5)].reshape(-1, 3).mean(0)
    zen = ldr[: int(h * .08)].reshape(-1, 3).mean(0)
    hexc = lambda c: '#%02x%02x%02x' % tuple(int(v * 255 + .5) for v in np.clip(c, 0, 1))
    man['skies'][slot] = {'file': slot + '.jpg', 'asset': aid, 'sun': [round(su, 4), round(sv, 4)], 'sunStrength': round(min(sun_strength, 1e5), 1),
                          'horizon': hexc(band), 'zenith': hexc(zen)}
    print(slot, aid, man['skies'][slot])
json.dump(man, open(f'{OUT}/manifest.json', 'w'), indent=1)
