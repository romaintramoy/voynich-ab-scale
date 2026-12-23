# Protocole 3, test principal K0 (23/12/2026, 18 h 15). Variantes en cours.
Issue prévue d'avance : « TROP UNIFORME ». Le Naibbe publié, à table et procédé fixes, ne produit pas l'écart observé entre sections d'une même main.
| | Drel | D (bits/signe) |
|---|---|---|
| Voynich V1 herbier A / pharmacie, main 1 | 0,093 [borne basse 0,062] | 0,212 [0,144] |
| Voynich V2 herbier B / biologique, main 2 | 0,133 [0,101] | 0,274 [0,216] |
| K0, même langue, 318 paires : médiane / 95e / max | 0,005 / 0,011 / 0,016 | 0,010 / 0,023 / 0,034 |
| K0, langues différentes, 375 paires | 0,015 / 0,034 / 0,052 | 0,032 / 0,072 / 0,108 |
Aucune des 693 paires n'atteint la borne basse de V1 ni de V2. V7 (descriptif) : 1 % des paires de langues différentes.
Contrôle : 34 764 mots sur 34 764 de l'exemple de l'auteur productibles.
## Objections à lever
1. V1 vient-il de quelques mots très répétés (listes, étiquettes) ou de la transcription, moins sûre en pharmacie (3,12 % de désaccord) ? Regarder types, IT, sans débuts de ligne.
2. Le Naibbe tire ses tables au hasard ; un copiste peut avoir des habitudes : variantes H, S, HS.
3. Un seul code publié et deux imitations : ne se généralise pas à tous les codes (nomenclateurs, codes de mots, clés changeantes).
4. « Même main » vient de l'attribution de Davis, non vérifiée ici.
5. Zhang et Sheng ont publié l'idée pour A/B : à citer comme antériorité directe.

# Variantes (descriptif, prévu ; terminé à 19 h 24)
Part pondérée des paires de MÊME langue atteignant la borne basse de V1 / V2 (seuil prévu pour « peut produire » : 5 %)
| variante | médiane Drel | V1 | V2 |
|---|---|---|---|
| K0 table et procédé fixes | 0,005 | 0 % | 0 % |
| X échange alpha/beta3 | 0,034 | 0 % | 0 % |
| H50 préférences entre tables, léger | 0,018 | 0 % | 0 % |
| H10 préférences, net | 0,083 | 66 % | 35 % |
| H3 préférences, fort | 0,225 | 94 % | 86 % |
| S part de lettres seules 0,2 à 0,8 | 0,024 | 17 % | 3 % |
| HS | 0,235 | 95 % | 90 % |
| P2 / P4 lettres de clé permutées | 0,015 / 0,029 | 2 % / 13 % | 0 % / 1 % |
| P8 | 0,051 | 29 % | 8 % |
| P23 clé entièrement permutée | 0,149 | 100 % | 88 % |
Selon la règle, peuvent produire V1 ET V2 : H10, H3, HS, P8, P23. S et P4 : V1 seulement.
Les mêmes variantes en bits (D) donnent la même liste.
## Voynich, variantes (programme 08) : 7 sur 7 donnent la même issue pour V3 ; V1 de 0,073 à 0,099.

# Robustesse ajoutée APRÈS le résultat (cle_fixe/robustesse.py)
K0 sans mots répétés (types) : max 0,039 contre borne basse de V1 0,049 : 0 paire sur 693. Bigramme : max 0,023 contre 0,049 : 0 sur 693.
Pour V3 (A/B), part NON pondérée des 693 paires atteignant 0,181 : K0, H50, S, X, P2, P4 : 0 % ; P8 0,3 % ; H10 5 % ; P23 20 % ; H3 56 % ; HS 63 %. X (échange alpha/beta3) : ne pas en faire une critique de l'auteur avant d'avoir vérifié ce qu'il dit exactement (contre-examen, point 1).

# Après contre-examen (contre_examen/RAPPORT.md, provisoire)
Reproduction fidèle ; comparaison juste (0 livre sur 654 et 693 aux effectifs exacts) ; transcription, étiquettes et position n'expliquent pas V1 et V2. NOUVEAUTÉ À RÉDUIRE : voir etapes/AUDIT_INTERET.md. Limites : V1 repose sur 3 bifolios, des habitudes fortes PAR BIFOLIO l'imitent dans 4 à 6 % des livres (V2 : moins de 1 %) ; section confondue avec cahier et moment d'écriture ; échange alpha/beta3 non attribuable à l'auteur (source non lue).

# Recette de Greshko, E13 (24/12/2026, après coup, une seule exécution)
R = alpha<->beta3, sans gamma2, N isolé = daiin, sur le second texte. Même langue : médiane 0,059, 95e 0,068, max 0,078. Langues différentes : 0,068 / 0,090 / 0,112. Borne basse de V1 atteinte par 25 % et 74 % ; V2 : 0 % et 0,5 % ; V3 (A/B, 0,182) : 0 paire sur 693. Greshko dit lui-même que la recette n'approche que certaines différences.

# Protocole 4 : un réglage des mêmes tables donne-t-il A, un autre B ? (24/12/2026, une seule exécution)
Contrôle : 12/12 faux livres Naibbe acceptés (max 0,032), 12/12 livres aux signes permutés refusés (min 0,361).
| distance au Voynich, bifolios non vus | A (seuil 0,093) | B (seuil 0,133) |
|---|---|---|
| L, fréquences de lettres libres | 0,204 (0,188 à 0,248) : non | 0,112 (0,083 à 0,144) : oui |
| T, vrais textes | 0,292 (0,268 à 0,312) : non | 0,136 (0,104 à 0,162) : non, de peu |
| évaluation favorable, L / T | 0,211 / 0,287 | 0,096 / 0,115 |
| réglage publié K0 (médiane) | 0,290 | 0,141 |
| recette R de Greshko (médiane) | 0,322 | 0,190 |
Selon la règle : NON, et ferme pour cette mesure, car A échoue aussi dans l'évaluation favorable. Même le meilleur des 10 partages (0,188) dépasse la borne haute de V1 (0,144).
Portée : seuls les poids des tables, la part de lettres seules et le texte varient. Le contenu des tables, la recette et l'ordre des cartes ne sont pas ajustés. Tables construites sur B : B est favorisé. B n'a que 5 bifolios. La recherche locale peut manquer un meilleur réglage, mais elle retrouve les 12 faux.
Après coup (E16) : mots impossibles avec ces tables, 28 % dans A et 23 % dans B ; dans A surtout s, o, dol, r, dor, d, chodaiin, choty. Entre moitiés d'un même groupe : environ 0.
