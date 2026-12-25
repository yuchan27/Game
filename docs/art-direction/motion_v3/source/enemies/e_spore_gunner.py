from biped import *
NAME = 'spore_gunner'; TILE = 152; ANCHOR = .64; STRIDE = 30; DUTY = .52
MATS = dict(
    skin=Mat('3a1d1d 693c37 96625a bb8478 dcb0a0', noise=(2.6, .07), edge=.12, bias=.03),
    worm=Mat('250a0b 561a1a 872b28 b7483d de8067', noise=(1.8, .10), spec=.2, edge=.14, bias=-.05, prio=1.05),
    sac=Mat('2c280f 5c5318 8c7f2e b8a848 e6de8c', noise=(2.2, .06), spec=.45, edge=.10, bias=-.06, prio=1.3, crease=.4),
    eye=Mat('9aa01c d8e030 fbffa8', glow=True, prio=3.2, off='5c5318'),
    hole=Mat('120506 250a0b', noise=None, lines=False), pupil=Mat('120506', noise=None, prio=3.0, lines=False),
    claw=Mat('3a1d1d 693c37 a88a74 dccbb0', noise=None, prio=1.5, lines=False),
)
J = dict(root=(-2, 0, 25), chest=(-1, 0, 36), neck=(8, 0, 49), head=(12, 0, 50), hip=(-1, 8, 23), knee=(5.5, 11.5, 13), ankle=(-1, 11, 5), ball=(4, 12, 2.2), toe=(9.5, 13.2, 1.6),
         shoulder=(1, 14, 46), elbow=(-1, 20.5, 34), wrist=(5, 21.5, 24), hand=(7.5, 21.5, 20), r_shoulder=(1, -14.5, 45), r_elbow=(4, -20, 35.5), r_wrist=(12.5, -21.5, 28), r_hand=(24, -21.5, 20),
         chains=dict(tb=('head', [(18, 0, 49), (19.5, 0, 45), (19.5, 0, 38)])))
SACS_B = [(-8.5, 0, 52.5, 4.3), (-13, 3, 46.5, 4.1), (-13.6, -3.8, 45, 3.1), (-15.6, .5, 39, 3.6), (-7.4, 8, 51.6, 3.0), (-7.4, -8, 51.6, 3.3), (-1.5, 5, 55.5, 2.8), (-2, -4.6, 55.6, 2.4), (-12, 8.5, 44.5, 2.6), (-12, -9, 42, 2.8), (-15, -2, 33, 2.4)]
SACS_F = [('la1', 3, 17.5, 49.5, 3.3), ('la1', -3, 18.5, 47, 2.3), ('spine', 11, 10.5, 32, 3.1), ('spine', 12.5, -9, 34, 2.8), ('spine', 14, 5.5, 26.5, 1.7), ('chest', 8.5, 11.5, 40.5, 2.0), ('ra2', 8.0, -27.4, 34, 3.2), ('ra1', 1.5, -24.2, 41.5, 2.6), ('ra2', 9.6, -17.0, 38, 1.8), ('ra3', 16, -26.6, 28.5, 2.4)]
def sac(c, b, p, r, ctr):
    c.ball(b, p, r, 'sac', nu=14, nv=9); d = unit(V(*p) - V(*ctr)); a = unit(np.cross(d, V(.3, .5, .8))); e = np.cross(d, a)
    if r > 2.2:
        for i in range(5):
            t = i * 1.257 + r; c.ball(b, V(*p) - d * r * .25 + (a * math.cos(t) + e * math.sin(t)) * r * 1.02, r * .34, 'sac', tone=-.05, nu=7, nv=5)
def build():
    c = Creature(NAME, MATS); c0 = skeleton(c, J); B = c.bones; c.bone('sacs', 'chest', (-8, 0, 46)); c.bone('belly', 'spine', (3, 0, 30))
    pr = [('belly', 'E', (3, 0, 30), (13, 15, 10.5)), ('chest', 'E', (0, 0, 41), (11.5, 13.5, 11)), ('chest', 'E', (-3, 0, 48), (9, 11, 8)), ('pelvis', 'E', (-5, 0, 25), (9.5, 12, 7.5)), ('neck', (5, 0, 49), (11, 0, 51), 6.6, 5.6)]
    for s in (1, -1): pr += [('chest', 'E', (8, 5.8 * s, 41), (5.5, 6, 4.4)), ('pelvis', 'E', (-10, 5.2 * s, 25), (6, 6, 6.4)), ('chest', (0, 5 * s, 51), (1, 12.5 * s, 47.5), 5, 5), ('spine', 'E', (1, 11 * s, 34), (7, 5.5, 3.6))]
    c.flesh(pr, 'skin', k=1.3, vox=1.2, carve=[('chest', (15.5, -9, 38.2), (15.8, 9, 38.2), 1.0, 1.0), ('pelvis', (-16.8, 0, 32), (-16.5, 0, 18), 1.2, 1.0), ('belly', (16.6, 0, 37), (16.4, 0, 22), .7, .7), ('spine', (3, 15.6, 37.6), (-8, 13, 36), .9, .8), ('spine', (3, -15.6, 37.6), (-8, -13, 36), .9, .8), ('chest', (-14, 0, 52), (-15, 0, 32), .8, .8)], tone=lambda v: .04 * np.clip((v[:, 2] - 30) / 14, -1, 1))
    ctr = (0, 0, 42)
    for x, y, z, r in SACS_B: sac(c, 'sacs', (x, y, z), r, ctr)
    for b, x, y, z, r in SACS_F: sac(c, b, (x, y, z), r, (0, y * .6, z) if b[0] != 'r' else (8, -21, z - 4))
    # cyclops head with a beard of tentacles
    c.flesh([('head', 'E', (13, 0, 55), (6.6, 6.2, 6.4)), ('head', (17, -2.6, 51.6), (17, 2.6, 51.6), 2.8, 2.8), ('head', (18.2, -2.8, 58.2), (18.2, 2.8, 58.2), 1.6, 1.6), ('head', 'E', (10.5, 6, 53.5), (1.7, 1.3, 2.3)), ('head', 'E', (10.5, -6, 53.5), (1.7, 1.3, 2.3))], 'skin', k=.8, vox=.85, carve=[('head', 'E', (20, 0, 55.2), (2.2, 3.0, 2.3))], tone=lambda v: .06 + .05 * np.clip((v[:, 2] - 55) / 6, -1, 1))
    c.ball('head', (17.6, 0, 55.2), (2.1, 2.5, 2.2), 'eye', nu=12, nv=9); c.ball('head', (19.4, 0, 55.0), (.6, .8, 1.0), 'pupil')
    for i, (y, L, x) in enumerate([(-3.4, 8.5, 17), (-1.8, 11, 18.6), (0, 13, 19.2), (1.8, 11.5, 18.6), (3.4, 9, 17), (-2.6, 7, 16), (2.6, 7, 16)]):
        c.tube([(x, y, 51.4), (x + 1.8, y * 1.15, 50 - L * .3), (x + 1.4, y * 1.2, 50 - L * .7), (x + 2.2, y * 1.05, 50.5 - L)], [1.35, 1.2, .9, .35], ['head', 'tb1', 'tb2'], 'worm', n=11, seg=6, tone=.05 * (-1) ** i)
    # left arm: thin, clawed
    S, E, W, H = (np.array(J[k], float) for k in ('shoulder', 'elbow', 'wrist', 'hand'))
    c.flesh([('la1', 'E', S + V(0, .5, 0), (6, 5.6, 6)), ('la1', S, E, 4.9, 3.2), ('la2', E, W, 3.2, 2.1), ('la2', E + V(-1, 0, 0), E + V(1, 0, -1), 3.2, 3)], 'skin', k=1, vox=1.05)
    c.flesh([('la3', W, H, 2.0, 2.6)] + [('la3', H + V(.8, y, -.6), H + V(3, y * 1.4, -4.4), 1.05, .8) for y in (-2, 0, 2)] + [('la3', H + V(0, -2, .8), H + V(3.6, -3.4, -1.6), 1, .8)], 'skin', k=.4, vox=.75)
    for y in (-2, 0, 2): c.spike('la3', H + V(3, y * 1.4, -4.2), H + V(3.0, y * 1.5, -8.0), .85, 'claw')
    # right arm: segmented flesh cannon
    P = [np.array(J['r_' + k], float) for k in ('shoulder', 'elbow', 'wrist', 'hand')]; d = unit(P[3] - P[2])
    c.flesh([('ra1', 'E', P[0] + V(0, -.5, 0), (6.4, 6, 6.4)), ('ra1', P[0], P[1], 5.4, 5.4)], 'skin', k=1, vox=1.1)
    c.tube([P[0] * .55 + P[1] * .45, P[1], P[2], P[3]], [5.8, 6.8, 7.2, 6.9, 6.6], ['ra1', 'ra1', 'ra2', 'ra2', 'ra3', 'ra3'], 'worm', n=58, seg=18, bandn=9.0, band=.13, bump=.085)
    X = unit(np.cross(d, V(0, 1, 0)))
    c.tube([P[3] - d * 1.0 + 5.3 * (X * math.cos(a) + V(0, 1, 0) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)], [2.0, 2.0], 'ra3', 'worm', n=26, seg=8, tone=.16)
    c.lathe('ra3', P[3] - d * 4, P[3] - d * .2, [(0, 1.0), (.1, 4.2), (1, 4.6)], 'hole', seg=14); c.ball('ra3', P[3] - d * 1.4, 4.4, 'hole', nu=12, nv=8)
    for i, a in enumerate((.6, 1.9, 2.7, 4.1, 5.3)):      # drooling strands below the lip
        o = X * math.cos(a) + V(0, 1, 0) * math.sin(a); q = P[3] - d * (2 + 1.6 * (i % 3)) + o * 7.0; c.spike('ra3', q, q + V(0, 0, -3.6 - i % 2 * 1.5), 1.25, 'worm', tone=.04)
    for n, s in SIDES:
        L_ = [B[f'{n}l{i}']['head'] for i in (1, 2, 3, 4)] + [B[n + 'l4']['tail']]; l = n + 'l'
        c.flesh([(l + '1', L_[0], L_[1], 7.6, 5.4), (l + '1', L_[0] + V(4, 1 * s, -2), L_[1] + V(1, 0, 2), 5, 4.4), (l + '2', L_[1], L_[2], 5.0, 3.6), (l + '2', L_[1] + V(-2.5, 0, -1), L_[1] * .5 + L_[2] * .5 + V(-2, 0, 0), 3.4, 2.8), (l + '3', L_[2], L_[3], 3.6, 3.1), (l + '3', L_[2] + V(-2.5, 0, -2), L_[3] + V(0, 0, 0), 2.7, 2.7)], 'skin', k=1.0, vox=1.05)
        for t in range(-2, 3): c.flesh([(l + '4', L_[3] + V(0, 1.5 * t, .3), L_[4] + V(-1.6 - .7 * abs(t) + .6 * (t * s < 0), 1.75 * t, .1), 1.8, 1.35)], 'skin', vox=.8, tone=lambda v: .06)
    c.tips = dict(l=(c.bones['la3']['tail'], 3.5), r=(c.bones['ra3']['tail'], 7.0)); return c
C = build(); FEET = feet(C); PLANTED = planted(DUTY)
BASE = dict(bz=-.6, np=-6, hp=-14, lap=2, lae=6, lao=4, rap=6, rae=5, raw=10)
def scale(p, b, k, at=None):
    at = C.bones[b]['head'] if at is None else np.array(at, float); M = np.eye(4); M[:3, :3] *= k; M[:3, 3] = at * (1 - k); p.D[b] = p.D[b] @ M
def fin(q):
    p = solve(C, q, BASE); p.done(); q = Fr(q); scale(p, 'sacs', 1 + q.ss); scale(p, 'belly', 1 + q.sb); 
    p.muzzle = p.tail('ra3')
    for i in (1, 2, 3): scale(p, f'ra{i}', 1 + q.get(f's{i}', 0), (C.bones[f'ra{i}']['head'] + C.bones[f'ra{i}']['tail']) / 2)
    return p
def idle(i, n, g):
    w = 2 * math.pi * i / n; b = math.sin(w)
    return fin(dict(bz=-.7 + .7 * b, sb=.035 * b, ss=.07 * math.sin(w + 1.2), cp=1.8 * b, hp=-3 * b, hy=[0, 0, 0, 6, 9, 3][i], rap=-3 * b, rae=4 * math.sin(w + .8), raw=5 * math.sin(w + 1.6), lap=4 * b, lae=5 * b, lao=2 * b, tbp=7 * math.sin(w + .5), tbr=5 * math.cos(w)))
def move(i, n, g):
    t = i / n; w = 2 * math.pi * t; f = walk_feet(t, g, STRIDE, DUTY, 4.5, heel=30); s = math.sin(w + .5); c2 = math.cos(2 * w + .5)
    return fin(dict(f, bz=-2.0 - 2.0 * (g - 1) - 1.3 * c2, by=-3.2 * math.cos(w - .6), roll=7 * math.cos(w - .6), py=-7 * s, sy=5 * s, cy=5 * s, cr=-5 * math.cos(w - .6), hy=-5 * s, hp=3 * c2, sb=.03 * math.sin(2 * w), ss=.05 * math.sin(2 * w + 1),
                    lap=-24 * s, lae=12 - 12 * s, lao=8, rap=8 * s, rae=5 * math.sin(w - .2), raw=8 * math.sin(w - 1), rao=3, tbp=9 * math.sin(2 * w), tbr=8 * math.sin(w)))
T = dict(
    # rears back, back sacs balloon, cannon coils up overhead
    windup=Track(5, bx='-2 -4 -5 -6 -6', bz='-1 -2 -2.5 -3 -3', bp='-6 -13 -18 -20 -21', cp='-2 -4 -6 -6 -6', np='-2 2 6 8 8', hp='4 10 14 16 16', ss='.10 .24 .36 .42 .45', sb='.03 .06 .08 .09 .09', rap='16 48 74 86 90', rae='14 30 38 40 40', raw='10 24 32 34 34', rao='4 8 10 10 10', s2='.04 .08 .12 .14 .15', s3='-.02 -.06 -.08 -.1 -.1', lap='-10 -24 -32 -36 -36', lao='14 30 40 44 44', lae='16 28 34 36 36', cy='-4 -8 -10 -10 -10', lfx='1 3 4 4 4', rfx='-1 -3 -4 -4 -4', rfm='4 8 12 12 12', tbp='-8 -16 -20 -20 -20', glow='0 .1 .2 .3 .3'),
    # cannon arm comes down like a flail
    attack=Track(6, bx='5 10 10 8 4 1', bz='-3 -6 -6.5 -5 -3 -1', bp='10 20 20 15 7 1', cp='6 12 12 8 4 0', np='-8 -14 -14 -10 -4 0', hp='-8 -14 -14 -8 -2 0', ss='.3 .05 -.06 -.02 .02 0', sb='.04 -.04 -.03 0 0 0', rap='72 26 18 14 8 2', rae='20 -8 -12 -4 6 2', raw='6 -16 -14 -4 6 2', rat='4 12 14 10 4 0', s2='.08 0 0 0 0 0', s3='.05 .16 .10 .04 0 0', lap='-10 -30 -30 -20 -8 0', lao='30 24 22 16 8 2', lae='24 18 18 14 8 2', cy='4 14 16 12 5 0', lfx='7 9 9 8 4 0', lfz='2 0 0 0 1 0', rfx='-5 -6 -6 -5 -2 0', rfm='20 28 28 20 8 0', tbp='10 24 14 -4 -4 0'),
    # bulge runs down the cannon, frame 2 = spit with recoil
    shoot=Track(6, bx='1 2 -4 -5 -3 -1', bz='-1.5 -2 -2.5 -2.5 -1.5 -.6', bp='1 3 -8 -9 -4 -1', cp='2 4 -4 -4 -2 0', hp='0 -2 4 6 2 0', cy='4 6 -2 -4 -2 0', rap='12 18 17 17 12 4', rae='3 4 4 4 3 1', raw='4 4 -4 -3 0 0', s1='.16 .02 -.02 0 0 0', s2='.05 .22 -.06 -.02 0 0', s3='-.05 .06 .26 .06 0 0', ss='.28 .16 -.10 -.06 0 0', sb='.06 .03 -.05 -.02 0 0', lap='8 14 30 28 14 4', lao='8 12 24 22 10 3', lae='10 16 30 28 14 4', lfx='2 3 3 3 2 0', rfx='-2 -3 -4 -4 -2 0', rfm='4 6 10 10 4 0', tbp='-6 -8 18 10 0 0', glow='.1 .2 .3 .1 0 0'),
    hit=Track(3, bx='-5 -6 -2', bz='-2 -3 -1', bp='-12 -11 -4', roll='-6 -8 -3', cy='10 14 5', np='-10 -6 0', hp='-10 -6 0', hy='18 22 8', ss='.16 -.1 0', sb='-.06 .05 0', lap='24 36 10', lao='30 38 12', lae='26 30 10', rap='-8 -12 -4', rae='-6 -8 -2', raw='-10 10 2', rao='12 16 5', lfx='-1 -2 0', rfx='-3 -4 -1', rfm='6 10 0', tbp='-18 14 4', glow='-.2 -.3 0'),
    # swells, bursts its sacs, deflates into a heap on its belly
    death=Track(10, bx='-4 -4 -3 -1 1 3 3 3 3 3', bz='-2 -1 -4 -8 -10.5 -10.5 -9 -9.8 -9.8 -9.8', bp='-10 -8 4 20 42 62 72 74 74 74', roll='-3 -4 -2 4 8 10 10 10 10 10', cp='-4 -4 4 8 8 4 0 0 0 0', np='-8 -4 8 14 6 -10 -20 -24 -24 -24', hp='-8 -4 10 14 4 -10 -18 -22 -22 -22', hy='12 14 6 0 6 16 24 28 28 28',
                ss='.25 .50 .60 -.30 -.42 -.45 -.45 -.45 -.45 -.45', sb='.05 .10 .10 -.02 -.06 -.08 -.08 -.10 -.10 -.10', lap='20 34 40 40 60 84 96 98 98 98', lao='26 40 42 30 30 36 44 48 48 48', lae='20 26 24 20 20 16 10 8 8 8', rap='-4 4 10 20 46 62 64 62 62 62', rao='10 16 16 12 14 18 20 22 22 22', rae='-4 0 6 10 10 8 6 4 4 4', raw='0 10 14 10 0 -8 -12 -14 -14 -14', s2='.1 .2 .1 -.05 -.1 -.14 -.16 -.16 -.16 -.16', s3='.05 .1 .2 0 -.1 -.14 -.16 -.16 -.16 -.16',
                lfx='-1 -2 -4 -8 -10 -6 -3 -3 -3 -3', rfx='-3 -4 -7 -11 -13 -8 -4 -4 -4 -4', lfm='0 4 24 50 62 50 40 40 40 40', rfm='6 10 32 56 66 52 40 40 40 40', limp='0 0 0 0 .15 .7 1 1 1 1', lfy='0 0 0 1 3 4 5 5 5 5', rfy='0 0 0 1 3 4 5 5 5 5', tbp='-10 -14 0 14 10 -10 -20 -20 -20 -20', glow='.1 .3 .4 -.1 -.3 -.5 -.6 -1 -1 -1'),
)
tr = lambda nm: (lambda i, n, g: fin(T[nm].at(i)))
CLIPS = dict(idle=(6, True, idle), move=(10, True, move), windup=(5, False, tr('windup')), attack=(6, False, tr('attack')), shoot=(6, False, tr('shoot')), hit=(3, False, tr('hit')), death=(10, False, tr('death')))
