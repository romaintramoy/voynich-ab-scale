#!/bin/bash
# Refait les résultats de l'article (article/voynich_libre.tex). Lancer depuis Git Bash. Plusieurs heures.
# L'enchaînement complet n'a PAS été rejoué d'un seul tenant : chaque étape a été lancée séparément le 23/12/2026.
# codage/mesurer.py et selection/ reprennent les fichiers déjà présents : pour tout recalculer, travailler sur une copie et y effacer codage/mes_*.csv et selection/mesures*.csv.
set -e; cd "$(dirname "$0")"; export PYTHONUTF8=1; P=.venv/Scripts/python.exe
echo "== 0. Empreintes des règles, programmes et sources"
sha256sum -c etapes/PROTOCOLE.sha256; sha256sum -c etapes/PROGRAMMES_GELES.sha256; sha256sum -c cle_fixe/SOURCES.sha256; (cd donnees/brut && sha256sum -c ../SHA256SUMS)
[ "$1" = "--verifier" ] && { $P article/figure_principale.py; exit; }
echo "== 1. Corpus"
[ -f donnees/brut/catmus_texte.parquet ] || $P scripts/00_fetch_catmus.py donnees/brut/catmus_texte.parquet
$P scripts/01_corpus.py; $P scripts/04_descriptif.py
echo "== 2. Échelles (aucune donnée du Voynich)"
$P scripts/02_calibration.py; $P scripts/06_herne.py
$P codage/mesurer.py; $P codage/seuils.py
echo "== 3. Effet du tri"
$P selection/01_tri.py; $P selection/03_recodages.py; $P selection/03_recodages.py bilan
echo "== 4. Mesure du Voynich par deux programmes (exige etapes/PORTES_OK)"
$P scripts/08_mesure_finale.py
$P double/mesure_finale.py --config double/config_projet.json
echo "== 5. Code Naibbe, puis contrôles ajoutés après le résultat"
$P cle_fixe/naibbe.py; $P cle_fixe/analyse.py; $P cle_fixe/robustesse.py
$P cle_fixe/recette.py; $P cle_fixe/reglages.py --controle; $P cle_fixe/reglages.py --voynich; $P cle_fixe/manques.py
$P contre_examen/04_faux_livres.py; $P contre_examen/05_verif_V1V2.py
echo "== 6. Figure"
$P article/figure_principale.py
