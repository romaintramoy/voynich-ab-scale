"""Ajouté APRÈS le résultat : K0 (table fixe) avec les types distincts et le bigramme, à comparer aux mêmes variantes du Voynich (etapes/voynich_A4.csv)."""
import naibbe as n,random,numpy as np,pandas as pd
def une(a):
    i,c,x,y=a;r=random.Random(f'rob/{i}');B=[]
    for z in(x,y): w=n.chiffre(n.TX[z],r,2400);B.append([w[j:j+300] for j in range(0,2400,300)])
    P=[(n.partage(B[0],r),n.partage(B[1],r)) for _ in range(20)]
    return dict(classe=c,a=x,b=y,types=np.mean([n.D(p,q,2,True)[1] for p,q in P]),bigramme=np.mean([n.D(p,q,1)[1] for p,q in P]))
if __name__=='__main__':
    d=pd.read_csv(n.R/'codage/mes_catmus_base.csv');d=d[d.classe.isin(['C1','C2'])]
    with n.ProcessPoolExecutor(5,initializer=n.init) as ex: e=pd.DataFrame(ex.map(une,zip(range(len(d)),d.classe,d.a,d.b),chunksize=8))
    e.to_csv(n.R/'cle_fixe/robustesse.csv',index=False);v=pd.read_csv(n.R/'etapes/voynich_A4.csv').set_index('variante')
    for m in('types','bigramme'):
        print(m,'Voynich bornes basses V1 %.3f V2 %.3f'%(v.V1_lo[m],v.V2_lo[m]),{c:'95e %.4f max %.4f'%(g[m].quantile(.95),g[m].max()) for c,g in e.groupby('classe')},'paires >= V1 : %d/%d'%((e[m]>=v.V1_lo[m]).sum(),len(e)))
