"""Télécharge les colonnes texte/métadonnées de CATMuS Medieval (sans les images). Reprise possible."""
import requests,fsspec,pyarrow.parquet as pq,pandas as pd,sys,time,pathlib
from concurrent.futures import ThreadPoolExecutor
out=pathlib.Path(sys.argv[1]);parts=out.parent/'catmus_parts'
u=None
while not isinstance(u,dict) or "error" in u:
    u=requests.get("https://huggingface.co/api/datasets/CATMuS/medieval/parquet",timeout=60).json()
    if "error" in u: time.sleep(130)
urls=[x for c in u.values() for s in c.values() for x in s]
def job(a):
    i,x=a;p=parts/f'{i:04d}.parquet'
    if p.exists():
        try: pd.read_parquet(p,columns=["fichier"]);return 1
        except Exception: p.unlink()
    for k in range(12):
        try:
            f=pq.ParquetFile(fsspec.filesystem("https",skip_instance_cache=True).open(x,block_size=2**20))
            cols=[c for c in f.schema_arrow.names if c not in('im','image')]
            t=f.read(columns=cols).to_pandas();t['fichier']=i;t.to_parquet(p);return 1
        except Exception as e: err=e;time.sleep(130)
    print(i,repr(err)[:200],flush=True);return 0
with ThreadPoolExecutor(3) as ex: r=list(ex.map(job,enumerate(urls)))
print(sum(r),'/',len(urls))
if all(r):
    d=pd.concat([pd.read_parquet(p) for p in sorted(parts.glob('*.parquet'))],ignore_index=True)
    d.to_parquet(out);print(d.shape,d.shelfmark.nunique());print(d.head(4).T)
    m=d.groupby('shelfmark').agg(lignes=('text','size'),mots=('text',lambda s:s.str.split().str.len().sum()),lang=('language','first'),nl=('language','nunique'),genre=('genre','first'),ng=('genre','nunique'),siecle=('century','first'),proj=('project','first'))
    print(m[m.mots>=2500].sort_values('lang').to_string())
