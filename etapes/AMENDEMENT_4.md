# Amendement 4 - règle finale (23/12/2026)
Écrite avant toute distance entre cases du Voynich mesurée dans ce projet. Remplace, pour les décisions, le protocole initial et les amendements 2 et 3. Historique et motifs : AMENDEMENT_4_PROJET.md.
Déjà connu par la littérature : A et B diffèrent (Currier ; Masciopinto h10 : 0,222 ; Kugelmass 2026 : 0,520, autres distances). Seule la place de l'écart parmi de vrais manuscrits est testée.

## Question
L'écart d'écriture entre l'herbier de la main 1 (langue A, 24 bifolios) et celui de la main 2 (langue B, 5 bifolios), noté V3, dépasse-t-il 95 % des écarts entre manuscrits médiévaux d'une même langue de notre échantillon ?

## Mesure
Drel de scripts/mesure.py (trigramme de signes, 500 + 250 mots, 20 partages), transcription ZL, digrammes EVA fusionnés. 2000 réplicats ; un réplicat tire une fois les bifolios de chaque case et sert à V1, V2 et V3.

## Décision
Condition 1 : borne à 2,5 % de (V3 - 95e centile de C1) > 0, bifolios et manuscrits rééchantillonnés.
Condition 2 : borne à 2,5 % de (V3 - 95e centile de l'écart créé par le tri le plus défavorable) > 0.
Les deux doivent passer sur les trois versions de l'échelle :
| version | 95e centile C1 | 95e centile du tri |
|---|---|---|
| base | 0,323 | 0,100 |
| abrege_bavard | 0,233 | 0,058 |
| naibbe_long | 0,037 | 0,010 |
Issues : « dépasse » (1 et 2) ; « l'ampleur peut venir du tri » (1 sans 2) ; « ne dépasse pas de façon démontrée » (sinon). Toutes sont publiées.
Robustesse : même issue dans au moins 6 des 7 variantes du protocole initial (D brut, types, EVA brut, bigramme, transcription IT, virgules recollées, sans débuts de ligne), sur la base. D brut, types et bigramme utilisent leur propre 95e centile de C1. Condition 2 : seuil du trigramme pour types et bigramme (le programme double peut utiliser un seuil propre s'il en a un) ; non définie pour D brut, jugé sur la condition 1.

## Puissance (double/RAPPORT.md, 210 faux livres)
Fausses alertes 0 % [0 ; 3]. En pratique il faut un V3 mesuré d'environ 0,43. Vrai écart de 0,32 à 0,42 : presque jamais détecté ; au-dessus de 0,45 : détecté 41 fois sur 41. Un résultat sous le seuil ne montre donc pas que A et B se ressemblent.

## Descriptif seulement
V1 (herbier / pharmacie, main 1), V2 (herbier / biologique, main 2), V3/V1 et V3/V2 avec IC ; V4 à V7 ; permutation ; comparaison de la borne basse de V3 à 0,405 ; repères Bullinger, Nuremberg, CoReMA, Herne ; recueils triés (0,134).

## Phrases interdites quel que soit le résultat
Deux langues ; nombre de copistes ; « la main compte plus que le sujet » ; compatible avec ; déchiffrement. Main et langue de Currier sont confondues, A et B sont définis par le texte, et un changement de clé pourrait suffire à dépasser le seuil.

## Mesure unique, par deux programmes
scripts/08_mesure_finale.py et double/mesure_finale.py. Accord exigé : même issue, et V3 à 0,02 près. En cas de désaccord, on cherche l'erreur et on publie les deux valeurs.

## Prédictions écrites d'avance (predictions/RAPPORT.md, 30 livres artificiels par condition ; V3 médian [5e-95e], écriture claire / verbeuse)
Deux copistes 0,06 [0,03-0,20] / 0,04 ; deux orthographes 0,09 [0,04-0,19] / 0,06 ; abréviations 0,12 [0,07-0,19] ; dérive 0,02 à 0,05 ; copie-modification à réglages proches 0,14 [0,10-0,19] ; clés différant par 2 signes 0,14 [0,07-0,50] / 0,10.
Deux langues 0,56 [0,40-0,73] / 0,42 [0,29-0,53] ; clés différant par 8 signes 0,68 [0,36-0,94] / 0,34 ; copie-modification à réglages éloignés 0,47 [0,28-0,69].
Lecture permise : « dépasse » rend peu compatibles, AUX AMPLITUDES ESSAYÉES, un simple changement de copiste, d'orthographe, d'abréviations ou une dérive ; il ne départage pas langues, clés et générateur. « Ne dépasse pas » n'exclut rien.
Limite : 5 couples de copistes seulement ; tri A/B non simulé ; écart de copistes plus grand déjà vu ailleurs (CoReMA wo1 : 0,36 en 500 + 250 mots).

## Vérifié avant de figer (23/12/2026)
Lecture du vrai corpus identique dans les deux programmes, bifolio par bifolio (comptes de mots seulement). Mêmes distances : faux livre 0,0140 / 0,0138 ; livre latin-français 0,3786 / 0,3783. Seuil effectif d'environ 0,43 dans les deux. Le programme 08 est de Claude, double/ d'un agent Claude : deux écritures séparées, pas deux auteurs humains.
Reste ouvert : validation élargie du programme double (section 6 de son rapport) inachevée ; elle ne change ni les seuils ni la décision.
