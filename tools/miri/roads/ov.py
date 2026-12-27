import fsspec,pyarrow.parquet as pq,re,requests,pickle,sys,collections
import numpy as np
from concurrent.futures import ThreadPoolExecutor
B='https://overturemaps-us-west-2.s3.amazonaws.com/';R='release/2026-12-16.0/'
fs=fsspec.filesystem('https');W,S,E,N=113.93,4.31,114.12,4.63
def job(key):
    f=pq.ParquetFile(fs.open(B+key,block_size=1<<20));m=f.metadata;ix={m.schema.column(i).path:i for i in range(len(m.schema))};r=[]
    for g in range(m.num_row_groups):
        s=lambda c:m.row_group(g).column(ix['bbox.'+c]).statistics
        if not(s('xmin').min<=E and s('xmax').max>=W and s('ymin').min<=N and s('ymax').max>=S):continue
        t=f.read_row_group(g);b=t['bbox'].combine_chunks();q=lambda c:b.field(c).to_numpy(zero_copy_only=False)
        t=t.filter((q('xmin')<=E)&(q('xmax')>=W)&(q('ymin')<=N)&(q('ymax')>=S));r+=t.to_pylist()
    return r
for th in sys.argv[1:]:
    k=[];tok=''
    x=requests.get(B+f'?list-type=2&prefix={R}{th}/',timeout=30).text;k=re.findall('<Key>([^<]*)',x)
    assert '<IsTruncated>true' not in x
    with ThreadPoolExecutor(16) as p:o=[r for q in p.map(job,k) for r in q]
    pickle.dump(o,open('/tmp/w/miri/base-'+th.split('=')[-1]+'.pkl','wb'));print(th,len(k),len(o),flush=True)
