"""Ground truth: render body and weapon in ONE mesh with the original v3.1 converter and compare with body cell + weapon cell. arms_truth.py CACHE"""
import sys, pickle; from arms_held import *
cache = sys.argv[1]; st = Stage(os.path.join(cache, 't.exr'))
for wid, cid, i in (('rust_blade', 'upper/blade/slash_a', 4), ('melee_axe', 'upper/heavy/slash_a', 6), ('pipe_rifle', 'upper/rifle/aim', 0), ('ranged_crossbow', 'upper/rifle/hit', 1), ('acid_sprayer', 'upper/rifle/heal', 5), ('coil_launcher', 'full/getup', 6), ('melee_sword', 'full/dodge', 3)):
    full = cid[:4] == 'full'; L = full_layer_bare() if full else cat('upper', *(['vial'] if 'heal' in cid else [])); g = layer(weapon_geo(wid, .3)); n = NFR[cid]; po = max(L['part']); nv = len(L['v'])
    if full: V, M = full_verts(L, cid, i, n); p = clip_pose(cid, i, n)
    else: p = clip_pose(cid, i, n); M = bones(p); V = pose_verts(L, M)
    p = dict(p); p['_i'] = i; W = weapon_matrix(wid, M, grip(wid, cid, i, n, p), g['v'], cid, p); st.load(np.vstack([L['v'], g['v']]), L['f'] + [tuple(q + nv for q in f) for f in g['f']], L['mat'] + g['mat'], L['part'] + [q + po for q in g['part']], L['bias'] + g['bias'])
    ks = [d for d in FAC if d <= 16] if 'hit' in cid else FAC; act = cid.split('/')[-1]; B = pickle.load(open(f"{cache}/body__{cid.replace('/', '__')}.pkl", 'rb'))[i]; X = pickle.load(open(f"{cache}/weapon__{wid}__{'full_' if full else ''}{act}.pkl", 'rb'))[i][0]; ho = hb = N = far = 0
    for d, r in zip(ks, st.shoot(np.vstack([V, g['v'] @ W[:3, :3].T + W[:3, 3]]), ks, K, SS)):
        gl = glow_at(M['vial'][:3, 3] + unit(M['vial'][:3, 0]) * 8, d) + (p['vial'][1],) if 'heal' in cid and p['vial'][1] > 1 else None
        a = np.zeros((240, 260, 4), 'u1'); b = a.copy(); post.paste(a, post.cell(r, K, SS, glow=gl), 130, 150); post.paste(b, B[d], 130, 150)
        if X[d][0].size: post.paste(b, X[d], 130, 150)
        m = np.zeros(a.shape[:2], bool); im, x, y = X[d]
        if im.size: m[150 + y - 2:150 + y + im.shape[0] + 2, 130 + x - 2:130 + x + im.shape[1] + 2] = 1
        ho += ((a[..., 3] > 0) != (b[..., 3] > 0)).sum(); q = (np.abs(a.astype(int) - b).sum(-1) > 90) & (a[..., 3] > 0) & (b[..., 3] > 0); hb += q.sum(); N += (a[..., 3] > 0).sum()
    print(f'TRUTH {wid:16s} {cid:22s} silhouette mismatch {100 * ho / N:.2f} %, visibly different colour {100 * hb / N:.2f} % of {N} px', flush=True)
