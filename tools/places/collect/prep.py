# per store: buildings with outline, source, height estimate from Open Buildings 2.5D
from near import *; import numpy as np, pyproj, json, pickle
from shapely import contains_xy
T=pyproj.Transformer.from_crs(4326,32650,always_xy=True)
R=350; B=near('building',R)
out={}
for k in S:
    z=np.load(f'data/h_{k}.npz'); A=z['A'].astype('float32'); e0,n0=float(z['e']),float(z['n'])
    H=A[1];Pr=A[2]; L=[]
    for d,g,r in B[k]:
        if g.area<12: continue
        gg=shapely.transform(g,lambda a:np.column_stack(T.transform(*LL(a[:,0],a[:,1]))))
        x0,y0,x1,y1=gg.bounds; xs=np.arange(np.floor((x0-e0+400)*2),np.ceil((x1-e0+400)*2)); ys=np.arange(np.floor((n0+400-y1)*2),np.ceil((n0+400-y0)*2))
        xs=xs[(xs>=0)&(xs<1600)].astype(int); ys=ys[(ys>=0)&(ys<1600)].astype(int); h=None;pr=None
        if len(xs) and len(ys):
            XX,YY=np.meshgrid(xs,ys); inn=contains_xy(gg.buffer(-1) if gg.buffer(-1).area>8 else gg,e0-400+(XX+.5)/2,n0+400-(YY+.5)/2)
            v=H[YY[inn],XX[inn]]; p=Pr[YY[inn],XX[inn]]
            if len(v): h=[round(float(q),1) for q in np.percentile(v,[50,80,95])]; pr=round(float(p.mean()),2)
        s=r['sources'][0]
        L.append(dict(d=round(d),name=(r['names'] or {}).get('primary'),cls=r['class'],sub=r['subtype'],fl=r['num_floors'],src=s['dataset'],rec=s['record_id'],area=round(g.area),h=h,pr=pr,g=g,col=r['facade_color'],roofc=r['roof_color'],id=r['id'],upd=s['update_time'],conf=s['confidence']))
    out[k]=L
pickle.dump(out,open('data/prep.pkl','wb'))
if __name__=='__main__':
  for k,L in out.items():
    print('==',k,len(L))
    for q in L:
        if q['fl'] or q['name'] or q['area']>1200: print(q['d'],q['name'],q['cls'],'fl',q['fl'],'area',q['area'],'h',q['h'],'pr',q['pr'],q['src'][:4],q['rec'],q['col'],q['roofc'])
