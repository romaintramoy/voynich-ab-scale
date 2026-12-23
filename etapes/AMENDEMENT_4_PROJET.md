# Amendement 4 - PROJET, NON FIGÉ (23/12/2026, 11 h 40, avant toute distance entre cases du Voynich mesurée ici)
Motifs : audit/AUDIT_CODE.md (B1 à B4, I1 à I5), relecture_science/, mains_langues/, CORRECTION_ETIQUETTES_HERNE.md.
1. TEST PRINCIPAL UNIQUE : place de V3 (herbier 1A / herbier 2B) sur l'échelle des manuscrits. Phrase visée : « l'écart A/B dépasse 95 % des écarts entre manuscrits d'une même langue de notre échantillon ». Elle n'est permise que si la borne basse de l'IC95 de V3 dépasse la borne haute de l'IC95 du 95e centile de C1, dans TOUS les recodages retenus. Si les IC se touchent : « indécis ». Sous le seuil : « non concluant ».
2. Recodages : ceux que codage/ retient sur la seule entropie, l'alphabet et la longueur des mots, sans regarder V3. L'échelle est recodée, pas le Voynich.
3. CIRCULARITÉ : A et B sont définis par le texte ; V3 est gonflé par la sélection. Contrôle obligatoire (selection/) : trier les pages d'un même manuscrit d'après une statistique de signes, mesurer l'écart créé par ce tri. V3 n'est interprété que s'il dépasse le 95e centile de ces écarts. Une valeur p de permutation sur V3 n'est pas une preuve : H1 devient descriptif pour V3.
4. H5 n'est plus un test. V3/V1 et V3/V2 sont donnés avec IC, à côté de T/S et T/N de Herne ; W/S retiré. Jamais « inversion ».
5. Protocole 2 (cause) : si G3 échoue, « cause non identifiable par cette méthode » et on s'arrête là. G4 non lancée.
6. Mêmes bifolios tirés pour V1, V2 et V3 dans chaque réplicat. Incertitude par bifolio ; par cahier en variante quand c'est possible.
7. V2 : 126 répartitions, p minimal 1/126 (et non 252 et 0,004).
8. « & » remplacé par ⁊ ; paires de même œuvre, imprimés et étiquettes douteuses traités en variantes.
9. Décisions codées dans un script figé et testé sur de faux livres avant la mesure.
Phrases interdites : deux langues, nombre de copistes, « la main compte plus que le sujet », déchiffrement.
À compléter avant de figer : liste des recodages, seuils par recodage, seuil de sélection.
## Seuils sans recodage (echelles/, 23/12/2026)
95e centile de C1 : 0,325 [0,276 ; 0,414], toutes langues. CHOIX, fait avant la mesure : seuil principal AVEC le latin, le plus sévère ; borne basse de V3 à dépasser = 0,414. Sans latin (0,241 [0,221 ; 0,309]) : variante, jamais le verdict.
Le 5e centile de C2 (0,337 [0,302 ; 0,356]) recouvre l'IC de C1 : dépasser C1 ne veut PAS dire « langues différentes ».
Herne : seules les médianes de N et T ont un IC fiable ; T 95e, S 95e et W ne servent à aucune décision.
Seuils par recodage : à venir (codage/).
## Transparence : ce que nous savions déjà
Avant de figer, nous connaissions des mesures publiées de l'écart herbier 1A / herbier 2B avec d'AUTRES distances : Masciopinto h10 (0,222) et Kugelmass, Zenodo 24974488 (JSD de formes 0,520 ; mains 2, 3, 5 entre elles 0,342 à 0,454 ; bruit 0,319). Le sens et la présence de l'écart sont donc connus ; seule sa place sur une échelle de vrais manuscrits ne l'est pas, à notre connaissance. L'article doit le dire.
## VERSION 2 DU PROJET (après audit/RELECTURE_AMENDEMENT_4.md ; remplace ce qui précède en cas de conflit ; toujours NON FIGÉ)
A. Test principal : différence V3 - (95e centile de C1), bifolios et manuscrits rééchantillonnés ensemble ; condition 1 = borne à 2,5 % de cette différence > 0. Motif : exiger deux IC disjoints est bien plus sévère que 5 % et rendait la règle presque impossible à satisfaire (il fallait Drel ~0,55). Changement fait avant toute mesure, parce que la règle précédente était mal construite.
B. Condition 2 : V3 dépasse le 95e centile de l'écart créé par le tri (selection/), un manuscrit = une voix, tailles 24 et 5 bifolios.
C. Phrase permise seulement si 1 ET 2 passent sur la base ET sur chaque recodage retenu (liste close : base, abrege_bavard, naibbe_long, sauf rejet motivé par codage/ avant la mesure). Mesure unique : Drel trigramme.
D. Issues : « dépasse » (1 et 2) ; « l'ampleur peut venir du tri » (1 sans 2) ; « ne dépasse pas de façon démontrée » (sinon). TOUTES sont publiées.
E. Robustesse : 6 variantes sur 7, sur la base seulement.
F. « & » : règle actuelle gardée partout (retiré), limite signalée, variante avec ⁊. Paires fortes de même œuvre : exclues du principal (E5).
G. Protocole 2 abandonné quel que soit G3 ; G3 rapporté.
H. Phrase exacte : « l'écart entre l'herbier de la main 1 (langue A) et celui de la main 2 (langue B) », jamais « A/B » en général ; centiles « pondérés par langue ».
I. Descriptif seulement : permutation dans les cahiers D à G (288 partages), rapports V3/V1 et V3/V2.
J. La puissance de cette règle (audit/, predictions/) est écrite ici avant de figer. Si elle est faible, l'article l'annonce avant le résultat.
K. (audit, section 4) IC de V3 : couverture 99 % sur livres fictifs, valide mais large. 20 partages par réplicat au lieu de 4.
L. Les p de permutation de V1 et V2 sont descriptives seulement (sections d'un seul tenant : fausses alertes 3/8 et 1/8). Aucun test confirmatoire par permutation ; Holm sans objet.
M. Permutation descriptive de V3 : même calcul pour la valeur observée et les valeurs permutées.
## SEUILS ET CHOIX (12 h 20 ; toujours aucune distance Voynich mesurée ici)
| version | 95e centile C1 [IC95] | 95e centile du tri le plus défavorable [IC95] |
|---|---|---|
| base | 0,323 [0,271 ; 0,405] | 0,100 [0,053 ; 0,104] |
| abrege_bavard | 0,233 [0,184 ; 0,278] | 0,058 [0,035 ; 0,059] |
| naibbe_long | 0,037 [0,027 ; 0,051] | 0,010 [0,009 ; 0,011] |
(C1 : codage/seuils.log, 120 manuscrits, paires fortes de même œuvre exclues ; tri : selection/seuils.csv, 27 manuscrits.)
N. Tri retenu : LE PLUS DÉFAVORABLE (le plus sévère).
O. Condition 2 construite comme la condition 1 : différence V3 - centile du tri, bifolios et manuscrits rééchantillonnés ensemble, borne à 2,5 % > 0.
P. La base est la version la plus exigeante dans les deux conditions : c'est elle qui décidera en pratique. Les recodages montrent qu'un codage verbeux du même texte aurait des seuils PLUS BAS, pas plus hauts. Aucun codage qui augmenterait les écarts n'a été trouvé parmi les 9 essayés ; un tel codage n'est pas exclu.
Q. Trois issues du point D, et seulement elles ; « indécis » et « non concluant » disparaissent.
R. Holm retiré. Manque avant de figer : la puissance (predictions/, double/).
S. (selection/, vers 12 h 20) Recueils à plusieurs œuvres triés au pire : 0,134 (base, surtout assemblés, 5 copistes) ; hors du seuil, mais V3 est aussi comparé à cette valeur dans le texte. Dépasser le seuil de tri ne retire pas le gonflement contenu dans V3. naibbe_long sépare mal tri et manuscrits différents : sa condition 2 est peu informative.
T. (transcriptions/) Une différence de moins de 0,01 entre variantes ne s'interprète pas. Les erreurs de transcription baissent plutôt l'écart (0,013 à 0,023).
U. (codage/, rapport final) Seuils confirmés. Une autre mesure transfère mieux entre codages (D / écart interne moyen : concordance 0,78 contre 0,54), mais elle n'est pas validée : Drel est gardé. Désaccord noté : codage/ recommande le seuil plus sévère 0,405 (borne haute de l'IC). NON retenu comme verdict, car l'incertitude du seuil est déjà comptée dans la différence rééchantillonnée ; mais la comparaison « borne basse de V3 > 0,405 » est rapportée à côté, quel que soit son résultat.
V. Un changement de clé entre A et B pourrait suffire à dépasser le seuil : à écrire dans l'article. Un résultat sous le seuil n'apprend rien sur la ressemblance de A et B.
