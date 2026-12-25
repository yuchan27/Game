"""Independent check of the delivered files only (PNG + JSON).  python verify.py DIR [enemies_motion_v3.json]"""
import sys, os, json, numpy as np; from PIL import Image
D = sys.argv[1]; J = json.load(open(f'{D}/villagers_motion.json')); bad = []
IDS = 'forge_master scrap_merchant repair_robot wasteland_survivor guild_clerk route_scout'.split(); W = ['well_worker_a', 'well_worker_b']; V = dict(idle=(12, True), talk=(8, True)); K = dict(idle=(12, True), move=(8, True), fear=(6, False))
assert J['version'] == 3 and J['facings'] == 16 and list(J['enemies']) == IDS + W, list(J['enemies'])
if len(sys.argv) > 2:                                    # same key names and value types as the enemy file the loader already reads
    E = json.load(open(sys.argv[2])); shape = lambda e, c: (sorted(e), sorted(set(e['clips'][c]) ), type(e['page']), type(e['height']), len(e['clips'][c]['cells'][0][0])); r = E['enemies']['rust_brute']
    for n in J['enemies']:
        if shape(J['enemies'][n], 'idle') != shape(r, 'idle'): bad.append(f'{n}: differs from the enemy schema')
    for n in W:
        if shape(J['enemies'][n], 'move') != shape(r, 'move'): bad.append(f'{n}: move differs from the enemy schema')
for n, e in J['enemies'].items():
    p = f"{D}/{e['page']}"; A = np.array(Image.open(p)); err = lambda m: bad.append(f'{n}: {m}'); H, Wd = A.shape[:2]; al = set(np.unique(A[..., 3])); col = len(np.unique(A[A[..., 3] > 0][:, :3], axis=0)); want = K if n in W else V
    if A.shape[2] != 4 or al - {0, 255}: err('soft alpha')
    if max(H, Wd) > 4096 or os.path.getsize(p) > 3.5e6: err('atlas too large')
    if col > 32: err(f'{col} colours')
    if set(want) != set(e['clips']): err(f"clips {sorted(e['clips'])}")
    occ = np.zeros((H + 4, Wd + 4), int); seen = {}; cl = {}; hs = []; wd = []
    for c, (fr, loop) in want.items():
        d = e['clips'][c]
        if d['frames'] != fr or d['loop'] != loop or len(d['cells']) != 16 or any(len(f) != fr for f in d['cells']): err(c + ' shape')
        for f in range(16):
            for i in range(fr):
                x, y, w, h, ox, oy = d['cells'][f][i]; im = A[y:y + h, x:x + w]; m = im[..., 3] > 0; cl[c, f, i] = (im, ox, oy)
                if m.shape != (h, w) or not (m[0].any() and m[-1].any() and m[:, 0].any() and m[:, -1].any()): err(f'{c} {f} {i} not trimmed / outside')
                if (x, y) not in seen: seen[x, y] = 1; occ[y:y + h + 2, x:x + w + 2] += 1
                if c == 'idle': hs.append(h); wd.append(w)
        for i in range(fr):
            S = {}
            for f in range(16):
                im = cl[c, f, i][0]; a, b = (im.tobytes(), im.shape), (im[:, ::-1].tobytes(), im.shape)
                if a in S or b in S: err(f'{c} {i}: facing {f} equals or mirrors another')
                S[a] = f
    if occ.max() > 1: err('cells overlap')
    def full(k): im, ox, oy = cl[k]; C = np.zeros((300, 300, 3), int); C[oy + 200:oy + 200 + im.shape[0], ox + 150:ox + 150 + im.shape[1]] = np.where(im[..., 3:] > 0, im[..., :3], 0); return C
    fl, step, jump = [], [], []
    for f in range(0, 16, 2):
        for c in want:
            if not want[c][1]: continue
            N = want[c][0]; P = [full((c, f, i)) for i in range(N)]; q = [(P[i] != P[(i + 1) % N]).any(-1).sum() / P[i].any(-1).sum() for i in range(N)]; 
            if c == 'idle': fl += [((P[i] == P[(i + 2) % N]).all(-1) & (P[i] != P[(i + 1) % N]).any(-1)).sum() / P[i].any(-1).sum() for i in range(N)]
            jump.append(q[-1] / max(max(q[:-1]), 1e-6)); step.append(min(q))
    print(f'{n:19s} {Wd}x{H} {os.path.getsize(p)/1e6:.2f} MB  colours {col}  height {e["height"]} idle h {min(hs)}-{max(hs)} w {min(wd)}-{max(wd)}  flicker {100*np.mean(fl):.1f}%  loop seam / largest step {max(jump):.2f}  frozen steps {sum(s == 0 for s in step)}')
for n in IDS:
    for s in ('', '_soft'):
        p = f'{D}/portrait_{n}{s}.png'
        if not os.path.exists(p): bad.append('missing ' + p); continue
        a = np.array(Image.open(p))
        if a.shape != (192, 192, 4) or set(np.unique(a[..., 3])) - {0, 255}: bad.append(p + ' format')
        print(os.path.basename(p), a.shape, 'colours', len(np.unique(a[a[..., 3] > 0], axis=0)))
print('PROBLEMS' if bad else 'OK', len(bad)); print('\n'.join(bad[:40])); sys.exit(bool(bad))
