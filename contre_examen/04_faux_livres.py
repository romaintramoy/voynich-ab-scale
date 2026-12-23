"""Faux livres chiffrés aux effectifs EXACTS par bifolio du Voynich ; dist, tirer, boot du programme 08.
K0 : table et procédé fixes. Bc : même code, même moyenne dans les deux sections, mais préférences entre tables propres à chaque BIFOLIO (Dirichlet, concentration c) : aucun écart de section vrai.
Fp : idem, une table favorite par bifolio, prise avec probabilité p. Sections : deux textes de langue différente ou de même langue."""
from commun import *
from concurrent.futures import ProcessPoolExecutor
import time
def ecrire(t,tailles,regle,r):
    """le texte clair est continu ; chaque bifolio reçoit la suite"""
    s=n.TX[t];p=0;X={}
    if regle=='K0':
        w=n.chiffre(s,r,sum(tailles.values()))
        for b,k in tailles.items(): X[b]=w[p:p+k];p+=k
        return X
    for b,k in tailles.items():
        if regle[0]=='B': q=dir_(W,float(regle[1:]),r)
        else: f=float(regle[1:]);j=r.choices(range(6),n.W0)[0];q=[(1-f)*a+f*(i==j) for i,a in enumerate(W)]
        w=n.chiffre(s[p:],r,k,poids=q);X[b]=w;p+=int(k*1.53)
    return X
def livre(i,x,y,cas,regle):
    r=random.Random(f'livre/{i}/{cas}/{regle}');a,b=CASES[cas];C={a:ecrire(x,TA[a],regle,r),b:ecrire(y,TA[b],regle,r)}
    if any(len(C[k][q])<v for k in C for q,v in TA[k].items()): return None
    return C
def point(a):
    i,(c,x,y),cas,regle=a
    if len(n.TX[x])<len(n.TX[y]): x,y=y,x
    C=livre(i,x,y,cas,regle)
    if C is None: return None
    r=random.Random(7);A,B=CASES[cas];v=M.dist(list(C[A].values()),list(C[B].values()),r,{})
    v0=mod('scripts/03_voynich.py','vo').meme(C['H1A'],r)[1] if cas=='V1' else np.nan
    return dict(paire=i,classe=c,cas=cas,regle=regle,Drel=v,V0=v0)
def bornes(a):
    i,(c,x,y),cas,regle,nb=a
    if len(n.TX[x])<len(n.TX[y]): x,y=y,x
    C=livre(i,x,y,cas,regle)
    if C is None: return None
    B=np.array([M.boot((C,s,{},[CASES[cas]]))[0] for s in range(nb)]);v=M.dist(list(C[CASES[cas][0]].values()),list(C[CASES[cas][1]].values()),random.Random(7),{})
    return dict(paire=i,classe=c,cas=cas,regle=regle,Drel=v,lo=np.quantile(B,.025),med=np.median(B),hi=np.quantile(B,.975))
if __name__=='__main__':
    P=[p for p in paires()];r=random.Random(3);r.shuffle(P);t=time.time()
    k0=pd.read_csv(R/'cle_fixe/mesures.csv').query("variante=='K0'").set_index('paire').Drel;pire=set(k0.nlargest(12).index)
    with ProcessPoolExecutor(2,initializer=init) as ex:
        J=[(*p,cas,g) for cas in('V1','V2') for g in('K0','B50','B20','B10','B5','B3','F0.3','F0.5') for p in (P if g=='K0' else P[:260])]
        d=pd.DataFrame([x for x in ex.map(point,J,chunksize=8) if x]);d.to_csv(ICI/'faux_points.csv',index=False)
        for cas in('V1','V2'):
            e=d[d.cas==cas].groupby('regle',sort=False);v,lo=SEUIL[cas]
            print(cas,'\n',pd.DataFrame(dict(n=e.size(),med=e.Drel.median(),q95=e.Drel.quantile(.95),max=e.Drel.max(),V0_med=e.V0.median(),V0_lo=e.V0.quantile(.05),part_borne=e.Drel.apply(lambda x:(x>=lo).mean()),part_mesure=e.Drel.apply(lambda x:(x>=v).mean()))).round(4).to_string(),flush=True)
        print('durée',time.time()-t,flush=True)
        J=[(*p,cas,'K0',100) for cas in('V1','V2') for p in P if p[0] in pire]+[(*p,cas,g,100) for cas in('V1','V2') for g in('B20','B10','B5') for p in P[:14]]
        L=[]
        for x in ex.map(bornes,J):
            if x: L.append(x);pd.DataFrame(L).to_csv(ICI/'faux_bornes.csv',index=False)
        b=pd.DataFrame(L)
        for (cas,g),e in b.groupby(['cas','regle'],sort=False): print(cas,g,len(e),'Drel med %.3f max %.3f | borne basse med %.3f max %.3f | borne haute max %.3f | biais bootstrap med-point %.3f | borne basse >= seuil : %d'%(e.Drel.median(),e.Drel.max(),e.lo.median(),e.lo.max(),e.hi.max(),(e.med-e.Drel).median(),(e.lo>=SEUIL[cas][1]).sum()),flush=True)
        print('durée',time.time()-t)
