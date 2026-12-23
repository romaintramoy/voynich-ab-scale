from commun import *
import time
if __name__=='__main__':
    init();L={k:len(v) for k,v in n.TX.items()};v=np.array(list(L.values()));print('textes',len(v),'lettres : quantiles',np.quantile(v,[0,.25,.5,.75,1]),'>=16000',(v>=16000).sum(),'>=4200',(v>=4200).sum())
    k=max(L,key=L.get);r=random.Random(1);t=time.time();w=n.chiffre(n.TX[k],r,2400);print('mots/lettre',2400/3700,'chiffrer',time.time()-t)
    B=[w[j:j+300] for j in range(0,2400,300)];t=time.time();M.dist(B,B,r,{});print('dist K=20 :',time.time()-t)
