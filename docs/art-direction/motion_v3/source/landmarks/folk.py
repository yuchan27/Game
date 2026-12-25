"""Shared body, clothing helpers and poses for the people of the well village.
Runs on the enemy pipeline (../enemies). 1 unit = 1 px; a person faces +X, left is +Y."""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'enemies'))
os.environ.setdefault('ENEMY_TMP', os.path.join(os.environ.get('TEMP', '/tmp'), 'drywell_folk'))
from biped import *

SKIN = '4a2119 8a4a33 b8744f dba07a f4cba6'
LEATHER = '1c100c 3a2216 5e3a22 855632 ab7a4a'
IRON = '20242c 465062 7c8aa0 c4d2e0'
J = dict(root=(0, 0, 50), chest=(0, 0, 62), neck=(0, 0, 78), head=(1, 0, 82), hip=(0, 5, 48), knee=(.8, 6, 27), ankle=(-1, 6.4, 6), ball=(4, 7, 2), toe=(8.5, 7.6, 2),
         shoulder=(0, 11, 75), elbow=(-1.2, 14, 60.5), wrist=(.6, 15, 47), hand=(1.2, 15, 42.5))
HC = V(2, 0, 89.5)
flip = lambda p, s: V(p[0], p[1] * s, p[2])
STRIDE, DUTY = 46, .6


class Person(Creature):
    def __init__(s, name, mats, **joints):
        super().__init__(name, mats); s.colours = 48; s.J = {**J, 'chains': dict(sk=('pelvis', [(0, 0, 54), (0, 0, 36), (0, 0, 14)]), ck=('chest', [(-4, 0, 76), (-6, 0, 50), (-8, 0, 18)]), tl=('head', [(-6, 0, 90), (-9, 0, 82), (-10, 0, 74)])), **joints}
        skeleton(s, s.J); s.bone('li', 'chest', s.J['hand']); s.bone('ri', 'chest', mirror(s.J['hand'])); s.bone('staff', None, (0, 0, 0))

    def torso(s, mat, w=1.0, belly=0.0, tone=None):
        s.flesh([('chest', 'E', (0, 0, 70), (7 * w, 10.4 * w, 9.6)), ('spine', 'E', (belly * .6, 0, 60), (6.8 * w + belly, 9 * w + belly * .6, 8)), ('pelvis', 'E', (0, 0, 51), (7 * w, 9 * w, 7))], mat, k=2.4, vox=1.0, tone=tone)
    def arms(s, upper, lower, skin, r=(4.5, 3.7, 3.4, 2.6), cuff=None, w=1.0):
        for n, q in SIDES:
            S, E, W, H = (flip(s.J[k], q) for k in ('shoulder', 'elbow', 'wrist', 'hand')); a = n + 'a'
            s.flesh([('chest', S * V(1, .72, 1) + V(0, 0, .5), S, r[0] + .2, r[0] + .2), (a + '1', S, E, r[0], r[1])], upper, k=1.2, vox=.9)
            s.flesh([(a + '2', E, W, r[1] * .96, r[3]), (a + '1', E + (S - E) * .12, E, r[1] * .9, r[1] * .9)], lower, k=1.0, vox=.85)
            s.flesh([(a + '3', W, H + V(.3, 0, .8), 1.9, 2.5), (a + '3', H + V(.6, 0, .6), H + V(1.2, -.4 * q, -2.0), 2.3, 1.7), (a + '3', H + V(1.2, -1.2 * q, 2.0), H + V(2.8, -1.8 * q, -.4), 1.1, .9)], skin, k=.7, vox=.6)
            if cuff: s.lathe(a + '2', E * .22 + W * .78, E * .02 + W * .98, [(0, r[3] + .7), (.5, r[3] + 1.1), (1, r[3] + .9)], cuff, seg=12, tone=.05)
    def legs(s, mat, boot, r=(5.6, 4.3, 3.2), high=.45, top=None):
        for n, q in SIDES:
            H, K, A, B, T = (flip(s.J[k], q) for k in ('hip', 'knee', 'ankle', 'ball', 'toe')); l = n + 'l'
            s.flesh([(l + '1', H, K, r[0], r[1]), (l + '2', K, A, r[1] * .95, r[2])], mat, k=1.2, vox=1.0)
            M = K * high + A * (1 - high)
            s.flesh([(l + '2', M, A, r[2] + 1.25, r[2] + .5), (l + '3', A + V(-1.4, 0, -2), B + V(0, 0, .6), 2.9, 2.5), (l + '3', A, A + V(0, 0, -2), 3.3, 3.0), (l + '4', B + V(0, 0, .3), T, 2.6, 2.1)], boot, k=.9, vox=.8)
            s.lathe(l + '2', M + V(0, 0, -1.0), M + V(0, 0, 1.8), [(0, r[2] + 1.7), (1, r[2] + 2.0)], top or boot, seg=14, tone=.08)
    def face(s, skin, eye='eye', age=0, beard=None, brow='hair', eyes=True, ears=(1, -1), nose=1.0, slim=1.0):
        c = HC; b = 'head'
        s.flesh([(b, 'E', c, (7.2, 6.6, 8.0)), (b, 'E', c + V(1.3, 0, -5.0), (5.2, 4.9 * slim, 4.6)), (b, c + V(5.4, 3.0, -3.0), c + V(5.0, 3.4, -3.4), 1.9, 1.9), (b, c + V(5.4, -3.0, -3.0), c + V(5.0, -3.4, -3.4), 1.9, 1.9),
                 (b, c + V(6.6, 0, .6), c + V(8.3, 0, -2.2), .7, 1.0 * nose), ('neck', (0, 0, 76), (.8, 0, 84), 3.9 * slim, 3.7 * slim)], skin, k=.9, vox=.7, tone=lambda v: np.interp(v[:, 2], (78.5, 79.5, 81, 85, 88, 89), (-.16, -.05, .34, .22, .12, 0)))
        for q in ears: s.ball(b, c + V(-.4, 6.7 * q, -1.2), (1.5, 1.0, 2.2), skin, tone=-.03, nu=8, nv=6)
        if eyes:
            for q in (1, -1):
                s.ball(b, c + V(6.55, 2.9 * q, .15), (.75, 1.4, .85), 'white', nu=10, nv=7); s.ball(b, c + V(7.0, 2.8 * q, .1), (.62, .8, .95), eye, nu=8, nv=6)
                s.tube([c + V(6.6, 4.1 * q, 1.7), c + V(7.25, 2.6 * q, 2.35), c + V(7.3, 1.1 * q, 1.75)], [.5, .75, .5], b, brow, n=7, seg=6)
        s.tube([c + V(6.0, 1.9, -5.5), c + V(6.85, 0, -5.2), c + V(6.0, -1.9, -5.5)], [.4, .6, .4], b, 'lip', n=7, seg=6)
        for q in (1, -1)[:2 if age else 0]: s.tube([c + V(6.6, 2.4 * q, -2.0), c + V(6.2, 3.2 * q, -4.6)], [.3, .3], b, skin, n=4, seg=5, tone=-.22)
    def band(s, bone, z, rx, ry, h, mat, x=0, tone=.04): s.lathe(bone, (x, 0, z - h / 2), (x, 0, z + h / 2), [(0, rx - .3), (.15, rx), (.85, rx), (1, rx - .3)], mat, seg=24, flat=ry / rx, tone=tone)
    def shell(s, bones, Z, RX, RY, mat, X=(0, 0), arc=(0, 2 * math.pi), pleats=11, depth=.05, legs=0.0, nv=12, nu=66, tone=0.0, rag=0.0, seed=1, th=.8, part=None):
        """hanging cloth around the body: a skirt when closed, a coat or cloak when `arc` leaves the front open"""
        rs = np.random.RandomState(seed); full = arc[1] - arc[0] > 6.28; A = np.linspace(arc[0], arc[1], nu, endpoint=not full); t = np.linspace(0, 1, nv); vs, tn, q, side = [], [], [], []
        cut = 1 - rag * np.interp(np.linspace(0, 1, nu), np.linspace(0, 1, 15), rs.rand(15))
        for i, a in enumerate(A):
            f = math.sin(a * pleats + .7 * math.sin(a * 2 + seed)); 
            for v in t * cut[i]:
                k = 1 + depth * f * v; vs.append(V(lerpl(X, v) + lerpl(RX, v) * math.cos(a) * k, lerpl(RY, v) * math.sin(a) * k, lerpl(Z, v))); tn.append(tone + .09 * f * v + (.09 if v > .955 else 0)); q.append(v); side.append(math.sin(a))
        n = len(A); idx = lambda i, j: (i % n) * nv + j; f = [(idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)) for i in range(n if full else n - 1) for j in range(nv - 1)]
        q = np.array(q); side = np.array(side); w = {}; x = q * (len(bones) - 1); L = legs * np.clip(q * 1.3 - .1, 0, 1)
        for i, b in enumerate(bones): w[b] = np.clip(1 - np.abs(x - i), 0, 1) * (1 - L)
        if legs:
            for n_, sg in SIDES: w[n_ + 'l1'] = L * np.clip(.5 + side * sg * 1.6, 0, 1)
        return s.add(vs, f, w, mat, np.array(tn), part)
    def rope(s, pts, r, bone, mat='rope', n=30, tone=0.0): s.tube(pts, [r, r], bone, mat, n=n, seg=6, band=.16, bandn=n // 3, tone=tone)


def pose(c, q, hands=None, item=None, staff=None):
    """body angles come from q; `hands` are chest-space targets, reached with IK so they never drift from what they hold"""
    p = solve(c, q, getattr(c, 'BASE', None)); hands = hands or {}; ch = p.D['chest']; ground = p.D['root'] * 0 + np.eye(4)
    for n, s in SIDES:
        if n in hands:
            t = hands[n]; world = len(t) > 3; T = np.array(t[:3], float) if world else (ch @ np.append(np.array(t, float), 1))[:3]
            p.ik(n + 'a1', n + 'a2', T, ch[:3, :3] @ V(*getattr(c, 'POLE', {}).get(n, (-.7, s, -.55)))); p.fk(n + 'a3')
        r = (item or {}).get(n, (0, 0, 0)); rest = c.bones[n + 'i']['head']; h = p.pt(n + 'a3', rest); R = (np.eye(3) if staff == n else ch[:3, :3]) @ rot(*r); p.D[n + 'i'] = m4(R, h - R @ rest)
    return p
