"""Effectifs seulement (page, bifolio, case, nombre de mots gardés) : sert à fabriquer les faux livres.
Lit ZL3b avec verification_independante/lecteur.py. N'écrit aucun mot, ne calcule aucune distance."""
import sys, re, csv, pathlib
R = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(R / 'verification_independante'))
import lecteur
with open(R / 'double/structure.csv', 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f)
    w.writerow(['page', 'bifolio', 'section', 'langue', 'main', 'mots'])
    for pid, p in lecteur.read().items():
        n = sum(bool(re.fullmatch('[a-z]+', x)) for x in p['words'])     # E2 : apostrophes exclues
        if n:
            m = p['meta']
            w.writerow([pid, m.get('Q', '?') + m.get('B', '?'), *lecteur.key(m), n])
