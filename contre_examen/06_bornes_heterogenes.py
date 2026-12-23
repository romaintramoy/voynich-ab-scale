"""La borne basse est-elle trop haute avec 3 bifolios ? Faux livres sans différence de section, avec habitudes par bifolio (B5, B3). Même tirage des bifolios que 08 (tirer, dist), mais 4 partages par réplicat au lieu de 20 et 100 réplicats : version allégée."""
from commun import *
from concurrent.futures import ProcessPoolExecutor
F=mod('contre_examen/04_faux_livres.py','fl')
def une(a):
    i,(c,x,y),cas,regle=a
    if len(n.TX[x])<len(n.TX[y]): x,y=y,x
    C=F.livre(i,x,y,cas,regle)
    if C is None: return None
    A,B=(C[k] for k in CASES[cas]);v=M.dist(list(A.values()),list(B.values()),random.Random(7),{});L=[]
    for s in range(100): r=random.Random(900000+s);L.append(M.dist(M.tirer(A,r),M.tirer(B,r),r,{},4))
    return dict(paire=i,classe=c,cas=cas,regle=regle,Drel=v,lo=np.quantile(L,.025),med=np.median(L),hi=np.quantile(L,.975))
if __name__=='__main__':
    P=paires();random.Random(3).shuffle(P);J=[(*p,cas,g) for p in P[:40] for cas,g in(('V1','B5'),('V1','B3'),('V2','B5'))];L=[]
    k=pd.read_csv(R/'cle_fixe/mesures.csv').query("variante=='K0'").set_index('paire').Drel
    with ProcessPoolExecutor(2,initializer=init) as ex:
        for x in ex.map(une,J):
            if x: L.append(x);pd.DataFrame(L).to_csv(ICI/'bornes_heterogenes.csv',index=False)
    d=pd.DataFrame(L);d['ref']=d.paire.map(k)
    for g,e in d.groupby(['cas','regle'],sort=False): print(g,len(e),'borne basse med %.3f max %.3f | biais med-point %.3f | borne basse au-dessus de l’écart K0 de la paire : %d | borne basse >= seuil : %d'%(e.lo.median(),e.lo.max(),(e.med-e.Drel).median(),(e.lo>e.ref).sum(),(e.lo>=SEUIL[g[0]][1]).sum()),flush=True)
    print('FINI')
