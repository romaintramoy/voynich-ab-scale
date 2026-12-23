# Plan écrit avant toute mesure de distance sous recodage (23/12/2026)
Déjà vu : résultats de t3.log et RESULTAT_HERNE.md ; statistiques globales de stats.log. Aucune distance entre cases du Voynich.
## Recodages
Les 8 de codages.py, plus 2 ajoutés (coupe3, naibbe_long) réglés SEULEMENT sur trois statistiques (entropie propre, alphabet, longueur).
« Proche du Voynich » : entropie à 0,25 bit près, alphabet à 5 signes près, longueur à 0,75 signe près, sur Herne ET sur CATMuS.
## Mesures candidates
Drel2 (actuelle), D2 (bits/signe), Dmot2 (bits/mot), Dgain2 = D/(log2 V - H propre), Duni2 = D/log2 V, Drel1, Drel5 (contexte de 5 signes), Dmot5, DN2 = D2 / moyenne des écarts internes N du même corpus et du même recodage.
## Choix et validation
Moitiés A et B : par œuvre à Herne, par manuscrit dans CATMuS (graine 1). Seules les paires internes à une moitié servent.
Note = concordance de Lin (CCC) de log(mesure) entre recodage et base, sur les paires S, T, W (Herne) et C1, C2 (CATMuS), moyenne des 9 recodages et des 2 corpus. Choix du maximum sur A, lecture sur B. Condition : AUC N/S et C0/C1 >= 0,90.
## Rapports
W/S : pour chaque cas W (Grégoire exclu), W / chaque S partageant une unité ; chaque cas W pèse autant. T/S : T / chaque S partageant une unité ; chaque couple de copistes pèse autant. Médiane et 95e centile pondérés.
CATMuS : médiane C1 / médiane C0 et médiane C2 / médiane C1.
Bootstrap : copistes ET œuvres tirés avec remise (poids = produit des multiplicités) ; manuscrits par langue pour CATMuS. 2000 tirages, les mêmes pour tous les recodages.
Stabilité de chaque rapport, par quotient (recodage / base) : « stable » si l'IC95 du quotient est dans [0,80 ; 1,25] ; « instable » si l'IC exclut 1 et que le point sort de [0,80 ; 1,25] ; sinon « non démontré ».
## Complément, toujours avant toute mesure de distance sous recodage
- naibbe_long réglé sur les seules statistiques (poids 4:3:3, 15 % de lettres seules). Proches du Voynich : abrege_bavard et naibbe_long.
- Étiquettes corrigées : α/Horlogium devient X65 ; les 4 paires S de A et G sont retirées (gardées en variante). W de référence : 4 cas (Évangiles A/α et G/α, Nouveau Testament A/α, HadVis).
- α fournit presque toutes les paires S : tirer les copistes ne mesure guère que l'effet de garder ou non α. L'IC des rapports est donc conditionnel à α.
- CATMuS : au plus 70 paires par langue et 25 par couple de langues (allègement).
