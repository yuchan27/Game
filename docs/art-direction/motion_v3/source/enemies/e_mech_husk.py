from biped import *
NAME = 'mech_husk'; TILE = 168; ANCHOR = .66; STRIDE = 34; DUTY = .55
R1 = '1a0d09 3a1c12 5c3220 7d4a2c a06a42 c4996c'
R1b = '3a1c12 5c3220 7d4a2c a06a42 c4996c'
MATS = dict(
    plate=Mat('17110e 33271f 54463a 766551 988168 bba98a', noise=(2.0, .08), alt=(R1, 4.2, .47), spec=.16, edge=.15, bias=-.07, crease=.3),
    mech=Mat('0c0807 1e1612 372b22 54463a 766551', noise=(1.8, .10), spec=.22, edge=.14, bias=.04, crease=.5),
    bone=Mat('33271f 766551 988168 bba98a ddd0b0', noise=(2.0, .09), alt=(R1b, 3.6, .72), edge=.12, bias=-.20, prio=1.15),
    cloth=Mat('33271f 54463a 7d6c4c a3916a', noise=(2.2, .09), edge=.12, bias=.20, crease=.5),
    glow=Mat('b83404 f07810 ffc63a', glow=True, prio=3.0, off='3a1c12'),
    hole=Mat('0c0807 1e1612', noise=None, lines=False),
    steel=Mat('54463a 988168 ddd0b0', noise=None, spec=.3, prio=1.6, lines=False),
)
J = dict(root=(-2, 0, 33), chest=(-2, 0, 42), neck=(6, 0, 56), head=(9, 0, 57), hip=(-1, 7.5, 31), knee=(5, 10.5, 19.5), ankle=(-1, 11.5, 7), ball=(4.5, 12.2, 2.2), toe=(10, 13, 1.8),
         shoulder=(0, 15, 53), elbow=(-3, 20, 41), wrist=(2.5, 20.5, 30.5), hand=(5, 20.5, 25), r_shoulder=(0, -15, 53), r_elbow=(-3, -20, 41), r_wrist=(6, -20.5, 32), r_hand=(16, -20.5, 22),
         chains=dict(cf=('pelvis', [(8, 0, 32), (9, 0, 25), (9.5, 0, 17)]), cb=('pelvis', [(-9, 0, 32), (-11, 0, 24), (-12, 0, 14)])))
MUZZLE = V(20.5, -20.5, 17.5)
def hose(c, pts, r, bones, tone=0): c.tube(pts, [r, r], bones, 'mech', n=30, seg=7, bandn=11, band=.14, bump=.09, tone=tone)
def build():
    c = Creature(NAME, MATS); skeleton(c, J); B = c.bones
    # core + belly plate
    c.flesh([('pelvis', 'E', (-1, 0, 32), (7.5, 9.5, 5.5)), ('spine', 'E', (0, 0, 40), (8, 9.5, 7)), ('chest', 'E', (0, 0, 49), (9, 12, 8.5)), ('neck', (4, 0, 54), (9, 0, 57), 4.2, 3.6)], 'mech', k=1.2, vox=1.3)
    c.flesh([('chest', 'E', (2.5, 0, 47), (9.8, 10, 8.4)), ('spine', 'E', (3, 0, 40.5), (8.6, 8.8, 5.6))], 'plate', k=1.0, vox=1.2, tone=lambda v: .06 - .10 * (np.abs(v[:, 2] - 42.4) < .8))
    c.lathe('chest', (4, 0, 53), (9.5, 0, 57.8), [(0, 9.4), (.2, 9.8, 'plate', .12), (.6, 9.2, 'plate', .08), (.62, 7.6), (1, 7)], 'plate', seg=18)
    # furnace backpack with chimney, grille and hoses
    c.flesh([('chest', 'E', (-9.5, 0, 50), (8.2, 9.2, 10.5)), ('chest', 'E', (-9, 0, 44), (7, 8.6, 6))], 'plate', k=1.6, vox=1.2, tone=lambda v: -.02 - .12 * (np.abs(v[:, 2] - 57) < .7))
    c.lathe('chest', (-9.5, 0, 38.5), (-9.5, 0, 42.5), [(0, 7.2), (.1, 8.6), (.9, 9.2), (1, 8.4)], 'plate', tone=.06, seg=18)
    c.lathe('chest', (-8, 0, 58), (-8.6, 0, 68.5), [(0, 7.6), (.12, 8.0, 'plate', .06), (.3, 7.0), (.68, 7.2), (.7, 8.2, 'plate', .14), (.97, 8.2, 'plate', .14), (1, 7.4, 'plate', .2), (1.0, 6.2, 'hole')], 'plate', seg=20)
    for k in (-2.4, 2.4):
        c.tube([(-14.5, k, 68.7), (-2.6, k, 68.7)], [.75, .75], 'chest', 'mech', n=4, seg=5, tone=.0); c.tube([(-8.6 + k, -6, 68.8), (-8.6 + k, 6, 68.8)], [.75, .75], 'chest', 'mech', n=4, seg=5, tone=.0)
    c.rbox('chest', (-17.4, 0, 48.5), (1.0, 3.9, 3.4), 'plate', tone=.12); c.rbox('chest', (-17.9, 0, 48.5), (.9, 2.9, 2.5), 'glow', tone=-.38)
    for y in (-1.5, 0, 1.5): c.tube([(-19, y, 46), (-19, y, 51)], [.42, .42], 'chest', 'hole', n=3, seg=4)
    for s in (1, -1):
        c.ball('chest', (-7, 9.4 * s, 60), (3.8, 3.4, 3.6), 'plate', tone=.03); c.ball('chest', (-7, 12.4 * s, 60.6), 1, 'steel')
        hose(c, [(-8, 10 * s, 60), (-15, 10.5 * s, 58), (-19, 9.5 * s, 51), (-16.5, 9 * s, 44), (-10, 8.5 * s, 40)], 1.9, 'chest'); hose(c, [(-3, 8 * s, 59), (3, 10 * s, 57), (8, 9.5 * s, 50), (5, 9.6 * s, 42)], 1.5, 'chest', -.03)
        for z, y in ((55, 6.5), (43.5, 7)): c.ball('chest', (-16.2 if z > 50 else -15, y * s, z), .8, 'steel')
    # skull mask
    i0 = len(c.V)
    c.flesh([('head', 'E', (11, 0, 60.5), (6.6, 5.9, 6.4)), ('head', (13.5, -2.6, 57.6), (13.5, 2.6, 57.6), 3.0, 3.0), ('head', (14.6, 0, 55.6), (15.0, 0, 51.6), 3.4, 2.5), ('head', (15.5, -3, 61), (15.5, 3, 61), 1.6, 1.6)], 'bone', k=.7, vox=.85,
            carve=[('head', (18, 1.3, 58.4), (15, 4.6, 59.6), 1.5, 1.6), ('head', (18, -1.3, 58.4), (15, -4.6, 59.6), 1.5, 1.6), ('head', (18.4, 0, 56.6), (18.2, 0, 55.6), .7, .9)], tone=lambda v: .06 * np.clip((v[:, 2] - 58) / 6, 0, 1) + .22 * (v[:, 2] < 57.2) - .12 * ((np.abs(v[:, 1]) < .5) & (v[:, 2] > 61)))
    for s in (1, -1):
        c.ball('head', (16.2, 2.9 * s, 58.7), (1.5, 2.2, 1.3), 'glow', tone=-.05); c.ball('head', (8.6, 5.9 * s, 58), (2.6, 1.3, 2.6), 'mech', tone=.05)
    for y in (-2.1, -.7, .7, 2.1): c.tube([(17.6 - abs(y) * .35, y, 54.9), (17.4 - abs(y) * .35, y, 50.4)], [.42, .42], 'head', 'hole', n=3, seg=4)
    c.scale_parts(i0, (8, 0, 58), 1.12)
    # pauldrons
    for n, s in SIDES:
        c.ball(n + 'a1', (0, 14.6 * s, 54), (7.6, 7.0, 7.6), 'plate', tone=.0, nu=18, nv=12)
        c.layers(n + 'a1', (0, 13.8 * s, 54), (8.8, 9.6, 9.2), s, (8, 52), (17, 17), 11, 'plate', prof=(1, 1, .9), rim=.14, rivets=[(-.8, .2), (.8, .2)])
        S, E, W, H = (np.array(J[('r_' if s < 0 else '') + k], float) for k in ('shoulder', 'elbow', 'wrist', 'hand')); 
        if s > 0: a = 'la'
        else: a = 'ra'
        c.flesh([(a + '1', S + V(0, 1.5 * s, -2), E, 4.4, 3.2), (a + '1', S + V(2.6, 2 * s, -5), E + V(2, 0, 2), 2.4, 1.8)], 'mech', k=.6, vox=1.1); c.ball(a + '2', E, (4, 3.8, 4), 'mech', tone=.04); c.lathe(a + '2', E - V(0, 4.4, 0), E + V(0, 4.4, 0), [(0, 1.6), (.02, 2.4), (.98, 2.4), (1, 1.6)], 'plate', tone=.12)
    # left arm: bone gauntlet and fist
    E, W, H = (np.array(J[k], float) for k in ('elbow', 'wrist', 'hand')); d = unit(W - E)
    c.flesh([('la2', E, W, 3.2, 2.6), ('la3', W, H, 2.4, 2.8)], 'mech', k=.8, vox=1); c.lathe('la2', E + d * 3, W + d * .5, [(0, 4.6), (.1, 5.0, 'bone', .08), (.85, 4.1), (.9, 4.7, 'bone', .1), (1, 4.4)], 'bone')
    c.flesh([('la3', 'E', H + V(0, 0, .5), (3.2, 3.1, 3.2))] + [('la3', H + V(2.4, 1.8 - 1.3 * i, .8), H + V(2.6, 1.8 - 1.3 * i, -2.6), 1.05, .95) for i in range(4)] + [('la3', H + V(0, -2.6, 1.5), H + V(3, -2.6, .2), 1.05, .9)], 'mech', k=.35, vox=.8, tone=lambda v: .05)
    # right arm: rotary cannon
    E, W, H = (np.array(J['r_' + k], float) for k in ('elbow', 'wrist', 'hand')); d = unit(H - W); M = MUZZLE; X = unit(np.cross(d, V(0, 1, 0)))
    c.flesh([('ra2', E, W, 4, 4)], 'mech', k=.8, vox=1.1)
    A = W - d * 5.5; L = M - A; c.lathe('ra2', A, M, [(0, 3.4, 'mech'), (.03, 5.2, 'plate', .08), (.26, 5.4), (.28, 4.5, 'mech'), (.60, 4.4, 'mech'), (.62, 5.2, 'plate', .12), (.70, 5.1, 'plate', .08), (.72, 3.9, 'mech'), (.90, 3.6, 'mech'), (.91, 4.4, 'plate', .14), (.99, 4.3, 'plate', .12), (1, 3.2, 'plate', .1), (1, 2.6, 'hole')], 'plate', seg=18)
    for ang in (0, 1.05, 2.1, 3.15, 4.2, 5.25):
        o = X * math.cos(ang) + np.cross(d, X) * math.sin(ang)
        c.tube([A + L * .28 + o * 4.0, A + L * .95 + o * 3.1], [1.15, 1.0], 'ra2', 'mech', n=5, seg=6, tone=.08)
    for sd in (1, -1):
        o = unit(V(0, sd, 0) * .9 - X * .45); P0, P1 = A + L * .32 + o * 4.7, A + L * .60 + o * 4.6; c.tube([P0, P1], [1.35, 1.35], 'ra2', 'glow', n=5, seg=7, tone=-.22); c.tube([P0 - X * 1.7, P1 - X * 1.7], [.7, .7], 'ra2', 'plate', n=4, seg=5, tone=.1); c.tube([P0 + X * 1.7, P1 + X * 1.7], [.7, .7], 'ra2', 'plate', n=4, seg=5)
    o = -X; c.tube([A + L * .30 + o * 4.6, A + L * .60 + o * 4.5], [1.25, 1.25], 'ra2', 'glow', n=5, seg=7, tone=-.22)
    c.ball('ra2', M - d * .3, (1.7, 1.7, 1.7), 'hole')
    # legs: pistons, round knee caps, clawed boots
    for n, s in SIDES:
        L_ = [B[f'{n}l{i}']['head'] for i in (1, 2, 3, 4)] + [B[n + 'l4']['tail']]; l = n + 'l'
        c.flesh([(l + '1', L_[0], L_[1], 5.6, 4.0), (l + '2', L_[1], L_[2], 3.9, 3.0)], 'mech', k=.9, vox=1.1); c.tube([L_[0] + V(4, 3 * s, 0), L_[1] + V(1, 3.4 * s, 2)], [1.4, 1.4], l + '1', 'mech', seg=6, tone=.14, bandn=4, band=.08)
        c.flesh([(l + '1', 'E', L_[0] + V(2.5, 3.0 * s, -3), (4.4, 3.4, 5.2))], 'plate', vox=1.1, tone=lambda v: .0)
        c.ball(l + '2', L_[1] + V(1.6, .5 * s, .4), (4.1, 4.2, 4.4), 'plate', tone=.10, nu=14, nv=10); c.lathe(l + '2', L_[1] + V(0, 2.5 * s, 0), L_[1] + V(0, 5.2 * s, 0), [(0, 2.6), (.8, 2.6), (1, 1.6)], 'plate', tone=.14)
        c.plate(l + '2', L_[2] * .55 + L_[1] * .45 + V(3.6, .3 * s, .6), (1, .1 * s, .3), (0, 0, 1), 8.5, 9, prof=(.9, 1, .7), ru=4.5, th=1.2, mat='mech', rim=.16, tone=.06); c.tube([L_[1] + V(-3, 0, -1), L_[2] + V(-3.6, 0, 1)], [1.2, 1.2], l + '2', 'mech', seg=6, tone=.12)
        c.lathe(l + '3', L_[2] - V(0, 5, 0), L_[2] + V(0, 5, 0), [(0, 1.8), (.02, 2.8), (.98, 2.8), (1, 1.8)], 'plate', tone=.10)
        c.flesh([(l + '3', L_[2] + V(-1, 0, -1), L_[3] + V(0, 0, 1.4), 4.4, 3.8), (l + '3', L_[2] + V(-4, 0, -4.2), L_[3], 2.6, 3)], 'mech', k=.8, vox=1.1, tone=lambda v: .07)
        for t in (-1, 0, 1): c.flesh([(l + '4', L_[3] + V(-1, 2.5 * t, 1.0), L_[4] + V(-1.5 - .9 * abs(t), 3.1 * t, -.2), 2.3, 1.6)], 'mech', vox=1, tone=lambda v: .10)
    # rag loincloths
    c.cloth(['pelvis', 'cf1', 'cf2'], [(8, -5.5, 34), (10, 0, 34), (8, 5.5, 34)], (.05, 0, -1), 21, 'cloth', rag=.55, seed=3, out=(1, 0, 0), wave=.9)
    c.cloth(['pelvis', 'cb1', 'cb2'], [(-6, 9.5, 36), (-10.5, 5, 36), (-12, 0, 36), (-10.5, -5, 36), (-6, -9.5, 36)], (-.08, 0, -1), 25, 'cloth', rag=.5, seed=4, out=(-1, 0, 0), wave=1.0, holes=.05)
    c.tips = dict(l=(c.bones['la3']['tail'], 4.0), r=(MUZZLE, 5.0)); return c
C = build(); FEET = feet(C); PLANTED = planted(DUTY)
BASE = dict(bz=-1.0, sp=2, cp=4, np=-8, hp=-16, lap=4, lae=12, lao=8, rap=2, rao=8, rae=4)
def fin(p):
    p.done(); p.muzzle = p.pt('ra2', MUZZLE); return p
def idle(i, n, g):
    w = 2 * math.pi * i / n; b = math.sin(w)
    return fin(solve(C, dict(bz=-.7 + .7 * b, cp=1.6 * b, cr=1.2 * math.cos(w), hp=-2 * b, hy=[0, 0, -7, -7, 6, 6][i], hr=[0, 0, 5, 5, 0, 0][i], lae=6 * b, rae=4 * b, lao=2 * b, cfp=2 * math.sin(w - 1), cbp=3 * math.sin(w - 1)), BASE))
def move(i, n, g):
    t = i / n; w = 2 * math.pi * t; f = walk_feet(t, g, STRIDE, DUTY, 6, heel=28); s = math.sin(w + .5); c2 = math.cos(2 * w + .6)
    # stiff, clanking gait: drops hard onto each foot
    q = dict(f, bz=-3.2 - 3.2 * (g - 1) - 1.8 * max(-.4, c2), by=-2.8 * math.cos(w - .6), roll=5 * math.cos(w - .6), py=-6 * s, sy=4 * s, cy=6 * s, cr=-4 * math.cos(w - .6), hy=-8 * s, hr=-3 * math.cos(w), hp=3 * c2, bp=3,
             lap=-22 * s, lae=10 - 8 * s, rap=8 * s, rae=8 + 5 * s, cfp=-8 * math.sin(2 * w), cbp=5 + 7 * math.sin(2 * w), cbr=5 * s)
    return fin(solve(C, q, BASE))
T = dict(
    # left fist hauled back and high, whole chassis twists away
    windup=Track(5, bx='-1 -3 -5 -6 -6.5', bz='-2 -4 -5 -5.5 -6', bp='-2 -5 -7 -8 -8', sy='6 13 18 20 20', cy='8 18 24 27 28', hy='-10 -22 -32 -36 -37', hp='0 4 6 6 6', lap='6 30 70 92 98', lao='14 36 54 60 62', lae='40 78 88 84 82', rap='8 18 26 30 30', rae='6 12 18 20 20', rfx='2 5 7 7 7', rfz='2 1 0 0 0', lfx='0 -3 -5 -6 -6', lfm='0 8 14 16 16', cbp='6 12 12 10 9', cfp='-4 -8 -8 -6 -6'),
    attack=Track(6, bx='5 11 11 9 5 1', bz='-4 -8 -8 -7 -4 -2', bp='6 12 12 9 5 1', sy='-6 -18 -19 -15 -7 -1', cy='-8 -24 -25 -20 -9 -1', hy='8 34 36 28 12 2', hp='-4 -10 -10 -8 -3 0', lap='90 84 80 64 34 6', lao='30 4 2 4 4 2', lat='0 8 10 8 4 0', lae='50 -6 -4 14 26 8', rap='10 -24 -28 -22 -10 0', rae='16 28 30 24 10 0', rao='6 16 18 14 6 0', rfx='11 14 14 13 8 0', rfz='3 0 0 0 1 0', lfx='-6 -8 -8 -6 -3 0', lfm='26 38 38 28 10 0', cbp='12 22 14 4 2 0', cfp='-8 0 4 4 2 0'),
    # brace, muzzle climbs to level; frame 2 = shot + recoil
    shoot=Track(6, bx='-1 0 -4 -5 -3 -1', bz='-3 -4 -5 -4.5 -3 -1.5', bp='-1 1 -5 -6 -3 -1', cy='14 18 11 11 11 4', hy='-12 -16 -8 -8 -10 -4', rap='34 48 58 60 44 14', rae='-6 -10 -4 0 0 0', rao='4 0 2 4 4 2', lap='10 30 40 38 24 8', lae='30 58 62 58 34 12', lat='6 16 18 16 8 0', lfx='4 6 6 6 4 1', rfx='-3 -5 -6 -6 -3 0', rfm='4 8 12 12 6 0', cbp='2 4 14 12 4 0', cfp='0 0 -10 -8 0 0', glow='.1 .3 .5 .2 0 0'),
    hit=Track(3, bx='-4 -5 -2', bz='-3 -4 -2', bp='-8 -8 -3', roll='-6 -8 -2', cy='12 16 5', np='-14 -10 -3', hp='-10 -8 0', hy='18 24 8', hr='14 18 6', lap='20 30 8', lao='24 30 8', lae='30 34 10', rap='-10 -14 -4', rao='14 18 5', lfx='-2 -3 0', rfx='-4 -5 -1', rfm='6 10 0', cbp='-8 4 0', cfp='-12 -6 0', glow='-.2 -.2 0'),
    # systems fail: knees give way, topples onto its back-side, furnace dies
    death=Track(10, bx='-3 -5 -5 -4 -3 -4 -7 -8 -8 -8', bz='-3 -4 -9 -15 -18 -20 -20 -19 -19.5 -19.5', bp='-6 -9 -4 4 6 -12 -44 -66 -62 -62', roll='-4 -6 4 8 4 -8 -18 -22 -22 -22', cp='-2 -4 8 18 22 8 -4 -6 -6 -6', np='-10 -10 10 24 28 6 -22 -32 -31 -31', hp='-8 -6 8 14 18 4 -14 -20 -19 -19', hy='16 20 6 -4 -8 6 18 26 26 26', hr='10 16 -8 -12 -10 0 10 16 16 16',
                lap='16 20 4 -4 -2 10 0 -16 -18 -18', lao='22 26 12 6 8 26 44 54 56 56', lae='30 34 16 8 8 16 16 12 14 14', rap='-6 -10 6 10 6 0 -10 -20 -24 -24', rao='12 16 8 4 8 20 30 36 38 38', rae='6 8 10 6 4 4 6 4 4 4',
                lfx='-1 -2 -3 -6 -8 0 8 8 8 8', rfx='-3 -5 -6 -9 -11 0 10 10 10 10', lfm='0 6 30 56 64 30 0 4 4 4', rfm='4 10 36 62 70 34 0 4 4 4', lfz='0 0 0 0 0 2 4 5 5 5', rfz='0 0 0 0 0 2 6 7 7 7', limp='0 0 0 0 .05 .35 .8 .9 .9 .9', cbp='-6 -4 10 16 8 -10 -14 -14 -14 -14', cfp='-8 -4 -8 -14 -14 6 14 12 12 12', glow='.2 -.3 .1 -.4 -.2 -.6 -.6 -1 -1 -1'),
)
tr = tracks(C, BASE, T); one = lambda nm: (lambda i, n, g: fin(tr(nm)(i, n, g)))
CLIPS = dict(idle=(6, True, idle), move=(10, True, move), windup=(5, False, one('windup')), attack=(6, False, one('attack')), shoot=(6, False, one('shoot')), hit=(3, False, one('hit')), death=(10, False, one('death')))
