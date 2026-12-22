import sys, math, json, struct
from PIL import Image
tiles, data_js, out = sys.argv[1], sys.argv[2], sys.argv[3]
TX0, TY0 = 6696, 3990
mos = Image.new('RGB', (768, 512))
for i, x in enumerate(range(6696, 6699)):
    for j, y in enumerate(range(3990, 3992)):
        mos.paste(Image.open(f'{tiles}/t_{x}_{y}.png').convert('RGB'), (i*256, j*256))
px = mos.load()
def elev(gx, gy):
    r, g, b = px[min(767, max(0, gx)), min(511, max(0, gy))]
    return r*256 + g + b/256 - 32768
def sample(lon, lat):
    fx = (lon+180)/360*8192*256 - TX0*256
    fy = (1 - math.asinh(math.tan(math.radians(lat)))/math.pi)/2*8192*256 - TY0*256
    x0, y0 = int(math.floor(fx)), int(math.floor(fy)); tx, ty = fx-x0, fy-y0
    a, b, c, d = elev(x0, y0), elev(x0+1, y0), elev(x0, y0+1), elev(x0+1, y0+1)
    return (a*(1-tx)+b*tx)*(1-ty) + (c*(1-tx)+d*tx)*ty
src = open(data_js).read()
ways_txt = src.split('window.SERIA_WAYS = `')[1].split('`')[0]
ways = [(l[0], [tuple(map(float, p.split(','))) for p in l[2:].split()]) for l in ways_txt.strip().split('\n')]
coast = [(6000, -3293)] + next(p for t, p in ways if t == 'C')
def coastY(x):
    if x >= coast[0][0]: return coast[0][1]
    for i in range(1, len(coast)):
        a, b = coast[i-1], coast[i]
        if x >= b[0]: return a[1] + (b[1]-a[1])*(x-a[0])/(b[0]-a[0])
    return coast[-1][1]
water = [p for t, p in ways if t == 'W' and len(p) > 3 and p[0] == p[-1]]
rivers = [p for t, p in ways if t == 'W' and not (len(p) > 3 and p[0] == p[-1])]
def inpoly(x, y, P):
    c = False; j = len(P)-1
    for i in range(len(P)):
        (ax, ay), (bx, by) = P[i], P[j]
        if (ay > y) != (by > y) and x < (bx-ax)*(y-ay)/(by-ay)+ax: c = not c
        j = i
    return c
def segd(x, y, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; l2 = dx*dx+dy*dy or 1
    t = max(0, min(1, ((x-a[0])*dx+(y-a[1])*dy)/l2))
    return math.hypot(x-a[0]-dx*t, y-a[1]-dy*t)
X0, Y0, STEP, NX, NY = -4600, -2500, 20, 486, 211
H = [[0.0]*NX for _ in range(NY)]
for j in range(NY):
    for i in range(NX):
        x, y = X0+i*STEP, Y0+j*STEP
        H[j][i] = max(0.0, sample(114.3175 + x/110960, 4.605 - y/110574))
def blur(H, r):
    k = [math.exp(-(t*t)/(2*(r/2)**2)) for t in range(-r, r+1)]; s = sum(k); k = [v/s for v in k]
    T = [[sum(H[j][min(NX-1, max(0, i+t))]*k[t+r] for t in range(-r, r+1)) for i in range(NX)] for j in range(NY)]
    return [[sum(T[min(NY-1, max(0, j+t))][i]*k[t+r] for t in range(-r, r+1)) for i in range(NX)] for j in range(NY)]
H = blur(H, 4)
# water: flatten rivers and ponds, fade to sea level at the coast
rsegs = [(p[k-1], p[k]) for p in rivers for k in range(1, len(p))]
for j in range(NY):
    for i in range(NX):
        x, y = X0+i*STEP, Y0+j*STEP
        d = y - coastY(x); f = 0 if d <= 0 else min(1, d/250); f = f*f*(3-2*f)
        h = H[j][i]*f
        dw = 1e9
        for a, b in rsegs:
            if abs(a[0]-x) < 400 or abs(b[0]-x) < 400: dw = min(dw, segd(x, y, a, b))
        if any(inpoly(x, y, P) for P in water): dw = 0
        if dw < 120:
            w = max(0, min(1, (dw-20)/100)); w = w*w*(3-2*w)
            h = 0.4*(1-w) + h*w
        H[j][i] = h
H = blur(H, 2)
flat = [H[j][i] for j in range(NY) for i in range(NX)]
open(out, 'wb').write(struct.pack('<%dH' % len(flat), *[int(round(max(0, v)*100)) for v in flat]))
json.dump({'x0': X0, 'y0': Y0, 'step': STEP, 'nx': NX, 'ny': NY, 'scale': 0.01, 'source': 'AWS Terrain Tiles (Mapzen terrarium), zoom 13, smoothed'}, open(out.replace('.bin', '.json'), 'w'))
print('min', round(min(flat), 1), 'max', round(max(flat), 1))
for x, y in [(144, -771), (-260, -635), (-1485, -223), (-3000, 300), (1700, -1300), (3700, -1980), (2000, 900), (4500, 60)]:
    i, j = int((x-X0)/STEP), int((y-Y0)/STEP); print((x, y), round(H[j][i], 1))
