# Règle ajoutée : condition 2 du test principal (23/12/2026)
REGLE.md reste inchangée (empreinte dans REGLE.sha256). Cette règle s'y ajoute, pour etapes/AMENDEMENT_4_PROJET.md, version 2, points B et C.
Honnêteté : écrite APRÈS avoir vu des résultats partiels de la base (médianes et maxima des tris sur environ 90 mesures), AVANT tout calcul sur les recodages et sans aucune distance Voynich connue de moi.
## Ce qui était déjà conforme
24 et 5 unités ; un manuscrit = une moyenne = une voix ; Drel trigramme 500 + 250, 20 partages.
## Ce qui change
1. VOIX = manuscrit physique. À Herne, un même codex donnait plusieurs textes (copiste x œuvre, et codex réel) : ils comptent ensemble pour une voix. La voix d'un texte copiste x œuvre est le codex qui en porte le plus de mots.
2. SEUIL calculé sur homogènes et recueils RÉELS ensemble. Les recueils assemblés n'existent pas comme manuscrits : rapportés à part, jamais dans le seuil.
3. RECODAGES : base, abrege_bavard, naibbe_long, avec la classe Codeur de codage/codages.py (rangs CATMuS pour CATMuS, rangs Herne pour Herne). Le texte entier est recodé d'abord, puis coupé en 29 unités de 355 mots recodés ; le tri se fait sur les signes recodés. Dans un recueil, chaque passage d'une même œuvre est recodé séparément.
4. Mise en page imposée (cahiers de 4 bifolios) seulement.
## Quel tri sert de seuil
Les deux sont donnés. Proposition : le tri LE PLUS DÉFAVORABLE, parce que Currier s'appuyait sur au moins cinq critères de signes à la fois (finales, groupes, initiales) et non sur un seul ; et parce que c'est le choix le plus sévère. À trancher par le coordinateur avant de figer.
## Incertitude
IC95 du 95e centile par bootstrap des voix (2000 tirages). Peu de voix : ce centile est proche du maximum, donc instable. Le même rééchantillonnage que la condition 1 (différence V3 - centile) est recommandé.
