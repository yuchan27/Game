#!/usr/bin/env python3
"""Checks the shipped files only: contract against v3.1, atlas limits, cells, anchors, icons.   arms_verify.py OUT V31DIR"""
import sys, os, json, glob, hashlib, numpy as np
from PIL import Image
D, V = sys.argv[1:3]; J = json.load(open(D + '/r17_motion_v4.json')); O = json.load(open(V + '/r17_motion_v3.json')); C = J['clips']; err = []
def ck(c, m):
    if not c: err.append(m)
PG = {}; cols = set()
for k, f in J['pages'].items():
    p = np.array(Image.open(f'{D}/{f}').convert('RGBA')); PG[k] = p; mb = os.path.getsize(f'{D}/{f}') / 1e6; ck(max(p.shape) <= 4096 and mb < 3.5, f'page {f} {p.shape} {mb:.2f}MB'); ck(set(np.unique(p[..., 3])) <= {0, 255}, f'{f} soft alpha')
    u = np.unique(p.reshape(-1, 4).view('u4')); cols |= set(u.tolist())
for k in ('legs', 'cape'): h = lambda q: hashlib.sha256(open(q, 'rb').read()).hexdigest(); ck(h(f'{D}/r17_{k}.png') == h(f'{V}/r17_{k}.png'), k + ' atlas changed')
for c, v in O['clips'].items():
    ck(c in C, 'missing ' + c); w = C[c]; ck((w['frames'], w['loop']) == (v['frames'], v['loop']), 'frames ' + c)
    if c[:4] in ('legs', 'cape'): ck(w == v, c + ' changed')
    else: ck(all(a[6:] == b[6:] for r, s in zip(w['cells'], v['cells']) for a, b in zip(r, s)), 'anchors ' + c)
need = 0; empty = {}; tot = 0
for wid, w in J['weapons'].items():
    acts = {c.split('/')[2]: c for c in O['clips'] if c.startswith(f"upper/{w['style']}/")} | {'full_' + c.split('/')[1]: c for c in O['clips'] if c.startswith('full/')}
    have = {c.split('/')[2] for c in C if c.startswith(f'weapon/{wid}/')}; ck(have == set(acts), f'{wid} clips differ {have ^ set(acts)}')
    for q, c in acts.items(): need += 1; ck(C[f'weapon/{wid}/{q}']['frames'] == O['clips'][c]['frames'], f'{wid} {q} frames')
for c, v in C.items():
    ck(len(v['cells']) == 32, c + ' facings'); p = PG[v['page']]; n = 10 if c[:4] in ('uppe', 'full', 'weap') else 6
    for d, r in enumerate(v['cells']):
        ck(len(r) == v['frames'], c + ' row')
        for i, q in enumerate(r):
            tot += 1; ck(len(q) == n and all(type(x) is int for x in q), f'{c} cell {d},{i}')
            x, y, w, h = q[:4]
            if w == 0: ck(c[:6] == 'weapon' and h == 0, f'{c} empty {d},{i}'); empty.setdefault(c, []).append((d, i)); continue
            s = p[y:y + h, x:x + w, 3]; ck(s.shape == (h, w) and s[0].any() and s[-1].any() and s[:, 0].any() and s[:, -1].any(), f'{c} untrimmed {d},{i}')
ic = sorted(glob.glob(D + '/icon_*.png')); bad = []
for f in ic:
    a = np.array(Image.open(f)); ys, xs = np.nonzero(a[..., 3]); m = max(np.ptp(xs), np.ptp(ys)) + 1; ck(a.shape == (128, 128, 4) and set(np.unique(a[..., 3])) <= {0, 255}, f); ck(104 <= m <= 112, f'{f} fills {m}')
print(f'pages {len(PG)}, clips {len(C)} (weapon {need}), cells {tot}, colours {len(cols) - 1}, icons {len(ic)}, weapon cells hidden completely: {sum(map(len, empty.values()))}'); print({k: len(v) for k, v in sorted(empty.items(), key=lambda t: -len(t[1]))[:12]}); print('ERRORS', len(err), err[:12]); sys.exit(bool(err))
