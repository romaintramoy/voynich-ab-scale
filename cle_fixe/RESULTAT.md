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
