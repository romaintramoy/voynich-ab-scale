"""Protocole 3. Réécriture du Naibbe (Greshko 2025, Cryptologia, doi 10.1080/01611194.2025.2566408) d'après sa table publiée ; mesure : scripts/mesure.py."""
import sys,csv,random,unicodedata,pathlib,importlib.util,collections,numpy as np,pandas as pd
R=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'));from mesure import *
from concurrent.futures import ProcessPoolExecutor
T=['alpha','beta1','beta2','beta3','gamma1','gamma2'];W0=[28,14,11,11,7,7];AZ='abcdefghijklmnopqrstuvwxyz'
G={r['code']:r['glyphs'] for r in csv.DictReader(open(R/'donnees/brut/naibbe/naibbe_tables.csv',encoding='utf-8-sig'))}
g=lambda s,t,l:G.get(f'{s}_{t}_{l}') or None
UNI={g('unigram',t,l) for t in T for l in AZ}-{None}
CAT=collections.defaultdict(set)
for t in T:
    for l in AZ:
        for u in T:
            for m in AZ:
                p,q=g('prefix',t,l),g('suffix',u,m)
                if p and q: CAT[p+q].add((t,l,u,m))
def clair(mots):
    s=unicodedata.normalize('NFD',''.join(''.join(w) for w in mots).lower());s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    for a,b in(('æ','ae'),('œ','oe'),('ð','d'),('þ','th'),('ł','l'),('ß','ss'),('ø','o'),('w','uu'),('j','i'),('k','c')): s=s.replace(a,b)
    return ''.join(c for c in s if c in AZ and g('unigram','alpha',c))
def chiffre(s,r,n,poids=None,seul=17/36,perm=None,echange=False):
    """poids=None : paquet de 78 cartes battu ; sinon tirage indépendant avec ces poids"""
    if perm: s=s.translate(perm)
    pile=[];o=[];i=0
    def table():
        if poids is not None: t=r.choices(T,poids)[0]
        else:
            if not pile: pile.extend(t for t,k in zip(T,W0) for _ in range(k));r.shuffle(pile)
            t=pile.pop()
        return {'alpha':'beta3','beta3':'alpha'}.get(t,t) if echange else t
    while len(o)<n and i<len(s):
        if i==len(s)-1 or r.random()<seul: o.append(g('unigram',table(),s[i]));i+=1;continue
        for _ in range(200):
            t,u=table(),table();w=g('prefix',t,s[i])+g('suffix',u,s[i+1])
            if w not in UNI and len(CAT[w])==1: break
        o.append(w);i+=2
    return [eva(w) for w in o]
def permutation(k,r):
    l=[c for c in AZ if g('unigram','alpha',c)];x=r.sample(l,min(k,len(l)));return str.maketrans(dict(zip(x,x[1:]+x[:1])))
VAR=['K0','H50','H10','H3','S','HS','X','P2','P4','P8','P23']
def reglage(v,r,second):
    o={}
    if v[0]=='H':
        c=3 if v=='HS' else int(v[1:]);x=[r.gammavariate(c*w/78,1) for w in W0];o['poids']=[a+1e-9 for a in x]
    if v in('S','HS'): o['seul']=r.uniform(.2,.8)
    if v=='X' and second: o['echange']=True
    if v[0]=='P' and second: o['perm']=permutation(int(v[1:]),r)
    return o
def init():
    global TX
    s=importlib.util.spec_from_file_location('ca',R/'scripts/02_calibration.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m);TX={k:clair(x['mots']) for k,x in m.charge().items()}
def une(a):
    i,c,x,y,v=a;r=random.Random(f'{i}/{v}/20261223');B=[]
    for k,z in enumerate((x,y)):
        w=chiffre(TX[z],r,2400,**reglage(v,r,k));B.append([w[j:j+300] for j in range(0,len(w),300)])
    if min(sum(map(len,b)) for b in B)<900: return None
    d=np.mean([(lambda p,q:(*D(p,q),(Modele(p[0]).H(p[1],25))))(partage(B[0],r),partage(B[1],r)) for _ in range(20)],0)
    return dict(paire=i,classe=c,a=x,b=y,variante=v,D=d[0],Drel=d[1],entropie=d[2],mots=min(sum(map(len,b)) for b in B))
if __name__=='__main__':
    w=[x for x in open(R/'donnees/brut/naibbe/nathist.txt',encoding='utf-8').read().split()];ok=np.mean([x in UNI or x in CAT for x in w]);print('mots de l’auteur productibles : %.4f sur %d'%(ok,len(w)),flush=True)
    assert ok>=.95
    d=pd.read_csv(R/'codage/mes_catmus_base.csv');d=d[d.classe.isin(['C1','C2'])];J=[(i,c,a,b,v) for v in VAR for i,(c,a,b) in enumerate(zip(d.classe,d.a,d.b))]
    if '--essai' in sys.argv: J=J[::400]
    with ProcessPoolExecutor(3,initializer=init) as ex:
        L=[]
        for k,x in enumerate(ex.map(une,J,chunksize=8)):
            if x: L.append(x)
            if k%693==692: pd.DataFrame(L).to_csv(R/'cle_fixe/mesures.csv',index=False);print(k+1,len(J),flush=True)
    if '--essai' in sys.argv: print(len(L),'essais, entropie %.2f'%np.mean([x['entropie'] for x in L]),'mots min',min(x['mots'] for x in L))
    else: pd.DataFrame(L).to_csv(R/'cle_fixe/mesures.csv',index=False)
