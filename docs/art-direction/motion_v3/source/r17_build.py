#!/usr/bin/env python3
"""R-17 motion v3.1 - one command rebuild (v3 + lower helm + hurt set).
    python r17_build.py --out OUT [--height 96] [--workers 2] [--only legs/walk,upper/blade] [--facings 32]
Needs bpy 4.5 LTS (pip install 'bpy>=4.5,<4.6' on Python 3.11, or blender -b --python r17_build.py -- ...), numpy, scipy, pillow, numba, OpenEXR.
r17_model.py = plates/weapons, r17_rig.py = joints, IK, gait, clip keys, cloth, r17_hurt.py = v3.1 hurt clip keys, r17_render.py = Blender passes, r17_post.py = pixel conversion."""
import argparse, os, sys, json, pickle, time, subprocess
from math import cos, sin, radians
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CLIPS = [  # id, frames, loop
    ('legs/idle', 1, True), ('legs/walk', 16, True), ('legs/run', 16, True), ('legs/stagger', 6, False), ('cape/idle', 8, True), ('cape/move', 8, True), ('cape/run', 8, True),
    ('upper/blade/idle', 6, True), ('upper/blade/move', 8, True), ('upper/blade/slash_a', 12, False), ('upper/blade/slash_b', 12, False), ('upper/blade/interact', 6, False), ('upper/blade/hit', 6, False), ('upper/blade/hit_back', 6, False), ('upper/blade/heal', 10, False),
    ('upper/rifle/aim', 6, True), ('upper/rifle/move', 8, True), ('upper/rifle/fire', 5, False), ('upper/rifle/hit', 6, False), ('upper/rifle/hit_back', 6, False), ('upper/rifle/heal', 10, False),
    ('upper/heavy/idle', 6, True), ('upper/heavy/move', 8, True), ('upper/heavy/slash_a', 14, False), ('upper/heavy/slash_b', 14, False), ('upper/heavy/hit', 6, False), ('upper/heavy/hit_back', 6, False), ('upper/heavy/heal', 10, False),
    ('full/dodge', 8, False), ('full/knockdown', 12, False), ('full/getup', 12, False), ('full/critical', 14, False), ('full/dead', 18, False)]
page_of = lambda cid: cid.split('/')[0] if not cid.startswith('upper') else 'upper_' + cid.split('/')[1]
TIP = dict(blade=(45, 0, 0), rifle=(38.8, 0, 3.8), heavy=(46, 0, 0))

def render(a, jobs):
    import numpy as np
    from r17_scene import cat, cape_layer, full_layer, full_verts, pose_verts, cape_verts, bones, clip_pose, away_pose, cape_grid, cowl, BL, UNIT96, post
    from r17_render import Stage, heading, SP, CP
    st = Stage(os.path.join(a.cache, f'w{os.getpid()}.exr')); K = UNIT96 * a.height / 96; FAC = [round(i * 32 / a.facings) for i in range(a.facings)]; cur = None
    def load(L): st.load(L['v'], L['f'], L['mat'], L['part'], L['bias'])
    def proj(p):
        o = []
        for i in FAC:
            h = heading(i); x = p[0] * cos(h) - p[1] * sin(h); y = p[0] * sin(h) + p[1] * cos(h); o.append((int(round(x * K)), int(round(-(y * SP + p[2] * CP) * K))))
        return o
    def anchors(M, w): return [h + t for h, t in zip(proj(M['weapon'][:3, :3] @ np.array((0, 0, 3.8 if w == 'rifle' else 0)) + M['weapon'][:3, 3]), proj(M['weapon'][:3, :3] @ np.array(TIP[w]) + M['weapon'][:3, 3]))]
    unit = lambda v: v / np.linalg.norm(v)
    def glow_at(p, i, K):
        h = heading(i); x = p[0] * cos(h) - p[1] * sin(h); y = p[0] * sin(h) + p[1] * cos(h); return x * K, -(y * SP + p[2] * CP) * K, 1500 + y * CP - p[2] * SP
    for cid, n in jobs:
        t0 = time.time(); fr = []; lay = cid.split('/')[0]; key = page_of(cid)
        if lay == 'cape':
            L = cape_layer(); hold = L['np']; H = [post_cells(st, load, L, cape_verts(L, pose_verts(L, bones(BL)), cape_grid(cid.split('/')[1], i / n), [q[0] for q in cowl(i / n)]), FAC, K, a.ss) for i in range(n)]
            Lc = dict(L); k = [j for j, p in enumerate(L['part']) if p > hold]
            for q in ('f', 'mat', 'part', 'bias'): Lc[q] = [L[q][j] for j in k]
            for i in range(n):
                V = cape_verts(L, pose_verts(L, bones(BL)), cape_grid(cid.split('/')[1], i / n), [q[0] for q in cowl(i / n)])
                V[:L['ncape0']] = V[L['ncape0']]                        # collapse unused torso verts onto the cape
                bare = post_cells(st, load if i == 0 else None, Lc, V, FAC, K, a.ss); out = []
                for j, f in enumerate(FAC):
                    # viewer-facing (1..15, drawn beneath): whole cape; pure side: hold-out shrunk 5px, first away steps 2px, so stance changes never open a gap; away: exact hold-out
                    s = f % 32; mode = 0 if 1 <= s <= 15 else (2 if s in (0, 16, 31, 17) else 1)
                    if mode == 0: out.append(post.cell(bare[j], K, a.ss))
                    elif mode == 1: out.append(post.cell(H[i][j], K, a.ss, hold_part=hold))
                    else: out.append(post.cell(post.shrunk_holdout(bare[j], H[i][j], hold, int((5 if s in (0, 16) else 2) * K * a.ss)), K, a.ss))
                fr.append((out, None))
        else:
            heal = cid.endswith('/heal'); key += '+vial' * heal
            if cur != key: L = cat('legs') if lay == 'legs' else full_layer() if lay == 'full' else cat('upper', cid.split('/')[1], *(['vial'] if heal else [])); load(L); cur = key
            for i in range(n):
                if lay == 'full': V, M = full_verts(L, cid, i, n)
                elif cid.endswith('/hit') or cid.endswith('/hit_back'):       # pose eased per view, see r17_rig.away_pose
                    lv = [0. if f % 32 <= 16 else 1. for f in FAC]; cs = [None] * len(FAC); an = [None] * len(FAC)
                    for a_ in sorted(set(lv)):
                        k = [j for j, q in enumerate(lv) if q == a_]; M = bones(away_pose(clip_pose(cid, i, n), a_), cid + str(i)); A = anchors(M, cid.split('/')[1])
                        for j, r in zip(k, st.shoot(pose_verts(L, M), [FAC[j] for j in k], K, a.ss)): cs[j] = post.cell(r, K, a.ss); an[j] = A[j]
                    fr.append((cs, an)); continue
                else: M = bones(clip_pose(cid, i, n), cid + str(i)); V = pose_verts(L, M)
                gl = [None] * len(FAC)
                if heal:
                    vs, vr = clip_pose(cid, i, n)['vial']
                    if vr > 1: gl = [glow_at(M['vial'][:3, 3] + M['weapon'][:3, 0] * 0 + unit(M['vial'][:3, 0]) * 8, i_, K) + (vr,) for i_ in FAC]
                fr.append(([post.cell(r, K, a.ss, glow=q) for r, q in zip(st.shoot(V, FAC, K, a.ss), gl)], None if lay == 'legs' else anchors(M, 'blade' if lay == 'full' else cid.split('/')[1])))
        if lay == 'cape': cur = None
        pickle.dump(fr, open(os.path.join(a.cache, cid.replace('/', '__') + f'_{a.height}.pkl'), 'wb')); print(f'[{cid}] {n}f {time.time() - t0:.0f}s', *[w for w in __import__('r17_rig').WARN], flush=True); __import__('r17_rig').WARN.clear()

def post_cells(st, load, L, V, FAC, K, ss):
    if load: load(L)
    return st.shoot(V, FAC, K, ss)

def pack(a):
    import numpy as np
    from PIL import Image
    import r17_post as post
    from r17_rig import GAIT, gait_pose, clip_pose, UNIT96
    K = UNIT96 * a.height / 96; by = {}; clips = {}; pages = {}; info = {}
    for cid, n, loop in CLIPS:
        f = os.path.join(a.cache, cid.replace('/', '__') + f'_{a.height}.pkl')
        if os.path.exists(f): by.setdefault(page_of(cid), []).append((cid, n, loop, pickle.load(open(f, 'rb'))))
    S = 4096; P = 2; LIM = 3.9e6
    A = {c[0]: c[3] for v in by.values() for c in v}
    if all(k in A for k in ('full/getup', 'legs/idle', 'cape/idle', 'upper/blade/idle')):          # getup frame 11 IS the layered idle stance, pixel for pixel
        cs = []
        for j in range(a.facings):
            C_, L_, U_ = (A[k][0][0][j] for k in ('cape/idle', 'legs/idle', 'upper/blade/idle')); o = (C_, L_, U_) if round(j * 32 / a.facings) <= 16 else (L_, U_, C_)
            x0 = min(c[1] for c in o); y0 = min(c[2] for c in o); im = np.zeros((max(c[2] + c[0].shape[0] for c in o) - y0, max(c[1] + c[0].shape[1] for c in o) - x0), 'u1')
            for q, x, y in o: v = im[y - y0:y - y0 + q.shape[0], x - x0:x - x0 + q.shape[1]]; v[q > 0] = q[q > 0]
            cs.append((im, x0, y0))
        A['full/getup'][11] = (cs, A['upper/blade/idle'][0][1])
    for pg, cl in by.items():
        uniq = {}; cells = []
        for cid, n, loop, fr in cl:
            for i, (cs, an) in enumerate(fr):
                for d, (im, x, y) in enumerate(cs):
                    k = (im.shape, im.tobytes()); uniq.setdefault(k, im); cells.append((cid, i, d, k, x, y, an[d] if an else ()))
        # one clip never straddles two pages: split only if the whole layer does not fit
        def shelf(keys, W):
            pos = {}; x = y = P; h = 0
            for k in sorted(keys, key=lambda k: (-k[0][0], -k[0][1], k[1])):
                ch, cw = k[0]
                if x + cw + P > W: x = P; y += h + P; h = 0
                pos[k] = (x, y); x += cw + P; h = max(h, ch)
            return pos, y + h + P
        asp = lambda W, H: W * H * (1 + .03 * max(W, H) / min(W, H))
        # one clip never straddles two pages: greedy split so that every page stays below 4096 px and LIM bytes
        px = {c[0]: sum(im.size for im in {(c_[0].shape, c_[0].tobytes()): c_[0] for cs, _ in c[3] for c_ in cs}.values()) for c in cl}; n_ = max(1, int(np.ceil(sum(px.values()) * .60 / LIM)))
        groups = [[]]; quota = sum(px.values()) / n_
        for c in cl:
            if groups[-1] and sum(px[q] for q in groups[-1]) + px[c[0]] / 2 > quota and len(groups) < n_: groups.append([])
            groups[-1].append(c[0])
        for gi, g in enumerate(groups):
            name = pg + (f'_{gi + 1}' if gi else ''); keys = {c[3] for c in cells if c[0] in g}
            _, W = min((asp(W, shelf(keys, W)[1]), W) for W in range(512, S + 1, 128) if shelf(keys, W)[1] <= S)
            pos, H = shelf(keys, W); sheet = np.zeros((H, W), 'u1')
            for k, (x, y) in pos.items(): sheet[y:y + k[0][0], x:x + k[0][1]] = uniq[k]
            fn = f'r17_{name}.png'; Image.fromarray(post.PALA[sheet]).save(os.path.join(a.out, fn), optimize=True); assert os.path.getsize(os.path.join(a.out, fn)) < 4e6, fn; pages[name] = fn; info[name] = (W, H, len(keys))
            for cid, n, loop, fr in cl:
                if cid not in g: continue
                C = {'page': name, 'frames': n, 'loop': loop}
                if cid in ('legs/walk', 'legs/run'):
                    kd = cid[5:]; C['stride'] = round(GAIT[kd]['stride'] * K, 2); C['bob'] = [int(round(-gait_pose(kd, i / n)['bz'] * cos(radians(35)) * K)) for i in range(n)]
                elif cid == 'legs/idle': C['stride'] = 0; C['bob'] = [0]
                elif cid == 'legs/stagger': C['stride'] = 0; C['bob'] = [int(round(-clip_pose(cid, i, n)['pel'][2] * cos(radians(35)) * K)) for i in range(n)]
                C['cells'] = [[None] * n for _ in range(a.facings)]; clips[cid] = C
            for cid, i, d, k, x, y, an in cells:
                if cid in g: clips[cid]['cells'][d][i] = [*pos[k], k[0][1], k[0][0], int(x), int(y), *an]
    js = json.dumps({'version': 3, 'height': a.height, 'facings': a.facings, 'pages': pages, 'clips': clips}, separators=(',', ':'))
    open(os.path.join(a.out, 'r17_motion_v3.json'), 'w').write(js)
    for k, v in info.items(): print(f'{pages[k]}: {v[0]}x{v[1]}, {v[2]} unique cells')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default='r17_out'); ap.add_argument('--height', type=int, default=96); ap.add_argument('--facings', type=int, default=32); ap.add_argument('--ss', type=int, default=4)
    ap.add_argument('--workers', type=int, default=3); ap.add_argument('--only', default=''); ap.add_argument('--jobs', default=''); ap.add_argument('--cache', default=''); ap.add_argument('--pack-only', action='store_true')
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; a = ap.parse_args(argv)
    a.cache = a.cache or os.path.join(a.out, '.cache'); os.makedirs(a.cache, exist_ok=True)
    if a.jobs: render(a, [(c, dict((q[0], q[1]) for q in CLIPS)[c]) for c in a.jobs.split(',')]); sys.exit()
    if not a.pack_only:
        J = [c for c in CLIPS if not a.only or any(c[0].startswith(o) for o in a.only.split(','))]; J.sort(key=lambda c: -c[1] * (3 if c[0][:4] in ('full', 'cape') else 1)); W = [[] for _ in range(a.workers)]; load_ = [0] * a.workers
        for c in J: k = load_.index(min(load_)); W[k].append(c[0]); load_[k] += c[1] * (3 if c[0][:4] in ('full', 'cape') else 1)
        env = dict(os.environ, R17_THREADS=str(max(1, os.cpu_count() // a.workers + 1)))
        ps = [subprocess.Popen([sys.executable, os.path.abspath(__file__), '--out', a.out, '--cache', a.cache, '--height', str(a.height), '--facings', str(a.facings), '--ss', str(a.ss), '--jobs', ','.join(w)], env=env) for w in W if w]
        assert all(p.wait() == 0 for p in ps), 'a render worker failed'
    pack(a)
