"""knight_strip.py <knight artifact dir> <out dir>: composites the shipped knight layers (blade idle) at 16 facings for side-by-side viewing only"""
import sys, json, numpy as np; from PIL import Image
D, O = sys.argv[1:3]; J = json.load(open(D + '/r17_motion_v3.json')); C = J['clips']; W, H = 150, 130; X, Y = 75, 104; n = 6; out = Image.new('RGBA', (W * n, H * 16)); P = {k: Image.open(f'{D}/{J["pages"][k]}').convert('RGBA') for k in ('legs', 'cape', 'upper_blade')}
for f in range(16):
    d = 2 * f
    for i in range(n):
        im = Image.new('RGBA', (W, H)); bob = C['legs/idle']['bob'][0]; o = ['cape/idle', 'legs/idle', 'upper/blade/idle'] if d <= 16 else ['legs/idle', 'upper/blade/idle', 'cape/idle']
        for k in o: c = C[k]; q = c['cells'][d][(i * c['frames'] // n) % c['frames']]; im.alpha_composite(P[c['page']].crop((q[0], q[1], q[0] + q[2], q[1] + q[3])), (X + q[4], Y + q[5] + (0 if k == 'legs/idle' else bob)))
        out.paste(im, (i * W, f * H))
out.save(O + '/knight_idle.png', optimize=True); print(out.size)
