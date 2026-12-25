from enemies_lib import *
NAME = 'scrap_biter'; TILE = 128; ANCHOR = .62; STRIDE = 44
MATS = dict(
    rust=Mat('1d1210 3d2119 5e3221 7b432a 966642 c09a6c', noise=(2.0, .06), spec=.14, edge=.16, bias=-.16, crease=.25),
    face=Mat('1d1210 3d2119 5e3221 7b432a 966642 c09a6c', noise=(2.2, .07), spec=.12, edge=.16, prio=1.1, bias=-.10, crease=.5),
    flesh=Mat('170f0f 2b1d1c 42302c 5c443a 7d5f4c', noise=(1.9, .13), edge=.10, bias=.02),
    bone=Mat('2e2118 55402e 806448 ab8c66 d4c3a0', noise=(2, .05), edge=.12, prio=1.25),
    tail=Mat('2a0f10 4c1d1a 703028 984a3a', noise=(2, .08), edge=.10, prio=1.2),
    mouth=Mat('2a0f10 4c1d1a 703028', noise=None, lines=False),
    eye=Mat('c23a08 ff8a1c ffd870', glow=True, prio=4.0, off='3d2119'),
)
LEGS = {'fl': (1, 1), 'fr': (1, -1), 'rl': (0, 1), 'rr': (0, -1)}

def build():
    c = Creature(NAME, MATS); B = c.bone
    B('root', None, (0, 0, 31), (0, 0, 36)); B('pelvis', 'root', (-10, 0, 32), (-18, 0, 32)); B('chest', 'root', (-2, 0, 33), (12, 0, 35))
    B('neck', 'chest', (14, 0, 36), (22, 0, 38)); B('head', 'neck', (22, 0, 38), (36, 0, 32)); B('jaw', 'head', (25, 0, 34), (34, 0, 29))
    tp = [(-20, 0, 34), (-26, 0, 31), (-32, 0, 26), (-38, 0, 22.5), (-44, 0, 22), (-49, 0, 25), (-52, 0, 30)]
    c.chain('tail', 'pelvis', tp)
    for n, (f, s) in LEGS.items():
        pts = [(12, 8 * s, 31), (6.5, 10.5 * s, 20), (14, 11 * s, 7.5), (17.5, 11.5 * s, 1.6), (22, 12 * s, 1.2)] if f else \
              [(-15, 6.5 * s, 31), (-9, 9.5 * s, 19), (-20.5, 9.5 * s, 11), (-17, 10 * s, 1.6), (-12.5, 10.5 * s, 1.2)]
        c.chain(n, 'chest' if f else 'pelvis', pts)
    # ---- torso
    ribs = []
    for i, x in enumerate((-7, -4, -1, 2)):
        for s in (1, -1): ribs.append(('chest', (x + 1.5, 7.6 * s, 36), (x - .8, 6.0 * s, 24.5), .8, .7))
    c.flesh([('chest', 'E', (8, 0, 31.5), (11, 7.4, 10)), ('chest', (0, 0, 32), (-3, 0, 32.5), 6.4, 5.2), ('pelvis', (-4, 0, 32), (-9, 0, 33), 4.8, 5.2),
             ('pelvis', 'E', (-15, 0, 32), (8, 6.6, 7)), ('chest', (13, 0, 34), (18, 0, 37), 6.6, 5.6), ('neck', (16, 0, 36.5), (23, 0, 38), 6.2, 4.8),
             ('chest', (15, 0, 27), (10, 0, 22), 4, 2.4)], 'flesh', k=1.6, carve=ribs)
    for i, (x, z, l) in enumerate([(16, 23, 6), (11, 20.5, 5), (5, 22, 4), (-2, 24.5, 3.5)]):   # torn hanging skin
        c.cloth(['chest'], [(x + 2, -2, z + 1.5), (x - 2, 2, z + 1.5)], (0, 0, -1), l, 'flesh', rag=.7, seed=i, nv=4)
    # ---- back armour: overlapping rust saddles with ridge spines, rear to front
    saddles = [(-20, 38.0, 13, 8, 5.6), (-14, 40.4, 19, 9.5, 7.2), (-7, 40.0, 15, 8.5, 6.2), (-.5, 41.2, 17, 8.5, 6.8), (6.5, 44.0, 25, 11, 8.6), (14, 45.0, 21, 9.5, 7.8)]
    for i, (x, z, w, h, r) in enumerate(saddles):
        tilt = [-.10, .10, .14, .12, .14, .26][i]; b = 'pelvis' if i < 2 else 'root' if i == 2 else 'chest'
        c.plate(b, (x, 0, z), (tilt, 0, 1), (1, 0, 0), w, h, prof=(.4, .85, 1, 1, .95), ru=r, rv=16, th=1.6, mat='rust', rim=.07, seam=-.06, tone=[-.03, .03, -.05, .0, .04, .0][i], rivets=[(-.6, .3), (.6, .3)] if i in (1, 4) else [])
        H = [2.5, 4, 3, 4.5, 8.0, 6.0][i]; c.spike(b, (x + 1, 0, z - 1), (x - 4.6, 0, z + H), 2.5, 'rust', tone=.04)
    for s in (1, -1):   # shoulder and haunch plates
        c.plate('chest', (11.5, 13.2 * s, 35), (.12, s, .5), (.1, 0, 1), 15, 17, prof=(.25, .7, 1, 1, .8), ru=9, rv=11, th=1.6, mat='rust', rim=.13, rivets=[(0, .22), (-.6, .8), (.6, .8)], tone=.03)
        c.plate('chest', (2.8, 9.8 * s, 34), (-.25, s, .4), (-.15, 0, 1), 9, 14, prof=(.2, .7, 1, .9), ru=8, rv=10, th=1.4, mat='rust', rim=.10, rivets=[(0, .3)], tone=-.05)
        c.plate({1: 'rl1', -1: 'rr1'}[s], (-14.2, 13.0 * s, 29), (-.1, s, .30), (.25, 0, 1), 13.5, 17, prof=(.15, .8, 1, .9, .55), ru=8, rv=9, th=1.5, mat='rust', rim=.13, rivets=[(0, .3), (0, .78)])
        c.tube([(-3.5, 6.9 * s, 38), (-3.2, 8.1 * s, 32), (-3.6, 5.2 * s, 25.5)], [1.1, 1.1], 'chest', 'rust', seg=6, tone=-.16); c.ball('chest', (-3.2, 8.6 * s, 30), (1.7, .8, 1.7), 'bone', tone=-.1)
        c.plate('neck', (19.5, 5.0 * s, 40), (-.1, s, .55), (.3, 0, 1), 8, 9, prof=(.5, 1, 1), ru=6, th=1.2, mat='rust', rim=.10, tone=-.04)
    for x, z, s in [(19, 33, 1), (17, 31, -1), (21, 34.5, -1), (16, 29.5, 1), (18.5, 31, 0)]: c.spike('neck', (x, 3.5 * s, z), (x - 1.5, 4.5 * s, z - 5), 1.6, 'flesh', tone=.05)
    # ---- skull
    i0 = len(c.V)
    c.flesh([('head', 'E', (26, 0, 38), (5.4, 4.5, 4.3)), ('head', (28, 0, 37), (37, 0, 33.8), 3.0, 1.7), ('head', (26, 3, 40), (31, 2.8, 38.4), 1.5, 1.1), ('head', (26, -3, 40), (31, -2.8, 38.4), 1.5, 1.1),
             ('head', (35, .9, 34.4), (36, .9, 33.8), 1.2, .9), ('head', (35, -.9, 34.4), (36, -.9, 33.8), 1.2, .9), ('head', (24, 3.6, 35.6), (28, 3.2, 34.4), 1.8, 1.2), ('head', (24, -3.6, 35.6), (28, -3.2, 34.4), 1.8, 1.2)],
            'face', k=.8, vox=.75, carve=[('head', 'E', (29.4, 4.3, 37), (2.0, 1.5, 1.4)), ('head', 'E', (29.4, -4.3, 37), (2.0, 1.5, 1.4))], tone=lambda v: .14 * (np.abs(v[:, 1]) < .7) * (v[:, 2] > 35) + .05 * (v[:, 2] - 37) / 4)
    c.flesh([('jaw', (24.5, 2.2, 33.4), (33.5, 1, 30.6), 1.5, .95), ('jaw', (24.5, -2.2, 33.4), (33.5, -1, 30.6), 1.5, .95), ('jaw', (27, 0, 32), (33, 0, 30.4), 1.3, 1)], 'face', k=.6, vox=.7, tone=lambda v: -.10)
    c.flesh([('head', (25, 0, 34.8), (33, 0, 33), 2.1, 1.2)], 'mouth', k=.5, vox=.8)
    for s in (1, -1):
        c.ball('head', (29.7, 3.25 * s, 37.1), (1.5, 1.2, 1.2), 'eye')
        for x, l in ((34.6, 2.6), (32.6, 2.0), (30.6, 2.0)): c.spike('head', (x, 1.5 * s + (34 - x) * .2 * s, 32.9 + (34 - x) * .3), (x + .2, 1.6 * s + (34 - x) * .22 * s, 32.7 - l), .75, 'bone', tone=.2)
        for x, l in ((33.8, 2.6), (31.6, 1.8)): c.spike('jaw', (x, 1.1 * s + (34 - x) * .3 * s, 31 + (34 - x) * .3), (x, 1.3 * s + (34 - x) * .3 * s, 31 + l), .7, 'bone', tone=.2)
        c.horn('head', [(24, 3.0 * s, 41), (19.5, 5.4 * s, 44), (15.5, 7.0 * s, 48), (13.5, 7.2 * s, 52), (13.5, 5.8 * s, 56)], 1.65, .4, 'bone', bands=7, band=.12)
        c.spike('head', (23, 4.2 * s, 37.5), (18.5, 7.2 * s, 38.5), 1.5, 'flesh', tone=.06, flat=.5)
    c.scale_parts(i0, (23, 0, 37), 1.2)
    # ---- tail
    c.tube(tp, [3.6, 2.9, 2.3, 1.9, 1.5, 1.1, .35], [f'tail{i}' for i in range(1, 7)], 'tail', n=34, band=.09, bandn=16, bump=.05)
    # ---- legs
    for n, (f, s) in LEGS.items():
        P = [c.bones[f'{n}{i}']['head'] for i in range(1, 5)] + [c.bones[f'{n}4']['tail']]; y = V(0, s, 0); b = lambda i: f'{n}{i}'
        if f:
            c.flesh([(b(1), P[0] + V(1, -1 * s, 1), P[1], 4.3, 2.8), (b(1), P[0] + V(2.5, 0, -3), P[1] + V(2.2, 0, 2), 2.9, 1.9), (b(2), P[1], P[2], 2.8, 1.75), (b(2), P[1] + V(2, .8 * s, -1), P[1] * .45 + P[2] * .55 + V(.6, .4 * s, 0), 2.6, 1.6), (b(3), P[2], P[3], 2.1, 2.0)], 'flesh', k=1.1, vox=.95)
            c.plate(b(2), P[1] * .42 + P[2] * .58 + V(2.6, 1.2 * s, 1.2), (1, .55 * s, .45), P[1] - P[2], 7.5, 11, prof=(.7, 1, .9, .35), ru=3.6, th=1.2, mat='rust', rim=.12, tone=.05)
        else:
            c.flesh([(b(1), P[0], P[1], 4.9, 3.0), (b(1), P[0] + V(-3, .5 * s, -2), P[1] + V(-2.8, 0, 1), 3.9, 2.0), (b(2), P[1], P[2], 2.8, 1.7), (b(2), P[1] + V(-2.4, .3 * s, -.6), P[1] * .4 + P[2] * .6, 2.5, 1.5), (b(3), P[2], P[3], 2.1, 2.0)], 'flesh', k=1.1, vox=.95)
            c.plate(b(3), P[2] * .5 + P[3] * .5 + V(2.4, .9 * s, .6), (1, .5 * s, .2), P[2] - P[3], 6, 8, prof=(.8, 1, .5), ru=2.6, th=.9, mat='rust', rim=.12, tone=.02)
        toes = [(P[3] + V(-1, 0, .6), P[3] + V(2.6, 0, .4), 2.5, 1.9)]
        for t in (-1, 0, 1): toes.append((P[3] + V(.5, 1.9 * t, .3), P[4] + V(-1 - .6 * abs(t), 2.6 * t, .2), 1.6, 1.25))
        c.flesh([(b(4), *q) for q in toes], 'flesh', k=.5, vox=.8, tone=lambda v: .05)
        for t in (-1, 0, 1): c.spike(b(4), P[4] + V(-1.2 - .6 * abs(t), 2.6 * t, 1.0), P[4] + V(2.7 - .8 * abs(t), 3.3 * t, -1.0), 1.15, 'bone', tone=.12)
    return c

def solve(c, q, feet):
    """q: frame params, feet: leg -> (dx, dy, dz, meta pitch)"""
    p = Pose(c); p.glow = q.glow
    p.fk('root', q.roll, q.bp, q.yaw, (q.bx, q.by, q.bz)); p.fk('pelvis', 0, q.pp, q.py); p.fk('chest', q.cr, q.cp, q.cy)
    p.fk('neck', 0, q.np, q.ny); p.fk('head', q.hr, q.hp, q.hy); p.fk('jaw', 0, q.jaw)
    for i in range(1, 7): p.fk(f'tail{i}', 0, q.t0 * (i == 1) + q.tc, q.tw * math.sin(q.tph - i * .7) + q.ty)
    for n, (f, s) in LEGS.items():
        dx, dy, dz, mp = feet[n]; B = c.bones; ball = B[f'{n}4']['head']; an = B[f'{n}3']['head']; par = p.par(f'{n}1'); lp = q.limp
        tgt = ball + V(dx, dy, dz); R = rot(0, mp, 0)
        if lp > 0:     # limp legs follow the body instead of the ground
            tb = (par @ np.append(ball + V(dx, dy, dz), 1))[:3]; tb[2] = max(tb[2], 1.6); tgt = tgt * (1 - lp) + tb * lp
            U, _, W = np.linalg.svd(R * (1 - lp) + par[:3, :3] @ R * lp); R = U @ W
        pole = par[:3, :3] @ (V(-1, .25 * s, .1) if f else V(1, .3 * s, .2))
        p.ik(f'{n}1', f'{n}2', tgt + R @ (an - ball), pole); p.fk(f'{n}3', abs_rot=R)
        toe = rot(0, min(0, mp) * .5 + max(0, mp) * .12, 0) if lp == 0 else R; p.fk(f'{n}4', abs_rot=toe)
    return p

def still(q): return {n: (q[n + 'x'] if n + 'x' in q else 0, q.get(n + 'y', 0), q.get(n + 'z', 0), q.get(n + 'm', 0)) for n in LEGS}

def move(i, n, g):
    t = i / n; w = 2 * math.pi * t; duty = .42; feet = {}
    for leg, ph in dict(fl=0, rr=.04, fr=.5, rl=.54).items():
        x, z, sw = gait(t + ph, duty, STRIDE * g, 6.5); p = (t + ph) % 1
        mp = (max(0, p / duty - .45) * 60) if sw < 0 else (34 * (1 - sw) + 30 * math.sin(math.pi * sw) - 18 * sw ** 2)
        feet[leg] = (x + (1.5 if leg[0] == 'r' else -1), 0, z + max(0, mp) * .03, mp)
    q = Fr(bz=-2.8 + 1.6 * math.cos(2 * w - .9), bp=2.0 * math.sin(2 * w), cp=2.5 * math.sin(2 * w + .6), pp=-3 * math.sin(2 * w), np=4 - 4 * math.sin(2 * w), hp=2 + 3 * math.sin(2 * w + .8), jaw=16 + 6 * math.sin(w),
           cy=4 * math.sin(w), py=-4 * math.sin(w), ny=-3 * math.sin(w), roll=2 * math.sin(w), t0=-12, tc=-2 + 3 * math.sin(2 * w), tw=7, tph=w)
    return solve(q=q, c=C, feet=feet)

def idle(i, n, g):
    w = 2 * math.pi * i / n; tw = 1 if i == 4 else 0
    q = Fr(bz=-1.0 + .6 * math.cos(w), cp=.8 * math.cos(w), np=6 + 4 * math.sin(w), hp=2 * math.sin(w + 1), hy=[0, 0, 4, 9, 9, 4][i], jaw=15 + 9 * tw, hr=[0, 0, 3, 7, 7, 3][i], tw=11, tph=w, t0=-4, tc=1)
    return solve(C, q, still(q))

T = dict(
    # coil back on the haunches, forequarters rear up, jaws wide open
    windup=Track(5, bx='-3 -7 -10 -12 -12.5', bz='-3 -4 -4.5 -5 -5.5', bp='-6 -16 -24 -28 -29', cp='2 -2 -5 -8 -8', pp='0 6 10 12 12', np='0 -8 -14 -18 -19', hp='2 6 8 8 8', jaw='20 34 48 56 58', t0='14 34 48 56 58', tc='3 7 10 12 12',
                 flx='2 3 2 1 0', flz='2 8 14 17 17.5', flm='10 40 55 60 60', frx='0 0 -1 -3 -4', frz='0 3 8 11 11', frm='0 25 45 52 55', rlx='1 2 2 2 2', rrx='-1 -2 -2 -2 -2', tw=4),
    # frame 0 airborne lunge, frame 1 jaws snap shut at full reach, then recover
    attack=Track(6, bx='7 15 14 9 4 1', bz='-5 -10 -10 -7 -4 -2', bp='-4 11 13 8 4 1', cp='-2 6 8 5 2 0', pp='-6 -8 -6 -2 0 0', np='-6 -6 2 6 6 5', hp='-14 -22 -8 2 2 0', hr='0 0 -20 18 8 0', jaw='62 46 2 4 10 14', t0='6 14 10 2 -2 -4', tc='4 6 4 2 1 1',
                 flx='16 21 21 15 8 2', flz='8 0 0 0 3 0', flm='20 -4 0 0 20 0', frx='12 17 17 17 9 1', frz='5 0 0 0 0 0', frm='15 -4 0 20 0 0', rlx='-3 -3 -3 0 0 0', rlm='40 46 36 12 0 0', rlz='1 1.5 1 0 0 0', rrx='-4 -4 -4 -3 0 0', rrm='46 50 40 22 8 0', rrz='1 1.5 1 .5 0 0', tw=6),
    hit=Track(3, bx='-7 -8 -3', bz='-5 -6 -3', bp='-9 -5 -1', roll='-9 -12 -4', cy='14 18 6', np='-14 -8 2', hp='-14 -4 0', hy='24 26 8', hr='16 20 6', jaw='36 30 12', t0='-26 -12 -4', tc='8 6 2', flx='-2 -3 -1', flz='5 3 0', flm='30 20 0', frx='-4 -4 -1', rlx='-4 -4 -2', rrx='-3 -3 -1', tw=10),
    death=Track(10, bx='-5 -6 -5 -3 -1 0 1 1 1 1', bz='-3 -4 -8 -12 -14.5 -15.5 -14.5 -15 -15 -15', bp='-14 -10 4 9 6 2 0 0 0 0', roll='-6 -10 -16 -30 -52 -72 -84 -80 -82 -82', cy='8 12 14 14 10 8 6 6 6 6', np='-20 -16 0 10 14 12 12 14 14 14', hp='-14 -10 0 10 12 10 6 8 8 8', hy='14 20 16 10 4 -4 -10 -8 -8 -8', jaw='44 40 34 30 26 26 24 22 20 20',
                t0='-30 -24 -10 0 4 6 6 6 6 6', tc='6 6 4 2 0 -2 -3 -3 -3 -3', limp='0 0 .1 .35 .7 .95 1 1 1 1', py='0 0 -4 -8 -10 -12 -12 -12 -12 -12', ty='0 0 1 2 4 6 7 7 7 7',
                flx='4 6 7 8 10 10 8 9 9 9', flz='6 3 0 0 3 5 6 4 4 4', flm='20 10 0 20 30 30 30 30 30 30', frx='-2 -4 -8 -8 -6 -4 -4 -4 -4 -4', frm='0 20 50 60 60 50 50 50 50 50', frz='0 1 2 3 6 7 7 7 7 7', rlx='-3 -4 -5 -6 -8 -8 -7 -7 -7 -7', rlz='0 0 0 1 3 5 5 4 4 4', rrx='-2 -3 -2 0 2 3 4 4 4 4', rrz='0 0 0 2 5 7 8 8 8 8', tw=5, glow='0 0 0 0 0 -.4 -.6 -1 -1 -1'),
)
def track(name): return lambda i, n, g: (lambda q: solve(C, q, still(q)))(T[name].at(i))
C = build()
CLIPS = dict(idle=(6, True, idle), move=(10, True, move), windup=(5, False, track('windup')), attack=(6, False, track('attack')), hit=(3, False, track('hit')), death=(10, False, track('death')))
FEET = {n: (f'{n}4', c0) for n, c0 in ((n, C.bones[f'{n}4']['head']) for n in LEGS)}   # planted-foot check
PLANTED = lambda k, t: (t + dict(fl=0, rr=.04, fr=.5, rl=.54)[k]) % 1 < .42
