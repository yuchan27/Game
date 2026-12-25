"""The iron beast of the south road: a plated refugee wagon with a beast's head for a ram, dead for twenty-one years.
python iron_beast.py OUT.png [scale]      draws one transparent picture at 1 unit = `scale` px"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage import *
IRONS = '0f0908 1d110d 311d15 48291b 613724 7b4a30 976547'
M = dict(plate=Mat(IRONS, noise=(9, .10), alt=('0d0b0b 191615 282423 3a3532 504a45 6a625b 877e74', 11, .60), spec=.10, edge=.13, crease=.7), dark=Mat('080606 120c0a 1e1511 2c2019', noise=(6, .05), crease=.8), wood=Mat('150d09 291a11 402a1b 5b3d28 785439 96704f', noise=(5, .12), edge=.10, crease=.6),
         bronze=Mat('1a120a 33240f 513a1a 735527 957439 b39352', noise=(5, .10), alt=('0f1a16 1c3028 2f4c40 466a5a 628a78', 12, .62), spec=.2, edge=.15, crease=.6), cloth=Mat('1e1412 3a2420 5a3832 7a5148 9a7264', noise=(7, .10), crease=.6), bone=Mat('4a4032 82745c b8a888 dccfae', noise=(5, .06), crease=.6), grass=Mat('241c0e 45361a 6c572a 8f773c', noise=None, lines=False), soil=Mat('0f0b09 1c1410 2c201a 3d2e25', noise=(6, .12), lines=False))

def wheel(c, ctr, R, tilt=0, spokes=8, gone=(), turn=0.0):
    ctr = V(*ctr); Q = rot(rx=tilt); f = lambda a, r, y=0: ctr + Q @ V(math.cos(a) * r, y, math.sin(a) * r); N = 40
    c.tube([f(i * 2 * math.pi / N, R) for i in range(N + 1)], [2.7, 2.7], 'b', 'wood', n=N * 2, seg=7, cap=False, flat=1.3); c.tube([f(i * 2 * math.pi / N, R + 2.4) for i in range(N + 1)], [1.2, 1.2], 'b', 'plate', n=N * 2, seg=6, cap=False, flat=2.6)
    for i in range(spokes):
        a = turn + i * 2 * math.pi / spokes; e = .45 if i in gone else 1; c.tube([f(a, 3), f(a, R * e)], [1.9, 1.5], 'b', 'wood', n=4, seg=6)
    c.lathe('b', ctr + Q @ V(0, -4.4, 0), ctr + Q @ V(0, 5.4, 0), [(0, 4.6), (.8, 5.2, 'plate'), (1, 3.2, 'bronze', .1)], 'wood', seg=14)

def build_beast():
    c = Creature('iron_beast', M); c.colours = 64; c.bone('b', None, (0, 0, 0)); rs = np.random.RandomState(5)
    L, W, F, H = 104, 36, 27, 74                      # half length, half width, floor, wall top; the head points along +X
    for y in (-20, 20): c.rbox('b', (0, y, F - 5), (L + 4, 4, 4), 'wood', e=.2)
    c.rbox('b', (0, 0, F), (L, W, 3), 'wood', e=.12); c.rbox('b', (0, 0, 7), (L - 12, W - 8, 6), 'soil', e=.5)
    c.rbox('b', (-2, 0, 48), (L - 7, W - 5, 19), 'dark', e=.15)
    # overlapping hull plates; some have slipped, two have fallen and show the ribs
    for s in (-1, 1):
        for i in range(8):
            x = -L + 13 + i * 26; missing = (s < 0 and i in (3,)) or (s > 0 and i in (1, 5))
            if missing: [c.tube([(x + d, s * (W - 1), F), (x + d, s * (W + 1), 50), (x + d, s * (W - 5), H)], [1.6, 1.6], 'b', 'wood', n=8, seg=6) for d in (-7, 6)]; continue
            slip = float(rs.uniform(-3, 2)); lean = float(rs.uniform(-.05, .05)); c.plate('b', (x, s * (W + 1.6 + i % 2), 51 + slip), (lean, s, .10), (lean * 2, 0, 1), 29, 48, th=2.2, rv=90, mat='plate', rim=.14, tone=float(rs.uniform(-.06, .05)), rivets=[(u, v) for u in (-.86, .86) for v in (.08, .36, .64, .92)], rmat='plate')
            if i % 2 == 0: c.rbox('b', (x, s * (W + 3.6), 62 + slip), (7.5, 1.2, 2.4), 'dark', e=.2)       # arrow slit
        c.tube([(-L, s * (W + 3), H + 1), (0, s * (W + 4), H), (L - 2, s * (W + 2), H + 3)], [2.6, 2.6], 'b', 'plate', n=30, seg=7, tone=.05); c.tube([(-L, s * (W + 3), F + 1), (L, s * (W + 3), F + 1)], [2.8, 2.8], 'b', 'plate', n=20, seg=7)
    # roof ribs like a spine; cloth and plates still hang on half of them
    for i in range(9):
        x = -L + 8 + i * 24.5; top = H + 25 - (9 if i in (4, 5) else 0); broken = i in (4,)
        pts = [(x, W + 1, H), (x, W - 4, H + 14), (x, W * .55, top - 3), (x, 0, top + 2), (x, -W * .55, top - 3), (x, -W + 4, H + 14), (x, -W - 1, H)]
        c.tube(pts[:3] if broken else pts, [2.3, 2.3], 'b', 'plate', n=8 if broken else 26, seg=7, tone=.04)
        if not broken: c.spike('b', (x, 0, top + 1), (x - 6, 0, top + 14), 3.4, 'plate')
    for i, (x, a0, a1) in enumerate(((-84, .1, 3.0), (-60, .1, 2.9), (-36, 1.5, 3.05), (40, .1, 1.7), (64, .1, 3.0), (88, .1, 3.0))):
        vs, f, n = [], [], 16
        for j, a in enumerate(np.linspace(a0, a1, n)):
            for k in (-13, 13): vs.append((x + k + rs.uniform(-1.5, 1.5), math.cos(a) * (W + 1), H - 1 + math.sin(a) * (24 + rs.uniform(-1, 1))))
            if j: q = 2 * j; f.append((q - 2, q, q + 1, q - 1))
        c.add(vs, f, 'b', 'plate' if i % 2 else 'cloth', np.repeat(rs.uniform(-.08, .06, n), 2))
    c.cloth(['b'], [(-22, -W - 3, H + 3), (4, -W - 4, H + 1), (16, -W - 3, H + 2)], (0, -.12, -1), 40, 'cloth', rag=.5, seed=4, nv=12)
    # beast head: iron skull, open jaw, bronze horns, dead lamp eyes
    h = V(L + 22, 0, 57); c.flesh([('b', 'E', h, (26, 27, 24)), ('b', 'E', h + V(25, 0, -7), (24, 18, 14)), ('b', 'E', h + V(44, 0, -7), (9, 14, 10)), ('b', h + V(-24, 0, -4), h, 31, 27)], 'plate', k=5, vox=2.0, carve=[('b', 'E', h + V(34, 0, -23), (31, 13, 9))])
    c.flesh([('b', h + V(2, 16, -27), h + V(40, 9, -31), 5.5, 4.6), ('b', h + V(2, -16, -27), h + V(40, -9, -31), 5.5, 4.6), ('b', h + V(40, 9, -31), h + V(40, -9, -31), 5, 5)], 'plate', k=3, vox=1.6)
    for s in (1, -1):
        c.ball('b', h + V(15, 20.5 * s, 6), (6.5, 4, 5.6), 'dark'); c.tube([h + V(4, 23 * s, 13), h + V(16, 24.5 * s, 14), h + V(25, 19 * s, 8)], [3, 3.4, 2], 'b', 'plate', n=12, seg=7, tone=.08)
        c.horn('b', [h + V(-6, 20 * s, 14), h + V(-14, 38 * s, 30), h + V(-2, 47 * s, 48), h + V(16, 44 * s, 58)] if s > 0 else [h + V(-6, 20 * s, 14), h + V(-14, 37 * s, 28), h + V(-8, 43 * s, 37)], 7.5, 1.2 if s > 0 else 4.6, 'bronze', bands=9); c.ball('b', h + V(50, 6 * s, -4), 2.6, 'dark')
        for i in range(5): c.spike('b', h + V(16 + i * 7.5, (14.5 - i * 1.2) * s, -14), h + V(17 + i * 7.5, (14 - i * 1.2) * s, -23), 2.4, 'bone'); c.spike('b', h + V(14 + i * 7, (13.6 - i) * s, -27), h + V(15 + i * 7, (13.4 - i) * s, -20), 2.1, 'bone')
    for i in range(5): c.plate('b', h + V(-22 + i * 9, 0, 23 - abs(i - 1) * 1.6), (.05 * i, 0, 1), (1, 0, 0), 26 - i * 2, 11, ru=20, th=2, mat='plate', tone=.05 * (i % 2))
    # wheels, a broken axle, a chest whose lid is open
    wheel(c, (-68, -W - 10, 24), 24, 4, gone=(1,)); wheel(c, (62, -W - 10, 21), 24, -9, gone=(5, 6), turn=.3); wheel(c, (-68, W + 10, 24), 24, -4); c.tube([(62, W, 16), (62, W + 20, 9)], [3.4, 3.2], 'b', 'wood', n=6, seg=8); wheel(c, (24, -W - 40, 5), 23, 84, gone=(2, 3), turn=.5)
    c.rbox('b', (-24, -W - 27, 9), (13, 8, 8), 'wood', e=.2); c.rbox('b', (-24, -W - 16, 21), (13, 2, 8), 'wood', R=rot(rx=-20), e=.2); [c.rbox('b', (-24 + d, -W - 27, 9), (1.4, 8.6, 8.6), 'plate', e=.2) for d in (-9, 9)]; c.rbox('b', (-24, -W - 27, 17), (10, 5.5, 1.2), 'bone', e=.3)
    for i in range(3): c.plate('b', (-46 + i * 47, -W - 24 - 9 * (i % 2), 3), (rs.uniform(-.2, .2), -.15, 1), (rs.uniform(-1, 1), 1, 0), 24, 34, th=2, mat='plate', rivets=[(u, v) for u in (-.8, .8) for v in (.1, .9)]) if i != 1 else None
    for i in range(46):
        a = rs.uniform(0, 6.28); p = V(math.cos(a) * (L + rs.uniform(-4, 22)), math.sin(a) * (W + rs.uniform(8, 24)), 0)
        for k in range(4): q = p + V(rs.uniform(-4, 4), rs.uniform(-4, 4), 0); c.tube([q, q + V(rs.uniform(-2, 2), rs.uniform(-2, 2), 6), q + V(rs.uniform(-6, 6), rs.uniform(-5, 5), rs.uniform(9, 15))], [.9, .7, .3], 'b', 'grass', n=5, seg=4)
    for i in range(34): a = rs.uniform(0, 6.28); c.ball('b', (math.cos(a) * (L + rs.uniform(-10, 20)), math.sin(a) * (W + rs.uniform(2, 22)), 1), (rs.uniform(3, 9), rs.uniform(3, 8), rs.uniform(1.5, 4)), 'soil', nu=8, nv=6)
    return c

if __name__ == '__main__':
    k = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0; c = build_beast(); T = int(460 * k); st = PeopleStage(c, T, [1.18], k, anchor=int(270 * k)); px = Pixeler(c); im = px.finish(px.reduce(st.render([{'b': rot4 if (rot4 := m4(rot(-3, 4, 0), V(0, 0, 0))) is not None else None}])[0]))[0]
    pal = np.zeros((256, 4), np.uint8); pal[1:len(px.pal)] = [(*q, 255) for q in px.pal[1:]]; a = Image.fromarray(pal[im]); box = a.getbbox(); a = a.crop(box); a.save(sys.argv[1], optimize=True); print(a.size, 'ground origin at', T / 2 - box[0], int(270 * k) - box[1], len(px.pal) - 1, 'colours')
