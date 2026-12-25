"""Builds assets/sprites/npcs/motion_v3: villagers_motion.json, one atlas and one portrait per person.
python build.py OUT_DIR [id ...]     needs Python 3.11 with bpy 4.5, numpy, pillow, scikit-image, OpenEXR"""
import sys, os, json, time
from folk import *
from PIL import Image
NF = 16; TILE = 132; ANCHOR = 106
WORKERS = ('well_worker_a', 'well_worker_b'); LIFT = math.radians(-20)

class PeopleStage(Stage):
    def __init__(s, c, tile, fac, zoom, anchor=ANCHOR, lean=0.0):
        super().__init__(c, tile, fac, anchor / tile); L = m4(rot(math.degrees(lean)), V(0, 0, 0)); Z = np.diag([zoom, zoom, zoom, 1.])
        for i, (f, ao) in enumerate(zip(s.fac, s.arms)):
            pos = CAM_R * ((i % s.cols + .5) * tile) - CAM_U * ((i // s.cols) * tile + anchor); ao.matrix_world = Matrix((m4(np.eye(3), pos) @ L @ m4(rot(rz=math.degrees(-facing(f)[0])), V(0, 0, 0)) @ Z).tolist())

def portrait(c, n, px):
    """head and shoulders, leaned back so the high camera meets the eyes"""
    keep = c.BASE; c.BASE = {**keep, 'hp': min(0, keep.get('hp', 0)), 'np': min(0, keep.get('np', 0))}; p = clip_pose(c, 'idle', 0, 1.0); c.BASE = keep; p.done(); z = 2.6; fc = getattr(c, 'portrait', 3); phi = facing(fc)[0]; h = p.pt('head', HC + V(0, 0, -5)) * z
    w = rot(math.degrees(LIFT)) @ rot(rz=math.degrees(-phi)) @ h; st = PeopleStage(c, 98, [fc], z, anchor=42 + float(w @ CAM_U), lean=LIFT); st.sc.camera.location = Matrix.Translation((float(w @ CAM_R), 0, 0)) @ st.sc.camera.location
    q = px.finish(px.reduce(st.render([p.D])[0]))[0]; pal = np.zeros((256, 4), np.uint8); pal[1:len(px.pal)] = [(*k, 255) for k in px.pal[1:]]; return pal[q][:, 18:80]            # 62x98, drawn at exactly twice the size in the dialogue frame

def clip_pose(c, clip, t, g):
    w = 2 * math.pi * t; b = math.sin(w); I = c.idle; mv = lambda k, d: (*(np.array(I[k][:3], float) + V(*d)), *I[k][3:]); H = {k: mv(k, (0, 0, .7 * b)) if len(I[k]) == 3 else I[k] for k in I}
    q = dict(cp=1.1 * b, hp=-1.0 * b, bz=-.35 + .35 * b, sk2r=.8 * b, ck2p=.8 * math.sin(w - .8), tl1p=1.5 * b)
    if clip == 'idle':
        q.update(hy=9 * math.sin(w) * (.5 + .5 * math.cos(w * .5) ** 2), by=.6 * math.sin(w), lfy=0)
        if c.name == 'guild_clerk': H['r'] = mv('r', (.8 * math.sin(3 * w), 1.6 * math.sin(2 * w), .3 * abs(math.sin(3 * w))))
    elif clip == 'talk':
        q.update(hp=3.4 * math.sin(2 * w) - 2, hy=5 * b, hr=2.5 * math.sin(w + .6), cp=1.5 * b, cy=3 * b)
        k = (.5 - .5 * math.cos(w)) ** .8
        for s, (a, e) in c.say.items(): A, E = V(*a), V(*e); o = V(*I[s][:3]); m = A + (E - A) * (.5 + .5 * math.sin(3 * w)); H[s] = tuple(o + (m - o) * min(1, k * 1.35))
    elif clip == 'fear':
        k = 1 - (1 - min(1, t * 1.34)) ** 2; q = dict(cp=16 * k, sp=12 * k, bz=-7 * k, bx=-3 * k, hp=8 * k, np=6 * k, lfx=3 * k, rfx=-5 * k, rfm=10 * k, cy=6 * k); H = {}
        for s, y in SIDES: o = V(*I[s][:3]); H[s] = tuple(o + (V(9, 5.5 * y, 84) - o) * k) if s != getattr(c, 'STAFF', '') else tuple(o + (V(6, 13 * y, 58) - o) * k)
    elif clip == 'move':
        f = walk_feet(t, g, STRIDE, DUTY, 5, heel=24, toe=12); s = math.sin(w + .4); q = dict(f, bz=-2.2 - 1.1 * math.cos(2 * w + .6), by=-1.6 * math.cos(w - .6), roll=1.4 * math.cos(w - .6), bp=3, py=-6 * s, cy=9 * s, sy=2 * s, hy=-5 * s, sk2p=4 * math.sin(2 * w), sk1p=1.5 * math.sin(2 * w + 1), tl1p=6 * math.sin(2 * w))
        for k, y in SIDES:
            if len(I[k]) == 3: a = -s * y; H[k] = mv(k, (7 * a, 0, 2 + 1.6 * a)) if k != getattr(c, 'STAFF', '') else mv(k, (2.4 * a, 0, .6))
    return pose(c, q, H, getattr(c, 'item', None), getattr(c, 'STAFF', None))

CLIPS = dict(idle=(10, True), talk=(12, True), fear=(4, False), move=(12, True))
def portraits(out):
    from people import PEOPLE
    for n in PEOPLE:
        if n not in WORKERS: c = PEOPLE[n](); Image.fromarray(portrait(c, n, Pixeler(c))).save(f'{out}/portrait_{n}.png', optimize=True)

def build(n, out):
    from people import PEOPLE, SCALE
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time(); c = PEOPLE[n](); st = PeopleStage(c, TILE, range(NF), SCALE[n]); px = Pixeler(c); ims = {}; border = 0; clamp = 0; use = [k for k in CLIPS if (k in ('idle', 'talk') if n not in WORKERS else k != 'talk')]
    with ThreadPoolExecutor(4) as pool:
        for cl in use:
            N, loop = CLIPS[cl]; raw = []
            for i in range(N):
                ps = [clip_pose(c, cl, i / N if loop else (i + 1) / N, facing(f)[1]) for f in range(NF)]; [p.done() for p in ps]; clamp = max(clamp, *(p.clamped for p in ps)); raw.append(list(pool.map(px.reduce, st.render([p.D for p in ps]))))
            for f in range(NF):
                prev = None
                for rd in raw[-3:] if loop else (): _, prev = px.finish(rd[f], prev)
                for i, rd in enumerate(raw): im, prev = px.finish(rd[f], prev); ims[cl, f, i] = im; border += bool(im[0].any() or im[-1].any() or im[:, 0].any() or im[:, -1].any())
    cells, uniq, sizes, crops = {}, {}, [], []
    for k, im in ims.items():
        ys, xs = np.nonzero(im); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; q = im[y0:y1, x0:x1]; h = (q.shape, q.tobytes())
        if h not in uniq: uniq[h] = len(crops); crops.append(q); sizes.append((x1 - x0, y1 - y0))
        cells[k] = (uniq[h], int(x0 - TILE / 2), int(y0 - ANCHOR))
    pos, W, H = pack(sizes); atlas = np.zeros((H, W), np.uint8)
    for q, (x, y) in zip(crops, pos): atlas[y:y + q.shape[0], x:x + q.shape[1]] = q
    pal = np.zeros((256, 4), np.uint8); pal[1:len(px.pal)] = [(*k, 255) for k in px.pal[1:]]; Image.fromarray(pal[atlas]).save(f'{out}/villager_{n}.png', optimize=True)
    e = dict(page=f'villager_{n}.png', height=int(max(sizes[cells['idle', f, 0][0]][1] for f in (0, 4, 8, 12))), clips={})
    for cl in use:
        N, loop = CLIPS[cl]; e['clips'][cl] = d = dict(frames=N, loop=loop)
        if cl == 'move': d['stride'] = round(STRIDE * SCALE[n], 1)
        d['cells'] = [[[int(v) for v in (*pos[cells[cl, f, i][0]], *sizes[cells[cl, f, i][0]], *cells[cl, f, i][1:])] for i in range(N)] for f in range(NF)]
    json.dump(e, open(f'{out}/{n}.part.json', 'w'))
    if n not in WORKERS: Image.fromarray(portrait(c, n, px)).save(f'{out}/portrait_{n}.png', optimize=True)
    print(json.dumps(dict(id=n, atlas=[W, H], cells=len(ims), unique=len(crops), colours=len(px.pal) - 1, touching_border=border, arm_overreach=round(float(clamp), 2), height=e['height'], seconds=round(time.time() - t0))), flush=True); return n

if __name__ == '__main__':
    from people import PEOPLE
    import subprocess
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True); ids = sys.argv[2:] or list(PEOPLE)
    if ids == ['portraits']: portraits(out)
    elif len(ids) == 1: build(ids[0], out)
    else:
        run, left = [], list(ids)                 # one Blender per person, four at a time
        while left or run:
            while left and len(run) < 4: run.append(subprocess.Popen([sys.executable, os.path.abspath(__file__), out, left.pop(0)]))
            assert run.pop(0).wait() == 0
        parts = {n: json.load(open(f'{out}/{n}.part.json')) for n in PEOPLE}
        json.dump(dict(version=3, facings=NF, enemies=parts), open(f'{out}/villagers_motion.json', 'w', newline='\n'), separators=(',', ':'))
