import json,gzip,re,sys
exec(open('/tmp/w/area.py').read().split("for n,q in(")[0])
from shapely.geometry import LineString
q=A2.buffer(0).difference(tj.union(bel).buffer(0)); q=max(getattr(q,'geoms',[q]),key=lambda q:q.area);q=Polygon(q.exterior)
E=[[round(x),round(y)] for x,y in q.exterior.coords[:-1]];E=[p for i,p in enumerate(E) if p!=E[i-1]];P=Polygon(E)
assert P.is_valid;print('edge points',len(E),'overlap',P.intersection(tj).area,'km2',P.area/1e6,P.bounds)
boxes=[];y=P.bounds[1]
while y<P.bounds[3]:
    z=min(y+1000,P.bounds[3]);c=P.intersection(box(-1e6,y+1,1e6,z-1))
    for k in getattr(c,'geoms',[c]):
        if k.geom_type!='Polygon' or k.area<50:continue
        x0,_,x1,_=k.bounds;boxes.append([round(4.605-(z-1)/KY,5),round(114.3175+x0/KX,5),round(4.605-(y+1)/KY,5),round(114.3175+x1/KX,5)])
    y=z
B=json.loads(gzip.open('/tmp/w/miri-raw.json.gz').read())
C=json.loads(gzip.open('/tmp/w/miri-raw3.json.gz').read()) # the streets round the by-pass, fetched on 28 December 2026
for k in('nodes','node_tags'):B[k].update(C[k])
_h={w['id'] for w in B['ways']};B['ways']+=[w for w in C['ways'] if w['id'] not in _h];_h={r['id'] for r in B['restrictions']};B['restrictions']+=[r for r in C['restrictions'] if r['id'] not in _h]
N=B['nodes']
J=json.load(open('/home/user/s3/stage3/areas.json'));J['miri']={'name':'Miri: the Malaysian border to Emart Riam','file':'data-miri-topology.js','boxes':boxes,'ways':[],'edge':E,'keep':[]}
K2=K|{k+'_link' for k in K}
# the two sides of Malaysia's border post: the map calls its lanes service roads, so they are taken in by hand (one outer lane on each side and the middle one)
LANES={285181675,285181677,398764765,285181678,285181680,285184939,285184941,285184951,285184948,285184949}
# Closed on the map of 21 December 2026, open in the game. Jalan Riam's culvert (1307997324): open again since 11 December 2026 (dayakdaily.com, 12 December 2026). The end of the Miri By Pass and its crossing with Jalan Riam:
# shut for new concrete from 14 November 2026 to 14 January 2027 only (dayakdaily.com), so the game has the road as it is before and after
REOPENED={261631447,1307540788,1307540789,1583676840,1307997324,1075988776,1075988782,1307540790,1583676838,1583676839};SLIPS={817386626,817386627,817386628,817386629}
# the Riam traffic lights (dayakdaily.com, 26 February 2024 and November 2026) are not on the map: the two points in the middle of that crossing
for n in next(w for w in B['ways'] if w['id']==261631447)['nodes'][::1]:B['node_tags'].setdefault(str(n),{})['highway']='traffic_signals'
# left out: a bus lane at the border post
SHUT={1234895668}
for w in B['ways']:
    if w['id'] in LANES:w['tags']['highway']='unclassified'
    if w['id'] in REOPENED:w['tags']['highway']='secondary';w['tags'].pop('construction',None);w['tags'].pop('access',None)
    if w['id'] in SLIPS:w['tags']['highway']='secondary_link'
B['ways']=[w for w in B['ways'] if w['id'] not in SHUT]
# the way in, the car park lanes and the way out at the two Emarts: service roads on the map
import pickle as _p
_b=unary_union([transform(g,wkb.loads(b['geometry'])).buffer(-1) for b in _p.load(open('/tmp/w/miri/base-building.pkl','rb')) if 114.00<b['bbox']['xmin']<114.05 and 4.474<b['bbox']['ymin']<4.484 or 113.985<b['bbox']['xmin']<114.0 and 4.338<b['bbox']['ymin']<4.35])
for w in B['ways']:
    if w['tags'].get('highway')!='service' or w['tags'].get('access') in('private','no'):continue
    p=LineString([g(*N[str(n)][:2]) for n in w['nodes'] if str(n) in N]) if len(w['nodes'])>1 else None
    if p is None or any(B['node_tags'].get(str(n),{}).get('barrier') in('gate','block','bollard') for n in w['nodes']):continue
    if p.within(box(-36215,28770,-35850,29110)) or p.within(box(-31060,13795,-30600,14070)) or p.distance(Point(-35965,28870))<150 and p.within(Point(-35965,28870).buffer(230)) or p.distance(Point(-30740,13933))<130 and p.within(Point(-30740,13933).buffer(190)):
        if p.intersection(_b).length<.12*p.length:w['tags']['highway']='living_street'
gg=lambda p:g(p[0],p[1])
inb=lambda p:any(q[0]-.03<=p[1]<=q[2]+.03 and q[1]-.03<=p[0]<=q[3]+.03 for q in boxes)
R=[w for w in B['ways'] if w['tags'].get('highway') in K2]
R=[w for w in R if len([1 for n in w['nodes'] if str(n) in N])>1 and LineString([gg(N[str(n)]) for n in w['nodes'] if str(n) in N]).intersects(P)]
R=list({w['id']:w for w in R}.values());nn={str(n) for w in R for n in w['nodes']};also={}
for w in B['ways']:
    h=w['tags'].get('highway')
    if h in('service','track','path'):also.setdefault(h,set()).update(n for n in w['nodes'] if str(n) in nn)
# the see-through wall stands on the area's edge (limit-game.js): every road is cut there, 6 m inside, and its outer part is kept to look at but marked private, so no trip and no other car uses it
_in=P.union(tj).union(bel).buffer(-6).union(tj.union(bel).buffer(8));_out=lambda p:not _in.contains(Point(p));_nid,_wid=[9*10**11],[9*10**9];R2=[];cut=0
for w in R:
    ns=[str(n) for n in w['nodes'] if str(n) in N];ps=[gg(N[n]) for n in ns];o=[_out(p) for p in ps];parts=[];cur=[ns[0]];st=o[0]
    for i in range(1,len(ns)):
        c=LineString([ps[i-1],ps[i]]);X=[] if c.length<.01 else sorted(c.project(q) for k in [c.intersection(_in.boundary)] for q in getattr(k,'geoms',[k]) if q.geom_type=='Point')
        X=[x for x in X if .3<x<c.length-.3]
        for x in X:
            q=c.interpolate(x);_nid[0]+=1;n=str(_nid[0]);l=(q.x/KX+114.3175,4.605-q.y/KY);N[n]=[round(l[0],7),round(l[1],7)]+list(N[ns[i]][2:]);cur.append(n);parts.append((st,cur));cur=[n];st=not st
        cur.append(ns[i])
        if not X and o[i]!=st:parts.append((st,cur));cur=[ns[i]];st=o[i]
    if len(cur)>1:parts.append((st,cur))
    if len(parts)==1 and not parts[0][0]:R2.append(w);continue
    cut+=len(parts)>1;first=True
    for out,q in parts:
        t=dict(w['tags']);i=w['id']
        if out:t['access']='private'
        if first and not out:first=False
        elif len(parts)>1:_wid[0]+=1;i=_wid[0]
        R2.append({**w,'id':i,'nodes':[int(n) for n in q],'tags':t})
# streets that can only be reached from beyond the edge: kept to look at, not for driving (closed.json: comp2.cjs prints them after a first run)
import os
SH=set(json.load(open('/tmp/w/closed.json'))) if os.path.exists('/tmp/w/closed.json') else set()
for w in R2:
    if w['id'] in SH:w['tags']={**w['tags'],'access':'private'}
print('roads cut at the edge',cut,'closed',len(SH));R=R2;nn={str(n) for w in R for n in w['nodes']}
ids={w['id'] for w in R};rs=[r for r in B['restrictions'] if any(m[0]=='w' and m[1] in ids for m in r['members']) and all(m[1] in ids for m in r['members'] if m[0]=='w') and (lambda v:(len(v)==1 or v and all(q[0]=='w' for q in v)))([m for m in r['members'] if m[2]=='via'])] # a rule that needs a road outside the area can't be broken here
o={**{k:v for k,v in B.items() if k not in('nodes','ways','restrictions','node_tags')},'nodes':{k:v for k,v in N.items() if k in nn},'node_tags':{k:v for k,v in B['node_tags'].items() if k in nn},'ways':sorted(R,key=lambda w:w['id']),'restrictions':rs,'also_on':{k:sorted(v) for k,v in also.items()}}
print('missing points',len([n for n in nn if n not in N]),'ways',len(R),'rules',len(rs))
with gzip.GzipFile('/home/user/s3/stage3/source/miri-osm.json.gz','wb',mtime=0) as f:f.write(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode())
t_=json.dumps(J,indent=1,ensure_ascii=False);t_=re.sub(r'\[\s+(-?[\d.]+),\s+(-?[\d.]+)(?:,\s+(-?[\d.]+))?(?:,\s+(-?[\d.]+))?\s+\]',lambda m:'['+', '.join(g for g in m.groups() if g)+']',t_);open('/home/user/s3/stage3/areas.json','w').write(t_+'\n')
