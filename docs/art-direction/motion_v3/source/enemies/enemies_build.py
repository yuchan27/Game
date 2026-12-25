"""Build every enemy sprite atlas.   python enemies_build.py [enemy ...] [--out DIR]
Needs Python 3.11 with: pip install "bpy>=4.5,<4.6" numpy pillow scipy scikit-image OpenEXR
(or run inside Blender 4.5 LTS:  blender -b -P enemies_build.py -- scrap_biter)
Writes enemy_<id>_v3.png, merges into enemies_motion_v3.json, sheet_<id>.png and check_<id>.json."""
import sys, os, json, time, importlib, multiprocessing, fcntl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from enemies_lib import *
from PIL import Image
ORDER = 'scrap_biter rust_brute mech_husk toxic_runner spore_gunner waste_titan rot_wing'.split()
CLIP_ORDER = 'idle move windup attack shoot dash slam hit death'.split()
NF = 16; BG = (74, 64, 56)

def check_feet(m):
    """max on-screen drift (px) of planted feet when the body travels `stride` px per loop along the facing"""
    n, _, fn = m.CLIPS['move']; worst = 0.0; clamp = 0.0; pairs = 0
    if not getattr(m, 'FEET', None): return None
    for f in range(NF):
        phi, g = facing(f); th = f * 2 * math.pi / NF; P = {k: [] for k in m.FEET}
        for i in range(n):
            p = fn(i, n, g); p.done(); clamp = max(clamp, p.clamped)
            for k, (b, q) in m.FEET.items():
                w = p.pt(b, q); s = np.array(project((w[0], w[1], 0), phi)) + m.STRIDE * i / n * np.array([math.cos(th), math.sin(th)]); P[k].append((w[2] - q[2] if not hasattr(m, 'FOOTZ') else w[2] - m.FOOTZ, s))
        for k, l in P.items():
            for i in range(n):
                (z0, a), (z1, b) = l[i], l[(i + 1) % n]
                if i + 1 == n: b = b + m.STRIDE * np.array([math.cos(th), math.sin(th)])
                if m.PLANTED(k, i / n) and m.PLANTED(k, (i + 1) / n): pairs += 1; worst = max(worst, float(np.linalg.norm(b - a)))
    return dict(max_planted_drift_px=round(worst, 3), ik_overreach_px=round(clamp, 3), planted_pairs=pairs)

JOB = None
def _reduce_job(f): px, tiles = JOB; return px.reduce(tiles[f])

def build(name, out):
    global JOB
    t0 = time.time(); m = importlib.import_module('e_' + name); st = Stage(m.C, m.TILE, range(NF), m.ANCHOR); px = Pixeler(m.C)
    clips = [c for c in CLIP_ORDER if c in m.CLIPS]; ims = {}; muz = {}; border = 0
    ax, ay = m.TILE / 2, st.anchor
    for cl in clips:
        n, loop, fn = m.CLIPS[cl]; raw = []
        for i in range(n):
            ps = [fn(i, n, facing(f)[1]) for f in range(NF)]; [p.done() for p in ps]; tiles = st.render([p.D for p in ps]); JOB = (px, tiles)
            with multiprocessing.get_context('fork').Pool(min(4, os.cpu_count() or 1)) as pool: raw.append((pool.map(_reduce_job, range(NF), chunksize=1), ps[0].glow))
            JOB = tiles = None
            for f, p in enumerate(ps):
                if p.muzzle is not None: x, y = project(p.muzzle, facing(f)[0]); muz[cl, f, i] = [int(round(x)), int(round(y))]
        for f in range(NF):
            prev = None
            if loop:                                   # settle the hysteresis once around the loop
                for rd, gl in raw[-3:]: _, prev = px.finish(rd[f], prev, glow=gl)
            for i, (rd, gl) in enumerate(raw):
                im, prev = px.finish(rd[f], prev, glow=gl); ims[cl, f, i] = im
                if im[0].any() or im[-1].any() or im[:, 0].any() or im[:, -1].any(): border += 1
    # trim, dedupe, pack
    cells, uniq, sizes, crops = {}, {}, [], []
    for k, im in ims.items():
        ys, xs = np.nonzero(im); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; c = im[y0:y1, x0:x1]; h = (c.shape, c.tobytes())
        if h not in uniq: uniq[h] = len(crops); crops.append(c); sizes.append((x1 - x0, y1 - y0))
        cells[k] = (uniq[h], int(x0 - ax), int(y0 - ay))
    pos, W, H = pack(sizes); atlas = np.zeros((H, W), np.uint8)
    for c, (x, y) in zip(crops, pos): atlas[y:y + c.shape[0], x:x + c.shape[1]] = c
    pal = np.zeros((256, 4), np.uint8); pal[1:len(px.pal)] = [(*c, 255) for c in px.pal[1:]]; rgba = pal[atlas]
    Image.fromarray(rgba).save(f'{out}/enemy_{name}_v3.png', optimize=True)
    # body height on screen: idle, facing the viewer
    e = {'page': f'enemy_{name}_v3.png', 'height': int(max(sizes[cells['idle', f, 0][0]][1] for f in (0, 4, 8, 12))), 'clips': {}}
    for cl in clips:
        n, loop, _ = m.CLIPS[cl]; d = {'frames': n, 'loop': loop}
        if cl == 'move': d['stride'] = m.STRIDE
        if cl == 'dash' and hasattr(m, 'DASH_STRIDE'): d['stride'] = m.DASH_STRIDE
        d['cells'] = [[[*pos[cells[cl, f, i][0]], *sizes[cells[cl, f, i][0]], cells[cl, f, i][1], cells[cl, f, i][2], *(muz[cl, f, i] if cl == 'shoot' else [])] for i in range(n)] for f in range(NF)]
        for a in d['cells']:
            for b in a: b[:] = [int(v) for v in b]
        e['clips'][cl] = d
    lk = open(f'{out}/.lock', 'w'); fcntl.flock(lk, fcntl.LOCK_EX)      # parallel builds share the JSON
    jp = f'{out}/enemies_motion_v3.json'; J = json.load(open(jp)) if os.path.exists(jp) else {'version': 3, 'facings': NF, 'enemies': {}}
    J['enemies'][name] = e; J['enemies'] = {k: J['enemies'][k] for k in ORDER if k in J['enemies']}; open(jp + '.tmp', 'w').write(json.dumps(J, separators=(',', ':'))); os.replace(jp + '.tmp', jp); fcntl.flock(lk, fcntl.LOCK_UN)
    used = len(np.unique(rgba[rgba[..., 3] > 0], axis=0)); al = np.unique(rgba[..., 3]).tolist()
    ck = dict(enemy=name, atlas=[W, H], cells=len(ims), unique=len(crops), colours=used, alpha=al, cells_touching_tile_border=border, feet=check_feet(m), mesh=st.info, bones=len(m.C.order), max_cell=[max(s[0] for s in sizes), max(s[1] for s in sizes)], idle_height=e['height'], seconds=round(time.time() - t0, 1))
    js = json.dumps(ck, default=int); open(f'{out}/check_{name}.json', 'w').write(js); print(js); sheet(name, out)

def sheet(name, out, scale=2):
    """contact sheet: rows = clips at 8 facings; decoded back from the atlas + JSON, so it also proves the contract"""
    J = json.load(open(f'{out}/enemies_motion_v3.json'))['enemies'][name]; A = Image.open(f'{out}/{J["page"]}').convert('RGBA'); C = J['clips']
    al = [c for d in C.values() for f in d['cells'] for c in f]; x0 = min(c[4] for c in al); y0 = min(c[5] for c in al); w = max(c[4] + c[2] for c in al) - x0 + 2; h = max(c[5] + c[3] for c in al) - y0 + 2
    F = [0, 2, 4, 6, 8, 10, 12, 14]; rows = sum(1 for d in C.values()); nmax = max(d['frames'] for d in C.values())
    im = Image.new('RGBA', (w * nmax, h * len(F) * rows), (*BG, 255)); r = 0
    for cl, d in C.items():
        for f in F:
            for i, c in enumerate(d['cells'][f]): im.alpha_composite(A.crop((c[0], c[1], c[0] + c[2], c[1] + c[3])), (i * w + c[4] - x0, r * h + c[5] - y0))
            r += 1
    im.convert('RGB').quantize(64, dither=0).save(f'{out}/sheet_{name}.png', optimize=True)

if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]; out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    if '--out' in a: i = a.index('--out'); out = a[i + 1]; del a[i:i + 2]
    os.makedirs(out, exist_ok=True)
    for n in (a or ORDER): build(n, out)
