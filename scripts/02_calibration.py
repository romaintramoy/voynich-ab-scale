"""Échelle extérieure : C0 (même manuscrit), C1 (même langue), C2 (langues différentes). Ne lit aucune donnée Voynich."""
import sys,random,itertools,pandas as pd,numpy as np,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).parent));from mesure import *
from concurrent.futures import ProcessPoolExecutor
R=pathlib.Path(__file__).resolve().parents[1]
def blocs(w,t=125): return [w[i:i+t] for i in range(0,len(w)-t+1,t)]
VAR={'principal':(2,False),'types':(2,True),'bigramme':(1,False)}
def charge():
    d=pd.read_parquet(R/'donnees/brut/catmus_texte.parquet');M={}
    for s,g in d.groupby('shelfmark',sort=True):
        if g.language.nunique()!=1: continue
        w=[x for t in g.sort_values('fichier',kind='stable').text for x in latin(t)]
        if len(w)>=2500: M[s]=dict(lang=g.language.iloc[0],genre=g.genre.iloc[0],siecle=int(g.century.iloc[0]),projet=g.project.iloc[0],mots=w)
    return M
BL={}
def init():
    """chaque processus charge une fois les blocs ; les tâches ne portent que des noms"""
    for k,v in charge().items():
        w=v['mots'];t=len(w)//3;BL[k]=blocs(w);BL[k,0]=blocs(w[:t]);BL[k,1]=blocs(w[-t:])
def paire(a):
    cl,ia,ib,(ntr,nte),v,seed=a;o,t=VAR[v];r=random.Random(seed);L=[]
    X,Y=(BL[ia,0],BL[ia,1]) if cl=='C0' else (BL[ia],BL[ib])
    for _ in range(400):
        x,y=partage(X,r,ntr,nte),partage(Y,r,ntr,nte)
        if x and y: L.append(D(x,y,o,t))
        if len(L)==4: break
    return cl,ia,ib,ntr,v,*(np.mean(L,0) if L else (np.nan,np.nan))
def taches(M,n,v,maxi=60):
    """C0 : tous. C1 : au plus maxi paires par langue ; C2 : au plus maxi par couple de langues (tirage fixé). Les poids par langue rendent le surplus inutile."""
    k=sorted(M);nb=Counter(M[a]['lang'] for a in k);ok={l for l,c in nb.items() if c>=3};s=0;G=defaultdict(list)
    for a in k: s+=1;yield('C0',a,a,n,v,s)
    for a,b in itertools.combinations(k,2):
        la,lb=M[a]['lang'],M[b]['lang']
        if la in ok and lb in ok: G['|'.join(sorted((la,lb)))].append((a,b))
    r=random.Random(23)
    for g in sorted(G):
        L=G[g];r.shuffle(L)
        for a,b in L[:maxi]: s+=1;yield('C1' if M[a]['lang']==M[b]['lang'] else 'C2',a,b,n,v,s)
def poids(d,M):
    """chaque langue (C1) ou couple de langues (C2) pèse autant ; langues à >= 3 manuscrits"""
    nb=pd.Series({k:v['lang'] for k,v in M.items()}).value_counts();ok=set(nb[nb>=3].index)
    la,lb=d.a.map(lambda x:M[x]['lang']),d.b.map(lambda x:M[x]['lang'])
    d=d.assign(cle=[x if c=='C0' else '|'.join(sorted((x,y))) for x,y,c in zip(la,lb,d.classe)])
    d=d[(d.classe=='C0')|(la.isin(ok)&lb.isin(ok))].copy()
    d['w']=np.where(d.classe=='C0',1.,1/d.groupby(['classe','cle']).cle.transform('size'));return d
def q(x,w,p):
    o=np.argsort(x);x,w=np.asarray(x)[o],np.asarray(w)[o];return float(np.interp(p,(np.cumsum(w)-w/2)/w.sum(),x))
def auc(a,wa,b,wb):
    a,b=np.asarray(a)[:,None],np.asarray(b)[None];W=np.asarray(wa)[:,None]*np.asarray(wb)[None]
    return float(((b>a)*W+.5*(a==b)*W).sum()/W.sum())
if __name__=='__main__':
    M=charge();m=pd.DataFrame({k:{**v,'mots':len(v['mots'])} for k,v in M.items()}).T
    m.to_csv(R/'donnees/manuscrits_calibration.csv');print(len(M),m.lang.value_counts().to_dict())
    J=[t for v in VAR for t in taches(M,(500,250),v)]+list(taches(M,(250,125),'principal'))
    f=R/'etapes/calibration_partiel.csv';col=['classe','a','b','ntr','variante','D','Drel']
    fait=set(map(tuple,pd.read_csv(f,names=col)[['a','b','ntr','variante']].itertuples(index=False))) if f.exists() else set()
    J=[t for t in J if (t[1],t[2],t[3][0],t[4]) not in fait];print(len(J),'mesures restantes,',len(fait),'déjà faites',flush=True)
    with ProcessPoolExecutor(4,initializer=init) as ex:
        L=[]
        for i,x in enumerate(ex.map(paire,J,chunksize=20),1):
            L.append(x)
            if i%200==0 or i==len(J): pd.DataFrame(L).to_csv(f,mode='a',header=False,index=False);L=[];print(i,'/',len(J),flush=True)
    d=pd.read_csv(f,names=col);d=d[(d.a!='Paris, Mazarine, 1553')&(d.b!='Paris, Mazarine, 1553')].dropna();d.to_csv(R/'etapes/calibration.csv',index=False)
    for (n,v),g in d.groupby(['ntr','variante']):
        g=poids(g,M);c={k:x for k,x in g.groupby('classe')}
        for e in('Drel','D'):
            print(n,v,e,{k:[round(q(x[e],x.w,p),4) for p in(.05,.5,.95)] for k,x in c.items()},'AUC01 %.3f AUC12 %.3f'%(auc(c['C0'][e],c['C0'].w,c['C1'][e],c['C1'].w),auc(c['C1'][e],c['C1'].w,c['C2'][e],c['C2'].w)))
