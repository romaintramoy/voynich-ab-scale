"""Contrôle de sélection (REGLE.md) : Drel entre deux groupes d'unités créés par un tri statistique. Aucune donnée Voynich. Relançable."""
import sys,pathlib,random,importlib,re,time,json,numpy as np,pandas as pd
from collections import Counter,defaultdict
R=pathlib.Path(__file__).resolve().parents[1];O=R/'selection';sys.path.insert(0,str(R/'scripts'))
from mesure import *
C2=importlib.import_module('02_calibration');H=importlib.import_module('06_herne')
U,NU=355,29;F1=U//2;TOT=U*NU
def unites(w,impo=True):
    """w : liste de TOT mots (ou de couples (mot, œuvre)). Imposition en cahiers de 4 bifolios, ou unités contiguës."""
    if not impo: return [w[i*U:(i+1)*U] for i in range(NU)]
    out=[];p=0
    for q in range(0,NU,4):
        nb=min(4,NU-q);s=w[p:p+nb*U];p+=nb*U;t=len(s)/(2*nb);f=[s[round(i*t):round((i+1)*t)] for i in range(2*nb)]
        out+=[f[i]+f[2*nb-1-i] for i in range(nb)]
    return out
def tri_simple(B):
    n=np.array([len(b) for b in B],float);m=np.array([sum(map(len,b)) for b in B],float);X={}
    for i,b in enumerate(B):
        for t,c in(('fin',Counter(w[-1] for w in b)),('debut',Counter(w[0] for w in b)),('signe',Counter(x for w in b for x in w))):
            for k,v in c.items(): X.setdefault((t,k),np.zeros(NU))[i]=v
    best=(0,)
    for (t,k),x in sorted(X.items()):
        d=m if t=='signe' else n;p=x.sum()/d.sum()
        if not .01<=p<=.60: continue
        o=np.argsort(x/d,kind='stable')
        for s in(o[:5],o[-5:]):
            r=np.setdiff1d(o,s);a,b=d[s].sum(),d[r].sum();z=abs(x[s].sum()/a-x[r].sum()/b)/np.sqrt(p*(1-p)*(1/a+1/b))
            if z>best[0]: best=(z,t+' '+k,tuple(sorted(map(int,s))))
    return best
def tri_pire(B,depart,g):
    ix={};L=[]
    for b in B:
        c=Counter()
        for w in b:
            q=('^','^')+w+('$',)
            for i in range(2,len(q)): c[q[i-2:i+1]]+=1
        L.append(c)
        for k in c: ix.setdefault(k,len(ix))
    M=np.zeros((NU,len(ix)))
    for i,c in enumerate(L):
        for k,v in c.items(): M[i,ix[k]]=v
    cx={};h=np.array([cx.setdefault(k[:2],len(cx)) for k in ix]);T=M.sum(0)
    xl=lambda a:float((a[a>0]*np.log(a[a>0])).sum())
    def G(s):
        a=M[list(s)].sum(0);b=T-a
        return xl(a)+xl(b)-xl(np.bincount(h,a))-xl(np.bincount(h,b))
    best=(-1e18,None)
    for d in [depart]+[tuple(g.sample(range(NU),5)) for _ in range(5)]:
        s=set(d);v=G(s)
        while 1:
            c=max(((G(s-{i}|{j}),i,j) for i in sorted(s) for j in range(NU) if j not in s))
            if c[0]<=v+1e-9: break
            v=c[0];s=s-{c[1]}|{c[2]}
        if v>best[0]: best=(v,tuple(sorted(s)))
    return best[1]
def drel(B,s,g,k):
    X=[B[i] for i in s];Y=[B[i] for i in range(NU) if i not in s];L=[]
    for _ in range(50*k):
        x,y=partage(X,g),partage(Y,g)
        if x and y: L.append(D(x,y)[1])
        if len(L)==k: return float(np.mean(L))
    return float('nan')
def textes():
    """(corpus, groupe indépendant, nom, liste de (mot, œuvre))"""
    herne=('2485','2849-51','3093-95','1805','920','13.708','941');T=[]
    for k,v in C2.charge().items():
        if len(v['mots'])<TOT or re.search(r'\bInc\.|Rés\.|Velins',k): continue
        if v['lang']=='Middle Dutch' and any(re.search(r'\b'+re.escape(x)+r'\b',k) for x in herne): continue
        T.append(('homogene_catmus',k,k,[(w,k) for w in v['mots']]))
    W={k:[w for b in B for w in b] for k,B in H.unites().items()}
    for (s,o),w in W.items():
        if len(w)>=TOT: T.append(('homogene_herne',s+' | '+o,s+' | '+o,[(x,o) for x in w]))
    # codex réels, un copiste
    d=pd.read_pickle(R/'donnees/herne_brut.pkl');d=d[(d.region_type=='paragraph')&(d.language=='middledutch')&d.text.notna()&d.content.notna()&d.scribe.notna()]
    d=d[~d.scribe.isin(['none','unknown'])&~d.scribe.str.contains(r'[-?]')];d=d.assign(o=d.content.map(H.oeuvre));d=d[d.o.notna()]
    for (c,s),x in d.groupby(['codex_sig','scribe'],sort=True):
        w=[]
        for (_,),pg in x.groupby(['transkribuspage'],sort=True):
            for o,y in pg.groupby('o',sort=False): w+=[(m,o) for m in latin(re.sub(r'[-¬]\s*\n\s*','','\n'.join(map(str,y.sort_values('reading_order').text))))]
        if len(w)>=TOT and x.o.nunique()>1: T.append(('recueil_reel',s,f'{s} | {c}',w))
    # recueils assemblés
    g=random.Random(41)
    for s in sorted({a for a,_ in W}):
        K=[o for a,o in W if a==s]
        if len(K)<2: continue
        vus=set()
        for essai in range(200):
            if len(vus)>=12: break
            n=g.randint(2,min(4,len(K)));ch=tuple(g.sample(K,n));w=[]
            if frozenset(ch) in vus: continue
            cap=[len(W[s,o]) for o in ch]
            if sum(cap)<TOT: continue
            q=[0]*n;rest=TOT   # parts égales, plafonnées par la longueur de l'œuvre
            while rest>0:
                li=[i for i in range(n) if q[i]<cap[i]];p=max(1,rest//len(li))
                for i in li: a=min(p,cap[i]-q[i],rest);q[i]+=a;rest-=a
            if min(q)<2*U: continue
            for o,m in zip(ch,q): z=g.randint(0,len(W[s,o])-m);w+=[(x,o) for x in W[s,o][z:z+m]]
            vus.add(frozenset(ch));T.append(('recueil_assemble',s,s+' | '+' + '.join(ch),w))
    return T
if __name__=='__main__':
    f=O/'mesures.csv';col=['corpus','groupe','nom','fenetre','mise','critere','z','temoin','simple','pire','purete_simple','purete_pire','part_max_oeuvre','n_oeuvres']
    fait=set(map(tuple,pd.read_csv(f)[['corpus','nom','fenetre','mise']].itertuples(index=False))) if f.exists() else set()
    if not f.exists(): pd.DataFrame(columns=col).to_csv(f,index=False)
    t0=time.time();T=textes();print(Counter(t[0] for t in T),flush=True);n=0
    J=[(t,k) for k in range(4) for t in T]   # d'abord une fenêtre partout
    for (c,gr,nom,w),k in J:
        v=w[k*TOT:(k+1)*TOT]
        if len(v)<TOT: continue
        for mise in('imposee','contigue'):
            if (c,nom,k,mise) in fait: continue
            if time.time()-t0>570: print('arrêt provisoire');sys.exit()
            B0=unites(v,mise=='imposee');oe=[Counter(o for _,o in b).most_common(1)[0][0] for b in B0];co=Counter(oe)
            if c=='recueil_reel' and sum(x>=2 for x in co.values())<2: continue
            B=[[x for x,_ in b] for b in B0];g=random.Random(f'{nom}{k}{mise}')
            z=tri_simple(B);p=tri_pire(B,z[2],g);pur=lambda s:max(Counter(oe[i] for i in s).values())/5
            te=np.nanmean([drel(B,tuple(g.sample(range(NU),5)),g,4) for _ in range(10)])
            r=[c,gr,nom,k,mise,z[1],z[0],te,drel(B,z[2],g,20),drel(B,p,g,20),pur(z[2]),pur(p),max(co.values())/NU,len(co)]
            pd.DataFrame([r]).to_csv(f,mode='a',header=False,index=False);n+=1
            if n%10==0: print(n,round(time.time()-t0),'s',flush=True)
    print('terminé')
