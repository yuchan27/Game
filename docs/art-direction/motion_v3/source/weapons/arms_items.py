"""Armour, tools, materials and the flask, modelled for 128 px icons (same kit, same shader as weapons and knight).
Each builder returns (layer dict, view matrix). Front views: +X looks at the viewer, +Z up, +Y = picture right."""
from arms_weapons import *
from arms_icon import view
import numpy as np
RS = np.random.RandomState
def KG(): return K_(Geo(), 'item')
ANG = lambda n: np.arange(n) * 2 * pi / n
def turn(k, prof, m, bias=0., c=(0, 0), n=24, e=2., sy=1., caps=(True, True), part=None, bump=None):
    """profile [(z, r)] turned about Z"""
    return k.put(loft([ring(c[0], c[1], z, r, r * sy, n, e, bump) for z, r in prof], caps), m, bias, part)
def crystal(k, base, axis, L, r, m, bias=0., n=6, tw=0., tip=.32, taper=.92):
    """hexagonal shard, facets toned one by one so they read as cut faces"""
    ax = np.array(axis, float); ax /= np.linalg.norm(ax); u = np.cross(ax, [.3, .8, .1]); u /= np.linalg.norm(u); v = np.cross(ax, u); b = np.array(base, float); a = ANG(n) + tw
    R = [b + ax * L * t + r * q * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) for t, q in ((0, .72), (.12, 1.), (1 - tip, taper), (1, .04))]; V, F = loft(R); fb = RS(int(abs(b.sum() * 7 + L * 13)) % 999).rand(n) * .30 - .15
    return k.put((V, F), m, [bias + fb[i % n] * (1 if i < 2 * n else 1.6) + (.10 if i >= 2 * n else 0) for i in range(len(F))])
def rockmesh(k, c, r, m, seed, bias=0., cut=9, amp=.0, n=14):
    """lump clipped by random planes"""
    V, F = sphere((0, 0, 0), 1., 12, 18); N = RS(seed).randn(cut, 3); N /= np.linalg.norm(N, axis=1, keepdims=True); d = .62 + .25 * RS(seed + 1).rand(cut)
    for q, h in zip(N, d): V = V - np.clip(V @ q - h, 0, None)[:, None] * q
    return k.put((V * r + np.array(c), F), m, bias)
def pt(R, r0, c): return np.asarray(c) + np.asarray(R)

# ---- armour ------------------------------------------------------------------------
TZ = [(54, 8.4, 11.0), (58, 8.2, 11.0), (63, 9.6, 13.0), (68, 10.9, 14.7), (72, 10.8, 15.0), (76, 9.4, 14.2), (79, 7.6, 11.6), (81, 6.0, 7.6)]
def torso(k, m, bias=0., d=0., keel=0., z0=54., z1=81., part=None, e=2.3):
    kf = lambda a: keel * np.exp(-(np.angle(np.exp(1j * a)) / .22) ** 2); A = np.array(TZ); zs = np.unique(np.r_[z0, np.arange(np.ceil(z0 / 1.5) * 1.5, z1, 1.5), z1])
    return k.put(loft([ring(0, 0, z, np.interp(z, A[:, 0], A[:, 1]) + d, np.interp(z, A[:, 0], A[:, 2]) + d, 44, e, kf) for z in zs]), m, bias, part)
def tr(z, a, d=0., e=2.3):
    """point on the torso surface"""
    A = np.array(TZ); rx, ry = np.interp(z, A[:, 0], A[:, 1]) + d, np.interp(z, A[:, 0], A[:, 2]) + d; r = (abs(cos(a)) ** e + abs(sin(a)) ** e) ** (-1 / e); return np.array([rx * r * cos(a), ry * r * sin(a), z])
def sleeve(k, s, m, bias=0., r=5.4, L=17., out=.34, d=0.):
    A = np.array([-.5, s * 15.2, 74.5]); D = np.array([.12, s * out, -1.]); D /= np.linalg.norm(D); u = np.array([1., 0, 0]); v = np.cross(D, u); R = []
    for t, q in ((-.12, .55), (0, .95), (.2, 1.06), (.6, .92), (1., .84)): R.append(A + D * L * t + (r * q + d) * (np.cos(ANG(20))[:, None] * u + np.sin(ANG(20))[:, None] * v))
    k.put(loft(R), m, bias); return A, D, u, v
def strap(k, P, w, m, bias=0., th=.5):
    k.rod(P, w, m, bias, 6, squash=1.)
def skirt(k, m, bias, z0, z1, flare, n=8, gap=.06, jagz=1.2, d=0., seed=1, a0=-1.75, a1=1.75, trim=None):
    q = RS(seed).rand(n) * jagz; e = np.linspace(a0, a1, n + 1)
    for i in range(n):
        a = np.linspace(e[i] + gap / 2, e[i + 1] - gap / 2, 7); P = np.zeros((8, 7, 3))
        for r in range(8):
            t = r / 7; z = z0 + (z1 - q[i] - z0) * t; P[7 - r] = np.stack([(8.8 + d) * (1 + flare * t) * np.cos(a), (11.6 + d) * (1 + flare * t) * np.sin(a), np.full(7, z)], 1)
        V, F, _ = shell(P, .7); pid = k.put((V, F), m, bias + (.05 if i % 2 else -.05))
        if trim: k.rod(P[0], .55, trim, .02, 5)
FV = view(24, 14, 0, 'front')
def patched_armor():
    k = KG(); torso(k, LEATHER, .02); 
    for s in (1, -1): sleeve(k, s, CLOTH, .05, 4.9, 15.5); sleeve(k, s, LEATHER, .10, 5.6, 8.0)
    skirt(k, LEATHER, .0, 56.5, 41.5, .34, 7, .05, 2.0)
    for z0, z1, a0, a1, m, b in ((60, 67, .45, 1.05, CLOTH, .22), (68.5, 74.5, -.95, -.35, CORD, -.12), (58.5, 63.5, -.9, -.45, RUST, -.05), (69.5, 73.5, .5, .85, LEATHER, .30)):    # sewn patches
        P = np.array([[tr(z, a, .55) for a in np.linspace(a0, a1, 7)] for z in np.linspace(z0, z1, 5)]); V, F, _ = shell(P, .6); k.put((V, F), m, b)
        E = np.concatenate([P[0], P[1:, -1], P[-1, ::-1][1:], P[::-1, 0][1:-1]])
        for i, q in enumerate(E[::2]): k.ball(q * [1.02, 1.02, 1], .42, CORD, .1, 4, 5)
    for z in np.arange(63, 78.5, 2.6):                                                   # front lacing over a dark slit
        k.rod([tr(z, -.10, .5), tr(z + 1.4, .10, .5)], .42, CORD, .1, 5); k.rod([tr(z, .10, .5), tr(z + 1.4, -.10, .5)], .42, CORD, .0, 5)
    k.rod([tr(z, 0, .1) for z in np.arange(61, 80, 2)], .8, LEATHER, -.5, 5)
    k.put(tube(ring(0, 0, 56.5, 9.4, 12.2, 40, 2.3), 1.5, 8, True), LEATHER, .16); k.box((10.6, 1, 56.5), (.8, 2.3, 2.2), .5, IRON, .2); k.box((11.2, 1, 56.5), (.5, 1.1, 1.0), .2, LEATHER, -.3)
    k.rod([tr(z, a, .9) for z, a in zip(np.linspace(77.5, 58, 12), np.linspace(1.15, -.95, 12))], 1.15, LEATHER, -.16, 6)     # baldric with a miner's hook
    k.put(tube(ring(0, 0, 80.6, 7.4, 8.8, 30), 1.5, 8, True), CLOTH, .08); k.put(loft([ring(0, 0, 79.5, 6.4, 7.8, 24), ring(0, 0, 80.2, 5.6, 7.0, 24)]), SLIT, 0)
    k.rod([(10.8, -6, 55.5), (11.4, -6.4, 51.5), (11.8, -5.0, 48.8), (11.8, -3.2, 50)], .75, IRON, .18, 6)
    return layer(k.g), FV
def light_reinforced_armor():
    k = KG(); torso(k, LEATHER, -.10, -.4)
    for s in (1, -1):
        sleeve(k, s, LEATHER, -.05, 5.0, 14.0)
        for j in range(3):                                                             # iron shoulder lames
            rows = cap((0, s * (15.0 + j * 1.4), 75.6 - j * 3.0), (7.3 - .3 * j, 6.7 - .2 * j, 5.8), (.05, s * .72, .70), 1.25, 26, 8); V, F = loft(rows[::-1], (False, True)); k.put((V, F), IRON, .16 - .05 * j); k.put(tube(rows[-1], .4, 5, True), IRON, -.2)
            for q in (rows[-2][2], rows[-2][8], rows[-2][20]): k.ball(q, .55, GOLD, .1, 5, 6)
    rs = RS(5)
    for r, z in enumerate((60.5, 65.6, 70.7, 75.4)):                                    # overlapping riveted plates
        n = 6; off = .5 * (r % 2)
        for i in range(-3, 4):
            a = (i + off) * .47
            if abs(a) > 1.5: continue
            P = np.array([[tr(zz - .3 * abs(aa - a), aa, .9 + .9 * (1 - (zz - z + 2.7) / 5.4)) for aa in np.linspace(a - .215, a + .215, 6)] for zz in np.linspace(z - 2.8, z + 2.6, 5)]); V, F, _ = shell(P, .7); k.put((V, F), RUST if rs.rand() < .16 else IRON, .10 + rs.rand() * .16 - .06)
            for aa in (a - .15, a + .15): k.ball(tr(z + 1.7, aa, 1.4), .5, GOLD, .12, 5, 6)
    skirt(k, LEATHER, .02, 56.5, 42.5, .34, 7, .06, .6)
    e = np.linspace(-1.75, 1.75, 8)
    for i in range(7):
        a = (e[i] + e[i + 1]) / 2; P = np.array([[((9.6) * (1 + .34 * t) * cos(aa), 12.4 * (1 + .34 * t) * sin(aa), 56.5 - 14 * t) for aa in np.linspace(a - .16, a + .16, 5)] for t in (.80, .55, .32)]); V, F, _ = shell(P, .6); k.put((V, F), IRON, .12)
    k.put(tube(ring(0, 0, 56.8, 9.6, 12.4, 40, 2.3), 1.5, 8, True), LEATHER, .16); k.box((10.8, 0, 56.8), (.8, 2.4, 2.2), .5, GOLD, .2); k.box((11.4, 0, 56.8), (.5, 1.1, 1.0), .2, LEATHER, -.3)
    k.put(tube(ring(0, 0, 80.4, 7.6, 9.2, 30), 1.4, 8, True), LEATHER, .16); k.put(loft([ring(0, 0, 79.5, 6.4, 7.8, 24), ring(0, 0, 80.2, 5.6, 7.0, 24)]), SLIT, 0)
    return layer(k.g), FV
def crystal_guard():
    k = KG(); torso(k, MAIL, .15, -.6); rs = RS(8)
    for r, z in enumerate(np.arange(58.5, 78, 3.3)):                                     # rows of pointed violet scales
        for i in range(-8, 9):
            a = (i + .5 * (r % 2)) * .235
            if abs(a) > 1.75: continue
            c, o = tr(z, a, .3), tr(z, a, 1.7); dn = np.array([0, 0, -1.]); sd = tr(z, a + .11, .3) - tr(z, a - .11, .3); b = rs.rand() * .34 - .17
            V = np.array([c + sd * .5 + [0, 0, 1.6], c - sd * .5 + [0, 0, 1.6], c - sd * .55, c + dn * 2.9 + (o - c) * .9, c + sd * .55, o + [0, 0, .5]]); k.put((V, [(0, 1, 5), (1, 2, 5), (2, 3, 5), (3, 4, 5), (4, 0, 5)]), VIOLET, [b + q for q in (.16, .10, .02, -.16, -.10)])
    for s in (1, -1):
        sleeve(k, s, MAIL, .15, 4.6, 14.5); rows = cap((0, s * 15.6, 74.8), (7.4, 6.8, 6.6), (.05, s * .70, .72), 1.35, 28, 8); V, F = loft(rows[::-1], (False, True)); k.put((V, F), IRON, .08); k.put(tube(rows[-1], .8, 6, True), GOLD, .08)
        for b, ax, L, r in (((0, s * 17, 78), (.1, s * .55, 1), 11.5, 2.5), ((2.6, s * 14, 78.5), (.45, s * .1, 1), 8, 2.0), ((2.2, s * 20.2, 76), (.3, s * 1, .55), 8.5, 2.0), ((-2.5, s * 18.5, 77), (-.4, s * .8, .9), 8, 1.9)): crystal(k, b, ax, L, r, VIOLET, .10)
    skirt(k, MAIL, .22, 57.5, 44, .32, 7, .05, .4, trim=GOLD)
    for i in range(-3, 4): a = i * .42; crystal(k, (9.8 * cos(a), 12.6 * sin(a), 56.5), (.34 * cos(a), .34 * sin(a), -1), 9.5 - abs(i) * .6, 1.9, VIOLET, .06)
    k.put(tube(ring(0, 0, 57.4, 9.6, 12.4, 40, 2.3), 1.3, 8, True), GOLD, .02); k.put(tube(ring(0, 0, 80.2, 7.8, 9.8, 30), 1.2, 8, True), GOLD, .06); k.put(loft([ring(0, 0, 79.5, 6.6, 8.2, 24), ring(0, 0, 80.1, 5.8, 7.4, 24)]), SLIT, 0)
    crystal(k, (9.6, 0, 66), (.55, 0, 1), 9, 3.0, VIOLET, .22); k.put(tube(np.array([(11 + .4 * np.cos(q), 3.4 * np.cos(q), 69 + 3.4 * np.sin(q)) for q in ANG(16)]), .6, 6, True), GOLD, .1)
    return layer(k.g), FV
def hazard_armor():
    k = KG(); n = 60
    fold = lambda z: (lambda a: .055 * np.clip((74 - z) / 26, 0, 1) * np.sin(9 * a + 1.) + .03 * np.clip((74 - z) / 26, 0, 1) * np.sin(17 * a))
    P = [(79, 7.4, 9.6), (76, 9.0, 14.0), (72, 10.2, 15.2), (66, 10.6, 14.6), (59, 9.6, 12.8), (56, 9.6, 12.6), (50, 12.0, 15.0), (42, 14.2, 17.8), (36, 15.4, 19.6)]
    op = lambda z: .10 + .34 * np.clip((60 - z) / 24, 0, 1) ** .8 if z < 60 else .10                       # the robe hangs open over mail
    R = []
    for z, rx, ry in P:
        a = np.linspace(op(z), 2 * pi - op(z), n); r = (np.abs(np.cos(a)) ** 2.2 + np.abs(np.sin(a)) ** 2.2) ** (-1 / 2.2) * (1 + fold(z)(a)); R.append(np.stack([rx * r * np.cos(a), ry * r * np.sin(a), z + (1.2 * np.sin(7 * a) if z < 40 else 0 * a)], 1))
    G = np.array(R[::-1]); V, F, _ = shell(G, .8); k.put((V, F), CLOTH, .06)
    for c in (0, -1): k.rod(G[:, c] * [1.01, 1, 1], .75, CLOTH, .24, 6)
    k.rod(G[0], .7, CLOTH, -.16, 5)
    k.put(loft([ring(-1., 0, z, rx, ry, 40, 2.2) for z, rx, ry in ((78, 7, 9), (68, 9.6, 12), (58, 9, 11.4), (48, 10.6, 13), (38.5, 11.8, 14.5))]), MAIL, .16)
    for z in np.arange(40, 77, 1.9):                                                      # mail rows
        w = np.interp(z, [40, 58, 77], [5.2, 2.6, 1.6]); x = np.interp(z, [38.5, 48, 58, 68, 78], [10.9, 9.7, 8.1, 8.7, 6.1]); y = np.arange(-w, w + .1, 1.5) + .75 * (int(z * 10) % 2)
        for q in y: k.ball((x + .35 - .02 * q * q, q, z), .62, STEELD, .28, 4, 6)
    for s in (1, -1):
        A, D, u, v = sleeve(k, s, CLOTH, .02, 5.2, 19, .30); R = [A + D * 19 * t + r * (np.cos(ANG(22))[:, None] * u + np.sin(ANG(22))[:, None] * v) for t, r in ((.55, 5.0), (.8, 6.2), (1.08, 7.6))]; V, F = loft(R, (False, False)); k.put((V, F), CLOTH, .10); k.put(tube(R[-1], .6, 6, True), CLOTH, .26); k.put(loft([R[-1] * .98 + (A + D * 20.5) * .02, R[-1] * .1 + (A + D * 19) * .9]), SLIT, 0)
    H = []                                                                                 # empty raised hood
    for t in np.linspace(0, 1, 9): w = 1 - .28 * t ** 2; H.append([(7.6 - 14.5 * t, 8.4 * w * sin(q) * (1 - .1 * t), 88.5 - 3.4 * t ** 2 + 9.6 * w * cos(q) + (2.4 * (1 - t) * max(0, cos(q)) ** 6)) for q in np.linspace(-2.5, 2.5, 22)])
    V, F, _ = shell(np.array(H), 1.0); k.put((V, F), CLOTH, .10); k.rod(np.array(H)[0], 1.15, CLOTH, .26, 7); k.ball((-1.5, 0, 88), (6.4, 6.6, 8.2), SLIT, 0, 10, 14)
    k.put(tube(ring(.2, 0, 79.6, 9.4, 11.6, 34), 2.0, 8, True), CLOTH, .14); k.ball((9.9, 0, 78.6), (1.0, 2.0, 2.0), GOLD, .1, 7, 10)
    k.put(tube(ring(0, 0, 57, 10.6, 13.4, 40, 2.2), 1.2, 7, True), CORD, -.06); k.rod([(11.4, 2.6, 57), (12.2, 3.0, 52), (13.4, 3.4, 45)], .8, CORD, .0, 6); k.rod([(11.4, 2.6, 57), (12.0, 4.6, 53), (13.2, 5.4, 48)], .8, CORD, -.1, 6); k.ball((11.6, 2.4, 57), 1.7, CORD, .05, 6, 8)
    k.ball((8.8, -13.6, 53), (2.6, 2.4, 3.4), LEATHER, .1, 8, 10); k.rod([(8.8, -13.4, 57), (8.8, -13.6, 55)], 1.2, LEATHER, .25, 7)
    return layer(k.g), view(22, 10, 0, 'front')
def industrial_exoshell():
    k = KG(); torso(k, IRON, .0, 1.8, .05)
    def slabP(z0, z1, a0, a1, d, m, b, n=9, h=6, rim=None):
        P = np.array([[tr(z, a, d) for a in np.linspace(a0, a1, n)] for z in np.linspace(z0, z1, h)]); V, F, _ = shell(P, 1.3); k.put((V, F), m, b); E = np.concatenate([P[0], P[1:, -1], P[-1, ::-1][1:], P[::-1, 0][1:-1]]); k.rod(E, .7, rim or m, b + .16, 6, True); return P
    slabP(66.5, 77.5, .12, 1.25, 3.4, IRON, .10); slabP(66.5, 77.5, -1.25, -.12, 3.4, IRON, .10)                      # cast breast slabs
    for z in (57.5, 60.6, 63.6): slabP(z - 1.4, z + 1.4, -1.35, 1.35, 3.3, RUST if z == 60.6 else IRON, .05, 15, 3)
    G = [(tr(71, a, 4.4) + [0, 0, dz]) for a, dz in ((0, 0),)][0]; k.ball(G, (2.2, 5.0, 5.4), IRON, -.1, 10, 14); k.ball(G + [.9, 0, 0], (2.0, 3.8, 4.2), EMBER, .12, 10, 12)       # furnace grate
    for y in (-2.4, 0, 2.4): k.rod([G + [2.9 - abs(y) * .3, y, -4.4], G + [3.6 - abs(y) * .3, y, 0], G + [2.9 - abs(y) * .3, y, 4.4]], .62, IRON, .12, 6)
    k.rod([G + [2.0, 5.0 * cos(q), 5.4 * sin(q)] for q in ANG(18)], 1.0, IRON, .22, 7, True)
    for s in (1, -1):
        sleeve(k, s, MAIL, .1, 5.0, 17.0)
        for j in range(3):
            rows = cap((0, s * (15.6 + j * 1.0), 76.8 - j * 4.1), (10.4 - .6 * j, 9.2 - .4 * j, 8.4), (.05, s * .62, .78), 1.22, 30, 9); V, F = loft(rows[::-1], (False, True)); k.put((V, F), IRON, .12 - .05 * j); k.put(tube(rows[-1], 1.0, 7, True), IRON if j else RUST, .10)
            for q in range(1, 30, 5): k.ball(rows[-2][q] * [1.02, 1.01, 1], .8, IRON, .3, 5, 7)
        A = np.array([1.2, s * 21.6, 60]); 
        for zz, r in ((0, 6.2),): k.put(loft([ring(A[0], A[1], 60 + q, r_, r_, 22) for q, r_ in ((5, 5.4), (4, 6.2), (-3, 5.8), (-4, 5.0))]), IRON, .06); k.put(tube(ring(A[0], A[1], 57, 5.8, 5.8, 22), .8, 6, True), RUST, .06)
    skirt(k, IRON, .06, 56, 42.5, .40, 5, .10, .2, 2.0, trim=IRON)
    e = np.linspace(-1.75, 1.75, 6)
    for i in range(5):
        for da in (-.2, .2): a = (e[i] + e[i + 1]) / 2 + da; k.ball((12.6 * 1.27 * cos(a) * .985, 15.2 * 1.27 * sin(a) * .985, 47.2), .9, IRON, .3, 5, 7)
    k.put(loft([ring(-.5, 0, 78, 9.6, 12.6, 34, 2.3), ring(-.5, 0, 84.5, 8.6, 11.2, 34, 2.3), ring(-.5, 0, 84.5, 7.4, 10, 34, 2.3), ring(-.5, 0, 79, 7, 9.4, 34, 2.3)], (False, True)), IRON, .1); k.put(tube(ring(-.5, 0, 84.4, 8.3, 10.8, 34, 2.3), .9, 7, True), IRON, .24); k.put(loft([ring(-.5, 0, 80, 7, 9.4, 24), ring(-.5, 0, 80.5, 6, 8.4, 24)]), SLIT, 0)
    return layer(k.g), FV
def core_power_armor():
    """the knight's own upper-body meshes (r17_model), arms hanging, plus the gilt cross of the sluice wardens on the breast"""
    from r17_scene import cat, pose_verts, bones, BL
    L = cat('upper'); keep = [i for i, q in enumerate(L['f']) if L['bone'][q[0]][:4] not in ('hand',) ]
    V = pose_verts(L, bones(dict(BL, ch=(0, 0, 0), belt=(0, 0, 0), hd=(0, 0, 0), rh=(2, -23, 45), lh=(2, 23, 45), wp=(0, -30, 0), lw=(0, -30, 0)))) - [0, 0, LEGX]
    out = dict(v=V, f=[L['f'][i] for i in keep], mat=[L['mat'][i] for i in keep], part=[L['part'][i] for i in keep], bias=[L['bias'][i] for i in keep], np=L['np']); k = KG()
    def bar(z0, z1, a0, a1, w): P = np.array([[tr(z, a, 1.7 if z > 66 else 2.0) for a in np.linspace(a0, a1, 9)] for z in np.linspace(z0, z1, 7)]); V_, F, _ = shell(P, 1.4); k.put((V_, F), GOLD, .26)
    bar(61.5, 77.0, -.085, .085, 0); bar(70.2, 72.6, -.46, .46, 0)
    X = layer(k.g); n = len(out['v']); return dict(v=np.vstack([out['v'], X['v']]), f=out['f'] + [tuple(i + n for i in q) for q in X['f']], mat=out['mat'] + X['mat'], part=out['part'] + [p + out['np'] for p in X['part']], bias=out['bias'] + X['bias'], np=out['np'] + X['np']), view(24, 12, 0, 'front')

# ---- tools ---------------------------------------------------------------------------
def recycler_glove():
    k = KG(); f = np.array                                                            # leather gauntlet, iron knuckle plate, two scavenger hooks. fingers to +Z, back of the hand to +X
    k.put(loft([ring(0, 0, z, rx, ry, 26, 2.2) for z, rx, ry in ((-15, 7.4, 8.8), (-13.5, 7.2, 8.4), (-6, 5.0, 5.8), (-2, 4.4, 5.4), (4, 4.6, 7.0), (9.5, 4.0, 7.2), (11, 3.2, 6.4))]), LEATHER, .06)
    k.put(tube(ring(0, 0, -14.6, 7.6, 9.0, 26), 1.2, 7, True), LEATHER, .25); k.put(tube(ring(0, 0, -4.4, 5.2, 6.2, 26), 1.1, 7, True), LEATHER, -.2); k.box((5.4, 0, -4.4), (.8, 1.9, 1.7), .4, IRON, .25)
    for i, y in enumerate((-5.2, -1.8, 1.7, 5.0)): L = (9.5, 11.5, 11, 8.5)[i]; k.rod([(0, y, 9), (1.4, y * 1.08, 9 + L * .45), (-1.4, y * 1.1, 9 + L * .85), (-4.4, y * 1.1, 9 + L * .9)], [2.0, 1.9, 1.7, 1.4], LEATHER, .10 - .06 * (i % 2), 9)
    k.rod([(1, 6.6, 1), (2.2, 10.2, 5), (1.6, 11.4, 9.5)], [2.3, 2.1, 1.6], LEATHER, .12, 9)
    P = f([[(4.6 + .8 * (1 - (y / 7) ** 2) - .06 * (z - 4) ** 2 * .3, y, z) for y in np.linspace(-6.4, 6.4, 9)] for z in np.linspace(-1, 9.5, 6)]); V, F, _ = shell(P, 1.0); k.put((V, F), IRON, .10); k.rod(np.concatenate([P[0], P[1:, -1], P[-1, ::-1][1:], P[::-1, 0][1:-1]]), .6, RUST, .1, 6, True)
    for y, z in ((-5, .6), (5, .6), (-5, 8), (5, 8)): k.ball((5.3, y, z), .9, GOLD, .15, 6, 8)
    for y in (-3.3, 3.3): k.rod([(5.6, y, 1.5), (7.2, y, 8), (8.0, y, 15), (7.2, y * 1.05, 21), (4.0, y * 1.1, 25.5), (-.8, y * 1.15, 26), (-3.6, y * 1.15, 23)], [1.6, 1.5, 1.4, 1.3, 1.15, .9, .15], IRON, .24, 9); k.rod([(5.6, y, .5), (5.9, y, 3)], 2.1, IRON, .05, 8)
    k.rod([(5.4, -6.0, 5), (6.4, -3.3, 5.6), (6.6, 0, 5.4), (6.4, 3.3, 5.6), (5.4, 6.0, 5)], .7, CORD, .1, 6)
    return layer(k.g), view(34, 10, -20, 'front')
def magnet_breaker():
    k = KG()                                                                            # smith's tongs whose jaws are lodestones, in XY plane
    for s in (1, -1):
        k.rod([(-26, s * 6.4, 0), (-14, s * 4.8, 0), (-4, s * 1.8, s * .8), (0, 0, s * .8), (4, -s * 2.4, s * .8), (9, -s * 7.4, 0), (15, -s * 8.4, 0), (18.4, -s * 7.2, 0)], [1.35, 1.35, 1.5, 1.8, 1.8, 1.9, 1.9, 1.9], IRON, .14, 9)
        k.rod([(-27, s * 6.6, 0), (-16, s * 5.1, 0)], 1.95, LEATHER, .05, 9); 
        for x in np.arange(-26, -16, 1.7): y = 6.5 - (x + 26) * .13; k.rod([(x, s * y, 0), (x + .8, s * y, 0)], 2.15, LEATHER, .12 if int(x) % 2 else -.05, 9)
        k.box((20.0, -s * 6.0, 0), (5.4, 3.2, 3.6), .9, IRON, -.14, R=rot('z', s * .30)); k.box((24.2, -s * 4.8, 0), (2.2, 3.4, 3.8), .7, RUST, .16, R=rot('z', s * .30))           # lodestone + red-painted pole
        for x in (16.2, 20.6): k.box((x, -s * (7.0 - (x - 16) * .26), 0), (.7, 3.7, 4.0), .3, GOLD, .05, R=rot('z', s * .30))
    for x, y, L, a in ((29.4, .9, 3.2, .5), (28.4, -2.2, 2.4, -.7), (31.6, -.9, 2.2, 1.2), (30.6, 3.0, 1.8, -.2)): k.rod([(x - L * cos(a), y - L * sin(a), .5), (x + L * cos(a), y + L * sin(a), .5)], [.75, .3], IRON, .32, 5)      # filings that stand to the poles
    k.lathe([(-1.9, 2.6), (1.9, 2.6)], GOLD, .1, n=14); g = k.g; V = g.v[-1]; g.v[-1] = np.stack([V[:, 1], V[:, 2], V[:, 0]], 1)
    return layer(k.g), view(-14, -26, 45, 'flat')
def terminal_controller():
    k = KG(); a = ANG(30)                                                                # great sluice key: wheel bow, long shank, cogged bit
    k.rod(np.stack([-19 + 8.6 * np.cos(a), 8.6 * np.sin(a), 0 * a], 1), 1.9, IRON, .16, 9, True); k.rod(np.stack([-19 + 8.6 * np.cos(a), 8.6 * np.sin(a), 0 * a + 1.5], 1), .7, GOLD, .15, 6, True)
    for q in range(4): t = q * pi / 2 + pi / 4; k.rod([(-19 + 2 * cos(t), 2 * sin(t), 0), (-19 + 8 * cos(t), 8 * sin(t), 0)], 1.25, IRON, .06, 7)
    k.ball((-19, 0, 0), (3.2, 3.2, 2.4), GOLD, .08, 8, 14); k.ball((-19, 0, 2.0), (1.6, 1.6, 1.0), TEAL, .15, 6, 10)
    for q in range(8): t = q * pi / 4; k.ball((-19 + 10.4 * cos(t), 10.4 * sin(t), 0), 1.7, IRON, .2, 6, 9)
    k.rod([(-10, 0, 0), (27, 0, 0)], [2.2, 1.9], IRON, .12, 10)
    for x, r in ((-9, 3.0), (-6.5, 2.6), (6, 2.7), (27.5, 2.6)): k.lathe([(x - .9, r), (x + .9, r)], GOLD, .06, n=12)
    k.slab([(12, 1), (12, 12.5), (15, 12.5), (15, 9.5), (17.2, 9.5), (17.2, 12.5), (20.2, 12.5), (20.2, 7.4), (22.2, 7.4), (22.2, 12.5), (25.4, 12.5), (25.4, 1)], 1.5, IRON, .02, bev=.5, rim=IRON); k.slab([(12, -1), (12, -6.4), (16, -6.4), (16, -4.4), (20, -4.4), (20, -6.4), (25.4, -6.4), (25.4, -1)][::-1], 1.5, IRON, .02, bev=.5, rim=IRON)
    for x in (14, 23.8): k.ball((x, 4, 1.6), .8, GOLD, .15, 5, 7)
    k.rod([(-29.4, 0, 0), (-32, -1, .5), (-33, -5, .5), (-31.4, -9, .5), (-28, -12, .5)], .8, CORD, .05, 6); k.ball((-27, -12.6, .5), 1.3, CORD, .1, 6, 8)
    return layer(k.g), view(8, -26, 45, 'flat')

# ---- materials --------------------------------------------------------------------------
def scrap():
    k = KG(); rs = RS(3)                                                                 # heap of torn iron
    k.slab([(-15, -9), (-12, -12), (-3, -11), (3, -13), (9, -9.5), (8, -3), (11, 1), (4, 5), (-2, 3), (-6, 6.5), (-12, 3.5), (-11, -2)], 1.0, RUST, .05, R=rot('x', .30) @ rot('z', .2), o=(0, 0, 2), bev=.4)
    k.slab([(-8, -5), (0, -7.5), (8, -6), (9.5, 1), (5, 2), (4.6, 6), (-3, 7), (-4, 3), (-9, 2)], 1.0, IRON, .16, R=rot('y', -.35) @ rot('x', .5) @ rot('z', -.5), o=(4, 3, 7), bev=.4)
    a = np.linspace(.2, 4.3, 22); k.rod(np.stack([-6 + 6.6 * np.cos(a), 1.5 + 6.0 * np.sin(a), 9 + 1.6 * np.sin(a * .7)], 1), 1.5, IRON, .06, 8)                  # broken gate ring
    k.box((8, -7, 5), (1.7, 7.4, 1.7), .4, RUST, .12, R=rot('z', .7) @ rot('x', .3)); k.rod([(-14, -8, 4), (-4, -9.5, 8), (3, -8, 13)], [1.4, 1.3, .3], IRON, .25, 7)                       # bar, bent nail
    k.rod([(-14.8, -7.6, 3.6), (-13.8, -8.1, 4.3)], 2.6, IRON, .1, 8)
    for x, y, z in ((3.5, 1, 12), (8, 5, 9.5), (0, 6.5, 9)): k.ball((x, y, z), 1.2, RUST, .2, 6, 8)
    k.lathe([(-1.5, 3.4), (1.5, 3.4)], IRON, .18, n=6); V = k.g.v[-1]; k.g.v[-1] = np.stack([V[:, 1] + 11.5, V[:, 2] - 2, V[:, 0] + 8.5], 1); k.lathe([(-1.7, 1.6), (1.7, 1.6)], SLIT, 0, n=10); V = k.g.v[-1]; k.g.v[-1] = np.stack([V[:, 1] + 11.5, V[:, 2] - 2, V[:, 0] + 8.5], 1)
    return layer(k.g), view(0, -46, 0, 'flat')
def ammo():
    k = KG()                                                                             # tied sheaf of three bolts over lead balls
    def bolt(o, ang, z):
        R = rot('z', ang); T = lambda P: np.asarray(P, float) @ R.T + np.array([*o, z]); k.rod(T([(-17, 0, 0), (14, 0, 0)]), 1.25, OAK, .16, 8); i = len(k.g.v)
        k.lathe([(12.5, 1.5), (14.5, 1.6), (15, 3.2), (17.5, 2.6), (23, .1)], IRON, .28, n=4); k.g.v[i] = T(k.g.v[i])
        for q in (0, 1, 2): i = len(k.g.v); k.slab([(-17.5, 1.0), (-7, 1.0), (-9, 4.2), (-16.5, 4.6)], .28, CLOTH if q else CORD, .16, R=rot('x', q * 2.1 + .3)); k.g.v[i] = T(k.g.v[i])
    bolt((0, 3), pi / 2 + .30, 3.5); bolt((0, 3), pi / 2 - .30, 4.5); bolt((0, 3), pi / 2, 7.0)
    for w in (-1.2, 0, 1.2): a = ANG(18); k.rod(np.stack([6.0 * np.cos(a), np.full(18, 1. + w), 5 + 4.4 * np.sin(a)], 1), .8, CORD, .05, 6, True)
    for x, y, z, r in ((-10.5, -13.5, 3, 4.6), (10.5, -13.5, 3, 4.6), (0, -15.5, 8.5, 4.9)): k.ball((x, y, z), r, LEAD, .06, 12, 16); k.rod([(x + r * .97 * cos(q), y + r * .97 * sin(q), z + .5) for q in ANG(14)], .35, LEAD, -.18, 4, True)
    return layer(k.g), view(12, -30, -28, 'flat')
def mutant_core():
    k = KG(); V, F = sphere((0, 0, 0), 1., 24, 34)                                         # clenched black heart: lobes, burning fissures, torn vessels on top
    lob = lambda P: np.abs(np.sin(P @ [2.1, 1.3, .5] + .4) * np.sin(P @ [-.7, 2.0, 1.5] + 1.)) ** .5
    rad_ = lambda P: 12.2 + 2.6 * lob(P) - 1.2 * np.clip(-P[..., 2], 0, 1) ** 2
    b = lob(V); k.put((V * rad_(V)[:, None], F), FLESH, [-.36 + .24 * b[list(f)].mean() for f in F]); rs = RS(17)
    for j in range(9):                                                                     # fissures fan out from the open wound
        a = j * 2 * pi / 9 + .3; p = np.array([1., .12 * cos(a), .12 * sin(a)]); d = np.array([0, cos(a), sin(a)]); P = []
        for i in range(10): p = p / np.linalg.norm(p); P.append(p * (rad_(p) + .1)); d = d - p * d.dot(p); d = d / np.linalg.norm(d) + rs.randn(3) * .42; p = p + d * .13
        k.rod(P, np.interp(np.arange(10), [0, 4, 9], [1.3, .8, .15]), EMBER, .06, 6)
    k.ball((rad_(np.array([1., 0, 0])) - 1.6, 0, 0), (2.6, 3.4, 4.4), EMBER, .34, 10, 14)
    for y, z, dy, L, r in ((-3.5, 11.5, -.35, 7.5, 2.7), (3.2, 12, .25, 9, 3.1), (9.4, 8.2, .9, 5.5, 2.2), (-9.6, 7.6, -1.0, 5, 2.1)):
        A = np.array([0, y, z]); D = np.array([.1, dy, 1.]); D /= np.linalg.norm(D); k.rod([A - D * 3, A + D * L * .5, A + D * L], [r * 1.2, r, r * .92], FLESH, .10, 10); k.ball(A + D * L, (r * .6, r * .6, .6), SLIT, 0, 5, 9); k.put(tube(np.array([A + D * L + r * .82 * np.array([cos(q), sin(q), 0]) for q in ANG(12)]), .55, 5, True), FLESH, .30)
    return layer(k.g), view(16, 16, 0, 'front')
def bio_crystal():
    k = KG(); rockmesh(k, (0, 0, -2), (9, 12.5, 5.5), LEAD, 21, -.08)
    for b, ax, L, r, m in (((0, 0, 0), (.1, .05, 1), 29, 5.0, GREENX), ((1, -6, 0), (.25, -.55, 1), 21, 3.9, GREENX), ((1, 6, 0), (.2, .60, 1), 22, 4.1, VIOLET), ((5, -1.5, 0), (.75, -.12, 1), 15, 3.4, VIOLET), ((3, -10, -1), (.4, -1.1, .8), 12.5, 2.8, VIOLET), ((3, 10.5, -1), (.4, 1.2, .8), 12.5, 2.8, GREENX), ((6, 5, -1), (1, .5, .8), 9, 2.3, GREENX), ((6.5, -6.5, -1), (1, -.5, .6), 7.5, 2.1, GREENX)): crystal(k, b, ax, L, r, m, .06, tw=.3)
    return layer(k.g), view(18, 16, 0, 'front')
def alloy_plate():
    k = KG(); R = rot('z', .0)
    for j, (dx, dy, a) in enumerate(((-2.2, -2.4, .10), (0, 0, -.05), (2.0, 2.2, .04))):       # three stacked forged plates, hammered faces
        z = j * 3.4; n = 15; X, Y = np.meshgrid(np.linspace(-14, 14, n), np.linspace(-10, 10, n)); rs = RS(30 + j); H = .34 * np.sin(X * 1.1 + 1.7 * np.sin(Y * .8 + j)) * np.sin(Y * 1.2 + j); P = np.stack([X, Y, H + 1.3], 2); c = np.abs(X) / 14 + np.abs(Y) / 10; P[..., :2] *= np.where(c > 1.82, .93, 1.)[..., None]
        V, F, _ = shell(P, 2.6); k.put((V @ rot('z', a).T + [dx, dy, z], F), STEEL if j == 2 else STEELD, .02 if j == 2 else .10)
        E = np.concatenate([P[0], P[1:, -1], P[-1, ::-1][1:], P[::-1, 0][1:-1]]); k.rod(E @ rot('z', a).T + [dx, dy, z], .55, STEEL, .26, 5, True)
    q = lambda x, y: (np.array([x, y, 9.4]) @ rot('z', .04).T + [2.0, 2.2, 0])
    for x, y in ((-11.5, -7.6), (11.5, -7.6), (-11.5, 7.6), (11.5, 7.6)): k.ball(q(x, y) - [0, 0, .9], (1.3, 1.3, .9), GOLD, .12, 6, 10)
    k.rod([q(-3.6, 0), q(3.6, 0)], .7, GOLD, .1, 6); k.rod([q(0, -4.6), q(0, 4.6)], .7, GOLD, .1, 6); k.rod([q(5.4 * cos(t), 5.4 * sin(t)) for t in ANG(18)], .55, GOLD, .0, 6, True)
    return layer(k.g), view(0, -40, 0, 'flat') @ rot('z', .62)
def broken_coil():
    k = KG(); t = np.linspace(0, 5.6 * 2 * pi, 150); r = 8.6 + .3 * np.sin(3 * t); P = np.stack([-13 + t / (2 * pi) * 4.6, r * np.cos(t), r * np.sin(t)], 1)
    P = np.vstack([P, [P[-1] + d for d in ((2.0, 1.5, -1), (5, 3, -4), (7.5, 2, -7.5), (8.6, -1.5, -9))]]); k.rod(P, 1.55, COPPER, .08, 9)
    k.rod([(-20, 0, 0), (12, 0, 0)], 4.6, OAK, -.12, 14)                                     # split wooden former
    for x in (-19, ): k.lathe([(x - 1.4, 7.0), (x + 1.4, 7.0)], OAK, .10, n=20); k.lathe([(x - 1.8, 5.0), (x + 1.8, 5.0)], IRON, .1, n=16)
    k.rod([(-14.5, 8.4, 1), (-17, 10.5, 4), (-16, 12, 8), (-12.5, 12, 10)], [1.5, 1.4, 1.2, .6], COPPER, .16, 8)
    for i in range(0, 150, 19): k.ball(P[i] * [1, 1.09, 1.09], (1.2, .9, .9), TEAL, -.45, 5, 6)                                # verdigris
    for a in (.3, 1.9, 3.6, 5.1): k.rod([(12, 3.4 * cos(a), 3.4 * sin(a)), (16 + 2 * sin(3 * a), 3.2 * cos(a), 3.2 * sin(a))], [1.5, .2], OAK, .15, 5)
    return layer(k.g), view(-32, 24, 28, 'side')
def mutant_herb():
    k = KG(); rs = RS(2)                                                                   # tied bunch of wormwood: silver leaves, yellow buds
    for j, (a, L) in enumerate(((-.62, 24), (-.36, 29), (-.10, 33), (.16, 31), (.42, 28), (.66, 22))):
        B = np.array([0, 0, -8.]); d = np.array([.08 * (-1) ** j, sin(a), cos(a)]); C = lambda t: B + d * L * t + np.array([0, np.sign(a) * 2.6 * t * t, 0]); x0 = 1.2 * (-1) ** j; k.rod([C(t) + [x0, 0, 0] for t in np.linspace(-.38, 1, 9)], np.linspace(1.0, .5, 9), HERB, -.10, 6)
        for i, t in enumerate(np.linspace(.20, .97, 8)):
            for s in (1, -1):
                w = (1 - .50 * t); u = np.array([.25 * rs.rand(), s * cos(a) * .9, .55 + .2 * rs.rand() - s * sin(a) * .5]); u /= np.linalg.norm(u); o = C(t) + [x0, 0, 0]; l = 7.6 * w; n = np.cross(u, [1, 0, 0]); n /= np.linalg.norm(n); q = [(o, 0)]
                V = np.array([o, o + u * l * .35 + n * 1.5 * w, o + u * l * .62 + n * .7 * w, o + u * l * .78 + n * 1.6 * w, o + u * l * 1.1, o + u * l * .78 - n * 1.6 * w, o + u * l * .62 - n * .7 * w, o + u * l * .35 - n * 1.5 * w, o + u * l * .55 + [.9, 0, 0]]); k.put((V, [(i_, i_ + 1, 8) for i_ in range(7)] + [(7, 0, 8)]), HERB, [.16 + .07 * rs.randn()] * 4 + [-.02] * 4)
        for t in (.80, .90, 1.0): 
            for s in (1, -1): k.ball(C(t) + [x0 + 1.4, s * 1.5 * (1.15 - t), .4], 1.15, GOLD, .20, 6, 8)
    for z in (-9.6, -8.2, -6.8): k.put(tube(ring(0, 0, z, 2.9, 3.6, 18), .85, 6, True), CORD, .05 if z != -8.2 else -.06)
    k.rod([(3, 1, -8.2), (4, 4, -11), (3.6, 6, -14)], .7, CORD, .05, 6); k.rod([(3, .4, -8.2), (4.2, 1, -12), (4, .4, -15.5)], .7, CORD, -.05, 6)
    return layer(k.g), view(0, 6, -16, 'front')
def acid_sac():
    k = KG(); V, F = sphere((0, 0, 0), 1., 22, 30); z = V[:, 2]; r = 12.5 * (1 - .20 * z - .10 * z ** 2); a = np.arctan2(V[:, 1], V[:, 0]); V2 = V * r[:, None] * [1, 1, 1.12] * (1 + .035 * np.cos(6 * a) * (1 - z ** 2))[:, None]
    k.put((V2, F), ACID, [-.18 + .16 * np.clip(-z[list(f)].mean() + .2, -1, 1) for f in F])
    k.put(loft([ring(0, 0, 9.4, 6.0, 6.0, 20), ring(0, 0, 12.4, 3.4, 3.4, 20), ring(0, 0, 15, 3.0, 3.0, 20), ring(0, 0, 18, 4.6, 4.6, 20, 2, lambda a: .16 * np.cos(5 * a)), ring(0, 0, 18.4, 3.0, 3.0, 20)]), FLESH, .06)
    for z_ in (12.4, 13.8): k.put(tube(ring(0, 0, z_, 3.6, 3.6, 18), .9, 6, True), CORD, .05)
    rs = RS(6)                                                                              # veined membrane + bubbles
    for j in range(7):
        a0 = -1.3 + j * .43; P = []
        for t in np.linspace(.12, .72, 10): th = pi * t; aa = a0 + .22 * np.sin(5 * t + j); d = np.array([sin(th) * cos(aa), sin(th) * sin(aa), cos(th)]); rr = 12.5 * (1 - .20 * d[2] - .10 * d[2] ** 2); P.append(d * rr * [1, 1, 1.12] * 1.015)
        k.rod(P, np.linspace(1.1, .3, 10), FLESH, .04, 6)
    for y, z_, r_ in ((-4, -4, 1.9), (3.5, -7, 1.5), (5.5, 0, 1.2), (-6.5, 2, 1.1), (0, 1.5, .9)): d = np.array([sqrt_(1 - (y / 14.5) ** 2 - (z_ / 16) ** 2), y / 14.5, z_ / 16]); k.ball((d[0] * 13.4, y, z_), (.8, r_, r_), ACID, .38, 7, 10)
    k.rod([(8, 5, -11.5), (8.6, 5.2, -15)], [1.5, .7], ACID, .3, 7); k.ball((8.6, 5.2, -17.4), (1.4, 1.4, 1.9), ACID, .35, 7, 9)
    return layer(k.g), view(14, 10, 8, 'front')
sqrt_ = lambda x: float(np.sqrt(max(x, 0)))
def amethyst_gem():
    k = KG(); n = 10; a = ANG(n)                                                            # great cut stone in a broken silver claw; splinters shaken loose by its note
    R = [np.stack([r * np.cos(a + o), r * np.sin(a + o), np.full(n, z)], 1) for z, r, o in ((-15, .4, 0), (-2, 11.6, 0), (0.6, 12.4, pi / n), (3, 11.4, 0), (8.6, 6.6, pi / n), (8.7, .3, 0))]; V, F = loft(R); fb = RS(14).rand(len(F)) * .42 - .21; k.put((V, F), VIOLET, .02 + fb)
    for q in (.3, 1.9, 3.5, 5.0): k.rod([(3.0 * cos(q), 3.0 * sin(q), -15.6), (8.4 * cos(q), 8.4 * sin(q), -8.6), (13.2 * cos(q), 13.2 * sin(q), .4), (11.4 * cos(q), 11.4 * sin(q), 4.4)], [1.5, 1.3, 1.2, .8], STEEL, .12, 8)
    k.ball((0, 0, -16.4), (3.6, 3.6, 2.0), STEEL, .08, 8, 12); k.rod([(0, 0, -18), (0, 0, -20.6)], [1.6, .4], STEEL, .1, 7)
    for y, z, ax, L, r in ((-9, 13.5, (.1, -.5, 1), 5.2, 1.5), (3, 15.5, (0, .25, 1), 6.4, 1.7), (12, 11, (.1, 1, .8), 4.6, 1.3)): crystal(k, (2, y, z), ax, L, r, VIOLET, .22)
    return layer(k.g), view(0, 24, 0, 'front')
def precision_chip():
    k = KG(); T = 1.7                                                                        # ancient toothed key plate: worn bronze, ring hole, carved ward circles, one corner gone
    P = [(-9.5, -17.5), (-5, -20.5), (5, -20.5), (9.5, -17.5), (12, -13), (12.4, -4), (11.2, 7.2), (11.2, 13.4), (7.4, 14), (7.2, 8.6), (4.6, 8.4), (4.4, 18.6), (.8, 18.8), (.9, 8.6), (-1.8, 8.4), (-2.0, 13.2), (-5.6, 13), (-5.4, 8.2), (-7.6, 6.4), (-9.2, 6.8), (-10.4, 3.2), (-12.6, 1.6), (-12.2, -13)]
    k.slab(P, T, COPPER, -.17, bev=.7, rim=COPPER); w = lambda cx, cy, r, a0=0, a1=2 * pi, m=SLIT, b=0., q=.55, n=26: k.rod([(cx + r * cos(t), cy + r * sin(t), T + .05) for t in np.linspace(a0, a1, n)], q, m, b, 5)
    w(0, -3.4, 7.8, .3, 5.6); w(0, -3.4, 5.0); w(0, -3.4, 8.6, .3, 5.6, COPPER, .22, .5); w(0, -3.4, 5.8, 0, 2 * pi, COPPER, .22, .45)
    for i in range(8):
        t = i * pi / 4 + .2; k.rod([(5.2 * cos(t), -3.4 + 5.2 * sin(t), T + .05), (7.6 * cos(t), -3.4 + 7.6 * sin(t), T + .05)], .55, SLIT, 0, 5)
    k.ball((0, -3.4, T), (2.9, 2.9, 1.5), GOLD, .10, 8, 16); k.ball((0, -3.4, T + 1), (1.5, 1.5, 1.1), TEAL, .10, 7, 12)
    w(0, -16.2, 1.9, q=1.0, m=SLIT); k.ball((0, -16.2, T), (1.9, 1.9, .4), SLIT, 0, 5, 12); w(0, -16.2, 3.0, m=COPPER, b=.26, q=.7)
    for x, y, r in ((9.6, 11, 1.5), (2.7, 15.8, 1.3), (-3.8, 11, 1.2), (-10, -10.5, 1.9), (9.8, -13, 1.5), (-9.8, 1.2, 1.6), (6.5, 6.2, 1.2)): k.ball((x, y, T - .1), (r, r * .8, .45), GREENX, -.16, 5, 9)                   # verdigris
    k.rod([(0, -17.6, T + .8), (-1.6, -21.5, 2.8), (-5, -24, 2), (-9, -24.4, 1)], .8, CORD, .06, 6); k.rod([(0, -17.6, T + .8), (1.2, -21.8, 2.6), (-1, -25.4, 2), (-4.6, -27.2, 1)], .8, CORD, -.06, 6)
    return layer(k.g), view(-22, -28, -24, 'flat')
def dynamo_core():
    k = KG(); V, F = sphere((0, 0, 0), 11.2, 20, 28); c = np.array([V[list(f)].mean(0) for f in F]) / 11.2; k.put((V, F), EMBER, list(.02 + .52 * np.clip(c @ [.92, -.10, .28], 0, 1) ** 2.5 + .12 * np.sin(c @ [5, 3, 7]) * np.sin(c @ [-4, 6, 3])))     # furnace heart: white-hot middle in a cast cage
    for q in np.arange(4) * pi / 4 + .42: k.rod([(12.4 * cos(q) * cos(t), 12.4 * sin(q) * cos(t), 13 * sin(t)) for t in ANG(30)], 1.25, IRON, .16, 7, True)
    k.put(tube(ring(0, 0, -1.0, 12.9, 12.9, 30), 1.7, 7, True), IRON, .14)
    for q in ANG(8) + .42: k.ball((14.2 * cos(q), 14.2 * sin(q), -1), 1.35, RUST, .30, 6, 8)
    turn(k, [(10.8, 6.0), (13.2, 6.8), (14.6, 4.8), (16.6, 4.4), (17, 3.2)], IRON, .14, n=16); turn(k, [(-17.6, 8.6), (-16, 9.0), (-13.4, 6.4), (-10.8, 6.6)], IRON, .12, n=16)
    k.rod([(0, 4.4 * cos(t), 19.4 + 4.4 * sin(t)) for t in ANG(18)], 1.3, IRON, .24, 8, True)
    for y, z, L in ((-6.5, 16, 5), (7.2, 15.5, 6), (-2, 25.5, 0)):
        if L: k.rod([(3, y, z - 3), (3, y + .8, z), (3, y - .3, z + L * .7), (3, y + .4, z + L)], [1.6, 1.4, .8, .1], EMBER, .30, 6)
    return layer(k.g), view(14, 14, 0, 'front')
def flask():
    k = KG()                                                                                  # the healing vial grown to a waterskin-sized flask: gilt caps, teal well water
    turn(k, [(-13.6, 7.0), (-12.8, 9.4), (-8, 12.2), (-2, 12.6), (3, 10.6), (7, 6.2), (9, 4.2), (14, 3.9), (15.6, 4.6)], GLASS, .02, n=30)
    turn(k, [(-13.0, 7.4), (-12.4, 9.7), (-8, 12.5), (-2, 12.9), (1.6, 11.7), (1.7, 8.0)], VIAL, -.22, n=30)
    k.put(tube(ring(0, 0, 1.7, 11.7, 11.7, 30), .65, 6, True), VIAL, .40)
    for y, z, r in ((-5.5, -3, 1.3), (-2.5, -7.5, 1.0), (4, -5, 1.5), (6.5, -1, .9), (1, -1.5, .8)): k.ball((sqrt_(12.7 ** 2 - y * y - .3 * z * z) + .2, y, z), (.6, r, r), VIAL, .55, 6, 9)
    k.rod([(sqrt_(12.9 ** 2 - y * y) * s_ + .2, y, z) for y, z, s_ in ((-9.2, -8, .9), (-9.9, -3.5, .98), (-9.0, 1.5, .85))], [.5, 1.1, .4], VIAL, .75, 6)
    turn(k, [(-16.2, 7.6), (-15.6, 8.6), (-13.8, 8.8), (-12.6, 9.4), (-12.4, 8.0)], GOLD, .16, n=30)
    for q in np.arange(4) * pi / 2 + .45: k.rod([(9.6 * cos(q), 9.6 * sin(q), -13), (12.9 * cos(q), 12.9 * sin(q), -7), (13.3 * cos(q), 13.3 * sin(q), -2), (11.3 * cos(q), 11.3 * sin(q), 3), (6.6 * cos(q), 6.6 * sin(q), 7.2)], .75, GOLD, .14, 6)
    k.put(tube(ring(0, 0, 7.4, 6.6, 6.6, 24), 1.0, 7, True), GOLD, .18); k.put(tube(ring(0, 0, 13.6, 4.6, 4.6, 22), 1.0, 7, True), GOLD, .18); turn(k, [(14.6, 3.4), (18, 3.2), (20.4, 3.9), (21, 3.0)], OAK, .10, n=16)
    k.rod([(0, -4.8, 11.5), (1, -8.5, 13.5), (2, -11.5, 9), (2.5, -12.5, 3)], .7, CORD, .05, 6); k.ball((2.5, -12.6, 1.8), 1.2, GOLD, .2, 6, 8)
    return layer(k.g), view(12, 15, 8, 'front')
ITEMS = dict(armour=['patched_armor', 'light_reinforced_armor', 'crystal_guard', 'hazard_armor', 'industrial_exoshell', 'core_power_armor'], tool=['recycler_glove', 'magnet_breaker', 'terminal_controller'],
             material=['scrap', 'ammo', 'mutant_core', 'bio_crystal', 'alloy_plate', 'broken_coil', 'mutant_herb', 'acid_sac', 'amethyst_gem', 'precision_chip', 'dynamo_core'], flask=['flask'])
NAMES = dict(patched_armor='井工皮甲', light_reinforced_armor='鐵片皮甲', crystal_guard='晶鱗甲', hazard_armor='避穢長袍甲', industrial_exoshell='爐鑄重甲', core_power_armor='守閘騎士甲', recycler_glove='拾荒鉤手', magnet_breaker='磁石鉗', terminal_controller='閘鑰',
             scrap='碎鐵', ammo='矢彈', mutant_core='穢核', bio_crystal='穢晶', alloy_plate='鍛鋼板', broken_coil='舊銅圈', mutant_herb='苦艾', acid_sac='蝕囊', amethyst_gem='響石', precision_chip='古鑰片', dynamo_core='爐心', flask='井水瓶')
WVIEW = {'blade': view(0, -28, 42, 'flat'), 'heavy': view(-8, -24, 42, 'flat'), 'rifle': view(-30, 30, 42, 'side')}
def item(i): return globals()[i]() if i in NAMES else (layer(weapon_geo(i)), WVIEW[WEAPONS[i][1]])
if __name__ == '__main__':
    import sys, os; from arms_icon import *; from PIL import Image
    out = sys.argv[1]; ids = sys.argv[2].split(',') if len(sys.argv) > 2 else list(WEAPONS) + list(NAMES); st = Stage(os.path.join(out, f'i{os.getpid()}.exr')); n = len(ids); C = 7
    sh = Image.new('RGB', (C * 180, ((n + C - 1) // C) * 180), (74, 62, 52))
    for j, i in enumerate(ids):
        L, R = item(i); a = icon(st, L, R); Image.fromarray(a).save(f'{out}/icon_{i}.png', optimize=True); im = Image.fromarray(a); x, y = j % C * 180, j // C * 180; sh.paste(im, (x + 4, y + 4), im); s = im.resize((40, 40), Image.LANCZOS); sh.paste(s, (x + 136, y + 92), s)
        al = a[..., 3] > 0; ys, xs = np.nonzero(al); print('ICON', i, xs.max() - xs.min() + 1, ys.max() - ys.min() + 1, flush=True)
    sh = sh.resize((sh.width * 3 // 2, sh.height * 3 // 2), 0) if n <= 14 else sh; sh.save(f'{out}/contact_icons.png', optimize=True)
