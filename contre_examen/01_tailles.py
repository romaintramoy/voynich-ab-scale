"""POSTÉRIEUR AU RÉSULTAT. Description des cases : tailles par bifolio et taille des mots (aucune distance)."""
import sys,pathlib,importlib.util,numpy as np,json
R=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(R/'scripts'))
s=importlib.util.spec_from_file_location('vo',R/'scripts/03_voynich.py');V=importlib.util.module_from_spec(s);s.loader.exec_module(V)
C=V.cases(unite=('H3B','S3A'));o={}
for k in('H1A','P1A','H2B','B2B'):
    o[k]={b:len(w) for b,w in C[k].items()};m=[w for x in C[k].values() for w in x];print(k,len(o[k]),sum(o[k].values()),sorted(o[k].items(),key=lambda t:-t[1]),'long moy %.2f'%np.mean([len(w) for w in m]),'types/mots %.2f'%(len(set(m))/len(m)))
json.dump(o,open(R/'contre_examen/tailles.json','w'))