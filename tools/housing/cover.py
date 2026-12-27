import json,math,collections,csv,numpy as np,shapely,pickle
from shapely import STRtree
KX=111320*math.cos(math.radians(4.605));KY=110574
toM=lambda g:shapely.transform(g,lambda c:np.stack([(c[:,0]-114.3175)*KX,-(c[:,1]-4.605)*KY],1))
D=json.load(open('est/div.json'));DI={d['n']:shapely.make_valid(toM(shapely.from_wkb(bytes.fromhex(d['g'])))) for d in D if d['t']=='region' and (d['c']=='maritime' or d['n']=='Temburong')}
for g in DI.values():shapely.prepare(g)
G=json.load(open('gw.json'));ids={w for w,p,n,_ in G};LG=[shapely.LineString([(x,y) for _,x,y in n]) for w,p,n,_ in G];LG+=[shapely.LineString(p) for n,t,p in json.load(open('old.json')) if t in 'PTSRU' and len(p)>1];LT=STRtree(LG)
S=[s for s in json.load(open('est/segs.json')) if s['c'] not in('footway','path','steps','pedestrian','cycleway','bridleway')]
PUB={'motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street'}
def acc(s):
    pr=no=False
    for a in json.loads(s['ac']) if s['ac'] else []:
        w=a.get('when') or {}
        if w.get('recognized') and 'as_private' in w['recognized']:pr=True
        if a['access_type']=='denied' and not any(w.get(k) for k in('heading','mode','vehicle','during','using')):no=True
    return 'private' if pr else 'closed' if no else ''
tot=collections.defaultdict(lambda:[0,0]);miss=[];serv=collections.defaultdict(lambda:[0,0]);SV=[]
for s in S:
    g=toM(shapely.from_wkb(bytes.fromhex(s['g'])));m=g.interpolate(.5,normalized=True);d=next((n for n,q in DI.items() if q.contains(m)),None)
    if not d:continue
    wid=int(s['w'][0].split('@')[0][1:]) if s['w'] and s['w'][0][0]=='w' else None
    I=LT.query(g.buffer(14),'intersects');u=shapely.union_all([LG[j].buffer(9) for j in I]) if len(I) else None;c=g.intersection(u).length/max(g.length,.01) if u is not None else 0
    L=g.length/1000;k=s['c'] if s['c'] in PUB else (s['c'] if s['c']!='service' else 'service '+(s['sc'] or 'plain'))
    if s['c'] in PUB:
        tot[(d,k)][0]+=L;tot[(d,k)][1]+=L*c
        if c<.9 and g.length*(1-c)>8:miss.append((d,k,s['sc'] or '',s['n'],wid,wid in ids,round(g.length),round(c,2),acc(s),s['ds'],round(m.x),round(m.y)))
    else:
        serv[(d,k)][0]+=L;serv[(d,k)][1]+=L*c;SV.append((d,k,s['n'],wid,round(g.length),round(c,2),acc(s),s['ds'],round(m.x),round(m.y),g.wkb_hex,s['cn']))
for d in DI:
    r=[tot[(d,k)] for k in PUB if (d,k) in tot];print(d,'public km',round(sum(q[0] for q in r),1),'in game',round(sum(q[1] for q in r),1),{k[1]:(round(v[0]),round(v[1])) for k,v in serv.items() if k[0]==d})
miss.sort(key=lambda q:-q[6]);print(len(miss),'missing pieces',sum(q[6] for q in miss)/1000,'km')
for q in miss[:60]:print(*q)
pickle.dump((miss,SV,{str(k):v for k,v in tot.items()}),open('cover.pkl','wb'))
