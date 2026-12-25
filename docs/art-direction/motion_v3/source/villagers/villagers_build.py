"""Build villager atlases.   python villagers_build.py <id> [...] [--out DIR]     (Python 3.11, pip install "bpy>=4.5,<4.6" numpy pillow scipy scikit-image OpenEXR)
Writes villager_<id>.png, merges into villagers_motion.json (same contract as enemies_motion_v3.json), check_<id>.json and sheet_<id>.png."""
import sys, os, json, time, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *; from PIL import Image
NF = 16; CLIPS = 'idle talk move fear'.split()
def feet_drift(m):
    if 'move' not in m.CL: return None
    n = 8; worst = clamp = 0.0; F = feet(m.C)
    for f in range(NF):
        phi, g = facing(f); th = f * 2 * math.pi / NF; u = np.array([math.cos(th), math.sin(th)]); P = {k: [] for k in F}
        for i in range(n):
            p = m.move(i, n, g); p.done(); clamp = max(clamp, p.clamped)
            for k, (b, q) in F.items(): w = p.pt(b, q); P[k].append(np.array(project((w[0], w[1], 0), phi)) + m.STRIDE * i / n * u)
        pl = planted(m.DUTY)
        for k, l in P.items():
            for i in range(n):
                if pl(k, i / n) and pl(k, ((i + 1) % n) / n): worst = max(worst, float(np.linalg.norm(l[(i + 1) % n] + (m.STRIDE * u if i == n - 1 else 0) - l[i])))
    return dict(max_planted_drift_px=round(worst, 3), ik_overreach_px=round(float(clamp), 3))
def build(name, out):
    t0 = time.time(); m = make(name); st = Stage(m.C, m.TILE, range(NF), m.ANCHOR); px = Pixeler(m.C); ims = {}; border = 0; ax, ay = m.TILE / 2, st.anchor; clamp = {}; clips = [c for c in CLIPS if c in m.CL]
    for cl in clips:
        n, loop = m.CL[cl]; raw = []
        for i in range(n):
            ps = [getattr(m, cl)(i, n, facing(f)[1]) for f in range(NF)]; [p.done() for p in ps]; clamp[cl] = max(clamp.get(cl, 0), max(p.clamped for p in ps)); raw.append([px.reduce(t) for t in st.render([p.D for p in ps])])
        for f in range(NF):
            prev = None
            if loop:
                for rd in raw[-3:]: _, prev = px.finish(rd[f], prev)
            for i, rd in enumerate(raw):
                im, prev = px.finish(rd[f], prev); ims[cl, f, i] = im; border += bool(im[0].any() or im[-1].any() or im[:, 0].any() or im[:, -1].any())
    cells, uniq, sizes, crops = {}, {}, [], []
    for k, im in ims.items():
        ys, xs = np.nonzero(im); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; c = im[y0:y1, x0:x1]; h = (c.shape, c.tobytes())
        if h not in uniq: uniq[h] = len(crops); crops.append(c); sizes.append((x1 - x0, y1 - y0))
        cells[k] = (uniq[h], int(x0 - ax), int(y0 - ay))
    pos, W, H = pack(sizes); A = np.zeros((H, W), np.uint8)
    for c, (x, y) in zip(crops, pos): A[y:y + c.shape[0], x:x + c.shape[1]] = c
    pal = np.zeros((256, 4), np.uint8); pal[1:len(px.pal)] = [(*c, 255) for c in px.pal[1:]]; rgba = pal[A]; page = f'villager_{name}.png'; Image.fromarray(rgba).save(f'{out}/{page}', optimize=True)
    e = {'page': page, 'height': int(max(sizes[cells['idle', f, 0][0]][1] for f in (0, 4, 8, 12))), 'clips': {}}
    for cl in clips:
        n, loop = m.CL[cl]; d = {'frames': n, 'loop': loop}
        if cl == 'move': d['stride'] = m.STRIDE
        d['cells'] = [[[int(v) for v in (*pos[cells[cl, f, i][0]], *sizes[cells[cl, f, i][0]], *cells[cl, f, i][1:])] for i in range(n)] for f in range(NF)]; e['clips'][cl] = d
    lk = open(f'{out}/.lock', 'w'); fcntl.flock(lk, fcntl.LOCK_EX); jp = f'{out}/villagers_motion.json'; J = json.load(open(jp)) if os.path.exists(jp) else {'version': 3, 'facings': NF, 'enemies': {}}
    J['enemies'][name] = e; J['enemies'] = {k: J['enemies'][k] for k in ORDER if k in J['enemies']}; open(jp + '.tmp', 'w').write(json.dumps(J, separators=(',', ':'))); os.replace(jp + '.tmp', jp); fcntl.flock(lk, fcntl.LOCK_UN)
    hs = [sizes[cells[cl, f, i][0]][1] for cl, f, i in cells if cl == 'idle']; ck = dict(id=name, atlas=[W, H], bytes=os.path.getsize(f'{out}/{page}'), cells=len(ims), unique=len(crops), colours=len(np.unique(rgba[rgba[..., 3] > 0], axis=0)), touching_tile_border=border, idle_height=[min(hs), max(hs)], height=e['height'], arm_ik_short_px={k: round(float(v), 2) for k, v in clamp.items()}, feet=feet_drift(m), mesh=st.info, seconds=round(time.time() - t0, 1)); open(f'{out}/check_{name}.json', 'w').write(json.dumps(ck, default=int)); print(json.dumps(ck, default=int)); sheet(name, out)
def sheet(name, out):
    """contact sheet decoded back from atlas + JSON: rows = 8 facings per clip"""
    J = json.load(open(f'{out}/villagers_motion.json'))['enemies'][name]; A = Image.open(f'{out}/{J["page"]}'); C = J['clips']; al = [c for d in C.values() for f in d['cells'] for c in f]; x0, y0 = min(c[4] for c in al), min(c[5] for c in al); w, h = max(c[4] + c[2] for c in al) - x0 + 2, max(c[5] + c[3] for c in al) - y0 + 2; F = range(0, 16, 2)
    im = Image.new('RGBA', (w * max(d['frames'] for d in C.values()), h * 8 * len(C)), (74, 64, 56, 255)); r = 0
    for d in C.values():
        for f in F:
            for i, c in enumerate(d['cells'][f]): im.alpha_composite(A.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])), (i * w + c[4] - x0, r * h + c[5] - y0))
            r += 1
    im.convert('RGB').quantize(64, dither=0).save(f'{out}/sheet_{name}.png', optimize=True)
if __name__ == '__main__':
    a = sys.argv[1:]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    if '--out' in a: i = a.index('--out'); out = a[i + 1]; del a[i:i + 2]
    os.makedirs(out, exist_ok=True)
    for n in a or ORDER: build(n, out)
