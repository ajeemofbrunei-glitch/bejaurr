import pickle,re,json,math,heapq,collections
from shapely import wkb
from shapely.geometry import LineString,Polygon,Point,box
from shapely.ops import unary_union,transform
KX=110960.6;KY=110574
S=pickle.load(open('/tmp/w/miri/base-segment.pkl','rb'));K={'motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street'}
g=lambda x,y,z=None:((x-114.3175)*KX,-(y-4.605)*KY)
L=[(s,transform(g,wkb.loads(s['geometry']))) for s in S if s['subtype']=='road' and s['class'] in K]
G=collections.defaultdict(list);W={'trunk':1,'primary':1,'secondary':1.1,'tertiary':1.4,'service':6,'unknown':1.2}
RX=re.compile(r'w(1583676838|1583676839|1075988776|1075988782|1307540790|817386626|817386627|817386628|817386629|1075988780|1234895668)@')
LL=[(s,transform(g,wkb.loads(s['geometry']))) for s in S if s['subtype']=='road' and s['class'] in K|{'service','unknown'} and not RX.search(str(s['sources']))]
for s,l in LL:
    c=list(l.coords)
    for a,b in zip(c,c[1:]):
        a,b=(tuple(round(v,1) for v in q[:2]) for q in (a,b));d=math.dist(a,b)*W.get(s['class'],1.7);G[a].append((b,d));G[b].append((a,d))
def path(p,q):
    n=lambda p:min(G,key=lambda k:math.dist(k,p));a,b=n(p),n(q);D={a:0};P={};h=[(0,a)]
    while h:
        d,u=heapq.heappop(h)
        if u==b:break
        if d>D[u]:continue
        for v,w in G[u]:
            if d+w<D.get(v,1e18):D[v]=d+w;P[v]=u;heapq.heappush(h,(d+w,v))
    o=[b]
    while o[-1]!=a:o.append(P[o[-1]])
    return LineString(o[::-1])
V=[(-26788,2304),(-30600,17000),(-34015,26223),(-35400,25480),(-36780,26930),(-35830,27970),(-35020,28130),(-35000,28382),(-35850,28900)]
r=LineString([p for a,b in zip(V,V[1:]) for p in path(a,b).coords]);print('route km',r.length/1000)
pickle.dump(r,open('/tmp/w/route.pkl','wb'))
names=[]
for s,l in L:
    if l.length>60 and r.buffer(2).contains(l):
        n=(s['names'] or {}).get('primary')
        if not names or names[-1]!=n:names.append(n)
print(collections.Counter(names).most_common(12))
tj=Polygon(json.load(open('/home/user/s3/stage3/areas.json'))['tujoh']['edge']).buffer(0)
bel=Polygon(json.load(open('/home/user/s3/stage3/areas.json'))['belait']['edge']).buffer(0)
A=unary_union([Point(-35400,25480).buffer(500),Point(-36880,26850).buffer(450),r.buffer(380),box(-31640,9500,-29480,17150),box(-31640,13300,-29480,20350)])
A2=unary_union([A,Point(-35965,28847).buffer(900)]).buffer(150).buffer(-150).simplify(40)
# 28 December 2026: the last part of the by-pass with the Riam lights (its repair closure ends on 14 January 2027), and the two junctions where cars turn round to reach Riam's side streets
BY=unary_union([transform(g,wkb.loads(s['geometry'])) for s in S if s['subtype']=='road' and re.search(r'w(1075988776|1075988780|1583676838|1075988782)@',str(s['sources']))])
A2=unary_union([A2,BY.buffer(380),Point(-35270,29560).buffer(330),LineString([(-36500,28000),(-36800,27700),(-37290,27180)]).buffer(230)]).buffer(60).buffer(-60).simplify(40)
for n,q in(('corridor only',r.buffer(380)),('with housing',A2)):
    q=q.difference(tj)
    I=[(s,l.intersection(q)) for s,l in L];c=collections.Counter()
    for s,l in I:c[s['class']]+=l.length/1000
    ends=sum(1 for s,l in L if l.crosses(q.boundary));print(n,'km',round(sum(c.values())),{k:round(v) for k,v in c.items()},'cut roads',ends)
    B=[wkb.loads(b['geometry']) for b in pickle.load(open('/tmp/w/miri/base-building.pkl','rb'))] if n=='with housing' else []
    if B:print('buildings',sum(1 for b in B if q.contains(Point(g(b.centroid.x,b.centroid.y)))))
