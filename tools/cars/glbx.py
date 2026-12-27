import json,struct,numpy as np
CT={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1',5120:'i1',5122:'<i2'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(f):
    b=open(f,'rb').read();L=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+L]),b[28+L:]
def acc(j,B,i):
    a=j['accessors'][i];v=j['bufferViews'][a['bufferView']];n=NC[a['type']];d=np.dtype(CT[a['componentType']]);return np.array(np.ndarray((a['count'],n),d,B,v.get('byteOffset',0)+a.get('byteOffset',0),(v.get('byteStride',d.itemsize*n),d.itemsize)))
def local(n):
    if 'matrix' in n: return np.array(n['matrix'],float).reshape(4,4).T
    M=np.eye(4);x,y,z,w=n.get('rotation',[0,0,0,1]);M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])@np.diag(n.get('scale',[1,1,1]));M[:3,3]=n.get('translation',[0,0,0]);return M
def worlds(j):
    par={c:i for i,n in enumerate(j['nodes']) for c in n.get('children',[])};out={}
    for i in range(len(j['nodes'])):
        M=local(j['nodes'][i]);k=i
        while k in par: k=par[k];M=local(j['nodes'][k])@M
        out[i]=M
    return out
def comps(P,I):
    key={};w=np.array([key.setdefault(tuple(np.round(q,5)),len(key)) for q in P]);par=list(range(len(key)))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]];x=par[x]
        return x
    T=w[I]
    for a,c,d in T:
        a=f(a);par[f(c)]=a;par[f(d)]=f(a)
    return np.array([f(t[0]) for t in T])
