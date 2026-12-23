# Biais de codage : rapport final (23/12/2026)
Aucune distance entre cases du Voynich n'a été calculée. 03_voynich.py n'a pas été exécuté.
**Réponse courte.** Aucune mesure ne rend les écarts indépendants du système d'écriture. Une lecture à sens unique (« au-delà ») reste possible avec un seuil prudent. « Compatible » et « dans l'échelle » restent interdits.

## 1. Recodages retenus (entropie, alphabet, longueur seulement)
Voynich, texte entier : 2,23 bits/signe ; 22 signes ; 4,46 signes par mot. Tolérance écrite dans PLAN.md : 0,25 / 5 / 0,75, à Herne et dans CATMuS.
| recodage | Herne | CATMuS | retenu |
|---|---|---|---|
| abrege_bavard (abréviation, puis 1 ou 2 signes selon la lettre et la position) | 2,31 / 18 / 4,78 | 2,33 / 17 / 4,76 | oui |
| naibbe_long (inspiré du Naibbe, ce n'est pas sa table) | 2,03 / 22 / 4,30 | 2,02 / 22 / 4,27 | oui |
| fusion ; coupe3 ; coupe2 ; naibbe ; verbeux2 ; homophones ; abrege | voir stats2.log | | non |

naibbe_long a été réglé (six combinaisons essayées) sur ces trois statistiques, avant toute mesure de distance sous recodage (complément de PLAN.md). La ligne naibbe_long de stats2.log est l'ancien réglage ; la version finale est dans stats3.log.

## 2. Seuils, Drel, 500 + 250 mots [IC95]
C1, C2 : bootstrap des manuscrits par langue. T : bootstrap des copistes. 2000 tirages.
| | 95e de C1 | 5e de C2 | 95e de T |
|---|---|---|---|
| base | 0,323 [0,271 ; 0,405] | 0,330 [0,307 ; 0,364] | 0,257 [0,177 ; 0,373] |
| abrege_bavard | 0,233 [0,184 ; 0,278] | 0,215 [0,193 ; 0,236] | 0,198 [0,130 ; 0,321] |
| naibbe_long | 0,037 [0,027 ; 0,051] | 0,012 [0,010 ; 0,019] | 0,026 [0,015 ; 0,030] |

Les 7 autres recodages, l'IC copistes x œuvres, D et Drel5 : seuils.csv. Entre les deux recodages retenus, le seuil C1 change d'un facteur 6. Les trois statistiques ne suffisent donc pas à fixer l'échelle.

## 3. Quelle mesure transfère le mieux ?
Concordance (Lin) avec la base, choix sur la moitié A, lecture sur la moitié B :
| mesure | A | B | B, recodages retenus | AUC interne/externe la plus basse |
|---|---|---|---|---|
| DN2 = D / écart interne moyen | 0,798 | 0,779 | 0,650 | 0,772 |
| Drel5 | 0,636 | 0,594 | 0,517 | 0,728 |
| Drel2 (actuelle) | 0,595 | 0,539 | 0,452 | 0,767 |
| D2 brut | 0,519 | 0,468 | 0,348 | 0,772 |

DN2 est la meilleure sur les deux moitiés, mais AUCUNE mesure ne remplit la condition prévue (AUC >= 0,90 partout) : pas de mesure validée. Ce sont les deux codes de type Naibbe qui la font échouer.
Le 95e centile de C1 en DN2 va encore de 10,3 (base) à 13,2 et 25,3. L'ordre des paires se conserve mieux que le niveau (rang moyen environ 0,92).
Sous naibbe_long, l'instrument est presque aveugle avec 500 mots : AUC C0/C1 0,836 ; S/T 0,479.

## 4. Rapports
- T/S (304 paires T, 38 couples de copistes), médiane : base 1,71 [0,65 ; 2,86] ; abrege_bavard 1,56 [0,64 ; 3,66] ; naibbe_long 1,07 [0,30 ; 4,84]. Tous ces IC contiennent 1.
- Quotient recodage/base de T/S : 0,91 [0,80 ; 1,49] et 0,63 [0,20 ; 2,16]. Stabilité non démontrée pour les deux retenus ; démontrée pour homophones et abrege seulement.
- W/S : 4 cas, inutilisable. Médiane 0,42 [0,30 ; 1,93] en base.
- C2/C1 (CATMuS) : base 2,64 ; abrege_bavard 3,02 (non démontré) ; naibbe_long 4,34 (instable).
- α porte presque toutes les paires S. Les tirages sans aucune paire S sont écartés (1811 valides sur 2000 pour T/S) : l'IC est conditionnel à α.

## 5. Amendement 4
**Point 1 : tenable, à sens unique, avec une correction.** Exiger tous les recodages revient à garder le seuil le plus haut. Avec les deux retenus, c'est 0,278. Je recommande **0,405**, borne haute de la base et maximum des 10 versions testées, car deux recodages ne couvrent pas tous les systèmes possibles.
Prix à payer (puissance.log, valeurs ponctuelles, donc majorant) : part des vraies paires de langues différentes au-dessus du seuil
| seuil | textes en base | en abrege_bavard | en naibbe_long |
|---|---|---|---|
| 0,278 | 99 % | 81 % | 0 % |
| 0,405 | 74 % | 34 % | 0 % |

Un résultat sous le seuil n'apprend donc rien.
**Point 2 : tenable pour le choix des recodages** (fait sans V3), pas comme garantie que l'échelle est la bonne.

## 6. Texte prêt à figer
- Mesure : Drel, trigramme, 500 + 250 mots, telle quelle. DN2 en descriptif seulement.
- Seuil : borne basse de l'IC95 (bifolios) de Drel(V3) > 0,405. Rapporter aussi 0,278 et 0,051. Entre 0,278 et 0,405 : « dépend du système d'écriture supposé », donc indécis.
- Permis : « l'écart A/B dépasse 95 % des écarts entre manuscrits d'une même langue de notre échantillon, sous les dix versions du texte testées ». Seulement si le contrôle de sélection (amendement 4, point 3) passe aussi.
- Interdit : « compatible », « dans l'échelle », « taille d'un changement de langue », « autre copiste », « inversion », toute conclusion d'un résultat sous le seuil, toute phrase valant pour « tout système d'écriture ».
- V3/V1 et V3/V2 : descriptifs, sans comparaison décisive à T/S.

## 7. Vérifié / supposé
Vérifié : ordres 1, 2, 5 identiques à mesure.D sur une paire de Herne ; fichier Herne/abrege_bavard identique octet pour octet après l'allègement mémoire ; PLAN.md inchangé depuis le début des mesures (sha256).
Supposé : que ces recodages ressemblent au système du Voynich ; que la même clé sert partout. Un changement de clé ou de système entre A et B pourrait à lui seul dépasser le seuil.
Limites : CATMuS allégé (816 paires, 70 par langue, 25 par couple) ; 4 partages par texte, réutilisés d'une paire à l'autre ; imprimés et étiquettes douteuses gardés ; variante « types » non testée ; moitiés A et B de Herne partageant des copistes.
Écart au plan : le script retient DN2 par défaut quand aucune mesure ne passe la condition ; ce n'est pas une validation.
## Relancer
mesurer.py, seuils.py, analyser.py, puissance.py (.venv, PYTHONUTF8=1). Journaux : seuils.log, analyse.log.
