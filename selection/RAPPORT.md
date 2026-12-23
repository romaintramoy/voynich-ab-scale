# Écart créé par le seul tri (écrit au fur et à mesure, aucune donnée Voynich)
Règles : REGLE.md (écrite avant tout calcul) et REGLE_2.md (ajoutée ensuite pour la condition 2 du test principal ; base déjà vue en partie). Le témoin (partages au hasard) donne Drel = 0,000 : tout l'écart mesuré vient du tri. Les « facteurs » de 02_bilan.log divisent par ce zéro : à ignorer.

## 1. Seuil pour la condition 2 (REGLE_2 : 27 manuscrits, une voix chacun, 24 et 5 unités de 355 mots)
95e centile de Drel [IC95 par bootstrap des manuscrits] :
| Version | tri simple | tri le plus défavorable | gonflement moyen simple | gonflement moyen défavorable |
|---|---|---|---|---|
| base | 0,073 [0,027 ; 0,085] | 0,100 [0,053 ; 0,104] | 0,022 [0,016 ; 0,030] | 0,040 [0,032 ; 0,050] |
| abrege_bavard | 0,025 [0,015 ; 0,026] | 0,058 [0,035 ; 0,059] | 0,011 [0,009 ; 0,014] | 0,027 [0,022 ; 0,032] |
| naibbe_long | 0,004 [0,003 ; 0,007] | 0,010 [0,009 ; 0,011] | 0,001 [0,001 ; 0,002] | 0,008 [0,007 ; 0,008] |

Avec 27 voix, le 95e centile est presque le maximum : la borne haute de l'IC est bloquée par le manuscrit le plus élevé et sous-estime l'incertitude. Base : Nero E VI 0,104, Valladolid 251 0,101, KBR 2485 0,096.

## 2. Règle d'origine (REGLE.md, base, bifolios imités)
| Corpus | simple, 95e centile | défavorable, 95e centile | gonflement simple / défavorable |
|---|---|---|---|
| homogènes (30 textes) | 0,084 [0,027 ; 0,085] | 0,101 [0,053 ; 0,104] | 0,020 / 0,038 |
| recueils (23 textes, 5 copistes) | 0,122 [0,093 ; 0,122] | 0,134 [0,098 ; 0,134] | 0,074 / 0,096 |

Lecture fixée d'avance : homogènes entre 0,066 et 0,093, donc « à corriger par le gonflement » ; recueils au-dessus de 0,093 (médiane S de Herne), donc un écart de taille S ne prouve rien dans un volume qui peut mêler plusieurs œuvres.
Le tri défavorable choisit 5 unités d'une seule œuvre dans 96 % des fenêtres de recueils (tri simple : 50 %) : il retrouve les œuvres.
Unités contiguës au lieu de bifolios : plus haut (homogènes 0,099 et 0,130 ; recueils 0,114 et 0,158).

## 3. Limites et écarts à la règle
- Les recueils viennent presque tous d'assemblages (20 sur 23), de 5 copistes seulement ; ils ne sont pas dans le seuil de la partie 1. Le seuil décrit donc surtout des livres à une œuvre. Si l'herbier du Voynich est un recueil, il est trop bas : 0,134 serait alors le repère, sur la base seulement.
- Recueils assemblés : œuvres à parts égales, plafonnées par leur longueur, et non 24 contre le reste comme le disait REGLE.md.
- REGLE_2 a été écrite après avoir vu une partie de la base, avant tout recodage.
- « Homogène » n'est pas vérifié pour CATMuS (mains et œuvres inconnues).
- Tri défavorable = maximum local, pas maximum prouvé ; il maximise G², pas Drel.
- naibbe_long écrase tout : tri défavorable 0,010, contre C1 médian 0,012 (codage/). Sous ce recodage, un écart entre deux manuscrits se distingue mal d'un simple tri.
- Dépasser ce seuil dit seulement que le tri seul ne suffit pas dans ces manuscrits. Cela ne retire pas le gonflement contenu dans V3.
