"""Seuils par recodage, IC95 par bootstrap : manuscrits (par langue) pour CATMuS, copistes puis copistes x œuvres pour Herne (T).
Poids recalculés dans chaque tirage : chaque langue, couple de langues ou couple de copistes PRÉSENT pèse autant. Ne lit que codage/mes_*.csv."""
import pandas as pd,numpy as np,pathlib
I=pathlib.Path(__file__).parent;NB=2000;NOMS=['base','verbeux2','fusion','homophones','abrege','abrege_bavard','coupe2','naibbe','coupe3','naibbe_long']
L=pd.read_csv(I.parent/'donnees/manuscrits_calibration.csv',index_col=0).lang.to_dict()
def wq(x,w,p):
    k=w>0;x,w=x[k],w[k]
    if not len(x): return np.nan
    o=np.argsort(x);x,w=x[o],w[o];return np.interp(p,(np.cumsum(w)-w/2)/w.sum(),x)
def norme(w,g,n):
    t=np.bincount(g,w,minlength=n)[g];return np.divide(w,t,out=np.zeros(len(w)),where=t>0)
def tirage(n,rg): return np.bincount(rg.integers(n,size=n),minlength=n)
def lire(c,n):
    d=pd.read_csv(I/f'mes_{c}_{n}.csv')
    for k in(2,5): d[f'Drel{k}']=d[f'D{k}']/d[f'own{k}']
    return d
def seuil(d,m,p,f,g,mult):
    x=d[m].values;ng=g.max()+1;b=[wq(x,norme(w.astype(float),g,ng),p) for w in mult];b=np.array(b);b=b[~np.isnan(b)]
    return [wq(x,norme(np.ones(len(x)),g,ng),p),*np.percentile(b,[2.5,97.5])]
out=[]
if __name__!="__main__": NOMS=[]
for m in('Drel2','D2','Drel5'):
    for n in NOMS:
        r={'mesure':m,'recodage':n}
        if (I/f'mes_catmus_{n}.csv').exists():
            d=lire('catmus',n);rg=np.random.default_rng(1);G={}
            for x in sorted(set(d.a)|set(d.b)): G.setdefault(L[x],[]).append(x)
            T=[{x:v for g in G.values() for x,v in zip(g,tirage(len(g),rg))} for _ in range(NB)]
            for t,p in(('C0',.95),('C1',.95),('C2',.05)):
                e=d[(d.classe==t)&d[m].notna()];g=pd.factorize(e.a if t=='C0' else pd.Series(['|'.join(sorted((L[a],L[b]))) for a,b in zip(e.a,e.b)]))[0]
                if t=='C0': g=np.zeros(len(e),int)
                r[f'{t}_{int(p*100)}']=seuil(e,m,p,None,g,[np.array([M[a]*(M[b] if a!=b else 1) for a,b in zip(e.a,e.b)]) for M in T])
        d=lire('herne',n);e=d[(d.classe=='T')&d[m].notna()];A,B=e.a.str.split('|',expand=True),e.b.str.split('|',expand=True);g=pd.factorize(pd.Series(['|'.join(sorted(t)) for t in zip(A[0],B[0])]))[0]
        sc=sorted(set(A[0])|set(B[0]));ov=sorted(set(A[1])|set(B[1]))
        for nom,oe in(('T_95',0),('T_95_cop_x_oeuvre',1)):
            rg=np.random.default_rng(2);W=[]
            for _ in range(NB):
                s=dict(zip(sc,tirage(len(sc),rg)));o=dict(zip(ov,tirage(len(ov),rg)));w=A[0].map(s).values*B[0].map(s).values
                W.append(w*A[1].map(o).values*B[1].map(o).values if oe else w)
            r[nom]=seuil(e,m,.95,None,g,W)
        out.append(r);print(m,n,{k:' '.join('%.4f'%z for z in v) for k,v in r.items() if isinstance(v,list)},flush=True)
if out: pd.DataFrame([{**{k:v for k,v in r.items() if isinstance(v,str)},**{f'{k}_{s}':z for k,v in r.items() if isinstance(v,list) for s,z in zip(('pt','bas','haut'),v)}} for r in out]).to_csv(I/'seuils.csv',index=False)
