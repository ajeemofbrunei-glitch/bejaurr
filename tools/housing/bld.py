import fsspec,pyarrow.parquet as pq,re,requests,json,shapely,pickle
from concurrent.futures import ThreadPoolExecutor
B='https://overturemaps-us-west-2.s3.amazonaws.com/';W,S,E,N=114.05,4.0,115.37,5.07
k=[];tok=''
while True:
    t=requests.get(B+'?list-type=2&prefix=release/2026-12-16.0/theme=buildings/type=building/'+tok,timeout=30).text;k+=re.findall('<Key>([^<]*)',t);m=re.search('<NextContinuationToken>([^<]*)',t)
    if not m:break
    tok='&continuation-token='+requests.utils.quote(m[1],safe='')
fs=fsspec.filesystem('https')
def rg(key):
    f=pq.ParquetFile(fs.open(B+key,block_size=1<<18));m=f.metadata;r=[]
    ix={m.schema.column(i).path:i for i in range(len(m.schema))}
    for g in range(m.num_row_groups):
        s=lambda c:m.row_group(g).column(ix['bbox.'+c]).statistics
        if s('xmin').min<=E and s('xmax').max>=W and s('ymin').min<=N and s('ymax').max>=S:
            T=f.read_row_group(g,columns=['bbox']).column(0).to_pylist()
            r+=[((b['xmin']+b['xmax'])/2,(b['ymin']+b['ymax'])/2) for b in T if W<=b['xmin']<=E and S<=b['ymin']<=N]
    return r
with ThreadPoolExecutor(24) as p:R=list(p.map(rg,k))
o=[q for r in R for q in r];print(len(k),len(o));json.dump(o,open('bldpts.json','w'))
