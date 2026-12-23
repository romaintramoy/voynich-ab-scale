"""Recodages. Chaque recodage : fonction(liste de mots, rng) -> liste de mots ; la CLÉ est la même pour tous les textes (graine fixe),
seuls les choix aléatoires (homophones, Naibbe) dépendent du rng du texte. Rangs de fréquence = corpus entier, jamais une classe de paires."""
import sys,importlib.util,pathlib,random,pandas as pd,numpy as np
from collections import Counter
R=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'scripts'));from mesure import *
def mod(n):
    if n in sys.modules: return sys.modules[n]
    s=importlib.util.spec_from_file_location(n,R/f'scripts/{n}.py');m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
VO=set('aeiouy')
def rangs(textes):
    n=Counter(c for w in textes for c in w);return {c:i for i,(c,_) in enumerate(sorted(n.items(),key=lambda x:(-x[1],x[0])))}
class Codeur:
    def __init__(s,rg):
        s.rg=rg;r=random.Random(20261223);s.nr=len(rg)
        # homophones : les 8 signes les plus fréquents ont 3 formes
        s.hom={c:[f'{c}{k}' for k in range(3)] if i<8 else [c] for c,i in rg.items()}
        # code bavard par position : SINGLES signes simples, puis marque + base ; marques différentes au début du mot
        o=list(rg);perm=list(range(len(o)))
        s.simple={};s.double={}
        S=[f's{i}' for i in range(9)]
        for c,i in rg.items():
            if i<7: s.simple[c]=(S[i],)
            else:
                j=i-7;s.double[c]=(j//9%6,S[j%9])   # au-delà de 54 signes rares : confusions (non réversible, signes très rares)
        # tables de type Naibbe : unigramme -> mot ; bigramme -> préfixe(1re lettre)+suffixe(2e lettre)
        # rangs : code de longueur 1-3 sur un petit alphabet de préfixes et un autre de suffixes ; 3 tables aux poids 5:2:1
        P=[f'p{i}' for i in range(8)];Q=[f'q{i}' for i in range(9)];Z=[f'z{i}' for i in range(3)]
        def table(A,r):
            c1=[(a,) for a in A];c2=[(z,a) for z in Z for a in A];c3=[(z,a,b) for z in Z for a in A for b in A[:4]]
            r.shuffle(c1);r.shuffle(c2);r.shuffle(c3);L=c1[:4]+c2+c3
            return {c:L[min(i,len(L)-1)] for c,i in rg.items()}
        s.pre=[table(P,r) for _ in range(3)];s.suf=[table(Q,r) for _ in range(3)]
        # tables longues : 2 signes pour les 9 lettres les plus fréquentes, 3 ensuite (générateur séparé : ne change pas les autres clés)
        r2=random.Random(77)
        def longue(A,Y):
            c2=[(a,y) for a in A for y in Y];c3=[(a,y,b) for a in A for y in Y for b in A[:4] if b!=a]
            r2.shuffle(c2);r2.shuffle(c3);L=c2[:9]+c3;return {c:L[min(i,len(L)-1)] for c,i in rg.items()}
        s.preL=[longue(P,Z) for _ in range(3)];s.sufL=[longue(Q,['y0','y1']) for _ in range(3)]
    # --- recodages
    def base(s,W,r): return W
    def verbeux2(s,W,r): return [tuple(x for c in w for x in (('A'+c,'B') if c in VO else ('C'+c,'D'))) for w in W]
    def fusion(s,W,r):
        m=dict(zip('bcdfghjklmnpqrstvwxz','ttttttttttnnnnnnnnnn'));return [tuple(m.get(c,c) for c in w) for w in W]
    def homophones(s,W,r): return [tuple(r.choice(s.hom[c]) for c in w) for w in W]
    @staticmethod
    def _abr(w):
        f=()
        if len(w)>3:
            for e in('en','er','et','us','um','es','de'):
                if w[-2:]==tuple(e): w=w[:-2];f=('='+e,);break
        return w[:1]+tuple(c for c in w[1:-1] if c not in VO)+(w[-1:] if len(w)>1 else ())+f
    def abrege(s,W,r): return [s._abr(w) for w in W]
    def _v(s,w):
        o=[]
        for i,c in enumerate(w):
            if c[0]=='=': o.append(c if c in('=en','=er') else '=x');continue
            if c in s.simple: o+=s.simple[c]
            else: m,b=s.double[c];o+=[('i' if i==0 else 'm')+str(m//1 if i else m//2),b]
        return tuple(o)
    def abrege_bavard(s,W,r): return [s._v(s._abr(w)) for w in W]
    def coupe2(s,W,r):
        """bavard par position + mots recoupés toutes les 2 lettres ; déterministe (table 1), réversible sauf coupures"""
        o=[]
        for w in W:
            for i in range(0,len(w),2):
                g=w[i:i+2];o.append(s.pre[0][g[0]]+(s.suf[0][g[1]] if len(g)>1 else ()))
        return o
    def naibbe(s,W,r):
        """Naibbe simplifié (inspiré de Greshko 2025, PAS sa table) : espaces du clair effacés, découpe au hasard en 1 ou 2 lettres, table tirée au hasard"""
        t=[c for w in W for c in w];o=[];i=0
        while i<len(t):
            k=1 if r.random()<.4 else 2;g=t[i:i+k];i+=k
            a,b=r.choices(range(3),(5,2,1),k=2)
            o.append(s.pre[a][g[0]]+s.suf[b][g[1]] if len(g)==2 else s.suf[a][g[0]] if r.random()<.5 else s.pre[a][g[0]])
        return o
    def coupe3(s,W,r):
        """bavard par position + mots recoupés toutes les 3 lettres ; déterministe"""
        return [s._v(w[i:i+3]) for w in W for i in range(0,len(w),3)]
    def naibbe_long(s,W,r):
        """comme naibbe, groupes plus longs (2 ou 3 signes par lettre), 15 % de lettres seules, tables 4:3:3"""
        t=[c for w in W for c in w];o=[];i=0
        while i<len(t):
            k=1 if r.random()<.15 else 2;g=t[i:i+k];i+=k;a,b=r.choices(range(3),(4,3,3),k=2)
            o.append(s.preL[a][g[0]]+(s.sufL[b][g[1]] if len(g)==2 else ()))
        return o
NOMS=['base','verbeux2','fusion','homophones','abrege','abrege_bavard','coupe2','naibbe','coupe3','naibbe_long']
def stats(W,rng,k=20):
    """entropie propre 500+250 (mots tirés au hasard), signes distincts >= 0,1 %, longueur moyenne"""
    H=[]
    for _ in range(k):
        x=rng.sample(W,750);V=len({c for w in x for c in w})+1;H.append(Modele(x[:500]).H(x[500:],V))
    n=Counter(c for w in W for c in w);t=sum(n.values())
    return np.mean(H),sum(v>=.001*t for v in n.values()),np.mean([len(w) for w in W])
def herne():
    U=mod('06_herne').unites();return U
def catmus(): return mod('02_calibration').charge()
if __name__=='__main__':
    d=pd.read_csv(R/'donnees/corpus_ZL.csv',usecols=['mot'],dtype=str,keep_default_na=False)   # une seule colonne lue : aucune case possible
    V=[eva(w) for w in d.mot if re.fullmatch('[a-z]+',w)];print('VOYNICH global   H %.2f  alphabet %d  longueur %.2f'%stats(V,random.Random(1)),len(V),'mots')
    U=herne();T=[w for B in U.values() for b in B for w in b];C=Codeur(rangs(T))
    M=catmus();T2={k:v['mots'] for k,v in M.items()};C2=Codeur(rangs([w for t in T2.values() for w in t]))
    for n in NOMS:
        L=[stats(getattr(C,n)([w for b in B for w in b][:20000],random.Random(2)),random.Random(3),4) for B in U.values()]
        L2=[stats(getattr(C2,n)(t[:20000],random.Random(2)),random.Random(3),2) for t in T2.values()]
        print(f'{n:14} Herne H %.2f alph %3.0f long %.2f'%tuple(np.mean(L,0)),'  CATMuS H %.2f alph %3.0f long %.2f'%tuple(np.mean(L2,0)),flush=True)
