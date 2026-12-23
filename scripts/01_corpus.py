"""Corpus Voynich documenté : un mot par ligne, avec page, bifolio, section, langue de Currier, main de Davis.
Texte courant seulement (loci de type P). Métadonnées toujours prises dans ZL3b (voynich.nu).
Choix : [a:b] -> première lecture ; mot contenant ? ou un signe rare @nnn; -> marqué incertain (exclu ensuite) ;
<-> (dessin) = espace ; virgule (espace incertain) = notée, pour pouvoir tester les deux options."""
import re,pandas as pd,pathlib,hashlib
R=pathlib.Path(__file__).resolve().parents[1];B=R/'donnees/brut'
SEC={'H':'herbier','P':'pharmacie','B':'biologique','S':'etoiles','C':'cosmologique','A':'astronomique','Z':'zodiaque','T':'texte_seul'}
def lire(f):
    page=None;meta={};rows=[];types={}
    for l in open(B/f,encoding='latin-1'):
        m=re.match(r'<(f\w+)>\s+<!(.*?)>',l)
        if m: page=m[1];meta[page]=dict(re.findall(r'\$(\w)=([^\s>]+)',m[2]));continue
        m=re.match(r'<(f\w+)\.(\w+),(.)(\w)(\w?)[^>]*>\s+(.*)',l)
        if not m: continue
        types[m[4]]=types.get(m[4],0)+1
        if m[4]!='P': continue
        t=m[6]; deb='<%>' in t
        t=t.replace('<->','.').replace('<~>','.');t=re.sub(r'<.*?>','',t)
        t=re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',t);t=re.sub(r'@\d+;','*',t);t=re.sub(r"[{}]",'',t).strip()
        i=0
        for w in t.split('.'):
            if not w: continue
            for j,x in enumerate(w.split(',')):
                if x: rows.append((m[1],m[2],i,j,int(deb),x)); 
            i+=1
    return meta,rows,types
meta,_,_=lire('ZL3b-n.txt')
for f in ('ZL3b-n.txt','IT2a-n.txt'):
    _,rows,types=lire(f);print(f,'loci par type',types)
    d=pd.DataFrame(rows,columns=['page','ligne','groupe','partie','debut_par','mot'])
    for k,c in dict(quire='Q',bifolio='B',illus='I',langue='L',main='H').items(): d[c if 0 else k]=d.page.map(lambda p:meta.get(p,{}).get(c))
    d['section']=d.illus.map(SEC);d['bif']=d.quire+d.bifolio
    d['sur']=d.mot.str.fullmatch(r"[a-z]+")
    print('pages sans métadonnées',sorted(set(d.page)-set(meta)),'| mots',len(d),'sûrs',int(d.sur.sum()))
    print('signes hors a-z :',d[~d.sur].mot.str.replace('[a-z]','',regex=True).value_counts().head(6).to_dict())
    d.to_csv(R/f'donnees/corpus_{f[:2]}.csv',index=False)
    if f[:2]=='ZL':
        g=d[d.sur].groupby(['section','langue','main'],dropna=False).agg(mots=('mot','size'),pages=('page','nunique'),bifolios=('bif','nunique'),cahiers=('quire','nunique'));print(g.to_string())
with open(R/'donnees/SHA256SUMS','w') as o:
    for p in sorted(B.glob('*-*.txt')): o.write(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name+'\n')
