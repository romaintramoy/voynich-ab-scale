"""Contre-examen, POSTÉRIEUR AU RÉSULTAT. Outils communs ; n'importe que des fichiers du projet, n'en modifie aucun."""
import sys,json,random,pathlib,importlib.util,numpy as np,pandas as pd
R=pathlib.Path(__file__).resolve().parents[1];ICI=R/'contre_examen'
for p in('scripts','cle_fixe'): sys.path.insert(0,str(R/p))
def mod(p,n):
    s=importlib.util.spec_from_file_location(n,R/p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
import naibbe as n
M=mod('scripts/08_mesure_finale.py','mf')
TA=json.load(open(ICI/'tailles.json')) if (ICI/'tailles.json').exists() else None
SEUIL={'V1':(.0929,.062),'V2':(.1326,.101)};CASES={'V1':('H1A','P1A'),'V2':('H2B','B2B')}
def init():
    n.init()
def paires():
    d=pd.read_csv(R/'codage/mes_catmus_base.csv');d=d[d.classe.isin(['C1','C2'])];return list(enumerate(zip(d.classe,d.a,d.b)))
def dir_(mu,c,r):
    x=[r.gammavariate(max(c*m,1e-6),1)+1e-9 for m in mu];s=sum(x);return [a/s for a in x]
W=[a/78 for a in n.W0]
