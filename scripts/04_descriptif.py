"""Tableaux descriptifs par case (section x langue x main). IC95 par bootstrap de bifolios."""
import sys,pathlib,pandas as pd,numpy as np
from collections import Counter
sys.path.insert(0,str(pathlib.Path(__file__).parent));from mesure import eva
R=pathlib.Path(__file__).resolve().parents[1];T=R/'tableaux';T.mkdir(exist_ok=True)
d=pd.read_csv(R/'donnees/corpus_ZL.csv',dtype=str,keep_default_na=False);d=d[d.mot.str.fullmatch('[a-z]+')&(d.main!='@')].copy()
d['g']=d.mot.map(eva);d['case']=d.section+' '+d.langue.replace('','?')+d.main
n=d.case.value_counts();d=d[d.case.isin(n[n>=200].index)]
def tab(f,nom,top=None):
    t=pd.DataFrame({c:pd.Series(Counter(x for w in g.g for x in f(w)),dtype=float) for c,g in d.groupby('case')}).fillna(0)
    b=t.copy();t=100*t/t.sum();o=b.sum(axis=1).sort_values(ascending=False).index[:top];t.loc[o].round(3).to_csv(T/f'{nom}.csv');return t.loc[o]
u=tab(lambda w:w,'signes')
tab(lambda w:[''.join(w[i:i+2]) for i in range(len(w)-1)],'bigrammes',150);tab(lambda w:[''.join(w[i:i+3]) for i in range(len(w)-2)],'trigrammes',200)
tab(lambda w:w[:1],'signes_initiaux');tab(lambda w:w[-1:],'signes_finaux');tab(lambda w:[''.join(w)],'mots_frequents',100)
rng=np.random.default_rng(0);L=[]
for c,g in d.groupby('case'):
    lg=g.g.map(len);B=[x.g.map(len).to_numpy() for _,x in g.groupby('bif')]
    b=[np.concatenate([B[i] for i in rng.integers(0,len(B),len(B))]).mean() for _ in range(1000)] if len(B)>2 else [np.nan]
    m=[g.mot.sample(200,random_state=i) for i in range(200)];li=g.groupby(['page','ligne'],sort=False).mot.apply(list)
    L.append(dict(case=c,mots=len(g),bifolios=g.bif.nunique(),long_moy=lg.mean(),ic_bas=np.quantile(b,.025),ic_haut=np.quantile(b,.975),types_200=np.mean([x.nunique() for x in m]),hapax_200=np.mean([(x.value_counts()==1).sum() for x in m]),
      repet_immediate_pct=100*sum(a==b for x in li for a,b in zip(x,x[1:]))/sum(len(x)-1 for x in li),edy_pct=100*g.mot.str.endswith('edy').mean(),ol_or_pct=100*g.mot.str.contains('(?:ol|or)$').mean()))
r=pd.DataFrame(L).round(3);r.to_csv(T/'mots_resume.csv',index=False);print(r.to_string());print(u.head(22).round(1).to_string())
