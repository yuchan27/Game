"""quick sprite check: look.py <id> <clip:frames|...> <facings> [scale]"""
import sys, time; from cast import *; from PIL import Image
OUT = os.environ.get('OUT', '.')
def look(name, sel, facs, scale=3):
    t0 = time.time(); m = make(name); t1 = time.time(); st = Stage(m.C, m.TILE, facs, m.ANCHOR); px = Pixeler(m.C); rows = []; g = st.anchor
    for cl, frs in sel:
        n, loop = m.CL[cl]; prev = {f: None for f in facs}; col = {f: [] for f in facs}
        for i in frs:
            ps = [getattr(m, cl)(i, n, facing(f)[1]) for f in facs]; [p.done() for p in ps]; cm = max(p.clamped for p in ps)
            if cm > .5: print(name, cl, i, 'IK short %.1f' % cm)
            for f, t in zip(facs, st.render([p.D for p in ps])): im, prev[f] = px.frame(t, prev[f]); col[f].append(im)
        rows += [np.hstack(sum((col[f] for f in facs), []))] if len(frs) == 1 else [np.hstack(col[f]) for f in facs]
    w = max(r.shape[1] for r in rows); a = np.vstack([np.pad(r, ((0, 0), (0, w - r.shape[1]))) for r in rows]); pal = np.array([(74, 64, 56)] + px.pal[1:], np.uint8)
    T = m.TILE; hs = [int(np.ptp(np.nonzero(r[:, k * T:(k + 1) * T].any(1))[0]) + 1) for r in rows[:1] for k in range(len(facs))]; im = pal[a]
    lo, hi_ = 10, 134; im = np.vstack([im[k * T + lo:k * T + hi_] for k in range(len(rows))]); im = Image.fromarray(im); im.resize((im.width * scale, im.height * scale), 0).save(f'{OUT}/look_{name}.png'); print(name, im.size, 'heights', hs, 'colours', len(px.pal) - 1, 'mesh', st.info, 'model %.1fs total %.1fs' % (t1 - t0, time.time() - t0))
if __name__ == '__main__': look(sys.argv[1], [(a.split(':')[0], [int(x) for x in a.split(':')[1].split(',')]) for a in sys.argv[2].split('|')], [int(x) for x in sys.argv[3].split(',')], int(sys.argv[4]) if len(sys.argv) > 4 else 3)
