# Protocole (figé avant toute mesure de distance sur le Voynich) - 23/12/2026
## Déjà connu, donc pas présenté comme nouveau
A et B diffèrent ; à section constante, l'effet main+langue dépasse l'effet de section à main constante (Masciopinto h10-h11, vocabulaire). Section, main, langue et cahier sont presque confondus.
Avant le gel, seuls les effectifs par case ont été vus, plus les résultats publiés par d'autres.
## Question
Sur une échelle tirée de vrais manuscrits médiévaux, l'écart A/B et les écarts de section ont-ils la taille d'un écart (C0) interne à un manuscrit, (C1) entre manuscrits d'une même langue, (C2) entre langues ?
## Mesure
Modèle de signes intra-mot (trigramme avec bornes de mot, lissage Witten-Bell, base uniforme sur l'union des alphabets).
D(X,Y) = moyenne symétrique de [entropie croisée du test sous le modèle de l'autre - sous le modèle du même texte], en bits/signe.
Apprentissage 500 mots, test 250 mots, partout. Mesure primaire : Drel = D / entropie croisée propre moyenne. Secondaire : D brut.
Apprentissage et test d'un même texte viennent de blocs disjoints : bifolios (Voynich), blocs contigus de 125 mots (CATMuS). Moyenne sur 20 partages (Voynich), 4 (CATMuS).
Glyphes primaires : EVA avec ch, sh, cth, ckh, cph, cfh fusionnés. CATMuS : NFD, minuscules, lettres + diacritiques + ⁊. Manuscrits CATMuS retenus : >= 2500 mots, une seule langue.
## Classes de calibration
C0 : premier tiers contre dernier tiers du même manuscrit. C1 : deux manuscrits de même langue. C2 : deux langues différentes. Chaque langue pèse autant dans C1, chaque couple de langues autant dans C2 (langues avec >= 3 manuscrits).
## Validation de l'instrument (calibration seule)
G1 : AUC(C0 contre C1) >= 0,90. G2 : AUC(C1 contre C2) >= 0,90. Une porte manquée = la frontière correspondante n'est pas interprétée.
## Contrastes Voynich (ZL3b, texte courant)
V1 herbier 1A / pharmacie 1A. V2 herbier 2B / biologique 2B. V3 herbier 1A / herbier 2B.
Descriptifs (trop peu de bifolios, pas de p) : V4 herbier 3B / étoiles 3B ; V5 étoiles 3A (f58) / étoiles 3B ; V6 pharmacie 1A / biologique 2B ; V7 biologique 2B / étoiles 3B ; V0 herbier 1A contre lui-même.
Pour V4 et V5, la case à un seul bifolio est partagée par page : D y est probablement surestimé.
## Hypothèses et décisions
H1 : permutation des bifolios entre les deux cases, V1-V3, Holm, alpha 0,05 (V2 : 252 partages, p min 0,004).
H2 : Drel(V3) > Drel(V1) et > Drel(V2) ; bootstrap des bifolios, IC 95 % des deux différences au-dessus de 0.
H3 (principale) : place de V3 dans C1 et C2. "Compatible avec une même langue écrite par deux copistes" si l'IC95 de Drel(V3) est sous le 95e centile de C1 ; "au-delà" si au-dessus ; sinon indécis. "Taille d'un changement de langue" si l'IC est au-dessus du 5e centile de C2.
Même lecture pour V1 et V2 avec le 95e centile de C0.
## Interprétation interdite
Être de la taille d'un écart entre langues ne prouve pas deux langues ; être dans C1 ne prouve pas que c'est une langue. L'échelle classe une ampleur, pas une cause.
## Robustesse (tout est rapporté)
D brut ; types distincts au lieu d'occurrences ; EVA brut ; bigramme ; transcription IT (Takahashi) ; virgules non coupées ; sans débuts de ligne. Conclusion H3 dite robuste si identique dans >= 6 variantes sur 7.
Dose-réponse : permutation de k = 2, 4, 8 des 20 signes les plus fréquents, dans herbier 1A et dans les manuscrits, pour situer un changement partiel de clé.
