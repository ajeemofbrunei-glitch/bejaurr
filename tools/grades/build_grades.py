"""Road slopes: finds roads that climb steeper than a real road of their kind (the ground data stands on treetops, or on hills that the real road cuts through) and works out how much the
ground at the grid's corners must move so that they don't. In: net2.json (dump_net.mjs), profile.json, ground.json (dump_ground.mjs). Out: data-grades.js + report."""
import json,math,sys,heapq,collections,numpy as np,scipy.sparse as sp,scipy.sparse.linalg as sl
W,NET,OUT=sys.argv[1:4]; G=json.load(open(W+'/ground.json')); net=json.load(open(NET)); PF=json.load(open(W+'/profile.json'))
st,T,N,x0,y0=G['step'],G['T'],G['N'],G['x0'],G['y0']; V={}; tiles={}
for ti,tj,g in G['tiles']:
    tiles[ti,tj]=1
    for j in range(N):
        for i in range(N): V[ti*T+i,tj*T+j]=g[j*N+i]
def cell(x,y):
    u,v=(x-x0)/st,(y-y0)/st; i,j=math.floor(u),math.floor(v); a,b=u-i,v-j; return ((i,j),(1-a)*(1-b)),((i+1,j),a*(1-b)),((i,j+1),(1-a)*b),((i+1,j+1),a*b)
LIM=dict(motorway=.06,trunk=.065,primary=.08,secondary=.09,tertiary=.10,unclassified=.13,residential=.13,living_street=.13)
# points about every 10 m on every road, the shared points of the roads being one point
pid={}; X=[];Y=[];Hh=[];bridge=[];E=[]; big=[]
def node(k,x,y,h,br):
    if k not in pid: pid[k]=len(X); X.append(x);Y.append(y);Hh.append(h);bridge.append(br)
    else:
        q=pid[k]; bridge[q]=bridge[q] or br
    return pid[k]
for w in net['ways']:
    if w["tunnel"] or not w["drawn"] or w["id"]==844329942: continue
    c=w['cls']; lim=LIM.get(c.replace('_link',''),.13)+(.01 if c.endswith('_link') else 0); ns=w['nodes']; prev=None
    pr=PF[str(w['id'])]; Lw=w['len']; hs=[q[3]/100 for q in pr]; hat=lambda s: float(np.interp(s,np.linspace(0,Lw,len(hs)),hs)); s=0
    for k,n in enumerate(ns):
        x,y=net['nodes'][str(n)][:2]
        if k:
            L=math.dist((px,py),(x,y)); m=max(1,round(L/10)); last=prev
            for i in range(1,m):
                q=node((w['id'],k,i),px+(x-px)*i/m,py+(y-py)*i/m,hat(s+L*i/m),w['bridge']); E.append((last,q,max(.05,L/m)*lim)); last=q
            s+=L; q=node(n,x,y,w['h'][k],w['bridge']); E.append((last,q,max(.05,L/m)*lim)); prev=q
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
cur=old.copy()
for it in range(4):
    z0=cur+Hh; z0=np.where(~bridge&(z0<1.3)&(Hh>-.3),1.3,z0); lo,hi=env(z0,1),env(z0,-1); z=.65*lo+.35*hi
    tgt=z-Hh; dz=tgt-cur; ch=np.abs(dz)>.12
    if it==0: print('points to move',int(ch.sum()))
    act=set()
    for i in np.nonzero(ch)[0]:
        for (a,b),_ in C[i]:
            for p in range(-2,3):
                for q in range(-2,3):
                    if (a+p,b+q) in V and free(a+p,b+q): act.add((a+p,b+q))
    ix={k:n for n,k in enumerate(sorted(act))}; R=[];Cc=[];Va=[];rhs=[];r=0
    for i in range(M):
        w=[(ix[k],v) for k,v in C[i] if k in ix and v>1e-4]
        if not w: continue
        f=1.0
        for k,v in w: R.append(r);Cc.append(k);Va.append(v*f)
        rhs.append(dz[i]*f); r+=1
    for (a,b),n in ix.items():
        for q in((a+1,b),(a,b+1)):
            if q in ix: R+=[r,r];Cc+=[n,ix[q]];Va+=[.22,-.22];rhs.append(0);r+=1
        edge=any((a+p,b+q) not in ix for p,q in((1,0),(-1,0),(0,1),(0,-1))); R.append(r);Cc.append(n);Va.append(1.2 if edge else .04);rhs.append(0);r+=1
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
