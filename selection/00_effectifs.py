import sys;sys.path.insert(0,'scripts')
import importlib,re,pandas as pd
from mesure import latin
C=importlib.import_module('02_calibration');M=C.charge()
L=sorted(((len(v['mots']),k,v['lang'],v['genre']) for k,v in M.items()),reverse=True)
print(len(L),[sum(n>=t for n,*_ in L) for t in(10295,8875,7100,5325)]);print(*L[:45],sep='\n')
d=pd.read_parquet('donnees/brut/catmus_texte.parquet');print(d.columns.tolist())
h=pd.read_pickle('donnees/herne_brut.pkl');h=h[(h.region_type=='paragraph')&(h.language=='middledutch')&h.text.notna()&h.content.notna()&h.scribe.notna()]
h=h.assign(n=h.text.str.split().str.len());g=h.groupby(['codex_sig','scribe','content']).n.sum().reset_index()
for c,x in g.groupby('codex_sig'):
    if x.n.sum()>=9000: print(c,x.n.sum(),[(s,y.n.sum(),len(y),y.content.tolist()[:7]) for s,y in x.groupby('scribe')])
