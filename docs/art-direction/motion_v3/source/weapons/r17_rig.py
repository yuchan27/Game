"""Joint hierarchy, two-bone IK, gait generator, cape and clip poses for R-17."""
import numpy as np
from math import pi, sin, cos, radians, sqrt
from scipy.interpolate import PchipInterpolator, CubicSpline, RectBivariateSpline
from r17_model import *

rad = np.radians
nrm = lambda v: v / (np.linalg.norm(v) + 1e-9)
def ypr(y, p, r): return rot('z', radians(y)) @ rot('y', radians(p)) @ rot('x', radians(r))
def about(R, world, rest): return M4(R, np.asarray(world) - R @ np.asarray(rest, float))
def ap(M, p): return M[:3, :3] @ np.asarray(p, float) + M[:3, 3]

BASE = dict(
    root=(0, 0, 0), rootr=(0, 0, 0),
    pel=(0, 0, 0), pelr=(0, 0, 0), belt=(0, 0, 0), ch=(0, 0, 0), chp=(0, 0, 0), hd=(0, 0, 0),
    rh=(6, -22, 44), wp=(0, -30, 60), lh=(2, 22, 43), lw=(0, 0, 0), grip2=(0,), two=0,
    rpole=(-.75, -.55, -.35), lpole=(-.75, .55, -.35),
    fL=(2, 8.0, ANKLE_Z, 0, 0, 10), fR=(-3, -8.0, ANKLE_Z, 0, 0, -14),
    kL=(1, .18, 0), kR=(1, -.18, 0), tas=(0,) * 6, scap=(0, 0), sword=(0,) * 7, drop=(0,), breath=(0,),
    tw=(0, 0, 0, 0), grab=(0,), vial=(0, 0),      # v3.1: long-axis twist (pelvis, belt, chest, head); free hand -> shaft 0..1; vial scale + glow radius
)
WARN = []

def ik2(A, B, l1, l2, pole, tag=''):
    d = B - A; L = np.linalg.norm(d); mx = (l1 + l2) * .9985
    if L > mx:
        if tag and L - mx > .15: WARN.append((tag, round(float(L - mx), 2)))
        B = A + d / L * mx; d = B - A; L = mx
    L = max(L, abs(l1 - l2) + .5)
    n = d / np.linalg.norm(d); c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); h = l1 * sqrt(max(0, 1 - c * c))
    p = pole - n * pole.dot(n); p = nrm(p)
    return A + n * l1 * c + p * h, B

def limb(A, B, front):
    z = nrm(A - B); x = nrm(front - z * front.dot(z)); return M4(np.stack([x, np.cross(z, x), z], 1), A)

def bones(p, tag=''):
    p = {**BASE, **p}; g = {k: np.asarray(v, float) for k, v in p.items() if not isinstance(v, (int, str))}
    M = {}
    Rr = ypr(*g['rootr']); root = about(Rr, g['root'], (0, 0, 0))
    tw = [rot('z', radians(q)) for q in g['tw']]; Rp = Rr @ ypr(*g['pelr']) @ tw[0]; hipc = ap(root, (g['pel'][0], g['pel'][1], HIP_Z + LEGX + g['pel'][2]))
    M['pelvis'] = about(Rp, hipc, (0, 0, HIP_Z))
    Rb = Rr @ ypr(*g['belt']) @ tw[1]; beltc = ap(M['pelvis'], (0, 0, WAIST_Z)) + Rr @ g['chp'] * .35
    M['belt'] = about(Rb, beltc, (0, 0, WAIST_Z))
    Rc = Rr @ ypr(*g['ch']) @ tw[2]; M['chest'] = about(Rc, ap(M['pelvis'], (0, 0, WAIST_Z)) + Rr @ g['chp'] + np.array([0, 0, g['breath'][0]]), (0, 0, WAIST_Z))
    M['head'] = about(Rr @ ypr(*g['hd']) @ tw[3], ap(M['chest'], NECK), NECK)
    for k, (n, a) in enumerate((('tasFL', .6), ('tasFR', -.6), ('tasL', 1.62), ('tasR', -1.62), ('tasBL', 2.62), ('tasBR', -2.62))):
        ax = np.array([-sin(a), cos(a), 0]); t = -radians(g['tas'][k]); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        R = np.eye(3) + sin(t) * K + (1 - cos(t)) * K @ K
        h = np.array([9 * cos(a), 12 * sin(a), 54.])
        M[n] = M['belt'] @ about(R, h, h)
    # weapon
    Rw = Rr @ ypr(g['wp'][0], -g['wp'][1], g['wp'][2]); rh = ap(root, g['rh'] + [0, 0, LEGX])
    if p['two']:
        lg = rh + Rw @ np.array([g['grip2'][0], 0, 0 if p['two'] == 1 else -.6]); Rl = Rw
    else:
        lg = ap(root, g['lh'] + [0, 0, LEGX]); Rl = Rr @ ypr(g['lw'][0], -g['lw'][1], g['lw'][2]); gr = g['grab'][0]
        if gr > 0:                                                  # free hand travelling to / from the weapon shaft
            lg = lg + (rh + Rw @ np.array([g['grip2'][0], 0, 0]) - lg) * gr
            u, _s, v = np.linalg.svd(Rl * (1 - gr) + Rw * gr + 1e-6 * Rw); Rl = u @ np.diag([1, 1, np.linalg.det(u @ v)]) @ v
    def arm(S, sg, grip, R, pole, sc):
        A = ap(M['chest'], SHO * [1, sg, 1] + np.array([0, 0, sc]))
        pole = Rr @ pole; w = R[:, 0]
        # clavicle glide towards far targets
        d = grip - A; far = np.linalg.norm(d) - 32.5
        if far > 0: A = A + nrm(d) * min(far, 4.0)
        b = nrm(A - grip)
        for _ in range(5):
            z = b - w * b.dot(w); z = nrm(z); W = grip + z * HANDL
            E, W2 = ik2(A, W, UARM, FARM, pole, '')
            b = nrm(E - grip)
        E, W2 = ik2(A, W, UARM, FARM, pole, tag + S)
        grip = grip + (W2 - W)
        M['hand' + S] = M4(np.stack([w, np.cross(z, w), z], 1), grip)
        fr = -nrm(pole)
        M['ua' + S] = limb(A, E, fr); M['fa' + S] = limb(E, W2, fr)
        # pauldron follows 45% of the arm swing
        rest = M['chest'][:3, :3] @ nrm(np.array([0, sg * .25, -1.])); dr = nrm(E - A)
        ax = np.cross(rest, dr); s_ = np.linalg.norm(ax); ang = np.arctan2(s_, rest.dot(dr)) * .42
        Rq = np.eye(3)
        if s_ > 1e-6:
            ax = ax / s_; K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Rq = np.eye(3) + sin(ang) * K + (1 - cos(ang)) * K @ K
        M['sho' + S] = M4(Rq @ M['chest'][:3, :3], A)
        return grip, z
    rg, _ = arm('R', -1, rh, Rw, g['rpole'], g['scap'][0])
    lg2, _ = arm('L', 1, lg, Rl, g['lpole'], g['scap'][1])
    if p['two'] or g['grab'][0] > .98:                               # support hand may slide along the shaft, never leave it
        for _k in range(12):
            if np.linalg.norm(lg2 - lg) < .25 or g['grip2'][0] < 7.0: break
            g['grip2'][0] -= .35; lg = rh + Rw @ np.array([g['grip2'][0], 0, 0 if p['two'] == 1 else -.6]); lg2, _ = arm('L', 1, lg, Rl, g['lpole'], g['scap'][1])
    if (p['two'] or g['grab'][0] > .98) and np.linalg.norm(lg2 - lg) > .6: WARN.append((tag + 'offL', round(float(np.linalg.norm(lg2 - lg)), 1)))
    M['weapon'] = M4(Rw, rg); M['vial'] = M4(Rl * max(g['vial'][0], 1e-3), lg2)
    if g['drop'][0] > 0:                                            # released sword: own transform
        q = g['sword']; k = min(1, g['drop'][0]); Rd = ypr(q[3], -q[4], q[5]); M['weapon'] = M4(Rd, q[:3]) if k >= 1 else M['weapon']
    for S, sg in (('L', 1), ('R', -1)):
        H = ap(M['pelvis'], (0, sg * HIP_Y, HIP_Z)); f = g['f' + S]
        A = ap(root, f[:3]); Rf = Rr @ ypr(f[5], f[3], 0); Rt = Rr @ ypr(f[5], f[4], 0)
        K, A2 = ik2(H, A, THIGH, SHIN, Rr @ g['k' + S], tag + 'leg' + S)
        fr = nrm(Rr @ g['k' + S])
        M['th' + S] = limb(H, K, fr)
        # keep the front vector stable when the thigh is near horizontal
        M['sh' + S] = limb(K, A2, nrm(fr + .35 * (K - (H + A2) / 2) / 10))
        a, b = M['th' + S][:3, :3], M['sh' + S][:3, :3]; z = nrm(a[:, 2] + b[:, 2]); x = a[:, 0] + b[:, 0]; x = nrm(x - z * x.dot(z))
        M['kn' + S] = M4(np.stack([x, np.cross(z, x), z], 1), K)
        M['ft' + S] = M4(Rf, A2); M['toe' + S] = about(Rt, ap(M['ft' + S], (BALL_X, 0, -ANKLE_Z)), (BALL_X, 0, -ANKLE_Z))
    return M

# ---- gait ---------------------------------------------------------------
UNIT96 = 95.0 / 97.62                      # px per model unit at --height 96 (measured: helmet top to sole; v3.1 helm is 5 units lower -> figure 4.2 % larger)
GAIT = dict(walk=dict(stride=100. / UNIT96, s=.47, front=23.0, y=6.2, hip=-3.4, bob=1.35, bobph=.25, lift=10, off=52, strike=-20, lean=3, yaw=9),
            run=dict(stride=150. / UNIT96, s=.34, front=21.0, y=5.0, hip=-4.0, bob=2.2, bobph=.43, lift=19, off=62, strike=-12, lean=9, yaw=12))

def foot(G, p):
    """ankle x,z, foot pitch, toe pitch for gait phase p (0 = heel strike)"""
    p %= 1.0; s, st = G['s'], G['stride']
    def stance(p):
        x = G['front'] - st * p; q = p / s
        a = np.interp(q, [0, .16, .16], [G['strike'], 0, 0]) if q < .16 else G['off'] * max(0, (q - .48) / .52) ** 1.7
        if a < 0: P, r = np.array([x - 4.5, 0]), np.array([4.5, ANKLE_Z])
        else: P, r = np.array([x + BALL_X, 0]), np.array([-BALL_X, ANKLE_Z])
        c, k = cos(radians(a)), sin(radians(a)); toe = min(a, 0)
        return P[0] + c * r[0] + k * r[1], P[1] - k * r[0] + c * r[1], a, toe
    if p < s: return stance(p)
    x0, z0, a0, t0 = stance(s - 1e-6); xb = stance(s - .02)[0]; x1, z1, a1, t1 = stance(0)
    q = (p - s) / (1 - s); T = 1 - s
    v0, v1 = (x0 - xb) / .02 * T * .55, -st * T * .30
    h = lambda q: (2*q**3-3*q**2+1)*x0 + (q**3-2*q**2+q)*v0 + (-2*q**3+3*q**2)*x1 + (q**3-q**2)*v1
    z = PchipInterpolator([0, .30, .62, .88, 1], [z0, z0 + G['lift'] * .8, ANKLE_Z + G['lift'] * .75, z1 + 2.2, z1])(q)
    a = PchipInterpolator([0, .22, .60, .88, 1], [a0, a0 + 6, 14, a1, a1])(q)
    t = PchipInterpolator([0, .22, .60, 1], [t0, a0 * .75, 10, t1])(q)
    return h(q), float(z), float(a), float(t)

def gait_pose(kind, ph):
    G = GAIT[kind]; out = {}
    bz = G['hip'] + G['bob'] * cos(4 * pi * (ph - G['bobph']))
    out['pel'] = (0.0, 0.9 * sin(2 * pi * (ph - .02)) * 1.0, bz)
    cs = cos(2 * pi * ph)
    out['pelr'] = (-G['yaw'] * cs, G['lean'] * .5, 2.2 * sin(2 * pi * ph))
    for S, sg, off in (('L', 1, 0), ('R', -1, .5)):
        x, z, a, t = foot(G, ph + off); out['f' + S] = (x, sg * G['y'], z, a, t, sg * 6)
        out['k' + S] = (1, sg * .10, 0)
    out['bz'] = bz
    return out

# ---- cape ---------------------------------------------------------------
NU, NV = 150, 100
U = np.linspace(-1, 1, NU); V_ = np.linspace(0, 1, NV)
_strips = [(-1.0, -.80, .80), (-.80, -.60, .95), (-.60, -.44, .84), (-.44, -.22, 1.0), (-.22, -.06, .88), (-.06, .16, .97), (.16, .33, .82), (.33, .55, 1.0), (.55, .74, .87), (.74, 1.0, .93)]
def cape_mask():
    hem = np.ones(NU)
    for a, b, top in _strips:
        k = (U >= a - 1e-9) & (U <= b + 1e-9); c = a + (b - a) * (.35 + .3 * ((top * 37) % 1)); q = np.where(U < c, (c - U) / (c - a), (U - c) / (b - c))
        hem[k] = top - .20 * np.clip(q[k], 0, 1) ** 1.25
    m = V_[:, None] < hem[None, :]
    uu, vv = U[None, :], V_[:, None]
    for cu, cv, ru, rv, sk in ((-.55, .72, .05, .060, .3), (.60, .70, .045, .055, -.25), (.30, .60, .025, .04, 0), (-.18, .78, .022, .035, 0)):
        d = np.abs((uu - cu - sk * (vv - cv)) / ru) + np.abs((vv - cv) / rv); m = m & (d > 1)
    return m
CMASK = cape_mask()

def folds(phase=0., sway=0.):
    """normal displacement pattern: pinched gathers fanning from the collar"""
    u, v = U[None, :], V_[:, None]
    q = u + .05 * np.sin(5 * v + 2 * u) + .025 * v * np.sin(2 * pi * (1.0 * v - phase) + 3 * u)
    r = lambda x: 1 - 2 * np.abs(np.sin(x)) ** .75
    f = 1.15 * r(3.5 * pi * q / 2 + .5) + .42 * r(7.3 * pi * q / 2 + 1.0)
    env = (.35 + 2.1 * v ** .8) * np.clip(v / .06, 0, 1)
    return f * env

CAPE_STYLE = dict(idle=(9, 19, .10, .7, 66, .78), move=(14, 38, .22, 2.6, 66, .74), run=(26, 56, .26, 3.4, 66, .64), full=(8, 18, .1, 0, 64, .6))
def cape_grid(kind, ph):
    """(NV,NU,3) in rest-chest coordinates; ph in [0,1)"""
    a0, a1, curl, wav, L, flare = CAPE_STYLE[kind]
    ang = U * 1.52
    top = np.stack([-1.2 - 9.8 * np.cos(ang) + 1.0 * np.abs(U) ** 3, 14.6 * np.sin(ang), 80.2 - 1.6 * U ** 2 - 1.0 * np.abs(U) ** 6], 1)
    out = np.stack([-np.ones(NU), flare * 1.55 * np.sin(ang * 1.0), np.zeros(NU)], 1)
    nr = np.stack([-np.cos(ang), np.sin(ang), np.zeros(NU)], 1)
    dv = V_[1] - V_[0]; P = np.zeros((NV, NU, 3)); P[0] = top
    for i in range(1, NV):
        v = V_[i]
        a = a0 + (a1 - a0) * v ** .8 - curl * 60 * max(0, v - .62) ** 1.2 + wav * 5.0 * v ** 1.2 * np.sin(2 * pi * (1.05 * v - ph) + 1.3 * U)
        a = rad(a * (1 - .48 * U ** 2))
        side = out[:, 1] * (np.sin(rad(a0 + (a1 - a0) * v)) * .55 + .16)
        P[i] = P[i - 1] + L * dv * np.stack([-np.sin(a), side, -np.cos(a)], 1)
    v = V_[:, None]
    P[:, :, 1] += (wav * .55 + .3) * v ** 1.5 * np.sin(2 * pi * (.8 * v - ph) + 2.0 * U)
    # shoulders: first few rows roll over the back
    P += (folds(ph) * 1.0)[:, :, None] * nr[None]
    return P

def cowl(ph=0., bob=0.):
    """rolled hood of cloth over the collar + two draped swags; list of (V,F)"""
    out = []
    a = np.linspace(-1.62, 1.62, 40); w = np.cos(a * .95)
    for k, (dr, dz, r0, r1, sag) in enumerate(((.2, 2.4, 1.6, 3.5, 0.), (1.4, -1.4, 1.0, 2.5, 3.2), (1.7, -4.2, .5, 2.1, 7.0))):
        aa = a * (1 - .10 * k); ww = np.clip(np.cos(aa * .95), 0, 1)
        P = np.stack([-1.2 - (9.6 + dr) * np.cos(aa), (14.2 + .2 * dr) * np.sin(aa) * (1 - .06 * k), 80.5 + dz - 1.6 * np.abs(np.sin(aa)) ** 3 - sag * ww ** 2.2], 1)
        r = r0 + (r1 - r0) * ww ** .8 + .30 * np.sin(aa * 7 + k)
        out.append(tube(P, np.maximum(r, .4), 10, squash=.9))
    return out

# ---- clip poses ---------------------------------------------------------
def keyed(keys, t):
    """monotone-cubic interpolation of sparse pose keys [(t, {..})]; missing channels hold their previous value"""
    ts = np.array([k[0] for k in keys]); names = sorted({n for k in keys for n in k[1]}); out = {}
    for n in names:
        if isinstance(BASE[n], int): out[n] = keys[0][1][n]; continue
        cur = np.asarray(keys[0][1].get(n, BASE[n]), float); vals = []
        for _, d in keys:
            cur = np.asarray(d.get(n, cur), float); vals.append(cur)
        vals = np.array(vals)
        out[n] = PchipInterpolator(ts, vals, axis=0)(np.clip(t, ts[0], ts[-1]))
    return out

BL = dict(ch=(-8, 2, 0), hd=(0, 1, 0), belt=(-3, 0, 0), rh=(8, -23.5, 43.5), wp=(2, -30, 52), lh=(5, 23, 44), lw=(-10, 0, 0))
RF = dict(two=1, ch=(-31, 5, 0), hd=(-3, 5, 6), belt=(-12, 0, 0), rh=(15.5, -9.5, 69.5), wp=(0, 0, 0), grip2=(16.5,), rpole=(-.35, -1.0, -.45), lpole=(.15, .55, -1.0))
HV = dict(two=2, ch=(-28, 6, 0), hd=(-3, 3, 0), belt=(-10, 0, 0), rh=(9.5, -12, 51), wp=(20, -24, 25), grip2=(12,), rpole=(-.8, -.6, -.2), lpole=(-.2, .9, -.35))
def mix(b, **k): return {**b, **k}
def add(v, d): return tuple(np.asarray(v, float) + np.asarray(d, float))
PX = 1 / cos(radians(35)) / UNIT96         # exactly one screen pixel of height at --height 96

def loop(kind, w, i, n):
    ph = i / n; s1, c1 = sin(2 * pi * ph), cos(2 * pi * ph)
    if kind == 'idle':
        up = PX * np.round(.5 - .5 * c1 + 1e-6)                      # whole-pixel breathing: no shimmer
        half = PX * (1 if .25 < ph < .92 else 0)
        if w == 'blade': return mix(BL, breath=(up,), rh=add(BL['rh'], (0, 0, half)), lh=add(BL['lh'], (0, 0, half)))
        if w == 'heavy': return mix(HV, breath=(up,), rh=add(HV['rh'], (0, 0, half)))
        return mix(RF, breath=(up,), rh=add(RF['rh'], (0, 0, half)))
    if kind == 'move':                                               # phase 0 = left heel strike -> left arm back
        if w == 'blade':
            return mix(BL, ch=(-8 + 7 * c1, 6, 0), hd=(0, 4, 0), belt=(-5 * c1, 2, 0), rh=add(BL['rh'], (2 + 5.5 * c1, .8 * abs(c1), 1.8 * abs(c1))), wp=(2 - 3 * c1, -27 + 7 * c1, 52),
                       lh=(4 - 13.5 * c1, 21.5, 46 + 3.5 * abs(c1)), lw=(-10, 20 * c1, 0), tas=(3 + 5 * c1, 3 - 5 * c1, 2, 2, 5 - 4 * c1, 5 + 4 * c1))
        if w == 'rifle':
            return mix(RF, ch=(-31 + 2.5 * c1, 8, 1.2 * s1), hd=(-3, 6, 6), belt=(-12 - 4 * c1, 2, 0), rh=add(RF['rh'], (.8, .5 * s1, .9 * cos(4 * pi * ph))), wp=(0, .8 * s1, 0),
                       tas=(3 + 5 * c1, 3 - 5 * c1, 2, 2, 5 - 4 * c1, 5 + 4 * c1))
        return mix(HV, ch=(-28 + 4 * c1, 9, 0), hd=(-3, 5, 0), belt=(-10 - 4 * c1, 2, 0), rh=add(HV['rh'], (1 + 2.2 * c1, 0, 1.0 * abs(c1))), wp=(20 + 4 * c1, -23 + 3 * s1, 25),
                   tas=(3 + 5 * c1, 3 - 5 * c1, 2, 2, 5 - 4 * c1, 5 + 4 * c1))

def clip_pose(cid, i, n):
    """returns pose dict for clip id, frame i of n"""
    layer, *rest = cid.split('/')
    if layer == 'legs':
        if rest[0] == 'idle': return {}
        if rest[0] == 'stagger': return keyed(KEYS[cid], clip_t(cid, i, n))
        return gait_pose(rest[0], i / n)
    if layer == 'upper':
        w, act = rest; b = dict(blade=BL, rifle=RF, heavy=HV)[w]
        if act in ('idle', 'aim', 'move'): return loop('idle' if act == 'aim' else act, w, i, n)
        return keyed(KEYS[cid], clip_t(cid, i, n))
    if layer == 'full': return keyed(KEYS[cid], clip_t(cid, i, n))

def away_pose(p, a):
    """facings seen from behind draw the cape layer over the body: ease the backward snap (a = 0..1) so the helm stays above the collar"""
    p = dict(p)
    for k, e in (('ch', .30), ('hd', .72)):
        q = np.array(p.get(k, BASE[k]), float); q[1] *= (1 - e * a) if q[1] < 0 else 1; p[k] = q
    return p

def clip_t(cid, i, n):
    """normalised key time of (possibly fractional) frame i"""
    if cid == 'full/getup': return min(1., (i + 1) / n)              # frame 0 already moves on from knockdown's last frame, frame 11 = idle
    if cid in ('full/dead', 'full/knockdown', 'full/critical', 'legs/stagger'): return i / (n - 1)
    return (i + .5) / n


def shift(b, **d):
    """offset selected channels of a base pose"""
    o = dict(b)
    for k, v in d.items(): o[k] = add(b.get(k, BASE[k]), v)
    return o
KEYS = {
 'upper/blade/slash_a': [(0, BL),
    (.14, dict(ch=(-34, 0, -2), hd=(-6, 0, 0), belt=(-12, 0, 0), rh=(-3, -27, 62), wp=(-95, 38, 25), lh=(17, 19, 54), lw=(10, 10, 0))),
    (.27, dict(ch=(-52, -7, -5), hd=(-10, -3, 0), belt=(-18, 0, 0), chp=(-2, 0, 0), rh=(-8, -23, 83), wp=(-148, 48, 10), lh=(22, 12, 62), lw=(10, 10, 0))),
    (.32, dict(ch=(-50, -4, -5), rh=(-5, -25, 82), wp=(-135, 40, 5), chp=(-1, 0, 0))),
    (.375, dict(ch=(-14, 10, 0), hd=(0, 6, 0), belt=(-4, 2, 0), chp=(3, 0, 0), rh=(24, -15, 67), wp=(-38, 8, 0), lh=(12, 24, 58))),
    (.458, dict(ch=(26, 16, 3), hd=(5, 8, 0), belt=(10, 4, 0), chp=(4, 0, -1), rh=(26, 8, 57), wp=(48, -10, 0), lh=(-6, 26, 54), lw=(120, 0, 0))),
    (.54, dict(ch=(46, 15, 4), hd=(6, 8, 0), belt=(16, 4, 0), rh=(25, 16, 55), wp=(70, -6, 0), lh=(-12, 23, 54))),
    (.70, dict(ch=(48, 12, 4), hd=(6, 5, 0), belt=(16, 2, 0), chp=(3, 0, 0), rh=(24, 17, 53), wp=(77, -12, 5), lh=(-11, 22, 52))),
    (.85, dict(ch=(16, 6, 0), hd=(2, 3, 0), belt=(5, 0, 0), chp=(1, 0, 0), rh=(17, -4, 45), wp=(50, -34, 25), lh=(-2, 24, 47), lw=(20, 0, 0))), (1, {**BL, 'chp': (0, 0, 0)})],
 'upper/blade/slash_b': [(0, BL),
    (.13, dict(ch=(24, 3, 0), hd=(4, 0, 0), belt=(8, 0, 0), rh=(14, 5, 57), wp=(85, 14, 20), lh=(-4, 25, 52))),
    (.27, dict(ch=(52, -2, 4), hd=(12, -2, 0), belt=(18, 0, 0), chp=(-2, 0, 0), rh=(5, 19, 74), wp=(152, 32, 0), lh=(-13, 21, 56), lw=(130, 0, 0))),
    (.32, dict(ch=(50, 2, 4), chp=(-1, 0, 0), rh=(8, 19, 72), wp=(138, 26, 0))),
    (.375, dict(ch=(18, 10, 0), hd=(2, 5, 0), belt=(6, 2, 0), chp=(3, 0, 0), rh=(27, 6, 64), wp=(42, 6, 0), lh=(-6, 26, 54))),
    (.458, dict(ch=(-22, 13, -3), hd=(-4, 7, 0), belt=(-10, 3, 0), chp=(4, 0, -1), rh=(21, -19, 60), wp=(-46, 2, 0), lh=(10, 24, 56), lw=(40, 0, 0))),
    (.54, dict(ch=(-44, 9, -4), hd=(-6, 6, 0), belt=(-16, 2, 0), rh=(11, -29, 58), wp=(-82, 4, 0), lh=(18, 18, 58))),
    (.70, dict(ch=(-46, 7, -4), hd=(-6, 4, 0), belt=(-16, 1, 0), chp=(2, 0, 0), rh=(9, -29, 55), wp=(-90, -4, 5), lh=(18, 17, 57))),
    (.86, dict(ch=(-22, 4, 0), hd=(-2, 2, 0), belt=(-7, 0, 0), chp=(1, 0, 0), rh=(6, -26, 47), wp=(-42, -22, 35), lh=(9, 22, 48))), (1, {**BL, 'chp': (0, 0, 0)})],
 'upper/blade/interact': [(0, BL), (.35, dict(ch=(-14, 20, 0), hd=(4, 16, 0), belt=(-6, 4, 0), chp=(2, 0, 0), rh=(-4, -25, 44), wp=(-6, -24, 52), lh=(29, 6, 44), lw=(80, 0, 0))),
    (.62, dict(ch=(-16, 23, 0), hd=(4, 18, 0), belt=(-6, 5, 0), chp=(2, 0, 0), lh=(30, 4, 41), lw=(100, 0, 0))), (1, {**BL, 'chp': (0, 0, 0)})],
 'upper/rifle/fire': [(0, RF), (.10, shift(RF, ch=(-6, -13, 0), hd=(0, -7, 2), rh=(-7.5, 0, 2.5), wp=(0, 9, 0), chp=(-3, 0, 0))), (.30, shift(RF, ch=(-4, -8, 0), hd=(0, -4, 1), rh=(-4.5, 0, 1.8), wp=(0, 6, 0), chp=(-2, 0, 0))),
    (.55, shift(RF, ch=(-1, -2, 0), hd=(0, -1, 0), rh=(-1.4, 0, .4), wp=(0, 1.6, 0), chp=(-.6, 0, 0))), (.85, {**RF, 'chp': (0, 0, 0)}), (1, RF)],
 'upper/heavy/slash_a': [(0, HV),
    (.12, dict(ch=(-10, 0, 0), hd=(0, 0, 0), rh=(12, -13, 60), wp=(10, 35, 10), grip2=(13,))),
    (.26, dict(ch=(-6, -12, 0), hd=(0, -8, 0), belt=(-3, -3, 0), chp=(-3, 0, 0), rh=(9, -7, 99), wp=(4, 138, 0), grip2=(8.5,), scap=(3, 3))),
    (.33, dict(ch=(-5, -14, 0), hd=(0, -8, 0), rh=(8, -7, 100), wp=(3, 146, 0))),
    (.393, dict(ch=(0, 16, 0), hd=(0, 10, 0), belt=(0, 5, 0), chp=(4, 0, -1), rh=(27, -5, 69), wp=(0, 26, 0), grip2=(10,), scap=(0, 0))),
    (.464, dict(ch=(-8, 33, 0), hd=(0, 21, 0), belt=(0, 10, 0), chp=(4, 0, -3), rh=(24.5, -4.5, 45.5), wp=(4, -53, 0), grip2=(7.5,))),
    (.62, dict(ch=(-8, 32, 0), hd=(0, 18, 0), belt=(0, 9, 0), chp=(4, 0, -3), rh=(24.5, -4.5, 45.5), wp=(4, -51, 0))),
    (.82, dict(ch=(-22, 18, 0), hd=(0, 8, 0), belt=(-6, 3, 0), chp=(2, 0, 0), rh=(15, -9, 50), wp=(12, -26, 15), grip2=(11,))), (1, {**HV, 'chp': (0, 0, 0)})],
 'upper/heavy/slash_b': [(0, HV),
    (.12, dict(ch=(16, 4, 0), hd=(4, 2, 0), belt=(5, 0, 0), rh=(14, -4, 50), wp=(60, -8, 10), grip2=(14,))),
    (.26, dict(ch=(52, -2, 5), hd=(14, -2, 0), belt=(18, 0, 0), chp=(-2, 0, 0), rh=(5, 13, 58), wp=(140, 14, 0), grip2=(12,))),
    (.33, dict(ch=(54, 0, 5), rh=(4, 14, 58), wp=(146, 14, 0))),
    (.393, dict(ch=(16, 10, 0), hd=(2, 5, 0), belt=(5, 3, 0), chp=(3, 0, 0), rh=(25, 3, 53), wp=(38, -2, 0), grip2=(11,))),
    (.464, dict(ch=(-24, 14, -3), hd=(-4, 8, 0), belt=(-10, 4, 0), chp=(4, 0, -1), rh=(20, -3, 53), wp=(-34, -5, 0), grip2=(7.4,))),
    (.55, dict(ch=(-58, 12, -4), hd=(-10, 7, 0), belt=(-20, 3, 0), rh=(15, -11, 53), wp=(-68, -6, 0), grip2=(7.2,))),
    (.70, dict(ch=(-60, 10, -4), hd=(-10, 5, 0), rh=(13, -13, 52), wp=(-76, -10, 0))),
    (.86, dict(ch=(-40, 7, 0), hd=(-4, 4, 0), belt=(-13, 1, 0), chp=(1, 0, 0), rh=(12, -13, 51), wp=(-20, -20, 14), grip2=(9,))), (1, {**HV, 'chp': (0, 0, 0)})],
 'full/dodge': [(0, dict(BL, pel=(-1, 0, -8), fL=(6, 8, ANKLE_Z, 0, 0, 8), fR=(-8, -8, ANKLE_Z, 0, 0, -10), tas=(4, 4, 2, 2, 0, 0), ch=(-8, 16, 0))),
    (.07, dict(pel=(-3, 0, -15), pelr=(0, 14, 0), belt=(0, 14, 0), ch=(-10, 30, 0), hd=(0, 14, 0), rh=(-2, -25, 32), wp=(8, -8, 50), lh=(16, 21, 40), tas=(16, 16, 6, 6, 0, 0))),
    (.20, dict(pel=(3, 0, -19), pelr=(-8, 24, 0), belt=(-6, 24, 0), ch=(-16, 47, 0), hd=(0, 18, 0), rh=(-10, -25, 34), wp=(-150, 6, 60), lh=(28, 15, 34), lw=(0, -10, 0), fL=(22, 7, ANKLE_Z + 4, -12, -10, 6), fR=(-28, -8, 13, 52, 0, -6), tas=(34, 12, 10, 6, 0, 0))),
    (.34, dict(pel=(4, 0, -28), pelr=(-10, 30, 0), belt=(-8, 30, 0), ch=(-20, 60, 0), hd=(0, 22, 0), rh=(-13, -25, 29), wp=(-168, 10, 65), lh=(33, 14, 20), fL=(29, 7, ANKLE_Z, 0, 0, 6), fR=(-37, -8, 13.5, 62, 0, -6), tas=(44, 8, 10, 4, 0, 0))),
    (.56, dict(pel=(4, 0, -29), ch=(-20, 61, 0), hd=(0, 20, 0), rh=(-13, -26, 27), wp=(-172, 8, 65), lh=(32, 16, 18), fL=(28, 7, ANKLE_Z, 0, 0, 6), fR=(-38, -8, 13.5, 64, 0, -6))),
    (.72, dict(pel=(4, 0, -20), pelr=(-4, 20, 0), belt=(-4, 20, 0), ch=(-14, 40, 0), hd=(0, 14, 0), rh=(-6, -26, 32), wp=(-120, -14, 60), lh=(24, 20, 34), fL=(20, 7.5, ANKLE_Z, 0, 0, 7), fR=(-22, -8, 14, 50, 6, -8), tas=(28, 10, 6, 4, 0, 0))),
    (.88, dict(pel=(2, 0, -9), pelr=(0, 8, 0), belt=(-3, 8, 0), ch=(-10, 18, 0), hd=(0, 6, 0), rh=(3, -25, 38), wp=(-30, -26, 55), lh=(12, 23, 40), fL=(10, 8, ANKLE_Z, 0, 0, 9), fR=(-8, -8, ANKLE_Z, 0, 0, -12), tas=(10, 6, 3, 3, 0, 0))),
    (1, dict(BL, pel=(0, 0, -3), pelr=(0, 0, 0), fL=(4, 8, ANKLE_Z, 0, 0, 10), fR=(-4, -8, ANKLE_Z, 0, 0, -14), tas=(0,) * 6))],
}
# ---- cloth for the full-body clips ---------------------------------------
def cape_sim(cid, n, dur, wind):
    """verlet sheet pinned to the chest; returns list of (NV,NU,3) world grids and chest matrices per frame"""
    iu = np.linspace(0, NU - 1, 19).round().astype(int); iv = np.linspace(0, NV - 1, 17).round().astype(int)
    P0 = cape_grid('full', 0.0) - 0; P0 = P0 - folds()[:, :, None] * 0
    R0 = P0[np.ix_(iv, iu)]
    tt = lambda f: clip_pose_t(cid, max(0., clip_t(cid, f, n)))
    Q0 = np.linalg.inv(bones(BL)['chest'])
    BR_ = 12. if cid == 'full/dodge' else 14.2                       # v3.1 clips keep the cloth clear of the gilt tasset hems
    WI, WS = CAPE_BLEND.get(cid, (lambda f: 0, lambda f: 0)); spread0 = cid == 'full/getup'
    M = bones(tt(0)); X = R0 @ M['chest'][:3, :3].T + M['chest'][:3, 3]; out = []; SUB = 24
    if spread0: X = cape_spread(M)[np.ix_(iv, iu)]
    Xp = X.copy()
    a, b = X.shape[:2]; cons = []
    def link(d, k):
        di, dj = d; A = (slice(0, a - di), slice(max(0, -dj), b - max(0, dj))); B = (slice(di, a), slice(max(0, dj), b - max(0, -dj)))
        cons.append((A, B, np.linalg.norm(R0[A] - R0[B], axis=2), k))
    for d, k in (((1, 0), 1.), ((0, 1), .9), ((1, 1), .5), ((1, -1), .5), ((2, 0), .25), ((0, 2), .25)): link(d, k)
    dt = dur / n / SUB; w = np.ones((a, b)); w[:1] = 0; w[1] = .25
    cnt = np.zeros((a, b))
    for f in range(0 if spread0 else -14, n):
        for ss in range(SUB):
            M = bones(tt(max(0, f - 1 + (ss + 1) / SUB))); C = M['chest']; pin = R0[:2] @ C[:3, :3].T + C[:3, 3]
            vel = (X - Xp) * .985; vel = np.clip(vel, -3, 3); Xp = X.copy()
            wd = np.array(wind(max(0, f + ss / SUB) / n)); X = X + vel + np.array([0, 0, -545.]) * dt * dt + (wd * dt - vel) * .035
            X[0] = pin[0]; X[1] = pin[1]
            caps = [(ap(M['chest'], (0, 6, 60)), ap(M['chest'], (-.5, 6, 74)), 11.5), (ap(M['chest'], (0, -6, 60)), ap(M['chest'], (-.5, -6, 74)), 11.5), (ap(M['belt'], (0, 4, 44)), ap(M['belt'], (0, 4, 56)), BR_), (ap(M['belt'], (0, -4, 44)), ap(M['belt'], (0, -4, 56)), BR_),
                    (ap(M['head'], (0, 0, 84)), ap(M['head'], (0, 0, 93)), 11.)]
            for S in 'LR':
                caps += [(M['th' + S][:3, 3], M['sh' + S][:3, 3], 7.5), (M['sh' + S][:3, 3], M['ft' + S][:3, 3], 6.4), (M['ua' + S][:3, 3], M['fa' + S][:3, 3], 6.0)]
            for it in range(9):
                D = np.zeros_like(X); cnt[:] = 1e-6
                for A, B, L, k in cons:
                    d = X[B] - X[A]; l = np.linalg.norm(d, axis=2) + 1e-9; wa, wb = w[A], w[B]; q = (d * ((l - L) / l * k / (wa + wb + 1e-9))[..., None])
                    D[A] += q * wa[..., None]; D[B] -= q * wb[..., None]; cnt[A] += k; cnt[B] += k
                X = X + D / np.maximum(cnt, 1)[..., None] * 1.7
                if it % 3 == 2:
                    for p, q, r in caps:
                        ab = q - p; t = np.clip(((X - p) @ ab) / (ab @ ab), 0, 1); c = p + t[..., None] * ab; d = X - c; l = np.linalg.norm(d, axis=2) + 1e-9
                        h = (l < r) & (w > .5); X[h] = c[h] + d[h] / l[h][:, None] * r
                    g = X[..., 2] < 1.4; Xp[g, :2] = Xp[g, :2] * .3 + X[g, :2] * .7; X[..., 2] = np.maximum(X[..., 2], 1.4)
        if f >= 0:
            G = np.stack([RectBivariateSpline(V_[iv], U[iu], X[..., c], kx=3, ky=3)(V_, U) for c in range(3)], -1)
            nr = np.cross(np.gradient(G, axis=1), np.gradient(G, axis=0)); nr /= np.linalg.norm(nr, axis=2, keepdims=True) + 1e-9
            if np.sum(nr[8, NU // 2] * (M['chest'][:3, :3] @ [-1, 0, 0])) < 0: nr = -nr
            G = G + nr * (folds() * .62)[..., None]
            if WS(f) > 0: G = G + (cape_spread(M, f) - G) * WS(f)      # cloth pinned under a supine body
            if WI(f) > 0:                                             # hand over to / from the layered cape/idle sheet
                T = M['chest'] @ Q0; I = (cape_grid('idle', 0.) + [0, 0, LEGX]) @ T[:3, :3].T + T[:3, 3]; G = G + (I - G) * WI(f)
            G[..., 2] = np.maximum(G[..., 2], .7); out.append((G, M['chest'].copy()))
    return out
def cape_spread(M, f=99):
    """cape fanned out flat on the ground around a figure lying on his back"""
    C = M['chest']; top = cape_grid('full', 0.)[0] @ C[:3, :3].T + C[:3, 3]; ax = -C[:3, 2] * [1, 1, 0]; ax = nrm(ax); lt = np.array([-ax[1], ax[0], 0.])
    if lt @ C[:3, 1] < 0: lt = -lt
    u, v = U[None, :], V_[:, None]; o = C[:3, :3] @ np.array([-9., 0, 80.]) + C[:3, 3]
    al = 1 + 60 * v ** .95 * (1 - .42 * np.abs(u) ** 2.2) + 1.5 * np.sin(5 * u + 1); la = u * (17 + 27 * v ** .62) + 2.2 * v * np.sin(4 * u + 3 * v)
    r = np.exp(-max(0, f - 4) * .7) * 5 * np.sin(np.pi * np.clip(v * 1.2, 0, 1)) * np.abs(u) ** 1.5        # hem still settling after the landing
    G = o * [1, 1, 0] + al[..., None] * ax + la[..., None] * lt; G[..., 2] = 1.0 + 1.3 * (.5 + .5 * np.clip(folds() / 1.6, -1, 1)) * np.clip(v * 4, 0, 1) + r
    k = np.clip(v / .10, 0, 1); k = (k * k * (3 - 2 * k))[..., None]
    return top[None] * (1 - k) + G * k
_lin = lambda *p: (lambda f: float(np.interp(f, [q[0] for q in p], [q[1] for q in p])))
CAPE_BLEND = {  # cid: (weight of cape/idle sheet, weight of ground spread) by frame
    'full/knockdown': (_lin((0, .75), (1, .2), (2, 0)), _lin((3, 0), (4, .5), (5, .7), (6.4, 1))),
    'full/getup': (_lin((7.5, 0), (9, .45), (10, .85), (11, 1)), _lin((0, 1), (1, .85), (2, .45), (3, 0))),
    'full/critical': (_lin((0, .8), (1, .3), (2, 0), (10, 0), (12, .6), (13, .95)), lambda f: 0),
    'full/dead': (_lin((0, .8), (1, .4), (2.5, 0)), lambda f: 0)}
def clip_pose_t(cid, t): return keyed(KEYS[cid], t)
FULL_DUR = {'full/dodge': (.42, lambda t: (-330 * min(1., .12 + 5 * max(0, t - .04)) * max(0., 1 - max(0, t - .6) * 2.2), 0, 20)), 'full/dead': (1.6, lambda t: (0, 0, 0)),
            'full/knockdown': (.80, lambda t: (160 * max(0., 1 - abs(t - .18) * 5), 0, 40 * max(0., 1 - abs(t - .28) * 5))), 'full/getup': (1.15, lambda t: (0, 0, 0)),
            'full/critical': (.85, lambda t: (-230 * max(0., 1 - abs(t - .34) * 5) + 120 * max(0., 1 - abs(t - .62) * 7), 0, 10))}
from r17_hurt import HURT; KEYS.update(HURT)
