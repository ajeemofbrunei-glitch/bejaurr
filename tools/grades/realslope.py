"""The land's own slope along a road in two satellite height maps: the game's source (as it was before data-grades) and Copernicus GLO-30. python3 realslope.py <W> <dem dir> <spots.json|way:id>"""
import json,math,sys,numpy as np
from PIL import Image; Image.MAX_IMAGE_PIXELS=None
W,D=sys.argv[1:3]; N=json.load(open(W+'/net2.json')); P=json.load(open(W+'/profile.json')); WAY={w['id']:w for w in N['ways']}
KX=111320*math.cos(math.radians(4.605));KY=110574; T={}
def tile(la,lo):
    k=(la,lo)
    if k not in T: T[k]=np.array(Image.open(f'{D}/cop_N{la:02d}_00_E{lo}_00.tif'),dtype='float32')
    return T[k]
def cop(x,y):
    lon=114.3175+x/KX; lat=4.605-y/KY; la,lo=math.floor(lat),math.floor(lon); a=tile(la,lo); u=(lon-lo)*3600-.0; v=(la+1-lat)*3600; i,j=int(u),int(v); fu,fv=u-i,v-j; g=lambda q,p: float(a[min(3599,max(0,q)),min(3599,max(0,p))])
    return (g(j,i)*(1-fu)+g(j,i+1)*fu)*(1-fv)+(g(j+1,i)*(1-fu)+g(j+1,i+1)*fu)*fv
def slope(z,d,span):
    k=max(1,round(span/d)); return max((abs(z[j+k]-z[j])/(k*d)*100 for j in range(len(z)-k)),default=0)
if __name__=='__main__':
    for i in map(int,sys.argv[3].split(',')):
        p=P[str(i)]; w=WAY[i]; d=w['len']/(len(p)-1); g=[(q[2]+q[3])/100 for q in p]; c=[cop(q[0]/10,q[1]/10) for q in p]
        print(i,w['cls'],w['name'],round(w['len']),'m | game steepest over 20/60/200 m:',*(round(slope(g,d,s),1) for s in(20,60,200)),'| Copernicus 60/200 m:',*(round(slope(c,d,s),1) for s in(60,200)),'| rise game',round(max(g)-min(g)),'cop',round(max(c)-min(c)))
        if len(p)<800: print('  game',[round(v) for v in g[::4]]); print('  cop ',[round(v) for v in c[::4]])
