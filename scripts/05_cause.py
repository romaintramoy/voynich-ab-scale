"""Protocole 2 : signature des causes connues, portes G3 et G4. N'évalue PAS les contrastes V1-V3 (script 06)."""
import sys,random,itertools,math,pathlib,importlib.util,json,pandas as pd,numpy as np
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).parent));from mesure import *
R=pathlib.Path(__file__).resolve().parents[1]
def mod(n):
    s=importlib.util.spec_from_file_location(n[3:],R/f'scripts/{n}.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def blocs(w,t=125): return [w[i:i+t] for i in range(0,len(w)-t+1,t)]
NOMS=['D0','D1','D2','Dtypes','Dsansfin','Dsansdeb','voc','voc_sansfin','voc_sansdeb','dH','dlong','profil_trie']
def rec(a,b): s=set(a);return (sum(w in s for w in b)+1)/(len(b)+2)
def traits(x,y):
    """x,y=(train,test)"""
    coupe=lambda p,f:tuple([v for v in map(f,t) if v] for t in p)
    fx,fy=(coupe(p,lambda w:w[:-1]) for p in(x,y));bx,by=(coupe(p,lambda w:w[1:]) for p in(x,y))
    voc=lambda p,q:math.log(math.sqrt(rec(p[0],p[1])*rec(q[0],q[1]))/math.sqrt(rec(q[0],p[1])*rec(p[0],q[1])))
    V=len({c for t in(*x,*y) for w in t for c in w})+1;hx,hy=Modele(x[0]).H(x[1],V),Modele(y[0]).H(y[1],V)
    lo=[np.mean([len(w) for w in p[0]+p[1]]) for p in(x,y)]
    pr=[]
    for p in(x,y):
        c=sorted(Counter(g for w in p[0]+p[1] for g in w).values(),reverse=True);pr.append(np.array(c[:40]+[0]*(40-len(c[:40])))/sum(c))
    return [D(x,y,0)[1],D(x,y,1)[1],D(x,y,2)[1],D(x,y,2,True)[1],D(fx,fy)[1],D(bx,by)[1],voc(x,y),voc(fx,fy),voc(bx,by),2*abs(hx-hy)/(hx+hy),2*abs(lo[0]-lo[1])/sum(lo),float(np.abs(pr[0]-pr[1]).sum()/2)]
def signature(X,Y,r,k=4):
    L=[]
    while len(L)<k:
        x,y=partage(X,r),partage(Y,r)
        if x and y: L.append(traits(x,y))
    return np.mean(L,0)
def cle(B,r):
    f=[c for c,_ in Counter(c for b in B for w in b for c in w).most_common(20)];s=r.sample(f,min(len(f),r.randint(4,10)));m=dict(zip(s,s[1:]+s[:1]))
    return [[tuple(m.get(c,c) for c in w) for w in b] for b in B]
def ortho(B,r):
    """3 à 8 règles : une fin (ou un début) fréquente de 1-2 signes est remplacée par une autre fin (ou début) attestée"""
    W=[w for b in B for w in b if len(w)>2];n=r.randint(3,8);reg=[]
    for _ in range(n):
        fin=r.random()<.65;l=r.choice((1,2));c=[x for x,_ in Counter((w[-l:] if fin else w[:l]) for w in W).most_common(12)];l2=r.choice((1,2))
        c2=[x for x,_ in Counter((w[-l2:] if fin else w[:l2]) for w in W).most_common(12)];a=r.choice(c);reg.append((fin,a,r.choice([z for z in c2 if z!=a])))
    def f(w):
        for fin,a,b in reg:
            if len(w)>len(a) and (w[-len(a):]==a if fin else w[:len(a)]==a): return w[:-len(a)]+b if fin else b+w[len(a):]
        return w
    return [[f(w) for w in b] for b in B]
def une(t):
    c,a,b,X,Y,s=t;r=random.Random(s)
    if c=='ORT': Y=ortho(Y,r)
    if c=='CLE': Y=cle(Y,r)
    return (c,a,b,*signature(X,Y,r))
def paires(M,G,n=120):
    r=random.Random(20261223);T=[]
    def ch(L): L=list(L);r.shuffle(L);return L[:n]
    for c in('NUL','ORT','CLE'):
        for k in ch([k for k in M if len(M[k]['mots'])>=3000]+[k for k in G if len(G[k])>=3000]):
            w=M[k]['mots'] if k in M else G[k];t=len(w)//3;T.append((c,k,k,blocs(w[:t]),blocs(w[-t:])))
    for a,b in ch(itertools.combinations([k for k in G if len(G[k])>=1500],2)): T.append(('COP',a,b,blocs(G[a]),blocs(G[b])))
    P=[(a,b) for a,b in itertools.combinations(sorted(M),2) if M[a]['projet']==M[b]['projet']]
    for c,f in(('SUJ',lambda a,b:M[a]['lang']==M[b]['lang'] and M[a]['genre']!=M[b]['genre']),('LAN',lambda a,b:M[a]['lang']!=M[b]['lang'])):
        for a,b in ch(p for p in P if f(*p)): T.append((c,a,b,blocs(M[a]['mots']),blocs(M[b]['mots'])))
    return [(*t,i) for i,t in enumerate(T)]
class LDA:
    def __init__(s,X,y,g=.1):
        s.m,s.e=X.mean(0),X.std(0)+1e-9;Z=(X-s.m)/s.e;s.k=sorted(set(y));s.mu=np.array([Z[y==c].mean(0) for c in s.k])
        S=sum((Z[y==c]-m).T@(Z[y==c]-m)/max(1,(y==c).sum()-1) for c,m in zip(s.k,s.mu))/len(s.k);s.P=np.linalg.inv((1-g)*S+g*np.eye(X.shape[1])*np.trace(S)/X.shape[1])
        d=s.d2(X);s.seuil=np.array([np.quantile(d[y==c,i],.99) for i,c in enumerate(s.k)])
    def d2(s,X): Z=(X-s.m)/s.e;return np.stack([np.einsum('ij,jk,ik->i',Z-m,s.P,Z-m) for m in s.mu],1)
    def predit(s,X): return np.array(s.k)[s.d2(X).argmin(1)]
def valide(d,fus=False):
    y=d.cause.replace({'COP':'COPSUJ','SUJ':'COPSUJ'}).to_numpy() if fus else d.cause.to_numpy();X=d[NOMS].to_numpy();p=[]
    for i,(a,b) in enumerate(zip(d.a,d.b)):
        ok=~(d.a.isin((a,b))|d.b.isin((a,b))).to_numpy();p.append(LDA(X[ok],y[ok]).predit(X[i:i+1])[0])
    c=pd.crosstab(pd.Series(y,name='vrai'),pd.Series(p,name='prédit'));ra={k:float((np.array(p)[y==k]==k).mean()) for k in sorted(set(y))};return c,ra,float(np.mean(list(ra.values())))
def corema():
    G={}
    for f in (R/'documents/litterature/incrediblecrab/data/controls/corema/extracted').glob('*.txt'):
        if f.stem=='samples': continue
        w=latin(f.read_text(encoding='utf8'));G['CoReMA '+f.stem]=w
    return G
if __name__=='__main__':
    M=mod('02_calibration').charge();T=paires(M,corema())
    with ProcessPoolExecutor() as ex: r=list(ex.map(une,T,chunksize=4))
    d=pd.DataFrame(r,columns=['cause','a','b',*NOMS]);d.to_csv(R/'etapes/signatures.csv',index=False)
    print(d.groupby('cause')[NOMS].median().round(3).to_string());print(d.cause.value_counts().to_dict())
    for fus in(False,True):
        c,ra,ba=valide(d,fus);print('\nfusion COP+SUJ' if fus else '\n6 causes','exactitude équilibrée',round(ba,3),'G3',ba>=.8 and min(ra.values())>=.7);print(c.to_string());print({k:round(v,2) for k,v in ra.items()})
    # G4 : transfert à l'intérieur de l'herbier 1A
    H=list(mod('03_voynich').cases()['H1A'].values());Tj=[]
    for i in range(300):
        rr=random.Random(9000+i);k=H[:];rr.shuffle(k);Tj.append((('NUL','ORT','CLE')[i%3],'H1A','H1A',k[:12],k[12:],50000+i))
    with ProcessPoolExecutor() as ex: g=pd.DataFrame(list(ex.map(une,Tj,chunksize=4)),columns=d.columns)
    g.to_csv(R/'etapes/transfert_G4.csv',index=False)
    for fus in(False,True):
        y=d.cause.replace({'COP':'COPSUJ','SUJ':'COPSUJ'}).to_numpy() if fus else d.cause.to_numpy();l=LDA(d[NOMS].to_numpy(),y);p=l.predit(g[NOMS].to_numpy());print('G4 fusion' if fus else 'G4');print(pd.crosstab(g.cause,p).to_string())
