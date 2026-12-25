"""quick look: preview.py <enemy> <clip:frames|...> <facings> [scale]"""
import sys, importlib, time
from enemies_lib import *
from PIL import Image
S = os.environ.get('SCR', '/tmp'); REF = os.environ.get('REF', '1') == '1'
def look(name, sel, facs, scale=4, out=None, bg=(74, 64, 56)):
    m = importlib.import_module('e_' + name); t0 = time.time(); st = Stage(m.C, m.TILE, facs, m.ANCHOR); px = Pixeler(m.C); rows = []; pal = np.array([bg] + px.pal[1:], np.uint8)
    for cl, frs in sel:
        n, loop, fn = m.CLIPS[cl]; prev = {f: None for f in facs}; col = []
        for i in frs:
            ps = []
            for f in facs:
                p = fn(i, n, facing(f)[1]); p.done(); ps.append(p)
                if p.clamped > .3: print(cl, i, 'facing', f, 'IK short by %.1f' % p.clamped)
            for f, t in zip(facs, st.render([p.D for p in ps])):
                im, prev[f] = px.frame(t, prev[f], glow=ps[0].glow); col.append(im)
        rows.append((cl, frs, col))
    # crop every cell to the common box so sheets are readable; append the current in-game art
    ims = []
    for cl, frs, col in rows:
        ys = np.nonzero(np.any([c.any(1) for c in col], 0))[0]; xs = np.nonzero(np.any([c.any(0) for c in col], 0))[0]; q = np.s_[ys[0] - 1:ys[-1] + 2, xs[0] - 1:xs[-1] + 2]
        col = [c[q] for c in col]
        if len(frs) == 1: ims.append(np.hstack(col))
        else: ims += [np.hstack([col[k * len(facs) + fi] for k in range(len(frs))]) for fi in range(len(facs))]
    w = max(i.shape[1] for i in ims); sheet = np.vstack([np.pad(i, ((0, 0), (0, w - i.shape[1]))) for i in ims])
    im = Image.fromarray(pal[sheet]); ref = f'{S}/game_{name}.png'
    if REF and os.path.exists(ref):
        r = Image.open(ref); r = Image.fromarray(np.where((np.array(r) == (96, 88, 80)).all(-1, keepdims=True), np.array(bg, np.uint8), np.array(r))); n = Image.new('RGB', (max(r.width, im.width), im.height + r.height), bg); n.paste(im, (0, 0)); n.paste(r, (0, im.height)); im = n
    im = im.resize((im.width * scale, im.height * scale), 0)
    out = out or f'{S}/prev_{name}.png'; im.save(out); print(out, im.size, 'mesh', st.info, 'colours', len(px.pal) - 1, '%.1fs' % (time.time() - t0))
if __name__ == '__main__':
    sel = []
    for a in sys.argv[2].split('|'):
        c, f = a.split(':'); sel.append((c, [int(x) for x in f.split(',')]))
    look(sys.argv[1], sel, [int(x) for x in sys.argv[3].split(',')], int(sys.argv[4]) if len(sys.argv) > 4 else 4)
