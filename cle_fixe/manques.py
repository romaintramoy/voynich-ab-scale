"""E16, après coup, descriptif : mots de A et B que les tables ne peuvent pas produire ; distance entre moitiés du même groupe."""
import sys;sys.path.insert(0,'cle_fixe')
from reglages import *
s=importlib.util.spec_from_file_location('vo',R/'scripts/03_voynich.py');vo=importlib.util.module_from_spec(s);s.loader.exec_module(vo);C=vo.cases()
inv={'T':'cth','K':'ckh','P':'cph','F':'cfh','C':'ch','S':'sh'}
for c in('H1A','H2B'):
    m=collections.Counter(w for b in C[c].values() for w in b);n=sum(m.values());k=collections.Counter({w:v for w,v in m.items() if w not in U1 and w not in B1})
    print(c,n,'hors tables',round(sum(k.values())/n,3),[(''.join(inv.get(x,x) for x in w),v) for w,v in k.most_common(20)])
    r=random.Random(1);d=[]
    for _ in range(40):
        X,Z=moities(C[c],r);d.append(D(part(X,r),part(Z,r))[1])
    print('  entre moitiés du même groupe : médiane %.3f'%np.median(d))
