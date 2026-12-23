"""Faux Voynich : mêmes bifolios, pages et effectifs que le vrai (structure.csv), textes de Herne ou de CATMuS, vérité connue.
  faux.py tests            verrou, accord avec distance.py, lecteur, chaîne complète sur un faux fichier IVTFF
  faux.py livres N         N faux livres par situation (reprend où il en était ; un seul processus)
  faux.py regle N          règle principale seule (V3) : N paires de même langue, N/2 paires de langues différentes
  faux.py verite           écart attendu de chaque combinaison (200 livres tirés, sans test)
  faux.py bilan            taux d'erreur"""
import sys, os
for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ[v] = '1'
import collections, csv, json, pathlib, re, time, unicodedata
import numpy as np, pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import mesure_finale as mf
R, ICI = mf.R, mf.ICI
SORT = ICI / 'sorties'; SORT.mkdir(exist_ok=True)
ESSAI = {**mf.CONFIG, 'partages': 10, 'bootstrap': 150, 'permutations': 39}      # allégé (vraie mesure : 20, 2000, 5000)
QUATRE = ('H1A', 'P1A', 'H2B', 'B2B')

def mots(t):
    """E3, E4 : NFD, minuscules ; ponctuation = séparateur, apostrophes et tirets effacés ; lettres, diacritiques, zone privée, ⁊."""
    o = []
    for c in unicodedata.normalize('NFD', t.lower()):
        k = unicodedata.category(c)                          # « & » retiré, comme dans l'échelle (version 2, point F)
        if k[0] in 'LM' or k == 'Co' or c == '⁊' or c.isspace(): o.append(c)
        elif k[0] in 'PS' and c not in "'’ʼ-": o.append(' ')
    return [tuple(w) for w in ''.join(o).split()]

def oeuvre(c):
    if re.match(r'sph\d', c): return 'Spiegel'
    if re.match(r'brief\d?Paulus|handelingen|openb|proloogHieronym|perikopen$', c): return 'NT'
    if re.match(r'evang(Luc|Math|Marc)?$', c): return 'Evangiles'
    if c.startswith('dialogenGreg'): return 'Gregoire'
    return None if '-' in c or '+' in c or c in ('none', 'TOC', 'inhoudsopgave') else c

def herne():
    d = pd.read_pickle(R / 'donnees/herne_brut.pkl')
    d = d[(d.region_type == 'paragraph') & (d.language == 'middledutch')].dropna(subset=['text', 'content', 'scribe'])
    d = d[~d.scribe.isin(['none', 'unknown']) & ~d.scribe.str.contains('[-?]')]
    U = collections.defaultdict(list)
    for r in d.sort_values(['codex_sig', 'transkribuspage', 'reading_order']).itertuples():
        o = oeuvre(r.content)
        if o: U['X65' if (r.scribe, o) == ('α', 'horlogium') else r.scribe, o] += mots(re.sub(r'[-¬]\s*\n\s*', '', str(r.text)))
    return dict(U)

def catmus():
    d = pd.read_parquet(R / 'donnees/brut/catmus_texte.parquet', columns=['text', 'language', 'shelfmark', 'project', 'fichier']); M = {}
    for s, g in d.groupby('shelfmark', sort=True):
        if g.language.nunique() == 1:
            w = [x for t in g.sort_values('fichier', kind='stable').text for x in mots(t)]
            if len(w) >= 2400: M[s] = (g.language.iloc[0], w)
    return M

def structure():
    inv = {v: k for k, v in mf.CASES.items()}; S = collections.defaultdict(collections.OrderedDict)
    for r in csv.DictReader(open(ICI / 'structure.csv', encoding='utf8')):
        c = inv.get((r['section'], r['langue'], r['main']))
        if c: S[c].setdefault(r['bifolio'], []).append((r['page'], int(r['mots'])))
    return S
STR = structure()
TAILLE = {c: sum(n for P in STR[c].values() for _, n in P) for c in STR}

def morceaux(texte, tailles, rng, contigu):
    """Morceaux de texte suivi, sans recouvrement. Au hasard dans le texte (échangeables) ou, si contigu, à la suite."""
    n = len(tailles); libre = len(texte) - sum(tailles)
    if libre < 0: raise ValueError('texte trop court')
    ordre = np.arange(n) if contigu else rng.permutation(n)
    if contigu: trous = np.r_[rng.integers(0, libre + 1), np.zeros(n, int)]
    else: trous = np.diff(np.r_[0, np.sort(rng.integers(0, libre + 1, n)), libre])
    out, i = [None] * n, 0
    for t, j in zip(trous, ordre): i += t; out[j] = texte[i:i + tailles[j]]; i += tailles[j]
    return out

def livre(affect, rng, contigu=False, cases=QUATRE):
    """affect : case -> clé de source. Les cases de même source se partagent le même texte."""
    L = {c: collections.OrderedDict() for c in cases}; G = collections.defaultdict(list)
    for c in cases: G[affect[c]].append(c)
    for src, cs in G.items():
        if contigu: cs = [cs[i] for i in rng.permutation(len(cs))]
        bif = [(c, b) for c in cs for b in STR[c]]
        for (c, b), t in zip(bif, morceaux(TEXTES[src], [sum(n for _, n in STR[c][b]) for c, b in bif], rng, contigu)):
            i = 0; L[c][b] = collections.OrderedDict()
            for p, n in STR[c][b]: L[c][b][p] = [t[i:i + n]]; i += n
    return L

TEXTES = {}
def charger():
    for (s, o), w in herne().items(): TEXTES['H', s, o] = w
    lang = {}
    for s, (l, w) in catmus().items(): TEXTES['C', s] = w; lang[s] = l
    return lang

def situations(lang):
    """Combinaisons fixées par une graine, avant tout calcul."""
    rng = np.random.default_rng(7); n = lambda k: len(TEXTES[k]); T = TAILLE; S = {}
    tout = sum(T[c] for c in QUATRE); m = lambda a, p, h, b: dict(H1A=a, P1A=p, H2B=h, B2B=b)
    H = [k for k in TEXTES if k[0] == 'H']
    S['nul'] = [m(k, k, k, k) for k in H if n(k) >= tout]
    S['derive'] = S['nul']
    P = [('α', 'G', 'Evangiles'), ('X65', 'γ', 'horlogium')]
    S['copiste'] = [m(x, x, y, y) for a, b, o in P for x, y in ((('H', a, o), ('H', b, o)), (('H', b, o), ('H', a, o)))]
    al = [k for k in H if k[1] == 'α']; S['oeuvre'] = []
    while len(S['oeuvre']) < 10:
        a, p, b = (al[i] for i in rng.choice(len(al), 3, replace=False)); x = m(a, p, a, b)
        if n(a) >= T['H1A'] + T['H2B'] and n(p) >= T['P1A'] and n(b) >= T['B2B'] and x not in S['oeuvre']: S['oeuvre'].append(x)
    S['selection'] = [m(k, k, k, k) for k in H if n(k) >= 29 * 575 + T['P1A'] + T['B2B']]
    C = [s for s in lang if len(TEXTES['C', s]) >= T['H1A'] + T['P1A']]; S['langue'] = []; S['manuscrit'] = []
    while len(S['langue']) < 10:
        a, b = (C[i] for i in rng.choice(len(C), 2, replace=False))
        if lang[a] != lang[b]: S['langue'].append(m(('C', a), ('C', a), ('C', b), ('C', b)))
    p = pd.read_csv(R / 'controle_temoins/paires_meme_oeuvre.csv'); fortes = {frozenset(z) for z in zip(p[p.niveau.isin(['forte', 'meme_manuscrit_deux_transcriptions'])].ms_a, p[p.niveau.isin(['forte', 'meme_manuscrit_deux_transcriptions'])].ms_b)}
    while len(S['manuscrit']) < 20:                          # même langue, deux manuscrits : le cas où une fausse alerte est possible
        a, b = (C[i] for i in rng.choice(len(C), 2, replace=False)); x = m(('C', a), ('C', a), ('C', b), ('C', b))
        if lang[a] == lang[b] and frozenset((a, b)) not in fortes and x not in S['manuscrit']: S['manuscrit'].append(x)
    return S

def simuler(N):
    S = situations(charger()); f = SORT / 'faux_livres_A4.jsonl'; cfg = config_essai()
    fait = {(r['sit'], r['i']) for r in map(json.loads, f.open(encoding='utf8'))} if f.exists() else set()
    for i in range(N):
        for k, sit in enumerate(S):
            if (sit, i) in fait: continue
            t = time.time(); c = i % len(S[sit]); rng = np.random.default_rng([99, k, i])
            l = tri(S[sit][c]['H1A'], rng) if sit == 'selection' else livre(S[sit][c], rng, contigu=sit == 'derive')
            res = mf.mesurer(l, cfg, descriptifs=False, graine=1000 * k + i); r = mf.lire_resultat(res, cfg, 'Drel'); r.pop('descriptif'); r['boot_V3'] = [round(float(x), 4) for x in res['boot']['V3']['Drel']]
            r = dict(sit=sit, i=i, combi=c, lecture=r, refaits=res['refaits'], infaisables={v: x['infaisables'] for v, x in res['perm'].items()}, s=round(time.time() - t, 1))
            with f.open('a', encoding='utf8') as o: o.write(json.dumps(r, ensure_ascii=False) + '\n')
        if i % 5 == 4: print(i + 1, 'livres par situation', time.strftime('%H:%M:%S'), flush=True)

def regle(N):
    """Chaque paire donne un faux livre (V3 seul) et son écart attendu, moyenne de 60 livres indépendants tirés des mêmes textes."""
    lang = charger(); cfg = {**config_essai(), 'bootstrap': 200}; rng = np.random.default_rng(31); f = SORT / 'regle.jsonl'
    p = pd.read_csv(R / 'controle_temoins/paires_meme_oeuvre.csv'); p = p[p.niveau.isin(['forte', 'meme_manuscrit_deux_transcriptions'])]; fortes = {frozenset(z) for z in zip(p.ms_a, p.ms_b)}
    A = [s for s in lang if len(TEXTES['C', s]) >= TAILLE['H1A']]; G = collections.defaultdict(list)
    for a in A:
        for b in lang:
            if a != b and len(TEXTES['C', b]) >= TAILLE['H2B'] and frozenset((a, b)) not in fortes: G[tuple(sorted((lang[a], lang[b])))].append((a, b))
    meme, autre = [g for g in G if g[0] == g[1]], [g for g in G if g[0] != g[1]]; T, vus = [], set()
    for sit, gs, n in (('meme_langue', meme, N), ('langues', autre, N // 2)):     # langue ou couple de langues tiré d'abord : même pondération que l'échelle
        k = 0
        while k < n:
            g = gs[rng.integers(len(gs))]; x = G[g][rng.integers(len(G[g]))]
            if x in vus and rng.random() < .9: continue
            vus.add(x); T.append((sit, k, *x)); k += 1
    fait = {(r['sit'], r['i']) for r in map(json.loads, f.open(encoding='utf8'))} if f.exists() else set()
    for sit, i, a, b in sorted(T, key=lambda t: t[1]):
        if (sit, i) in fait: continue
        t = time.time(); r = np.random.default_rng([77, sit == 'langues', i]); aff = {'H1A': ('C', a), 'H2B': ('C', b)}; faire = lambda: livre(aff, r, cases=('H1A', 'H2B'))
        def moteur(l): B = {c: mf.blocs(l, c) for c in l}; return B, *mf.cases_moteur(B, ('H1A', 'H2B'), cfg, 2, False)
        B, m, un = moteur(faire()); e = mf.ecart(m, un['H1A'], un['H2B'], r, cfg)['Drel']
        bt, ref = mf.bootstrap(B, {'V3': ('H1A', 'H2B')}, r, cfg, cfg['bootstrap'], 2, False); V = []
        for _ in range(60): _, m, un = moteur(faire()); V.append(mf.ecart(m, un['H1A'], un['H2B'], r, {**cfg, 'partages': 4})['Drel'])
        o = dict(sit=sit, i=i, a=a, b=b, langues=[lang[a], lang[b]], point=e, vrai=float(np.mean(V)), boot=[round(float(x), 4) for x in bt['V3']['Drel']], refaits=ref, s=round(time.time() - t, 1))
        with f.open('a', encoding='utf8') as h: h.write(json.dumps(o, ensure_ascii=False) + '\n')

def bilan_regle():
    """Règle version 2, points A à R, appliquée après coup aux distances enregistrées (aucun recalcul)."""
    cfg = json.loads((ICI / 'config_projet.json').read_text(encoding='utf8')); q = cfg['recodages']['base']['seuils']['principal']; c1 = q['C1_95']; k2 = cfg['selection']['seuils']['base']['principal']
    D = [json.loads(l) for l in open(SORT / 'regle.jsonl', encoding='utf8')]; print('95e centile C1 (base)', c1, '| tri', k2['valeur'], '|', len(D), 'livres,', round(np.mean([d['s'] for d in D]), 1), 's/livre')
    for d in D:
        x = mf.decision(d['boot'], d['point'], cfg, 'principal'); b = x['par_echelle']['base']; d.update(issue=x['issue'], base=b['c1'] and b['c2'], c1=b['c1'], c2=b['c2'], ic=mf.ic(d['boot'])); d['v1'] = d['ic'][0] > c1[2]
    def taux(nom, X):
        if X:
            n = len(X); k = sum(d['issue'] == mf.DEPASSE for d in X); z = 1.96; p = k / n; c = (p + z * z / 2 / n) / (1 + z * z / n); e = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n) / (1 + z * z / n)
            print(f'  {nom:36} n={n:3} dépasse {k:3} = {100 * p:3.0f}% [{100 * (c - e):.0f} ; {100 * (c + e):.0f}] | tri {sum(d["issue"] == mf.TRI for d in X):2} | condition 1 {100 * np.mean([d["c1"] for d in X]):3.0f}% | condition 2 {100 * np.mean([d["c2"] for d in X]):3.0f}% | ancienne règle {100 * np.mean([d["v1"] for d in X]):3.0f}%')
    for sit in ('meme_langue', 'langues'):
        X = [d for d in D if d['sit'] == sit]; print(sit); taux('toutes', X); taux('vrai V3 <= seuil (fausse alerte)', [d for d in X if d['vrai'] <= c1[0]]); taux('vrai V3 > seuil (puissance)', [d for d in X if d['vrai'] > c1[0]])
    print('selon le vrai V3, toutes paires')
    for a, b in zip((-1, .1, .2, .25, .3, c1[0], .36, .4, .42, .45, .5, .6), (.1, .2, .25, .3, c1[0], .36, .4, .42, .45, .5, .6, 9)): taux(f'{a:.3f} à {b:.3f}', [d for d in D if a < d['vrai'] <= b])
    print('base seule et trois échelles donnent la même issue :', sum((d['issue'] == mf.DEPASSE) == d['base'] for d in D), '/', len(D))
    print('valeur mesurée la plus basse déclarée « dépasse » : %.3f ; la plus haute non déclarée : %.3f' % (min([d['point'] for d in D if d['issue'] == mf.DEPASSE]), max([d['point'] for d in D if d['issue'] != mf.DEPASSE])))
    print('IC95 de V3 contient le vrai : %.0f%% ; vrai sous l\'IC %.0f%% ; vrai au-dessus %.0f%%' % tuple(100 * np.mean([g(d) for d in D]) for g in (lambda d: d['ic'][0] <= d['vrai'] <= d['ic'][1], lambda d: d['vrai'] < d['ic'][0], lambda d: d['vrai'] > d['ic'][1])))
    print('écart relatif moyen au vrai : valeur mesurée %.3f, centre du bootstrap %.3f' % tuple(np.mean([g(d) / d['vrai'] - 1 for d in D if d['vrai'] > .1]) for g in (lambda d: d['point'], lambda d: np.mean(d['boot']))))

def config_essai():
    """Textes non recodés : la seule échelle qui leur corresponde est « base »."""
    c = json.loads((ICI / 'config_projet.json').read_text(encoding='utf8')); b = {**c['recodages']['base'], 'retenu': True}
    return {**ESSAI, 'recodages': {'base': b}, 'selection': c['selection']}

def tri(src, rng):
    """Un seul texte : 29 bifolios ; les 5 qui vont dans H2B sont choisis sur la fréquence du signe final qui les sépare le mieux (tri à la Currier)."""
    n1, n2 = len(STR['H1A']), len(STR['H2B']); M = morceaux(TEXTES[src], [575] * (n1 + n2) + [sum(n for _, n in P) for c in ('P1A', 'B2B') for P in STR[c].values()], rng, False)
    X, best = M[:n1 + n2], (-1, None)
    for g in {w[-1] for m in X for w in m}:
        f = np.array([sum(w[-1] == g for w in m) for m in X]) / 575
        if not .01 <= f.mean() <= .6: continue
        for o in (np.argsort(f), np.argsort(-f)):
            a, b = f[o[:n2]].mean(), f[o[n2:]].mean(); z = abs(a - b) / np.sqrt(f.mean() * (1 - f.mean()))
            if z > best[0]: best = (z, o)
    o = best[1]; suite = [X[i] for i in o[n2:]] + [X[i] for i in o[:n2]] + M[n1 + n2:]; L = {c: collections.OrderedDict() for c in QUATRE}
    for (c, b), t in zip([(c, b) for c in ('H1A', 'H2B', 'P1A', 'B2B') for b in STR[c]], suite):
        i = 0; L[c][b] = collections.OrderedDict()
        for p, n in STR[c][b]: L[c][b][p] = [t[i:i + n]]; i += n
    return L

def verite(N=200):
    S = situations(charger()); f = SORT / 'verite.json'; V = json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
    cfg = {**ESSAI, 'partages': 4}; P = {v: mf.CONTRASTES[v] for v in ('V1', 'V2', 'V3')}
    for sit in S:
        if sit in ('derive', 'selection'): continue
        for c, aff in enumerate(S[sit]):
            if f'{sit}/{c}' in V: continue
            rng = np.random.default_rng([5, c]); L = []
            for _ in range(N):
                l = livre(aff, rng); B = {x: mf.blocs(l, x) for x in l}; m, un = mf.cases_moteur(B, QUATRE, cfg, 2, False)
                L.append([mf.ecart(m, un[a], un[b], rng, cfg)['Drel'] for a, b in P.values()])
            V[f'{sit}/{c}'] = dict(moyenne=np.mean(L, 0).tolist(), et=np.std(L, 0).tolist(), sources=[' '.join(x[1:]) for x in aff.values()])
            f.write_text(json.dumps(V, ensure_ascii=False, indent=1), encoding='utf8')
        print(sit, time.strftime('%H:%M:%S'), flush=True)

def bilan():
    D = [json.loads(l) for l in open(SORT / 'faux_livres_A4.jsonl', encoding='utf8')]; V = json.loads((SORT / 'verite.json').read_text(encoding='utf8'))
    c1 = config_essai()['recodages']['base']['seuils']['principal']['C1_95']; print('seuil C1_95', c1)
    for sit in dict.fromkeys(d['sit'] for d in D):
        X = [d for d in D if d['sit'] == sit]; l = [d['lecture'] for d in X]; pc = lambda g: (lambda z: f'{100 * np.mean(z):.0f}%')(list(g)); su = f'{sit}/0' in V
        print(f'\n## {sit} : {len(X)} livres, {np.mean([d["s"] for d in X]):.1f} s/livre ; bootstraps refaits {np.mean([d["refaits"]["V1-V3"] for d in X]):.0f} ; permutations infaisables {[round(np.mean([d["infaisables"][v] for d in X])) for v in ("V1", "V2", "V3")]}')
        for j, v in enumerate(('V1', 'V2', 'V3')):
            t = f'  {v} médiane {np.median([o["ecart"][v] for o in l]):.3f} | p<=0,05 {pc(o["permutation_descriptive"][v] <= .05 for o in l)}'
            if su:
                m = [V[f'{sit}/{d["combi"]}']['moyenne'][j] for d in X]
                t += f' | vrai {min(m):.3f} à {max(m):.3f} | IC95 contient le vrai {pc(o["IC95"][v][0] <= x <= o["IC95"][v][1] for o, x in zip(l, m))} (IC trop haut {pc(o["IC95"][v][0] > x for o, x in zip(l, m))}, trop bas {pc(o["IC95"][v][1] < x for o, x in zip(l, m))}) | centre IC - vrai {np.mean([np.mean(o["IC95"][v]) - x for o, x in zip(l, m)]):+.3f}'
            print(t)
        print('  p<=0,05 pour V1 ou V2', pc(min(o['permutation_descriptive'][v] for v in ('V1', 'V2')) <= .05 for o in l), '| V3 > V1 et V2', pc(all(i[0] > 0 for i in o['V3_moins'].values()) for o in l))
        print('  issue sur la base', dict(collections.Counter(mf.decision(o['boot_V3'], o['ecart']['V3'], config_essai(), 'principal')['issue'] for o in l)), '| V3, 95e centile des livres %.3f' % np.percentile([o['ecart']['V3'] for o in l], 95))

def decisions():
    """Version 2 de la règle, cas faits à la main."""
    s = lambda x, r=True, t=True: {'retenu': r, 'metrique': 'Drel', 'seuils': {'principal': {'C1_95': [x, x - .05, x + .05], 'C1_95_tirages': list(np.linspace(x - .05, x + .05, 101)) if t else None}}}
    f = lambda v, rec, sel, regle='borne_basse', seul=None: mf.decision(np.linspace(v - .05, v + .05, 101), v, {**mf.CONFIG, 'recodages': rec, 'selection': {'regle': regle, 'seuils': {k: {'principal': {'valeur': v, 'tirages': list(np.linspace(v - .02, v + .02, 41))}} for k, v in sel.items()}}}, 'principal', seul)['issue']
    a, b = s(.3), s(.2); ok = {'x': .1, 'y': .1}
    for obtenu, attendu in ((f(.5, {'x': a, 'y': b}, ok), mf.DEPASSE), (f(.35, {'x': a, 'y': b}, ok), mf.NON), (f(.1, {'x': a, 'y': b}, ok), mf.NON), (f(.35, {'x': a, 'y': b}, ok, seul=['y']), mf.DEPASSE),
                            (f(.39, {'x': a}, ok), mf.DEPASSE),          # les IC se touchent (0,34 < 0,35) mais la différence est démontrée : c'est le changement de la version 2
                            (f(.5, {'x': a, 'y': b}, {'x': .1, 'y': .47}), mf.TRI), (f(.5, {'x': a}, {'x': .47}, 'point'), mf.DEPASSE), (f(.5, {'x': a}, {'x': .44}, 'difference'), mf.DEPASSE), (f(.5, {'x': a}, {'x': .46}, 'difference'), mf.TRI), (f(.35, {'x': a}, {'x': .9}), mf.NON),
                            (f(.5, {'x': a, 'y': b}, {'x': .1}), mf.ABSENT), (f(.5, {'x': a, 'y': s(.2, t=False)}, ok), mf.ABSENT),
                            (f(.5, {}, ok), mf.ABSENT), (f(.5, {'x': a, 'y': s(.2, r=False, t=False)}, ok), mf.DEPASSE)):
        assert obtenu == attendu, (obtenu, attendu)
    print('décisions : 14 cas sur 14 conformes')

def tests():
    # 1. verrou
    if (R / 'etapes/PORTES_OK').exists(): raise SystemExit('PORTES_OK existe : tests du verrou sans objet')
    copie = SORT / 'copie_test.txt'; copie.write_bytes((R / 'donnees/brut/ZL3b-n.txt').read_bytes())
    for f in (R / 'donnees/brut/ZL3b-n.txt', R / 'donnees/brut/IT2a-n.txt', copie):
        try: mf.lire_ivtff(f); print('ÉCHEC DU VERROU', f); copie.unlink(); sys.exit(1)
        except mf.Verrou as e: print('verrou OK :', e)
    copie.unlink()
    # 2. accord avec distance.py, mêmes échantillons
    sys.path.insert(0, str(R / 'verification_independante')); import distance as dd
    H = herne(); rng = np.random.default_rng(1); ks = [k for k in H if len(H[k]) > 3000]; mx = 0
    for ordre in (3, 2):
        for _ in range(20):
            a, b = (H[ks[i]] for i in rng.choice(len(ks), 2, replace=False)); m = mf.Moteur([a, b], ordre - 1)
            ia, ib = rng.choice(len(a), 750, replace=False), rng.choice(len(b), 750, replace=False)
            r = m.distances([m.blocs[0][ia[:500]]], [m.blocs[0][ia[500:]]], [m.blocs[1][ib[:500]]], [m.blocs[1][ib[500:]]])
            q = dd.D([a[i] for i in ia[:500]], [a[i] for i in ia[500:]], [b[i] for i in ib[:500]], [b[i] for i in ib[500:]], ordre)
            mx = max(mx, abs(r['D'][0] - q[0]), abs(r['Drel'][0] - q[1]))
    print(f'écart maximal avec distance.py, 40 couples : {mx:.1e}')
    # 3. faux fichier IVTFF : mêmes pages et effectifs ; pièges de lecture ; chaîne complète
    abc = lambda w: ''.join(c for c in w if 'a' <= c <= 'z')
    t = {k: [abc(w) for w in H[k] if abc(w)] for k in (('α', 'Evangiles'), ('G', 'Evangiles'))}; pos = collections.Counter(); L = ['#=IVTFF Eva- 2.0', '# FAUX LIVRE : texte de Herne']
    for r in csv.DictReader(open(ICI / 'structure.csv', encoding='utf8')):
        k = ('G' if r['langue'] == 'B' else 'α', 'Evangiles'); n = int(r['mots']); w = t[k][pos[k]:pos[k] + n]; pos[k] += n
        b = r['bifolio']; L.append(f"<{r['page']}>      <! $Q={b[:-1]} $I={r['section']} $L={r['langue']} $H={r['main']} $B={b[-1]}>")
        L.append(f"<{r['page']}.0,@Lf>     ignore.moi")
        for j in range(0, n, 9):
            x = w[j:j + 9]; s = x[0] + ''.join(('<->' if u % 7 == 3 else ',' if u % 5 == 2 else '.') + y for u, y in enumerate(x[1:]))
            s = {0: '<%>' + s, 1: s + '.o?k', 2: s + ".c'y", 3: s + '.[' + 'a@152;:b]', 4: '{' + s[:1] + '}' + s[1:]}.get(j // 9 % 6, s + '<$>')
            L.append(f"<{r['page']}.{j // 9 + 1},{'@' if j == 0 else '+'}P0>     {s}")
    zl = SORT / 'faux_ZL.txt'; zl.write_text('\n'.join(L), encoding='utf8')
    it = SORT / 'faux_IT.txt'; it.write_text('\n'.join(L), encoding='utf8')
    mf.controle_effectifs(mf.lire_ivtff(zl)[0]); print('lecteur : effectifs exacts sur toutes les pages des 7 cases')
    print('virgules non coupées, mots H1A :', sum(map(len, mf.blocs(mf.lire_ivtff(zl, virgules=False)[0], 'H1A'))), 'contre', TAILLE['H1A'])
    decisions()
    t0 = time.time(); mf.tout(zl, it, {**config_essai(), 'bootstrap': 40, 'permutations': 39}, SORT / 'faux_complet'); print('chaîne complète', round(time.time() - t0), 's')

if __name__ == '__main__':
    a = sys.argv[1:]
    {'tests': tests, 'verite': verite, 'bilan': bilan, 'bilan_regle': bilan_regle, 'regle': lambda: regle(int(a[1])), 'livres': lambda: simuler(int(a[1]))}[a[0]]()
