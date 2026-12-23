# Protocole 2 : la CAUSE d'un écart est-elle identifiable ? (figé le 23/12/2026 avant toute calibration et toute distance Voynich)
Complète PROTOCOLE_GELE.md, ne le modifie pas.
## Question
Un écart dû à un copiste, un sujet, une langue, une orthographe ou une clé laisse-t-il une signature reconnaissable, et laquelle porte l'écart A/B ?
## Causes connues (paires d'apprentissage)
NUL : même manuscrit, premier tiers / dernier tiers.
COP : deux manuscrits CoReMA (allemand, recettes). Même langue et même sujet, autre copiste, autre texte, dialecte parfois différent.
SUJ : deux manuscrits CATMuS de même langue et même projet, genres différents. Le copiste change aussi : « sujet seul » n'existe pas dans ces données.
LAN : deux manuscrits CATMuS de langues différentes, même projet.
ORT : même manuscrit, tiers extrêmes, l'un réécrit par 3 à 8 règles de fin ou de début de mot (synthétique).
CLE : même manuscrit, tiers extrêmes, l'un réécrit en permutant 4 à 10 des 20 signes fréquents (synthétique, changement partiel de clé).
## Signature : 12 mesures, 500 + 250 mots par côté, moyenne de 4 partages
Drel ordres 0, 1, 2 ; Drel sur types ; Drel sans dernier signe ; Drel sans premier signe ; recouvrement de vocabulaire croisé/propre (log), idem sans dernier et sans premier signe ;
écart relatif d'entropie propre ; écart relatif de longueur moyenne ; distance entre profils de fréquences TRIÉS (insensible à une clé).
Classifieur : analyse discriminante linéaire régularisée, classes à poids égaux. Au plus 120 paires tirées au hasard par classe.
## Portes
G3 : validation en excluant tout manuscrit de la paire testée : exactitude équilibrée >= 0,80 et rappel >= 0,70 pour CHAQUE cause retenue.
Si G3 échoue à 6 causes : fusion unique autorisée COP+SUJ (« autre copiste ou autre sujet, même langue »). Si elle échoue encore : la cause n'est pas identifiable, et c'est le résultat.
G4 (transfert) : NUL, ORT, CLE appliqués à l'intérieur de l'herbier 1A sont reconnus à >= 0,80 chacun. COP, SUJ, LAN ne sont pas vérifiables sur le Voynich : limite à écrire.
Hors domaine : si la distance de Mahalanobis d'un contraste à la classe la plus proche dépasse le 99e centile de cette classe, verdict « non attribuable », quelle que soit la probabilité.
## Lecture
Appliqué à V3 (principal), V1, V2. Cause attribuée si même classe dans >= 95 % des 1000 bootstraps de bifolios. Sinon « indécis ».
Attribution = ressemblance de signature, pas preuve de cause.
