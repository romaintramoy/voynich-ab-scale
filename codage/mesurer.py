"""Mesures par paire sous chaque recodage. Un seul processus ; reprise par recodage et par corpus (codage/mes_*.csv).
Un seul comptage (contexte 5) donne la prédiction Witten-Bell à tous les ordres 0..5 : l'ordre 2 est vérifié égal à mesure.D."""
import sys,math,itertools,time,zlib
from codages import *
O=5;K=4;ICI=pathlib.Path(__file__).parent;ORD=(1,2,5)
def compte(mots):
    c={}
    for w,m in Counter(mots).items():
        q=('^',)*O+w+('$',)
        for i in range(O,len(q)):
            for k in range(O+1):
                h=q[i-k:i];d=c.get(h)
                if d is None: d=c[h]={}
                d[q[i]]=d.get(q[i],0)+m
    # clé : contexte ; à l'ordre 2 les contextes plus courts sont ceux de Modele(ordre=2) : mêmes comptes
    return {h:(d,sum(d.values()),len(d)) for h,d in c.items()}
def prep(mots): return [(('^',)*O+w+('$',),m) for w,m in Counter(mots).items()]
def H(M,test,V):
    b=[0.]*(O+1);n=0
    for q,m in test:
        n+=m*(len(q)-O)
        for i in range(O,len(q)):
            p=1/V;x=q[i];ok=True
            for k in range(O+1):
                if ok:
                    e=M.get(q[i-k:i])
                    if e is None: ok=False
                    else: d,N,T=e;p=(d.get(x,0)+T*p)/(N+T)
                b[k]-=m*math.log2(p)
    return [y/n for y in b]
def prepare(B,seed):
    """K partages fixes par texte"""
    r=random.Random(seed);L=[]
    for _ in range(400):
        x=partage(B,r)
        if x: L.append((compte(x[0]),prep(x[1]),{c for t in x for w in t for c in w},sum(len(w) for w in x[1])/len(x[1])+1,x))
        if len(L)==K: return L
    return None
def paire(X,Y):
    R=[]
    for (a,ta,sa,la,_),(b,tb,sb,lb,_) in zip(X,Y):
        V=len(sa|sb)+1;aa,bb,ab,ba=H(a,ta,V),H(b,tb,V),H(b,ta,V),H(a,tb,V)
        o=[V,(la+lb)/2]
        for k in ORD:
            own=(aa[k]+bb[k])/2;o+=[(ab[k]+ba[k])/2-own,own]
        # bits par mot : chaque texte garde sa propre longueur
        for k in (2,5): o.append(((ab[k]-aa[k])*la+(ba[k]-bb[k])*lb)/2)
        R.append(o)
    return np.mean(R,0)
COL=['V','lm']+[f'{x}{k}' for k in ORD for x in('D','own')]+['Dmot2','Dmot5']
def sd(*a): return zlib.crc32('|'.join(map(str,a)).encode())
def code(C,n,B,k): f=getattr(C,n);r=random.Random(sd(n,k));return [f(b,r) for b in B]
def plan_herne(U):
    T=[('N',a,a) for a in U if sum(map(len,U[a]))>=3000];cl=mod('06_herne').classe
    return T+[(cl(a,b),a,b) for a,b in itertools.combinations(U,2)]
def plan_catmus(M):
    M={k:v for k,v in M.items() if k!='Paris, Mazarine, 1553'}
    P=pd.read_csv(R/'controle_temoins/paires_meme_oeuvre.csv',encoding='utf-8-sig');X={frozenset(x) for x in P[P.niveau=='forte'][['ms_a','ms_b']].values}
    nb=Counter(v['lang'] for v in M.values());k=sorted(m for m in M if nb[M[m]['lang']]>=3);T=[('C0',a,a) for a in k];G={}
    for a,b in itertools.combinations(k,2):
        if frozenset((a,b)) not in X: G.setdefault(tuple(sorted((M[a]['lang'],M[b]['lang']))),[]).append((a,b))
    r=random.Random(5)
    for g,L in sorted(G.items()): r.shuffle(L);T+=[('C1' if g[0]==g[1] else 'C2',a,b) for a,b in L[:70 if g[0]==g[1] else 25]]
    return T
def run(corpus,n):
    f=ICI/f'mes_{corpus}_{n}.csv'
    if f.exists(): return
    t0=time.time();C,B,T=DON[corpus];P={};out=[];intern={a:None for _,a,b in T if a==b}
    for k,b in B.items():
        c=code(C,n,b,k);P[k]=prepare(c,sd('p',k))
        if corpus=='herne': u,v=c[:len(c)//2],c[len(c)//2:]
        else: t=len(c)//3;u,v=c[:t],c[-t:]
        if k in intern: X,Y=prepare(u,sd('p1',k)),prepare(v,sd('p2',k));intern[k]=paire(X,Y) if X and Y else [np.nan]*len(COL)   # libéré tout de suite
        P[k]=P[k] and [z[:4]+(None,) for z in P[k]]
    for cl,a,b in T:
        if a==b: out.append([cl,a,b,*intern[a]]);continue
        X,Y=P[a],P[b];out.append([cl,a,b,*(paire(X,Y) if X and Y else [np.nan]*len(COL))])
    d=pd.DataFrame(out,columns=['classe','a','b']+COL)
    if corpus=='herne': d['a']=d.a.map('|'.join);d['b']=d.b.map('|'.join)
    d.to_csv(f,index=False);print(corpus,n,len(d),'paires',round(time.time()-t0),'s',d.groupby('classe').apply(lambda g:round((g.D2/g.own2).median(),4),include_groups=False).to_dict(),flush=True)
if __name__=='__main__':
    U={(('X65',k[1]) if k==('α','horlogium') else k):v for k,v in herne().items()}   # CORRECTION_ETIQUETTES_HERNE
    DON={'herne':(Codeur(rangs([w for B in U.values() for b in B for w in b])),U,plan_herne(U))}
    a,b=[prepare(U[k],1) for k in list(U)[:2]]   # contrôle d'égalité avec l'instrument d'origine
    for o in(1,2,5):
        z=[D((x[4][0],x[4][1]),(y[4][0],y[4][1]),o)[0] for x,y in zip(a,b)];v=paire(a,b)[COL.index(f'D{o}')];assert abs(np.mean(z)-v)<1e-9,(o,z,v)
    print('contrôle : ordres 1, 2, 5 identiques à mesure.D',flush=True)
    for n in NOMS: run('herne',n)
    DON.clear();U=None;M=catmus();bl=mod('02_calibration').blocs;DON['catmus']=(Codeur(rangs([w for v in M.values() for w in v['mots']])),{k:bl(v['mots']) for k,v in M.items()},plan_catmus(M))
    for n in ['abrege_bavard','naibbe_long']+NOMS: run('catmus',n)   # proches du Voynich d'abord ; l'ordre ne change aucune graine
