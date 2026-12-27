"""Road slopes: finds roads that climb steeper than a real road of their kind (the ground data stands on treetops, or on hills that the real road cuts through) and works out how much the
ground at the grid's corners must move so that they don't. In: net2.json (dump_net.mjs), profile.json, ground.json (dump_ground.mjs). Out: data-grades.js + report.
The land's own slope comes from a second satellite height map (Copernicus GLO-30, free to use, tiles in <dem dir>): a main road may climb a little more than the land does there, never more than its kind allows, so real hills stay
and false ones go. python3 build_grades.py <dir with ground.json, profile.json (?grades=off)> <net2.json> <data-grades.js> <dem dir>"""
import json,math,sys,heapq,collections,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
W,NET,OUT,DEM=sys.argv[1:5]; sys.argv=['',W,DEM]; from realslope import cop; G=json.load(open(W+'/ground.json')); net=json.load(open(NET)); PF=json.load(open(W+'/profile.json'))
st,T,N,x0,y0=G['step'],G['T'],G['N'],G['x0'],G['y0']; V={}; tiles={}
for ti,tj,g in G['tiles']:
    tiles[ti,tj]=1
    for j in range(N):
        for i in range(N): V[ti*T+i,tj*T+j]=g[j*N+i]
def cell(x,y):
    u,v=(x-x0)/st,(y-y0)/st; i,j=math.floor(u),math.floor(v); a,b=u-i,v-j; return ((i,j),(1-a)*(1-b)),((i+1,j),a*(1-b)),((i,j+1),(1-a)*b),((i+1,j+1),a*b)
LIM=dict(motorway=.055,trunk=.06,primary=.07,secondary=.075,tertiary=.085,unclassified=.12,residential=.12,living_street=.12)
LOW=dict(motorway=.035,trunk=.04,primary=.045,secondary=.05,tertiary=.055)
def real(p,L): # slope of the land every 5 m along a road, over 160 m, the largest within 50 m
    c=np.array([cop(q[0]/10,q[1]/10) for q in p]); d=L/(len(p)-1); k=max(1,round(80/d)); n=len(c); m=max(1,round(50/d))
    e=np.convolve(np.pad(c,m//2+1,mode='edge'),np.ones(m//2*2+1)/(m//2*2+1),'same')[m//2+1:m//2+1+n]; s=np.array([abs(e[min(n-1,i+k)]-e[max(0,i-k)])/(d*(min(n-1,i+k)-max(0,i-k))) for i in range(n)]); return np.array([s[max(0,i-m):i+m+1].max() for i in range(n)])
# points about every 10 m on every road, the shared points of the roads being one point
pid={}; X=[];Y=[];Hh=[];bridge=[];E=[]; big=[]
def node(k,x,y,h,br):
    if k not in pid: pid[k]=len(X); X.append(x);Y.append(y);Hh.append(h);bridge.append(br)
    else:
        q=pid[k]; bridge[q]=bridge[q] or br
    return pid[k]
for w in net['ways']:
    if w["tunnel"] or not w["drawn"] or w["id"]==844329942: continue
    c=w['cls']; lim=LIM.get(c.replace('_link',''),.12)+(.01 if c.endswith('_link') else 0); ns=w['nodes']; prev=None
    pr=PF[str(w['id'])]; Lw=w['len']; hs=[q[3]/100 for q in pr]; hat=lambda s: float(np.interp(s,np.linspace(0,Lw,len(hs)),hs)); s=0; base=c.replace('_link',''); RS=real(pr,Lw) if base in LOW and Lw>120 and len(pr)>8 else None
    limAt=lambda s: lim*.93 if RS is None else min(lim*.93,max(LOW[base],1.2*float(np.interp(s,np.linspace(0,Lw,len(RS)),RS))+.015))
    for k,n in enumerate(ns):
        x,y=net['nodes'][str(n)][:2]
        if k:
            L=math.dist((px,py),(x,y)); m=max(1,round(L/10)); last=prev
            for i in range(1,m):
                q=node((w['id'],k,i),px+(x-px)*i/m,py+(y-py)*i/m,hat(s+L*i/m),w['bridge']); E.append((last,q,max(.05,L/m)*limAt(s+L*(i-.5)/m))); last=q
            s+=L; q=node(n,x,y,w['h'][k],w['bridge']); E.append((last,q,max(.05,L/m)*limAt(max(0,s-L/m/2)))); prev=q
        else: prev=node(n,x,y,w['h'][0],w['bridge'])
        px,py=x,y
M=len(X); print('points',M,'pieces',len(E)); adj=[[] for _ in range(M)]
for a,b,c in E: adj[a].append((b,c)); adj[b].append((a,c))
D=collections.defaultdict(float); C=[cell(X[i],Y[i]) for i in range(M)]
old=np.array([sum(V.get(k,0)*w for k,w in C[i]) for i in range(M)]); Hh=np.array(Hh); bridge=np.array(bridge)
def env(z,sg):
    d=[sg*v for v in z]; Q=[(v,i) for i,v in enumerate(d)]; heapq.heapify(Q)
    while Q:
        v,i=heapq.heappop(Q)
        if v>d[i]: continue
        for j,c in adj[i]:
            if v+c<d[j]-1e-9: d[j]=v+c; heapq.heappush(Q,(d[j],j))
    return np.array(d)*sg
steep=lambda z:[abs(z[a]-z[b])/c for a,b,c in E]
KEEP=[(77440,-35452,700),(94641,-16993,700)] # the two ends of the Temburong Bridge have their own ground work in the game
free=lambda a,b: all(math.hypot(x0+a*st-x,y0+b*st-y)>r for x,y,r in KEEP)
V0=dict(V); cur=old.copy(); keepD=np.array([max(0,min(math.hypot(X[i]-x,Y[i]-y)-r for x,y,r in KEEP)) for i in range(M)]) # next to such a piece the dry level comes up gently
for it in range(13):
    z0=cur+Hh; dry=np.minimum(1.3,old+Hh+keepD*.03); z0=np.where(~bridge&(z0<dry)&(Hh>-.3)&(keepD>0),dry,z0); lo,hi=env(z0,1),env(z0,-1); z=.65*lo+.35*hi
    tgt=z-Hh; dz=tgt-cur; ch=np.abs(dz)>.12
    if it==0: print('points to move',int(ch.sum()))
    act=set()
    for i in np.nonzero(ch)[0]:
        for (a,b),_ in C[i]:
            for p in range(-2,3):
                for q in range(-2,3):
                    if (a+p,b+q) in V and free(a+p,b+q): act.add((a+p,b+q))
    hot=np.zeros(M)
    for (a,b,c) in E:
        if abs(cur[a]+Hh[a]-cur[b]-Hh[b])/c>1.1: hot[a]=hot[b]=1
    ix={k:n for n,k in enumerate(sorted(act))}; R=[];Cc=[];Va=[];rhs=[];r=0
    for i in range(M):
        w=[(ix[k],v) for k,v in C[i] if k in ix and v>1e-4]
        if not w: continue
        f=1.0 if it<4 else 1.0+(1.5 if it<8 else 5)*hot[i]
        for k,v in w: R.append(r);Cc.append(k);Va.append(v*f)
        rhs.append(dz[i]*f); r+=1
    for (a,b),n in ix.items():
        for q in((a+1,b),(a,b+1)):
            if q in ix: R+=[r,r];Cc+=[n,ix[q]];Va+=[.22,-.22];rhs.append(0);r+=1
        edge=any((a+p,b+q) not in ix for p,q in((1,0),(-1,0),(0,1),(0,-1))); R.append(r);Cc.append(n);Va.append(1.2 if edge else .8 if V0[a,b]<3 and V[a,b]>V0[a,b]+2 else .04);rhs.append(0);r+=1
    A=sp.csr_matrix((Va,(R,Cc)),shape=(r,len(ix))); s=sl.lsqr(A,np.array(rhs),iter_lim=400)[0]
    for k,n in ix.items():
        if abs(s[n])>.004: V[k]+=s[n]; D[k]+=s[n]
    cur=np.array([sum(V.get(k,0)*w for k,w in C[i]) for i in range(M)]); g=np.array(steep(cur+Hh)); g0=np.array(steep(old+Hh)); print(it,'corners',len(ix),'steps over 1.25x the limit',int((g0>1.25).sum()),'->',int((g>1.25).sum()),'over 1.6x',int((g0>1.6).sum()),'->',int((g>1.6).sum()))
D={k:v for k,v in D.items() if abs(v)>=.05}; print('corners moved',len(D),'lowest',round(min(D.values()),1),'highest',round(max(D.values()),1))
# file: for each tile the corner numbers (steps) and the moves in 5 cm, as text
by=collections.defaultdict(list)
for (a,b),v in D.items():
    for ti in {a//T,(a-1)//T}:
        for tj in {b//T,(b-1)//T}:
            i,j=a-ti*T,b-tj*T
            if (ti,tj) in tiles and 0<=i<N and 0<=j<N: by[ti,tj].append((j*N+i,round(v/.05)))
out=[]
for (ti,tj),L in sorted(by.items()):
    L.sort(); p=0; o=[ti,tj]
    for i,v in L: o+=[i-p,v]; p=i
    out.append(' '.join(map(str,o)))
open(OUT,'w').write("// Bejaurr: how far the ground's grid corners move so that no road climbs steeper than a real road of its kind (the ground data stands on treetops, or on hills that the real road cuts through).\n// Built by tools/build_grades.py from the game's own roads and ground; don't edit by hand. Each line: tile, tile, then corner step and move in 5 cm.\nwindow.BEJ_GRADES = `"+'\n'.join(out)+"`;\n")
import os,gzip; print('file',os.path.getsize(OUT),'zipped',len(gzip.compress(open(OUT,'rb').read())))
np.save(W+'/grade_new.npy',cur+Hh); np.save(W+'/grade_old.npy',old+Hh)
