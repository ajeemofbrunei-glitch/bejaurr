"""False hills, dips and wet roads from profile.json (every 5 m: x, y, ground, deck, water)."""
import json,math,sys,collections
W=sys.argv[1]; P=json.load(open(W+'/profile.json')); R=json.load(open(W+'/roads.json')); WAY={w['id']:w for w in R['ways']}
import importlib.util
F=json.load(open(W+'/o/geom.json'))
import numpy as np,shapely
from shapely import STRtree
from shapely.geometry import Point,shape
KX=111320*math.cos(math.radians(4.605));KY=110574
geo=lambda q: shapely.transform(shape(q),lambda c:np.stack([(c[:,0]-114.3175)*KX,-(c[:,1]-4.605)*KY],1))
D=[(f['properties']['name'].title().replace('Brunei Muara','Brunei-Muara'),shapely.make_valid(geo(f['geometry']))) for f in json.load(open(sys.argv[2]+'/survey2016_all_districts.geojson'))['features']]
dt=STRtree([d for _,d in D]); dist=lambda x,y: D[int(dt.query_nearest(Point(x,y))[0])][0]
main={'motorway','trunk','primary','secondary','tertiary'}; out={'steep':[],'wet':[]}; hist=collections.Counter()
for i,p in P.items():
    w=WAY[int(i)]; b=w['cls'].replace('_link',''); m=b in main; z=[(q[2]+q[3])/100 for q in p]; L=w['len']/max(1,len(p)-1); k=max(1,round(20/L)) if L else 1
    if w['len']>=20:
        gr=[abs(z[j+k]-z[j])/(L*k)*100 for j in range(len(z)-k)]
        if gr:
            mx=max(gr); lim=10 if b in('motorway','trunk','primary') else 13 if m else 20
            hist[b if m else 'small',min(60,int(mx//5)*5)]+=1
            if mx>lim:
                j=gr.index(mx); n=sum(v>lim for v in gr); out['steep'].append(dict(d=dist(p[j][0]/10,p[j][1]/10),way=w['id'],name=w['name'],cls=w['cls'],x=p[j][0]//10,y=p[j][1]//10,grade=round(mx),metres=round(n*L),deck=round(max(q[3] for q in p)/100,1),lo=round(min(z),1),hi=round(max(z),1),bridge=w['bridge'],over=round(mx/lim,2),main=m))
    if not w['bridge'] and not w['tunnel']:
        wet=[q for q in p if q[4] and q[3]<100]
        if len(wet)*L>12: q=wet[len(wet)//2]; out['wet'].append(dict(d=dist(q[0]/10,q[1]/10),way=w['id'],name=w['name'],cls=w['cls'],x=q[0]//10,y=q[1]//10,metres=round(len(wet)*L),ground=q[2]/100,main=m))
json.dump(out,open(W+'/o/hills.json','w'))
for k in out:
    c=collections.Counter((r['d'],r['main']) for r in out[k]); print(k,dict(c))
print(sorted(hist.items()))
for k in out:
    for d in('Brunei-Muara','Tutong','Belait','Temburong'):
        L=[r for r in out[k] if r['d']==d]; L.sort(key=lambda r:-(r.get('over') or r['metres'])*(3 if r['main'] else 1)); print('##',k,d,len(L)); 
        for r in L[:16]: print({q:v for q,v in r.items() if q not in('d','over')})
