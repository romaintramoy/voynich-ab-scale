"""Fabrique config_projet.json : TOUS les seuils, avec leur IC95, pour l'échelle de base et pour chaque recodage.
Ne lit aucune donnée Voynich. « fige » reste à false et aucun recodage n'est ajouté à la main : à figer par Romain et le coordinateur.
Distances : codage/mes_catmus_*.csv (« types » : etapes/calibration.csv, base seulement). Tri : selection/mesures*.csv, tri le plus défavorable.
IC95 des centiles : manuscrits (CATMuS) tirés avec remise dans chaque langue, n parmi n comme dans le tableau de l'amendement 4 ; poids d'une paire = produit."""
import collections, json, pathlib, sys
import numpy as np, pandas as pd
R = pathlib.Path(__file__).resolve().parents[1]; ICI = R / 'double'
PROPOSES = ['abrege_bavard', 'naibbe_long']                  # proches du Voynich d'après codage/PLAN.md (entropie, alphabet, longueur)
CENTILES = {'C1_95': ('C1', .95), 'C2_5': ('C2', .05), 'C0_95': ('C0', .95)}
TIRAGES = 2000

def quantile(x, w, p):
    o = np.argsort(x); x, w = x[o], w[o]; g = w > 0; x, w = x[g], w[g]
    return float(np.interp(p, (np.cumsum(w) - w / 2) / w.sum(), x))

def poids(cle, m):                                           # chaque langue (C1) ou couple de langues (C2) présent pèse 1
    t = np.bincount(cle, m); return m / np.where(t[cle] > 0, t[cle], 1)

def centiles(d, lang, rng):
    """d : classe, a, b, x. -> {C1_95: [valeur, bas, haut], ...}"""
    d = d.dropna(subset=['x']); noeuds = sorted(set(d.a) | set(d.b)); ix = {n: i for i, n in enumerate(noeuds)}
    par = collections.defaultdict(list)
    for n in noeuds: par[lang[n]].append(ix[n])
    P = {}
    for nom, (c, p) in CENTILES.items():
        e = d[d.classe == c]; cle = np.zeros(len(e), int) if c == 'C0' else pd.factorize(pd.Series(['|'.join(sorted((lang[a], lang[b]))) for a, b in zip(e.a, e.b)]))[0]
        P[nom] = (e.x.to_numpy(), cle, e.a.map(ix).to_numpy(), e.b.map(ix).to_numpy(), p)
    B = {n: [] for n in P}
    for _ in range(TIRAGES):
        m = np.zeros(len(noeuds))
        for g in par.values(): m[g] = rng.multinomial(len(g), np.full(len(g), 1 / len(g)))
        for n, (x, cle, a, b, p) in P.items():
            w = np.where(a == b, m[a], m[a] * m[b])
            if w.sum() > 0: B[n].append(quantile(x, poids(cle, w), p))
    o = {n: [round(float(v), 5) for v in (quantile(x, poids(cle, np.ones(len(x))), p), *np.percentile(B[n], [2.5, 97.5]))] for n, (x, cle, a, b, p) in P.items()}
    return {**o, 'C1_95_tirages': [round(v, 5) for v in B['C1_95']]}

def rapports(h):
    """T/S et T/N de Herne : chaque T divisé par chaque S (ou N) partageant une unité ; chaque couple de copistes pèse autant. [5e, 50e, 95e centile]"""
    h = h.dropna(subset=['x']); T = h[h.classe == 'T']; o = {}
    couple = [tuple(sorted((a[0], b[0]))) for a, b in zip(T.a, T.b)]; nb = collections.Counter(couple)
    for c in 'SN':
        q = h[(h.classe == c) & (h.x > 0)]; X, W = [], []
        for t, k in zip(T.itertuples(), couple):
            L = [t.x / s.x for s in q.itertuples() if {s.a, s.b} & {t.a, t.b}]
            X += L; W += [1 / nb[k] / len(L)] * len(L) if L else []
        o['T/' + c] = [round(quantile(np.array(X), np.array(W), p), 3) for p in (.05, .5, .95)]
    return o

def tri(rng):
    """95e centile du tri le plus défavorable, par voix (manuscrit physique), avec tirages (selection/REGLE_2.md)."""
    d = pd.read_pickle(R / 'donnees/herne_brut.pkl'); d = d[(d.region_type == 'paragraph') & (d.language == 'middledutch')].dropna(subset=['text', 'content', 'scribe'])
    from faux import oeuvre
    long = {'Spiegel': 'Spiegel historiael', 'NT': 'Nouveau Testament (hors évangiles)', 'Gregoire': 'Dialogues de Grégoire'}
    d = d.assign(o=d.content.map(oeuvre).replace(long), n=d.text.str.split().str.len()).dropna(subset=['o'])
    g = d.groupby(['scribe', 'o', 'codex_sig']).n.sum().reset_index().sort_values('n'); V = {f'{r.scribe} | {r.o}': r.codex_sig for r in g.itertuples()}
    a = pd.read_csv(R / 'selection/mesures.csv'); a = a[a.mise == 'imposee'].assign(code='base'); m = pd.concat([a, pd.read_csv(R / 'selection/mesures_codes.csv')])
    m = m[m.corpus != 'recueil_assemble']; m['voix'] = [n if c == 'homogene_catmus' else V[n] if c == 'homogene_herne' else n.split(' | ')[1] for c, n in zip(m.corpus, m.nom)]; o = {}
    for code, x in m.groupby('code'):
        v = x.groupby(['voix', 'nom']).pire.mean().groupby('voix').mean().to_numpy(); B = np.quantile(v[rng.integers(0, len(v), (TIRAGES, len(v)))], .95, axis=1)
        o[code] = {'principal': dict(valeur=round(float(np.quantile(v, .95)), 5), voix=len(v), tirages=[round(float(b), 5) for b in B])}
        print('tri', code, len(v), 'voix', o[code]['principal']['valeur'], np.percentile(B, [2.5, 97.5]).round(4))
    return o

def etiquettes(h):                                           # CORRECTION_ETIQUETTES_HERNE.md
    f = lambda u: ('X65', u[1]) if u == ('α', 'horlogium') else u
    h = h.assign(a=h.a.map(f), b=h.b.map(f))
    h['classe'] = ['N' if a == b else 'S' if a[0] == b[0] else 'W' if a[1] == b[1] else 'T' for a, b in zip(h.a, h.b)]
    return h[~((h.classe == 'S') & h.a.map(lambda u: u[0] in ('A', 'G')))]

def main():
    rng = np.random.default_rng(4); lang = pd.read_csv(R / 'donnees/manuscrits_calibration.csv', index_col=0).lang.to_dict()
    p = pd.read_csv(R / 'controle_temoins/paires_meme_oeuvre.csv'); fortes = {frozenset(z) for z in zip(p[p.niveau == 'forte'].ms_a, p[p.niveau == 'forte'].ms_b)}
    sans = lambda d: d[[a == b or frozenset((a, b)) not in fortes for a, b in zip(d.a, d.b)]]; rec = {}
    c = sans(pd.read_csv(R / 'etapes/calibration.csv')); h = pd.read_csv(R / 'etapes/echelle_herne.csv')
    h = etiquettes(h.assign(a=list(zip(h.s1, h.o1)), b=list(zip(h.s2, h.o2))))
    S = {'types': centiles(c[(c.ntr == 500) & (c.variante == 'types')].assign(x=lambda d: d.Drel), lang, rng)}
    def recode(n):                                           # pas de « types » recodés : sans objet, la robustesse se lit sur la base seulement (point E)
        m = sans(pd.read_csv(R / f'codage/mes_catmus_{n}.csv')); return {v: centiles(m.assign(x=x), lang, rng) for v, x in (('principal', m.D2 / m.own2), ('D_brut', m.D2), ('bigramme', m.D1 / m.own1))}
    a = pd.read_csv(R / 'echelles/sensibilite.csv'); a = a[(a.source == 'CATMuS') & (a.classe == 'C1') & (a.quantite == 'p95')]
    ann = {r.variante: [r.estimation, r.ic_bas, r.ic_haut] for r in a.itertuples() if r.variante.startswith(('sans imprimés', 'sans étiquettes', 'sans paires', 'même projet', 'sans Latin'))}
    rec['base'] = dict(retenu=True, metrique='Drel', seuils={**recode('base'), **S}, annexes=ann, herne=rapports(h[h.variante == 'principal'].assign(x=lambda d: d.Drel)))
    for f in sorted((R / 'codage').glob('mes_herne_*.csv')):
        n = f.stem[len('mes_herne_'):]
        if n == 'base': continue
        u = pd.read_csv(f); u = etiquettes(u.assign(a=u.a.map(lambda t: tuple(t.split('|'))), b=u.b.map(lambda t: tuple(t.split('|'))), x=u.D2 / u.own2))
        rec[n] = dict(retenu=n in PROPOSES, metrique='Drel', seuils=None, herne=rapports(u))
        if n in PROPOSES: rec[n]['seuils'] = recode(n)
    for n, r in rec.items(): print(n, 'RETENU' if r['retenu'] else '', {k: v for k, v in ((r['seuils'] or {}).get('principal') or {}).items() if 'tirages' not in k}, r['herne'])
    cfg = dict(fige=False, normalisation='Drel', contexte=2, partages=20, bootstrap=2000, permutations=5000, robustesse_min=6,
               selection=dict(regle='difference', seuils={n: s for n, s in tri(rng).items() if n in rec}), recodages=rec)
    (ICI / 'config_projet.json').write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding='utf8')
if __name__ == '__main__': main()
