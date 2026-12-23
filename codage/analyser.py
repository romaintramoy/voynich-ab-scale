"""Analyse des mesures : choix sur A, validation sur B, rapports et bootstrap. Ne lit que codage/mes_*.csv. Relançable avec des recodages manquants."""
import pandas as pd,numpy as np,random,itertools,pathlib,sys
I=pathlib.Path(__file__).parent;rg=np.random.default_rng(20261223);NB=2000
NOMS=['base','verbeux2','fusion','homophones','abrege','abrege_bavard','coupe2','naibbe','coupe3','naibbe_long'];PROCHES=['abrege_bavard','naibbe_long']
MES=['Drel2','D2','Dmot2','Dgain2','Duni2','Drel1','Drel5','Dmot5','DN2']
def lire(c,n):
    f=I/f'mes_{c}_{n}.csv'
    if not f.exists(): return None
    d=pd.read_csv(f)
    for k in(1,2,5): d[f'Drel{k}']=d[f'D{k}']/d[f'own{k}']
    d['Dgain2']=d.D2/(np.log2(d.V)-d.own2);d['Duni2']=d.D2/np.log2(d.V)
    if c=='herne':
        for x in 'ab': d[['s'+x,'o'+x]]=d[x].str.split('|',expand=True)
        if '--variante' not in sys.argv: d.loc[(d.classe=='S')&d.sa.isin(['A','G']),'classe']='S?'
    d['DN2']=d.D2/d[d.classe.isin(['N','C0'])].D2.mean();return d
H={n:d for n in NOMS if (d:=lire('herne',n)) is not None};C={n:d for n in NOMS if (d:=lire('catmus',n)) is not None}
import importlib.util
def langues():
    m=pd.read_csv(I.parent/'donnees/manuscrits_calibration.csv',index_col=0);return m.lang.to_dict()
L=langues()
def wq(x,w,p):
    k=~np.isnan(x)&(w>0);x,w=x[k],w[k]
    if not len(x): return np.nan
    o=np.argsort(x);x,w=x[o],w[o];return np.interp(p,(np.cumsum(w)-w/2)/w.sum(),x)
def auc(a,wa,b,wb): return (((b[None]>a[:,None])+.5*(b[None]==a[:,None]))*wa[:,None]*wb[None]).sum()/(wa.sum()*wb.sum())
def poids(d,c):
    k=[x if t in('S','N','S?') else '|'.join(sorted((x,y))) for t,x,y in zip(d.classe,d.sa,d.sb)] if c=='herne' else [x if t=='C0' else '|'.join(sorted((L[x],L[y]))) for t,x,y in zip(d.classe,d.a,d.b)]
    return 1/d.assign(k=k).groupby(['classe','k']).k.transform('size').values
def classe(d,w,t,m): k=(d.classe==t).values&d[m].notna().values;return d[m].values[k],w[k]
P={'herne':poids(H['base'],'herne')};P.update(catmus=poids(C['base'],'catmus') if C else None)
# ---------- 1. choix de mesure
r=random.Random(1);oe=sorted(set(H['base'].oa));r.shuffle(oe);oA=set(oe[:len(oe)//2])
ms=sorted(set(C['base'].a)|set(C['base'].b)) if C else [];r.shuffle(ms);mA=set(ms[:len(ms)//2])
def moitie(d,c,A):
    x,y,S=(d.oa,d.ob,oA) if c=='herne' else (d.a,d.b,mA);k=x.isin(S)&y.isin(S) if A else ~x.isin(S)&~y.isin(S);return k.values
def ccc(x,y): return 2*np.cov(x,y,bias=True)[0,1]/(x.var()+y.var()+(x.mean()-y.mean())**2)
def note(m,A):
    N=[]
    for c,X in(('herne',H),('catmus',C)):
        if not X: continue
        k=moitie(X['base'],c,A)&X['base'].classe.isin(['S','T','W','C1','C2']).values
        def v(n):
            d=X[n];z=d[m].values
            if m=='DN2': z=d.D2.values/d.D2.values[moitie(d,c,A)&d.classe.isin(['N','C0']).values].mean()
            return z
        b=v('base');fl=lambda z:np.log(np.maximum(z,.01*np.nanmedian(z[k])))
        for n in X:
            if n=='base': continue
            y=v(n);q=k&~np.isnan(b)&~np.isnan(y);lb,ly=fl(b)[q],fl(y)[q];N.append((c,n,ccc(lb,ly),np.exp(np.median(ly-lb)),np.corrcoef(lb.argsort().argsort(),ly.argsort().argsort())[0,1]))
    return pd.DataFrame(N,columns=['corpus','recodage','ccc','biais','rang'])
print('## 1. Choix sur A, validation sur B (CCC moyenne ; biais = médiane de mesure recodée/base ; rang = Spearman)');T=[]
for m in MES:
    a,b=note(m,True),note(m,False);pr=b[b.recodage.isin(PROCHES)]
    au=[]
    for c,X,t in(('herne',H,('N','S')),('catmus',C,('C0','C1'))):
        for n,d in X.items(): au.append(auc(*classe(d,P[c],t[0],m),*classe(d,P[c],t[1],m)))
    T.append((m,a.ccc.mean(),b.ccc.mean(),b.ccc.min(),b.rang.mean(),pr.ccc.mean(),pr.biais.min(),pr.biais.max(),b.biais.min(),b.biais.max(),min(au)))
T=pd.DataFrame(T,columns=['mesure','CCC_A','CCC_B','CCC_B_min','rang_B','CCC_B_proches','biais_pr_min','biais_pr_max','biais_min','biais_max','AUC_int_ext_min']).sort_values('CCC_A',ascending=False);print(T.round(3).to_string(index=False))
el=T[T.AUC_int_ext_min>=.9];CH=(el if len(el) else T).iloc[0].mesure;print('CHOISIE sur A :',CH,'(condition AUC tenue par',list(el.mesure),')')
# ---------- 2. échelles absolues
print('\n## 2. Échelles absolues')
for m in dict.fromkeys(('Drel2',CH)):
    for c,X,cl in(('herne',H,'NWST'),('catmus',C,('C0','C1','C2'))):
        for n,d in X.items():
            print(f'{m:7}{c:7}{n:14}',{t:[round(float(wq(*classe(d,P[c],t,m),p)),3) for p in(.05,.5,.95)] for t in cl},'AUC',[round(float(auc(*classe(d,P[c],x,m),*classe(d,P[c],y,m))),3) for x,y in(('N','S'),('S','T')) ] if c=='herne' else [round(float(auc(*classe(d,P[c],x,m),*classe(d,P[c],y,m))),3) for x,y in(('C0','C1'),('C1','C2'))])
# ---------- 3. rapports
b=H['base'];S=b.index[b.classe=='S'];tri={'W/S':[],'T/S':[]}
for i in b.index[b.classe.isin(['W','T'])]:
    if b.classe[i]=='W' and b.oa[i].startswith('Dialogues'): continue
    ref=[s for s in S if {b.a[i],b.b[i]}&{b.a[s],b.b[s]}]
    for s in ref: tri[b.classe[i]+'/S'].append((i,s,'%d'%i if b.classe[i]=='W' else '|'.join(sorted((b.sa[i],b.sb[i]))),len(ref)))
sc=sorted(set(b.sa)|set(b.sb));ov=sorted(set(b.oa)|set(b.ob));MS=np.stack([np.bincount(rg.integers(len(sc),size=len(sc)),minlength=len(sc)) for _ in range(NB)]);MO=np.stack([np.bincount(rg.integers(len(ov),size=len(ov)),minlength=len(ov)) for _ in range(NB)])
def prepare(q):
    X=tri[q];ncas=pd.Series([(x[2],x[0]) for x in X]).drop_duplicates().map(lambda t:t[0]).value_counts();w0=np.array([1/x[3]/ncas[x[2]] for x in X]);W=np.empty((NB,len(X)))
    for j,(i,s,_,_) in enumerate(X):
        z=np.ones(NB)
        for u in {b.sa[i],b.sb[i],b.sa[s],b.sb[s]}: z=z*MS[:,sc.index(u)]
        for u in {b.oa[i],b.ob[i],b.oa[s],b.ob[s]}: z=z*MO[:,ov.index(u)]
        W[:,j]=z*w0[j]
    return np.array([x[0] for x in X]),np.array([x[1] for x in X]),w0,W
def ic(x): x=x[~np.isnan(x)];return [round(float(v),2) for v in np.percentile(x,[2.5,97.5])]
def verdict(p,c): return 'stable' if c[0]>=.8 and c[1]<=1.25 else 'INSTABLE' if (c[0]>1 or c[1]<1) and not .8<=p<=1.25 else 'non démontré'
print('\n## 3. Rapports appariés Herne',{k:(len({x[0] for x in v}),'paires',len({x[2] for x in v}),'cas ou couples') for k,v in tri.items()})
for q in tri:
    I1,I2,w0,W=prepare(q);ok=W.sum(1)>0;print(q,'tirages valides',int(ok.sum()))
    for m in dict.fromkeys(('Drel2',CH)):
        B0=None
        for n,d in H.items():
            x=d[m].values[I1]/np.maximum(d[m].values[I2],1e-6);p=[wq(x,w0,.5),wq(x,w0,.95)];bt=np.array([[wq(x,w,.5),wq(x,w,.95)] for w in W[ok]])
            if B0 is None: B0=bt;p0=p
            k=ic(bt[:,0]/B0[:,0]);print(f'  {m:7}{n:14} méd {p[0]:.2f} {ic(bt[:,0])}  P95 {p[1]:.2f} {ic(bt[:,1])} | quotient/base {p[0]/p0[0]:.2f} {k} {verdict(p[0]/p0[0],k)} | P95 quotient {p[1]/p0[1]:.2f}  part<1 {np.average(x<1,weights=w0):.2f}',flush=True)
if C:
    print('\n## 4. Rapports CATMuS (bootstrap des manuscrits par langue)');b=C['base'];gr={}
    for x in sorted(set(b.a)|set(b.b)): gr.setdefault(L[x],[]).append(x)
    ix={x:i for i,x in enumerate(sum(gr.values(),[]))};M=np.concatenate([np.stack([np.bincount(rg.integers(len(g),size=len(g)),minlength=len(g)) for _ in range(NB)]) for g in gr.values()],1)
    ia,ib=b.a.map(ix).values,b.b.map(ix).values;W=np.where(ia==ib,M[:,ia],M[:,ia]*M[:,ib])*P['catmus']
    for m in dict.fromkeys(('Drel2',CH)):
        B0=None
        for n,d in C.items():
            z=d[m].values;f=lambda w:[wq(z[k],w[k],.5) for k in K];K=[(d.classe==t).values for t in('C0','C1','C2')];pt=f(P['catmus']);bt=np.array([f(w) for w in W]);R=np.c_[bt[:,1]/bt[:,0],bt[:,2]/bt[:,1]];p=(pt[1]/pt[0],pt[2]/pt[1])
            if B0 is None: B0,p0=R,p
            o=[]
            for j,t in enumerate(('C1/C0','C2/C1')): k=ic(R[:,j]/B0[:,j]);o.append(f'{t} {p[j]:.2f} {ic(R[:,j])} quotient {p[j]/p0[j]:.2f} {k} {verdict(p[j]/p0[j],k)}')
            print(f'  {m:7}{n:14}',' | '.join(o),flush=True)
