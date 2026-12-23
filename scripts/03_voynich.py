"""Contrastes V0-V7 du protocole. Refuse de tourner sans calibration validée."""
import sys,random,itertools,json,pathlib,pandas as pd,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parent));from mesure import *
from concurrent.futures import ProcessPoolExecutor
R=pathlib.Path(__file__).resolve().parents[1]
VAR=dict(principal={},types=dict(types=True),eva_brut=dict(fusion=False),bigramme=dict(ordre=1),takahashi=dict(src='IT'),virgules=dict(virg=False),sans_debut_ligne=dict(deb=False))
CASE={'H1A':('herbier','A','1'),'P1A':('pharmacie','A','1'),'H2B':('herbier','B','2'),'B2B':('biologique','B','2'),'H3B':('herbier','B','3'),'S3B':('etoiles','B','3'),'S3A':('etoiles','A','3')}
CON=dict(V1=('H1A','P1A'),V2=('H2B','B2B'),V3=('H1A','H2B'),V6=('P1A','B2B'),V7=('B2B','S3B'),V0=('H1A','H1A'),V4=('H3B','S3B'),V5=('S3A','S3B'))
def cases(src='ZL',fusion=True,virg=True,deb=True,unite='bif',**_):
    d=pd.read_csv(R/f'donnees/corpus_{src}.csv',dtype=str,keep_default_na=False)
    if not virg: d=d.groupby(['page','ligne','groupe','bif','section','langue','main'],sort=False).mot.agg(''.join).reset_index()
    d=d[d.mot.str.fullmatch('[a-z]+')]
    if not deb: d=d[d.groupe!='0']
    return {k:{u:[eva(w,fusion) for w in x.mot] for u,x in d[(d.section==s)&(d.langue==l)&(d.main==h)].groupby('page' if k in unite else 'bif')} for k,(s,l,h) in CASE.items()}
def part(c,r,n):
    for _ in range(200):
        p=partage(c,r,*n)
        if p: return p
    raise ValueError('case trop petite')
def dist(X,Y,r,n=(500,250),k=20,**v):
    return np.mean([D(part(X,r,n),part(Y,r,n),v.get('ordre',2),v.get('types',False)) for _ in range(k)],0)
def meme(X,r,k=20,**v):
    L=[]
    while len(L)<k:
        ks=list(X);r.shuffle(ks);m=len(ks)//2
        L.append(D(part([X[i] for i in ks[:m]],r,(500,250)),part([X[i] for i in ks[m:]],r,(500,250)),v.get('ordre',2),v.get('types',False)))
    return np.mean(L,0)
def boot1(a):
    """bifolios retirés avec remise ; les doublons restent dans la même moitié"""
    X,Y,seed,v=a;r=random.Random(seed)
    def t(X):
        while 1:
            c={}
            for k in r.choices(list(X),k=len(X)): c.setdefault(k,[]).extend(X[k])
            if len(c)>1:
                try: part(list(c.values()),r,(500,250));return list(c.values())
                except ValueError: pass
    return dist(t(X),t(Y),r,k=4,**v)
def perm1(a):
    X,Y,seed=a;r=random.Random(seed);L=[*X.values(),*Y.values()]
    while 1:
        r.shuffle(L)
        try: return dist(L[:len(X)],L[len(X):],r,k=4)[1]
        except ValueError: pass
if __name__=='__main__':
    assert (R/'etapes/PORTES_OK').exists(),'calibration non validée'
    nb,np_=2000,1999;out=[]
    with ProcessPoolExecutor() as ex:
        for v,o in VAR.items():
            C=cases(**o,unite=('H3B','S3A'));r=random.Random(7)
            for c,(a,b) in CON.items():
                X,Y=C[a],C[b];n=(250,125) if c in('V4','V5') else (500,250)
                try: d=meme(X,r,**o) if c=='V0' else dist(list(X.values()),list(Y.values()),r,n,**o)
                except ValueError as e: print(v,c,e);continue
                e=dict(variante=v,contraste=c,cases=a+'/'+b,nX=len(X),nY=len(Y),D=d[0],Drel=d[1])
                if c in('V1','V2','V3','V6','V7'):
                    B=np.array(list(ex.map(boot1,[(X,Y,i,o) for i in range(nb if v=='principal' else 400)],chunksize=20)))
                    e.update(D_lo=np.quantile(B[:,0],.025),D_hi=np.quantile(B[:,0],.975),lo=np.quantile(B[:,1],.025),hi=np.quantile(B[:,1],.975));np.save(R/f'etapes/boot_{v}_{c}.npy',B)
                if v=='principal' and c in('V1','V2','V3'):
                    obs=np.median([dist(list(X.values()),list(Y.values()),r,k=4)[1] for _ in range(25)])
                    P=np.array(list(ex.map(perm1,[(X,Y,i) for i in range(np_)],chunksize=20)));e['p']=(1+(P>=obs).sum())/(np_+1);e['nul_med']=np.median(P);np.save(R/f'etapes/perm_{c}.npy',P)
                out.append(e);print({k:round(x,4) if isinstance(x,float) else x for k,x in e.items()},flush=True)
    pd.DataFrame(out).to_csv(R/'etapes/voynich.csv',index=False)
