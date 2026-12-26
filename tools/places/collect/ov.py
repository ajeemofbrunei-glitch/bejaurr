import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.parquet as pq, sys, time, os
R='2026-12-16.0'
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'))
theme,typ=sys.argv[1],sys.argv[2]
F=lambda n: ds.field('bbox',n)
t=time.time()
d=ds.dataset(f'overturemaps-us-west-2/release/{R}/theme={theme}/type={typ}/',filesystem=s3,format='parquet')
tb=d.to_table(filter=(F('xmin')<115.05)&(F('xmax')>114.17)&(F('ymin')<5.02)&(F('ymax')>4.55))
pq.write_table(tb,f'data/ov_{typ}.parquet'); print(typ,tb.num_rows,round(time.time()-t),'s',tb.schema.names)
