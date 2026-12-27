import json,gzip,math,collections,shapely,numpy as np,pyarrow.parquet as pq
from shapely import STRtree
KX=111320*math.cos(math.radians(4.605)); KY=110574
toM=lambda g: shapely.transform(g,lambda c:np.stack([(c[:,0]-114.3175)*KX,-(c[:,1]-4.605)*KY],1))
G=json.load(open('/mnt/project-files/bejaurr-research-27-dec/out/perumahan/areas.geojson'))
KC={'government scheme':'g','government resettlement (perpindahan)':'p','private or other named estate (from the name)':'e','named housing area, operator not stated in OpenStreetMap':'h','staff or institutional housing (from the name)':'s','kampong':'k'}
A=[];AG=[];seen=set()
for f in G['features']:
    p=f['properties']; p['name']=p['name'].replace('STRKJ','STKRJ'); g=toM(shapely.make_valid(shapely.geometry.shape(f['geometry'])))
    key=(p['name'],KC[p['kind']])
    if key in seen: continue
    seen.add(key); c=g.representative_point()
    A.append([p['name'],KC[p['kind']],p['postcode'] or '',p['district'] or '',round(c.x),round(c.y)]); AG.append(g)
# smaller areas win (scheme inside kampong)
order=sorted(range(len(A)),key=lambda i:AG[i].area)
tree=STRtree(AG)
def area_of(pt):
    idx=tree.query(pt,predicate='within')
    if len(idx)==0: return -1
    return int(min(idx,key=lambda i:AG[i].area))
def area_k(pt):
    idx=[i for i in tree.query(pt,predicate='within') if A[i][1]=='k']
    return int(min(idx,key=lambda i:AG[i].area)) if idx else -1
R=json.load(gzip.open('/mnt/project-files/bejaurr-research-27-dec/osm_roads.json.gz'))
roads={}
for r in R:
    n=r['t'].get('name')
    if not n or len(r['p'])<2: continue
    L=shapely.LineString(r['p'])
    for i in tree.query(L,predicate='intersects'):
        part=L.intersection(AG[i])
        if part.length<10: continue
        k=(n,int(i))
        if k not in roads or part.length>roads[k][0]:
            m=part.interpolate(.5,normalized=True) if part.geom_type=='LineString' else max(part.geoms,key=lambda q:q.length).interpolate(.5,normalized=True)
            roads[k]=(part.length,round(m.x),round(m.y))
RD=[[n,i,x,y] for (n,i),(l,x,y) in roads.items()]
T=json.load(open('/home/user/w/pw/way_tags.json'))
B=pq.read_table('/home/user/w/ov/building.parquet',columns=['geometry','sources']).to_pylist()
NUM=[]
for r in B:
    s=r['sources'][0]
    if s['dataset']!='OpenStreetMap': continue
    t=T.get((s.get('record_id') or '').split('@')[0][1:])
    if not t or 'addr:housenumber' not in t: continue
    c=toM(shapely.from_wkb(r['geometry'])).centroid
    a=area_of(c)
    NUM.append([t['addr:housenumber'][:12],(t.get('addr:street') or '')[:40],a,round(c.x),round(c.y)])
out={'v':'2026-12-16 OpenStreetMap via Overture; areas, roads and house numbers only','a':A,'r':RD,'n':NUM}
s='// Homes search data for Bejaurr: housing areas, kampongs, named roads in them, and the house numbers that OpenStreetMap has. Made by tools/homes/homes_data.py.\n// (c) OpenStreetMap contributors, ODbL 1.0, by way of Overture Maps 2026-12-16.0. Postcodes: Buku Poskod, Jabatan Perkhidmatan Pos, 2018.\nwindow.BEJ_HOMES='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n'
open('/home/claude/bejaurr/data-homes.js','w').write(s)
print(len(A),len(RD),len(NUM),len(s)//1024,'KB', sum(1 for n in NUM if n[2]<0),'numbers outside areas')
