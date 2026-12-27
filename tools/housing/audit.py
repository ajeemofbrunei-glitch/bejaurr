import json,math,re,sys,shapely,numpy as np,pyarrow.parquet as pq
from shapely import STRtree
KX=111320*math.cos(math.radians(4.605));KY=110574
toM=lambda g:shapely.transform(g,lambda c:np.stack([(c[:,0]-114.3175)*KX,-(c[:,1]-4.605)*KY],1))
S='/mnt/project-files/buildings-source-data/'
H=json.loads(re.search(r'BEJ_HOMES=(.*?);?\s*$',open('/home/user/ds/data-homes.js').read(),re.S).group(1))
lu={}
for r in pq.read_table(S+'ov_land_use.parquet',columns=['names','class','geometry']).to_pylist():
    n=(r['names'] or {}).get('primary')
    if n and r['class']=='residential': lu.setdefault(n,[]).append(shapely.make_valid(toM(shapely.from_wkb(r['geometry']))))
areas=[]
for a in H['a']:
    if a[1]not in'gp':continue
    p=shapely.Point(a[4],a[5]);g=next((q for q in lu.get(a[0],[]) if q.distance(p)<600),None)
    areas.append((a,g or p.buffer(300),'outline' if g is not None else '300 m round'))
ll=shapely.box(114,4.45,115.1,5.1)
b=pq.read_table(S+'ov_building.parquet',columns=['geometry']).column(0).to_pylist()
c=shapely.centroid(shapely.from_wkb(np.array(b,dtype=object)));bx=(shapely.get_x(c)-114.3175)*KX;by=-(shapely.get_y(c)-4.605)*KY;BT=STRtree(shapely.points(bx,by))
G=np.array(json.load(open('boxes.json')));GT=STRtree(shapely.points(G[:,0],G[:,1]))
L=[l for l in json.load(open('links.json'))];seen={}
for l in L: seen.setdefault((l['w'],tuple(sorted((tuple(l['p'][0]),tuple(l['p'][-1]))))),l)
L=list(seen.values());LG=[shapely.LineString(l['p']) for l in L if len(l['p'])>1 and l['p'][0]!=l['p'][-1] or len(l['p'])>2];LT=STRtree(LG)
seg=pq.read_table(S+'ov_segment.parquet',columns=['subtype','class','subclass','geometry']).to_pylist()
RG=[toM(shapely.from_wkb(s['geometry'])) for s in seg if s['subtype']=='road' and s['class'] in('motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street')];RT=STRtree(RG)
rows=[]
for a,g,how in areas:
    real=[RG[i].intersection(g) for i in RT.query(g,'intersects')];km=sum(x.length for x in real)/1e3
    near=shapely.union_all([LG[i].buffer(12) for i in LT.query(g.buffer(30),'intersects')]) if len(LT.query(g.buffer(30),'intersects')) else shapely.Point(0,0).buffer(.1)
    got=sum(x.intersection(near).length for x in real)/1e3
    rows.append(dict(name=a[0],kind=a[1],d=a[3],x=a[4],y=a[5],how=how,km=round(km,2),game=round(got,2),houses=len(BT.query(g,'contains')),drawn=len(GT.query(g,'contains'))))
json.dump(rows,open('audit.json','w'))
for r in sorted(rows,key=lambda r:r['drawn']/max(r['houses'],1)): print(f"{r['name'][:44]:44} {r['d'][:7]:7} {r['x']},{r['y']} {r['how'][:7]} road {r['km']} in game {r['game']} | real bld {r['houses']} drawn {r['drawn']}")
print('all',len(b),'drawn',len(G))
