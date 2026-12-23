"""Amendement 4 : mesure unique et décision. « --faux » : essai sur de faux livres (aucune donnée Voynich lue). Sinon exige etapes/PORTES_OK ET etapes/AMENDEMENT_4.md conforme à PROTOCOLE.sha256."""
import sys,random,json,hashlib,pathlib,importlib.util,numpy as np,pandas as pd
sys.path.insert(0,str(pathlib.Path(__file__).parent));from mesure import *
from concurrent.futures import ProcessPoolExecutor
R=pathlib.Path(__file__).resolve().parents[1];NB=2000;K=20
def mod(p,n):
    s=importlib.util.spec_from_file_location(n,R/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def verrou():
    a=R/'etapes/AMENDEMENT_4.md';h=hashlib.sha256(a.read_bytes()).hexdigest() if a.exists() else None
    ok=(R/'etapes/PORTES_OK').exists() and h and any(l.split()[0]==h for l in (R/'etapes/PROTOCOLE.sha256').read_text(encoding='utf-8').splitlines() if 'AMENDEMENT_4.md' in l)
    if not ok: sys.exit('REFUS : protocole non figé')
def wq(x,w,p):
    k=w>0;x,w=x[k],w[k]
    if not len(x): return np.nan
    o=np.argsort(x);x,w=x[o],w[o];return float(np.interp(p,(np.cumsum(w)-w/2)/w.sum(),x))
def seuil_C1(code,m='Drel2'):
    """valeur et NB tirages du 95e centile de C1 : manuscrits retirés par langue, chaque langue pèse autant"""
    L=pd.read_csv(R/'donnees/manuscrits_calibration.csv',index_col=0).lang.to_dict()
    if m=='types': d=pd.read_csv(R/'etapes/calibration.csv');d=d[(d.variante=='types')&(d.ntr==500)].assign(x=lambda t:t.Drel)
    else: d=pd.read_csv(R/f'codage/mes_catmus_{code}.csv');k=m[-1];d['x']=d[f'D{k}']/(1 if m=='Dbrut2' else d[f'own{k}'])
    d=d[(d.classe=='C1')&d.x.notna()];g=d.a.map(L).values;ms=sorted(set(d.a)|set(d.b));rg=np.random.default_rng(41)
    G={};[G.setdefault(L[x],[]).append(x) for x in ms];x=d.x.values
    def st(w):
        t=pd.Series(w).groupby(g).transform('sum').values;return wq(x,np.divide(w,t,out=np.zeros(len(w)),where=t>0),.95)
    out=[]
    while len(out)<NB:
        c={}
        for v in G.values(): c.update(zip(v,np.bincount(rg.integers(len(v),size=len(v)),minlength=len(v))))
        q=st(np.array([c[a]*c[b] for a,b in zip(d.a,d.b)],float))
        if q==q: out.append(q)
    return st(np.ones(len(x))),np.array(out)
def seuil_tri(code):
    S=mod('selection/03_recodages.py','sel');V=S.voix();c=['corpus','nom','fenetre','pire'];b=pd.read_csv(R/'selection/mesures.csv')
    d=b[b.mise=='imposee'] if code=='base' else pd.read_csv(R/'selection/mesures_codes.csv').query('code==@code')
    d=d[d.corpus!='recueil_assemble'][c];d['voix']=[n if c=='homogene_catmus' else V[n] if c=='homogene_herne' else n.split(' | ')[1] for c,n in zip(d.corpus,d.nom)]
    m=d.groupby(['voix','nom']).pire.mean().groupby('voix').mean().values;n=len(m);u=np.ones(n);rg=np.random.default_rng(42)
    return wq(m,u,.95),np.array([wq(m[rg.integers(n,size=n)],u,.95) for _ in range(NB)]),n
def part(c,r):
    for _ in range(200):
        p=partage(c,r)
        if p: return p
    raise ValueError
def dist(X,Y,r,o,k=K): return float(np.mean([D(part(X,r),part(Y,r),o.get('ordre',2),o.get('types',False))[0 if o.get('brut') else 1] for _ in range(k)]))
def tirer(X,r):
    while 1:
        c={}
        for k in r.choices(sorted(X),k=len(X)): c.setdefault(k,[]).extend(X[k])
        if len(c)>1:
            try: part(list(c.values()),r);return list(c.values())
            except ValueError: pass
def boot(a):
    """un réplicat : chaque case tirée UNE fois, puis V1, V2, V3"""
    C,s,o,cs=a;r=random.Random(900000+s);T={k:tirer(C[k],r) for k in sorted({x for c in cs for x in c})};return [dist(T[a],T[b],r,o) for a,b in cs]
def decide(v,B,s1,s2):
    d1,d2=v-s1[0],v-s2[0];b1,b2=np.quantile(np.subtract.outer(B,s1[1]),[.025,.975]),np.quantile(np.subtract.outer(B,s2[1]),[.025,.975]);c1,c2=b1[0]>0,b2[0]>0
    return dict(Drel=v,lo=np.quantile(B,.025),hi=np.quantile(B,.975),seuil_C1=s1[0],diff1=d1,diff1_lo=b1[0],diff1_hi=b1[1],seuil_tri=s2[0],diff2=d2,diff2_lo=b2[0],diff2_hi=b2[1],c1=bool(c1),c2=bool(c2),issue='depasse' if c1 and c2 else 'peut venir du tri' if c1 else 'ne depasse pas de facon demontree')
def faux(ex,nb):
    """24 x 330 et 5 x 470 mots, sources connues ; vérifie le sens des décisions"""
    U=mod('scripts/06_herne.py','he').unites();cat=mod('scripts/02_calibration.py','ca').charge();mots=lambda bl:[w for b in bl for w in b]
    long_=sorted([k for k in U if sum(map(len,U[k]))>=10500],key=str);S1,S2=seuil_C1('base'),seuil_tri('base')
    cat=cat[0] if isinstance(cat,tuple) else cat;print('type charge',type(cat));lat=[k for k in cat if 'lat' in str(k).lower()]
    def livre(w1,w2,r):
        a=r.randrange(len(w1)-24*330+1);b=r.randrange(len(w2)-5*470+1);return {'H1A':{f'a{i}':w1[a+i*330:a+(i+1)*330] for i in range(24)},'H2B':{f'b{i}':w2[b+i*470:b+(i+1)*470] for i in range(5)}}
    r=random.Random(5);cas=[]
    for k in long_[:4]: w=mots(U[k]);cas.append(('meme texte',livre(w[:7920],w[7920:],r)))
    for i in range(4): a,b=long_[i],long_[-1-i];cas.append((f'autre ({a[0]}/{b[0]})',livre(mots(U[a]),mots(U[b]),r)))
    for n,C in cas:
        v=dist(list(C['H1A'].values()),list(C['H2B'].values()),random.Random(7),{});B=np.array(list(ex.map(boot,[(C,s,{},[('H1A','H2B')]) for s in range(nb)],chunksize=10)))[:,0]
        d=decide(v,B,S1,S2);print(n,{k:round(x,3) if isinstance(x,float) else x for k,x in d.items()},flush=True)
if __name__=='__main__':
    if '--faux' in sys.argv:
        with ProcessPoolExecutor(3) as ex: faux(ex,100)
        sys.exit()
    verrou();V=mod('scripts/03_voynich.py','vo');cs=[('H1A','P1A'),('H2B','B2B'),('H1A','H2B')];res=[]
    S={c:(seuil_C1(c),seuil_tri(c)) for c in('base','abrege_bavard','naibbe_long')}
    with ProcessPoolExecutor(4) as ex:
        for v,o in {**V.VAR,'D_brut':dict(brut=True)}.items():
            C=V.cases(**o,unite=('H3B','S3A'));nb=NB if v=='principal' else 400;r=random.Random(7);P=[dist(list(C[a].values()),list(C[b].values()),r,o) for a,b in cs]
            B=np.array(list(ex.map(boot,[(C,s,o,cs) for s in range(nb)],chunksize=10)));np.save(R/f'etapes/boot4_{v}.npy',B)
            for code,(s1,s2) in S.items():
                if v!='principal' and code!='base': continue
                if v=='bigramme': s1=seuil_C1('base','Drel1')
                if v=='D_brut': s1,s2=seuil_C1('base','Dbrut2'),(-9.,np.full(NB,-9.))  # condition 2 non définie en D brut
                if v=='types': s1=seuil_C1('base','types')
                res.append(dict(variante=v,echelle=code,V1=P[0],V1_lo=np.quantile(B[:,0],.025),V1_hi=np.quantile(B[:,0],.975),V2=P[1],V2_lo=np.quantile(B[:,1],.025),V2_hi=np.quantile(B[:,1],.975),**decide(P[2],B[:,2],s1,s2)));print({k:round(x,4) if isinstance(x,float) else x for k,x in res[-1].items()},flush=True)
            pd.DataFrame(res).to_csv(R/'etapes/voynich_A4.csv',index=False)
