# Amendement 1 : échelle de l'atelier de Herne (figé le 23/12/2026, avant toute calibration et toute distance Voynich)
## Motif
Découverte d'un corpus où le copiste est connu page par page : Haverals et Kestemont, Zenodo 10005366 (CC BY 4.0), chartreuse de Herne, moyen néerlandais, XIVe s., attributions de Kwakkel. CATMuS n'indique pas le copiste.
Seuls les effectifs (copiste x œuvre x mots) ont été vus.
## Données
Pages : paragraphes, moyen néerlandais, un seul copiste nommé. Unité = copiste x œuvre, >= 1500 mots. Œuvre = contenu regroupé : parties du Spiegel historiael (sph*) ensemble ;
livres du Nouveau Testament du codex 2849-51 (Paul, Actes, Apocalypse, prologues, péricopes) ensemble ; Évangiles ensemble ; pages mixtes exclues. « γ? » et copistes inconnus exclus. Codex hors Herne gardés (même corpus, mêmes conventions).
Blocs = pages (regroupées jusqu'à 125 mots).
## Échelle (même mesure Drel, 500+250 mots, 4 partages)
S : même copiste, deux œuvres. Chaque copiste pèse autant.
T : deux copistes, deux œuvres différentes. Chaque couple de copistes pèse autant.
W : deux copistes, même œuvre. Descriptif (peu de cas).
N : même copiste, même œuvre, première moitié / seconde moitié.
Porte G5 : AUC(S contre T) >= 0,90. Si elle échoue, l'ampleur ne distingue pas « même copiste » de « autre copiste » : c'est un résultat, et S et T sont alors réunis.
IC des centiles par bootstrap des copistes.
## Lecture (co-principale avec H3)
H4 : V1 et V2 (même main, autre section) contre S ; V3 (autre main, même section) contre T.
« Dans l'échelle » si l'IC95 de Drel est sous le 95e centile de la classe ; « au-delà » si au-dessus ; sinon indécis. Robustesse : même règle que H3 (>= 6 variantes sur 7 côté Voynich, et transcription manuelle GT seule côté Herne si les effectifs le permettent).
Avec deux familles principales (H3, H4), les deux sont rapportées quel que soit le résultat, sans choisir la plus favorable.
## Protocole 2 : causes redéfinies
SUJ = paires S (le copiste est vraiment le même). COP = paires T (Herne). Cela supprime le défaut écrit dans le protocole 2 (« sujet seul n'existe pas ») et le risque de reconnaître le corpus au lieu de la cause.
NUL, ORT, CLE : tirés à parts égales de Herne et de CATMuS. LAN inchangé. CoReMA devient un test externe de COP (jamais utilisé pour apprendre).
Validation : exclure toute paire partageant une unité avec la paire testée ; rapporter aussi l'exclusion de tout le copiste. Mêmes portes G3 et G4.
## Limites connues d'avance
Le copiste α domine S. Transcriptions surtout automatiques (taux d'erreur sur les signes annoncé : 2,7 %). Une seule langue, écrite avec un alphabet et non un système inconnu.
