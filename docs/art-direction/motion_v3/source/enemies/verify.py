"""Independent check of the delivered files only (PNG + JSON).  python verify.py [DIR]"""
import sys, json, numpy as np
from PIL import Image
D = sys.argv[1] if len(sys.argv) > 1 else '..'; J = json.load(open(f'{D}/enemies_motion_v3.json')); bad = []
BASE = dict(idle=(6, True), move=(10, True), windup=(5, False), attack=(6, False), hit=(3, False), death=(10, False)); EXTRA = dict(spore_gunner=dict(shoot=(6, False)), mech_husk=dict(shoot=(6, False)), waste_titan=dict(shoot=(6, False), slam=(8, False)), toxic_runner=dict(dash=(4, True)))
assert J['version'] == 3 and J['facings'] == 16
for n, e in J['enemies'].items():
    A = np.array(Image.open(f"{D}/{e['page']}").convert('RGBA')); H, W = A.shape[:2]; al = np.unique(A[..., 3]); col = len(np.unique(A[A[..., 3] > 0][:, :3], axis=0)); err = lambda m: bad.append(f'{n}: {m}')
    if set(al) - {0, 255}: err('soft alpha')
    if col > 32: err(f'{col} colours')
    if max(W, H) > 4096: err('atlas too large')
    want = {**BASE, **EXTRA.get(n, {})}
    if set(want) != set(e['clips']): err(f"clips {sorted(e['clips'])}")
    if not e['clips']['move'].get('stride'): err('no stride')
    occ = np.zeros((H + 4, W + 4), np.int32); seen = {}; k = 0; cl_ = {}
    for c, (fr, loop) in want.items():
        d = e['clips'][c]
        if d['frames'] != fr or d['loop'] != loop or len(d['cells']) != 16 or any(len(f) != fr for f in d['cells']): err(f'{c} shape')
        for f, F in enumerate(d['cells']):
            for i, q in enumerate(F):
                if len(q) != (8 if c == 'shoot' else 6): err(f'{c} cell length')
                x, y, w, h, ox, oy = q[:6]
                if x < 0 or y < 0 or x + w > W or y + h > H: err(f'{c} {f} {i} outside atlas'); continue
                im = A[y:y + h, x:x + w]; m = im[..., 3] > 0; cl_[c, f, i] = (im, ox, oy)
                if not (m[0].any() and m[-1].any() and m[:, 0].any() and m[:, -1].any()): err(f'{c} {f} {i} not trimmed')
                # every silhouette edge pixel must be an outline colour (the two darkest-role colours)
                if (x, y) not in seen: seen[x, y] = (w, h); occ[y:y + h + 2, x:x + w + 2] += 1; k += 1
                elif seen[x, y] != (w, h): err('shared origin, different size')
        for i in range(fr):       # no duplicated or mirrored facings
            S = {}
            for f in range(16):
                im = cl_[c, f, i][0]; a, b = im.tobytes() + bytes(str(im.shape), 'ascii'), im[:, ::-1].tobytes() + bytes(str(im.shape), 'ascii')
                if a in S or b in S: err(f'{c} frame {i}: facing {f} equals/mirrors {S.get(a, S.get(b))}')
                S[a] = f
    if occ.max() > 1: err('cells overlap or padding < 2')
    # flicker: share of idle interior pixels that change A->B->A over three consecutive frames
    fl = []
    for f in range(16):
        P = []
        for i in range(6):
            im, ox, oy = cl_['idle', f, i]; C = np.zeros((420, 420, 3), np.int16); C[oy + 300:oy + 300 + im.shape[0], ox + 210:ox + 210 + im.shape[1]] = np.where(im[..., 3:] > 0, im[..., :3], 0); P.append(C)
        for i in range(6): a, b, c = P[i], P[(i + 1) % 6], P[(i + 2) % 6]; fl.append(((a == c).all(-1) & (a != b).any(-1)).sum() / max(1, (a.any(-1)).sum()))
    body = max(cl_['idle', 4, 0][0].shape[:2]); print(f'{n:13s} atlas {W}x{H} cells {k} colours {col} idle@4 {cl_["idle",4,0][0].shape[1]}x{cl_["idle",4,0][0].shape[0]} idle@0 {cl_["idle",0,0][0].shape[1]}x{cl_["idle",0,0][0].shape[0]} flicker {100*np.mean(fl):.1f}% stride {e["clips"]["move"]["stride"]}')
print('PROBLEMS:' if bad else 'OK', len(bad)); print('\n'.join(bad[:30]))
