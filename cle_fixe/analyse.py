import pandas as pd,numpy as np,json,glob,pathlib
R=pathlib.Path(__file__).resolve().parents[1];L=pd.read_csv(R/'donnees/manuscrits_calibration.csv',index_col=0).lang.to_dict()
d=pd.read_csv(R/'cle_fixe/mesures.csv');d['g']=[L[a] if c=='C1' else '/'.join(sorted((L[a],L[b]))) for c,a,b in zip(d.classe,d.a,d.b)]
r=json.load(open(glob.glob(str(R/'double/sorties/reel/principal*.json'))[0],encoding='utf8'));V={'Drel':r['lecture'],'D':r['lecture_D']}
def wq(x,w,p): o=np.argsort(x);x,w=x[o],w[o];return float(np.interp(p,(np.cumsum(w)-w/2)/w.sum(),x))
for m in('Drel','D'):
    b={v:V[m]['IC95'][v][0] for v in('V1','V2','V7')};print(m,'mesuré',{v:round(V[m]['ecart'][v],3) for v in b},'bornes basses',{v:round(x,3) for v,x in b.items()})
    for (v,c),e in d.groupby(['variante','classe'],sort=False):
        w=(1/e.groupby('g').g.transform('size')).to_numpy();x=e[m].to_numpy()
        print(f'  {v:4}{c} n={len(e)} mediane {wq(x,w,.5):.4f} 95e {wq(x,w,.95):.4f} max {x.max():.4f} | part >= borne',{k:'%.0f%%'%(100*w[x>=y].sum()/w.sum()) for k,y in b.items()},'entropie %.2f'%e.entropie.mean())
