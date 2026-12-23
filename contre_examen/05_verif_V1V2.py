"""POSTÉRIEUR AU RÉSULTAT, vérification seulement (V1 et V2, jamais un verdict). Retrait d'un bifolio, permutation des bifolios entre les deux cases, transcriptions croisées, position dans la ligne et le paragraphe, mots fréquents, confusions a/o et r/s."""
from commun import *
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
V=mod('scripts/03_voynich.py','vo')
def lire(src='ZL',filtre=None,tr=None):
    d=pd.read_csv(R/f'donnees/corpus_{src}.csv',dtype=str,keep_default_na=False);d=d[d.mot.str.fullmatch('[a-z]+')].copy()
    g=d.groupby(['page','ligne'],sort=False);d['deb']=g.cumcount();d['fin']=g.cumcount(ascending=False)
    if filtre=='interieur': d=d[(d.deb>0)&(d.fin>0)]
    if filtre=='sans_debut_par': d=d[d.debut_par!='1']
    o={}
    for k in('H1A','P1A','H2B','B2B'):
        s,l,h=V.CASE[k];x=d[(d.section==s)&(d.langue==l)&(d.main==h)];o[k]={b:[eva_(w,tr) for w in z.mot] for b,z in x.groupby('bif')}
    return o
def eva_(w,tr):
    for a,b in(tr or ()): w=w.replace(a,b)
    return n.eva(w)
def d_(A,B,s=7,k=20): return M.dist(list(A.values()),list(B.values()),random.Random(s),{},k)
def perm(a):
    A,B,s=a;r=random.Random(5000+s);L=[*A.values(),*B.values()]
    if s: 
        while 1:
            r.shuffle(L)
            try: return M.dist(L[:len(A)],L[len(A):],r,{},20)
            except ValueError: pass
    return M.dist(L[:len(A)],L[len(A):],r,{},20)
if __name__=='__main__':
    C,I=lire(),lire('IT');out=[]
    def note(cas,nom,x): out.append((cas,nom,round(x,4)));print(cas,nom,'%.4f'%x,flush=True)
    for cas,(a,b) in CASES.items():
        note(cas,'principal',d_(C[a],C[b]))
        for k in(a,b):
            if len(C[k])<=5:
                for q in C[k]: note(cas,f'sans {q} ({k})',d_(*[{u:w for u,w in C[z].items() if not(z==k and u==q)} for z in(a,b)]))
        note(cas,'IT/IT',d_(I[a],I[b]));note(cas,'ZL/IT',d_(C[a],I[b]));note(cas,'IT/ZL',d_(I[a],C[b]))
        for k in(a,b): note(cas,f'MEME case {k}, ZL contre IT',d_(C[k],I[k]))
        for nom,X in dict(interieur_ligne=lire(filtre='interieur'),sans_mots_debut_paragraphe=lire(filtre='sans_debut_par'),a_o_fusionnes=lire(tr=[('o','a')]),r_s_fusionnes=lire(tr=[('sh','S'),('s','r')]),ao_et_rs=lire(tr=[('o','a'),('sh','S'),('s','r')])).items(): note(cas,nom,d_(X[a],X[b]))
        for m in(10,30):
            f={w for w,_ in Counter(w for k in(a,b) for z in C[k].values() for w in z).most_common(m)};X={k:{u:[w for w in z if w not in f] for u,z in C[k].items()} for k in(a,b)};note(cas,f'sans les {m} mots les plus fréquents',d_(X[a],X[b]))
    with ProcessPoolExecutor(2) as ex:
        for cas,(a,b) in CASES.items():
            P=np.array(list(ex.map(perm,[(C[a],C[b],s) for s in range(400)],chunksize=10)));p=(1+(P[1:]>=P[0]).sum())/len(P)
            print(cas,'permutation des bifolios : observé %.4f, nul médiane %.4f, 95e %.4f, max %.4f, p=%.4f'%(P[0],np.median(P[1:]),np.quantile(P[1:],.95),P[1:].max(),p),flush=True)
    pd.DataFrame(out,columns=['cas','variante','Drel']).to_csv(ICI/'verif_V1V2.csv',index=False)
