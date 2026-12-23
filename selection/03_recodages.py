"""REGLE_2.md : tri sur textes recodés, puis seuil (95e centile) par voix = manuscrit physique. Aucune donnée Voynich. Relançable. « bilan » : seuils seulement."""
import sys,pathlib,random,importlib,itertools,time,zlib,numpy as np,pandas as pd
R=pathlib.Path(__file__).resolve().parents[1];O=R/'selection';sys.path[:0]=[str(R/'scripts'),str(R/'codage'),str(O)]
T1=importlib.import_module('01_tri');K=importlib.import_module('codages')
f=O/'mesures_codes.csv';col=['code','corpus','nom','fenetre','critere','temoin','simple','pire']
def voix():
    d=pd.read_pickle(R/'donnees/herne_brut.pkl');d=d[(d.region_type=='paragraph')&(d.language=='middledutch')&d.text.notna()&d.content.notna()&d.scribe.notna()]
    d=d.assign(o=d.content.map(T1.H.oeuvre),n=d.text.str.split().str.len());g=d.groupby(['scribe','o','codex_sig']).n.sum().reset_index().sort_values('n')
    return {f'{s} | {o}':c for s,o,c in g[['scribe','o','codex_sig']].values}
def mesurer():
    T=[t for t in T1.textes() if t[0]!='recueil_assemble']
    cat=K.catmus();CC=K.Codeur(K.rangs([w for v in cat.values() for w in v['mots']]));CH=K.Codeur(K.rangs([w for B in K.herne().values() for b in B for w in b]))
    if not f.exists(): pd.DataFrame(columns=col).to_csv(f,index=False)
    fait=set(map(tuple,pd.read_csv(f)[['code','corpus','nom','fenetre']].itertuples(index=False)));t0=time.time();cache={}
    for k in range(4):
        for code in('abrege_bavard','naibbe_long'):
            for c,_,nom,w in T:
                if (code,c,nom,k) in fait: continue
                if time.time()-t0>540: print('arrêt provisoire');return
                r=random.Random(zlib.crc32((nom+code).encode()));C=CC if c=='homogene_catmus' else CH;v=[]
                for o,g in itertools.groupby(w[:5*T1.TOT],key=lambda x:x[1]): v+=[(m,o) for m in getattr(C,code)([m for m,_ in g],r) if m]
                v=v[k*T1.TOT:(k+1)*T1.TOT]
                if len(v)<T1.TOT: continue
                B0=T1.unites(v);oe=pd.Series([pd.Series([o for _,o in b]).mode()[0] for b in B0]).value_counts()
                if c=='recueil_reel' and (oe>=2).sum()<2: continue
                B=[[m for m,_ in b] for b in B0];g=random.Random(zlib.crc32(f'{nom}{code}{k}'.encode()));z=T1.tri_simple(B);p=T1.tri_pire(B,z[2],g)
                te=np.nanmean([T1.drel(B,tuple(g.sample(range(T1.NU),5)),g,4) for _ in range(10)])
                pd.DataFrame([[code,c,nom,k,z[1],te,T1.drel(B,z[2],g,20),T1.drel(B,p,g,20)]]).to_csv(f,mode='a',header=False,index=False)
    print('terminé')
def bilan():
    V=voix();b=pd.read_csv(O/'mesures.csv');b=b[b.mise=='imposee'].assign(code='base');d=pd.concat([b[col],pd.read_csv(f)]) if f.exists() else b[col]
    d=d[d.corpus!='recueil_assemble'];d['voix']=[n if c=='homogene_catmus' else V[n] if c=='homogene_herne' else n.split(' | ')[1] for c,n in zip(d.corpus,d.nom)]
    g=np.random.default_rng(12);out=[]
    for code,x in d.groupby('code'):
        m=x.groupby(['voix','nom'])[['temoin','simple','pire']].mean().groupby('voix').mean();n=len(m);I=g.integers(0,n,(2000,n))
        print(f'\n{code} : {n} voix, {len(x)} fenêtres')
        for t in('temoin','simple','pire'):
            a=m[t].values;q=lambda f:np.quantile([f(a[i]) for i in I],[.025,.975]);p95=lambda a:np.quantile(a,.95)
            r=[a.mean(),*q(np.mean),np.median(a),p95(a),*q(p95),a.max()]
            u=(m[t]-m.temoin).values;r+=[u.mean(),*np.quantile([u[i].mean() for i in I],[.025,.975])]
            print('  %-7s moyenne %.3f [%.3f ; %.3f]  médiane %.3f  95e centile %.3f [%.3f ; %.3f]  max %.3f  gonflement %.3f [%.3f ; %.3f]'%(t,*r));out.append([code,n,t]+r)
        print('  plus hauts (pire) :',m.pire.nlargest(4).round(3).to_dict())
    pd.DataFrame(out,columns=['code','voix','tri','moy','moy_lo','moy_hi','mediane','p95','p95_lo','p95_hi','max','gonfl','gonfl_lo','gonfl_hi']).round(4).to_csv(O/'seuils.csv',index=False)
if __name__=='__main__': bilan() if 'bilan' in sys.argv else mesurer()
