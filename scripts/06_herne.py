"""Amendement 1 : échelle de l'atelier de Herne (copistes connus). S même copiste/autre œuvre, T autre copiste/autre œuvre, W autre copiste/même œuvre, N interne."""
import sys,random,itertools,re,pathlib,pandas as pd,numpy as np
sys.path.insert(0,str(pathlib.Path(__file__).parent));from mesure import *
from concurrent.futures import ProcessPoolExecutor
R=pathlib.Path(__file__).resolve().parents[1]
F=R/'donnees/brut/herne/spreadsheets/spreadsheets/manuscript_data_metadata.xlsx'
NT=re.compile(r'brief\d?Paulus|handelingen|openb|proloogHieronym|perikopen$')
def oeuvre(c):
    if re.match(r'sph\d',c): return 'Spiegel historiael'
    if NT.match(c): return 'Nouveau Testament (hors évangiles)'
    if re.match(r'evang(Luc|Math|Marc)?$',c): return 'Evangiles'
    if c.startswith('dialogenGreg'): return 'Dialogues de Grégoire'
    if '-' in c or '+' in c or c in('none','TOC','inhoudsopgave'): return None
    return c
def unites(gt=False,mini=1500):
    p=R/'donnees/herne_brut.pkl'
    if not p.exists(): pd.read_excel(F).to_pickle(p)
    d=pd.read_pickle(p);d=d[(d.region_type=='paragraph')&(d.language=='middledutch')&d.text.notna()&d.content.notna()&d.scribe.notna()]
    d=d[~d.scribe.isin(['none','unknown'])&~d.scribe.str.contains(r'[-?]')]
    if gt: d=d[d.transcription=='GT']
    d=d.assign(o=d.content.map(oeuvre));d=d[d.o.notna()];U={}
    for (s,o),g in d.groupby(['scribe','o'],sort=True):
        B=[];cur=[]
        for _,pg in g.groupby(['codex_sig','transkribuspage'],sort=True):
            cur=cur+latin(re.sub(r'[-¬]\s*\n\s*','','\n'.join(map(str,pg.sort_values('reading_order').text))))
            if len(cur)>=125: B.append(cur);cur=[]
        if B and cur: B[-1]=B[-1]+cur
        if sum(map(len,B))>=mini: U[(s,o)]=B
    return U
def classe(a,b): return ('S' if a[0]==b[0] else 'W' if a[1]==b[1] else 'T')
def mesure(t):
    c,a,b,X,Y,o,ty,seed=t;r=random.Random(seed);L=[]
    for _ in range(400):
        x,y=partage(X,r),partage(Y,r)
        if x and y: L.append(D(x,y,o,ty))
        if len(L)==4: break
    return c,*a,*b,*(np.mean(L,0) if L else (np.nan,np.nan))
def ponder(d):
    k=[a if c in 'SN' else '|'.join(sorted((a,b))) for c,a,b in zip(d.classe,d.s1,d.s2)];d=d.assign(cle=k);return d.assign(w=1/d.groupby(['classe','cle']).cle.transform('size'))
def q(x,w,p):
    o=np.argsort(x);x,w=np.asarray(x)[o],np.asarray(w)[o];return float(np.interp(p,(np.cumsum(w)-w/2)/w.sum(),x))
def auc(a,wa,b,wb):
    a,b=np.asarray(a)[:,None],np.asarray(b)[None];W=np.asarray(wa)[:,None]*np.asarray(wb)[None];return float(((b>a)*W+.5*(a==b)*W).sum()/W.sum())
if __name__=='__main__':
    U=unites();print(len(U),'unités',len({s for s,_ in U}),'copistes')
    for (s,o),B in U.items(): print(f'  {s:8} {o:38} {sum(map(len,B)):6} mots {len(B):4} blocs')
    T=[]
    for nom,(o,ty) in dict(principal=(2,False),types=(2,True),bigramme=(1,False)).items():
        for i,(a,b) in enumerate(itertools.combinations(U,2)): T.append((nom,(classe(a,b),a,b,U[a],U[b],o,ty,i)))
        for i,a in enumerate(U):
            m=len(U[a])//2
            if sum(map(len,U[a]))>=3000: T.append((nom,('N',a,a,U[a][:m],U[a][m:],o,ty,9000+i)))
    with ProcessPoolExecutor(5) as ex: r=list(ex.map(mesure,[t for _,t in T],chunksize=8))
    d=pd.DataFrame(r,columns=['classe','s1','o1','s2','o2','D','Drel']);d['variante']=[n for n,_ in T];d.to_csv(R/'etapes/echelle_herne.csv',index=False)
    for v,g in d.dropna().groupby('variante'):
        g=ponder(g);c={k:x for k,x in g.groupby('classe')};print('\n##',v,{k:len(x) for k,x in c.items()})
        for e in('Drel','D'): print(' ',e,{k:[round(q(x[e],x.w,p),3) for p in(.05,.5,.95)] for k,x in c.items()},'AUC N/S %.3f  S/T %.3f'%(auc(c['N'][e],c['N'].w,c['S'][e],c['S'].w),auc(c['S'][e],c['S'].w,c['T'][e],c['T'].w)))
    g=d[d.variante=='principal'];print('\nMême œuvre, copistes différents');print(g[g.classe=='W'].round(3).to_string(index=False))
    print('\nMédiane S par copiste');print(g[g.classe=='S'].groupby('s1').Drel.agg(['median','min','max','size']).round(3).to_string())
