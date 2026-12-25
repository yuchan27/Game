"""Villager body kit on top of the enemy pipeline (enemies_lib.py / biped.py are used unmodified).
One model, two levels of detail: hi=False for the 16-facing sprites, hi=True for the 192 px portraits.
Units: 1 unit = 1 sprite pixel.  +X front, +Y the character's own left, +Z up."""
from biped import *
from enemies_lib import _prim, _smax
from skimage.measure import marching_cubes
rad = math.radians
def E_(bone, c, r, *pitch): return (bone, 'E', tuple(c), tuple(r), *pitch)
def C_(bone, a, b, ra, rb=None): return (bone, tuple(a), tuple(b), ra, ra if rb is None else rb)
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)

class Field:
    """ordered signed-distance ops: (prim, k) adds, (prim, k, '-') carves"""
    def __init__(s, ops): s.ops = list(ops)
    def __call__(s, P):
        d = None
        for o in s.ops:
            q = _prim(P, o[0])
            if len(o) > 2: d = _smax(d, -q, max(o[1], .01))
            else: d = q if d is None else smin(d, q, o[1])
        return d
    def hit(s, o, d, t1=30.0, n=240):
        """first surface point along rays o + t d (arrays allowed)"""
        o = np.atleast_2d(np.asarray(o, float)); d = np.asarray(d, float); d = np.broadcast_to(d, o.shape); d = d / np.linalg.norm(d, axis=1, keepdims=True); t = np.linspace(0, t1, n)
        v = s(o[:, None] + t[None, :, None] * d[:, None]) < 0; i = np.where(v.any(1), v.argmax(1), n - 1); r = o + t[i][:, None] * d; return r[0] if len(r) == 1 else r
    def front(s, y, z): return s.hit(np.stack([np.full(np.shape(y), 18.0), np.asarray(y, float), np.asarray(z, float)], -1), (-1, 0, 0))

def smooth(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def _narrow(fn, G, vox, q=4):
    """evaluate the field only near its surface; elsewhere a coarse sign is enough for marching cubes"""
    from scipy.ndimage import zoom, minimum_filter
    c = fn(G[::q, ::q, ::q]); near = np.abs(c) < vox * q * 1.6 + .55; near |= minimum_filter(c, 3) * -minimum_filter(-c, 3) < 0
    up = lambda a: np.repeat(np.repeat(np.repeat(a, q, 0), q, 1), q, 2)[:G.shape[0], :G.shape[1], :G.shape[2]]
    from scipy.ndimage import maximum_filter
    m = up(maximum_filter(near, 2, origin=0) | maximum_filter(near, 3)); d = up(c).astype(np.float32); d[m] = fn(G[m]); return d
class Human(Creature):
    def __init__(s, name, mats, hi=False): super().__init__(name, mats); s.hi = hi; s.S = 1.0; s.fr = None; s.tips = {}
    def add(s, verts, faces, w, mat, tone=0.0, part=None):
        verts = np.asarray(verts, float)
        if s.fr is not None: k, o = s.fr; verts = verts * k + o
        return super().add(verts, faces, w, mat, tone, part)
    # -- sculpting
    def sculpt(s, ops, mat, vox=1.0, tone=None, paint=None, disp=None, part=None, kw=1.2, lo=None, hi=None, w=None):
        """marching cubes of a Field; paint(centroids) -> material name per face"""
        F = ops if isinstance(ops, Field) else Field(ops); a, b = [], []
        for o in F.ops:
            if len(o) > 2: continue
            p = o[0]
            if isinstance(p[1], str): r = max(p[3]) if len(p) > 4 else np.array(p[3]); a.append(np.array(p[2]) - r); b.append(np.array(p[2]) + r)
            else: r = max(p[3], p[4]); q = np.array([p[1], p[2]], float); a.append(q.min(0) - r); b.append(q.max(0) + r)
        a = np.min(a, 0) - 1 - 2 * vox; b = np.max(b, 0) + 1 + 2 * vox
        if lo is not None: a = np.maximum(a, lo)
        if hi is not None: b = np.minimum(b, hi)
        G = np.stack(np.meshgrid(*[np.arange(a[i], b[i] + vox, vox) for i in range(3)], indexing='ij'), -1).astype(np.float32); fn = (lambda P: F(P) + disp(P)) if disp is not None else F
        d = fn(G) if G[..., 0].size < 6e4 else _narrow(fn, G, vox)
        v, f, _, _ = marching_cubes(d.astype(np.float32), 0.0); v = v * vox + a
        if w is None:
            bn = {}
            for o in F.ops:
                if len(o) < 3: q = _prim(v, o[0]); bn[o[0][0]] = np.minimum(bn[o[0][0]], q) if o[0][0] in bn else q
            m = np.min(list(bn.values()), 0); e = {k: np.exp(-(q - m) / kw) for k, q in bn.items()}; t = sum(e.values()); w = {k: q / t for k, q in e.items()}
        tn = tone(v) if callable(tone) else (tone or 0.0)
        if paint is None: return s.add(v, f, w, mat, tn, part)
        nm = np.asarray(paint(v[f].mean(1)))
        for m in np.unique(nm):
            ff = f[nm == m]; u, ff = np.unique(ff, return_inverse=True); g = lambda x: x[u] if np.ndim(x) else x
            part = s.add(v[u], ff.reshape(-1, 3), {k: g(q) for k, q in w.items()} if isinstance(w, dict) else w, str(m), g(tn), part)
        return part
    def sheet(s, P, w, mat, tone=0.0, part=None, closed=False, mask=None):
        """P: (nu, nv, 3) grid; w: bone / dict of (nu, nv) arrays"""
        nu, nv = P.shape[:2]; q = lambda i, j: (i % nu) * nv + j
        f = [(q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)) for i in range(nu if closed else nu - 1) for j in range(nv - 1) if mask is None or mask[i % nu, j]]
        rv = lambda x: np.broadcast_to(x, (nu, nv)).ravel()
        return s.add(P.reshape(-1, 3), f, {k: rv(v) for k, v in w.items()} if isinstance(w, dict) else w, mat, rv(tone) if np.ndim(tone) else tone, part)
    def garment(s, rows, mat, w, n=6, amp=(0, 1.5), seed=0, arc=(-180, 180), nu=None, nv=None, rag=0.0, tone=0.0, ft=.09, sq=1.0, hem=0.0, drape=None, part=None):
        """cloth surface round the body.  rows: (x, y, z, rx, ry) top -> bottom;  w(q, th, P) -> bone weights;
        n folds whose depth grows from amp[0] to amp[1];  arc in degrees (0 = front) leaves an opening."""
        nu = nu or (120 if s.hi else 56); nv = nv or (40 if s.hi else 18); rs = np.random.RandomState(seed); R = np.array(rows, float)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; L /= L[-1]; q = np.linspace(0, 1, nv); R = np.stack([np.interp(q, L, R[:, i]) for i in range(5)], 1) if len(R) < 3 else _spl(L, R, q)
        full = arc[1] - arc[0] >= 359; th = np.linspace(rad(arc[0]), rad(arc[1]), nu, endpoint=not full); a, b, c_ = rs.uniform(0, 6.28, 3)
        warp = th + .22 * np.sin(2 * th + a) + .10 * np.sin(3 * th + b); fo = np.cos(n * warp + c_); fo = np.sign(fo) * np.abs(fo) ** .8; fo = .75 * fo + .25 * np.cos((2 * n + 1) * th + a)
        am = amp[0] + (amp[1] - amp[0]) * q ** 1.1; dz = rag * (rs.uniform(-1, 1, nu) * .6 + np.sin(th * 5 + b) * .4)
        ct, st = np.cos(th), np.sin(th); e = 2 / (2 * sq); X = np.sign(ct) * np.abs(ct) ** e; Y = np.sign(st) * np.abs(st) ** e
        P = np.zeros((nu, nv, 3)); P[..., 0] = R[:, 0] + X[:, None] * (R[:, 3] + am * fo[:, None]); P[..., 1] = R[:, 1] + Y[:, None] * (R[:, 4] + am * fo[:, None]); P[..., 2] = R[:, 2] + dz[:, None] * q ** 4
        if drape is not None: P = drape(P, q, th)
        t = tone + ft * fo[:, None] * np.clip(am / max(am.max(), .01), .0, 1) + (hem * (q > .93))
        return s.sheet(P, w(q[None, :], th[:, None], P), mat, t, part, closed=full)
    def strip(s, pts, wd, nrm, bones, mat, tone=0.0, n=None, part=None, th=0.0):
        """flat strap along pts; nrm(point) = outward normal there"""
        n = n or 10 * len(pts); C = catmull(pts, n); T = np.gradient(C, axis=0); o = []
        for p, t in zip(C, T): nn = unit(nrm(p)); b = unit(np.cross(nn, t)); o.append([p + b * wd * u / 2 + nn * (th + .25 * (1 - abs(u))) for u in (-1, -.6, 0, .6, 1)])
        P = np.array(o); return s.sheet(P, bones if not callable(bones) else bones(P), mat, tone, part)
    def rope(s, pts, r, bones, mat='rope', turns=8, n=None, seg=8, tone=0.0, part=None): return s.tube(pts, [r, r], bones, mat, n=n or 8 * len(pts), seg=seg, bandn=turns, band=.13, bump=.10, tone=tone, part=part)
    def scaled(s, k):
        """uniform rescale of model + rig about the ground origin"""
        s.V = [v * k for v in s.V]; s.S *= k
        for b in s.bones.values(): b['head'] = b['head'] * k; b['tail'] = b['tail'] * k
        s.tips = {a: (p * k, r) for a, (p, r) in s.tips.items()}
        return s
def _spl(L, R, q):
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(L, R, axis=0)(q)

# ------------------------------------------------------------------ skeleton
BODY = dict(root=(0, 0, 48), chest=(-.5, 0, 60), neck=(-1, 0, 73.5), head=(.3, 0, 79.5), hip=(0, 4.8, 46.5), knee=(1.2, 5.4, 26), ankle=(-.5, 5.8, 7), ball=(4.6, 6.4, 2.0), toe=(9.6, 7.2, 1.6),
            shoulder=(-.8, 12, 71), elbow=(-2, 15.6, 57.5), wrist=(1.5, 16.6, 44.6), hand=(2.4, 16.8, 38.6))
def rig(c, chains=None, **over):
    J = {**BODY, **over}; J['chains'] = chains or {}; c.bone('ground', None, (0, 0, 0), (0, 0, 4)); skeleton(c, J); c.J = {k: np.array(v, float) for k, v in J.items() if k != 'chains'}
    for b, o in (('mouth', (0, 0, 4)), ('lids', (0, 0, 10))): c.bone(b, 'head', V(*J['head']) + V(8, 0, o[2]), V(*J['head']) + V(11, 0, o[2]))
    return c.J
def side(J, k, s): v = J.get(('r_' if s < 0 else '') + k, J[k]); return np.array(v if s > 0 or ('r_' + k) in J else (v[0], -v[1], v[2]), float)

# ------------------------------------------------------------------ limbs
def legs(c, J, cloth='wool', boot='boot', rt=5.2, rk=4.1, ra=3.1, wrap=None, boottop=13):
    if c.hi: return
    for n, s in SIDES:
        H, K, A, B, T = (side(J, k, s) for k in ('hip', 'knee', 'ankle', 'ball', 'toe')); l = n + 'l'
        c.sculpt([(C_(l + '1', H, K, rt, rk), 0), (C_(l + '2', K, A, rk, ra), 1.0), (E_('pelvis', H + V(0, -1.5 * s, 2), (5.8, 5.4, 4.8)), 2)], cloth, .9)
        t = (boottop - A[2]) / (K[2] - A[2]); top = A + (K - A) * t
        c.sculpt([(C_(l + '2', top, A, ra + 1.1, ra + .5), 0), (C_(l + '3', A, A * .5 + B * .5 + V(0, 0, 1.2), ra + .3, 2.9), .8), (C_(l + '3', A + V(-2, 0, -4.2), B, 2.4, 2.7), .8), (C_(l + '4', B + V(0, 0, .6), T, 2.8, 2.1), .8)], boot, .8, tone=lambda v: .10 * (v[:, 2] > top[2] - 1.2) - .06 * (v[:, 2] < 1.2))
        if wrap:
            for i in range(4): z = .16 + .15 * i; p = A + (K - A) * (t + z * .8); c.lathe(l + '2', p - V(0, 0, 1.0), p + V(.1, .3 * s, 1.0), [(0, ra + .55 + .16 * i), (.5, ra + .95 + .16 * i), (1, ra + .5 + .16 * i)], wrap, seg=12)
def sleeve(c, J, s, mat, r=(4.3, 3.7, 3.5, 2.9), upto=1.0, vox=None, tone=None, cuff=None, paint=None, puff=0.0, disp=None):
    n = 'l' if s > 0 else 'r'; S, E, W = (side(J, k, s) for k in ('shoulder', 'elbow', 'wrist')); a = n + 'a'; vox = vox or (.45 if c.hi else .9)
    ops = [(E_('chest', S + V(.3, -2.2 * s, .4), (4.4, 4.2, 4.2)), 0), (C_(a + '1', S, E, r[0], r[1]), 1.5)]; e = E + (W - E) * upto
    if upto > .05: ops.append((C_(a + '2', E, e, r[2], r[3]), .8))
    p = c.sculpt(ops, mat, vox, tone=tone, paint=paint, disp=disp)
    if cuff: d = unit(W - E); c.lathe(a + '2', e - d * 1.6, e + d * .6, [(0, r[3] + .3), (.2, r[3] + .9), (.8, r[3] + .9), (1, r[3] + .1)], cuff, seg=14, tone=.08)
    return p
def forearm(c, J, s, mat='skin', r=(3.1, 2.3), t0=0.0, tone=None, upper=None):
    n = 'l' if s > 0 else 'r'; S, E, W = (side(J, k, s) for k in ('shoulder', 'elbow', 'wrist')); a = n + 'a'
    ops = [(C_(a + '2', E + (W - E) * t0, W, *r), 0), (E_(a + '2', E * .7 + W * .3, (r[0] + .35, r[0] + .3, 4.4)), .8)]
    if upper: ops += [(C_(a + '1', S, E, *upper), .9)]
    c.sculpt(ops, mat, .4 if c.hi else .85, tone=tone)
def hand(c, J, s, curl=(25, 25), mat='skin', k=1.0, tone=None, spread=0.0, thumb=25, tips=None):
    """fingers run along wrist->hand (down), palm faces the body, thumb forward"""
    n = 'l' if s > 0 else 'r'; b = n + 'a3'; W, H = side(J, 'wrist', s), side(J, 'hand', s); f = unit(H - W); pn = V(0, -s, 0); pn = unit(pn - f * (pn @ f)); x = np.cross(f, pn) * -s; x = x if x[0] > 0 else -x
    pc = W + f * 3.0 * k; ops = [(C_(b, W - f * .6, pc, 1.75 * k, 1.9 * k), 0)] + [(C_(b, W + f * 1.2 * k + x * o * .6 * k, W + f * 4.2 * k + x * o * k, 1.05 * k, 1.0 * k), .5) for o in (1.35, .45, -.45, -1.35)]; paint = None
    for i, o in enumerate((1.5, .5, -.5, -1.5)):
        a, bb = rad(curl[0]), rad(curl[0] + curl[1]); p0 = W + f * 4.4 * k + x * o * k; fx = f + x * o * spread * .12; d1 = fx * math.cos(a) + pn * math.sin(a); d2 = fx * math.cos(bb) + pn * math.sin(bb); l = (2.1, 2.4, 2.3, 1.8)[i] * k
        p1 = p0 + d1 * l; p2 = p1 + d2 * l; ops += [(C_(b, p0, p1, .82 * k, .76 * k), .22), (C_(b, p1, p2, .76 * k, .62 * k), .15)]
    a = rad(thumb); p0 = W + f * 1.8 * k + x * 1.5 * k + pn * .4; p1 = p0 + (f * .8 + x * .75 + pn * .5) * 1.7 * k; ops += [(C_(b, p0, p1, 1.0 * k, .85 * k), .4), (C_(b, p1, p1 + (f * math.cos(a) + pn * math.sin(a)) * 2.1 * k, .82 * k, .65 * k), .2)]
    if tips: T = W + f * 6.6 * k; paint = lambda q: np.where(((q - T) @ f > 0) & ((q - W) @ x > -.4), tips, mat)
    c.sculpt(ops, mat, .3 if c.hi else .62, tone=tone, paint=paint)

# ------------------------------------------------------------------ head
#  local frame: chin z=0, crown z=21, front of the face x=+8.5.  c.fr maps it into the body frame.
HEAD0 = dict(w=1.0, jaw=1.0, chin=1.0, nose=1.0, nosew=1.0, hook=0.0, cheek=1.0, gaunt=0.0, brow=1.0, age=0.0, lip=1.0, eye=1.0, eyex=3.15, full=0.0, long=0.0, brows=1.0)
EXPR0 = dict(up=1.0, lo=1.0, inner=0.0, outer=0.0, browz=0.0, gy=0.0, gz=0.0, smile=0.0, open=0.0, cheekup=0.0, tuck=0.0)
def head(c, J, k=1.0, H=None, X=None, ears=(1, 1), skin='skin', tone=None, eyes=True, iris='iris', browmat='hair', stubble=0.0, extra=()):
    """builds the face; returns (Field in head-local units, params).  Must be followed by hair etc. while c.fr is set"""
    H = Fr({**HEAD0, **(H or {})}); X = Fr({**EXPR0, **(X or {})}); hi = c.hi; w, h = H.w, 'head'; cu = X.cheekup; c.fr = (k, J['head'] + V(.8, 0, -2.4) + V(0, 0, 0)); c.H, c.X = H, X
    ops = [(E_(h, (-1.2, 0, 13.0), (9.0, 7.3 * w, 8.0)), 0), (E_(h, (1.6, 0, 9.0), (6.0, 6.1 * w, 8.2)), 1.5), (E_(h, (2.4, 0, 14.6), (5.6, 6.0 * w, 5.0)), 1.5)]
    for s in (1, -1):
        ops += [(C_(h, (-1.0, 5.1 * w * H.jaw, 5.4), (5.0, 2.2 * w * H.jaw, 1.5), 1.7, 1.5), 2.2)] if s > 0 else [(C_(h, (-1.0, -5.1 * w * H.jaw, 5.4), (5.0, -2.2 * w * H.jaw, 1.5), 1.7, 1.5), 2.2)]
        ops += [(E_(h, (4.2, 4.3 * w * s, 8.0 + .5 * cu), (2.55, 1.8 * H.cheek, 2.1 * H.cheek)), 2.2), (C_(h, (7.3, .9 * s, 12.5), (5.3, 5.0 * w * s, 12.6), 1.05 * H.brow, .8 * H.brow), 1.1)]
        if H.gaunt: ops += [(E_(h, (5.4, 5.6 * w * s, 5.0), (2.6, 1.5 * H.gaunt, 2.3)), 1.6, '-')]
        if H.full: ops += [(E_(h, (4.0, 3.9 * w * s, 5.0), (2.8, 2.5 * H.full, 2.6)), 1.8)]
    ops += [(E_(h, (6.0, 0, 1.6 - H.long), (2.0, 2.3 * w * H.chin, 1.55 * H.chin)), 1.3), (E_(h, (5.9, 0, 4.9), (2.4, 3.1, 2.5)), 1.4)]
    ex = H.eyex * w
    for s in (1, -1): ops += [(E_(h, (8.6, ex * s, 10.45), (2.2, 2.35, 1.55)), .9, '-')]
    nl = 2.0 * H.nose; nw = H.nosew; tip = V(8.0 + nl, 0, 7.25 - .5 * H.hook); 
    ops += [(C_(h, (7.0, 0, 11.7), tip * .45 + V(7.0, 0, 11.7) * .55 + V(.35 * H.hook + .1, 0, .1), .62 * min(1, nw), .72 * nw), .9), (C_(h, tip * .45 + V(7.0, 0, 11.7) * .55 + V(.35 * H.hook + .1, 0, .1), tip + V(-.3, 0, .1), .72 * nw, .98 * nw), .7), (E_(h, tip + V(-.25, 0, 0), (1.0, 1.08 * nw, .92)), .4)]
    for s in (1, -1): ops += [(E_(h, tip + V(-1.35, 1.12 * nw * s, -.2), (1.1, .78 * nw, .78)), .35)]
    base = Field(ops); c.face0 = base
    if hi:
        for s in (1, -1): ops += [(E_(h, tip + V(-.95, .62 * nw * s, -1.0), (.62, .34, .34)), .15, '-')]
        a = H.age                                              # folds follow the surface found by ray casting
        def groove(pts, r, kk=.35, bulge=0):
            q = base.front([p[0] for p in pts], [p[1] for p in pts]); 
            for u, v in zip(q[:-1], q[1:]): ops.append((C_(h, u + V(.05, 0, 0), v + V(.05, 0, 0), r), kk, '-'))
        sm = X.smile
        for s in (1, -1):
            groove([(1.75 * nw * s, 7.3), ((2.6 + .3 * sm) * s, 6.0), ((3.15 + .5 * sm) * s, 4.6 + .3 * sm)] + ([((3.3 + .3 * sm) * s, 3.4)] if a > .5 else []), (.13 if a > .03 else .03) + .17 * a + (.10 if a > .03 else .05) * max(sm, 0), .55 if a > .03 else .9)
            if a > .3:
                groove([(1.7 * s, 9.0), (3.1 * s, 8.45), (4.5 * s, 8.9)], .12 + .12 * a, .5)
                if a > .6: groove([(2.0 * s, 8.3), (3.4 * s, 7.6), (4.7 * s, 7.9)], .16, .5)
                for i in (-1, 0, 1): groove([(5.0 * w * s, 10.4 + .35 * i), (5.75 * w * s, 10.4 + 1.0 * i)], .12, .3)
                groove([(.55 * s, 12.0), (.7 * s, 13.4)], .15 * a + (.1 if X.inner > 0 else 0), .35)
        if a > .2:
            for i in range(3 if a > .5 else 2): groove([(y, 14.9 + 1.25 * i + .25 * math.cos(y) + (.5 * X.inner * (1 - abs(y) / 4.5))) for y in np.linspace(-4.4, 4.4, 9)], .12 + .10 * a, .4)
    ops += list(extra)
    mz = 4.75; mw = 2.35 + .45 * max(X.smile, 0); 
    F = Field(ops); st = stubble; T = tone
    def tn(v):
        q = v; t = np.zeros(len(q)); 
        t -= .055 * smooth(q[:, 0], 9.0, 10.2) * smooth(-q[:, 2], -8.4, -7.6) if hi else 0
        if st: t -= st * smooth(q[:, 0] * .25 - q[:, 2] + 6.4 + 1.2 * np.clip((np.abs(q[:, 1]) - 3.2), 0, 3), 0, 1.6) * (q[:, 0] > -1.5)
        return t + (T(v) if T else 0)
    disp = None
    if hi and H.age: disp = lambda G: .05 * H.age * (vnoise(G, .8, 5) - .5) + .16 * H.age * (vnoise(G * V(1, 1, .6), 2.2, 6) - .5)
    ps = c.sculpt(F, skin, .17 if hi else .55, tone=tn, disp=disp); c.fpart = ps
    # ears
    for s, on in zip((1, -1), ears):
        o = F.hit((-.6, 14 * s, 9.6), (0, -s, 0))
        if on:
            if hi:
                q = [o + V(.7, .1 * s, -1.9), o + V(-.2, .8 * s, -2.1), o + V(-1.1, 1.2 * s, -.6), o + V(-1.5, 1.5 * s, 1.1), o + V(-.7, 1.4 * s, 2.3), o + V(.5, .9 * s, 2.0), o + V(1.0, .3 * s, .9)]
                c.sculpt([(E_(h, o + V(-.3, .45 * s, .3), (1.2, .55, 2.0)), 0)] + [(C_(h, a, b, .42), .3) for a, b in zip(q[:-1], q[1:])] + [(C_(h, o + V(-.3, .9 * s, -.8), o + V(-.5, 1.1 * s, 1.2), .28), .2), (E_(h, o + V(.3, .9 * s, .1), (.55, .5, .7)), .2, '-')], skin, .17, part=ps)
            else: c.ball(h, o + V(-.5, .5 * s, 0), (1.6, 1.1, 2.4), skin, tone=-.02)
        else:                                                   # scarred stump
            c.sculpt([(E_(h, o + V(-.3, .05 * s, 0), (1.1, .5, 1.7)), 0), (C_(h, o + V(.2, .45 * s, 1.3), o + V(-.9, .5 * s, -.9), .3), .3), (C_(h, o + V(.4, .5 * s, .1), o + V(-.9, .5 * s, .7), .22), .25), (E_(h, o + V(-.1, .75 * s, -.3), (.4, .5, .5)), .15, '-')], skin, .17 if hi else .5, part=ps, tone=-.03)
    if not hi:
        for s in (1, -1):
            if eyes:
                e = F.front(np.array(ex * s * .98), np.array(10.3)); c.ball(h, e + V(-.1, 0, 0), (.75, 1.12, .95), 'eye'); c.ball('lids', e + V(-2.6, 0, .1), (1.0, 1.5, 1.35), skin, tone=-.10)
            if H.brows:
                bz = 12.5; q = F.front([1.3 * s, 3.2 * s, 5.0 * s], [bz + X.inner * .6, bz + .5, bz - .1]); c.tube(q + V(.15, 0, 0), [.55 * H.brows, .75 * H.brows, .5 * H.brows], h, browmat, n=7, seg=5)
        m = F.front([-1.9, 0, 1.9], [mz, mz, mz]); c.tube(m + V(.05, 0, 0), [.35, .5, .35], h, 'lip', n=6, seg=5); m = F.front(np.array(0.), np.array(mz - .5)); mk = .75 if H.chin < .9 else 1.0; c.ball('mouth', m + V(-2.4, 0, .15), (.9, 1.5 * mk, 1.1 * mk), 'eye')
        return F, H
    # ---- portrait level: lips, eyeballs, lids, brows
    sm, op = X.smile, X.open; n = 25; u = np.linspace(-1, 1, n); yy = u * mw; cz = mz + sm * .75 * np.abs(u) ** 2.0 - .10 * (1 - np.abs(u)); fx = F.front(yy, cz)[:, 0]
    bow = .5 * H.lip * (1 - np.abs(u) ** 1.7) * (1 - .22 * np.exp(-(u / .13) ** 2)); low = .62 * H.lip * (1 - np.abs(u) ** 2.0)
    out = .36 * H.lip * (1 - np.abs(u) ** 2); og = op * 1.0 * (1 - np.abs(u) ** 2.2)
    def lip(z0, z1, bulge, t):
        nv = 7; v = np.linspace(0, 1, nv); P = np.zeros((n, nv, 3)); Z = z0[:, None] + (z1 - z0)[:, None] * v; x = F.front(np.repeat(yy, nv), Z.ravel())[:, 0].reshape(n, nv); P[..., 0] = np.maximum(x, fx[:, None] - .35) + bulge[:, None] * np.sin(np.pi * np.clip(v * .8 + .12, 0, 1)) + .03; P[..., 1] = yy[:, None]; P[..., 2] = Z
        P[:, 0, 0] -= .22 * (1 - np.abs(u) ** 4); c.sheet(P, h, 'lip', t, part=ps)
    lip(cz + .03, cz + bow + .12, out, -.10); lip(cz - og - .03, cz - og - low - .1, out * 1.15, .04)
    q = np.stack([fx + out * .4 - .02, yy, cz - og * .5], 1)
    if op > .05: v = np.linspace(-1, 1, 5); P = np.zeros((n, 5, 3)); P[..., 0] = (fx - .15)[:, None]; P[..., 1] = yy[:, None]; P[..., 2] = (cz - og * .5)[:, None] + v * (og * .5 + .1)[:, None]; c.sheet(P, h, 'lash', 0); 
    else: c.tube(q, [.06, .15, .16, .15, .06], h, 'lash', n=n, seg=6)
    if not eyes: return F, H
    R = 1.55 * H.eye
    for s in (1, -1):
        o = V(5.75, ex * s, 10.45); A = unit(V(1, .16 * s, 0)); B = np.cross(V(0, 0, 1), A) * s; Zz = V(0, 0, 1)      # B points to the outer corner
        D = lambda th, ph: np.cos(ph)[..., None] * (np.cos(th)[..., None] * A + np.sin(th)[..., None] * B) + np.sin(ph)[..., None] * Zz
        c.ball(h, o, R, 'sclera', nu=30, nv=20); ps_e = c.pid
        gz = unit(V(1, rad(X.gy), rad(X.gz)))
        def cap(d, ang, r, mat, t=0, part=None):
            d = unit(d); a = unit(np.cross(d, V(0, 0, 1))); b = np.cross(a, d); rr = np.linspace(0, rad(ang), 6); an = np.linspace(0, 2 * np.pi, 20, endpoint=False)
            P = o + r * (np.cos(rr)[None, :, None] * d + np.sin(rr)[None, :, None] * (np.cos(an)[:, None, None] * a + np.sin(an)[:, None, None] * b)); return c.sheet(P, h, mat, t, part, closed=True)
        cap(gz, 25, R * 1.012, iris, -.12, ps_e); cap(gz - V(0, 0, .16), 17, R * 1.02, iris, .22, ps_e); cap(gz, 11.5, R * 1.03, 'lash', 0, ps_e); cap(gz + V(0, -.20, .22), 6.0, R * 1.05, 'spark', 0, ps_e)
        uu = np.linspace(-1.5, 1.5, 41); th = rad(50) * uu; k_ = np.clip(np.abs(uu), 0, 1); cor = rad(3.5) * np.clip(uu, -1, 1) - rad(1)
        asy = 1 - .16 * uu
        up = cor + rad(27) * X.up * (1 - k_ ** 2.3) * asy + rad(7) * X.inner * np.clip(-uu, -.3, 1) * (1 - k_ ** 4) ; lo_ = cor - rad(19) * X.lo * (1 - k_ ** 2.1) + rad(8) * cu * (1 - k_ ** 2); up = np.maximum(up, lo_ + rad(1.0))
        v = np.linspace(0, 1, 12)
        for edge, end, r0, r1, t in ((up, rad(74), .17, .42, .0), (lo_, rad(-66), .13, .12, .02)):
            ph = edge[:, None] + (end - edge)[:, None] * v; rr = R + r0 + (r1 - r0) * np.sin(np.pi * np.clip(v * 1.0, 0, 1)) * (.8 if end > 0 else .6 * (1 + H.age)); P = o + rr[None, :, None] * D(np.broadcast_to(th[:, None], ph.shape), ph)
            c.sheet(P, h, skin, t - .05 * (v[None, :] < .12) + (tn(P.reshape(-1, 3)).reshape(P.shape[:2]) * .6), part=ps)
            P = np.stack([o + (R - .02 + (r0 + .05) * a) * D(th, edge) for a in (0, .5, 1)], 1); c.sheet(P, h, skin, .05 if end < 0 else -.2, part=ps)
        m = np.abs(uu) < 1.02; L = o + (R + .20) * D(th[m], up[m] - rad(1.0)); c.tube(L, [.10, .17, .19, .19 + .06 * H.lashes, .12 + .08 * H.lashes], h, 'lash', n=22, seg=6)
        L = o + (R + .12) * D(th[m][8:], lo_[m][8:]); c.tube(L, [.03, .07, .09], h, 'lash' if H.lashes else skin, n=14, seg=5, tone=-.22)
        # brow: short overlapping hairs
        if H.brows:
            nb = int(34 * (.6 + .4 * H.brows)); rs = np.random.RandomState(7 + (s > 0))
            for i in range(nb):
                q = i / (nb - 1); y = (1.0 + 4.6 * q) * w; z = 12.35 + X.browz + .75 * math.sin(q * 2.2) - 1.1 * q ** 2.5 + X.inner * 1.1 * (1 - q) ** 1.5 - .5 * X.outer * q + rs.uniform(-.28, .28) * H.brows * (1 - .5 * q)
                a = F.front(np.array(y * s), np.array(z)); b = F.front(np.array((y + .75) * s), np.array(z + .5 * (1 - 1.6 * q))); c.tube([a + V(.02, 0, 0), (a + b) / 2 + V(.18 * H.brows + .06, 0, 0), b + V(.12, 0, 0)], [.13 * H.brows + .04, .15 * H.brows + .05, .04], h, browmat, n=5, seg=5, tone=rs.uniform(-.10, .12))
    return F, H

def strands(c, roots, dirs, L, r, mat, n=60, seed=0, grav=.5, curl=.3, field=None, out=.15, bone='head', tone=0.0, vary=.13, seg=5, m=7, part=None):
    """hair / fur / beard clumps. roots, dirs: callables (rs) -> point, direction;  field keeps them outside the skin"""
    rs = np.random.RandomState(seed); ph = rs.uniform(0, 6.28, 3); R0 = [np.array(roots(rs), float) for _ in range(n)]; D = np.array([unit(dirs(rs, p) if callable(dirs) else dirs) for p in R0]); P = np.array(R0)
    l = L * rs.uniform(.75, 1.2, (n, 1)); rr = r * rs.uniform(.75, 1.25, n); wob = rs.uniform(-1, 1, (n, 3)) * curl * .12; Q = [P.copy()]; un = lambda a: a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-9); fl = Field(field.ops[:3] + [o for o in field.ops[3:] if len(o) < 3 and o[1] > 1.2]) if field is not None else None
    for j in range(m - 1):
        D = un(D + V(0, 0, -grav * .22) + curl * .22 * np.sin(P * .9 + ph + j) + wob); P = P + D * l / (m - 1)
        if fl is not None:
            g = fl(P); lim = out + rr * .4; bad = g < lim
            if bad.any(): b = P[bad]; e = .2; G = np.stack([fl(b + a) for a in np.eye(3) * e], 1) - g[bad][:, None]; P[bad] = b + un(G) * (lim - g)[bad][:, None]
        Q.append(P.copy())
    Q = np.array(Q)
    for i in range(n): c.tube(Q[:, i], [rr[i] * .7, rr[i], rr[i] * .8, rr[i] * .12], bone, mat, n=m + 2 if not c.hi else 10, seg=seg if not c.hi else 5, tone=tone + rs.uniform(-vary, vary), flat=.65, part=part)
def scalp(F, rs, x=(-1, 1), z=(.25, 1), c0=(-1, 0, 13)):
    """random root on the skull, seen from outside; z / x limit the direction from the centre"""
    d = unit(V(rs.uniform(*x), rs.uniform(-1, 1), rs.uniform(*z))); return F.hit(V(*c0) + d * 20, -d, 20)
def shell(c, F, t, mat, tone=0.0, vox=None, bone='head', part=None, lo=None, hi=None, extra=None):
    """cloth / hair layer that follows the face surface at thickness t(P); negative t hides it under the skin"""
    ops = F.ops + (extra or []); return c.sculpt(Field(ops), mat, vox or (.24 if c.hi else .6), tone=tone, disp=lambda G: -t(G), part=part, w=bone, lo=lo, hi=hi)
HL = ([-9, -5, -2, .4, 2.0, 3.6, 5.6, 8], [3.2, 3.5, 5.5, 8.8, 12.0, 15.2, 16.7, 16.9])
def hairline(P, dz=0.0): return P[..., 2] - np.interp(P[..., 0], HL[0], HL[1]) - dz
def combed(P, n=26, a=.12): az = np.arctan2(P[..., 1], P[..., 0] + 1) + .02 * (P[..., 2] - 12); return .10 * np.sin(az * 90 + 5 * np.sin(az * 7) + P[..., 2] * .5) * (a > .11) + a * np.sin(az * n + 2.5 * np.sin(az * 5) + P[..., 2] * .25) * np.cos(az * 11 + P[..., 2] * .3)
def endhead(c): c.fr = None
def hlocal(c, P): k, o = c.fr; return (np.asarray(P, float) - o) / k

# ------------------------------------------------------------------ posing helpers
def ease(t): return t * t * (3 - 2 * t)
class Loop:
    """keyed parameters: name = {frame: value or tuple}; eased between keys, periodic when loop"""
    def __init__(s, n, loop=True, **k): s.n, s.loop, s.k = n, loop, k
    def at(s, i):
        o = {}
        for a, d in s.k.items():
            f = sorted(d); nx = [x for x in f if x > i]; pv = [x for x in f if x <= i]
            if s.loop: a0 = pv[-1] if pv else f[-1] - s.n; a1 = nx[0] if nx else f[0] + s.n
            else: a0 = pv[-1] if pv else f[0]; a1 = nx[0] if nx else f[-1]
            v0, v1 = np.array(d[a0 % s.n if s.loop else a0], float), np.array(d[a1 % s.n if s.loop else a1], float); t = 0 if a1 <= a0 else ease(min(1, max(0, (i - a0) / (a1 - a0)))); r = v0 + (v1 - v0) * t; o[a] = float(r) if r.ndim == 0 else r
        return Fr(o)
def arm(p, n, tgt, f=None, palm=None, pole=None, space='chest', twist=0):
    """put the wrist at tgt (rest-pose coordinates carried by `space`), fingers along f, palm normal palm"""
    c = p.c; s = 1 if n == 'l' else -1; a = n + 'a'; M = p.D[space] if space else np.eye(4); R = M[:3, :3]; T = (M @ np.append(np.array(tgt, float) * c.S, 1))[:3]
    pl = R @ unit(np.array(pole, float) if pole is not None else V(-.45, .75 * s, -.5)); p.ik(a + '1', a + '2', T, pl); B = c.bones[a + '3']; f0 = unit(B['tail'] - B['head']); q0 = V(0, -s, 0); q0 = unit(q0 - f0 * (q0 @ f0))
    if f is None: p.fk(a + '3')
    else:
        f1 = R @ unit(f); q1 = R @ np.array(palm if palm is not None else (0, -s, 0), float); q1 = unit(q1 - f1 * (q1 @ f1)); p.fk(a + '3', abs_rot=np.stack([f1, q1, np.cross(f1, q1)], 1) @ np.stack([f0, q0, np.cross(f0, q0)], 1).T)
    return p
def hang(p, b, rx=0, ry=0, rz=0, space=None):
    """bone keeps its rest orientation in the world (hangs from its parent) plus a swing"""
    R = rot(rx, ry, rz); p.fk(b, abs_rot=R if space is None else p.D[space][:3, :3] @ R); i = 2; m = b.rstrip('0123456789')
    while f'{m}{i}' in p.c.bones and b.endswith('1'): p.fk(f'{m}{i}', rx * .5, ry * .5); i += 1
def face_(p, blink=0, talk=0): p.fk('lids', t=(3.0 * p.c.S * blink, 0, 0)); p.fk('mouth', t=(2.6 * p.c.S * min(1, talk), 0, 0))
