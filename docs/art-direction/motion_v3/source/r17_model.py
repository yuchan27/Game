"""R-17 procedural knight: geometry library + part list (units ~ screen px at height 96).
Character space: +X forward, +Y left, +Z up. Limb bones hang along local -Z, front = +X."""
import numpy as np
from math import pi, sin, cos, radians

STEEL, STEELD, GOLD, LEATHER, MAIL, CAPE, CAPEIN, BLADE, SLIT, WOOD, GUN, BUCKLE = range(1, 13)
VIAL, GLOW = 13, 14            # v3.1: repair vial fluid, plate lit by it
HOLD = 200  # part ids >= HOLD never used for real parts

# ---- skeleton constants -------------------------------------------------
HIP_Z, HIP_Y = 52.0, 6.6
THIGH, SHIN, ANKLE_Z = 26.0, 25.0, 7.5
LEGX = 5.5                               # leg extension: standing hip = HIP_Z + LEGX
WAIST_Z = 55.0
NECK = np.array([0.0, 0, 79.0])
SHO = np.array([-1.0, 16.2, 75.0])      # left shoulder joint (mirror for right)
UARM, FARM, HANDL = 16.4, 15.4, 5.0
BALL_X = 7.0


class Geo:
    """Accumulates quads/tris with per-face material, part, shade bias and per-vertex bone."""
    def __init__(s):
        s.v, s.f, s.mat, s.part, s.bias, s.bone, s.names = [], [], [], [], [], [], {}
        s.n = 0; s.groups = []
        s.np = 0

    def add(s, bone, V, F, mat, bias=0.0, part=None, group='body'):
        V = np.asarray(V, float).reshape(-1, 3)
        if part is None:
            s.np += 1; part = s.np
        s.v.append(V); s.bone += [bone] * len(V)
        F = [tuple(int(i) + s.n for i in f) for f in F]
        s.f += F
        s.mat += list(mat) if np.ndim(mat) else [mat] * len(F)
        s.bias += list(bias) if np.ndim(bias) else [bias] * len(F)
        s.part += [part] * len(F); s.groups += [group] * len(F)
        s.n += len(V)
        return part

    def newpart(s):
        s.np += 1
        return s.np


def grid_faces(M, N, closed):
    F = []
    for i in range(M - 1):
        for j in range(N if closed else N - 1):
            a, b = i * N + j, i * N + (j + 1) % N
            F.append((a, b, b + N, a + N))
    return F


def ring(cx, cy, z, rx, ry, n=28, e=2.0, bump=None, a0=0, a1=2 * pi, closed=True):
    a = np.linspace(a0, a1, n, endpoint=not closed)
    c, s = np.cos(a), np.sin(a)
    r = (np.abs(c) ** e + np.abs(s) ** e) ** (-1 / e)
    if bump is not None:
        r = r * (1 + bump(a))
    return np.stack([cx + rx * r * c, cy + ry * r * s, np.full(n, z, float)], 1)


def loft(rings, caps=(True, True)):
    """rings: list of (N,3); returns V,F with fan caps."""
    M, N = len(rings), len(rings[0])
    V = np.concatenate(rings); F = grid_faces(M, N, True)
    if caps[0]:
        V = np.vstack([V, rings[0].mean(0)]); k = len(V) - 1
        F += [(k, (j + 1) % N, j) for j in range(N)]
    if caps[1]:
        V = np.vstack([V, rings[-1].mean(0)]); k = len(V) - 1; o = (M - 1) * N
        F += [(k, o + j, o + (j + 1) % N) for j in range(N)]
    return V, F


def tube(path, r, n=8, closed=False, squash=1.0):
    """Sweep a circle on a polyline; r may be per-point."""
    P = np.asarray(path, float); M = len(P)
    r = np.broadcast_to(np.asarray(r, float), (M,))
    if closed:
        T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    else:
        T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
    up = np.array([0.13, 0.21, 0.97]); V = []
    prev = None
    for i in range(M):
        if prev is None:
            a = np.cross(T[i], up)
        else:
            a = prev - T[i] * prev.dot(T[i])
        a /= np.linalg.norm(a) + 1e-9; prev = a
        b = np.cross(T[i], a)
        t = np.arange(n) * 2 * pi / n
        V.append(P[i] + r[i] * (np.cos(t)[:, None] * a + squash * np.sin(t)[:, None] * b))
    F = grid_faces(M, n, True)
    if closed:
        F += [((M - 1) * n + j, (M - 1) * n + (j + 1) % n, (j + 1) % n, j) for j in range(n)]
        return np.concatenate(V), F
    return loft(V)


def shell(P, thick):
    """P: (M,N,3) open patch -> closed plate of given thickness (outer = P)."""
    M, N, _ = P.shape
    du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1)
    n = np.cross(dv, du); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
    Q = P - n * thick
    V = np.concatenate([P.reshape(-1, 3), Q.reshape(-1, 3)]); o = M * N
    F = grid_faces(M, N, False)
    F = F + [tuple(o + i for i in f[::-1]) for f in F]
    e = [i * N for i in range(M)], [i * N + N - 1 for i in range(M)], list(range(N)), list(range((M - 1) * N, M * N))
    for L in e:
        F += [(L[i], L[i + 1], L[i + 1] + o, L[i] + o) for i in range(len(L) - 1)]
    return V, F, n


def sphere(c, r, nu=10, nv=14):
    r = np.broadcast_to(np.asarray(r, float), (3,))
    R = []
    for i in range(nu):
        t = pi * (i + 0.5) / nu
        a = np.arange(nv) * 2 * pi / nv
        R.append(np.stack([c[0] + r[0] * sin(t) * np.cos(a), c[1] + r[1] * sin(t) * np.sin(a), np.full(nv, c[2] - r[2] * cos(t))], 1))
    return loft(R)


def bevel_box(c, h, b):
    """Box with chamfered edges (centre c, half extents h, bevel b)."""
    c, h = np.asarray(c, float), np.asarray(h, float)
    def rr(z, ix, iy):
        x, y = h[0] - ix, h[1] - iy
        p = [(x, y - b), (x - b, y), (-x + b, y), (-x, y - b), (-x, -y + b), (-x + b, -y), (x - b, -y), (x, -y + b)]
        return np.array([(c[0] + q[0], c[1] + q[1], z) for q in p])
    return loft([rr(c[2] - h[2], b, b), rr(c[2] - h[2] + b, 0, 0), rr(c[2] + h[2] - b, 0, 0), rr(c[2] + h[2], b, b)])


def rot(axis, a):
    c, s = cos(a), sin(a)
    return {'x': np.array([[1, 0, 0], [0, c, -s], [0, s, c]]), 'y': np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]),
            'z': np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])}[axis]


def M4(R=np.eye(3), t=(0, 0, 0)):
    m = np.eye(4); m[:3, :3] = R; m[:3, 3] = t
    return m


# ======================================================================
def build_helm(g):
    B = 'head'
    # local to neck pivot (0,0,79) -> z here is absolute rest height
    z0, z1 = 77.5, 97.5                                  # v3.1: 20 % lower than v3 (was 102.5)
    hz = lambda z: z0 + (z - z0) * .80
    def rad(z):
        t = (z - z0) / (z1 - z0)
        return 9.5 - 0.8 * t, 8.9 - 0.8 * t                 # slight upward taper
    keel = lambda a: 0.10 * np.exp(-(np.angle(np.exp(1j * a)) / 0.30) ** 2)  # ridged face plate
    def rg(z, d=0.0, n=40, **k):
        rx, ry = rad(z)
        return ring(0.2, 0, z, rx + d, ry + d, n, 2.25, keel, **k)
    V, F = loft([rg(z0), rg(z0 + 5), rg(z0 + 10), rg(z0 + 15), rg(z1 - 1.0), rg(z1 - .25, -.5)], (True, False))
    g.add(B, V, F, STEEL)
    # crown: recessed flat lid with rolled edge
    V, F = loft([rg(z1 - .25, -.5), rg(z1, -1.2), rg(z1 + .05, -5), ], (False, True))
    g.add(B, V, F, STEEL, -.10)
    V, F = tube(rg(z1 - .5, 0.05), .75, 6, True); g.add(B, V, F, STEEL, .16)
    for z, d, b in ((z1 - 3.6, .28, .04), (z0 + 1.0, .55, .08)):       # reinforcing bands
        V, F = loft([rg(z - 1.1, 0), rg(z - 1.0, d), rg(z + 1.0, d), rg(z + 1.1, 0)], (False, False))
        g.add(B, V, F, STEEL, b)
    def patch(a0, a1, z, d, m, bias=0, na=10, h=1, bone=B, part=None, zt=None):
        """curved strip hugging the helm between two z-profiles"""
        a = np.linspace(a0, a1, na)
        lo, hi = np.broadcast_to(z[0], (na,)), np.broadcast_to(z[1], (na,))
        P = np.zeros((3, na, 3))
        for j in range(na):
            for i, zz in enumerate((lo[j], (lo[j] + hi[j]) / 2, hi[j])):
                rx, ry = rad(zz); e = 2.25; c_, s_ = np.cos(a[j]), np.sin(a[j])
                r = (abs(c_) ** e + abs(s_) ** e) ** (-1 / e) * (1 + keel(a[j]))
                P[i, j] = (0.2 + (rx + d) * r * c_, (ry + d) * r * s_, zz)
        V, F, _ = shell(P, d + .3)
        return g.add(bone, V, F, m, bias, part)
    # gold cross: tall bar, flared arms, slit immediately beneath the arms
    patch(-.15, .15, (z0 + .4, z1 - 1.2), .8, GOLD, 0.14, 6)
    for s in (1, -1):
        a = np.linspace(.10, 1.12, 12)
        zc = hz(92.6)
        flare = 1.0 + .55 * ((a - .1) / 1.02) ** 2
        aa = (s * a) if s > 0 else (s * a)[::-1]
        fl = flare if s > 0 else flare[::-1]
        patch(aa[0], aa[-1], (zc - fl, zc + fl), .7, GOLD, 0.06, 12)
        patch(*(sorted((s * .16, s * .98))), (zc - 3.5, zc - 1.0), .12, SLIT, 0, 10)
        a = np.linspace(.16, 1.06, 10); aa = (s * a) if s > 0 else (s * a)[::-1]
        patch(aa[0], aa[-1], (zc - 4.4, zc - 3.4), .5, GOLD, -.22, 10)
    for s in (1, -1):                                                  # breaths
        for k, a in enumerate((.42, .62, .82)):
            for z in (81.6, 84.2):
                rx, ry = rad(z)
                c = (0.2 + (rx + .1) * cos(a), s * (ry + .1) * sin(a), z)
                V, F = sphere(c, .62, 5, 6); g.add(B, V, F, SLIT)
    for a in np.arange(12) * 2 * pi / 12 + pi / 12:                    # rivets in the band
        rx, ry = rad(z1 - 4.2)
        V, F = sphere(((rx + .55) * cos(a), (ry + .55) * sin(a), z1 - 3.6), .55, 5, 6); g.add(B, V, F, GOLD, .1)


def build_torso(g):
    B = 'chest'
    keel = lambda a: 0.07 * np.exp(-(np.angle(np.exp(1j * a)) / 0.22) ** 2)
    R = [ring(0, 0, 54, 7.6, 10.4, 40, 2.3), ring(0, 0, 58, 7.8, 10.8, 40, 2.3),
         ring(.3, 0, 63, 9.4, 12.8, 40, 2.3, keel), ring(.6, 0, 68, 10.9, 14.6, 40, 2.35, keel),
         ring(.5, 0, 72, 10.9, 15.0, 40, 2.4, keel), ring(0, 0, 76, 9.6, 14.2, 40, 2.4, keel),
         ring(-.4, 0, 79, 8.0, 11.6, 40, 2.3), ring(-.4, 0, 80.5, 6.5, 8.0, 40)]
    V, F = loft(R); g.add(B, V, F, STEEL)
    # plackart: overlapping belly plate whose upper edge arches to a point
    na = 26; a = np.linspace(-1.35, 1.35, na)
    top = 63.2 + 4.2 * np.exp(-(a / .42) ** 2) - 1.2 * np.abs(a)
    P = np.zeros((7, na, 3))
    for j in range(na):
        for i in range(7):
            z = 56.5 + (top[j] - 56.5) * i / 6
            t = np.interp(z, [56, 58, 63, 68], [0, .15, .55, 1]); rx = 8.4 + 3.1 * t; ry = 11.3 + 3.8 * t
            e = 2.3; r = (abs(cos(a[j])) ** e + abs(sin(a[j])) ** e) ** (-1 / e) * (1 + keel(a[j]))
            P[i, j] = (.4 + rx * r * cos(a[j]), ry * r * sin(a[j]), z)
    V, F, _ = shell(P, .9); pid = g.add(B, V, F, STEEL, -.04)
    V, F = tube(P[-1] + [0, 0, .6], .55, 6); g.add(B, V, F, STEEL, -.45, pid)
    V, F = tube(P[-1] - [0, 0, .5], .5, 6); g.add(B, V, F, STEEL, .22, pid)
    # gold neckline + standing gorget
    V, F = tube(ring(.6, 0, 79.4, 8.9, 11.0, 32), .85, 6, True)
    V[:, 2] -= .28 * np.clip(V[:, 0], 0, 99); g.add(B, V, F, GOLD, .04)
    V, F = loft([ring(0, 0, 78, 8.6, 9.4, 28), ring(0, 0, 82, 7.7, 8.4, 28)], (False, False)); g.add(B, V, F, MAIL, .05)
    # v3.1 standing collar: wider than the helm, dips in front, hides the helm base from the side and behind
    cz = lambda a: 82.6 - 1.9 * np.clip(np.cos(a), 0, 1) ** 2 + 1.0 * np.clip(-np.cos(a), 0, 1)
    a = np.linspace(0, 2 * pi, 36, endpoint=False); lo = ring(-.2, 0, 78.2, 9.6, 11.6, 36, 2.2); hi = ring(0, 0, 80, 11.0, 11.0, 36, 2.2); hi[:, 2] = cz(a); inn = ring(0, 0, 80, 10.1, 10.1, 36, 2.2); inn[:, 2] = cz(a) - .2; dn = ring(0, 0, 79, 9.6, 9.6, 36, 2.2)
    V, F = loft([lo, (lo + hi) / 2 + [0, 0, -.3], hi, inn, dn], (False, False)); g.add(B, V, F, STEEL, .02)
    V, F = tube(hi, .8, 6, True); g.add(B, V, F, GOLD, .04)
    for s in (1, -1):                                                 # chest rivets
        for z, a in ((74.5, .85), (60, 1.0)):
            V, F = sphere((.4 + 11.3 * cos(a), s * 14.6 * sin(a) * (.8 if z < 65 else 1), z), .6, 5, 6)
            g.add(B, V, F, GOLD, .1)


def build_belt(g):
    B = 'belt'
    V, F = loft([ring(0, 0, 50, 8.2, 10.6, 28), ring(0, 0, 55, 8.0, 10.8, 28)]); g.add(B, V, F, MAIL)
    V, F = loft([ring(0, 0, 52.4, 9.4, 12.0, 36), ring(0, 0, 53.0, 10.2, 12.8, 36), ring(0, 0, 57.4, 9.9, 12.5, 36),
                 ring(0, 0, 58.0, 9.2, 11.9, 36)]); g.add(B, V, F, LEATHER, .05)
    V, F = bevel_box((10.6, 0, 55.3), (.8, 2.9, 2.6), .5); g.add(B, V, F, BUCKLE, .22)
    V, F = bevel_box((11.4, 0, 55.3), (.35, 1.3, 1.0), .2); g.add(B, V, F, LEATHER, -.35)
    # pouch (left hip) and trailing strap
    V, F = bevel_box((3.4, 13.6, 51.2), (3.0, 2.1, 3.4), .9); g.add(B, V, F, LEATHER, -.02)
    V, F = bevel_box((3.5, 14.0, 53.4), (3.3, 2.3, 1.5), .7); g.add(B, V, F, LEATHER, .16)
    V, F = sphere((4.0, 16.3, 52.4), .75, 5, 6); g.add(B, V, F, GOLD, .15)
    V, F = bevel_box((8.6, 5.2, 50.6), (.6, 1.1, 4.0), .3); g.add(B, V, F, LEATHER, -.10)
    # tassets: flared pointed plates with gilt hems, two lames each
    specs = [('tasFL', .60, .56, 41.0, 1), ('tasFR', -.60, .56, 41.0, 1), ('tasL', 1.62, .44, 41.8, 0), ('tasR', -1.62, .44, 41.8, 0),
             ('tasBL', 2.62, .54, 41.4, 0), ('tasBR', -2.62, .54, 41.4, 0)]
    for name, ac, hw, zb, front in specs:
        na, nz = 13, 8
        a = np.linspace(ac - hw, ac + hw, na); u = np.linspace(-1, 1, na)
        if front:  # inverted V gap between the front pair, outer corner lowest
            uu = u if ac > 0 else -u
            zlow = zb + 1.7 - 2.6 * (1 - np.abs(uu - .25) ** 1.4 * .8) + 1.0 * (uu < -.8)
        else:
            zlow = zb + 2.6 * np.abs(u) ** 1.5 - .6
        P = np.zeros((nz, na, 3))
        for j in range(na):
            for i in range(nz):
                t = i / (nz - 1); z = 54.2 + (zlow[j] - 54.2) * t
                fl = 1 + .26 * t ** 1.15; bul = .035 * (1 - u[j] ** 2)
                if front: aj = a[j] + np.sign(ac) * .17 * t * (1 - uu[j]) ** 1.0 - np.sign(ac) * .0
                else: aj = a[j]
                P[nz - 1 - i, j] = (9.0 * fl * (1 + bul) * cos(aj), 12.0 * fl * (1 + bul) * sin(aj), z)
        V, F, _ = shell(P, .9); pid = g.add(name, V, F, STEEL, -.07)
        edge = np.concatenate([P[::-1, 0][3:], P[0, 1:-1], P[:, -1][:-3]])
        V, F = tube(edge, .72, 6); g.add(name, V, F, GOLD, .05)
        q = P[4] * [1.02, 1.02, 1]
        V, F = tube(q, .33, 5); g.add(name, V, F, STEEL, -.34, pid)   # lame seam


def cap(c, rad, axis, polar, n=28, m=9, shape=None):
    """ellipsoid cap about `axis` up to polar angle; returns grid rows pole->rim"""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    x = np.cross([0, 1, 0] if abs(axis[1]) < .9 else [1, 0, 0], axis); x /= np.linalg.norm(x); y = np.cross(axis, x)
    rows = []
    for i in range(m):
        th = np.full(n, polar * (i + .02) / (m - 1)); a = np.arange(n) * 2 * pi / n
        if shape is not None:
            th = th * (1 + shape(a, x, y) * (i / (m - 1)) ** 2)
        d = np.cos(th)[:, None] * axis + np.sin(th)[:, None] * (np.cos(a)[:, None] * x + np.sin(a)[:, None] * y)
        rows.append(np.asarray(c) + d * np.asarray(rad))
    return rows


def build_arm(g, s):
    S = 'L' if s > 0 else 'R'
    # pauldron (rides on the clavicle bone; origin = shoulder joint)
    B = 'sho' + S
    for k, (dz, dr, pol) in enumerate(((-4.4, -1.6, 1.42), (-2.2, -.7, 1.42))):   # two lower lames
        rows = cap((0.2, s * .6, dz), (8.5 + dr, 8.1 + dr, 8.8 + dr), (0, s * .86, .55), pol, 28, 8)
        V, F = loft(rows[::-1], (False, True)); g.add(B, V, F, STEEL, -.10 + .05 * k)
        V, F = tube(rows[-1], .38, 5, True); g.add(B, V, F, GOLD, -.18)
    drop = lambda a, x, y: .22 * np.clip(-(np.cos(a) * x[2] + np.sin(a) * y[2]), 0, 1) ** 2
    ax = (.06, s * .64, .77)
    rows = cap((0, -s * .4, .4), (9.0, 8.9, 9.2), ax, 1.36, 36, 12, drop)
    V, F = loft(rows[::-1], (False, True)); pid = g.add(B, V, F, STEEL, .0)
    V, F = tube(rows[-1], 1.25, 8, True); g.add(B, V, F, GOLD, .06)
    for el, lo, hi in ((.30, .30, 2.84), (-.22, .15, 2.99)):                 # horizontal lame steps on the outer face
        b = np.linspace(lo, hi, 15); c_ = cos(el)
        L = np.stack([9.0 * c_ * np.cos(b), -s * .4 + s * 8.9 * c_ * np.sin(b), .4 + 9.2 * sin(el) - .6 * np.sin(b) ** 4], 1)
        V, F = tube(L, .62, 6); g.add(B, V, F, STEEL, -.40, pid)
        V, F = tube(L * [1.03, 1.03, 1] - [0, 0, 1.0], .55, 6); g.add(B, V, F, STEEL, .16, pid)
    rid = np.array([(0, s * (9.1 * sin(t) + .1), 9.1 * cos(t) + .5) for t in np.linspace(-.15, 1.15, 9)])   # medial keel
    V, F = tube(rid, .55, 6); g.add(B, V, F, STEEL, .26, pid)
    # haute-piece: upstanding gilt collar guarding the neck
    a = np.linspace(-1.0, 1.0, 9); P = np.array([[(7.6 * sin(q), s * (-7.4 + 1.6 * (1 - cos(q)) * 2 + .5 * h), 5.0 + (4.6 * cos(q * .9)) * h) for q in a] for h in (0, .5, 1)])
    V, F, _ = shell(P[:, ::int(-s)], .8); g.add(B, V, F, STEEL, .02)
    V, F = tube(P[-1], .7, 6); g.add(B, V, F, GOLD, .08)
    # upper arm: mail sleeve + rerebrace plate
    B = 'ua' + S
    V, F = loft([ring(0, 0, 1, 4.6, 4.6, 18), ring(0, 0, -8, 4.5, 4.6, 18), ring(0, 0, -UARM, 3.8, 3.9, 18)]); g.add(B, V, F, MAIL, .06)
    V, F = loft([ring(0, s * .3, -6.4, 5.1, 5.2, 20), ring(0, s * .3, -9.8, 5.0, 5.1, 20), ring(0, s * .3, -11.4, 4.7, 4.8, 20)]); g.add(B, V, F, STEELD, .06)
    # elbow couter
    B = 'fa' + S
    rows = cap((-.5, s * .3, 0), (5.3, 5.3, 5.2), (-.75, s * .62, .12), 1.45, 22, 8)
    V, F = loft(rows[::-1], (False, True)); g.add(B, V, F, STEEL, .08)
    V, F = tube(rows[-1], .72, 6, True); g.add(B, V, F, GOLD)
    V, F = sphere((0, 0, 0), 4.3, 8, 14); g.add(B, V, F, MAIL)
    # vambrace
    V, F = loft([ring(0, 0, -1.5, 4.2, 4.2, 22), ring(.1, 0, -4.5, 5.1, 5.0, 22), ring(.1, 0, -8, 4.9, 4.8, 22), ring(0, 0, -FARM + .5, 3.7, 3.7, 22)])
    g.add(B, V, F, STEEL, .03)
    V, F = tube(ring(0, 0, -3.2, 5.0, 4.9, 20), .62, 6, True); g.add(B, V, F, GOLD, -.02)
    V, F = tube(np.stack([[5.0, 0, -4.6], [4.95, 0, -8], [3.9, 0, -13]]), .3, 5); g.add(B, V, F, STEEL, .22)
    # gauntlet: local X = gripped axis (thumb side +), +Z -> wrist
    B = 'hand' + S
    V, F = loft([ring(0, 0, 6.6, 4.9, 4.7, 20), ring(0, 0, 5.4, 4.6, 4.4, 20), ring(0, 0, 3.2, 3.6, 3.4, 20)]); g.add(B, V, F, STEEL, .06)
    V, F = tube(ring(0, 0, 6.5, 4.9, 4.7, 20), .68, 6, True); g.add(B, V, F, GOLD, .05)
    V, F = bevel_box((0, 0, 1.0), (3.6, 3.3, 3.4), 1.1); g.add(B, V, F, STEELD, .16)
    for i in range(4):
        x = -2.9 + 1.95 * i
        V, F = tube(np.array([[x, 3.0, 1.5], [x, 3.4, -.8], [x, 1.9, -3.0], [x, -.8, -3.4], [x, -2.9, -2.2]]), 1.0, 6); g.add(B, V, F, STEELD, .10 if i % 2 else .22)
    V, F = tube(np.array([[2.6, -2.6, 2.4], [4.0, -3.0, .4], [3.9, -1.2, -2.0]]), 1.05, 6); g.add(B, V, F, STEELD, .18)


def build_leg(g, s):
    S = 'L' if s > 0 else 'R'
    B = 'th' + S
    V, F = loft([ring(0, 0, 2.5, 6.0, 6.0, 22), ring(0, 0, -4, 6.6, 6.2, 22), ring(.2, 0, -14, 6.0, 5.6, 22), ring(.1, 0, -THIGH, 4.7, 4.6, 22)]); g.add(B, V, F, MAIL, .10)
    na = 17; a = np.linspace(-1.9, 1.9, na) + s * .35; zs = np.linspace(-THIGH + 2.0, -3, 7)
    P = np.array([[((r := np.interp(z, [-24, -12, -4, 0], [5.3, 6.7, 7.2, 6.8])) * cos(q) * 1.02 + .2, r * .96 * sin(q), z - .9 * cos(q - s * .35)) for q in a] for z in zs])
    V, F, _ = shell(P, .8); g.add(B, V, F, STEELD, .10)
    V, F = tube(P[3] * [1.02, 1.02, 1], .32, 5); g.add(B, V, F, STEELD, -.22)
    # knee
    B = 'sh' + S
    V, F = sphere((0, 0, 0), 4.7, 8, 16); g.add(B, V, F, MAIL)
    rows = cap((.3, s * .1, .2), (6.2, 5.9, 6.6), (.96, s * .12, .10), 1.30, 26, 9)
    B2 = 'kn' + S
    V, F = loft(rows[::-1], (False, True)); g.add(B2, V, F, STEEL, .10)
    V, F = tube(rows[-1], .95, 7, True); g.add(B2, V, F, GOLD, .02)
    V, F = tube(np.stack([rows[5][k] for k in range(26)]), .28, 5, True); g.add(B2, V, F, STEEL, -.2)
    # greave
    keel = lambda a: .11 * np.exp(-(np.angle(np.exp(1j * a)) / .32) ** 2)
    V, F = loft([ring(.1, 0, -2.2, 4.9, 4.7, 26, 2, keel), ring(-.2, 0, -7.4, 5.7, 5.4, 26, 2, keel), ring(-.3, 0, -12.5, 5.3, 5.0, 26, 2, keel),
                 ring(0, 0, -19.5, 4.0, 3.8, 26, 2, keel), ring(.2, 0, -SHIN + 1.2, 4.3, 4.0, 26, 2, keel)]); g.add(B, V, F, STEEL, .03)
    V, F = tube(ring(.2, 0, -SHIN + 1.8, 4.6, 4.2, 22, 2, keel), .8, 6, True); g.add(B, V, F, GOLD)
    V, F = tube(ring(.1, 0, -3.8, 5.4, 5.1, 22, 2, keel), .5, 6, True); g.add(B, V, F, GOLD, -.12)
    # sabaton: heel block, instep lames, pointed toe on its own bone. Origin = ankle.
    B = 'ft' + S; z0 = -ANKLE_Z
    V, F = sphere((0, 0, 0), 3.9, 8, 14); g.add(B, V, F, MAIL)
    def sec(x, w, h, zc=0.0):
        t = np.linspace(0, 2 * pi, 18, endpoint=False); c, q = np.cos(t), np.sin(t)
        y = w * np.sign(c) * np.abs(c) ** .8; z = np.where(q > 0, h * q, 0.0) + z0 + .02 * (q < 0)
        return np.stack([np.full(18, x), y, z + zc], 1)
    V, F = loft([sec(-5.4, 2.4, 3.8), sec(-4.4, 3.7, 6.4), sec(-1, 4.2, 7.6), sec(3.4, 4.3, 6.6)]); g.add(B, V, F, STEEL)
    V, F = loft([sec(2.0, 4.5, 6.8), sec(5.4, 4.6, 5.3)]); g.add(B, V, F, STEEL, .06)
    V, F = loft([sec(4.6, 4.6, 5.4), sec(8.0, 4.5, 4.4)]); g.add(B, V, F, STEEL, .10)
    B = 'toe' + S
    V, F = loft([sec(6.8, 4.55, 4.5), sec(9.6, 4.2, 3.9), sec(12.4, 2.9, 2.9), sec(14.6, .8, 1.6)]); g.add(B, V, F, STEEL, .12)
    V, F = tube(sec(7.0, 4.6, 4.6)[:10], .45, 5); g.add(B, V, F, GOLD, -.05)


def build_pelvis(g):
    B = 'pelvis'
    V, F = loft([ring(0, 0, 44.5, 4.5, 5.5, 26), ring(0, 0, 47.5, 7.2, 9.6, 26), ring(0, 0, 53, 7.6, 10.4, 26), ring(0, 0, 57, 7.4, 10.2, 26)]); g.add(B, V, F, MAIL, .04)


def build_sword(g):
    B, G = 'weapon', 'blade'                                         # +X tip, flat normal = Z, grip centre at origin
    L0, L1 = 5.2, 45.0
    def sec(x, w, t):
        return np.array([(x, w, 0), (x, .05, t), (x, -.05, t), (x, -w, 0), (x, -.05, -t), (x, .05, -t)])
    V, F = loft([sec(L0, 2.5, 1.0), sec(L0 + 24, 2.2, 1.0), sec(L1 - 6.5, 1.9, .9), sec(L1 - 2.5, 1.1, .7), sec(L1, .15, .2)]); g.add(B, V, F, BLADE, [(.12 if V[list(f), 1].mean() > .01 else -.24) for f in F], group=G)
    V, F = tube(np.array([[6.0, 7.6, 0], [5.0, 6.0, 0], [4.4, 2.6, 0], [4.3, 0, 0], [4.4, -2.6, 0], [5.0, -6.0, 0], [6.0, -7.6, 0]]), [1.5, 1.2, 1.15, 1.35, 1.15, 1.2, 1.5], 8); g.add(B, V, F, GOLD, .05, group=G)
    V, F = tube(np.array([[-5, 0, 0], [0, 0, 0], [4, 0, 0]]), 1.25, 8); g.add(B, V, F, LEATHER, group=G)
    V, F = sphere((-6.2, 0, 0), 1.9, 7, 10); g.add(B, V, F, GOLD, .05, group=G)


def build_rifle(g):
    B, G = 'weapon', 'rifle'                                         # +X muzzle, +Z up, trigger grip at origin (z -2.4 below bore)
    zb = 2.4
    def sec(x, y, zl, zh):
        t = np.linspace(0, 2 * pi, 14, endpoint=False); e = .7
        return np.stack([np.full(14, x), y * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** e, (zl + zh) / 2 + (zh - zl) / 2 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** e], 1)
    V, F = loft([sec(-15, 1.9, -4.6, 3.4), sec(-13, 2.1, -4.8, 3.6), sec(-6, 1.9, -2.6, 3.2), sec(-2.5, 1.7, -1.9, 2.0), sec(2, 1.9, -1.8, 2.6), sec(5, 2.0, -1.0, 2.6)]); g.add(B, V, F, WOOD, .05, group=G)
    V, F = loft([sec(-15.9, 1.9, -4.7, 3.5), sec(-14.7, 2.2, -4.9, 3.7)]); g.add(B, V, F, GOLD, -.05, group=G)
    V, F = bevel_box((5.5, 0, zb + .9), (6.5, 1.9, 2.1), .6); g.add(B, V, F, GUN, .12, group=G)          # receiver
    V, F = tube(np.array([[2, 0, zb + 3.9], [9, 0, zb + 3.9]]), 1.0, 8); g.add(B, V, F, GUN, .25, group=G)   # sight block
    V, F = tube(np.array([[7, -1.6, zb + 1.2], [7, -4.2, zb + .4]]), .7, 6); g.add(B, V, F, GUN, .3, group=G)  # bolt handle
    V, F = loft([sec(11, 2.1, -2.0, 3.0), sec(20, 2.3, -1.9, 3.2), sec(31.5, 1.9, -1.0, 3.0), sec(33.5, 1.4, .4, 3.0)]); g.add(B, V, F, WOOD, .08, group=G)
    V, F = tube(np.array([[10, 0, zb + 1.4], [38, 0, zb + 1.4]]), [1.25, 1.1], 9); g.add(B, V, F, GUN, .10, group=G)
    for x in (12.6, 30.0):
        V, F = loft([sec(x - .9, 2.2, -.7, 5.2), sec(x + .9, 2.2, -.7, 5.2)]); g.add(B, V, F, GOLD, .02, group=G)
    V, F = tube(np.array([[34.6, 0, zb + 1.4], [38.6, 0, zb + 1.4]]), 1.95, 9); g.add(B, V, F, GUN, .22, group=G)
    V, F = sphere((38.75, 0, zb + 1.4), (.3, 1.0, 1.0), 5, 8); g.add(B, V, F, SLIT, group=G)
    V, F = bevel_box((36, 0, zb + 4.0), (.6, .5, 1.3), .2); g.add(B, V, F, GOLD, 0, group=G)
    V, F = tube(np.array([[1.4, 0, -2], [3, 0, -4.0], [6, 0, -3.6], [7, 0, -.8]]), .5, 5); g.add(B, V, F, GUN, .1, group=G)


def build_hammer(g):
    B, G = 'weapon', 'heavy'                                         # +X head; main grip at origin; head axis = Y
    V, F = tube(np.array([[-9, 0, 0], [0, 0, 0], [37, 0, 0]]), 1.55, 9); g.add(B, V, F, WOOD, .06, group=G)
    for x in np.arange(-7, 27, 3.1):
        V, F = tube(np.array([[x, 0, 0], [x + .9, 0, 0]]), 1.75, 8); g.add(B, V, F, LEATHER, -.05, group=G)
    V, F = sphere((-9.6, 0, 0), 2.1, 7, 10); g.add(B, V, F, GOLD, group=G)
    V, F = tube(np.array([[28.5, 0, 0], [33.5, 0, 0]]), [2.3, 2.9], 10); g.add(B, V, F, GOLD, .05, group=G)
    c = 39.0
    def oct(y, r):
        a = np.arange(12) * pi / 6 + pi / 12
        return np.stack([c + r * np.cos(a), np.full(12, y), r * np.sin(a)], 1)
    V, F = loft([oct(9.4, 5.4), oct(8.6, 6.3), oct(-8.6, 6.3), oct(-9.4, 5.4)]); g.add(B, V, F, STEELD, .22, group=G)
    for y in (6.9, -6.9):
        V, F = loft([oct(y + 1.0, 6.9), oct(y - 1.0, 6.9)], (True, True)); g.add(B, V, F, GOLD, .02, group=G)
    for a in range(4):
        for y in (3.2, -3.2):
            q = a * pi / 2 + pi / 4
            V, F = sphere((c + 6.4 * cos(q), y, 6.4 * sin(q)), .95, 5, 6); g.add(B, V, F, GOLD, .1, group=G)
    V, F = sphere((c + 6.6, 0, 0), (1.6, 2, 2), 5, 8); g.add(B, V, F, GOLD, .05, group=G)


def build_vial(g):
    """repair vial held in the left fist: +X = needle, glass between two gilt caps"""
    B, G = 'vial', 'vial'
    V, F = tube(np.array([[2.6, 0, 0], [4.4, 0, 0]]), 1.7, 8); g.add(B, V, F, GOLD, .05, group=G)
    V, F = tube(np.array([[4.2, 0, 0], [5.0, 0, 0], [10.4, 0, 0], [11.4, 0, 0]]), [1.9, 2.7, 2.7, 1.6], 10); g.add(B, V, F, VIAL, group=G)
    V, F = tube(np.array([[11.2, 0, 0], [12.2, 0, 0]]), 1.7, 8); g.add(B, V, F, GOLD, .05, group=G)
    V, F = tube(np.array([[12.0, 0, 0], [15.4, 0, 0]]), [.7, .3], 6); g.add(B, V, F, BLADE, group=G)
    V, F = tube(np.array([[-2.6, 0, 0], [-4.6, 0, 0]]), 1.9, 8); g.add(B, V, F, GOLD, .1, group=G)


def build_all():
    """dict of named geometry blocks"""
    out = {}
    def mk(name, *fs):
        g = Geo()
        for f in fs: f(g)
        out[name] = g
    mk('legs', build_pelvis, lambda g: build_leg(g, 1), lambda g: build_leg(g, -1))
    mk('upper', build_belt, build_torso, build_helm, lambda g: build_arm(g, 1), lambda g: build_arm(g, -1))
    mk('blade', build_sword); mk('rifle', build_rifle); mk('heavy', build_hammer); mk('vial', build_vial)
    return out
