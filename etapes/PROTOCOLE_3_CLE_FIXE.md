# Protocole 3 : un code verbeux à clé fixe peut-il produire l'écart entre sections ? (23/12/2026)
Statut : EXPLORATOIRE CONFIRMÉ PAR RÈGLE FIGÉE. V1, V2, V7 et le résultat sur deux codes simplifiés étaient déjà connus. N'est pas connu au moment de figer : tout résultat avec la table publiée du Naibbe.
## Cible (même main, même langue de Currier, sections différentes)
V1 herbier A / pharmacie, main 1 : Drel 0,093, borne basse 0,062. V2 herbier B / biologique, main 2 : 0,133, borne basse 0,101. V7 (mains 2 et 3) : descriptif.
## Code
Table publiée de Greshko (2025, licence MIT modifiée), procédé réécrit d'après naibbe_v2.py (17/36 lettres seules, paquet de 78 cartes, refus des mots ambigus). Le programme de l'auteur n'est pas exécuté. Contrôle : au moins 95 % des mots du texte chiffré livré par l'auteur doivent être productibles par la table lue ici.
Textes clairs : manuscrits CATMuS, mêmes paires que codage/ (C1 même langue, C2 langues différentes), nettoyage de l'auteur ; 8 blocs de 300 mots chiffrés par texte ; signes EVA fusionnés, mesure identique au Voynich, donc valeurs directement comparables.
## Variantes
K0 table et procédé fixes (test principal). H50, H10, H3 : chaque texte a ses propres préférences entre les 6 tables (Dirichlet centrée sur le paquet, concentration 50, 10, 3). S : part de lettres seules propre à chaque texte, uniforme de 0,2 à 0,8. HS : H3 et S. X : échange alpha/beta3 dans un des deux textes (idée de l'auteur pour A). P2, P4, P8, P23 : 2, 4, 8 ou 23 lettres permutées dans la clé du second texte.
## Décision
K0 est « trop uniforme » si les bornes basses de V1 ET de V2 dépassent le 95e centile pondéré des écarts de K0 entre langues différentes ET entre manuscrits de même langue. Même lecture exigée en bits (D). Sinon : « non établi ».
Pour les autres variantes, descriptif : part des paires atteignant la borne basse de V1 et de V2. « Peut produire » si 5 % ou plus des paires C1 l'atteignent.
## Phrases permises si « trop uniforme »
« Le Naibbe tel que publié, à table et procédé fixes, ne produit pas l'écart observé entre sections d'une même main, même en changeant la langue du texte clair. » Interdit : « le Voynich n'est pas un code », « tous les codes sont exclus », tout déchiffrement.
