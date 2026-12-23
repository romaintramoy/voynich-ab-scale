"""E13. Recette de Greshko (section 4) pour passer de B à A : a) alpha<->beta3, b) sans gamma2, c) N isolé = daiin. Appliquée au second texte."""
from naibbe import *
import naibbe
DAIIN=g('unigram','alpha','n')
def recette(s,r,n,seul=17/36):
    pile=[];o=[];i=0
    def table():
        while True:
            if not pile: pile.extend(t for t,k in zip(T,W0) for _ in range(k));r.shuffle(pile)
            t=pile.pop()
            if t!='gamma2': return {'alpha':'beta3','beta3':'alpha'}.get(t,t)
    while len(o)<n and i<len(s):
        if i==len(s)-1 or r.random()<seul:
            t=table();o.append(DAIIN if s[i]=='n' else g('unigram',t,s[i]));i+=1;continue
        for _ in range(200):
            t,u=table(),table();w=g('prefix',t,s[i])+g('suffix',u,s[i+1])
            if w not in UNI and len(CAT[w])==1: break
        o.append(w);i+=2
    return [eva(w) for w in o]
def une(a):
    i,c,x,y=a;r=random.Random(f'{i}/R/20261224');B=[]
    for k,z in enumerate((x,y)):
        w=(recette if k else chiffre)(naibbe.TX[z],r,2400);B.append([w[j:j+300] for j in range(0,len(w),300)])
    if min(sum(map(len,b)) for b in B)<900: return None
    d=np.mean([D(partage(B[0],r),partage(B[1],r)) for _ in range(20)],0)
    return dict(paire=i,classe=c,a=x,b=y,variante='R',D=d[0],Drel=d[1])
if __name__=='__main__':
    assert DAIIN=='daiin',DAIIN
    d=pd.read_csv(R/'codage/mes_catmus_base.csv');d=d[d.classe.isin(['C1','C2'])];J=list(zip(range(len(d)),d.classe,d.a,d.b))
    with ProcessPoolExecutor(3,initializer=init) as ex: L=[x for x in ex.map(une,J,chunksize=8) if x]
    e=pd.DataFrame(L);e.to_csv(R/'cle_fixe/recette.csv',index=False)
    la=pd.read_csv(R/'donnees/manuscrits_calibration.csv',index_col=0).lang.to_dict()
    e['g']=[la[a] if c=='C1' else '/'.join(sorted((la[a],la[b]))) for c,a,b in zip(e.classe,e.a,e.b)]
    print('paires',len(e))
    for c,f in e.groupby('classe'):
        w=(1/f.groupby('g').g.transform('size')).to_numpy();x=f.Drel.to_numpy();o=np.argsort(x);q=np.cumsum(w[o])/w.sum()
        print(c,len(f),'mediane %.4f 95e %.4f max %.4f'%(np.interp(.5,q,x[o]),np.interp(.95,q,x[o]),x.max()),{k:'%d (%.1f%%)'%((x>=v).sum(),100*w[x>=v].sum()/w.sum()) for k,v in dict(V1=.062,V2=.101,V3=.182).items()})
