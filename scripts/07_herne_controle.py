"""Contrôle EXPLORATOIRE (décidé après avoir vu l'échelle de Herne) : l'œuvre pèse-t-elle plus que le copiste ?
Comparaisons appariées : pour chaque W = (copiste i, copiste j, même œuvre o), on compare à S = (i,o)/(i,o') et (j,o)/(j,o')."""
import pandas as pd,pathlib,itertools
R=pathlib.Path(__file__).resolve().parents[1];d=pd.read_csv(R/'etapes/echelle_herne.csv')
for v,g in d.groupby('variante'):
    W=g[(g.classe=='W')&(g.o1!='Dialogues de Grégoire')];S=g[g.classe=='S'];n=k=0;print('\n##',v,'(Grégoire exclu : livres 1-3 contre livre 4, pas le même texte)')
    for _,w in W.iterrows():
        L=[]
        for s in(w.s1,w.s2):
            x=S[(S.s1==s)&((S.o1==w.o1)|(S.o2==w.o1))].Drel;L+=list(x)
        T=g[(g.classe=='T')&(((g.s1==w.s1)&(g.s2==w.s2))|((g.s1==w.s2)&(g.s2==w.s1)))].Drel
        if L: n+=1;k+=w.Drel<min(L);print(f'  {w.o1[:34]:34} {w.s1}/{w.s2}: même œuvre {w.Drel:.3f} | même copiste, autre œuvre : min {min(L):.3f} méd {pd.Series(L).median():.3f} (n={len(L)}) | mêmes 2 copistes, autres œuvres méd {T.median():.3f} (n={len(T)})')
    print('  même œuvre < TOUTES les paires même copiste :',k,'/',n)
