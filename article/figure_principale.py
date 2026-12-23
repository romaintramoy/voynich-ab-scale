"""Figure et chiffres de la version courte. Usage : .venv/Scripts/python.exe -X utf8 article/figure_principale.py
Lit codage/mes_catmus_*.csv (échelle de l'amendement 4) et cle_fixe/mesures.csv. Aucune nouvelle distance n'est calculée.
Valeurs du Voynich : programme double, etapes/RESULTAT_VOYNICH.md. Part des paires sous V3 : descriptif ajouté APRÈS le résultat."""
import pathlib,numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg');import matplotlib.pyplot as plt
R=pathlib.Path(__file__).resolve().parents[1];F=R/'article/fig'
L=pd.read_csv(R/'donnees/manuscrits_calibration.csv',index_col=0).lang.to_dict()
V={'V1':(.093,.062,.144),'V2':(.133,.101,.154),'V3':(.208,.182,.251)}
E=[('base','Letters as written'),('abrege_bavard','Re-encoding 1'),('naibbe_long','Re-encoding 2')]
def q(x,w,p):
    o=np.argsort(x);x,w=x[o],w[o];return float(np.interp(p,(np.cumsum(w)-w/2)/w.sum(),x))
def lire(code,cl):
    d=pd.read_csv(R/f'codage/mes_catmus_{code}.csv');d=d[(d.classe==cl)&d.D2.notna()]
    k=pd.Series(['|'.join(sorted((L[a],L[b]))) for a,b in zip(d.a,d.b)],index=d.index)
    return (d.D2/d.own2).values,(1/k.groupby(k).transform('size')).values,d,k
plt.rcParams.update({'font.family':'serif','font.serif':['Times New Roman','Times','STIXGeneral'],'mathtext.fontset':'stix','font.size':8.5,'axes.linewidth':.6,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'pdf.fonttype':42})
fig,ax=plt.subplots(figsize=(6.3,2.75));y=0;T=[];GR={'C1':'#6b6b6b','C2':'#b5b5b5'}
for code,nom in E:
    for cl,t in(('C1','same language'),('C2','different languages')):
        x,w,d,k=lire(code,cl);c=[q(x,w,p) for p in(.05,.25,.5,.75,.95)]
        parts={v:round(100*w[x<V[v][0]].sum()/w.sum(),1) for v in V}
        print(code,cl,'paires',len(x),'manuscrits',len(set(d.a)|set(d.b)),'groupes',k.nunique(),'centiles 5/25/50/75/95',[round(z,3) for z in c],'part sous V1 V2 V3 (%)',parts)
        ax.plot([c[0],c[4]],[y,y],color=GR[cl],lw=1.6,solid_capstyle='butt',zorder=2);ax.plot([c[1],c[3]],[y,y],color=GR[cl],lw=7,solid_capstyle='butt',zorder=2)
        ax.plot([c[2]]*2,[y-.27,y+.27],color='white' if code!='naibbe_long' else '#111111',lw=1.4,zorder=3);T.append((y,f'{nom}: {t}' if cl=='C1' else t));y-=1
    y-=.55
bas=y+.9
for v,t in(('V1','V1'),('V2','V2'),('V3','V3 (A/B)')):
    m,a,b=V[v];ax.axvspan(a,b,color='#000000',alpha=.07 if v=='V3' else 0,lw=0,zorder=0)
    ax.plot([m,m],[bas,.6],color='#111111',lw=1.2 if v=='V3' else .8,ls='-' if v=='V3' else (0,(3,2)),zorder=4);ax.text(m,.72,t,ha='center',va='bottom',fontsize=8.5)
ax.set_yticks([a for a,_ in T],[b for _,b in T]);ax.tick_params(axis='y',length=0);ax.set_ylim(bas,1.25);ax.set_xlim(-.012,None);ax.set_xlabel(r'Relative excess cross-entropy, $D_{\mathrm{rel}}$')
fig.subplots_adjust(left=.32,right=.985,top=.99,bottom=.16);F.mkdir(exist_ok=True)
fig.savefig(F/'position.pdf',metadata={'Author':None,'Creator':None,'Producer':None,'CreationDate':None});fig.savefig(F/'position.png',dpi=200)
d=pd.read_csv(R/'cle_fixe/mesures.csv');print(list(d.columns))
