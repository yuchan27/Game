#!/usr/bin/env python3
"""Dry Well arms and icons - one command rebuild.
    R17_V31=DIR_WITH_v3.1_ATLASES python arms_build.py --out OUT [--workers 4] [--pack-only] [--weapons rust_blade,...]
DIR_WITH_v3.1_ATLASES holds r17_motion_v3.json, r17_legs.png, r17_cape.png from "R-17 motion v3.1".
Needs bpy 4.5 LTS (Python 3.11: pip install 'bpy>=4.5,<4.6'), numpy, scipy, pillow, numba, OpenEXR.
Writes r17_motion_v4.json, r17_legs.png / r17_cape.png (copied unchanged), r17v4_*.png (weaponless body), weapon_<id>.png, icon_<id>.png."""
import argparse, os, sys, json, pickle, subprocess, shutil, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r17_build import CLIPS
LOOP = {c: l for c, _, l in CLIPS}; NF = {c: n for c, n, _ in CLIPS}; LIM = 3.4e6; P = 2

def atlas(clips, name, out, pal):
    """clips: [(clip id, frames[(cells per facing, anchors)])] -> pages + cell tables; identical art is stored once; a clip never straddles pages"""
    from PIL import Image
    uniq = {}; tab = {}
    for cid, fr in clips:
        n = len(fr); T = tab[cid] = [[None] * n for _ in range(32)]
        for i, (cs, an) in enumerate(fr):
            for d, (im, x, y) in enumerate(cs):
                if im.size == 0: T[d][i] = (None, 0, 0, an[d]); continue
                k = (im.shape, im.tobytes()); uniq.setdefault(k, im); T[d][i] = (k, x, y, an[d])
    keys = lambda g: {c[0] for q in g for r in tab[q] for c in r if c[0]}
    def shelf(ks, W):
        pos = {}; x = y = P; h = 0
        for k in sorted(ks, key=lambda k: (-k[0][0], -k[0][1], k[1])):
            ch, cw = k[0]
            if x + cw + P > W: x = P; y += h + P; h = 0
            pos[k] = (x, y); x += cw + P; h = max(h, ch)
        return pos, y + h + P
    def best(ks):
        o = [(W * H * (1 + .03 * max(W, H) / min(W, H)), W) for W in range(512, 4097, 128) for H in (shelf(ks, W)[1],) if H <= 4096]
        return min(o)[1] if o else None
    def write(g, fn):
        ks = keys(g); W = best(ks)
        if W is None: return None
        pos, H = shelf(ks, W); sh = np.zeros((H, W), 'u1')
        for k, (x, y) in pos.items(): sh[y:y + k[0][0], x:x + k[0][1]] = uniq[k]
        Image.fromarray(pal[sh]).save(fn, optimize=True); return (pos, W, H) if os.path.getsize(fn) <= LIM else None
    ids = [c for c, _ in clips]; px = {c: sum(k[0][0] * k[0][1] for k in keys([c])) for c in ids}
    for n_ in range(1, 9):
        G = [[]]; quota = sum(px.values()) / n_
        for c in ids:
            if G[-1] and sum(px[q] for q in G[-1]) + px[c] / 2 > quota and len(G) < n_: G.append([])
            G[-1].append(c)
        R = []
        for gi, g in enumerate(G):
            fn = f'{name}{"_%d" % (gi + 1) if gi else ""}.png'; r = write(g, os.path.join(out, fn))
            if r is None: break
            R.append((fn, g, r))
        if len(R) == len(G): break
    pages = {}; C = {}
    for fn, g, (pos, W, H) in R:
        pg = fn[:-4].replace('r17v4_', ''); pages[pg] = fn; print(f'{fn}: {W}x{H} {os.path.getsize(os.path.join(out, fn)) / 1e6:.2f} MB {len(pos)} unique', flush=True)
        for cid in g: C[cid] = (pg, [[[*(pos[k] if k else (0, 0)), *(k[0][::-1] if k else (0, 0)), int(x), int(y), *map(int, an)] for k, x, y, an in r] for r in tab[cid]])
    return pages, C

def pack(a, only):
    import r17_post as post
    from arms_weapons import WEAPONS
    J = json.load(open(a.v31 + '/r17_motion_v3.json')); L = lambda n: pickle.load(open(f'{a.cache}/{n}.pkl', 'rb')); pages = {}; clips = {}
    for k in ('legs', 'cape'): shutil.copy(f'{a.v31}/r17_{k}.png', a.out); pages[k] = J['pages'][k]
    for c, v in J['clips'].items():
        if c[:4] in ('legs', 'cape'): clips[c] = v
    for grp in ('upper/blade', 'upper/rifle', 'upper/heavy', 'full'):
        S = []
        for c in [c for c in J['clips'] if c.startswith(grp + '/')]:                       # anchors of the body cells stay those of v3.1
            fr = L('body__' + c.replace('/', '__')); fr = [(cs, [J['clips'][c]['cells'][d][i][6:] for d in range(32)]) for i, cs in enumerate(fr)]
            if c == 'full/getup':                                                           # last frame = layered idle stance, pixel for pixel
                U = L('body__upper__blade__idle')[0]; CP, LG = atlas_cells(a, J, 'cape/idle', 0), atlas_cells(a, J, 'legs/idle', 0); fr[-1] = ([merge((CP[d], LG[d], U[d]) if d <= 16 else (LG[d], U[d], CP[d]), post) for d in range(32)], fr[-1][1])
            S.append((c, fr))
        p, C = atlas(S, 'r17v4_' + grp.replace('/', '_'), a.out, post.PALA); pages.update(p)
        for c, (pg, cells) in C.items(): v = J['clips'][c]; clips[c] = {'page': pg, 'frames': v['frames'], 'loop': v['loop'], 'cells': cells}
    W = {}
    for wid, (_, st, nm, tip, bore) in WEAPONS.items():
        if only and wid not in only: continue
        S = [(c, c.split('/')[-1]) for c in J['clips'] if c.startswith(f'upper/{st}/')] + [(c, 'full_' + c.split('/')[1]) for c in J['clips'] if c.startswith('full/')]
        p, C = atlas([(f'weapon/{wid}/{q}', L(f'weapon__{wid}__{q}')) for _, q in S], f'weapon_{wid}', a.out, post.PALA); pages.update(p)
        for c, q in S: k = f'weapon/{wid}/{q}'; clips[k] = {'page': C[k][0], 'frames': J['clips'][c]['frames'], 'loop': J['clips'][c]['loop'], 'cells': C[k][1]}
        W[wid] = {'style': st, 'name': nm, 'icon': f'icon_{wid}.png'}
    json.dump({'version': 4, 'height': J['height'], 'facings': J['facings'], 'pages': pages, 'weapons': W, 'clips': clips}, open(a.out + '/r17_motion_v4.json', 'w'), ensure_ascii=False, separators=(',', ':'))

_PG = {}
def atlas_cells(a, J, cid, i):
    """cells of a shipped v3.1 clip as (rgba, x, y)"""
    from PIL import Image
    c = J['clips'][cid]; pg = _PG.setdefault(c['page'], np.array(Image.open(f"{a.v31}/{J['pages'][c['page']]}").convert('RGBA'))); return [(pg[y:y + h, x:x + w], ox, oy) for x, y, w, h, ox, oy in (r[i][:6] for r in c['cells'])]
def merge(o, post):
    idx = {tuple(c): i for i, c in reversed(list(enumerate(map(tuple, post.PALA.tolist()))))}
    def ix(im): return im if im.ndim == 2 else np.array([[idx[tuple(p)] if p[3] else 0 for p in r] for r in im.tolist()], 'u1')
    o = [(ix(q), x, y) for q, x, y in o]; x0, y0 = min(c[1] for c in o), min(c[2] for c in o); im = np.zeros((max(c[2] + c[0].shape[0] for c in o) - y0, max(c[1] + c[0].shape[1] for c in o) - x0), 'u1')
    for q, x, y in o: v = im[y - y0:y - y0 + q.shape[0], x - x0:x - x0 + q.shape[1]]; v[q > 0] = q[q > 0]
    return im, x0, y0

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default='arms_out'); ap.add_argument('--cache', default=''); ap.add_argument('--workers', type=int, default=4); ap.add_argument('--pack-only', action='store_true'); ap.add_argument('--no-icons', action='store_true'); ap.add_argument('--weapons', default='')
    a = ap.parse_args(); a.v31 = os.environ['R17_V31']; a.cache = a.cache or a.out + '/.cache'; os.makedirs(a.cache, exist_ok=True); here = os.path.dirname(os.path.abspath(__file__)); env = dict(os.environ, R17_THREADS='2')
    if not a.pack_only:
        from arms_held import scenery; scenery(a.cache); B = [[] for _ in range(a.workers)]; ld = [0] * a.workers; cost = lambda c: NF[c] * (12 if c[:4] == 'full' else 9 if 'rifle' in c else 3)
        for c in sorted((c for c in NF if c[:4] not in ('legs', 'cape')), key=lambda c: -cost(c)): k = ld.index(min(ld)); B[k].append(c); ld[k] += cost(c)
        ps = [subprocess.Popen([sys.executable, here + '/arms_held.py', a.cache, ','.join(b)], env=env) for b in B if b]; assert all(p.wait() == 0 for p in ps), 'a render worker failed'
    if not a.no_icons: assert subprocess.call([sys.executable, here + '/arms_items.py', a.out], env=env) == 0
    pack(a, a.weapons.split(',') if a.weapons else None)
