"""Held layer: weaponless body clips + one weapon-only clip set per weapon.
Body and weapon are rendered separately with the same camera and pixel grid; each weapon cell is resolved against the body's 4x4 supersampled depth, so
drawing the weapon cell on top of the body (and cape, legs) gives the picture a joint render would give.
    python arms_held.py CACHE style/clip,style/clip,...       (called by arms_build.py)"""
import os, sys, time, pickle, numpy as np, numba as nb
from math import sin, cos, radians
from r17_scene import *
from r17_render import Stage, heading, SP, CP
from r17_build import CLIPS
from arms_weapons import WEAPONS, weapon_geo, layer
SS = 4; K = UNIT96; FAC = list(range(32)); HB = 31
NFR = {c: n for c, n, _ in CLIPS}
def proj(p, i):
    h = heading(i); x = p[0] * cos(h) - p[1] * sin(h); y = p[0] * sin(h) + p[1] * cos(h); return int(round(x * K)), int(round(-(y * SP + p[2] * CP) * K))
unit = lambda v: v / np.linalg.norm(v)
def glow_at(p, i):
    h = heading(i); x = p[0] * cos(h) - p[1] * sin(h); y = p[0] * sin(h) + p[1] * cos(h); return x * K, -(y * SP + p[2] * CP) * K, 1500 + y * CP - p[2] * SP

@nb.njit(cache=True)
def resolve(mat, part, bias, n, z, bz, y0, ss, k, A_, WGT, L, Hv, ground):
    """weapon buffers + body depth bz -> per pixel weapon material, part, tone, depth; material 31 = body in front of / beside the weapon"""
    H, W = mat.shape[0] // ss, mat.shape[1] // ss; N = ss * ss
    om = np.zeros((H, W), nb.uint8); op = np.zeros((H, W), nb.uint8); ot = np.zeros((H, W), nb.float32); oz = np.full((H, W), 1e5, nb.float32); bo = np.zeros((H, W), nb.uint8); obz = np.full((H, W), 1e5, nb.float32)
    vis = np.zeros((ss * H, ss * W), nb.boolean); vote = np.zeros(32, nb.float32); pv = np.zeros(256, nb.float32)
    for y in range(H):
        for x in range(W):
            vote[:] = 0; wc = 0; bc = 0; zb = 0.; tot = 0.
            for j in range(ss):
                for i in range(ss):
                    Y, X = y * ss + j, x * ss + i; b = bz[Y, X]
                    if b < 9e4: bc += 1; zb += b
                    q = mat[Y, X]
                    if q and z[Y, X] < b:
                        if ground:
                            up = -(y0 + (Y + .5) / ss) / k
                            if up * .819152 + (1500. - z[Y, X]) * .573576 < -.4: continue
                        vis[Y, X] = True; vote[q] += WGT[q]; wc += 1; tot += WGT[q]
            body = bc >= .5 * N
            if body: bo[y, x] = 1; obz[y, x] = zb / bc
            if wc == 0: ok = False
            elif body: ok = tot > (N - wc) * 1.0
            else: ok = wc >= .5 * N or (tot >= .56 * N) or (wc + bc >= .5 * N and wc >= .25 * N)
            if not ok:
                if body: om[y, x] = 31; oz[y, x] = obz[y, x]
                continue
            m = np.argmax(vote); pv[:] = 0
            for j in range(ss):
                for i in range(ss):
                    Y, X = y * ss + j, x * ss + i
                    if vis[Y, X] and mat[Y, X] == m: pv[part[Y, X]] += 1
            p = np.argmax(pv); t = 0.; zz = 0.; c = 0; a = A_[m]
            for j in range(ss):
                for i in range(ss):
                    Y, X = y * ss + j, x * ss + i
                    if vis[Y, X] and mat[Y, X] == m and part[Y, X] == p:
                        nx, ny, nz = n[Y, X]
                        d = max(0., nx * L[0] + ny * L[1] + nz * L[2]); s = max(0., nx * Hv[0] + ny * Hv[1] + nz * Hv[2]) ** a[3]
                        t += a[0] + a[1] * d + a[2] * s + a[4] * (ny * .8 - nx * .3) + a[5] * np.exp(-((nx + .34) / .24) ** 2) * (1 - .8 * max(0., ny)) + bias[Y, X]; zz += z[Y, X]; c += 1
            om[y, x] = m; op[y, x] = p; ot[y, x] = t / c; oz[y, x] = zz / c
    return om, op, ot, oz, bo, obz

@nb.njit(cache=True)
def finish(om, op, ot, oz, bo, obz, RTAB, RN, RO, k):
    """r17_post.finish for a weapon: body pixels stay empty, except for the weapon's outline where the body lies clearly behind it"""
    H, W = om.shape; out = np.zeros((H + 2, W + 2), nb.uint8)
    for y in range(H):
        for x in range(W):
            m = om[y, x]
            if not m or m == 31: continue
            t = ot[y, x]; z = oz[y, x]; dark = 0
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                Y, X = y + dy, x + dx
                if 0 <= Y < H and 0 <= X < W and om[Y, X] and (op[Y, X] != op[y, x] or om[Y, X] == 31):
                    g = z - oz[Y, X]
                    if g > 5.0: dark = max(dark, 3 if om[Y, X] == 31 else 2)
                    elif g > 1.3: dark = max(dark, 1)
            sh = 0
            for s in range(1, int(5 * k) + 1):
                Y, X = y - s, x - s
                if Y < 0 or X < 0: break
                if om[Y, X] and op[Y, X] != op[y, x]:
                    g = z - oz[Y, X] - s * .9 / k
                    if 1.2 < g < 22: sh = 1; break
            if sh: t -= .12
            i = int(np.floor(t * RN[m])); i = max(0, min(RN[m] - 1, i))
            out[y + 1, x + 1] = RO[m] if dark == 3 else RTAB[m, max(0, i - dark)]
    o2 = out.copy()
    for y in range(H + 2):
        for x in range(W + 2):
            if out[y, x]: continue
            isb = y >= 1 and x >= 1 and y <= H and x <= W and bo[y - 1, x - 1] == 1; best = 1e9; v = 0
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                Y, X = y + dy, x + dx
                if 0 <= Y < H + 2 and 0 <= X < W + 2 and out[Y, X] and oz[Y - 1, X - 1] < best:
                    if isb and obz[y - 1, x - 1] - oz[Y - 1, X - 1] < 3.5: continue      # touching: fist on grip, no line
                    best = oz[Y - 1, X - 1]; v = RO[om[Y - 1, X - 1]]
            if v: o2[y, x] = v
    return o2

def wcell(w, body, extra, ground):
    """w: weapon buffers (Stage.shoot), body: (x0, y0, depth at SS) or None, extra: (x0, y0, depth at 1x) or None"""
    H, W = w['mat'].shape; bz = np.full((H, W), 1e5, 'f4')
    def lay(x0, y0, z):
        dy, dx = (y0 - w['y0']) * SS, (x0 - w['x0']) * SS; h, q = z.shape; a, b, c, d = max(0, dy), max(0, dx), min(H, dy + h), min(W, dx + q)
        if c > a and d > b: bz[a:c, b:d] = np.minimum(bz[a:c, b:d], z[a - dy:c - dy, b - dx:d - dx])
    lay(*body)
    if extra is not None: lay(extra[0], extra[1], np.repeat(np.repeat(extra[2], SS, 0), SS, 1))
    a = resolve(w['mat'], w['part'], w['bias'], w['n'].astype('f4'), w['z'], bz, w['y0'], SS, K, post.A_, post.WGT, post.LGT.astype('f4'), post.HV_.astype('f4'), ground)
    im = finish(*a, post.RTAB, post.RN, post.RO, K); ys, xs = np.nonzero(im)
    if len(ys) == 0: return np.zeros((0, 0), 'u1'), 0, 0
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return im[y0:y1, x0:x1], int(w['x0'] - 1 + x0), int(w['y0'] - 1 + y0)

# ---- cape and legs as hold-outs for the upper clips ---------------------------------
def scenery(cache):
    """per facing 1x depth maps (origin -110,-130; 220x190) of the shipped cape and legs cells, in the upper body's frame"""
    f = os.path.join(cache, 'scenery.pkl')
    if os.path.exists(f): return pickle.load(open(f, 'rb'))
    import json; from PIL import Image; from r17_rig import gait_pose
    D = os.environ['R17_V31']; J = json.load(open(D + '/r17_motion_v3.json')); P = {k: np.array(Image.open(f'{D}/{J["pages"][k]}'))[..., 3] > 0 for k in ('cape', 'legs')}
    OX, OY, W, H = 110, 130, 220, 190; st = Stage(os.path.join(cache, f's{os.getpid()}.exr')); out = {}
    def grab(cid, i, shots, bob=0):
        R = []
        for d, r in enumerate(shots):
            m = np.zeros((H, W), bool); x, y, w, h, ox, oy = J['clips'][cid]['cells'][d][i][:6]; m[OY + oy - bob:OY + oy - bob + h, OX + ox:OX + ox + w] = P[cid.split('/')[0]][y:y + h, x:x + w]
            z = np.where(r['mat'] > 0, r['z'], np.nan); hh, ww = z.shape[0] // SS, z.shape[1] // SS
            with np.errstate(all='ignore'):
                import warnings; warnings.simplefilter('ignore'); z = np.nanmean(z.reshape(hh, SS, ww, SS), axis=(1, 3))
            Z = np.full((H, W), np.nan, 'f4'); a, b = OY + r['y0'] - bob, OX + r['x0']; a0, b0 = max(0, a), max(0, b); a1, b1 = min(H, a + hh), min(W, b + ww); Z[a0:a1, b0:b1] = z[a0 - a:a1 - a, b0 - b:b1 - b]; Z[~m] = np.nan; R.append(Z)
        return np.stack(R)
    L = cape_layer(); hold = L['np']; Lc = dict(L); kk = [j for j, p in enumerate(L['part']) if p > hold]
    for q in ('f', 'mat', 'part', 'bias'): Lc[q] = [L[q][j] for j in kk]
    st.load(Lc['v'], Lc['f'], Lc['mat'], Lc['part'], Lc['bias']); cp = {}
    for c in ('idle', 'move', 'run'):
        for i in range(8):
            V = cape_verts(L, pose_verts(L, bones(BL)), cape_grid(c, i / 8), [q[0] for q in cowl(i / 8)]); V[:L['ncape0']] = V[L['ncape0']]; cp.setdefault(c, []).append(grab('cape/' + c, i, st.shoot(V, FAC, K, SS)))
    L = cat('legs'); st.load(L['v'], L['f'], L['mat'], L['part'], L['bias']); lg = {}
    for c, n in (('idle', 1), ('walk', 16), ('run', 16)):
        for i in range(n): lg.setdefault(c, []).append(grab('legs/' + c, i, st.shoot(pose_verts(L, bones(clip_pose('legs/' + c, i, n))), FAC, K, SS), J['clips']['legs/' + c]['bob'][i]))
    def every(S, frac):                                                 # held only where (nearly) every phase covers the pixel; farthest depth wins
        S = np.stack(S); c = np.isfinite(S).mean(0); import warnings; warnings.simplefilter('ignore'); z = np.nanmax(S, 0) if frac >= 1 else np.nanmedian(S, 0); return np.where(c >= frac, z, 1e5)
    near = lambda a, b: np.minimum(a, b)
    lidle = np.where(np.isfinite(lg['idle'][0]) & (every(lg['walk'], .35) < 9e4), lg['idle'][0], 1e5)
    pure = np.where(np.isfinite(lg['idle'][0]), lg['idle'][0], 1e5)
    out = dict(still=near(every(cp['idle'], 1), pure), act=near(every(cp['idle'] + cp['move'], 1), lidle), move=near(every(cp['move'] + cp['run'], 1), every(lg['walk'] + lg['run'], .6)), snap=near(np.nan_to_num(cp['idle'][0], nan=1e5), pure))
    out = {k: (-OX, -OY, v.astype('f4')) for k, v in out.items()}; pickle.dump(out, open(f, 'wb')); return out
def scen_of(act): return 'still' if act in ('idle', 'aim', 'heal', 'interact') else 'move' if act == 'move' else 'act'

# ---- how each weapon sits in the fist -------------------------------------------------
_lin = lambda t, *p: float(np.interp(t, [q[0] for q in p], [q[1] for q in p]))
def grip(wid, cid, i, n, pose):
    """extra (roll about the grip axis in degrees, slide along it) on top of the hand pose"""
    st = WEAPONS[wid][1]; t = clip_t(cid, i, n); roll = slide = 0.; act = cid.split('/')[-1]
    if wid == 'spark_cutter': roll = _lin(t, (0, 180), (.22, 0), (.74, 0), (.97, 180)) if cid == 'upper/blade/slash_a' else 180.       # leading edge
    if cid == 'upper/heavy/slash_a': roll = _lin(t, (.05, 0), (.26, 90), (.66, 90), (.9, 0))                                          # chop with the bit, strike with the cogs
    if cid[:4] == 'full':
        if st == 'rifle' and float(np.max(pose.get('drop', (0,)))) < 1: roll = -.7 * float(np.asarray(pose.get('wp', (0, 0, 0)))[2])                    # carried upright at the side
        if cid == 'full/getup': slide = -max(0., float(WEAPONS[wid][3][0]) - 45.) * _lin(i, (3, 0), (5, 1), (8, 1), (10, 0))         # leaning on it: long weapons are gripped lower
    return roll, slide
def weapon_matrix(wid, M, g, V, cid, pose):
    T = M4(rot('x', radians(g[0])), (g[1], 0, 0)); W = M['weapon'] @ T
    if cid[:4] == 'full' and not (cid == 'full/getup' and 4 <= pose['_i'] <= 10):
        lo = (V @ W[:3, :3].T + W[:3, 3])[:, 2].min(); drop = float(np.max(pose.get('drop', (0,)))) >= 1; W = W.copy(); W[2, 3] += min(max(0., .4 - lo), 99. if drop else 2.5)          # rests on the ground, never in it
    return W

def run(cache, jobs, only=None):
    SC = scenery(cache); st = Stage(os.path.join(cache, f'h{os.getpid()}.exr')); GEO = {w: layer(weapon_geo(w, .3)) for w in WEAPONS if not only or w in only}
    for cid in jobs:
        t0 = time.time(); lay, *rest = cid.split('/'); n = NFR[cid]; full = lay == 'full'; sty = None if full else rest[0]; act = rest[-1]; heal = act == 'heal'; hurt = act in ('hit', 'hit_back')
        L = full_layer_bare() if full else cat('upper', *(['vial'] if heal else [])); st.load(L['v'], L['f'], L['mat'], L['part'], L['bias']); fr = []; Z = []; MM = []
        for i in range(n):
            cs, zs, ms = [None] * 32, [None] * 32, [None] * 32; pose = clip_pose(cid, i, n)
            def take(ks, V, M, p, gl=None):
                p = dict(p); p['_i'] = i
                for q, (d, r) in enumerate(zip(ks, st.shoot(V, ks, K, SS))): zs[d] = (r['x0'], r['y0'], np.where(r['mat'] > 0, r['z'], 1e5).astype('f4')); cs[d] = post.cell(r, K, SS, glow=gl[d] if gl else None); ms[d] = (M, p)
            if full and cid == 'full/getup' and i == n - 1:                                  # last frame IS the layered idle stance
                L2 = cat('upper'); st.load(L2['v'], L2['f'], L2['mat'], L2['part'], L2['bias']); M = bones(clip_pose('upper/blade/idle', 0, 6)); take(FAC, pose_verts(L2, M), M, clip_pose('upper/blade/idle', 0, 6))
            elif full: V, M = full_verts(L, cid, i, n); take(FAC, V, M, pose)
            elif hurt:
                for a_, ks in ((0., [d for d in FAC if d <= 16]), (1., [d for d in FAC if d > 16])): p = away_pose(pose, a_); M = bones(p, cid + str(i)); take(ks, pose_verts(L, M), M, p)
            else:
                M = bones(pose, cid + str(i)); gl = None
                if heal and pose['vial'][1] > 1: gl = [glow_at(M['vial'][:3, 3] + unit(M['vial'][:3, 0]) * 8, d) + (pose['vial'][1],) for d in FAC]
                take(FAC, pose_verts(L, M), M, pose, gl)
            fr.append(cs); Z.append(zs); MM.append(ms)
        if not only: pickle.dump(fr, open(os.path.join(cache, 'body__' + cid.replace('/', '__') + '.pkl'), 'wb'))
        for wid, G_ in GEO.items():
            if not full and WEAPONS[wid][1] != sty: continue
            st.load(G_['v'], G_['f'], G_['mat'], G_['part'], G_['bias']); wf = []; _, _, _, tip, bore = WEAPONS[wid]; clipn = 'full_' + act if full else act
            for i in range(n):
                cs, an = [None] * 32, [None] * 32; grp = {}
                for d in FAC: grp.setdefault(id(MM[i][d][0]), []).append(d)
                snap = full and cid == 'full/getup' and i == n - 1
                for ks in grp.values():
                    M, p = MM[i][ks[0]]; W = weapon_matrix(wid, M, grip(wid, 'upper/blade/idle' if snap else cid, 0 if snap else i, n, p), G_['v'], 'x' if snap else cid, p); A = W[:3, :3] @ np.array([0, 0, bore]) + W[:3, 3]; B = W[:3, :3] @ np.array(tip) + W[:3, 3]
                    for d, r in zip(ks, st.shoot(G_['v'] @ W[:3, :3].T + W[:3, 3], ks, K, SS)):
                        e = None
                        if not full or snap: q = SC['snap' if snap else scen_of(act)]; e = (q[0], q[1], q[2][d])
                        cs[d] = wcell(r, Z[i][d], e, full and not snap); an[d] = proj(A, d) + proj(B, d)
                wf.append((cs, an))
            pickle.dump(wf, open(os.path.join(cache, f'weapon__{wid}__{clipn}.pkl'), 'wb'))
        w_ = __import__('r17_rig').WARN; print(f'[{cid}] {n}f {time.time() - t0:.0f}s', *w_[:4], flush=True); w_.clear()
def full_layer_bare(): return with_cape(cat('legs', 'upper'))
if __name__ == '__main__': run(sys.argv[1], sys.argv[2].split(','), sys.argv[3].split(',') if len(sys.argv) > 3 else None)
