"""Protocole 4. --controle : faux livres seulement. --voynich : exige sorties du contrôle conformes et protocole figé."""
from naibbe import *
import naibbe,hashlib,math
import recette as RC
LET=[c for c in AZ if g('unigram','alpha',c)]
U1=collections.defaultdict(list)
for t in T:
    for l in LET:
        if g('unigram',t,l): U1[eva(g('unigram',t,l))].append((t,l))
B1={}
for w,s in CAT.items():
    if w not in UNI and len(s)==1: B1.setdefault(eva(w),next(iter(s)))
B1={w:x for w,x in B1.items() if w not in U1}
SC=None
def em(mots,pu=None,n=30):
    """poids, part seule, lettres ; pu donné = fréquences du texte clair"""
    c=collections.Counter(mots);w={t:k/78 for t,k in zip(T,W0)};lib=pu is None;pu=pu or {l:1/len(LET) for l in LET}
    nu=sum(k for x,k in c.items() if x in U1);nb=sum(k for x,k in c.items() if x in B1);p1=collections.Counter();p2=collections.Counter();wb=collections.Counter()
    for x,k in c.items():
        if x in B1: t,l,u,m=B1[x];wb[t]+=k;wb[u]+=k;p1[l]+=k;p2[m]+=k
    for _ in range(n):
        wu=collections.Counter();lu=collections.Counter()
        for x,k in c.items():
            if x in U1:
                q=[w[t]*pu.get(l,0)+1e-12 for t,l in U1[x]];z=sum(q)
                for (t,l),a in zip(U1[x],q): wu[t]+=k*a/z;lu[l]+=k*a/z
        z=nu+2*nb+3;w={t:(wu[t]+wb[t]+.5)/z for t in T}
        if lib: pu={l:(lu[l]+.2)/(nu+.2*len(LET)) for l in LET}
    f=lambda p:[(p[l]+.2) for l in LET]
    return [w[t] for t in T],min(.98,max(.02,(nu+1)/(nu+nb+2))),([pu.get(l,0) for l in LET],f(p1),f(p2))
def libre(P,r,n,w,s):
    o=[]
    A,Bb,Cc=(r.choices(LET,p,k=4*n) for p in P);i=0
    while len(o)<n:
        if r.random()<s: o.append(eva(g('unigram',r.choices(T,w)[0],r.choice(A))));continue
        for _ in range(200):
            t,u=r.choices(T,w,k=2);x=g('prefix',t,r.choice(Bb))+g('suffix',u,r.choice(Cc))
            if x not in UNI and len(CAT[x])==1: break
        o.append(eva(x))
    return o
def sortie(src,r,w,s,n=2400):
    if not isinstance(src,str): return libre(src,r,n,w,s)
    k=r.randrange(max(1,len(src)-6*n));return chiffre(src[k:],r,n,poids=w,seul=s)
bl=lambda o:[o[j:j+300] for j in range(0,len(o),300)]
def part(X,r):
    for _ in range(300):
        p=partage(X,r)
        if p: return p
    raise ValueError
def score(X,src,w,s,graine,k):
    r=random.Random(graine);N=bl(sortie(src,r,w,s));return float(np.mean([D(part(X,r),part(N,r))[1] for _ in range(k)]))
def affine(X,src,w,s,graine,pas=120):
    r=random.Random(graine);x=[math.log(a+1e-4) for a in w]+[math.log(s/(1-s))]
    def dec(x): m=max(x[:6]);e=[math.exp(a-m) for a in x[:6]];z=sum(e);return [a/z for a in e],1/(1+math.exp(-x[6]))
    b=score(X,src,*dec(x),graine,4);e=.6
    for i in range(pas):
        y=[a+r.gauss(0,e) if r.random()<.5 else a for a in x];y[6]=max(-4,min(4,y[6]));v=score(X,src,*dec(y),graine,4)
        if v<b: x,b,e=y,v,e*1.15
        else: e=max(.08,e*.97)
    return b,*dec(x)
def ajuste(a):
    """X ajustement, Z évaluation ; renvoie T et L"""
    nom,X,Z,graine,textes=a;m=[w for b in X for w in b];o=dict(nom=nom,graine=graine)
    w,s,P=em(m);b,w,s=affine(X,P,w,s,graine);o.update(L_fit=b,L_ev=score(Z,P,w,s,graine+1,20),L_poids=[round(x,3) for x in w],L_seul=round(s,3))
    c=[]
    for k in textes:
        x=naibbe.TX[k];q=collections.Counter(x);n=sum(q.values());w,s,_=em(m,{l:q[l]/n for l in LET});c.append((score(X,x,w,s,graine,4),k,w,s))
    h=min(((*affine(X,naibbe.TX[k],w,s,graine),k) for _,k,w,s in sorted(c)[:3]),key=lambda y:y[0]);b,w,s,k=h
    o.update(T_fit=b,T_ev=score(Z,naibbe.TX[k],w,s,graine+1,20),T_poids=[round(x,3) for x in w],T_seul=round(s,3),T_texte=k);return o
def moities(C,r):
    ks=list(C)
    while 1:
        r.shuffle(ks);m=(len(ks)+1)//2;X,Z=[C[k] for k in ks[:m]],[C[k] for k in ks[m:]]
        try: [part(Y,r) for Y in (X,Z)];return X,Z
        except ValueError: pass
def textes():
    init();L=pd.read_csv(R/'donnees/manuscrits_calibration.csv',index_col=0).lang.to_dict();r=random.Random(4);A=[];H=[]
    for l in sorted(set(L.values())):
        k=[x for x in sorted(L) if L[x]==l and len(naibbe.TX.get(x,''))>=9000];r.shuffle(k);A+=k[:3];H+=k[3:]
    return A,H
if __name__=='__main__':
    A,H=textes();print('textes',len(A),'réserve',len(H),flush=True);r=random.Random(11);J=[];src=hashlib.sha256((R/'etapes/PROTOCOLE_4_REGLAGES.md').read_bytes()+pathlib.Path(__file__).read_bytes()).hexdigest()
    F=R/'cle_fixe/reglages_controle.csv'
    if '--controle' in sys.argv:
        for i in range(24):
            k=r.choice(H);w=[r.gammavariate(3*x/78,1)+1e-9 for x in W0];o=chiffre(naibbe.TX[k],r,24*330,poids=w,seul=r.uniform(.2,.8))
            if i>=12:
                S=sorted({c for m in o for c in m});q=r.sample(S,4);d=dict(zip(q,q[1:]+q[:1]));o=[tuple(d.get(c,c) for c in m) for m in o]
            n=len(o)//24;X,Z=moities({j:o[j*n:(j+1)*n] for j in range(24)},r);J.append(('vrai' if i<12 else 'signes',X,Z,1000+i,A))
    else:
        assert src==(R/'etapes/PROTOCOLE_4.gel').read_text().split()[0],'non figé'
        d=pd.read_csv(F);
        for m in 'LT':
            v=(d[d.nom=='vrai'][m+'_ev']<.093).sum();f=(d[d.nom=='signes'][m+'_ev']>=.093).sum();print('contrôle',m,v,f);assert v>=11 and f>=11
        s=importlib.util.spec_from_file_location('vo',R/'scripts/03_voynich.py');vo=importlib.util.module_from_spec(s);s.loader.exec_module(vo);C=vo.cases()
        for c in('H1A','H2B','P1A','B2B'):
            m=[w for b in C[c].values() for w in b];print(c,len(m),'productibles %.3f'%np.mean([w in U1 or w in B1 for w in m]),'types %.3f'%np.mean([w in U1 or w in B1 for w in set(m)]),flush=True)
        for c in('H1A','H2B'):
            X=list(C[c].values());k0=[];kr=[]
            for i,k in enumerate(A):
                q=random.Random(i);k0.append(np.mean([D(part(X,q),part(bl(chiffre(naibbe.TX[k],q,2400)),q))[1] for _ in range(20)]));kr.append(np.mean([D(part(X,q),part(bl(RC.recette(naibbe.TX[k],q,2400)),q))[1] for _ in range(20)]))
            print(c,'K0 médiane %.3f min %.3f'%(np.median(k0),min(k0)),'| recette %.3f min %.3f'%(np.median(kr),min(kr)),flush=True)
            for i in range(10): X,Z=moities(C[c],r);J.append((c,X,Z,2000+i,A))
            X=list(C[c].values());J.append((c+'_tout',X,X,3000,A))
        F=R/'cle_fixe/reglages_voynich.csv'
    with ProcessPoolExecutor(4,initializer=init) as ex:
        L=[]
        for x in ex.map(ajuste,J): L.append(x);print(len(L),'/',len(J),x['nom'],round(x['L_ev'],3),round(x['T_ev'],3),flush=True)
    d=pd.DataFrame(L);d.to_csv(F,index=False);print(d[['nom','L_fit','L_ev','T_fit','T_ev','T_texte','L_poids','L_seul','T_poids','T_seul']].round(3).to_string());print(d.groupby('nom')[['L_ev','T_ev']].agg(['median','min','max']).round(3).to_string());print('empreinte',src)
