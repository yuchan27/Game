from biped import *
NAME = 'toxic_runner'; TILE = 160; ANCHOR = .64; STRIDE = 60; DUTY = .36; DASH_STRIDE = 60
MATS = dict(
    skin=Mat('1f1d10 3d3a1f 5e5a30 838048 a8a565 cfca92', noise=(2.0, .09), edge=.12, bias=-.09),
    sac=Mat('4c6908 7fa012 bfd82a f0ff8a', glow=True, prio=2.2, off='3d3a1f'),
    claw=Mat('241409 4a2c17 744926 a3733f', noise=(2, .05), edge=.12, prio=1.35, bias=.02),
    pants=Mat('150e08 2e2012 4a3520 674b2d', noise=(2.2, .09), edge=.12, bias=.02, crease=.6),
    wrap=Mat('2e2012 5a4a2c 85703f ab9862', noise=(1.4, .14), edge=.08, bias=.0),
    hole=Mat('0f0d07 1f1d10', noise=None, lines=False), maw=Mat('2a100c 5a2018 8a3a28', noise=(1.5, .1), prio=1.3),
)
J = dict(root=(-3, 0, 35), chest=(-1, 0, 47), neck=(9, 0, 59), head=(14, 0, 61), jaw=(15.5, 0, 59), hip=(-2, 5.5, 34), knee=(5, 8, 20), ankle=(-4, 8.5, 8), ball=(1.5, 9.5, 2), toe=(7, 10.5, 1.4),
         shoulder=(4, 10.5, 56), elbow=(1.5, 16, 41), wrist=(8, 17.5, 28), hand=(10.5, 17.5, 23), chains=dict(cf=('pelvis', [(4.5, 0, 35), (6, 0, 28), (6, 0, 21)]), cb=('pelvis', [(-8, 0, 36), (-10, 0, 27), (-10, 0, 17)])))
def build():
    c = Creature(NAME, MATS); skeleton(c, J); B = c.bones
    # emaciated hunched torso with carved ribs
    pr = [('pelvis', 'E', (-3, 0, 36), (5, 6.6, 4.4)), ('spine', (-3.5, 0, 38), (-2, 0, 46), 4.2, 5.4), ('chest', 'E', (1.5, 0, 52), (7.2, 8.4, 8.6), 28), ('chest', (3, 0, 57), (10, 0, 60), 4.6, 3.4), ('neck', (8, 0, 59.5), (14, 0, 61), 3.0, 2.7)]
    for s in (1, -1): pr += [('chest', (2, 3 * s, 59.5), (4, 9.5 * s, 57), 2.6, 2.8), ('chest', (6.5, 2 * s, 57.5), (6.5, 8 * s, 57.6), 1.3, 1.4)]
    cv = []
    for i in range(5):
        z = 55.5 - i * 2.9; x = 8.6 - i * 1.5
        for s in (1, -1): cv += [('chest', (x + .6, 1.8 * s, z - .4), (x - 3.5, 8.4 * s, z + 1.2), 1.15, 1.1), ('chest', (x - 3.5, 8.8 * s, z + 1.2), (x - 11.3, 3 * s, z + 3), 1.1, 1.0)]
    c.flesh(pr, 'skin', k=.8, vox=.85, carve=cv, tone=lambda v: .10 * np.sin((v[:, 2] - .15 * v[:, 0]) * 2.17) * (np.abs(v[:, 1]) > 1.5) * (v[:, 2] < 57) * (v[:, 2] > 43) + .05 * np.clip((v[:, 2] - 48) / 8, -1, 1))
    for i, (x, z) in enumerate([(-8.6, 40), (-8.2, 43), (-7.6, 46), (-6.6, 49), (-5.4, 52)]): c.spike('chest' if z > 44 else 'spine', (x + 1.6, 0, z), (x - 1.6, 0, z + 1.4), 1.5, 'skin', tone=.10)
    # glowing toxic sacs down the spine
    for x, y, z, r in [(1.0, 0, 62.4, 3.5), (-4.8, .5, 57.8, 3.1), (-8.0, -.3, 51.8, 2.3), (-9.2, .2, 46.8, 1.5), (-1.6, 5.4, 60.0, 1.5), (-2.6, -5.0, 58.8, 1.6), (-6.4, 4.4, 53.6, 1.1)]:
        c.ball('chest', (x, y, z), r, 'sac', nu=12, nv=9, tone=-.30); c.lathe('chest', V(x, y, z) - unit(V(x - 3, y, z - 52)) * r * .95, V(x, y, z) - unit(V(x - 3, y, z - 52)) * r * .35, [(0, r * 1.15), (1, r * 1.05)], 'skin', seg=10, tone=.05)
    # skull head: big cranium, deep sockets, ragged jaw
    i0 = len(c.V)
    c.flesh([('head', 'E', (15.5, 0, 66), (6.4, 5.7, 5.9)), ('head', (18.6, -2.6, 63), (18.6, 2.6, 63), 2.4, 2.4), ('head', (20, 0, 61.4), (20.6, 0, 60), 2.0, 1.6), ('head', (20.2, -2.8, 65.8), (20.2, 2.8, 65.8), 1.2, 1.2)], 'skin', k=.6, vox=.75,
            carve=[('head', 'E', (21.2, 2.7, 64.1), (2.2, 1.8, 1.7)), ('head', 'E', (21.2, -2.7, 64.1), (2.2, 1.8, 1.7)), ('head', (22.8, 0, 62.4), (22.4, 0, 61.6), .7, .8)], tone=lambda v: .10 + .07 * np.clip((v[:, 2] - 65) / 5, -1, 1))
    for s in (1, -1): c.ball('head', (19.6, 2.7 * s, 64.1), (1.9, 2.0, 1.8), 'hole'); c.spike('head', (14.5, 5.2 * s, 63.8), (12.4, 7.0 * s, 64.4), 1.3, 'skin', flat=.5)
    c.flesh([('jaw', (15.5, 3, 60), (20.4, 1.5, 57.8), 1.1, .9), ('jaw', (15.5, -3, 60), (20.4, -1.5, 57.8), 1.1, .9), ('jaw', (20.4, -1.5, 57.8), (20.4, 1.5, 57.8), .9, .9)], 'skin', k=.5, vox=.7, tone=lambda v: .06)
    c.flesh([('head', (15, 0, 60.6), (20, 0, 59.8), 2.2, 1.5)], 'maw', k=.4, vox=.8)
    for i, y in enumerate((-2.2, -1.1, 0, 1.1, 2.2)): c.spike('jaw', (20.6 - abs(y) * .5, y, 58.0), (20.4 - abs(y) * .6, y * 1.1, 53.2 + abs(y) * .7), .85, 'maw', tone=.12)
    for y in (-1.9, -.7, .7, 1.9): c.spike('head', (21.0 - abs(y) * .4, y, 60), (21.2 - abs(y) * .4, y, 57.9), .55, 'wrap', tone=.35)
    c.scale_parts(i0, (14, 0, 61), 1.1)
    for n, s in SIDES:
        S, E, W, H = (np.array(mirror(J[k]) if s < 0 else J[k], float) for k in ('shoulder', 'elbow', 'wrist', 'hand')); a = n + 'a'
        c.flesh([(a + '1', 'E', S + V(0, 1 * s, 0), (3.9, 3.7, 4)), (a + '1', S, E, 2.5, 1.7), (a + '1', S + V(1.2, 0, -4), E + V(.6, 0, 6), 1.9, 1.5), (a + '2', E, W, 2.0, 1.35), (a + '2', E + V(.8, .3 * s, -1.5), E * .5 + W * .5, 2.0, 1.3), (a + '2', E + V(-1, 0, .3), E + V(-1, 0, -.3), 1.8, 1.8)], 'skin', k=.7, vox=.85)
        c.flesh([(a + '3', W, H + V(0, 0, .5), 1.7, 2.2), (a + '3', 'E', H, (1.9, 2.4, 2.0))], 'skin', k=.5, vox=.8, tone=lambda v: .03)
        for i, (y, L) in enumerate([(-2.4, 11), (0, 14), (2.4, 12)]):   # long sickle claws
            c.tube([H + V(.4, y * .8 * s, -.4), H + V(3.4, y * 1.6 * s, -L * .32), H + V(4.4, y * 1.9 * s, -L * .68), H + V(1.6, y * 1.6 * s, -L)], [1.15, .95, .75, .2], a + '3', 'claw', n=10, seg=6)
        c.tube([H + V(1, -2.6 * s, .6), H + V(5.2, -4.4 * s, -1.6), H + V(6.4, -4 * s, -5.4)], [1.1, .9, .2], a + '3', 'claw', n=7, seg=6)
        L_ = [B[f'{n}l{i}']['head'] for i in (1, 2, 3, 4)] + [B[n + 'l4']['tail']]; l = n + 'l'
        c.flesh([(l + '1', L_[0], L_[1], 4.2, 3.0), (l + '1', L_[0] + V(-1.5, 0, -3), L_[1] + V(-2.0, 0, 3), 3.0, 2.2), (l + '2', L_[1], L_[1] * .62 + L_[2] * .38, 3.4, 3.2)], 'pants', k=1, vox=1)
        c.lathe(l + '2', L_[1] * .70 + L_[2] * .30, L_[1] * .52 + L_[2] * .48, [(0, 3.4), (.6, 3.9, 'pants', .06), (1, 3.4)], 'pants')
        c.tube([L_[1] * .55 + L_[2] * .45, L_[2]], [2.4, 1.9], l + '2', 'wrap', n=14, seg=9, band=.13, bandn=4, bump=.08); c.flesh([(l + '3', L_[2], L_[3] + V(0, 0, .8), 2.0, 2.1), (l + '3', L_[2] + V(-1.2, 0, -.6), L_[2] + V(-2.6, 0, -1.6), 1.4, 1)], 'skin', k=.6, vox=.8)
        for t in (-1, 0, 1):
            c.flesh([(l + '4', L_[3] + V(0, 1.2 * t, .4), L_[4] + V(-1.6 - .6 * abs(t), 2.7 * t, .1), 1.6, 1.2)], 'skin', vox=.75); c.spike(l + '4', L_[4] + V(-2 - .6 * abs(t), 2.7 * t, .7), L_[4] + V(2.4 - .8 * abs(t), 3.5 * t, -.8), 1.1, 'claw', tone=.08)
    c.lathe('pelvis', (-2.6, 0, 33.6), (-2.6, 0, 37.6), [(0, 6.4), (.2, 7.0), (.8, 7.0), (1, 6.4)], 'pants', flat=1.18, ref=(1, 0, 0), tone=.10)
    c.cloth(['pelvis', 'cf1', 'cf2'], [(3.6, -4, 36.4), (4.8, 0, 36.4), (3.6, 4, 36.4)], (.06, 0, -1), 17, 'pants', rag=.6, seed=3, out=(1, 0, 0), wave=.7, tone=.08, nv=7)
    c.cloth(['pelvis', 'cb1', 'cb2'], [(-7.6, -4.6, 36.8), (-9.4, 0, 36.8), (-7.6, 4.6, 36.8)], (-.1, 0, -1), 21, 'pants', rag=.6, seed=7, out=(-1, 0, 0), wave=.8, tone=.05, nv=7)
    c.tips = dict(l=(V(13, 18.5, 14), 1.0), r=(V(13, -18.5, 14), 1.0)); return c
C = build(); FEET = feet(C); PLANTED = planted(DUTY)
BASE = dict(bz=-.6, sp=0, cp=0, np=-6, hp=-12, lap=6, lae=8, lao=8, rap=6, rae=8, rao=8, jaw=6)
def idle(i, n, g):
    w = 2 * math.pi * i / n; b = math.sin(w); tw = i in (3, 4)
    return solve(C, dict(bz=-1 + 1.0 * b, sp=2 * b, cp=3 * b, np=-2 * b, hp=-3 * b, hy=12 * tw, hr=14 * tw, jaw=10 * tw, lap=4 * b, rap=-4 * b, lae=7 * b, rae=7 * math.sin(w + 1), lao=2 * b, rao=2 * b, cbp=3 * math.sin(w - 1), cfp=2 * math.sin(w - 1)), BASE)
def run(t, g, stride, duty, lean, reach, lift=8):
    w = 2 * math.pi * t; f = walk_feet(t, g, stride, duty, lift, heel=52, toe=18); s = math.sin(w + .9); c2 = math.cos(2 * w - .2)
    f['lfz'] += 0; q = dict(f, bz=-5.2 - 3.2 * (g - 1) + 1.8 * c2, bx=-1, bp=lean, sp=6, cp=6, np=-12, hp=-lean * .8 - 6, py=-9 * s, sy=8 * s, cy=8 * s, roll=2.5 * math.cos(w), hy=-7 * s, jaw=12,
             lap=-30 * s + reach, lae=36 - 14 * s, rap=30 * s + reach, rae=36 + 14 * s, lao=8, rao=8, law=-12, raw=-12, cbp=26 + 8 * math.sin(2 * w), cfp=-10 - 8 * math.sin(2 * w))
    return q
def move(i, n, g): return solve(C, run(i / n, g, STRIDE, DUTY, 14, 6), BASE)
def dash(i, n, g):
    # flat, claws-first bound: 4 frames, one full stride
    q = run(i / n, g, DASH_STRIDE, .34, 34, 0, 9); w = 2 * math.pi * i / n; q.update(bz=-9 - 3 * (g - 1) + 1.5 * math.cos(2 * w), bx=2, sp=10, cp=10, np=-26, hp=-24, jaw=30, lap=96 + 12 * math.sin(w), rap=96 - 12 * math.sin(w), lae=6, rae=6, law=30, raw=30, lao=14, rao=14, cbp=46, cfp=10, py=-6 * math.sin(w), sy=0, cy=5 * math.sin(w), hy=0, glow=.12)
    p = solve(C, q, BASE); p.glow = .12; return p
T = dict(
    # drops onto its haunches, arms spread wide and back like a spring, sacs flare
    windup=Track(5, bx='-2 -4 -6 -7 -7.5', bz='-5 -10 -13 -14.5 -15', bp='6 14 18 20 21', sp='4 8 10 11 12', cp='4 8 10 10 10', np='-10 -22 -30 -34 -35', hp='-4 -10 -12 -12 -12', jaw='10 22 34 40 42', lap='-14 -44 -66 -74 -78', rap='-14 -44 -66 -74 -78', lao='12 34 48 54 56', rao='12 34 48 54 56', lae='14 24 28 30 30', rae='14 24 28 30 30', law='0 14 26 30 30', raw='0 14 26 30 30', lfx='2 5 6 6 6', rfx='-2 -5 -7 -7 -7', rfm='6 20 28 30 30', lfy='1 3 4 4 4', rfy='1 3 4 4 4', cbp='8 18 20 16 14', cfp='-6 -12 -12 -10 -10', glow='.05 .12 .2 .28 .32'),
    # double claw rake: both arms scythe forward and cross
    attack=Track(6, bx='6 13 13 10 5 1', bz='-10 -11 -11 -9 -5 -2', bp='16 26 26 20 10 2', sp='6 10 12 8 4 0', cp='2 8 10 6 2 0', np='-20 -28 -26 -20 -8 0', hp='-16 -22 -20 -12 -4 0', jaw='44 30 8 6 4 0', lap='60 76 40 26 14 2', rap='84 60 22 16 10 2', lao='38 4 -8 -4 2 0', rao='30 0 -10 -4 2 0', lat='-10 26 40 30 12 0', rat='-6 28 44 30 12 0', lae='20 6 20 28 18 4', rae='14 6 26 28 18 4', law='36 -10 -34 -24 -8 0', raw='36 -14 -38 -24 -8 0', lfx='14 18 18 16 9 1', lfz='4 0 0 0 1 0', rfx='-10 -12 -12 -10 -4 0', rfm='46 58 56 42 16 0', cbp='30 36 22 8 0 0', cfp='-10 4 8 4 0 0', cy='-6 8 12 8 2 0', glow='.25 .2 .1 0 0 0'),
    hit=Track(3, bx='-6 -7 -3', bz='-3 -5 -2', bp='-14 -12 -4', roll='8 10 3', cy='-14 -20 -6', np='-12 -8 0', hp='-16 -10 0', hy='-20 -24 -8', hr='-14 -18 -6', jaw='34 26 6', lap='34 50 14', rap='26 40 12', lao='30 38 12', rao='26 34 10', lae='20 24 8', rae='24 30 8', lfx='-3 -4 -1', rfx='-5 -7 -2', lfm='8 12 0', cbp='-10 6 2', cfp='-14 -8 0', glow='-.2 -.3 -.1'),
    # flung back, spins and crumples on its back, sacs go dark
    death=Track(10, bx='-6 -8 -8 -7 -6 -5 -5 -5 -5 -5', bz='-3 -5 -11 -18 -23 -25.5 -24 -25 -25 -25', bp='-16 -24 -34 -48 -68 -84 -80 -84 -84 -84', roll='6 8 12 16 14 8 4 6 6 6', sp='-6 -10 -10 -10 -10 -12 -13 -13 -13 -13', cp='-6 -12 -12 -10 -10 -14 -16 -16 -16 -16', np='-16 -20 -14 -4 2 -6 -14 -14 -14 -14', hp='-14 -16 -6 6 14 12 4 2 2 2', hy='-14 -20 -18 -10 0 18 30 34 34 34', jaw='34 40 36 28 24 28 30 26 26 26',
                lap='30 60 80 60 20 -14 -34 -38 -38 -38', rap='24 50 74 66 28 -10 -32 -36 -36 -36', lao='30 40 46 50 58 64 70 72 72 72', rao='26 36 40 40 46 40 34 32 32 32', lae='20 20 24 26 24 18 8 6 6 6', rae='24 30 30 26 20 12 6 4 4 4',
                lfx='-2 -4 0 4 4 0 0 0 0 0', rfx='-5 -8 -8 -4 2 4 4 4 4 4', lfz='0 0 2 6 10 8 6 5 5 5', rfz='0 0 0 2 6 5 3 3 3 3', lfm='8 14 6 0 0 0 0 0 0 0', limp='0 0 .1 .35 .7 1 1 1 1 1', lfy='0 0 0 0 1 3 4 4 4 4', cbp='-10 -14 -10 0 4 0 -4 -4 -4 -4', cfp='-16 -10 0 10 20 24 20 18 18 18', glow='0 0 -.1 -.2 -.3 -.4 -.6 -.7 -1 -1'),
)
tr = tracks(C, BASE, T)
CLIPS = dict(idle=(6, True, idle), move=(10, True, move), windup=(5, False, tr('windup')), attack=(6, False, tr('attack')), dash=(4, True, dash), hit=(3, False, tr('hit')), death=(10, False, tr('death')))
