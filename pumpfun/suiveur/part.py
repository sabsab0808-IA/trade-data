# Télécharge seulement certaines colonnes d'un parquet distant dans un fichier creux local
import requests,struct,io,os,time,concurrent.futures as cf,pyarrow.parquet as pq
B='https://huggingface.co/datasets/Slinky21/Pumpfun_v2_dataset/resolve/main/'
S=requests.Session()
S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=32))
def signe(p):
    for k in range(8):
        r=S.get(B+p,headers={'Range':'bytes=0-0'},timeout=60)
        if r.status_code==429: time.sleep(30*(k+1));continue
        r.raise_for_status();return r.url,int(r.headers['Content-Range'].split('/')[1])
    raise RuntimeError('429')
def rng(u,a,b):
    for k in range(5):
        try:
            r=S.get(u,headers={'Range':f'bytes={a}-{b-1}'},timeout=120);r.raise_for_status()
            assert r.status_code==206 and len(r.content)==b-a;return r.content
        except Exception as e:
            if k==4: raise
            time.sleep(2*(k+1))
def meta(p):
    u,n=signe(p);t=rng(u,n-8,n);l=struct.unpack('<I',t[:4])[0];f=rng(u,n-8-l,n)
    return u,n,f,pq.read_metadata(io.BytesIO(b'PAR1'+f))
def prend(p,cols,dst):
    u,n,f,m=meta(p);R=[]
    for g in range(m.num_row_groups):
        G=m.row_group(g)
        for i in range(G.num_columns):
            c=G.column(i)
            if c.path_in_schema in cols:
                a=c.dictionary_page_offset or c.data_page_offset;a=min(a,c.data_page_offset);R.append((a,a+c.total_compressed_size))
    R.sort();C=[]
    for a,b in R:
        if C and a==C[-1][1] and b-C[-1][0]<32e6: C[-1][1]=b
        else: C.append([a,b])
    fd=os.open(dst,os.O_CREAT|os.O_RDWR|os.O_TRUNC);os.truncate(fd,n);os.pwrite(fd,b'PAR1',0);os.pwrite(fd,f,n-len(f))
    with cf.ThreadPoolExecutor(12) as x: list(x.map(lambda r:os.pwrite(fd,rng(u,*r),r[0]),C))
    os.close(fd);return sum(b-a for a,b in R)
