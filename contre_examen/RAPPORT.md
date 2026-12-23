# Contre-examen du protocole 3 (relecteur critique, 23/12/2026)
Tout calcul de ce dossier est POSTÉRIEUR au résultat : vérification, jamais verdict. Version finale.
## 1. Fidélité au programme de l'auteur (dépôt greshko/naibbe-cipher, branche main, lu sans être exécuté)
- Table : fichier identique octet par octet à celui du projet. Exemple chiffré de Pline : identique aussi.
- naibbe_v2.py utilise le paquet de 78 cartes (USE_78_CARD_DECK = True) et le même refus des mots ambigus que cle_fixe/naibbe.py. naibbe.py (v1) utilise 52 cartes et refuse seulement les mots égaux à un mot d'une lettre. Le projet suit donc bien v2 : « 78 et non 52 » n'est pas un écart avec v2.
- L'auteur chiffre ligne par ligne, avec un paquet neuf à chaque ligne, et livre aussi une version avec 3 % d'espaces ôtés.
- Texte clair de Pline livré par l'auteur, chiffré par notre réécriture, contre le texte chiffré livré par l'auteur : Drel 0,0016 (nous contre nous : 0,0002). La réécriture est fidèle à cette mesure.
- Échange alpha/beta3 pour passer de B à A : NON TROUVÉ dans le dépôt, le supplément Zenodo (S1 à S4) ni les fils 4848 et 5081 de voynich.ninja. L'article (tandfonline) répond 403, donc non lu. X ne doit pas être attribué à l'auteur tant que la phrase n'est pas lue dans l'article.
- Le supplément (S1.5) envisage explicitement qu'un scribe ait une préférence non aléatoire pour une table sur une page. H n'est donc pas une idée étrangère à l'auteur.
## 4. Antériorité (sources lues)
- Masciopinto, voynich-manuscript-decipher, docs/HYBRID.md et reports/mechanisms/hybrid/topics/REPORT.md (copie locale) : code Naibbe avec un texte clair différent par section, sur la suite des folios du manuscrit. Écart entre sections (JS sur les MOTS) au-dessus du hasard : 0,002, contre 0,160 pour le manuscrit. À l'intérieur de la langue A (herbier/pharmacie) : classement 0,55 contre 0,944 ; langue B : 0,50 contre 0,976. C'est une antériorité DIRECTE, plus proche que Zhang et Sheng.
- Le même dépôt (h10) mesure herbier/pharmacie à main 1 : excès JS 0,117, p ajusté 0,072 avec un hasard qui tient compte de la dérive ; main 2 : 0,169, p ajusté 0,11.
- Zhang et Sheng, arXiv 2610.34499v2 : A contre B seulement pour le Naibbe (0,003 à 0,005 bit contre 0,093). Leur statistique entre sections ne sert qu'à des programmes de copie.
- UntoastedToast/naibbe-cipher-habits (README, RESULTS.md) : table favorite par bifolio, idée attribuée à la section 4.2 de Greshko. Mesure Hurst et 42 mesures, pas l'écart entre sections.
- Greshko, voynich.ninja, fil 4848 page 3 : dit lui-même que le modèle fait la moyenne de tout le Voynich B et que la variation entre sections y est considérable.
## 1 bis. Les écarts au programme changent-ils Drel ? (03_fidelite.py, 203 paires dont les 40 plus grands écarts K0)
| procédé | médiane | 95e | max |
|---|---|---|---|
| projet | 0,010 | 0,037 | 0,044 |
| lignes de 50 lettres, paquet neuf à chaque ligne | 0,010 | 0,036 | 0,044 |
| 3 % d'espaces ôtés | 0,010 | 0,037 | 0,047 |
| 52 cartes | 0,011 | 0,039 | 0,050 |
| programme v1 avec les trois à la fois | 0,010 | 0,036 | 0,054 |
Aucune paire n'atteint 0,062. Aucun de ces écarts ne change la conclusion. Le « 0,052 au plus » dépend toutefois du tirage : écrire « environ 0,05 ».
## 3. Autres explications de V1 et V2 (05_verif_V1V2.py, postérieur au résultat ; valeurs ponctuelles)
- Étiquettes : exclues dès le corpus (01_corpus.py ne garde que les lieux de type P). Objection levée.
- Transcription : V1 = 0,098 (ZL/ZL), 0,090 (IT/IT), 0,097 (ZL/IT), 0,095 (IT/ZL). V2 : 0,127 ; 0,126 ; 0,136 ; 0,127. a/o et r/s fusionnés : 0,095 et 0,121. Une fraction minime. Les erreurs communes à ZL et IT restent invisibles.
- Position : mots intérieurs aux lignes seulement 0,108 et 0,149 ; sans les lignes qui ouvrent un paragraphe 0,102 et 0,133. La position ne crée pas l'écart.
- Mots très répétés : sans les 30 plus fréquents 0,109 et 0,113.
- Un bifolio retiré : V1 de 0,079 à 0,116 ; V2 de 0,119 à 0,132.
- « ZL contre IT dans la même case » donne des valeurs négatives : le même texte se trouve des deux côtés du partage. Mesure sans valeur, non utilisée.
- Main de Davis : non vérifiable ici. La section est aussi confondue avec le cahier et le moment d'écriture (biologique = un seul cahier) : parler d'« écart entre ces deux ensembles de bifolios », pas d'un effet du sujet.
- Permutation des bifolios entre les deux cases (400) : V1 0,098 contre un 95e de hasard de 0,039 (max 0,086), p = 0,0025 ; V2 0,126 contre 0,037 (max 0,131), p = 0,0075. Suppose des bifolios échangeables ; ne corrige pas une dérive dans le temps.
## 2. Faux livres aux effectifs exacts par bifolio (04_faux_livres.py)
Tailles : herbier A 24 bifolios (145 à 468 mots), pharmacie 908 + 823 + 571, herbier B 391 à 575, biologique 989 à 1546.
Part des livres dont l'écart ponctuel atteint la borne basse du Voynich (V1 0,062 ; V2 0,101) :
| code | V1 95e / max | V1 part | V2 95e / max | V2 part |
|---|---|---|---|---|
| table et procédé fixes (654 et 693 livres) | 0,031 / 0,045 | 0 % | 0,031 / 0,046 | 0 % |
| habitude par bifolio, concentration 10 | 0,037 / 0,055 | 0 % | 0,036 / 0,051 | 0 % |
| concentration 5 | 0,056 / 0,077 | 3,6 % | 0,059 / 0,092 | 0 % |
| concentration 3 | 0,065 / 0,120 | 5,7 % | 0,064 / 0,118 | 0,8 % |
| table favorite par bifolio, p = 0,3 | 0,032 / 0,044 | 0 % | 0,035 / 0,054 | 0 % |
| table favorite par bifolio, p = 0,5 | 0,057 / 0,112 | 4,5 % | 0,059 / 0,103 | 0,4 % |
Dans les lignes « habitude », il n'y a AUCUNE vraie différence de section. Des habitudes fortes et tirées bifolio par bifolio imitent donc parfois V1, à cause des 3 bifolios de pharmacie, presque jamais V2. H10 : pour situer, environ un tiers des tirages de table changent entre deux textes (médiane 0,34).
### Bootstrap à 3 bifolios : la borne basse est-elle trop haute ?
- Bootstrap du programme 08 (boot, 20 partages) sur K0, 100 réplicats au lieu de 2000, parmi les 12 pires paires : 12 livres V1, 6 livres V2 (calcul interrompu avant la fin, trop lent). Borne basse max 0,035 et 0,038 ; borne haute max 0,052 et 0,051. Même la borne haute reste sous 0,062.
- Bifolios hétérogènes sans différence de section (06_bornes_heterogenes.py, version ALLÉGÉE : même tirage, 4 partages, 100 réplicats) : borne basse au-dessus de l'écart de référence K0 dans 4 livres V1 sur 80 et 0 livre V2 sur 40 ; attendu environ 2,5 %. Borne basse atteignant 0,062 ou 0,101 : 0 sur 120. Max V1 0,048. Pas de signe net d'une borne trop haute, mais 80 livres ne donnent qu'un contrôle grossier.
## Verdict
TIENT pour le code publié (tirage au hasard des tables), À AFFAIBLIR sur trois points : l'originalité (Masciopinto), le mot « sections » (cahier et moment confondus), la variante X (attribution à l'auteur non vérifiée).
Formulation défendable : « Le code Naibbe publié, avec sa table et son tirage au hasard, ne produit pas l'écart de signes mesuré entre herbier et pharmacie (main 1) ni entre herbier et biologique (main 2), même quand la langue du texte clair change. Il faut que quelque chose varie entre ces groupes de bifolios : l'usage des tables, la clé, ou un autre facteur non testé. »
## Non vérifié
Texte de l'article de Cryptologia (403) ; sa section 4.2 connue seulement par le README d'un tiers ; l'échange alpha/beta3 ; les mains de Davis ; les erreurs communes à ZL et IT ; voynich.ninja au-delà des fils 4848 et 5081 (pages d'archive lues par extraction de mots-clés, pas intégralement).
