"""Bilan de selection/mesures.csv : gonflement moyen et 95e centile, IC95 par bootstrap des manuscrits (copistes pour les recueils)."""
import pandas as pd,numpy as np,pathlib
O=pathlib.Path(__file__).parent;d=pd.read_csv(O/'mesures.csv');g=np.random.default_rng(11);out=[]
d['famille']=d.corpus.map(dict(homogene_catmus='homogènes',homogene_herne='homogènes',recueil_reel='recueils',recueil_assemble='recueils'))
def bilan(x,nom,mise):
    m=x.groupby(['groupe','nom'])[['temoin','simple','pire']].mean().reset_index();K={k:y for k,y in m.groupby('groupe')};ks=sorted(K)
    def st(y):
        w=1/y.groupby('groupe').groupe.transform('size').values;r={}
        for t in('temoin','simple','pire'):
            v=y[t].values;o=np.argsort(v);c=(np.cumsum(w[o])-w[o]/2)/w.sum();r[t+'_moy']=np.average(v,weights=w);r[t+'_p95']=np.interp(.95,c,v[o])
        for t in('simple','pire'): r['gonfl_'+t]=np.average(y[t]-y.temoin,weights=w);r['facteur_'+t]=np.average(y[t],weights=w)/np.average(y.temoin,weights=w)
        return r
    e=st(m);B=[]
    if len(ks)>2:
        for _ in range(2000):
            B.append(st(pd.concat([K[k].assign(groupe=str(i)) for i,k in enumerate(g.choice(ks,len(ks)))])))
        B=pd.DataFrame(B)
    print(f'\n## {nom} / {mise} : {len(m)} textes, {len(ks)} groupes indépendants, {len(x)} fenêtres ; tri dans une seule œuvre : simple {x.purete_simple.eq(1).mean():.2f}, pire {x.purete_pire.eq(1).mean():.2f}')
    for k,v in e.items():
        lo,hi=(B[k].quantile([.025,.975]) if len(B) else (np.nan,np.nan));print(f'   {k:16} {v:.4f} [{lo:.4f} ; {hi:.4f}]');out.append((nom,mise,len(m),len(ks),k,v,lo,hi))
    print('   part des textes au-dessus de 0,066 / 0,093 : simple %.2f / %.2f ; pire %.2f / %.2f'%tuple((m[t]>s).mean() for t in('simple','pire') for s in(.066,.093)))
for mise,x in d.groupby('mise'):
    for n,y in x.groupby('corpus'): bilan(y,n,mise)
    for n,y in x.groupby('famille'): bilan(y,'TOUS '+n,mise)
pd.DataFrame(out,columns=['corpus','mise','textes','groupes','mesure','valeur','lo','hi']).round(5).to_csv(O/'bilan.csv',index=False)
