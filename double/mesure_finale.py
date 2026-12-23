"""Mesure finale, seconde écriture indépendante (scripts/03_voynich.py n'a pas été ouvert).
VERROU : aucune lecture du vrai Voynich tant que etapes/PORTES_OK n'existe pas. Ce programme ne crée jamais ce fichier.

  python double/mesure_finale.py --config double/config_projet.json    vraie mesure (refusée sans PORTES_OK, et si la configuration n'est pas « fige »)
  python double/mesure_finale.py --config X.json --zl FAUX.txt --it FAUX2.txt --sans-controle   essai sur un faux livre
Règles : etapes/AMENDEMENT_4_PROJET.md, VERSION 2, points A à R. TOUS les seuils viennent du fichier de configuration (fabriqué par preparer_config.py), aucun n'est dans ce code.

Un livre = {case: {bifolio: {page: [ligne, ...]}}} ; ligne = liste de mots ; mot = chaîne EVA, tuple de signes, ou None (mot exclu)."""
import argparse, collections, csv, hashlib, itertools, json, math, pathlib, re, time
import numpy as np

R = pathlib.Path(__file__).resolve().parents[1]
ICI = R / 'double'
CASES = {'H1A': ('H', 'A', '1'), 'P1A': ('P', 'A', '1'), 'H2B': ('H', 'B', '2'), 'B2B': ('B', 'B', '2'),
         'H3B': ('H', 'B', '3'), 'S3B': ('S', 'B', '3'), 'S3A': ('S', 'A', '3')}
CONTRASTES = {'V1': ('H1A', 'P1A'), 'V2': ('H2B', 'B2B'), 'V3': ('H1A', 'H2B'), 'V4': ('H3B', 'S3B'),
              'V5': ('S3A', 'S3B'), 'V6': ('P1A', 'B2B'), 'V7': ('B2B', 'S3B')}
PETITS = {'V4', 'V5'}                                    # E1 : 250 + 125 mots, case à un bifolio partagée par page
CONFIG = dict(
    fige=False,                # doit être true pour lire le vrai Voynich
    normalisation='Drel',      # Drel, D, Dmot (bits/mot), Dgain = D/(log2 V - H propre), Duni = D/log2 V
    contexte=2,                # nombre de signes de contexte (2 = trigramme) ; la variante « bigramme » en a toujours 1
    partages=20, bootstrap=2000, permutations=5000, essais=400, graine=20261223,
    robustesse_min=6,
    recodages={},              # nom -> {retenu, metrique, seuils: {principal|D_brut|types|bigramme: {C1_95: [valeur, bas, haut], ..., C1_95_tirages: [...]}}, herne: {...}, annexes: {...}}
    selection={'regle': 'difference', 'seuils': {}})
    # tri le plus défavorable (N), condition construite comme la condition 1 (O)
    # selection.seuils : échelle -> {principal|D_brut|types|bigramme: {valeur: 95e centile, tirages: [...]}} (selection/REGLE_2.md)
    # selection.regle : difference (V3 - centile rééchantillonnés ensemble, 2,5 % > 0), borne_basse (2,5 % de V3 > valeur) ou point (V3 > valeur)
VARIANTES = ['D_brut', 'types', 'EVA_brut', 'bigramme', 'IT', 'virgules', 'sans_debuts']

# ------------------------------------------------------------------ lecture
class Verrou(RuntimeError): pass

def verrou(chemin, octets):
    """Refuse tout fichier du dossier donnees/ et toute copie (même empreinte) d'une transcription réelle."""
    p = pathlib.Path(chemin).resolve()
    reels = {l.split()[0] for l in (R / 'donnees/SHA256SUMS').read_text().splitlines() if l.strip()}
    vrai = (R / 'donnees').resolve() in p.parents or hashlib.sha256(octets).hexdigest() in reels
    if vrai and not (R / 'etapes/PORTES_OK').exists():
        raise Verrou(f'REFUS : {p.name} est le vrai corpus et etapes/PORTES_OK n\'existe pas.')
    return vrai

def lire_ivtff(chemin, virgules=True, meta=None):
    """Texte courant (loci P). Renvoie (livre, meta). virgules=True : la virgule sépare ; False : elle est effacée."""
    octets = pathlib.Path(chemin).read_bytes()
    verrou(chemin, octets)
    prop, pages = {}, collections.OrderedDict()
    for l in octets.decode('utf8', 'replace').splitlines():
        if l.startswith('#'): continue
        m = re.match(r'<(\w+)>\s+<!(.*)>', l)
        if m:
            prop[m[1]] = dict(re.findall(r'\$(\w)=([^\s>]+)', m[2])); continue
        m = re.match(r'<(\w+)\.[^,>]+,(..)[^>]*>\s+(.*)', l)
        if not m or m[2][1] != 'P': continue
        t = re.sub(r'<[-~]>', '.', m[3])
        t = re.sub(r'<[^>]*>', '', t)
        t = re.sub(r'\[([^:\]]*):[^\]]*\]', r'\1', t)
        t = re.sub(r'[{}]', '', t)
        mots = [w for w in re.split(r'[.,\s]+' if virgules else r'[.\s]+', t) if w.strip(',')]
        mots = [w.replace(',', '') for w in mots]
        pages.setdefault(m[1], []).append([w if re.fullmatch('[a-z]+', w) else None for w in mots])
    meta = meta or prop                                  # IT : métadonnées de ZL
    inv = {v: k for k, v in CASES.items()}
    livre = {c: collections.OrderedDict() for c in CASES}
    for p, lignes in pages.items():
        q = meta.get(p, {})
        c = inv.get((q.get('I'), q.get('L'), q.get('H')))
        if c and any(w for l in lignes for w in l):
            livre[c].setdefault(q['Q'] + q['B'], collections.OrderedDict())[p] = lignes
    return livre, meta

def controle_effectifs(livre):
    """Compare page par page aux effectifs du lecteur du vérificateur (structure.csv)."""
    inv = {v: k for k, v in CASES.items()}
    att = {(inv[(r['section'], r['langue'], r['main'])], r['bifolio'], r['page']): int(r['mots'])
           for r in csv.DictReader(open(ICI / 'structure.csv', encoding='utf8'))
           if (r['section'], r['langue'], r['main']) in inv}
    vu = {(c, b, p): sum(w is not None for l in L for w in l) for c, B in livre.items() for b, P in B.items() for p, L in P.items()}
    if att != vu: raise SystemExit(f'ARRÊT : effectifs différents du lecteur indépendant : {sorted(set(att.items()) ^ set(vu.items()))[:6]}')

LIG = re.compile('cth|ckh|cph|cfh|ch|sh|.')
def signes(w, brut):
    return tuple(w) if brut or not isinstance(w, str) else tuple(LIG.findall(w))

def cahiers(livre, case): return [re.match('[A-Za-z]+', b)[0] if re.match('[A-Za-z]+', b) else b for b in livre[case]]

def blocs(livre, case, brut=False, sans_debuts=False, par_page=False):
    out = []
    for P in livre[case].values():
        pages = [[signes(w, brut) for l in L for w in (l[1:] if sans_debuts else l) if w is not None] for L in P.values()]
        out += pages if par_page else [[w for p in pages for w in p]]
    return [b for b in out if b]

# ------------------------------------------------------------------ distance (calcul matriciel)
class Moteur:
    """Compte les n-grammes de signes par indices entiers, tous les partages à la fois. Un « bloc » = un bifolio (ou une page)."""
    def __init__(s, blocs_, contexte=2, types=False):
        s.types, K = types, contexte; s.K = K
        s.vocab = {w: i for i, w in enumerate(dict.fromkeys(w for b in blocs_ for w in b))}
        s.blocs = [np.array([s.vocab[w] for w in b]) for b in blocs_]
        s.taille = np.array([len(b) for b in s.blocs])
        ids, ev, s.lon = {}, [], np.array([len(w) + 1 for w in s.vocab])        # un évènement par signe, plus la fin de mot
        for w in s.vocab:
            q = ('<',) * K + w + ('>',)
            ev += [ids.setdefault(q[j - K:j + 1], len(ids)) for j in range(K, len(q))]
        s.ev, s.deb = np.array(ev), np.cumsum(s.lon) - s.lon
        s.ch, s.n, s.nc = [], [], []          # niveau k (k signes de contexte) : n-gramme complet -> n-gramme court, et son contexte
        s.ctx_de = []
        for k in range(K + 1):
            d, c = {}, {}
            s.ch.append(np.array([d.setdefault(g[K - k:], len(d)) for g in ids])); s.ctx_de.append(np.array([c.setdefault(g[:-1], len(c)) for g in d]))
            s.n.append(len(d)); s.nc.append(len(c))
    def evenements(s, E):
        """Liste d'échantillons (indices de mots) -> (échantillon, n-gramme) de chaque évènement, et nombre de mots."""
        if s.types: E = [np.unique(e) for e in E]
        nm = np.array([len(e) for e in E]); w = np.concatenate(E); l = s.lon[w]
        g = s.ev[np.repeat(s.deb[w] - (np.cumsum(l) - l), l) + np.arange(l.sum())]
        return np.repeat(np.repeat(np.arange(len(E)), nm), l), g, nm
    def distances(s, X1, X2, Y1, Y2):
        """Listes de S échantillons (apprentissage, test de X et de Y) -> dict de vecteurs de longueur S."""
        S = len(X1); ra, ga, _ = s.evenements([*X1, *Y1]); rt, gt, nm = s.evenements([*X2, *Y2])
        vu = np.zeros((S, s.n[0]), bool); vu[ra % S, s.ch[0][ga]] = True; vu[rt % S, s.ch[0][gt]] = True
        V = vu.sum(1).astype(float)                      # alphabet commun aux quatre échantillons, fin de mot comprise
        niv = []
        for k in range(s.K + 1):
            c = np.bincount(ra * s.n[k] + s.ch[k][ga], minlength=2 * S * s.n[k])
            nz = np.flatnonzero(c); u = nz // s.n[k] * s.nc[k] + s.ctx_de[k][nz % s.n[k]]
            niv.append((c, np.bincount(u, weights=c[nz], minlength=2 * S * s.nc[k]), np.bincount(u, minlength=2 * S * s.nc[k])))
        t = np.bincount(rt * s.n[s.K] + gt, minlength=2 * S * s.n[s.K]); nz = np.flatnonzero(t); lig, g = np.divmod(nz, s.n[s.K]); t = t[nz]
        n = np.bincount(lig, weights=t, minlength=2 * S)
        def h(mod):                                      # entropie croisée de chaque test sous le modèle mod[test]
            m = mod[lig]; p = 1 / V[m % S]
            for k, (c, N, T) in enumerate(niv):
                e = s.ch[k][g]; u = m * s.nc[k] + s.ctx_de[k][e]; Nu = N[u]
                p = np.where(Nu > 0, (c[m * s.n[k] + e] + T[u] * p) / np.maximum(Nu + T[u], 1), p)
            return -np.bincount(lig, weights=t * np.log2(p), minlength=2 * S) / n
        i = np.arange(2 * S); propre, croise = h(i), h((i + S) % (2 * S)); m2 = lambda x: (x[:S] + x[S:]) / 2
        D, H = m2(croise - propre), m2(propre)
        return dict(D=D, Drel=D / H, Dmot=D * m2(n / nm), Dgain=D / (np.log2(V) - H), Duni=D / np.log2(V))

def partage(tailles, mult, rng, ntr, nte, essais):
    """Deux côtés disjoints, visés à 2 pour 1. Les copies d'un même bifolio (bootstrap) restent du même côté."""
    ids = np.flatnonzero(mult); w = tailles * mult
    if len(ids) < 2 or w.sum() < ntr + nte: return None
    for _ in range(essais):
        a, b, na, nb = [], [], 0, 0
        for i in rng.permutation(ids):
            if na <= 2 * nb: a.append(i); na += w[i]
            else: b.append(i); nb += w[i]
        if na >= ntr and nb >= nte: return a, b
    return None

def tirer(mot, ids, mult, n, rng):
    v = np.concatenate([mot.blocs[i] for i in ids for _ in range(mult[i])])
    return v[rng.choice(len(v), n, replace=False)]

def ecart(mot, mx, my, rng, cfg, ntr=500, nte=250):
    """Moyenne sur les partages, pour toutes les normalisations. mx, my : multiplicité de chaque bloc dans X et Y. None si infaisable."""
    L = ([], [], [], [])
    for _ in range(cfg['partages']):
        a = partage(mot.taille, mx, rng, ntr, nte, cfg['essais'])
        b = a and partage(mot.taille, my, rng, ntr, nte, cfg['essais'])
        if not b: return None
        for l, (ids, m, n) in zip(L, ((a[0], mx, ntr), (a[1], mx, nte), (b[0], my, ntr), (b[1], my, nte))):
            l.append(tirer(mot, ids, m, n, rng))
    return {k: float(v.mean()) for k, v in mot.distances(*L).items()}

# ------------------------------------------------------------------ inférence
def cases_moteur(B, noms, cfg, contexte, types):
    """Un moteur commun aux cases nommées, et le vecteur d'appartenance de chaque case."""
    plat, app = [], {}
    for c in noms: app[c] = range(len(plat), len(plat) + len(B[c])); plat += B[c]
    m = Moteur(plat, contexte, types); un = {}
    for c, r in app.items(): un[c] = np.zeros(len(plat), int); un[c][list(r)] = 1
    return m, un

def permutation(mot, mx, my, obs, rng, cfg, maxi):
    """Permutation des bifolios. Exacte si le nombre de répartitions <= maxi, sinon tirage au hasard.
    D est symétrique : à effectifs égaux une répartition et son miroir sont la même (V2 : 126 et non 252).
    Répartition infaisable (500+250 mots impossibles) : retirée de la référence ; ce tri ne dépend pas des étiquettes."""
    ids = np.flatnonzero(mx + my); n, k = len(ids), int(mx.sum()); miroir = 2 * k == n
    total = math.comb(n, k) // (2 if miroir else 1); exact = total <= maxi
    vrai = frozenset(np.flatnonzero(mx).tolist())
    if exact:
        it = (frozenset(ids[list(c)].tolist()) for c in itertools.combinations(range(n), k) if not miroir or 0 in c)
        it = (c for c in it if c != vrai and c != frozenset(ids.tolist()) - vrai)
    else: it = (frozenset(rng.choice(ids, k, replace=False).tolist()) for _ in range(maxi))
    cles = list(obs); sup = dict.fromkeys(cles, 1); n_ok, infais = 1, 0
    for c in it:
        x = np.zeros(len(mx), int); x[list(c)] = 1
        e = ecart(mot, x, mx + my - x, rng, cfg)
        if e is None: infais += 1; continue
        n_ok += 1
        for z in cles: sup[z] += e[z] >= obs[z] - 1e-12
    return dict(p={z: sup[z] / n_ok for z in cles}, reparties=n_ok, infaisables=infais, exact=exact)

def permutation_cahiers(B, G, rng, cfg, contexte, types):
    """V3, descriptif : échanges seulement à l'intérieur des cahiers qui contiennent les deux cases (D à G : 288 répartitions). None si aucun."""
    com = sorted(set(G['H1A']) & set(G['H2B']))
    if not com: return None
    C = {c: [b for b, g in zip(B[c], G[c]) if g in com] for c in ('H1A', 'H2B')}; g = [x for c in ('H1A', 'H2B') for x in G[c] if x in com]
    m, un = cases_moteur(C, ('H1A', 'H2B'), cfg, contexte, types); obs = ecart(m, un['H1A'], un['H2B'], rng, cfg)
    if obs is None: return None
    g = np.array(g); vrai = tuple(np.flatnonzero(un['H2B'])); par = [itertools.combinations(np.flatnonzero(g == q), int(un['H2B'][g == q].sum())) for q in com]
    sup, n, inf = dict.fromkeys(obs, 1), 1, 0
    for c in itertools.product(*par):
        c = tuple(sorted(int(i) for q in c for i in q))
        if c == vrai: continue
        y = np.zeros(len(g), int); y[list(c)] = 1; e = ecart(m, 1 - y, y, rng, cfg)
        if e is None: inf += 1; continue
        n += 1
        for z in obs: sup[z] += e[z] >= obs[z] - 1e-12
    return dict(p={z: sup[z] / n for z in obs}, reparties=n, infaisables=inf, exact=True)

def ic(x): return [float(v) for v in np.percentile(x, [2.5, 97.5])]

def rapport(num, den):
    """V3/V1. Dénominateur <= 0 (écart nul au bruit près) : +inf si le numérateur est > 0, sinon 0."""
    num, den = np.asarray(num, float), np.asarray(den, float)
    return np.where(den > 0, np.maximum(num, 0) / np.where(den > 0, den, 1), np.where(num > 0, np.inf, 0.))

def ic_inf(x):                                           # quantiles sans interpolation : admet +inf
    x = np.sort(x); n = len(x); return [float(x[int(.025 * (n - 1))]), float(x[math.ceil(.975 * (n - 1))])]

def bootstrap(B, paires, rng, cfg, tirages, contexte, types, groupes=None, ntr=500, nte=250):
    """Bifolios (ou cahiers, si groupes) tirés avec remise UNE fois par case et par réplicat ; ce tirage sert à tous les contrastes.
    Tirage où une case ne permet plus 500+250 mots : refait (compté)."""
    cs = sorted({c for p in paires.values() for c in p}); out, refaits = [], 0
    mot = {v: cases_moteur(B, p, cfg, contexte, types) for v, p in paires.items()}
    gr = {c: np.unique(groupes[c], return_inverse=True)[1] if groupes else np.arange(len(B[c])) for c in cs}
    while len(out) < tirages:
        if refaits > 50 * tirages: return None, refaits
        m = {c: np.bincount(rng.choice(g.max() + 1, g.max() + 1), minlength=g.max() + 1)[g] for c, g in gr.items()}; r = {}
        for v, (a, b) in paires.items():
            na, nb = len(B[a]), len(B[b])
            r[v] = ecart(mot[v][0], np.r_[m[a], np.zeros(nb, int)], np.r_[np.zeros(na, int), m[b]], rng, cfg, ntr, nte)
            if r[v] is None: break
        if None in r.values(): refaits += 1; continue
        out.append(r)
    return {v: {z: np.array([r[v][z] for r in out]) for z in out[0][v]} for v in paires}, refaits

# ------------------------------------------------------------------ règles de lecture (amendement 4)
def place(i, seuil):
    """i : IC95 de l'écart ; seuil : [valeur, borne basse, borne haute]. Les intervalles se touchent : indécis."""
    if i is None or seuil is None: return 'seuil absent'
    if i[0] > seuil[2]: return 'au-delà'
    if i[1] < seuil[1]: return 'sous'
    return 'indécis'

def condition_1(boot3, tirages):
    """Différence V3 - 95e centile de C1. Bifolios et manuscrits sont rééchantillonnés indépendamment : toutes les paires de tirages. [2,5 %, 97,5 %]"""
    return ic(np.subtract.outer(np.asarray(boot3), np.asarray(tirages)).ravel())

ABSENT = 'non calculable : seuil absent'                   # jamais pour le verdict : configuration refusée avant toute lecture
DEPASSE, TRI, NON = 'dépasse', "l'ampleur peut venir du tri", 'ne dépasse pas de façon démontrée'
def decision(boot3, point3, cfg, variante, seulement=None):
    """Version 2 : condition 1 (différence) ET condition 2 (sélection), sur chaque échelle retenue. seulement : restreint aux échelles nommées (robustesse : base)."""
    ech = variante if variante in ('D_brut', 'types', 'bigramme') else 'principal'; sel = cfg['selection']; lu = {}
    for n, r in cfg['recodages'].items():
        if not r.get('retenu') or (seulement and n not in seulement): continue
        if r.get('metrique', 'Drel') != cfg['normalisation']: raise SystemExit(f'{n} : seuils en {r.get("metrique")}, mesure en {cfg["normalisation"]}')
        s = (r['seuils'] or {}).get(ech) or {}; x = (sel['seuils'].get(n) or {}).get(ech)
        d = condition_1(boot3, s['C1_95_tirages']) if s.get('C1_95_tirages') else None
        c2 = None if not x else condition_1(boot3, x['tirages'])[0] > 0 if sel['regle'] == 'difference' else (point3 if sel['regle'] == 'point' else ic(boot3)[0]) > x['valeur']
        lu[n] = dict(difference=d and [point3 - s['C1_95'][0], *d], c1=d and d[0] > 0, c2=None if c2 is None else bool(c2))
    c1, c2 = [e['c1'] for e in lu.values()], [e['c2'] for e in lu.values()]
    if not lu or None in c1: issue = ABSENT
    elif not all(c1): issue = NON
    elif False in c2: issue = TRI
    elif None in c2: issue = ABSENT
    else: issue = DEPASSE
    return dict(par_echelle=lu, issue=issue)

# ------------------------------------------------------------------ une variante complète
def mesurer(livre, cfg, *, contexte=None, types=False, brut=False, sans_debuts=False, descriptifs=True, graine=0):
    """Calculs sans lecture. Renvoie les écarts, permutations et bootstraps pour toutes les normalisations."""
    contexte = contexte or cfg['contexte']; rng = np.random.default_rng([cfg['graine'], graine])
    B = {c: blocs(livre, c, brut, sans_debuts) for c in CASES if c in livre}
    res = {'point': {}, 'perm': {}, 'boot': {}, 'refaits': {}, 'cahier': {}}
    P3 = {v: CONTRASTES[v] for v in ('V1', 'V2', 'V3')}
    for v, (a, b) in P3.items():
        m, un = cases_moteur(B, (a, b), cfg, contexte, types)
        e = ecart(m, un[a], un[b], rng, cfg)
        if e is None: raise SystemExit(f'{v} : effectifs insuffisants')
        res['point'][v] = e; res['perm'][v] = permutation(m, un[a], un[b], e, rng, cfg, cfg['permutations'])
    bt, ref = bootstrap(B, P3, rng, cfg, cfg['bootstrap'], contexte, types)
    if bt is None: raise SystemExit('bootstrap infaisable')
    res['boot'].update(bt); res['refaits']['V1-V3'] = ref
    if descriptifs:
        for v in ('V6', 'V7'):
            a, b = CONTRASTES[v]; m, un = cases_moteur(B, (a, b), cfg, contexte, types)
            res['point'][v] = ecart(m, un[a], un[b], rng, cfg)
            bt, ref = bootstrap(B, {v: (a, b)}, rng, cfg, cfg['bootstrap'], contexte, types)
            res['boot'].update(bt or {}); res['refaits'][v] = ref
        G = {c: cahiers(livre, c) for c in B}            # variante : incertitude par cahier, si chaque case en a au moins 2
        for v, p in P3.items():
            if min(len(set(G[c])) for c in p) < 2: res['cahier'][v] = None; continue
            bt, ref = bootstrap(B, {v: p}, rng, cfg, cfg['bootstrap'], contexte, types, G)
            res['cahier'][v] = bt and bt[v]; res['refaits'][v + ' cahier'] = ref
        res['perm']['V3 cahiers'] = permutation_cahiers(B, G, rng, cfg, contexte, types)
        for v in sorted(PETITS):                         # un seul bifolio d'un côté : pas d'intervalle
            a, b = CONTRASTES[v]
            Bp = {c: blocs(livre, c, brut, sans_debuts, par_page=len(B[c]) == 1) for c in (a, b)}
            m, un = cases_moteur(Bp, (a, b), cfg, contexte, types)
            res['point'][v] = ecart(m, un[a], un[b], rng, cfg, 250, 125)
        m, un = cases_moteur(B, ('H1A',), cfg, contexte, types); n = len(B['H1A']); L = []
        for _ in range(cfg['partages']):                 # V0 : deux moitiés de bifolios tirées au hasard
            x = np.zeros(n, int); x[rng.permutation(n)[:n // 2]] = 1
            e = ecart(m, x, 1 - x, rng, {**cfg, 'partages': 4})
            if e: L.append(e)
        res['point']['V0'] = {k: float(np.mean([e[k] for e in L])) for k in L[0]}
        res['V0_moities'] = {k: [e[k] for e in L] for k in L[0]}
    return res

def lire_resultat(res, cfg, metrique, variante='principal'):
    """Décision principale (V3) et lectures descriptives."""
    z = metrique; pt = {v: e[z] for v, e in res['point'].items() if e}; bt = {v: b[z] for v, b in res['boot'].items()}
    I = {v: ic(b) for v, b in bt.items()}; o = dict(metrique=z, ecart=pt, IC95=I)
    o['PRINCIPAL'] = decision(bt['V3'], pt['V3'], cfg, variante); o['BASE'] = decision(bt['V3'], pt['V3'], cfg, variante, ['base'])
    p = {v: r['p'][z] for v, r in res['perm'].items() if r}
    o['permutation_descriptive'] = p                       # aucun test confirmatoire (points L et R)
    o['V3_moins'] = {v: ic(bt['V3'] - bt[v]) for v in ('V1', 'V2')}
    o['rapports'] = {'V3/' + v: dict(R=float(rapport(pt['V3'], pt[v])), IC95=ic_inf(rapport(bt['V3'], bt[v])), denominateur_nul=float(np.mean(bt[v] <= 0))) for v in ('V1', 'V2')}
    ech = variante if variante in ('D_brut', 'types', 'bigramme') else 'principal'
    o['descriptif'] = {n: dict(retenu=bool(r.get('retenu')), herne=r.get('herne'),
        places={f'{v} / {s}': place(I[v], x) for s, x in ((r['seuils'] or {}).get(ech) or {}).items() if not s.endswith('tirages') for v in ('V1', 'V2', 'V3')},
        annexes={s: place(I['V3'], x) for s, x in (r.get('annexes') or {}).items()} if ech == 'principal' else {}) for n, r in cfg['recodages'].items()}
    if res.get('cahier'):
        o['par_cahier'] = {v: c and dict(IC95=ic(c[z])) for v, c in res['cahier'].items()}
        if res['cahier'].get('V3'): o['par_cahier']['V3']['decision'] = decision(res['cahier']['V3'][z], pt['V3'], cfg, variante)['issue']
    return o

def conclusions(o):
    return {'V3 sur la base': o['BASE']['issue'], **{f'V3 > {v}': i[0] > 0 for v, i in o['V3_moins'].items()}}

def verifier_config(cfg):
    """Refuse de mesurer si un seuil du verdict manque : une issue ne doit pas dépendre d'un oubli."""
    ret = [n for n, r in cfg['recodages'].items() if r.get('retenu')]; manque = [] if ret else ['aucune échelle retenue']
    for n in ret:
        if not (((cfg['recodages'][n]['seuils'] or {}).get('principal')) or {}).get('C1_95_tirages'): manque.append(f'{n} : C1')
        x = (cfg['selection']['seuils'].get(n) or {}).get('principal')
        if not x or (cfg['selection']['regle'] == 'difference' and not x.get('tirages')): manque.append(f'{n} : tri')
    if manque: raise SystemExit(f'Configuration incomplète : {manque}')

def tout(zl, it, cfg, sortie, controle=True, descriptifs=True):
    """Principal + 7 variantes. Une sauvegarde par variante : relancer reprend où le calcul s'est arrêté."""
    verifier_config(cfg); livre, meta = lire_ivtff(zl)
    if verrou(zl, pathlib.Path(zl).read_bytes()) and not cfg['fige']: raise Verrou('REFUS : configuration non figée (« fige »: false).')
    if controle: controle_effectifs(livre)
    plan = [('principal', {}, lambda: livre), ('types', dict(types=True), lambda: livre), ('EVA_brut', dict(brut=True), lambda: livre),
            ('bigramme', dict(contexte=1), lambda: livre), ('IT', {}, lambda: lire_ivtff(it, meta=meta)[0]),
            ('virgules', {}, lambda: lire_ivtff(zl, virgules=False)[0]), ('sans_debuts', dict(sans_debuts=True), lambda: livre)]
    empreinte = hashlib.sha256(json.dumps([cfg, hashlib.sha256(pathlib.Path(zl).read_bytes()).hexdigest(),
        hashlib.sha256(pathlib.Path(it).read_bytes()).hexdigest(), hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(), descriptifs],
        sort_keys=True).encode()).hexdigest()[:12]
    sortie = pathlib.Path(sortie); sortie.mkdir(parents=True, exist_ok=True); bilan = {}
    for i, (nom, opt, charge) in enumerate(plan):
        f = sortie / f'{nom}_{empreinte}.json'
        if f.exists(): r = json.loads(f.read_text(encoding='utf8'))
        else:
            t = time.time(); res = mesurer(charge(), cfg, graine=i, descriptifs=descriptifs, **opt); r = {'secondes': round(time.time() - t, 1)}
            r['lecture'] = lire_resultat(res, cfg, cfg['normalisation'], nom)
            if nom == 'principal': r['lecture_D'] = lire_resultat(res, cfg, 'D', 'D_brut')
            r['perm'] = res['perm']; r['refaits'] = res['refaits']; r['V0_moities'] = res.get('V0_moities')
            f.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf8')
        bilan[nom] = conclusions(r['lecture'])
        if nom == 'principal': bilan['D_brut'] = conclusions(r['lecture_D'])
        print(f'{nom:12} {r["secondes"]:7} s', {v: round(x, 3) for v, x in r['lecture']['ecart'].items()}, r['lecture']['BASE']['issue'], flush=True)
        if nom == 'principal': verdict = r['lecture']['PRINCIPAL']; print('   VERDICT (toutes les échelles retenues) :', verdict['issue'], {n: x['difference'] and [round(y, 3) for y in x['difference']] for n, x in verdict['par_echelle'].items()})
    rob = {}
    for k, x in bilan['principal'].items():
        n = sum(bilan[v][k] == x for v in VARIANTES); rob[k] = dict(conclusion=x, identiques=n, robuste=n >= cfg['robustesse_min'] and 'non calculable' not in str(x))
    (sortie / f'bilan_{empreinte}.json').write_text(json.dumps(dict(config=cfg, verdict=verdict, conclusions=bilan, robustesse=rob), ensure_ascii=False, indent=1), encoding='utf8')
    for k, x in rob.items(): print(f'  {k:28} {str(x["conclusion"]):45} {x["identiques"]}/7')
    return rob

if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--zl', default=R / 'donnees/brut/ZL3b-n.txt'); a.add_argument('--it', default=R / 'donnees/brut/IT2a-n.txt')
    a.add_argument('--config', required=True); a.add_argument('--sortie', default=ICI / 'sorties/reel'); a.add_argument('--sans-controle', action='store_true')
    a = a.parse_args(); cfg = dict(CONFIG)
    if a.config:
        n = json.loads(pathlib.Path(a.config).read_text(encoding='utf8')); inconnu = set(n) - set(cfg)
        if inconnu: raise SystemExit(f'Clés inconnues : {inconnu}')
        cfg.update(n)
    tout(a.zl, a.it, cfg, a.sortie, controle=not a.sans_controle)
