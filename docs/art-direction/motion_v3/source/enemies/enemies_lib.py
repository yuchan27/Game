"""Wasteland Recycler - enemy sprite pipeline (Blender 4.5 bpy + numpy).

Blender builds a skinned mesh + armature per enemy, poses one armature per facing and
renders data passes (material/part id, rest position, normal, depth, 1-sample sun with
hard shadows).  numpy then does the pixel art: majority downsample, palette ramps,
crease lines, selective outline, temporal hysteresis (no shimmer), packing.

World space: creature faces +X, +Y is its left, +Z up, 1 unit = 1 output pixel.
"""
import bpy, math, os, json, time
import numpy as np
from mathutils import Matrix
from skimage.measure import marching_cubes

PITCH = math.radians(float(os.environ.get("ENEMY_PITCH", 35.0)))     # villagers are seen from lower down
SP, CP = math.sin(PITCH), math.cos(PITCH)
CAM_R = np.array([1.0, 0, 0]); CAM_U = np.array([0, SP, CP]); CAM_F = np.array([0, CP, -SP])
_l = -0.62 * CAM_R + 0.72 * CAM_U - 0.62 * CAM_F
LIGHT = _l / np.linalg.norm(_l)            # direction TOWARDS the key light: upper left, in front
SS = 4                                     # supersampling per output pixel
TMP = os.environ.get("ENEMY_TMP", "/dev/shm/enemies")
os.makedirs(TMP, exist_ok=True)

V = lambda *a: np.array(a, float)
def unit(v):
    v = np.asarray(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def mirror(p): return (p[0], -p[1], p[2])
def hexrgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

# ------------------------------------------------------------------ materials
class Mat:
    """ramp dark->light. noise=(cell size px, amplitude in shade units).
    alt=(ramp, cell size, threshold 0..1): rust / dirt patches using a second ramp."""
    def __init__(s, ramp, noise=(3.0, .10), alt=None, spec=0.0, glow=False, prio=1.0, edge=.13, bias=0.0, lines=True, crease=1.1, off=None, thin=False):
        s.ramp = ramp.split(); s.noise = noise; s.alt = (alt[0].split(), *alt[1:]) if alt else None
        s.spec = spec; s.glow = glow; s.prio = prio; s.edge = edge; s.bias = bias; s.lines = lines; s.crease = crease; s.off = off; s.thin = thin   # thin: translucent sheet, lit from either side

# ------------------------------------------------------------------ small math
def rot(rx=0, ry=0, rz=0):
    rx, ry, rz = map(math.radians, (rx, ry, rz))
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Z @ Y @ X
def align(a, b):
    a, b = unit(a), unit(b); v = np.cross(a, b); c = float(a @ b)
    if c < -0.9999: return -np.eye(3)
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K / (1 + c)
def m4(R, t):
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = t; return M
def catmull(pts, n):
    P = np.asarray(pts, float); P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); k = len(P) - 3
    out = []
    for q in np.linspace(0, k, n):
        i = min(int(q), k - 1); t = q - i; a, b, c, d = P[i:i + 4]
        out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)
def lerpl(arr, t):
    arr = np.asarray(arr, float); x = np.linspace(0, 1, len(arr))
    return np.interp(t, x, arr)

# ------------------------------------------------------------------ model
class Creature:
    def __init__(s, name, mats):
        s.name = name; s.bones = {}; s.order = []; s.mats = mats; s.mid = {m: i + 1 for i, m in enumerate(mats)}
        s.V = []; s.F = []; s.A = []; s.W = []; s.nv = 0; s.pid = 0
    def bone(s, name, parent, head, tail=None):
        head = np.array(head, float); tail = np.array(tail, float) if tail is not None else head + V(0, 0, 3)
        s.bones[name] = dict(parent=parent, head=head, tail=tail); s.order.append(name)
    def chain(s, prefix, parent, pts):
        for i in range(len(pts) - 1):
            s.bone(f"{prefix}{i+1}", parent, pts[i], pts[i + 1]); parent = f"{prefix}{i+1}"
    def add(s, verts, faces, w, mat, tone=0.0, part=None):
        """w: bone name, or dict bone -> weight array"""
        verts = np.asarray(verts, float); n = len(verts)
        if part is None: s.pid += 1; part = s.pid
        a = np.zeros((n, 3)); a[:, 0] = s.mid[mat]; a[:, 1] = part; a[:, 2] = tone
        if isinstance(w, str): w = {w: np.ones(n)}
        for k in w: assert k in s.bones, k
        s.V.append(verts); s.A.append(a); s.W.append(w)
        f = np.asarray(faces, int)
        if f.shape[1] == 4: f = np.vstack([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
        s.F.append(f + s.nv); s.nv += n
        return part
    def scale_parts(s, i0, centre, k):
        """scale every part added since index i0 (len(c.V) before) about a centre"""
        for i in range(i0, len(s.V)): s.V[i] = (s.V[i] - np.array(centre)) * k + np.array(centre)
    # -- organic: smooth union of tapered capsules/ellipsoids, meshed with marching cubes
    def flesh(s, prims, mat, k=1.6, vox=1.1, carve=(), tone=None, part=None):
        """prims: (bone, a, b, ra, rb) capsule | (bone, 'E', centre, radii[, pitchdeg]) ellipsoid"""
        lo, hi = [], []
        for p in prims:
            if isinstance(p[1], str): r = max(p[3]); lo.append(V(*p[2]) - r); hi.append(V(*p[2]) + r)
            else:
                r = max(p[3], p[4]); q = np.array([p[1], p[2]], float); lo.append(q.min(0) - r); hi.append(q.max(0) + r)
        lo = np.min(lo, 0) - k * 2 - vox * 2; hi = np.max(hi, 0) + k * 2 + vox * 2
        ax = [np.arange(lo[i], hi[i] + vox, vox) for i in range(3)]
        def field(P, full=False):
            D = np.stack([_prim(P, p) for p in prims]); m = D.min(0)
            e = np.exp(-(D - m) / k); d = m - k * np.log(e.sum(0))
            for c in carve: d = _smax(d, -_prim(P, c), .5)
            return (d, D) if full else d
        G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32)
        d = field(G)
        v, f, _, _ = marching_cubes(d, 0.0); v = v * vox + lo
        _, D = field(v, True); m = D.min(0); e = np.exp(-(D - m) / (k * 1.3)); e /= e.sum(0)
        w = {}
        for i, p in enumerate(prims): w[p[0]] = w.get(p[0], 0) + e[i]
        t = tone(v) if tone else 0.0
        return s.add(v, f, w, mat, t, part)
    # -- curved armour plate. n = outward normal, up = plate's "top" direction
    def plate(s, bone, c, n, up, w, h, prof=(1, 1), ru=1e3, rv=1e3, th=1.0, mat='rust', rim=.10, rivets=(), tone=0.0, seam=0.0, part=None, skew=0.0, dent=0.0, rmat=None):
        n = unit(n); X = unit(np.cross(up, n)); U = np.cross(n, X); c = np.array(c, float); nu, nv = 11, 11
        def P(u, v, off=0.0):
            hw = lerpl(prof, v) * w / 2; a = u * hw; b = (v - .5) * h
            x = ru * np.sin(a / ru); z = ru * (np.cos(a / ru) - 1); y = rv * np.sin(b / rv); z2 = rv * (np.cos(b / rv) - 1)
            return c + np.multiply.outer(x + skew * (v - .5), X) + np.multiply.outer(y, U) + np.multiply.outer(z + z2 + off + dent * (1 - np.abs(u)), n)
        uu, vv = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv), indexing='ij'); uu, vv = uu.ravel(), vv.ravel()
        top = P(uu, vv); e = np.maximum(np.abs(uu), np.abs(vv * 2 - 1))
        t = np.where(e > .85, rim, -.03) + tone - seam * (np.abs(uu) < .05)
        q = lambda i, j: i * nv + j
        f = [(q(i, j), q(i + 1, j), q(i + 1, j + 1), q(i, j + 1)) for i in range(nu - 1) for j in range(nv - 1)]
        part = s.add(top, f, bone, mat, t, part)
        ring = [(u, 0.) for u in np.linspace(-1, 1, nu)] + [(1., v) for v in np.linspace(0, 1, nv)[1:]] + [(u, 1.) for u in np.linspace(1, -1, nu)[1:]] + [(-1., v) for v in np.linspace(1, 0, nv)[1:-1]]
        R = np.array(ring); a, b = P(R[:, 0], R[:, 1]), P(R[:, 0] * .97, R[:, 1], -th); m = len(R)
        s.add(np.vstack([a, b]), [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)], bone, mat, tone + .02, part)
        for (u, v) in rivets: s.ball(bone, P(np.array(u), np.array(v), .1), .75, rmat or mat, .30, part=None if rmat else part)
        return part
    def layers(s, bone, c, R, side, els, w, h, mat, first=0.0, **k):
        """overlapping lames wrapped over a shoulder/hip dome; els = elevation angles (deg) from the outside upwards"""
        c = np.array(c, float); R = np.array(R, float)
        for i, e in enumerate(els):
            a = math.radians(e); n = V(0, side * math.cos(a), math.sin(a)); u = V(0, -side * math.sin(a), math.cos(a)); kk = dict(k); kk['tone'] = k.get('tone', 0) + .02 * i
            s.plate(bone, c + n * R * (1 - .015 * i), n, u, w[i] if np.ndim(w) else w, h, ru=R[0], rv=R[2] * 1.15, th=1.6, mat=mat, **kk)
    def tube(s, pts, radii, bones, mat, n=None, seg=9, band=0.0, bandn=0, tone=0.0, flat=1.0, part=None, cap=True, bump=0.0):
        """smooth tube; bones = one bone or list (interpolated along the length)"""
        n = n or max(6, 3 * len(pts)); C = catmull(pts, n); T = np.gradient(C, axis=0); r = lerpl(radii, np.linspace(0, 1, n))
        ref = V(0, 1, 0) if abs(unit(T[0])[1]) < .8 else V(0, 0, 1)
        vs, ts = [], []; X = unit(np.cross(T[0], ref)); bones = [bones] if isinstance(bones, str) else bones
        for i in range(n):
            t = unit(T[i]); X = unit(X - t * (X @ t)); Y = np.cross(t, X); a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
            b = math.sin(2 * np.pi * bandn * i / (n - 1)) if bandn else 0.0
            rr = r[i] * (1 + bump * b)
            vs.append(C[i] + rr * (np.outer(np.cos(a), X) + flat * np.outer(np.sin(a), Y))); ts.append(np.full(seg, tone + band * b))
        f = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
        vv = np.vstack(vs); tt = np.concatenate(ts); tri = [(a, b, c) for a, b, c, d in f] + [(a, c, d) for a, b, c, d in f]
        if cap:
            m = len(vv); vv = np.vstack([vv, C[0], C[-1]]); tt = np.append(tt, [tone, tone])
            tri += [(m, (j + 1) % seg, j) for j in range(seg)] + [(m + 1, (n - 1) * seg + j, (n - 1) * seg + (j + 1) % seg) for j in range(seg)]
        ring = np.repeat(np.linspace(0, len(bones) - 1, n), seg); 
        if cap: ring = np.append(ring, [0, len(bones) - 1])
        w = {}
        for i, b in enumerate(bones): w[b] = w.get(b, 0) + np.clip(1 - np.abs(ring - i), 0, 1)
        return s.add(vv, tri, w, mat, tt, part)
    def horn(s, bone, pts, r0, r1=.25, mat='horn', bands=6, band=.10, **k):
        return s.tube(pts, [r0, (r0 * .7 + r1 * .3), r1], bone, mat, n=16, band=band, bandn=bands, **k)
    def spike(s, bone, base, tip, r, mat, tone=0.0, part=None, flat=1.0):
        b, t = np.array(base, float), np.array(tip, float)
        return s.tube([b, (b + t) / 2, t], [r, r * .55, .12], bone, mat, n=4, seg=6, tone=tone, part=part, flat=flat)
    def lathe(s, bone, a, b, prof, mat, seg=16, tone=0.0, flat=1.0, part=None, ref=None):
        """prof: list of (t along a->b in 0..1, radius[, mat[, tone]]), hard edges between rings"""
        a, b = np.array(a, float), np.array(b, float); T = unit(b - a); L = np.linalg.norm(b - a)
        ref = np.array(ref, float) if ref is not None else (V(0, 1, 0) if abs(T[1]) < .8 else V(1, 0, 0))
        X = unit(np.cross(T, ref)); Y = np.cross(T, X); an = np.linspace(0, 2 * np.pi, seg, endpoint=False)
        if part is None: s.pid += 1; part = s.pid
        circ = lambda t, r: a + T * L * t + r * (np.outer(np.cos(an), X) + flat * np.outer(np.sin(an), Y))
        quad = [(j, (j + 1) % seg, seg + (j + 1) % seg, seg + j) for j in range(seg)]
        for p, q in zip(prof[:-1], prof[1:]):
            m = q[2] if len(q) > 2 else mat; tn = q[3] if len(q) > 3 else 0.0
            s.add(np.vstack([circ(p[0], p[1]), circ(q[0], q[1])]), quad, bone, m, tone + tn, part)
        for p in (prof[0], prof[-1]):
            if p[1] > .05:
                vv = np.vstack([circ(p[0], p[1]), a + T * L * p[0]]); m = p[2] if len(p) > 2 else mat
                s.add(vv, [(j, (j + 1) % seg, seg) for j in range(seg)], bone, m, tone, part)
        return part
    def ball(s, bone, c, r, mat, tone=0.0, part=None, R=None, e=1.0, nu=10, nv=7):
        """ellipsoid; e<1 gives a rounded box (superellipsoid)"""
        r = np.array([r, r, r] if np.isscalar(r) else r, float); c = np.array(c, float)
        u = np.linspace(0, 2 * np.pi, nu, endpoint=False); v = np.linspace(-np.pi / 2, np.pi / 2, nv); uu, vv = np.meshgrid(u, v, indexing='ij')
        g = lambda x: np.sign(x) * np.abs(x) ** e
        P = np.stack([g(np.cos(vv)) * g(np.cos(uu)), g(np.cos(vv)) * g(np.sin(uu)), g(np.sin(vv))], -1).reshape(-1, 3) * r
        if R is not None: P = P @ np.asarray(R).T
        f = [(i * nv + j, ((i + 1) % nu) * nv + j, ((i + 1) % nu) * nv + j + 1, i * nv + j + 1) for i in range(nu) for j in range(nv - 1)]
        return s.add(P + c, f, bone, mat, tone, part)
    def rbox(s, bone, c, half, mat, R=None, e=.28, tone=0.0, part=None):
        return s.ball(bone, c, half, mat, tone, part, R, e, nu=24, nv=13)
    def cloth(s, bones, top, down, length, mat, rag=.35, seed=0, nv=8, wave=.6, tone=0.0, out=None, holes=0, flare=0.0):
        """hanging torn cloth: top = polyline, down = direction, bones = vertical chain"""
        rs = np.random.RandomState(seed); nu = max(8, 4 * len(top)); T = catmull(top, nu) if len(top) > 2 else np.linspace(top[0], top[1], nu)
        down = unit(down); L = np.array([length * (1 - rag * abs(math.sin(i * 1.9 + seed)) * rs.uniform(.5, 1)) for i in range(nu)])
        cen = T.mean(0); vs, ts, vv = [], [], []
        for i in range(nu):
            for j in range(nv):
                q = j / (nv - 1); fold = math.sin(i * 1.7 + seed)
                p = T[i] + down * L[i] * q + (T[i] - cen) * flare * q
                if out is not None: p = p + np.array(out, float) * fold * wave * (.3 + q)
                vs.append(p); ts.append(tone + .10 * fold - .06 * q); vv.append(q)
        f = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]
        if holes: f = [q for q in f if not (rs.rand() < holes and nv * .4 < q[0] % nv < nv - 1)]
        x = np.array(vv) * (len(bones) - 1); w = {}
        for i, b in enumerate(bones): w[b] = w.get(b, 0) + np.clip(1 - np.abs(x - i), 0, 1)
        return s.add(vs, f, w, mat, ts)

def _prim(P, p):
    if isinstance(p[1], str):
        q = P - np.array(p[2], float); r = np.array(p[3], float)
        if len(p) > 4: q = q @ rot(ry=p[4])
        k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1) + 1e-6
        return k0 * (k0 - 1) / k1
    a, b = np.array(p[1], float), np.array(p[2], float); ab = b - a
    t = np.clip((P - a) @ ab / max(ab @ ab, 1e-6), 0, 1)
    return np.linalg.norm(P - a - t[..., None] * ab, axis=-1) - (p[3] + (p[4] - p[3]) * t)
def _smax(a, b, k):
    h = np.clip(.5 + .5 * (a - b) / k, 0, 1); return b * (1 - h) + a * h + k * h * (1 - h)

# ------------------------------------------------------------------ posing
class Pose:
    def __init__(s, cr): s.c = cr; s.D = {}; s.clamped = 0; s.glow = 0.0; s.muzzle = None
    def par(s, b):
        p = s.c.bones[b]['parent']
        if p is None: return np.eye(4)
        if p not in s.D: s.fk(p)
        return s.D[p]
    def fk(s, b, rx=0, ry=0, rz=0, t=(0, 0, 0), abs_rot=None):
        """rotate about creature axes at the bone head. +ry = nose down / limb swings back, +rz = turn left, +rx = roll left side up"""
        h = s.c.bones[b]['head']; P = s.par(b)
        R = rot(rx, ry, rz) if abs_rot is None else P[:3, :3].T @ abs_rot
        s.D[b] = P @ m4(R, h + np.array(t, float) - R @ h); return s
    def pt(s, b, p): return (s.D[b] @ np.append(np.array(p, float), 1))[:3]
    def head(s, b): return s.pt(b, s.c.bones[b]['head'])
    def tail(s, b): return s.pt(b, s.c.bones[b]['tail'])
    def ik(s, b1, b2, target, pole, end=None):
        """two-bone IK: end (default tail of b2) reaches target, joint bends towards pole direction"""
        B = s.c.bones; P = s.par(b1); h = B[b1]['head']; H = (P @ np.append(h, 1))[:3]
        k = B[b2]['head']; e = B[b2]['tail'] if end is None else np.array(end, float)
        l1, l2 = np.linalg.norm(k - h), np.linalg.norm(e - k); d = np.array(target, float) - H; L = np.linalg.norm(d)
        if L > (l1 + l2) * .998: s.clamped = max(s.clamped, L - (l1 + l2)); d = d / L * (l1 + l2) * .998; L = (l1 + l2) * .998
        L = max(L, abs(l1 - l2) * 1.02 + .01); u = unit(d); pole = np.array(pole, float); pole = unit(pole - u * (pole @ u))
        a = (l1 * l1 - l2 * l2 + L * L) / (2 * L); hh = math.sqrt(max(l1 * l1 - a * a, 0)); K = H + u * a + pole * hh; E = H + u * L
        R0 = P[:3, :3]; R1 = align(R0 @ (k - h), K - H) @ R0; s.D[b1] = m4(R1, H - R1 @ h)
        R2 = align(R1 @ (e - k), E - K) @ R1; s.D[b2] = m4(R2, K - R2 @ k); return s
    def done(s):
        for b in s.c.order:
            if b not in s.D: s.fk(b)
        return s.D

def gait(p, duty, stride, lift):
    """planted foot: returns (x offset, z, swing 0..1 or -1 in stance)"""
    p %= 1.0; A = duty * stride / 2
    if p < duty: return A * (1 - 2 * p / duty), 0.0, -1.0
    q = (p - duty) / (1 - duty); e = q * q * (3 - 2 * q)
    return -A + 2 * A * e, lift * math.sin(math.pi * min(1, q * 1.05)) ** .8, q

def keys(spec, n):
    """'0 -3 -6' -> n values; fewer values than n are spline-resampled"""
    a = np.array([float(x) for x in spec.split()]) if isinstance(spec, str) else np.atleast_1d(np.array(spec, float))
    if len(a) == n: return a
    if len(a) == 1: return np.repeat(a, n)
    return catmull(a[:, None], n)[:, 0]
class Track:
    """per-frame parameters: Track(5, x='0 -4 -6 -6 -6'); missing names read as 0"""
    def __init__(s, n, **k): s.n = n; s.k = {a: keys(b, n) for a, b in k.items()}
    def at(s, i): return Fr({a: float(b[i]) for a, b in s.k.items()})
class Fr(dict):
    def __getattr__(s, a): return s.get(a, 0.0)

# ------------------------------------------------------------------ facings
def facing(i, n=16):
    th = i * 2 * math.pi / n; phi = math.atan2(math.sin(th) / SP, math.cos(th))
    return phi, math.hypot(math.cos(th), math.sin(th) / SP)       # heading, ground px per screen px
def project(p, phi):
    """creature space -> screen px relative to the ground origin (y down)"""
    c, s = math.cos(-phi), math.sin(-phi); x, y, z = p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]
    return x, -(y * SP + z * CP)

# ------------------------------------------------------------------ Blender scene
class Stage:
    def __init__(s, cr, tile, facings, anchor=.66):
        s.c = cr; s.T = tile; s.fac = list(facings); s.anchor = round(anchor * tile)
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = s.sc = bpy.context.scene
        n = len(s.fac); s.cols = min(4, n); s.rows = -(-n // s.cols)
        r = sc.render; r.engine = 'CYCLES'; r.resolution_x = s.cols * tile * SS; r.resolution_y = s.rows * tile * SS
        r.film_transparent = True; r.use_persistent_data = False; r.threads_mode = 'AUTO'
        cy = sc.cycles; cy.device = 'CPU'; cy.samples = 1; cy.use_adaptive_sampling = False; cy.use_denoising = False
        cy.max_bounces = 0; cy.pixel_filter_type = 'BOX'; r.filter_size = .01; cy.filter_width = .01; cy.use_auto_tile = False
        r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'; r.image_settings.exr_codec = 'NONE'
        vl = sc.view_layers[0]; vl.use_pass_normal = True; vl.use_pass_z = True; vl.use_pass_diffuse_direct = True
        for a in ('ida', 'rest'): x = vl.aovs.add(); x.name = a; x.type = 'COLOR'
        cam = bpy.data.cameras.new('cam'); cam.type = 'ORTHO'; W, H = s.cols * tile, s.rows * tile; cam.ortho_scale = max(W, H); cam.clip_end = 4000
        co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
        mid = CAM_R * W / 2 - CAM_U * H / 2; co.matrix_world = Matrix(m4(np.stack([CAM_R, CAM_U, -CAM_F], 1), mid - CAM_F * 1000).tolist())
        su = bpy.data.lights.new('key', 'SUN'); su.energy = math.pi; su.angle = 0; so = bpy.data.objects.new('key', su); sc.collection.objects.link(so)
        z = LIGHT; x = unit(np.cross(V(0, 0, 1), z)); so.matrix_world = Matrix(m4(np.stack([x, np.cross(z, x), z], 1), z * 1500).tolist())
        s._mesh(); s._rig(); s.frame = 0
    def _mesh(s):
        c = s.c; Vv = np.vstack(c.V).astype(np.float32); F = np.vstack(c.F).astype(np.int32); A = np.vstack(c.A).astype(np.float32)
        me = s.me = bpy.data.meshes.new(c.name); me.vertices.add(len(Vv)); me.vertices.foreach_set('co', Vv.ravel())
        me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F))
        me.polygons.foreach_set('loop_start', np.arange(0, F.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True); me.validate()
        for nm, d in (('ida', A), ('rest', Vv)): at = me.attributes.new(nm, 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', d.ravel())
        m = bpy.data.materials.new('data'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
        o = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfDiffuse'); b.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(b.outputs[0], o.inputs[0])
        for nm in ('ida', 'rest'):
            at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = nm; ao = nt.nodes.new('ShaderNodeOutputAOV'); ao.aov_name = nm; nt.links.new(at.outputs['Vector'], ao.inputs[0])
        me.materials.append(m); s.info = (len(Vv), len(F))
    def _rig(s):
        c = s.c; arm = bpy.data.armatures.new(c.name + '_rig'); objs = []
        ob0 = bpy.data.objects.new('tmp', arm); s.sc.collection.objects.link(ob0); bpy.context.view_layer.objects.active = ob0; bpy.ops.object.mode_set(mode='EDIT')
        for n in c.order:
            b = c.bones[n]; e = arm.edit_bones.new(n); e.head = b['head']; t = b['tail']; e.tail = t if np.linalg.norm(t - b['head']) > .1 else b['head'] + V(0, 0, 1)
            if b['parent']: e.parent = arm.edit_bones[b['parent']]
        bpy.ops.object.mode_set(mode='OBJECT'); s.sc.collection.objects.unlink(ob0); bpy.data.objects.remove(ob0)
        s.L = {n: np.array(arm.bones[n].matrix_local) for n in c.order}
        proto = bpy.data.objects.new('proto', s.me); idx = 0; W = {}
        for v, w in zip(c.V, c.W):
            for b, x in w.items(): W.setdefault(b, []).append((idx, np.broadcast_to(x, len(v))))
            idx += len(v)
        s.sc.collection.objects.link(proto)
        for b, l in W.items():
            g = proto.vertex_groups.new(name=b)
            for off, x in l:
                q = np.round(np.clip(x, 0, 1) * 20).astype(int)
                for lv in range(1, 21):
                    ii = np.nonzero(q == lv)[0]
                    if len(ii): g.add((ii + off).tolist(), lv / 20, 'REPLACE')
        s.arms = []
        for i, f in enumerate(s.fac):
            ao = bpy.data.objects.new(f'rig_{f}', arm); s.sc.collection.objects.link(ao); mo = proto.copy(); s.sc.collection.objects.link(mo); mo.parent = ao
            md = mo.modifiers.new('a', 'ARMATURE'); md.object = ao; phi, _ = facing(f)
            pos = CAM_R * ((i % s.cols + .5) * s.T) - CAM_U * ((i // s.cols) * s.T + s.anchor)
            ao.matrix_world = Matrix(m4(rot(rz=math.degrees(-phi)), pos).tolist()); s.arms.append(ao)
        s.sc.collection.objects.unlink(proto); bpy.context.view_layer.update()
    def apply(s, ao, D):
        L = s.L; pb = ao.pose.bones
        for n in s.c.order:
            p = s.c.bones[n]['parent']; Pn = D[n] @ L[n]
            B = np.linalg.inv(L[n]) @ Pn if p is None else np.linalg.inv(np.linalg.inv(L[p]) @ L[n]) @ np.linalg.inv(D[p] @ L[p]) @ Pn
            pb[n].matrix_basis = Matrix(B.tolist())
    def render(s, poses):
        """poses: one D dict per facing. returns list of dict of supersampled arrays"""
        for ao, D in zip(s.arms, poses): s.apply(ao, D)
        fn = f'{TMP}/{s.c.name}_{os.getpid()}.exr'; s.sc.render.filepath = fn
        with _quiet(): bpy.ops.render.render(write_still=True)
        import OpenEXR
        ch = OpenEXR.File(fn, separate_channels=True).channels(); os.remove(fn)
        def g(sfx):
            for k in ch:
                if k.endswith(sfx): return ch[k].pixels
            raise KeyError(sfx + str(list(ch)))
        al = g('Combined.A'); ida = np.stack([g('ida.R') if any(k.endswith('ida.R') for k in ch) else g('ida.X'), g('ida.G') if any(k.endswith('ida.G') for k in ch) else g('ida.Y'), g('ida.B') if any(k.endswith('ida.B') for k in ch) else g('ida.Z')], -1)
        sf = 'RGB' if any(k.endswith('rest.R') for k in ch) else 'XYZ'; rest = np.stack([g('rest.' + x) for x in sf], -1)
        N = np.stack([g('Normal.' + x) for x in 'XYZ'], -1); Z = g('Depth.Z' if any(k.endswith('Depth.Z') for k in ch) else 'Depth.V'); df = g('DiffDir.R')
        out = []; t = s.T * SS
        for i in range(len(s.fac)):
            y, x = (i // s.cols) * t, (i % s.cols) * t; q = np.s_[y:y + t, x:x + t]
            out.append(dict(a=al[q] > .5, id=ida[q], rest=rest[q], n=N[q], z=Z[q], d=df[q]))
        return out

class _quiet:
    def __enter__(s): s.o = os.dup(1); s.n = os.open(os.devnull, os.O_WRONLY); os.dup2(s.n, 1)
    def __exit__(s, *a): os.dup2(s.o, 1); os.close(s.o); os.close(s.n)

# ------------------------------------------------------------------ pixel conversion
def vnoise(P, cell, seed=0):
    P = P / cell + 97.3 + seed * 13.7; i = np.floor(P).astype(np.int64); f = P - i; f = f * f * (3 - 2 * f); r = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((i[..., 0] + dx) * 73856093 ^ (i[..., 1] + dy) * 19349663 ^ (i[..., 2] + dz) * 83492791 ^ seed * 7919) & 0xFFFFFF
                h = ((h * 1103515245 + 12345) >> 8) & 0xFFFF
                r = r + h / 65535.0 * (f[..., 0] if dx else 1 - f[..., 0]) * (f[..., 1] if dy else 1 - f[..., 1]) * (f[..., 2] if dz else 1 - f[..., 2])
    return r
def _blk(a):
    h, w = a.shape[0] // SS, a.shape[1] // SS
    return a.reshape(h, SS, w, SS, *a.shape[2:]).swapaxes(1, 2).reshape(h, w, SS * SS, *a.shape[2:])
def _sh(a, dy, dx, fill):
    """value of the neighbour at (y+dy, x+dx)"""
    o = np.full_like(a, fill); h, w = a.shape
    o[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)] = a[max(0, dy):h - max(0, -dy), max(0, dx):w - max(0, -dx)]
    return o

class Pixeler:
    def __init__(s, cr, outline=('0a0607', '1c100d'), cover=.42):
        s.c = cr; s.names = list(cr.mats); s.mats = [cr.mats[n] for n in s.names]; s.cover = cover
        s.pal = [(0, 0, 0)]; s.look = {}
        def reg(h):
            if h not in s.look: s.look[h] = len(s.pal); s.pal.append(hexrgb(h))
            return s.look[h]
        s.out = [reg(h) for h in outline]
        s.ramp = [np.array([reg(h) for h in m.ramp]) for m in s.mats]; s.alt = [np.array([reg(h) for h in m.alt[0]]) if m.alt else None for m in s.mats]
        s.off = [reg(m.off) if m.off else None for m in s.mats]
        assert len(s.pal) - 1 <= getattr(cr, 'colours', 32), f'{cr.name}: {len(s.pal)-1} colours'
    def frame(s, t, prev=None, glow=0.0): return s.finish(s.reduce(t), prev, glow)
    def reduce(s, t):
        """supersampled passes -> small per-output-pixel buffers"""
        a = t['a']; INF = 1e6; z = np.where(a, t['z'], INF); mid = np.where(a, np.rint(t['id'][..., 0]), 0).astype(np.int32); pid = np.where(a, np.rint(t['id'][..., 1]), 0).astype(np.int32)
        # crease lines and lit edges at supersampled resolution
        cr = np.array([9.] + [m.crease for m in s.mats])[mid]; line = np.zeros(a.shape, bool); lit = np.zeros(a.shape, bool); k = 3
        for dy, dx in ((0, k), (0, -k), (k, 0), (-k, 0)):
            zn, pn = _sh(z, dy, dx, INF), _sh(pid, dy, dx, 0); dz = z - zn
            line |= a & (((pn != pid) & (dz > cr)) | (dz > 3.6))
            if (dy, dx) in ((-k, 0), (0, -k)): lit |= a & ((pn != pid) & (dz < -.8))
        B = {q: _blk(v) for q, v in dict(a=a, mid=mid, z=z, line=line, lit=lit, d=t['d'], tone=t['id'][..., 2], pid=pid).items()}; Nn = _blk(t['n']); Rr = _blk(t['rest'])
        cov = B['a'].mean(2) >= s.cover; H, W = cov.shape
        # majority material (weighted)
        nm = len(s.mats); votes = np.zeros((H, W, nm + 1), np.float32)
        for i, m in enumerate(s.mats): votes[..., i + 1] = (B['mid'] == i + 1).sum(2) * m.prio
        M = votes.argmax(2); M[~cov] = 0
        sel = (B['mid'] == M[..., None]) & B['a']; w = sel.astype(np.float32); ws = np.maximum(w.sum(2), 1e-6); av = lambda x: (x * w).sum(2) / ws
        N = (Nn * w[..., None]).sum(2); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-6; R = (Rr * w[..., None]).sum(2) / ws[..., None]
        zl = np.where(cov, av(np.where(B['a'], B['z'], 0)), INF); d = av(B['d']); tone = av(B['tone']); ln = av(B['line']); le = av(B['lit'])
        # screen-space occlusion
        ao = np.zeros((H, W), np.float32)
        for r in (2, 4, 7):
            for dy, dx in ((0, r), (0, -r), (-r, 0), (r, 0), (-r, r), (-r, -r)):
                dd = zl - _sh(zl, dy, dx, INF); ao += np.clip((dd - 1) / (r * 1.2), 0, 1) * np.clip(2 - dd / 14, 0, 1) / 18
        up = N[..., 2]; hv = unit(LIGHT - CAM_F); sp = np.clip(N @ hv, 0, 1); ndl = N @ LIGHT
        base = .15 + .19 * (.5 + .5 * up) + .10 * np.clip(ndl, -1, 0) + .27 * np.clip(ndl, 0, 1) + .33 * d - .50 * ao + tone
        return tuple(x.astype(np.float32) if x.dtype == np.float64 else x for x in (M, N, R, base, tone, ln, le, d, sp))
    def finish(s, red, prev=None, glow=0.0):
        """shade -> palette index, with hysteresis against the previous frame, then outline"""
        M, N, R, base, tone, ln, le, d, sp = red; H, W = M.shape
        out = np.zeros((H, W), np.int32); S = np.zeros((H, W), np.float32)
        for i, m in enumerate(s.mats):
            q = M == i + 1
            if not q.any(): continue
            n = len(m.ramp); 
            if m.glow: v = .35 + .65 * np.clip(-(N[q] @ CAM_F), 0, 1) ** 1.5 + tone[q] + glow
            else:
                b0 = base[q] if not m.thin else .55 * (.20 + .15 * np.abs(N[q][:, 2]) + .55 * np.abs(N[q] @ LIGHT) + tone[q]) + .45 * base[q]
                v = b0 + m.bias + m.spec * sp[q] ** 14 * (d[q] > .15) + m.edge * le[q]
                if m.noise: v = v + (vnoise(R[q], m.noise[0], 1) - .5) * 2 * m.noise[1]
            S[q] = np.clip(v, 0, .999) * n
        lev = np.floor(S).astype(np.int32)
        if prev is not None:      # temporal hysteresis: keep the old level unless it clearly changed
            pM, pL = prev; keep = (pM == M) & (np.abs(S - (pL + .5)) < .5 + .30); lev = np.where(keep, pL, lev)
        for i, m in enumerate(s.mats):
            q = M == i + 1
            if not q.any(): continue
            lv = np.clip(lev[q], 0, len(m.ramp) - 1); rr = s.ramp[i]
            if not m.glow and m.lines: lv = np.where(ln[q] > .45, 0, np.where(ln[q] > .22, np.maximum(lv - 1, 0), lv))
            o = rr[lv]
            if m.alt is not None:
                pat = vnoise(R[q], m.alt[1], 2) * .65 + vnoise(R[q], m.alt[1] * .5, 3) * .35; o = np.where(pat > m.alt[2], s.alt[i][np.clip(lv, 0, len(s.alt[i]) - 1)], o)
            if m.glow and glow <= -1 and s.off[i]: o = np.full(o.shape, s.off[i])
            out[q] = o
        s._clean(out, M, lev)
        # selective outline
        e = out == 0; nb = lambda dy, dx: _sh(out, dy, dx, 0) > 0
        low = nb(-1, 0) | nb(0, -1); hi = nb(1, 0) | nb(0, 1)      # outline below/right of the body, or above/left (lit side)
        res = out.copy(); res[e & hi] = s.out[1]; res[e & low] = s.out[0]
        return res.astype(np.uint8), (M, lev)
    def _clean(s, out, M, lev):
        """remove single-pixel specks that differ from every neighbour"""
        nbs = [_sh(out, dy, dx, 0) for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0))]
        lone = (out > 0) & np.all([n != out for n in nbs], axis=0); glow = np.isin(M, [i + 1 for i, m in enumerate(s.mats) if m.glow or m.prio > 1.4])
        st = np.stack(nbs); same = np.zeros(out.shape, int); best = np.zeros(out.shape, out.dtype)
        for i in range(4):
            c = (st == st[i]).sum(0) * (st[i] > 0); u = c > same; best = np.where(u, st[i], best); same = np.maximum(same, c)
        fix = lone & ~glow & (same >= 2); out[fix] = best[fix]
        # specks of coverage with no neighbours at all
        iso = (out > 0) & (np.sum([n > 0 for n in nbs], axis=0) == 0); out[iso] = 0

# ------------------------------------------------------------------ packing
def pack(sizes, pad=2, maxw=4096):
    """skyline bottom-left; sizes [(w,h)] -> positions, W, H (best of several widths)"""
    order = sorted(range(len(sizes)), key=lambda i: (-sizes[i][1], -sizes[i][0])); area = sum((w + pad) * (h + pad) for w, h in sizes); best = None
    for W in (512, 768, 1024, 1280, 1536, 2048, 2560, 3072, 3584, 4096):
        if W * 4096 < area or W < max(w for w, h in sizes) + 2 * pad: continue
        sky = np.full(W, pad, int); pos = [None] * len(sizes)
        for i in order:
            w, h = sizes[i][0] + pad, sizes[i][1] + pad
            from numpy.lib.stride_tricks import sliding_window_view as sw
            tops = sw(sky[pad:], w).max(1); x = int(tops.argmin()); y = int(tops[x]); pos[i] = (x + pad, y); sky[pad + x:pad + x + w] = y + h
        Hh = int(sky.max())
        if Hh <= 4096 and (best is None or max(W, Hh) * 1.0 + W * Hh / 4e3 < best[0]): best = (max(W, Hh) + W * Hh / 4e3, pos, W, Hh)
    assert best, f'atlas overflow, area {area/1e6:.1f} Mpx'
    return best[1:]
