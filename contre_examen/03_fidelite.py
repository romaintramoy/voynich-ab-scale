"""Les écarts au programme de l'auteur changent-ils Drel ? K0 du projet contre : lignes de 50 lettres avec paquet neuf ; 3 % d'espaces ôtés ; 52 cartes ; naibbe.py (v1 : 52 cartes, seul filtre UNI) + tout."""
from commun import *
from concurrent.futures import ProcessPoolExecutor
P78,P52=[28,14,11,11,7,7],[20,8,8,8,4,4]
def bat(s,r,nb,paquet=P78,ligne=0,sup=0.,v1=False):
    """réécriture d'après naibbe_v2.py / naibbe.py ; ligne=longueur de ligne claire (0 : tout d'un tenant)"""
    out=[];g=n.g
    for a in range(0,len(s),ligne or len(s)):
        t=s[a:a+(ligne or len(s))];pile=[];i=0;o=[]
        def tab():
            if not pile: pile.extend(x for x,k in zip(n.T,paquet) for _ in range(k));r.shuffle(pile)
            return pile.pop()
        while i<len(t):
            if i==len(t)-1 or r.random()<17/36: o.append(g('unigram',tab(),t[i]));i+=1;continue
            for _ in range(10000):
                w=g('prefix',tab(),t[i])+g('suffix',tab(),t[i+1])
                if w not in n.UNI and (v1 or len(n.CAT[w])==1): break
            o.append(w);i+=2
        z=[o[0]]
        for w in o[1:]:
            if sup and r.random()<sup: z[-1]+=w
            else: z.append(w)
        out+=z
        if len(out)>=nb: break
    return [n.eva(w) for w in out[:nb]]
F={'projet':None,'reecrit':{},'lignes50':dict(ligne=50),'espaces3':dict(sup=.03),'52cartes':dict(paquet=P52),'v1_tout':dict(paquet=P52,ligne=50,sup=.03,v1=True)}
def une(a):
    i,(c,x,y)=a;e=dict(paire=i,classe=c)
    for k,o in F.items():
        r=random.Random(f'fid/{i}/{k}');B=[]
        for z in(x,y): w=n.chiffre(n.TX[z],r,2400) if o is None else bat(n.TX[z],r,2400,**o);B.append([w[j:j+300] for j in range(0,2400,300)])
        e[k]=M.dist(B[0],B[1],r,{})
    return e
if __name__=='__main__':
    # A. texte clair et chiffré livrés par l'auteur (Pline)
    A=ICI/'donnees_auteur';cl=open(A/'nathist_groupes.txt',encoding='utf-8').read().split();ch=open(A/'nathist_chiffre.txt',encoding='utf-8').read().split()
    print('groupes',len(cl),'mots',len(ch),'part de lettres seules %.4f (17/36=%.4f)'%(np.mean([len(x)==1 for x in cl]),17/36))
    s=''.join(cl);blo=lambda w:[w[j:j+300] for j in range(0,len(w)-299,300)]
    au=blo([n.eva(x) for x in ch]);r=random.Random(1)
    m1=blo(n.chiffre(s,r,len(ch)));m2=blo(n.chiffre(s,r,len(ch)))
    print('Pline : auteur contre notre réécriture Drel %.4f | nous contre nous %.4f'%(np.mean([M.dist(au,m1,r,{}) for _ in range(5)]),np.mean([M.dist(m1,m2,r,{}) for _ in range(5)])),flush=True)
    # B. mêmes paires, procédures différentes : une paire sur 4 + les 40 plus grands écarts K0
    k0=pd.read_csv(R/'cle_fixe/mesures.csv').query("variante=='K0'").set_index('paire').Drel;top=set(k0.nlargest(40).index);J=[p for p in paires() if p[0]%4==0 or p[0] in top]
    with ProcessPoolExecutor(2,initializer=init) as ex: d=pd.DataFrame(ex.map(une,J,chunksize=4))
    d.to_csv(ICI/'fidelite.csv',index=False)
    print(len(d),'paires (les 40 plus grands écarts K0 comprises)');print(d[list(F)].describe(percentiles=[.5,.95]).loc[['50%','95%','max']].round(4).to_string())
    print('paires >= 0,062 :',{k:int((d[k]>=.062).sum()) for k in F})
