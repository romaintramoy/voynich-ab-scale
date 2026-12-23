# Règle du contrôle de sélection (écrite le 23/12/2026 avant tout calcul de Drel ; aucune donnée Voynich)
Vu avant d'écrire : seulement les effectifs de mots par manuscrit (00_effectifs.py), et les résultats déjà connus de l'échelle de Herne.
## Question
Currier a trié les pages sur une statistique de signes. Quel Drel obtient-on entre deux groupes créés par un tel tri dans un texte où il n'y a aucune vraie différence de « langue » ?
## Unités
Un texte = 29 unités de 355 mots (moyenne de 24 x 330 et 5 x 470), donc 10 295 mots. Taille unique, pour que la taille ne décide pas du tri.
Mise en page principale : cahiers de 4 bifolios imités. Un bifolio = feuillets i et 9-i du cahier (177 + 178 mots), donc deux passages non contigus, comme dans le Voynich ; dernier cahier : un seul bifolio.
Variante : unités contiguës (plus défavorable, le sujet y varie davantage).
Chaque texte long est coupé en fenêtres de 29 unités, au plus 4 ; un manuscrit = moyenne de ses fenêtres, et pèse 1.
## Corpus
- HOMOGÈNES. CATMuS : tout manuscrit monolingue d'au moins 10 295 mots, sans les manuscrits de Herne présents dans les deux corpus (KBR 2485, 2849-51, 3093-95, 1805-1808, Mazarine 920, ÖNB 13.708, Gand 941), ni les imprimés signalés par « Inc. », « Rés. », « Velins ». Herne : un copiste x une œuvre d'au moins 10 295 mots.
  « Homogène » veut dire étiqueté comme un seul manuscrit : CATMuS ne donne ni les mains ni les œuvres. Seul Herne est homogène de façon vérifiée. Les deux sont donc rapportés séparément.
- RECUEILS. Herne, un seul copiste, plusieurs œuvres. (a) Codex réels quand une fenêtre couvre au moins 2 œuvres de 2 unités chacune. (b) Recueils assemblés : pour chaque copiste ayant au moins 2 œuvres, œuvres mises bout à bout, 29 unités ; 24 dans une ou plusieurs œuvres et le reste dans d'autres, tirage fixé, au plus 12 recueils par copiste.
  Il y a peu de copistes, et α domine : l'intervalle est calculé par copiste, et le nombre de copistes est écrit.
## Tris (toujours 5 unités contre 24)
1. TRI SIMPLE, à la Currier. Candidats : fréquence d'un signe en fin de mot, d'un signe en début de mot, d'un signe n'importe où ; gardés s'ils touchent 1 à 60 % des mots (ou des signes). Pour chacun, on prend les 5 unités les plus hautes ou les 5 plus basses. On retient le candidat dont l'écart réduit (deux proportions) est le plus grand.
2. TRI LE PLUS DÉFAVORABLE. Recherche directe du partage 5/24 qui maximise le rapport de vraisemblance G² des trigrammes de signes intra-mot, le même modèle que Drel : 6 départs (dont le tri simple), échanges d'unités jusqu'à arrêt. C'est un maximum local, pas un maximum prouvé.
3. TÉMOIN : 10 partages 5/24 au hasard.
## Mesure
Drel de scripts/mesure.py, 500 + 250 mots, signes de « latin », 20 partages pour chaque tri (comme pour le Voynich), 4 par partage témoin.
## Sorties
- Gonflement = Drel(tri) - moyenne de Drel(témoin), par manuscrit ; moyenne et IC95 par bootstrap des manuscrits (des copistes pour les recueils).
- 95e centile de Drel(tri), IC95 par le même bootstrap. Avec moins de 20 manuscrits, ce centile est presque le maximum : à dire.
- Comparaison avec l'échelle de Herne (S médian 0,093 ; T médian 0,146).
- Part des 5 unités choisies qui viennent d'une seule œuvre, dans les recueils.
## Lecture, fixée d'avance
- Si le 95e centile du tri simple reste sous 0,066 (5e centile de S) : le tri seul ne fabrique pas un écart de la taille d'un changement d'œuvre.
- S'il dépasse 0,093 (médiane de S) : un écart A/B de taille S ne prouve rien.
- Entre les deux : à corriger par le gonflement, et à dire.
Aucun chiffre du Voynich n'est lu ni comparé ici.
## Limites connues d'avance
Alphabets médiévaux et non EVA ; entropie plus haute que celle du Voynich (le recodage n'est pas testé ici). Currier avait aussi l'écriture comme indice : le tri purement statistique est plus sévère que le sien. Autres nombres d'unités non testés.
