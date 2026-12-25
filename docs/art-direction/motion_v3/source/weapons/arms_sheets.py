"""Contact sheets and 1x composites, read back from the shipped atlases + JSON only.   arms_sheets.py OUT [what,...]"""
import sys, json, os, numpy as np
from PIL import Image, ImageDraw
D = sys.argv[1]; J = json.load(open(D + '/r17_motion_v4.json')); C = J['clips']; PG = {}; BG = (74, 62, 52)
def page(k):
    if k not in PG: PG[k] = np.array(Image.open(f'{D}/{J["pages"][k]}').convert('RGBA'))
    return PG[k]
def blit(im, cid, d, i, cx, cy):
    c = C[cid]; x, y, w, h, ox, oy = c['cells'][d][i % c['frames']][:6]
    if not w: return
    s = page(c['page'])[y:y + h, x:x + w]; X, Y = cx + ox, cy + oy; a, b, e, f = max(0, -X), max(0, -Y), min(w, im.shape[1] - X), min(h, im.shape[0] - Y)
    if e <= a or f <= b: return
    q = s[b:f, a:e]; m = q[..., 3] > 0; im[Y + b:Y + f, X + a:X + e][m] = q[m][:, :3]
def knight(im, wid, act, d, i, cx, cy, weapon=True):
    if act[:5] == 'full_': blit(im, 'full/' + act[5:], d, i, cx, cy)
    else:
        mv = act == 'move'; lg, li, cp = ('legs/walk', i * 2, 'cape/move') if mv else ('legs/idle', 0, 'cape/idle'); up = f"upper/{J['weapons'][wid]['style']}/{act}"; b = C[lg]['bob'][li]
        for k in ('clu' if d <= 16 else 'luc'):
            if k == 'c': blit(im, cp, d, i, cx, cy + b)
            elif k == 'l': blit(im, lg, d, li, cx, cy)
            else: blit(im, up, d, i, cx, cy + b)
        cy += b
    if weapon: blit(im, f'weapon/{wid}/{act}', d, i, cx, cy)
KEY = {'idle': dict(blade=('idle', 0), heavy=('idle', 0), rifle=('aim', 0)), 'attack': dict(blade=('slash_a', 4), heavy=('slash_a', 5), rifle=('fire', 1)), 'hit': dict(blade=('hit', 1), heavy=('hit', 1), rifle=('hit', 1)), 'roll': dict(blade=('full_dodge', 3), heavy=('full_dodge', 3), rifle=('full_dodge', 3))}
def label(im, L):
    P = Image.fromarray(im); g = ImageDraw.Draw(P)
    for x, y, t in L: g.text((x, y), t, fill=(240, 220, 160))
    return P
def eight(name, rows, z=1, cw=172, ch=150, ds=range(0, 32, 4)):
    ds = list(ds); im = np.zeros((ch * len(rows), cw * len(ds), 3), 'u1'); im[:] = BG
    for y, (w, a, i) in enumerate(rows):
        for x, d in enumerate(ds): knight(im, w, a, d, i, x * cw + cw // 2, y * ch + 112)
    P = label(im, [(3, y * ch + 2, f'{w} {a}:{i}') for y, (w, a, i) in enumerate(rows)]); P = P.resize((P.width * z, P.height * z), 0); P.quantize(128, dither=0).save(f'{D}/{name}.png', optimize=True)
if __name__ == '__main__':
    what = sys.argv[2].split(',') if len(sys.argv) > 2 else list(KEY) + list(J['weapons'])
    for k in what:
        if k in KEY: eight('contact_' + k, [(w, *KEY[k][v['style']]) for w, v in J['weapons'].items()])
        else:                                                                       # weapon layer alone: every clip and frame, 8 facings
            ac = [c for c in C if c.startswith(f'weapon/{k}/')]; q = np.array([c[:6] for a in ac for r in C[a]['cells'] for c in r if c[2]]); x0, y0 = q[:, 4].min(), q[:, 5].min(); cw, ch = (q[:, 4] + q[:, 2]).max() - x0 + 2, (q[:, 5] + q[:, 3]).max() - y0 + 2; W = 24; seq = [(a, i) for a in ac for i in range(C[a]['frames'])]; R = (len(seq) + W - 1) // W
            im = np.zeros((R * (ch * 4 + 12), W * cw, 3), 'u1'); im[:] = BG; L = []
            for s, (a, i) in enumerate(seq):
                X, Y = s % W * cw, s // W * (ch * 4 + 12)
                if i == 0: L.append((X + 1, Y, a.split('/')[2]))
                for t, d in enumerate((0, 8, 16, 24)): blit(im, a, d, i, int(X - x0), int(Y + 12 + t * ch - y0))
            label(im, L).quantize(64, dither=0).save(f'{D}/contact_{k}.png', optimize=True)
