"""Do the fists hold the weapon? Distance (px) from each fist's grip axis to the nearest weapon surface, over every frame. arms_grip.py"""
from arms_held import *
from scipy.spatial import cKDTree
def dense(g):
    P = [g['v']]
    for f in g['f']: q = g['v'][list(f)]; P += [q.mean(0)[None], (q + np.roll(q, -1, 0)) / 2]
    return cKDTree(np.vstack(P))
for wid, (_, sty, nm, tip, bore) in WEAPONS.items():
    g = layer(weapon_geo(wid)); T = dense(g); mr = ml = 0; nl = 0; bad = []
    for cid, n in NFR.items():
        if not (cid.startswith(f'upper/{sty}/') or cid[:4] == 'full'): continue
        for i in range(n):
            p = dict(clip_pose(cid, i, n)); p['_i'] = i; M = bones(p); W = weapon_matrix(wid, M, grip(wid, cid, i, n, p), g['v'], cid, p); I = np.linalg.inv(W); d = lambda h: T.query((I @ np.r_[M[h][:3, 3], 1])[:3])[0] * K
            if float(np.max(p.get('drop', (0,)))) < .5 and not (cid == 'full/dead' and i > 6): mr = max(mr, d('handR'))
            two = p.get('two', 0) or float(np.max(p.get('grab', (0,)))) > .98
            if two and sty != 'blade' and cid[:4] != 'full': nl += 1; q = d('handL'); ml = max(ml, q); (q > 3.2) and bad.append((cid, i, round(q, 1)))
    print(f'GRIP {wid:16s} right fist max {mr:.1f} px; left fist on weapon in {nl} frames, max {ml:.1f} px', bad[:4])
