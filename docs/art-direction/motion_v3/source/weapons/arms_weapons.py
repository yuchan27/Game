"""The 14 weapons of the Dry Well. Weapon space: main grip at the origin, +X = tip / muzzle, +Z = up (sights, prods lie in XY), blade flats face Z, edge = +Y.
Units = screen px at height 96. The same meshes make the held layer and the inventory icons."""
from r17_model import *
from arms_mats import *

WEAR = {IRON: .16, RUST: .20, OAK: .10, COPPER: .14, STEELD: .10, LEATHER: .06, GOLD: .10, STEEL: .06, LEAD: .08, CLOTH: .06}
DULL = {GOLD: -.17, COPPER: -.03, LEATHER: -.04}
WEARK = [1.]                                   # held sprites use less surface noise than the 128 px icons
def blotch(c, s=2.6):
    q = c / s; return (np.sin(q @ [1.7, .9, 2.1] + 1.1 * np.sin(q @ [-.6, 2.2, .7])) + np.sin(q @ [-2.3, 1.6, 1.2] + 2.)) / 2
# ---- small modelling kit -----------------------------------------------------
class K_:
    """thin wrapper: every call adds one part to the Geo"""
    def __init__(s, g, bone='weapon'): s.g, s.b = g, bone
    def put(s, VF, m, bias=0., part=None):
        V = np.asarray(VF[0], float); F = VF[1]; m = list(m) if isinstance(m, (list, tuple, np.ndarray)) else [m] * len(F); b = np.broadcast_to(np.asarray(bias, float), (len(F),)).copy()
        c = np.array([V[list(f)].mean(0) for f in F])                     # wear: broad soft blotches, brass and copper dulled
        b += [WEAR.get(q, 0) * WEARK[0] * n + DULL.get(q, 0) for q, n in zip(m, blotch(c))]
        return s.g.add(s.b, V, F, m, list(b), part)
    def rod(s, pts, r, m, bias=0., n=8, closed=False, squash=1., part=None): return s.put(tube(np.array(pts, float), r, n, closed, squash), m, bias, part)
    def box(s, c, h, bev, m, bias=0., R=None, part=None):
        V, F = bevel_box(c, h, bev)
        if R is not None: V = (V - c) @ np.asarray(R).T + c
        return s.put((V, F), m, bias, part)
    def ball(s, c, r, m, bias=0., nu=8, nv=12, part=None): return s.put(sphere(c, r, nu, nv), m, bias, part)
    def lathe(s, prof, m, bias=0., cy=0., cz=0., n=14, caps=(True, True), part=None, sq=1.):
        """profile [(x, r)] turned about the X axis through (cy, cz)"""
        t = np.arange(n) * 2 * pi / n
        return s.put(loft([np.stack([np.full(n, x), cy + r * np.cos(t), cz + sq * r * np.sin(t)], 1) for x, r in prof], caps), m, bias, part)
    def stock(s, secs, m, bias=0., e=.6, n=16, part=None):
        """[(x, half width, z low, z high)]: rounded gun / crossbow stock"""
        t = np.linspace(0, 2 * pi, n, endpoint=False); c, q = np.cos(t), np.sin(t)
        if m == OAK:                                                      # dense rings carry the grain
            A = np.array(secs, float); xs = np.unique(np.r_[A[:, 0], np.arange(A[0, 0], A[-1, 0], 1.6)]); secs = np.column_stack([xs] + [np.interp(xs, A[:, 0], A[:, j]) for j in (1, 2, 3)]); g = np.random.RandomState(len(xs)).rand(n) * .16 - .08
            bias = np.r_[np.tile(g, len(xs) - 1) + bias + .05 * np.sin(np.repeat(np.arange(len(xs) - 1), n) * .9 + np.tile(np.arange(n), len(xs) - 1) * 2.1), np.full(2 * n, bias)]
        return s.put(loft([np.stack([np.full(n, x), y * np.sign(c) * np.abs(c) ** e, (a + b) / 2 + (b - a) / 2 * np.sign(q) * np.abs(q) ** e], 1) for x, y, a, b in secs]), m, bias, part)
    def slab(s, poly, t, m, bias=0., R=None, o=(0, 0, 0), bev=0., part=None, rim=None):
        """extruded outline (u, v) of half thickness t; optional chamfer; rim = own material for the edge faces"""
        P = np.array(poly, float); n = len(P)
        if bev:
            d = np.roll(P, -1, 0) - np.roll(P, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True); ar = np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
            Q = P + np.stack([-d[:, 1], d[:, 0]], 1) * bev * np.sign(ar)
        else: Q = P
        L = [(Q, -t), (P, -t + bev * .8), (P, t - bev * .8), (Q, t)] if bev else [(P, -t), (P, t)]
        V = np.concatenate([np.column_stack([p, np.full(n, z)]) for p, z in L]); F = grid_faces(len(L), n, True); mm = [rim if rim is not None else m] * len(F); F = F + [tuple(range(n))[::-1], tuple(range(n * (len(L) - 1), n * len(L)))]; mm += [m, m]
        if R is not None: V = V @ np.asarray(R).T
        return s.put((V + np.asarray(o, float), F), mm, bias, part)
    def wrap(s, x0, x1, step, r, m, bias=0., tilt=.5, cz=0., w=.55):
        for i, x in enumerate(np.arange(x0, x1 + 1e-6, step)):
            t = np.arange(10) * 2 * pi / 10; P = np.stack([x + tilt * np.sin(t), r * np.cos(t), cz + r * np.sin(t)], 1); s.rod(P, w, m, bias + (.06 if i % 2 else -.06), 5, True)
    def prod(s, xb, zb, span, sweep, w, h, m, bias=0., rec=0., n=21, p=1.7, wt=.45):
        """bow lath across Y through (xb, 0, zb); returns the two tips. w = depth along X, h = height, rec = recurve of the ends"""
        R = []; u = np.linspace(-1, 1, n)
        f = lambda t: np.array([xb - sweep * abs(t) ** p + rec * max(0, abs(t) - .72) / .28, span * t, zb])
        for t in u:
            c = f(t); d = f(min(1, t + .02)) - f(max(-1, t - .02)); d /= np.linalg.norm(d); o = np.array([d[1], -d[0], 0]); k = 1 - (1 - wt) * abs(t) ** 1.3; a, b = w * k, h * k
            R.append(np.array([c + o * a + [0, 0, b * .5], c + o * a * .5 + [0, 0, b], c - o * a * .5 + [0, 0, b], c - o * a + [0, 0, b * .5], c - o * a - [0, 0, b * .5], c - o * a * .5 - [0, 0, b], c + o * a * .5 - [0, 0, b], c + o * a - [0, 0, b * .5]]))
        s.put(loft(R), m, bias); return f(-1.), f(1.)
    def string(s, tips, nut, r=.55, m=CORD):
        a, b = tips; k = np.asarray(nut, float); s.rod([a, k + [0, -.6, 0], k, k + [0, .6, 0], b], r, m, .1, 5)
        for q in (a, b): s.ball(q, .95, m, .0, 5, 6)
    def bolt(s, x0, x1, z, head=IRON, r=.6, fl=True):
        s.rod([(x0, 0, z), (x1 - 3, 0, z)], r, OAK, .18, 6); s.lathe([(x1 - 3.6, .5), (x1 - 3, 1.25), (x1, .1)], head, .25, 0, z, 6)
        if fl:
            for q in (0, 1): s.slab([(x0, -1.5), (x0 + 4, -.4), (x0 + 4, .4), (x0, 1.5)], .15, CORD, .1, R=np.array([[1, 0, 0], [0, q, 1 - q], [0, 1 - q, -q]]), o=(0, 0, z))
    def blade(s, xs, yp, yn, t, flat, ep, en, ful=.25, bev=.42, bias=(.10, -.06, -.20)):
        """double wedge blade from edge curves yp(x) > yn(x); ep / en = material of the +Y / -Y edge facets, flat = middle"""
        R = []
        for i, x in enumerate(xs):
            a, b, k = yp[i], yn[i], t[i]; h = (a - b) / 2; c = (a + b) / 2; e = h * bev
            R.append([(x, a, 0), (x, a - e, k), (x, c, k * (1 - ful)), (x, b + e, k), (x, b, 0), (x, b + e, -k), (x, c, -k * (1 - ful)), (x, a - e, -k)])
        V, F = loft([np.array(r) for r in R]); N = len(xs) - 1; seg = [ep, flat, flat, en, en, flat, flat, ep]; bs = [bias[0], bias[1] + .05, bias[1], bias[2], bias[2], bias[1], bias[1] + .05, bias[0]]
        flat_ = lambda q, i: q[i] if isinstance(q, (list, tuple, np.ndarray)) else q
        m = [flat_(seg[j], i) for i in range(N) for j in range(8)] + [flat_(ep, 0)] * 8 + [flat_(ep, -1)] * 8; b = [bs[j] for i in range(N) for j in range(8)] + [0] * 16
        return s.put((V, F), m, b)
    def lever(s, x0=3., x1=-9., z=-2.0, d=2.6, r=.55, m=IRON): s.rod([(x0, 0, z + .6), (x0 - 1.5, 0, z - d * .7), (x0 - 5, 0, z - d), (x1, 0, z - d * .75)], r, m, .15, 6)

def notch(xs, y, cuts):
    y = np.array(y, float)
    for c, w, d in cuts: y = y - d * np.clip(1 - np.abs(xs - c) / w, 0, 1)
    return y
def jag(n, a, seed): return (np.random.RandomState(seed).rand(n) - .5) * 2 * a

# ---- one-handed --------------------------------------------------------------
def rust_blade(k):
    xs = np.r_[np.arange(5., 40.5, .75), 41.2, 42.6, 44.2]; w = np.interp(xs, [5, 30, 40, 41.2, 42.6, 44.2], [3.3, 2.95, 2.5, 2.1, 1.4, .5])
    yp = notch(xs, w, [(15.5, 1.3, 1.0), (24.2, 2.2, 2.1), (33.5, 1.2, 1.0)]) + jag(len(xs), .10, 1); yn = -notch(xs, w, [(19.5, 1.5, 1.2), (29.6, 1.3, .9), (38.2, 1.8, 1.4)]) - jag(len(xs), .10, 2)
    yn[-3:] = [-1.9, -1.2, .1]                                                           # snapped, re-ground point
    pat = lambda a, b, h: [RUST if sin(x / a + b) + .6 * sin(x / a * 2.3 + 2 * b) > h else STEELD for x in xs]; f = pat(2.7, .4, -.35); e = pat(2.1, 2.0, .15); e2 = pat(2.4, 4.0, .1)
    k.blade(xs, yp, yn, np.interp(xs, [5, 40, 44.2], [1.05, .85, .25]), f, e, e2, .35, .40, (.34, .20, .14))
    k.rod([(4.9, -8.2, 0), (4.5, -5, 0), (4.4, 0, 0), (4.5, 5, 0), (5.4, 7.6, 0)], [1.3, 1.1, 1.35, 1.1, 1.45], IRON, .22, 7); k.box((4.4, 0, 0), (1.2, 2.0, 1.5), .4, RUST, .08)
    k.rod([(-6.4, 0, 0), (4, 0, 0)], 1.2, LEATHER, 0, 8); k.wrap(-6, 3.6, 1.35, 1.25, LEATHER, .10, .5)
    k.lathe([(-9.4, 1.2), (-9.0, 2.0), (-7.4, 2.0), (-6.8, 1.0)], IRON, .06, 0, 0, 10); k.ball((-8.2, 0, 0), (1.0, 1.0, 2.15), RUST, .05, 6, 8)
def spark_cutter(k):
    xs = np.r_[np.arange(4.8, 36, 1.2), 36, 37.6, 39.2, 40.6, 41.6]; yp = np.interp(xs, [4.8, 9, 20, 30, 34, 36, 37.6, 39.2, 40.6, 41.6], [2.4, 3.0, 5.2, 7.6, 8.1, 7.7, 6.4, 4.4, 1.8, -.6])
    yn = np.interp(xs, [4.8, 20, 32, 34, 38, 41.6], [-1.9, -2.2, -2.6, -2.4, -1.6, -1.3]); th = np.interp(xs, [4.8, 36, 41.6], [1.2, 1.0, .3])
    R = []                                                                              # single edged: thick back, long flat, glowing bevel
    for x, a, b, t in zip(xs, yp, yn, th): e = max(.25, min(2.5, (a - b) * .34)); c = b + (a - b) * .30; R.append([(x, a, 0), (x, a - e, t * .62), (x, c + .5, t * .8), (x, c, t), (x, b, t * .85), (x, b, -t * .85), (x, c, -t), (x, c + .5, -t * .8), (x, a - e, -t * .62)])
    V, F = loft([np.array(r) for r in R]); seg = [EMBER, IRON, IRON, IRON, IRON, IRON, IRON, IRON, EMBER]; bs = [.10, .06, -.06, .24, .16, .24, -.06, .06, .06]; N = len(xs) - 1
    gl = np.interp(xs[:-1], [5, 12, 30, 41], [-.30, -.12, -.04, .02])
    k.put((V, F), [IRON if (seg[j] == EMBER and xs[i] < 8) else seg[j] for i in range(N) for j in range(9)] + [IRON] * 18, [bs[j] + (gl[i] if seg[j] == EMBER else 0) for i in range(N) for j in range(9)] + [0] * 18)
    for x in (11, 16.5, 22, 27.5): 
        for z in (1, -1): k.box((x, -.6 - x * .012, z * 1.05), (.75, .75, .18), .1, EMBER, -.10)        # fire-steel studs
    k.rod([(7.4, 6.6, 0), (5.4, 5.4, 0), (4.4, 2.4, 0), (4.3, -1.6, 0), (3.2, -4.6, 0), (1.6, -5.6, 0)], [1.4, 1.1, 1.2, 1.25, 1.1, 1.4], COPPER, .04, 8)
    k.rod([(-6.5, .6, 0), (-2, 0, 0), (4, 0, 0)], [1.35, 1.2, 1.3], LEATHER, 0, 8); k.wrap(-5.4, 3.4, 1.6, 1.3, LEATHER, .08, .4)
    k.rod([(-6.0, .5, 0), (-8.4, 1.2, 0), (-9.6, 3.4, 0)], [1.5, 1.8, .9], COPPER, .04, 8)
def melee_sword(k):
    xs = np.r_[np.arange(5.4, 44, 2.), 44, 46.5, 49.2]; w = np.interp(xs, [5.4, 10, 40, 44, 46.5, 49.2], [2.3, 2.1, 1.75, 1.45, .9, .1]); k.blade(xs, w, -w, np.interp(xs, [5, 44, 49.2], [.95, .75, .15]), STEEL, BLADE, BLADE, .45, .50, (.0, -.40, -.24))
    P = [(-.9, .8), (.9, -.8)]
    for i, x in enumerate(np.arange(9.5, 41, 3.9)):                                      # etched runes: stave + branch
        for z in (1, -1):
            k.box((x, 0, z * .80), (1.35, .48, .18), .08, FROST, .04); sg = 1 if i % 2 else -1; k.box((x + .6 * sg, .55 * sg, z * .84), (.45, .9, .16), .08, FROST, -.06)
    k.rod([(2.4, 8.4, 0), (3.6, 6.8, 0), (4.6, 3.4, 0), (4.8, 0, 0), (4.6, -3.4, 0), (3.6, -6.8, 0), (2.4, -8.4, 0)], [1.25, .85, .95, 1.35, .95, .85, 1.25], STEEL, .16, 8)
    k.box((4.8, 0, 0), (1.0, 1.0, 1.75), .4, FROST, -.05, R=rot('z', pi / 4))
    k.rod([(-7, 0, 0), (0, 0, 0), (4.2, 0, 0)], [1.0, 1.2, 1.1], CAPEIN, .10, 8); k.wrap(-6.4, 3.4, 1.9, 1.15, STEELD, .30, .7, w=.32)
    k.lathe([(-11.2, .1), (-9.4, 1.9), (-7.6, .9), (-6.8, 1.2)], STEEL, .12, 0, 0, 6); k.ball((-9.3, 0, 0), (.8, .8, 2.0), FROST, .05, 5, 6)

# ---- two-handed --------------------------------------------------------------
def melee_axe(k):
    k.rod([(-13, 0, 0), (0, 0, 0), (20, .0, 0), (44.5, 0, 0)], [1.5, 1.4, 1.35, 1.35], OAK, .04, 8); k.wrap(-11, -4.5, 1.3, 1.5, LEATHER, .06, .3); k.wrap(5, 15.5, 1.3, 1.5, LEATHER, .06, .3)
    k.lathe([(-15, .7), (-14.4, 1.9), (-12.8, 1.9), (-12.2, 1.5)], IRON, .06, 0, 0, 10)
    c = 36.5; n = 13; u = np.linspace(-1, 1, n)
    for s in (1, -1):                                                                    # crescent bit: thin neck, long flaring beard
        inn = np.stack([c + 3.4 * u, np.full(n, s * 1.2)], 1); ed_ = .55 * np.sin(np.arange(n) * 2.9 + s) * (np.abs(u) < .95); mid = np.stack([c + u * 4.6 + np.sign(u) * 1.2 * np.abs(u) ** 3, s * (6.2 - 1.3 * u ** 2)], 1); bv = np.stack([c - .3 + u * 8.4, s * (9.0 - 1.6 * np.abs(u) ** 2.2)], 1); ed = np.stack([c - .3 + u * 10.2, s * (12.2 - 3.0 * np.abs(u) ** 2.1 - np.clip(ed_, 0, 1) * 1.3)], 1)
        G = [np.column_stack([p, np.full(n, z)]) for p, z in ((inn, 1.7), (mid, 1.15), (bv, .85), (ed, .02))]; H = [q * [1, 1, -1] for q in G]
        V = np.concatenate(G + H[::-1]); F = grid_faces(8, n, False); m = [(IRON, IRON, BLADE, BLADE, BLADE, IRON, IRON)[i // (n - 1)] for i in range(len(F))]; b = [(.06, -.04, .0, 0, -.06, -.04, .06)[i // (n - 1)] for i in range(len(F))]
        F += [tuple(i * n for i in range(8)), tuple(i * n + n - 1 for i in range(8))[::-1]]; m += [IRON] * 2; b += [.1] * 2; k.put((V, F), m, b)
        for x in (-1.6, 1.6): k.ball((c + x, s * 3.6, 1.35), .7, GOLD, .1, 5, 6); k.ball((c + x, s * 3.6, -1.35), .7, GOLD, .1, 5, 6)
    k.box((c, 0, 0), (4.4, 1.9, 2.2), .5, IRON, .08); 
    for x in (c - 5.2, c + 4.8): k.lathe([(x - .7, 2.0), (x + .7, 2.0)], GOLD, -.02, 0, 0, 10)
    for s in (1, -1): k.box((26.5, 0, s * 1.45), (5.4, .75, .3), .15, IRON, .12)             # langets
    k.lathe([(43.6, 1.7), (45, 1.6), (50.5, .1)], IRON, .18, 0, 0, 6)
def breaker_hammer(k):
    k.rod([(-12, 0, 0), (0, 0, 0), (34, 0, 0)], [1.7, 1.55, 1.6], OAK, .02, 8); k.wrap(-10.5, -4.5, 1.35, 1.65, CORD, -.12, .2); k.wrap(5, 17, 1.35, 1.65, CORD, -.12, .2)
    k.lathe([(-14, 1.4), (-13.4, 2.3), (-11.6, 2.3), (-11, 1.7)], IRON, .04, 0, 0, 10)
    c = np.array([32.5, 0.]); hz = 3.3
    def arc(r0, r1, a0, a1, h, m, b, j=0., n=26, sd=3):                                  # broken rim: square section swept on an arc
        A = np.radians(np.linspace(a0, a1, n)); q = np.random.RandomState(sd).rand(n, 2) * j; R = []
        for i, a in enumerate(A): d = np.array([cos(a), sin(a)]); i0, i1 = c + d * r0, c + d * (r1 - q[i, 0]); bv = .55; im, ix = c + d * (r0 + bv), c + d * (r1 - q[i, 0] - bv); R.append([(*i0, -h + bv), (*im, -h), (*ix, -h), (*i1, -h + bv), (*i1, h - bv), (*ix, h), (*im, h), (*i0, h - bv)])
        V, F = loft([np.array(r) for r in R]); k.put((V, F), m, b)
    arc(7.9, 12.8, -128, 112, hz, IRON, .17, .35); arc(9.6, 11.3, -122, 106, hz + .5, RUST, .16, .0, sd=5)
    for a in (-112, -78, -44, -10, 24, 58, 92):                                          # sluice cogs = striking teeth
        q = radians(a); k.box((c[0] + 13.6 * cos(q), 13.6 * sin(q), 0), (1.7, 1.7, hz * .85), .45, IRON, .26, R=rot('z', q))
    for a, L, m in ((-90, 9.4, IRON), (0, 9.4, IRON), (90, 9.4, IRON), (180 - 35, 6.6, RUST)):   # spokes, one snapped short
        q = radians(a); d = np.array([cos(q), sin(q), 0]); k.rod([np.r_[c, 0] + d * 2, np.r_[c, 0] + d * L], [1.7, 1.45 if L > 8 else .7], m, .16, 7)
    k.slab([(c[0] + 8.6 * cos(radians(a)) + dx, 8.6 * sin(radians(a)) + dy) for a, dx, dy in ((-128, 0, 0), (-134, -1.5, -1), (-131, -3.5, -2.5), (-126, -3, -3.6), (-122, -1.8, -4), (-120, 0, -3))], hz * .8, RUST, .0)       # torn stub
    k.lathe([(-hz - 1.0, 2.6), (-hz, 3.9), (hz, 3.9), (hz + 1.0, 2.6)], IRON, .1, 0, 0, 12); g = k.g; V = g.v[-1]; g.v[-1] = np.stack([c[0] + V[:, 1], V[:, 2], V[:, 0]], 1)   # hub, axis along Z
    k.ball((c[0], 0, hz + 1.1), (1.5, 1.5, .8), GOLD, .1, 5, 8); k.ball((c[0], 0, -hz - 1.1), (1.5, 1.5, .8), GOLD, .1, 5, 8)
    for x in (21, 24.5): k.lathe([(x - .9, 2.4), (x + .9, 2.4)], IRON, .12, 0, 0, 10)
    for s in (1, -1): k.rod([(20, 0, s * 1.9), (26, 0, s * 2.3), (c[0] - 2, 0, s * 3.7)], [.8, .8, .8], IRON, .16, 6)    # straps from haft to hub

# ---- shooting weapons ----------------------------------------------------------
Z0 = 3.8                                   # bore / bolt line above the grip
def pipe_rifle(k):
    k.stock([(-16, 1.9, -3.4, 2.4), (-14, 1.9, -3.0, 2.2), (-9, 1.7, -2.2, 2.0), (-4, 1.6, -1.9, 1.9), (3, 1.7, -1.8, 1.9), (9, 2.0, -1.9, 2.2), (22, 1.9, -1.7, 2.2), (28.5, 1.8, -1.4, 2.2), (30, 1.3, -.8, 2.0)], OAK, .06)
    k.stock([(-16.8, 2.0, -3.6, 2.6), (-15.3, 2.2, -3.6, 2.6)], IRON, .04)
    k.rod([(4, 0, Z0), (33.5, 0, Z0)], 1.45, COPPER, .02, 10)                                 # the tube rail, clamped with gate rings
    for x in (5, 11.5, 19.5, 33): k.lathe([(x - .9, 2.0), (x + .9, 2.0)], COPPER, .16, 0, Z0, 10)
    k.lathe([(33.6, 1.0), (33.7, .1)], SLIT, 0, 0, Z0, 8)
    k.rod([(12, -1.4, 3), (12, -4.4, 3)], .55, IRON, .1, 6); a = np.arange(12) * 2 * pi / 12; k.rod(np.stack([12 + 2.6 * np.cos(a), np.full(12, -4.6), 3 + 2.6 * np.sin(a)], 1), .55, COPPER, .15, 6, True)     # valve wheel
    for q in (0, pi / 2): k.rod([(12 - 2.4 * cos(q), -4.6, 3 - 2.4 * sin(q)), (12 + 2.4 * cos(q), -4.6, 3 + 2.4 * sin(q))], .4, IRON, .1, 5)
    t = k.prod(27, 1.8, 14, 6.0, 1.35, 1.5, IRON, .10); k.box((27, 0, 1.6), (2.0, 2.5, 2.2), .5, CORD, -.10); k.string(t, (8.6, 0, Z0 + 1.9)); k.box((8, 0, Z0 + 1.7), (1.2, 1.0, 1.0), .3, IRON, .1); k.lever()
def ranged_pistol(k):
    k.stock([(-8.6, 1.5, -3.2, .8), (-7.0, 1.6, -2.9, 1.0), (-3.5, 1.5, -1.9, 1.5), (2, 1.5, -1.6, 2.2), (9, 1.6, -1.5, 2.6), (22, 1.5, -1.2, 2.6), (24.6, 1.1, -.4, 2.4)], OAK, .08)
    k.stock([(-9.6, 1.3, -3.4, .9), (-8.0, 1.85, -3.5, 1.2)], GOLD, .0)
    t = k.prod(22.8, 2.6, 10.6, 4.4, 1.1, 1.2, STEEL, .16, 1.4); k.box((22.8, 0, 2.2), (1.4, 1.9, 1.6), .4, GOLD, 0); k.string(t, (6.4, 0, 3.6), .5); k.box((6, 0, 3.2), (1.0, .9, .9), .3, STEEL, .1)
    k.bolt(7.2, 28.4, 3.4, STEEL, .5); k.lever(3, -5, -1.6, 2.0, .45); k.ball((0, -1.5, .6), .5, GOLD, .1, 5, 6)
def ranged_smg(k):
    k.stock([(-13, 1.5, -3.0, 1.2), (-11.5, 1.8, -3.2, 1.4), (-4, 1.6, -1.8, 1.6), (4, 1.8, -1.8, 1.8), (22, 1.8, -1.6, 1.8), (26, 1.2, -.8, 1.6)], OAK, -.02)
    k.box((11.5, 0, 7.4), (8.2, 2.0, 4.6), .35, OAK, .14); k.box((11.5, 0, 12.4), (8.8, 2.5, .8), .3, OAK, -.12)               # magazine with lid
    for x in (5.0, 18.0): k.box((x, 0, 7.2), (.75, 2.35, 5.0), .2, IRON, .08)
    for z in (4.9, 6.9, 8.9, 10.7): k.box((11.5, 0, z), (5.4, 2.12, .32), .1, LEATHER, -.22)                              # slots that show the stacked bolts
    for z in (5.9, 7.9, 9.8): k.ball((19.9, 0, z), (.5, .7, .7), CORD, .1, 5, 6)
    k.rod([(-1.6, 2.2, 9.6), (4, 2.4, 6.0), (6, 2.4, 2.2)], .6, IRON, .15, 6); k.rod([(-1.6, -2.2, 9.6), (4, -2.4, 6.0), (6, -2.4, 2.2)], .6, IRON, .15, 6); k.rod([(-1.6, -2.8, 9.6), (-1.6, 2.8, 9.6)], .85, OAK, .15, 7)   # cocking lever
    t = k.prod(24.5, 1.6, 12.5, 4.0, 1.15, 1.3, OAK, .20, 2.6); k.wrap(23.6, 25.4, .9, 2.0, CORD, .0, .1, 1.2); k.string(t, (13, 0, 2.6), .5); k.lathe([(27, .9), (30.5, .1)], IRON, .2, 0, 2.6, 6)
def ranged_shotgun(k):
    k.stock([(-17, 1.5, -2.6, 1.4), (-15.6, 1.9, -3.0, 1.8), (-6, 1.6, -2.0, 1.5), (2, 1.8, -1.8, 1.8), (8, 2.9, -1.9, 2.2), (17, 3.2, -1.7, 1.8), (19, 2.6, -1.0, 1.4)], OAK, .04)
    k.stock([(-17.6, 1.5, -2.7, 1.5), (-16.4, 2.05, -3.2, 2.0)], IRON, .04)
    for s in (1, -1):                                                                    # twin cast tubes
        k.lathe([(4.6, 1.4), (5.2, 2.5), (8, 3.0), (9, 2.55), (15, 2.45), (24, 2.5), (25, 3.2), (27.6, 3.35), (28, 2.9)], IRON, .06, s * 2.75, 4.0, 14, (True, False)); k.lathe([(27.9, 2.2), (27.95, .1)], SLIT, 0, s * 2.75, 4.0, 12, (False, True)); k.lathe([(28, 3.0), (27.7, 2.0)], IRON, .22, s * 2.75, 4.0, 12, (False, False))
        for x in (12.5, 19.5): k.lathe([(x - .8, 2.95), (x + .8, 2.95)], RUST, .10, s * 2.75, 4.0, 14)
        k.ball((7.0, s * 2.75, 7.0), (.8, .8, .5), EMBER, .1, 5, 6)
    for x in (12.5, 19.5): k.box((x, 0, 1.6), (.9, 4.6, 2.6), .4, IRON, .02)
    k.rod([(-2, 0, 1.6), (-1.0, 0, 6.0), (3.0, 0, 8.6), (6.4, 0, 8.2)], [.7, .6, .6, .8], IRON, .15, 6); k.rod([(5.6, 0, 8.4), (7.2, 0, 7.6)], .8, EMBER, .15, 6); k.rod([(-2, 1.2, 1.4), (-5, 2.6, -2), (-9, 2.4, -4.4), (-12, 2.0, -3.2)], .5, CORD, .0, 5); k.lever(2, -7, -1.8, 2.2)
def ranged_revolver(k):
    k.stock([(-15, 1.7, -3.6, .9), (-13.4, 1.8, -3.4, 1.0), (-8, 1.6, -2.5, 1.5), (-3, 1.5, -1.9, 1.8), (3, 1.7, -2.0, 1.4), (6, 1.9, -2.4, -.6), (14, 1.9, -2.4, -.2), (15, 1.8, -2.2, 2.0), (25, 1.5, -.8, 2.2), (26.5, 1.0, .2, 2.2)], OAK, .05)
    k.stock([(-15.8, 1.6, -3.7, 1.0), (-14.4, 2.0, -3.8, 1.3)], GOLD, -.02)
    cz = 4.6; k.lathe([(4.4, 2.4), (4.6, 3.4), (12.8, 3.4), (13, 2.4)], IRON, -.10, 0, cz, 12)                                  # six-chamber wheel
    for i in range(6):
        a = pi / 6 + i * pi / 3; y, z = 3.5 * cos(a), cz + 3.5 * sin(a); k.lathe([(4.2, 1.2), (4.8, 1.9), (12.8, 1.9), (13.4, 1.5)], IRON, .14, y, z, 9); k.lathe([(13.45, 1.0), (13.5, .1)], SLIT, 0, y, z, 7); k.ball((6.0, 5.2 * cos(a), cz + 5.2 * sin(a)), .55, GOLD, .15, 5, 6)
    k.lathe([(8.2, 5.75), (9.4, 5.75)], GOLD, -.02, 0, cz, 18)
    k.box((2.8, 0, 4.0), (1.3, 1.9, 3.6), .5, GOLD, -.05)
    B = cz + 2.6; k.rod([(14.0, 0, B), (30.5, 0, B)], [2.2, 1.8], IRON, .12, 8); k.lathe([(28.6, 1.8), (30.4, 2.9), (32, 3.1), (32.2, 2.2)], IRON, .26, 0, B, 10); k.lathe([(27.4, 2.25), (28.6, 2.25)], GOLD, .06, 0, B, 10); k.lathe([(32.25, 1.6), (32.3, .1)], SLIT, 0, 0, B, 8)
    for x in (17, 24): k.box((x, 0, 4.4), (.8, 1.7, 3.6), .4, GOLD, 0)
    k.box((14.6, 0, 4.2), (.9, 1.5, 4.4), .4, IRON, .1)
    k.rod([(1.4, -1.6, 2.6), (0, -1.8, 7.6), (2.6, -1.4, 10.8), (5.2, -.6, 10.6)], [.8, .65, .6, .7], IRON, .2, 6); k.rod([(4.8, -.6, 10.7), (6.4, -.2, 9.9)], .8, EMBER, .15, 6); k.rod([(4.4, -.7, 11), (1, 0, 13), (-2.5, 1, 9), (-4, 1.6, 4), (-6, 1.8, -.5)], .45, CORD, .0, 5); k.lever(2.4, -5, -1.8, 2.0, .45)
def ranged_crossbow(k):
    k.stock([(-18, 2.3, -3.6, 3.0), (-16, 2.3, -3.4, 3.0), (-9, 2.2, -2.8, 3.0), (-4, 1.7, -2.0, 2.4), (3, 1.9, -2.0, 2.4), (9, 2.5, -2.3, 2.8), (25, 2.4, -2.1, 2.8), (31, 2.0, -1.4, 2.6)], OAK, -.06)
    for x in (10.5, 20.5): k.stock([(x - .9, 2.75, -2.6, 3.1), (x + .9, 2.75, -2.6, 3.1)], IRON, .06)
    t = k.prod(29, 1.4, 18.5, 8.5, 2.0, 1.9, STEEL, .10, 0, 25, 1.8, .5); k.box((29, 0, 1.2), (2.6, 3.4, 2.7), .7, IRON, .10); k.string(t, (6.4, 0, Z0 + .6), .75)
    for y in (2.6, -2.6): k.rod([(27, y * 1.1, 1.2), (30.5, y * .9, 1.2)], 1.0, CORD, -.05, 6)
    a = np.linspace(-1.75, 1.75, 11); k.rod(np.stack([32.6 + 4.6 * np.cos(a), 3.9 * np.sin(a), np.full(11, .8)], 1), .95, IRON, .12, 7)          # stirrup
    k.box((6, 0, Z0 + .3), (1.4, 1.3, 1.5), .4, IRON, .14); k.bolt(7.4, 36.5, Z0 + .3, BLADE, .85)
    k.rod([(-13, -6.4, 4.8), (-13, 6.4, 4.8)], 1.5, OAK, .10, 8)  # windlass: drum, cranks, twin ropes
    for y in (-3.4, 3.4): k.slab([(-15.4, 1.6), (-10.6, 1.6), (-11.6, 7.0), (-14.4, 7.0)], .5, IRON, .08, R=np.array([[1, 0, 0], [0, 0, 1], [0, 1, 0]]), o=(0, y, 0)); k.rod([(-12.6, y * .5, 5.6), (-3, y * .55, 5.4), (6, y * .3, 4.8)], .6, CORD, .05, 5)
    for s in (1, -1): k.rod([(-13, s * 6.2, 4.8), (-13 + 3.6 * s, s * 6.6, 4.8 + 3.6)], .75, IRON, .15, 6); k.rod([(-13 + 3.6 * s, s * 6.2, 8.4), (-13 + 3.6 * s, s * 10.0, 8.4)], 1.0, OAK, .18, 7)
    k.lever(3, -9, -2.2, 2.8, .65)
def coil_launcher(k):
    k.stock([(-16, 1.9, -3.8, 1.6), (-14.4, 1.9, -3.5, 1.7), (-8, 1.7, -2.4, 2.0), (-3, 1.6, -1.9, 2.2), (4, 1.9, -1.9, 2.6), (13, 2.0, -1.8, 2.4), (24, 1.6, -1.2, 2.0), (26, 1.0, -.4, 1.8)], OAK, -.04)
    k.stock([(-16.8, 1.8, -3.9, 1.7), (-15.4, 2.2, -4.0, 1.9)], COPPER, .04)
    B = 5.0; k.lathe([(3, 1.6), (3.6, 2.5), (9, 2.5), (10, 1.6), (44, 1.35)], IRON, .06, 0, B, 12); k.lathe([(43.4, 1.5), (44.4, 2.7), (46, 2.9), (46.2, 1.8)], COPPER, .12, 0, B, 12); k.lathe([(46.25, 1.7), (46.3, .1)], TEAL, .25, 0, B, 10)
    for i, x in enumerate((13, 18.6, 24.2, 29.8, 35.4, 40.8)):                          # hammered copper turns; teal arcs sit between them
        a = np.arange(14) * 2 * pi / 14; k.rod(np.stack([x + .35 * np.sin(a), 2.85 * np.cos(a), B + 2.85 * np.sin(a)], 1), 1.05, COPPER, .10 - .03 * (i % 2), 7, True)
        if i < 5: k.lathe([(x + 1.2, 1.7), (x + 1.9, 2.35), (x + 3.7, 2.35), (x + 4.4, 1.7)], TEAL, -.02 + .05 * i, 0, B, 10)
    k.ball((6.2, 0, B + 3.8), (3.0, 2.7, 3.0), TEAL, .02, 8, 10); 
    for a in range(4): q = a * pi / 2 + .6; k.rod([(6.2 + 2.6 * cos(q), 2.3 * sin(q), B + 1.6), (6.2 + 2.7 * cos(q), 2.4 * sin(q), B + 4), (6.2, 0, B + 6.4)], .4, COPPER, .15, 5)
    k.ball((6.2, 0, B + 6.6), .8, COPPER, .15, 5, 6); k.rod([(6, 2.0, B + 1.5), (9.5, 3.4, B - .5), (13, 2.8, B)], .55, COPPER, .1, 6); k.box((25, 0, 2.6), (.8, 1.6, 2.6), .4, IRON, .1); k.lever(3, -6, -1.8, 2.2)
def acid_sprayer(k):
    k.stock([(-13, 1.8, -3.2, .9), (-11.4, 1.8, -3.0, 1.1), (-5, 1.6, -2.4, 1.6), (3, 1.7, -1.8, 1.8), (12, 1.9, -1.8, 2.0), (20, 1.5, -1.2, 1.6), (21.5, 1.0, -.6, 1.4)], OAK, .02); k.stock([(-13.8, 1.7, -3.3, .9), (-12.4, 2.05, -3.5, 1.3)], GOLD, -.02)
    c = (5.5, 0, 10.5)                                                                 # glass flask in a brass cage
    k.ball(c, 6.2, GLASS, .02, 12, 18); V, F = sphere((0, 0, 0), 6.28, 14, 18); keep = V[:, 2] < 2.4; F = [f for f in F if all(keep[list(f)])]; k.put((V + c, F), ACID, .06)
    for q in ((3.6, -5.1, 8.4), (7.4, -5.4, 9.3), (5.0, -5.4, 6.8)): k.ball(q, .75, ACID, .5, 5, 6)
    k.lathe([(-1, 1.9), (1.2, 1.7), (1.4, 2.3), (2.4, 2.3)], GOLD, .06, 0, 0, 10); V = k.g.v[-1]; k.g.v[-1] = np.stack([c[0] + V[:, 1], V[:, 2], 16.3 + V[:, 0]], 1); k.ball((c[0], 0, 19.5), (1.3, 1.3, 1.1), CORD, .1, 6, 8)
    a = np.arange(18) * 2 * pi / 18
    for q in (0.6, 2.17): k.rod(np.stack([c[0] + 6.4 * np.cos(a) * cos(q), 6.4 * np.cos(a) * sin(q), c[2] + 6.4 * np.sin(a)], 1), .5, GOLD, .08, 5, True)
    k.lathe([(-.6, 3.0), (1.0, 4.0), (1.8, 3.4)], GOLD, -.02, 0, 0, 12); V = k.g.v[-1]; k.g.v[-1] = np.stack([c[0] + V[:, 1], V[:, 2], 3.0 + V[:, 0]], 1)
    k.lathe([(8, 2.0), (12, 2.3), (13, 1.6), (22, 1.35), (29, 1.0), (30, 1.2), (33.5, 2.7), (34, 2.5)], GOLD, .04, 0, Z0 + .2, 12); k.lathe([(34.05, 1.9), (34.1, .1)], ACID, .2, 0, Z0 + .2, 10)
    for x in (15.5, 20.5, 26): k.lathe([(x - .6, 2.0), (x + .6, 2.0)], GOLD, .18, 0, Z0 + .2, 10)
    k.rod([(33, 0, 1.6), (33.4, 0, -.6)], [.8, .5], ACID, .2, 6); k.ball((33.5, 0, -2.2), (.8, .8, 1.2), ACID, .25, 6, 7)
    k.rod([(-1, -1.7, 2), (-1.6, -2.6, 6), (1, -3, 8.4)], .55, IRON, .1, 5); k.lever(3, -6, -1.8, 2.2)
def ranged_explosive(k):
    k.stock([(-16, 2.0, -3.6, 1.7), (-14.4, 2.0, -3.4, 1.8), (-8, 1.8, -2.5, 1.8), (-3, 1.6, -2.0, 1.8), (4, 2.0, -2.0, 2.4), (12, 2.5, -2.0, 2.2), (18, 2.1, -1.6, 1.4), (19.6, 1.4, -.9, 1.0)], OAK, .02); k.stock([(-16.8, 1.9, -3.8, 1.8), (-15.4, 2.3, -4.0, 2.1)], IRON, .06)
    B = 6.4; k.lathe([(2.6, 1.2), (3.2, 2.5), (5.6, 3.0), (6.4, 3.9), (8, 4.0), (8.8, 3.6), (14, 4.2), (20, 5.6), (24, 7.2), (25.2, 8.0), (26.8, 8.0), (27, 7.4)], IRON, .04, 0, B, 20, (True, False))
    k.lathe([(27, 7.5), (26.6, 6.3)], IRON, .30, 0, B, 20, (False, False)); k.lathe([(26.7, 6.4), (22, 4.6), (18, 3.6), (17.9, .1)], SLIT, 0, 0, B, 18, (False, True)); k.ball((22.4, 0, B), 3.9, LEAD, -.10, 8, 12)     # loaded shot shows in the mouth
    for x, r in ((12, 4.35), (18.5, 5.5)): k.lathe([(x - .8, r), (x + .8, r + .25)], GOLD, .02, 0, B, 20)
    for x in (12, 18.5): k.box((x, 0, 1.4), (.9, 2.9, 2.0), .5, IRON, .06)
    k.rod([(4.4, 0, B + 2.8), (4.2, .3, B + 5.2), (2.6, 1.0, B + 6.4), (1.4, .6, B + 5.2)], .55, CORD, .1, 6); k.ball((1.2, .5, B + 4.6), 1.05, EMBER, .15, 6, 8); k.lever(2.4, -7, -1.9, 2.4)

WEAPONS = {  # id: (builder, style, Chinese name, tip / muzzle in weapon space, bore height used for the hand anchor)
    'rust_blade': (rust_blade, 'blade', '鏽蝕長劍', (44.2, .3, 0), 0), 'spark_cutter': (spark_cutter, 'blade', '燧火闊刃', (41.6, -.9, 0), 0), 'melee_sword': (melee_sword, 'blade', '霜紋長劍', (49.2, 0, 0), 0),
    'melee_axe': (melee_axe, 'heavy', '破甲戰斧', (50.5, 0, 0), 0), 'breaker_hammer': (breaker_hammer, 'heavy', '裂閘重鎚', (47, 0, 0), 0),
    'pipe_rifle': (pipe_rifle, 'rifle', '管閘弩', (34, 0, Z0), Z0), 'ranged_pistol': (ranged_pistol, 'rifle', '輕手弩', (28.4, 0, 3.4), 3.4), 'ranged_smg': (ranged_smg, 'rifle', '連發弩', (30.5, 0, 2.6), 2.6),
    'ranged_shotgun': (ranged_shotgun, 'rifle', '雙管火門銃', (28, 0, 4.0), 4.0), 'ranged_revolver': (ranged_revolver, 'rifle', '轉輪火銃', (32.3, 0, 7.2), 7.2), 'ranged_crossbow': (ranged_crossbow, 'rifle', '穿甲重弩', (36.5, 0, Z0 + .3), Z0 + .3),
    'coil_launcher': (coil_launcher, 'rifle', '雷紋長銃', (46.3, 0, 5.0), 5.0), 'acid_sprayer': (acid_sprayer, 'rifle', '蝕液噴筒', (34.1, 0, Z0 + .2), Z0 + .2), 'ranged_explosive': (ranged_explosive, 'rifle', '擲火臼銃', (27, 0, 6.4), 6.4)}
def weapon_geo(wid, wear=1.):
    WEARK[0] = wear; g = Geo(); WEAPONS[wid][0](K_(g)); WEARK[0] = 1.; return g
def layer(g):
    return dict(v=np.concatenate(g.v), f=[tuple(q) for q in g.f], mat=list(g.mat), part=list(g.part), bias=list(g.bias), np=g.np)
