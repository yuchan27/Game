#!/usr/bin/env python3
"""Reads ONLY the shipped atlases + JSON: validates them, writes contact sheets and composite GIFs. usage: r17_preview.py OUTDIR"""
import sys, json, os, hashlib; import numpy as np; from PIL import Image, ImageDraw
from math import atan2, degrees
D = sys.argv[1]; J = json.load(open(D + '/r17_motion_v3.json')); C = J['clips']; PG = {k: np.array(Image.open(f'{D}/{f}').convert('RGBA')) for k, f in J['pages'].items()}
BG = (74, 62, 52)
def blit(im, cid, d, i, cx, cy):
    c = C[cid]; x, y, w, h, ox, oy = c['cells'][d][i][:6]; s = PG[c['page']][y:y + h, x:x + w]; X, Y = cx + ox, cy + oy
    a, b, e, f = max(0, -X), max(0, -Y), min(w, im.shape[1] - X), min(h, im.shape[0] - Y); q = s[b:f, a:e]; m = q[..., 3] > 0; im[Y + b:Y + f, X + a:X + e][m] = q[m][:, :3]
def under(d): return d <= 16
def comp(im, cx, cy, legs, li, ld, up, ui, ud, cape, ci):
    bob = C[legs]['bob'][li]; o = ['c', 'l', 'u'] if under(ud) else ['l', 'u', 'c']
    for k in o:
        if k == 'c': blit(im, cape, ud, ci, cx, cy + bob)
        elif k == 'l': blit(im, legs, ld, li, cx, cy)
        else: blit(im, up, ud, ui, cx, cy + bob)
def validate():
    bad = 0; cols = set()
    for k, p in PG.items():
        a = p[..., 3]; assert set(np.unique(a)) <= {0, 255}, k; cols |= {tuple(c) for c in np.unique(p[a > 0][:, :3].reshape(-1, 3), axis=0)}; assert max(p.shape) <= 4096
    print('pages', {k: p.shape[1::-1] for k, p in PG.items()}, 'colours', len(cols), 'alpha hard')
    for cid, c in C.items():
        assert len(c['cells']) == J['facings']; H = {}
        for d, r in enumerate(c['cells']):
            assert len(r) == c['frames']
            for i, q in enumerate(r):
                assert len(q) == (10 if cid[:4] in ('uppe', 'full') else 6), cid; assert all(isinstance(v, int) for v in q), cid; x, y, w, h = q[:4]; s = PG[c['page']][y:y + h, x:x + w]; assert s[..., 3].any() and s.shape[:2] == (h, w)
                assert s[0, :, 3].any() and s[-1, :, 3].any() and s[:, 0, 3].any() and s[:, -1, 3].any(), 'untrimmed'
                H.setdefault((s.tobytes(), w), set()).add(d)
        dup = [v for v in H.values() if len(v) > 1]; bad += len(dup)
        if dup: print('duplicate art across facings', cid, dup[:4])
    if J['facings'] == 32:
        e = []
        for d in range(32):
            hx, hy, tx, ty = C['upper/rifle/aim']['cells'][d][0][6:]; e.append((degrees(atan2(ty - hy, tx - hx)) - d * 11.25 + 180) % 360 - 180)
        print('rifle hand->muzzle minus facing angle, deg:', np.round(e, 1).tolist())
        for d in (0, 8, 16, 24):
            l, u = C['legs/idle']['cells'][d][0], C['upper/blade/idle']['cells'][d][0]; print('facing', d, 'standing px incl. outline', max(l[5] + l[3], 0) - u[5])
    print('duplicated cells', bad)
def sheets():
    lay = {}
    for cid in C:
        p = cid.split('/'); k = p[0] if p[0] in ('legs', 'cape') else 'full_' + p[1] if p[0] == 'full' else 'upper_' + p[1] + ('_hurt' if p[2] in ('hit', 'hit_back', 'heal') else '')
        lay.setdefault(k, []).append(cid)
    for k, L in lay.items():
        bx = {}
        for cid in L: q = np.array([c[:6] for r in C[cid]['cells'] for c in r]); bx[cid] = (q[:, 4].min(), q[:, 5].min(), (q[:, 4] + q[:, 2]).max(), (q[:, 5] + q[:, 3]).max())
        y0, y1 = min(b[1] for b in bx.values()), max(b[3] for b in bx.values()); ch = y1 - y0 + 2; W = sum((b[2] - b[0] + 2) * C[c]['frames'] + 8 for c, b in bx.items()); im = np.zeros((ch * J['facings'] + 14, W, 3), 'u1'); im[:] = BG; x = 0; lab = []
        for cid in L:
            b = bx[cid]; cw = b[2] - b[0] + 2; lab.append((x + 2, cid))
            for d in range(J['facings']):
                for i in range(C[cid]['frames']): blit(im, cid, d, i, int(x + i * cw - b[0] + 1), int(14 + d * ch - y0 + 1))
            x += cw * C[cid]['frames'] + 8
        P = Image.fromarray(im); dr = ImageDraw.Draw(P)
        for x, t in lab: dr.text((x, 1), t, fill=(240, 220, 160))
        P.quantize(64, dither=0).save(f'{D}/contact_{k}.png', optimize=True); print('contact', k, P.size)
def gif(name, fr, ms, z=3):
    P = [Image.fromarray(f).resize((f.shape[1] * z, f.shape[0] * z), 0).quantize(64, dither=0) for f in fr]; P[0].save(f'{D}/{name}.gif', save_all=True, append_images=P[1:], duration=ms, loop=0)
def walkgif(name, ld, ud, legs='legs/walk', up='upper/rifle/move', cape='cape/move'):
    n = 16; v = 180 if 'walk' in legs else 252; st = C[legs]['stride']; fr = []
    for i in range(n):
        im = np.zeros((170, 200, 3), 'u1'); im[:] = BG; off = int(st * i / n)                       # scrolling ground ticks expose foot sliding
        for g in range(-2, 14): X = int(g * st / 4 - off % (st / 4)); im[134:136, max(0, X):max(0, X + 4)] = (110, 92, 74)
        comp(im, 100, 124, legs, i, ld, up, i // 2, ud, cape, i // 2); fr.append(im)
    gif(name, fr, max(20, round(1000 * st / v / n / 10) * 10))
def slashgif(name, cid, ds=(0, 4, 8, 12, 16, 20, 24, 28), ms=50):
    n = C[cid]['frames']; fr = []
    for i in range(n):
        im = np.zeros((2 * 185, 4 * 185, 3), 'u1'); im[:] = BG
        for k, d in enumerate(ds): comp(im, k % 4 * 185 + 92, k // 4 * 185 + 128, 'legs/idle', 0, d, cid, i, d, 'cape/idle', i * 8 // n)
        fr.append(im)
    gif(name, fr, ms, 2)
def hurtgif(name, w, act, ds=(0, 4, 8, 12, 16, 20, 24, 28), ms=70):
    cid = f'upper/{w}/{act}'; n = C[cid]['frames']; fr = []
    for i in list(range(n)) + [n] * 4:
        im = np.zeros((2 * 150, 4 * 170, 3), 'u1'); im[:] = BG
        for k, d in enumerate(ds):
            a = (k % 4 * 170 + 85, k // 4 * 150 + 122); lg = 'legs/stagger' if act != 'heal' else 'legs/idle'
            if i < n: comp(im, *a, lg, i % C[lg]['frames'], d, cid, i, d, 'cape/idle', i % 8)
            else: comp(im, *a, 'legs/idle', 0, d, f"upper/{w}/{'aim' if w == 'rifle' else 'idle'}", 0, d, 'cape/idle', 0)
        fr.append(im)
    gif(name, fr, ms, 2)
def fullgif(name, cids, ds=(0, 4, 8, 12, 16, 20, 24, 28), ms=75, hold=6):
    seq = []; fr = []
    for c in cids: seq += [(c, i) for i in range(C[c]['frames'])] + [(c, C[c]['frames'] - 1)] * hold
    for cid, i in seq:
        im = np.zeros((2 * 160, 4 * 220, 3), 'u1'); im[:] = BG
        for k, d in enumerate(ds): blit(im, cid, d, i, k % 4 * 220 + 110, k // 4 * 160 + 112)
        fr.append(im)
    gif(name, fr, ms, 2)
if __name__ == '__main__':
    validate(); sheets()
    if J['facings'] == 32:
        walkgif('preview_walk_east_aim_east', 0, 0); walkgif('preview_walk_east_aim_southwest', 0, 12); walkgif('preview_run_east_blade', 0, 0, 'legs/run', 'upper/blade/move', 'cape/run'); slashgif('preview_slash_a', 'upper/blade/slash_a')

        hurtgif('preview_hit', 'blade', 'hit'); hurtgif('preview_hit_back', 'heavy', 'hit_back'); hurtgif('preview_heal', 'blade', 'heal', ms=90)
        fullgif('preview_knockdown_getup', ['full/knockdown', 'full/getup']); fullgif('preview_critical', ['full/critical'], ms=60); fullgif('preview_dead', ['full/dead'], ms=90, hold=10)
