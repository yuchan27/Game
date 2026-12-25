"""shared two-legged rig: skeleton, solver, gait, hanging cloth chains"""
from enemies_lib import *
SIDES = (('l', 1), ('r', -1))

def skeleton(c, J):
    """J: joint dict. l/r joints given for the left side (y>0); 'r_' + name overrides the right side"""
    B = c.bone; g = lambda n, s: np.array(J.get('r_' + n, mirror(J[n])) if s < 0 else J[n], float)
    B('root', None, J['root'], np.array(J['root'], float) + V(0, 0, 4)); B('pelvis', 'root', J['root'], np.array(J['root'], float) - V(0, 0, 4))
    B('spine', 'root', J['root'], J['chest']); B('chest', 'spine', J['chest'], J['neck']); B('neck', 'chest', J['neck'], J['head']); B('head', 'neck', J['head'], np.array(J['head'], float) + V(4, 0, 6))
    if 'jaw' in J: B('jaw', 'head', J['jaw'], np.array(J['jaw'], float) + V(5, 0, -1))
    for n, s in SIDES:
        h = [g(k, s) for k in ('hip', 'knee', 'ankle', 'ball', 'toe')]; a = [g(k, s) for k in ('shoulder', 'elbow', 'wrist', 'hand')]
        c.chain(n + 'l', 'pelvis', h); c.chain(n + 'a', 'chest', a)
    for nm, (parent, pts) in J.get('chains', {}).items(): c.chain(nm, parent, pts)

def solve(c, q, base=None):
    q = Fr({**(base or {}), **{k: v + (base or {}).get(k, 0) for k, v in q.items()}})
    p = Pose(c); p.glow = q.glow; lp = q.limp
    p.fk('root', q.roll, q.bp, q.yaw, (q.bx, q.by, q.bz)); p.fk('pelvis', q.pr, q.pp, q.py); p.fk('spine', q.sr, q.sp, q.sy); p.fk('chest', q.cr, q.cp, q.cy)
    p.fk('neck', q.nr, q.np, q.ny); p.fk('head', q.hr, q.hp, q.hy)
    if 'jaw' in c.bones: p.fk('jaw', 0, q.jaw)
    for n, s in SIDES:
        a = n + 'a'      # arms: p swings forward (+), o lifts outwards (+), t turns inwards (+); mirrored for the right side
        p.fk(a + '1', q[a + 'o'] * s if a + 'o' in q else 0, -q.get(a + 'p', 0), -q.get(a + 't', 0) * s); p.fk(a + '2', q.get(a + 'eo', 0) * s, -q.get(a + 'e', 0), -q.get(a + 'et', 0) * s); p.fk(a + '3', q.get(a + 'wo', 0) * s, -q.get(a + 'w', 0), -q.get(a + 'wt', 0) * s)
        settle(p, a, *getattr(c, 'tips', {}).get(n, (c.bones[a + '3']['tail'], 3.5)), lp)
        L = n + 'l'; B = c.bones; ball, an = B[L + '4']['head'], B[L + '3']['head']; k = n + 'f'; d = V(q.get(k + 'x', 0), q.get(k + 'y', 0) * s, q.get(k + 'z', 0)); mp = q.get(k + 'm', 0)
        R = rot(0, mp, -q.get(k + 't', 0) * s); par = p.par(L + '1'); tgt = ball + d
        if lp > 0:
            tb = (par @ np.append(ball + d, 1))[:3]; tb[2] = max(tb[2], q.get('floor', 2.0)); tgt = tgt * (1 - lp) + tb * lp; U, _, W = np.linalg.svd(R * (1 - lp) + par[:3, :3] @ R * lp); R = U @ W
        rs = B[L + '2']['head'] - (B[L + '1']['head'] + an) / 2; pole = par[:3, :3] @ (unit(rs * V(1, .6, 0) + V(.01, 0, 0)) if np.linalg.norm(rs[:2]) > .5 else V(1, .15 * s, 0))
        p.ik(L + '1', L + '2', tgt + R @ (an - ball), pole); p.fk(L + '3', abs_rot=R); p.fk(L + '4', abs_rot=R if lp > .5 else rot(0, min(0, mp), -q.get(k + 't', 0) * s))
    for b in c.order:                 # cloth / hose / tail chains: <chain>p pitch, <chain>r roll, <chain>y yaw, shared by every link
        if b not in p.D:
            m = b.rstrip('0123456789'); p.fk(b, q.get(m + 'r', 0), q.get(m + 'p', 0), q.get(m + 'y', 0))
    return p

def settle(p, a, tip, r, limp):
    """swing the whole arm at the shoulder so its tip never sinks below the ground and, when limp, comes to rest on it"""
    S, T = p.head(a + '1'), p.pt(a + '3', tip); v = T - S; z = r if T[2] < r else T[2] + (r - T[2]) * max(0, limp * 1.25 - .25)
    if abs(z - T[2]) < .05: return
    L = np.linalg.norm(v); dz = np.clip(z - S[2], -L * .98, L * .98); h = v[:2] if np.linalg.norm(v[:2]) > .5 else V(1, 0); h = unit(h) * math.sqrt(L * L - dz * dz)
    R = align(v, V(h[0], h[1], dz)); M = m4(R, S - R @ S)
    for i in '123': p.D[a + i] = M @ p.D[a + i]

def walk_feet(t, g, stride, duty, lift, heel=30, toe=14, ph=0.0):
    out = {}
    for n, o in (('l', 0.0), ('r', .5)):
        q = (t + o + ph) % 1; x, z, sw = gait(q, duty, stride * g, lift)
        m = max(0, q / duty - .55) / .45 * heel if sw < 0 else heel * (1 - sw) ** 1.5 + heel * .7 * math.sin(math.pi * min(1, sw * 1.4)) * (sw < .72) - toe * sw ** 3
        out.update({n + 'fx': x, n + 'fz': z, n + 'fm': m})
    return out
def planted(duty, ph=0.0): return lambda k, t: (t + (0 if k == 'l' else .5) + ph) % 1 < duty
def feet(c): return {n: (n + 'l4', c.bones[n + 'l4']['head']) for n, _ in SIDES}
def tracks(c, base, T): return lambda name: (lambda i, n, g: solve(c, T[name].at(i), base))
