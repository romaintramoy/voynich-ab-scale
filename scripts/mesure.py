import re,unicodedata,random,math
from collections import Counter,defaultdict
COMP=[('cth','T'),('ckh','K'),('cph','P'),('cfh','F'),('ch','C'),('sh','S')]
def eva(w,fusion=True):
    if fusion:
        for a,b in COMP: w=w.replace(a,b)
    return tuple(w)
def latin(s):
    s=unicodedata.normalize('NFD',s.lower());out=[]
    # ponctuation = séparateur (otras/razones), sauf apostrophes et tirets internes ; ⁊ est un signe
    s=''.join(' ' if unicodedata.category(c)[0] in 'PS' and c not in "⁊'’ʼ-" else c for c in s)
    for w in s.split():
        w=''.join(c for c in w if unicodedata.category(c)[0] in 'LM' or unicodedata.category(c)=='Co' or c=='⁊')
        if w: out.append(tuple(w))
    return out
class Modele:
    """n-gramme de signes intra-mot, Witten-Bell. V = taille de l'alphabet commun (fin de mot comprise)."""
    def __init__(s,mots,ordre=2,types=False):
        s.o=ordre;s.c=[defaultdict(Counter) for _ in range(ordre+1)]
        for w in (sorted(set(mots)) if types else mots):
            q=('^',)*ordre+w+('$',)
            for i in range(ordre,len(q)):
                for k in range(ordre+1): s.c[k][q[i-k:i]][q[i]]+=1
        s.t=[{h:(sum(c.values()),len(c)) for h,c in lv.items()} for lv in s.c]
    def H(s,mots,V,types=False):
        tot=n=0;memo={}
        for w in (sorted(set(mots)) if types else mots):
            if w not in memo:
                q=('^',)*s.o+w+('$',);b=0
                for i in range(s.o,len(q)):
                    p=1/V
                    for k in range(s.o+1):
                        h=q[i-k:i]
                        if h in s.t[k]:
                            N,T=s.t[k][h];p=(s.c[k][h][q[i]]+T*p)/(N+T)
                    b-=math.log2(p)
                memo[w]=(b,len(w)+1)
            b,l=memo[w];tot+=b;n+=l
        return tot/n
def D(X,Y,ordre=2,types=False):
    """X=(train,test), Y=(train,test) -> (D bits/signe, Drel)"""
    V=len({c for t in (*X,*Y) for w in t for c in w})+1
    a,b=Modele(X[0],ordre,types),Modele(Y[0],ordre,types)
    own=(a.H(X[1],V,types)+b.H(Y[1],V,types))/2;cro=(b.H(X[1],V,types)+a.H(Y[1],V,types))/2
    return cro-own,(cro-own)/own
def partage(blocs,rng,ntr=500,nte=250):
    """blocs : listes de mots indépendantes. Deux moitiés disjointes équilibrées, puis tirage de mots sans remise."""
    ks=list(range(len(blocs)));rng.shuffle(ks);a=[];b=[]
    for k in ks:
        (a if len(a)<=2*len(b) else b).extend(blocs[k])
    if len(a)<ntr or len(b)<nte: return None
    return rng.sample(a,ntr),rng.sample(b,nte)
