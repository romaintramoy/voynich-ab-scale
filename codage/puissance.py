"""Part des paires de manuscrits qui dépasseraient chaque borne haute (valeur ponctuelle, sans l'IC du contraste : majorant de la puissance)."""
import numpy as np
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    import seuils as s
import pandas as pd
z=pd.read_csv(s.I/'seuils.csv');z=z[z.mesure=='Drel2'].set_index('recodage')
for n in('base','abrege_bavard','naibbe_long'):
    d=s.lire('catmus',n)
    for t in('C1','C2'):
        e=d[d.classe==t];g=pd.factorize(pd.Series(['|'.join(sorted((s.L[a],s.L[b]))) for a,b in zip(e.a,e.b)]))[0];w=s.norme(np.ones(len(e)),g,g.max()+1)
        print(n,t,{q:round(float(np.average(e.Drel2>z.C1_95_haut[q],weights=w)),3) for q in('base','abrege_bavard','naibbe_long')})
