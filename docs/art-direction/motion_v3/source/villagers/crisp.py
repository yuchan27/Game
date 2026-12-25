"""The look of the first village sprites, kept for the medieval cast: seen from lower down, a grown body
with a small head, hard light and enough tones for cloth, leather and iron to read apart.
python crisp.py still OUT.png [id ...]   |   python crisp.py build OUT_DIR id ...   |   python crisp.py merge OUT_DIR"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'enemies')]
os.environ.setdefault('ENEMY_PITCH', '20'); os.environ.setdefault('ENEMY_TMP', os.path.join(os.environ.get('TEMP', '/tmp'), 'drywell_crisp'))
import json, time, colorsys
from cast import *
from PIL import Image
NF, TILE, ANCHOR, TALL = 16, 148, 118, 95
HEAD = .84; WORKERS = ('well_worker_a', 'well_worker_b'); CLIPS = 'idle talk move fear'.split()
TONES = 11

def tones(ramp, gain):
    """more steps between the same colours, darker in the folds and brighter on the lit edge"""
    a = np.array([hexrgb(h) for h in ramp], float) / 255; x = np.linspace(0, 1, TONES); c = np.stack([np.interp(x, np.linspace(0, 1, len(a)), a[:, i]) for i in range(3)], 1)
    k = np.interp(x, (0, .25, .6, 1), (.58, .80, 1.03, 1.18)) * gain; out = []
    for v, m in zip(c, k):
        h, s, l = colorsys.rgb_to_hsv(*np.clip(v * m, 0, 1)); out.append('%02x%02x%02x' % tuple(int(round(q * 255)) for q in colorsys.hsv_to_rgb(h, min(1, s * (.80 if s > .62 else .90)), l * (.88 if s > .62 else .97))))
    return list(dict.fromkeys(out)) if len(set(out)) == TONES else out

def cast_member(name):
    m = make(name); c = m.C; c.colours = 254; pivot = c.bones['head']['head'].copy(); under = {'head'}
    for b in c.order:
        if c.bones[b]['parent'] in under: under.add(b)
    for i, w in enumerate(c.W):
        on = sum((np.broadcast_to(w[b], len(c.V[i])) for b in w if b in under), np.zeros(len(c.V[i])))[:, None]; c.V[i] = c.V[i] + (pivot - c.V[i]) * (1 - HEAD) * np.clip(on, 0, 1)
    for b in under - {'head'}: q = c.bones[b]; q['head'] = pivot + (q['head'] - pivot) * HEAD; q['tail'] = pivot + (q['tail'] - pivot) * HEAD
    for k, t in c.mats.items():
        if t.glow or len(t.ramp) < 4: continue
        t.ramp = tones(t.ramp, 1.0); t.alt = (tones(t.alt[0], 1.0), *t.alt[1:]) if t.alt else None; t.noise = (1.7, .055) if t.noise is None else (min(t.noise[0], 2.2), max(t.noise[1], .06)); t.edge = max(t.edge, .15); t.crease = min(t.crease, .75); t.bias -= .01
    return m

class LowStage(Stage):
    def __init__(s, c, fac, k):
        super().__init__(c, TILE, fac, ANCHOR / TILE); Z = Matrix(np.diag([k, k, k, 1.]).tolist())
        for a in s.arms: a.matrix_world = a.matrix_world @ Z

def ground(f): phi, g = facing(f); return min(g, 1.74)      # a stride never longer than the legs
def shoot(m, st, cl, i, fac):
    ps = [getattr(m, cl)(i, m.CL[cl][0], ground(f)) for f in fac]; [p.done() for p in ps]; return st.render([p.D for p in ps])
def zoom(m):
    p = m.idle(0, m.CL['idle'][0], 1.0); p.done(); z = max(float((np.c_[v, np.ones(len(v))] @ p.D['head'].T)[:, 2].max()) for v, w in zip(m.C.V, m.C.W) if 'head' in w); return TALL / (z * CP + 5 * SP)

def still(out, ids):
    rows = []
    for n in ids:
        m = cast_member(n); px = Pixeler(m.C); F = [3, 5, 0, 12]; st = LowStage(m.C, F, zoom(m)); pal = np.zeros((256, 4), np.uint8); pal[1:len(px.pal)] = [(*k, 255) for k in px.pal[1:]]
        rows.append(np.vstack([pal[px.finish(px.reduce(t))[0]] for t in shoot(m, st, 'idle', 0, F)])); print(n, len(px.pal) - 1, 'colours', flush=True)
    Image.fromarray(np.hstack(rows)).save(out)

def build(n, out):
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time(); m = cast_member(n); px = Pixeler(m.C); k = zoom(m); st = LowStage(m.C, range(NF), k); ims = {}; border = 0; use = [c for c in CLIPS if c in m.CL]
    with ThreadPoolExecutor(4) as pool:
        for cl in use:
            N, loop = m.CL[cl]; raw = [list(pool.map(px.reduce, shoot(m, st, cl, i, range(NF)))) for i in range(N)]
            for f in range(NF):
                prev = None
                for rd in raw[-3:] if loop else (): _, prev = px.finish(rd[f], prev)
                for i, rd in enumerate(raw): im, prev = px.finish(rd[f], prev); ims[cl, f, i] = im; border += bool(im[0].any() or im[-1].any() or im[:, 0].any() or im[:, -1].any())
    cells, uniq, sizes, crops = {}, {}, [], []
    for key, im in ims.items():
        ys, xs = np.nonzero(im); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; q = im[y0:y1, x0:x1]; h = (q.shape, q.tobytes())
        if h not in uniq: uniq[h] = len(crops); crops.append(q); sizes.append((x1 - x0, y1 - y0))
        cells[key] = (uniq[h], int(x0 - TILE / 2), int(y0 - ANCHOR))
    pos, W, H = pack(sizes); atlas = np.zeros((H, W), np.uint8)
    for q, (x, y) in zip(crops, pos): atlas[y:y + q.shape[0], x:x + q.shape[1]] = q
    pal = np.zeros((256, 4), np.uint8); pal[1:len(px.pal)] = [(*c, 255) for c in px.pal[1:]]; Image.fromarray(pal[atlas]).save(f'{out}/villager_{n}.png', optimize=True)
    e = dict(page=f'villager_{n}.png', height=int(max(sizes[cells['idle', f, 0][0]][1] for f in (0, 4, 8, 12))), clips={})
    for cl in use:
        N, loop = m.CL[cl]; e['clips'][cl] = d = dict(frames=N, loop=loop)
        if cl == 'move': d['stride'] = round(m.STRIDE * k, 1)
        d['cells'] = [[[int(v) for v in (*pos[cells[cl, f, i][0]], *sizes[cells[cl, f, i][0]], *cells[cl, f, i][1:])] for i in range(N)] for f in range(NF)]
    json.dump(e, open(f'{out}/{n}.part.json', 'w')); print(json.dumps(dict(id=n, atlas=[W, H], unique=len(crops), touching_border=border, height=e['height'], colours=len(px.pal) - 1, seconds=round(time.time() - t0))), flush=True)

if __name__ == '__main__':
    mode, out, ids = sys.argv[1], os.path.abspath(sys.argv[2]), sys.argv[3:] or list(ORDER)
    os.makedirs(out if mode != 'still' else os.path.dirname(out), exist_ok=True)
    if mode == 'still': still(out, ids)
    elif mode == 'build': [build(n, out) for n in ids]             # start several of these side by side to share the work
    elif mode == 'merge': json.dump(dict(version=3, facings=NF, enemies={n: json.load(open(f'{out}/{n}.part.json')) for n in ORDER}), open(f'{out}/villagers_motion.json', 'w', newline='\n'), separators=(',', ':'))
