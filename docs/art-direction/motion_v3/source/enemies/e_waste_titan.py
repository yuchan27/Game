from biped import *
NAME = 'waste_titan'; TILE = 296; ANCHOR = .66; STRIDE = 58; DUTY = .57
MATS = dict(
    copper=Mat('2a130c 57291a 8a4527 b8683a dc9358 f6cb93', noise=(3.4, .07), spec=.24, edge=.14, bias=-.17, crease=.35),
    iron=Mat('0d0a0a 1e1816 332a27 4c403b 695a51 8c7a6c', noise=(3.0, .08), alt=('0d0a0a 2a130c 40221a 57291a 8a4527 b8683a', 4.5, .70), spec=.20, edge=.13, bias=-.03, crease=.5),
    fire=Mat('a82805 e8590a ff9c1c ffd95a fff6c0', glow=True, prio=1.6, off='1e1816'),
    rivet=Mat('57291a dc9358 f6cb93', noise=None, spec=.3, prio=1.7, lines=False),
    hole=Mat('0d0a0a 1e1816', noise=None, lines=False),
)
# built at 1.9x scale: ~128 px tall on screen
J = dict(root=(-2, 0, 56), chest=(0, 0, 72), neck=(6, 0, 104), head=(9, 0, 107), hip=(-1, 17, 54), knee=(7, 23, 33), ankle=(-1, 25, 13), ball=(9, 27, 4), toe=(19, 29, 3.4),
         shoulder=(0, 34, 97), elbow=(-3, 46, 74), wrist=(5, 49, 49), hand=(9, 49, 34), chains=dict())
def rivets(c, b, pts, r=1.25): 
    for p in pts: c.ball(b, p, r, 'rivet', nu=7, nv=5)
def ring(c, b, ctr, ax, R, r, mat, n=22, tone=0, rv=0, flat=1.0):
    ctr = V(*ctr); d = unit(V(*ax)); X = unit(np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(0, 1, 0))); Y = np.cross(d, X); f = lambda a, q: ctr + (X * math.cos(a) + Y * math.sin(a) * flat) * q
    c.tube([f(a, R) for a in np.linspace(0, 2 * math.pi, n)], [r, r], b, mat, n=n * 2, seg=8, tone=tone, cap=False)
    for i in range(rv): c.ball(b, f(i * 2 * math.pi / rv + .2, R) + d * r * .9, 1.15, 'rivet', nu=7, nv=5)
def wheel(c, b, ctr, ax, R, k=6):
    ring(c, b, ctr, ax, R, R * .22, 'copper', n=16, tone=.04); ctr = V(*ctr); d = unit(V(*ax)); X = unit(np.cross(d, V(0, 0, 1) if abs(d[2]) < .9 else V(0, 1, 0))); Y = np.cross(d, X)
    c.lathe(b, ctr - d * 1.2, ctr + d * .3, [(0, R * .9), (1, R * .9)], 'hole', seg=14); c.ball(b, ctr + d * .5, R * .30, 'copper', tone=.1)
    for i in range(k): a = i * 2 * math.pi / k + .3; c.tube([ctr + d * .4, ctr + d * .4 + (X * math.cos(a) + Y * math.sin(a)) * R * .95], [R * .10, R * .10], b, 'copper', n=3, seg=5, tone=.05)
def hose(c, pts, r, b): c.tube(pts, [r, r], b, 'iron', n=36, seg=8, bandn=11, band=.14, bump=.10)
def build():
    c = Creature(NAME, MATS); skeleton(c, J); B = c.bones; c.bone('core', 'chest', (24, 0, 78))
    # boiler body
    c.flesh([('chest', 'E', (1, 0, 82), (24, 28, 25)), ('spine', 'E', (2, 0, 68), (20, 23, 15)), ('pelvis', 'E', (-1, 0, 57), (14, 18, 9))], 'iron', k=3, vox=2.0, tone=lambda v: -.14 * (np.abs(v[:, 2] - 67) < .9) + .02)
    c.lathe('chest', (4, 0, 95), (8, 0, 108), [(0, 22), (.25, 21.5, 'copper', .04), (.32, 19, 'copper', .08), (.7, 16, 'copper', .02), (.72, 14, 'iron'), (1, 12.5, 'iron')], 'copper', seg=26)
    for i in range(12): a = i * math.pi / 6; rivets(c, 'chest', [V(6.4 + 17.6 * math.cos(a) * .95, 17.8 * math.sin(a), 101.6 - 5.3 * math.cos(a) * .9)], 1.2)
    # furnace mouth: fire bed, bars, riveted copper ring
    F = V(25.5, 0, 77); ax = unit(V(1, 0, -.02)); i0 = len(c.V)
    c.ball('core', F + V(1.0, 0, 0), (2.6, 12.4, 12.4), 'fire', nu=18, nv=13, tone=-.50); 
    for y, z, r, t in [(-1.5, -4.5, 6.6, -.12), (5.5, -6.5, 4.0, -.26), (3.6, .5, 5.0, -.30)]: c.ball('core', F + V(2.6, y, z), (1.6, r * .8, r), 'fire', tone=t, nu=10, nv=8)
    for y in (-7.4, -3.7, 0, 3.7, 7.4): h = math.sqrt(max(1, 12.2 ** 2 - y * y)); c.tube([F + V(3.6, y, -h), F + V(5.6, y, 0), F + V(3.6, y, h)], [.95, .95], 'chest', 'iron', n=7, seg=6, tone=-.05)
    ring(c, 'chest', F + V(2.6, 0, 0), ax, 14.4, 2.9, 'copper', n=26, rv=12); c.lathe('chest', F - V(9, 0, 0), F + V(.6, 0, 0), [(0, 17.5), (.8, 16.6), (1, 14.5)], 'iron', seg=26, tone=.04)
    wheel(c, 'spine', (21.5, 0, 57.6), (1, 0, -.35), 5.2)
    for s in (1, -1):
        c.tube([(20.5, 15 * s, 86), (22.4, 17 * s, 79), (20.4, 19.5 * s, 72), (13, 23 * s, 68)], [2.0, 2.0], 'chest', 'copper', n=12, seg=7, tone=-.02); rivets(c, 'chest', [(17, 17 * s, 93), (12, 24 * s, 86), (17, 20 * s, 66)], 1.6)
        hose(c, [(5, 22 * s, 73), (9, 27 * s, 64), (6, 25 * s, 54), (0, 18 * s, 50)], 2.9, ['chest', 'spine', 'pelvis'])
        hose(c, [(-19, 15 * s, 90), (-26, 17 * s, 82), (-25, 17 * s, 71), (-17, 14 * s, 63)], 2.8, ['chest', 'chest', 'spine'])
    # back: gearbox, valve, vent, twin smoke stacks
    c.rbox('chest', (-20, 0, 85), (7.5, 16.5, 13), 'iron', tone=.03); c.rbox('chest', (-20.6, 0, 98), (8, 17.4, 2.2), 'copper', tone=.02); c.rbox('chest', (-20.6, 0, 72.5), (8, 17.2, 2), 'copper')
    wheel(c, 'chest', (-28.6, 0, 85.5), (-1, 0, .05), 7.2); rivets(c, 'chest', [(-28.8, y, z) for y in (-14, 14) for z in (76, 94)], 1.4)
    c.rbox('spine', (-19.6, 0, 64), (3.4, 7, 5.6), 'copper', tone=.02); c.rbox('spine', (-22.4, 0, 64), (1.6, 5, 3.8), 'fire', tone=-.25)
    for y in (-2.7, 0, 2.7): c.tube([(-24.6, y, 60), (-24.6, y, 68)], [.75, .75], 'spine', 'hole', n=3, seg=5)
    for s in (1, -1):
        a, b = V(-19.5, 9.6 * s, 95), V(-20.5, 9.8 * s, 131); c.lathe('chest', a, b, [(0, 7.6, 'iron'), (.14, 7.8, 'copper', .05), (.2, 7.4, 'copper', .05), (.21, 6.0, 'iron'), (.62, 5.8, 'iron'), (.63, 6.6, 'copper', .08), (.68, 6.6, 'copper', .05), (.69, 5.5, 'iron'), (.86, 5.5, 'iron'), (.87, 7.0, 'copper', .1), (.98, 7.0, 'copper', .08), (1, 6.2, 'copper', .16), (1.0, 4.8, 'hole')], 'iron', seg=18)
        for k in range(4):
            an = k * math.pi / 2 + .78; o = V(math.cos(an), math.sin(an), 0) * 5.7; c.ball('chest', a + (b - a) * .42 + o, (1.1, 1.1, 5.2), 'fire', tone=-.3, nu=7, nv=6, e=.6) if k % 1 == 0 else None
    # helm: copper dome over a lit visor slot
    c.lathe('head', (9, 0, 105), (10.5, 0, 117), [(0, 11.4, 'iron'), (.12, 11.8, 'copper', .05), (.24, 11.6, 'copper', .05), (.25, 10.4, 'iron'), (.80, 10.4, 'iron'), (.81, 11.8, 'copper', .08), (1, 11.4, 'copper', .08)], 'iron', seg=22)
    c.flesh([('head', 'E', (10.5, 0, 117), (11.2, 11.0, 8.4))], 'copper', vox=1.3); c.ball('head', (11, 0, 125.4), (2.4, 2.4, 2.2), 'copper', tone=.12)
    for an in (-.88, -.44, 0, .44, .88): c.ball('head', V(9.8, 0, 111.2) + V(math.cos(an), math.sin(an), 0) * 10.3, (1.5, 1.5, 3.4), 'fire', tone=-.24, nu=8, nv=6, e=.6)
    for s in (1, -1): c.lathe('head', (9.5, 9.5 * s, 112), (9.5, 13 * s, 112), [(0, 4), (.7, 4), (1, 2.6)], 'copper', tone=.06)
    rivets(c, 'head', [V(9, 0, 107.4) + V(math.cos(a), math.sin(a), 0) * 12 for a in np.linspace(0, 5.5, 8)], 1.1)
    for n, s in SIDES:
        S, E, W, H = (np.array(mirror(J[k]) if s < 0 else J[k], float) for k in ('shoulder', 'elbow', 'wrist', 'hand')); a = n + 'a'
        # great copper pauldron
        c.flesh([(a + '1', 'E', S + V(0, 3 * s, -1), (15.6, 13.6, 13))], 'copper', vox=1.6, carve=[(a + '1', S + V(-22, 7 * s, -16), S + V(22, 7 * s, -16), 11, 11)])
        an = np.linspace(-2.9, 1.3, 14); R = [S + V(15.8 * math.cos(t), -4.5 * s, -1 + 12.0 * math.sin(t)) for t in np.linspace(-.35, math.pi + .35, 13)]
        c.tube(R, [1.9, 1.9], a + '1', 'copper', n=26, seg=6, tone=.05)
        rim = [S + V(15.4 * math.cos(t), (3 + 13.2 * math.sin(t)) * s, -5.0) for t in np.linspace(-.25, math.pi + .25, 13)]; c.tube(rim, [2.1, 2.1], a + '1', 'copper', n=26, seg=6, tone=.06); rivets(c, a + '1', rim[1::2], 1.25); rivets(c, a + '1', [q + V(0, .4 * s, 1.6) for q in R[2:-1:2]], 1.2)
        c.flesh([(a + '1', S + V(0, 4 * s, -5), E, 8, 6.6)], 'iron', vox=1.6); ring(c, a + '1', S * .35 + E * .65, E - S, 7.6, 1.5, 'copper', n=14); c.ball(a + '2', E, (7.6, 7.2, 7.6), 'iron', tone=.05, nu=14, nv=10); ring(c, a + '2', E, (0, 1, 0), 6.8, 1.5, 'copper', n=14, tone=.04)
        # slab forearm: riveted iron box with copper corners, wheel, blocky fist
        d = unit(W - E); X = unit(np.cross(V(0, 1, 0), d)); Rm = np.stack([X, np.cross(d, X), d], 1); mid = E * .36 + W * .64
        c.rbox(a + '2', mid, (10.4, 10.0, 13.6), 'iron', R=Rm, e=.22, tone=.05); c.rbox(a + '2', mid - d * 11.6, (11.6, 11.0, 2.4), 'copper', R=Rm, e=.22); c.rbox(a + '2', mid + d * 11.8, (11.4, 10.9, 2.3), 'copper', R=Rm, e=.22, tone=.03)
        c.rbox(a + '2', mid, (3.0, 10.9, 12), 'copper', R=Rm, e=.22, tone=-.02)
        P = lambda x, y, z: mid + Rm @ V(x, y, z); rivets(c, a + '2', [P(q, 10.4 * s, z) for q in (-7, 7) for z in (-6, 0, 6)] + [P(10.8, q, z) for q in (-6, 0, 6) for z in (-6, 6)] + [P(-10.8, q, z) for q in (-6, 6) for z in (-6, 6)] + [P(q, 11.2 * s, z) for q in (-7, 0, 7) for z in (-11.6, 11.8)], 1.25)
        wheel(c, a + '2', P(0, 11.6 * s, -9), Rm @ V(0, s, 0), 6.4)
        c.rbox(a + '3', H + V(0, 0, 2.6), (8.4, 8.6, 6.8), 'iron', e=.35, tone=.02)
        for i in range(4):
            y = -6 + 4 * i; c.rbox(a + '3', H + V(6.6, y, -2.0), (3.6, 1.9, 4.4), 'iron', e=.4, tone=.08); c.rbox(a + '3', H + V(9.0, y, .8), (1.8, 1.7, 1.9), 'copper', e=.5, tone=-.02)
        c.rbox(a + '3', H + V(3.0, -9.2 * s, .5), (5, 2.2, 2.8), 'iron', e=.4, tone=.06)
        # legs
        L_ = [B[f'{n}l{i}']['head'] for i in (1, 2, 3, 4)] + [B[n + 'l4']['tail']]; l = n + 'l'
        c.flesh([(l + '1', L_[0], L_[1], 11.5, 8.2)], 'iron', vox=1.7); d1 = unit(L_[1] - L_[0]); ring(c, l + '1', L_[0] * .62 + L_[1] * .38, d1, 11.0, 2.7, 'copper', n=18, tone=.03, rv=8)
        c.ball(l + '2', L_[1], (8.8, 8.4, 8.8), 'iron', tone=.05, nu=16, nv=11); ring(c, l + '2', L_[1], (0, 0, 1), 8.6, 1.4, 'copper', n=16, tone=.05); wheel(c, l + '2', L_[1] + V(0, 8.8 * s, 0), (0, s, 0), 4.2, 4)
        c.lathe(l + '2', L_[1] + V(-1, 0, -5), L_[2] + V(0, 0, -1), [(0, 7.6), (.15, 8.4, 'iron', .02), (.55, 9.2, 'iron'), (.56, 10.4, 'copper', .06), (.76, 10.8, 'copper', .04), (.77, 9.6, 'iron'), (1, 10.6, 'iron')], 'iron', seg=20)
        c.flesh([(l + '3', L_[2] + V(-1, 0, -1), L_[3] + V(-2, 0, 4), 9.4, 7.4), (l + '3', L_[2] + V(-6, 0, -7.5), L_[3], 5.6, 6)], 'iron', k=1.5, vox=1.7); c.tube([L_[2] + V(6.6, -10.4 * s, -5), L_[2] + V(9.2, -5 * s, .4), L_[2] + V(9.8, 2 * s, .8), L_[2] + V(6.4, 10.0 * s, -4.6)], [2.4, 2.4], l + '3', 'copper', n=12, seg=6, tone=.05, flat=1.3)
        c.rbox(l + '3', V((L_[2][0] + L_[3][0]) / 2 - 2.6, L_[2][1] + .8 * s, 2.0), (12.5, 10.6, 2.4), 'copper', e=.35, tone=.0); rivets(c, l + '3', [V(L_[2][0] + q, L_[2][1] + 11.6 * s, 2.4) for q in (-7, 0, 7)], 1.2)
        for i in range(4): c.rbox(l + '4', V(L_[4][0] - 6.6 - .7 * abs(i - 1.5), L_[4][1] + (-5.6 + 3.7 * i) - 1.0 * s, 6.0), (4.6, 1.75, 3.4), 'iron', e=.45, tone=.08)
        c.rbox(l + '4', V(L_[4][0] - 6.4, L_[4][1] - 1.0 * s, 2.0), (6.4, 9.6, 2.2), 'copper', e=.35, tone=.03)
    c.tips = dict(l=(c.bones['la3']['tail'], 5.5), r=(c.bones['ra3']['tail'], 5.5)); return c
C = build(); FEET = feet(C); PLANTED = planted(DUTY); MUZ = V(30, 0, 77)
BASE = dict(bz=-1.5, np=-4, hp=-10, lap=2, lae=6, lao=3, rap=2, rae=6, rao=3)
def fin(q):
    p = solve(C, q, BASE); p.done(); p.muzzle = p.pt('chest', MUZ); q = Fr(q); k = 1 + q.core; at = C.bones['core']['head']; M = np.eye(4); M[1, 1] = M[2, 2] = min(k, 1.02); M[0, 0] = k; M[:3, 3] = at * (1 - np.array([k, min(k, 1.02), min(k, 1.02)])); p.D['core'] = p.D['core'] @ M; return p
def idle(i, n, g):
    w = 2 * math.pi * i / n; b = math.sin(w)
    return fin(dict(bz=-1.1 + 1.1 * b, cp=1.3 * b, hp=-2 * b, hy=[0, 0, 5, 5, -5, -5][i], lae=3 * b, rae=3 * b, lao=1.4 * b, rao=1.4 * b, lap=1.5 * math.cos(w), rap=1.5 * math.cos(w), glow=[0, .10, .18, .10, 0, -.06][i]))
def move(i, n, g):
    t = i / n; w = 2 * math.pi * t; f = walk_feet(t, g, STRIDE, DUTY, 9, heel=24, toe=10); s = math.sin(w + .5); c2 = math.cos(2 * w + .6)
    return fin(dict(f, bz=-5.5 - 5 * (g - 1) - 2.6 * max(-.5, c2), by=-5 * math.cos(w - .6), roll=5 * math.cos(w - .6), bp=3, py=-7 * s, sy=4 * s, cy=8 * s, cr=-4 * math.cos(w - .6), hy=-9 * s, hp=2 * c2,
                    lap=-20 * s, lae=10 - 9 * s, lao=5, rap=20 * s, rae=10 + 9 * s, rao=5, glow=.10 * math.sin(2 * w)))
T = dict(
    # right fist cocked far back and high, furnace brightens
    windup=Track(5, bx='-3 -7 -10 -11 -12', bz='-3 -6 -8 -8.5 -9', bp='-2 -5 -8 -9 -9', sy='-6 -13 -18 -20 -21', cy='-6 -14 -18 -20 -21', hy='10 20 30 34 35', rap='4 40 78 92 96', rao='12 34 52 58 60', rae='34 66 82 84 84', lap='14 30 40 44 44', lao='8 14 18 18 18', lae='20 34 40 42 42', lfx='4 9 12 12 12', lfz='4 2 0 0 0', rfx='-2 -5 -8 -8 -8', rfm='4 8 12 12 12', glow='.03 .07 .11 .15 .17'),
    # wide haymaker across the front
    attack=Track(6, bx='8 20 21 17 9 2', bz='-7 -13 -13 -11 -6 -2', bp='7 14 14 11 6 1', sy='6 18 20 15 7 1', cy='8 24 27 20 9 1', hy='-10 -34 -38 -28 -12 -2', hp='-4 -10 -10 -8 -3 0', rap='92 78 66 50 26 5', rao='32 2 -6 -4 2 0', rae='44 0 4 18 22 5', rat='6 24 34 26 10 0', lap='10 -22 -26 -20 -10 0', lao='16 24 26 20 10 2', lae='30 30 28 22 12 2', lfx='18 22 22 21 12 2', lfz='5 0 0 0 2 0', rfx='-9 -12 -12 -10 -4 0', rfm='22 32 32 24 8 0', glow='.2 .1 .05 0 0 0'),
    # leans back, chest furnace flares, belches fire at frame 2 with a recoil step
    shoot=Track(6, bx='-4 -7 6 3 0 0', bz='-4 -6 -6 -5 -3 -1', bp='-8 -14 8 4 1 0', cp='-3 -5 5 2 0 0', hp='4 8 -10 -6 -2 0', lap='-10 -24 -34 -26 -12 0', rap='-10 -24 -34 -26 -12 0', lao='14 28 38 30 14 2', rao='14 28 38 30 14 2', lae='24 40 30 24 14 4', rae='24 40 30 24 14 4', lfx='6 8 8 8 4 0', lfz='3 0 0 0 1 0', rfx='-4 -6 -6 -6 -2 0', rfm='5 8 14 10 2 0', core='.3 .7 2.1 1.0 .3 0', glow='.1 .2 .3 .18 .06 0'),
    # both fists overhead (0-2), smash (3), hold with aftershock (4-5), rise (6-7)
    slam=Track(8, bx='-4 -8 -8 14 16 15 9 2', bz='-3 -4 0 -20 -21 -19 -10 -3', bp='-6 -13 -15 20 22 20 10 2', sp='-2 -6 -6 10 11 10 5 0', cp='-2 -6 -8 12 14 12 6 0', np='0 4 6 -14 -16 -14 -6 0', hp='0 6 8 -16 -18 -16 -8 0', lap='60 128 158 58 46 46 30 5', rap='60 128 158 58 46 46 30 5', lao='16 16 10 0 -2 0 4 0', rao='16 16 10 0 -2 0 4 0', lae='40 44 40 -4 -4 0 16 5', rae='40 44 40 -4 -4 0 16 5', lat='4 10 14 12 12 12 6 0', rat='4 10 14 12 12 12 6 0', lfx='4 8 9 12 12 12 8 1', rfx='-3 -5 -5 -7 -7 -7 -4 0', rfm='4 8 10 24 26 24 10 0', lfy='2 3 3 4 4 4 2 0', rfy='2 3 3 4 4 4 2 0', glow='.05 .12 .2 .22 .1 .05 0 0'),
    hit=Track(3, bx='-6 -7 -3', bz='-4 -5 -2', bp='-8 -7 -3', roll='-4 -6 -2', cy='10 13 4', hy='16 20 6', hp='-8 -6 0', hr='10 12 4', lap='18 24 8', lao='18 24 8', lae='22 26 8', rap='-8 -10 -4', rao='14 18 6', lfx='-2 -3 0', rfx='-5 -6 -2', rfm='5 8 0', glow='-.35 -.25 0'),
    # knees buckle, boiler flares, whole machine pitches onto its face, fire goes out
    death=Track(10, bx='-6 -8 -8 -5 0 8 14 14 14 14', bz='-4 -5 -14 -24 -26 -28 -27 -25 -26 -26', bp='-8 -11 -6 6 14 44 74 70 73 73', roll='-4 -6 -4 2 6 8 7 6 6 6', cy='8 12 8 0 -2 0 2 2 2 2', np='-6 -4 6 16 14 0 -8 -10 -10 -10', hp='-8 -6 8 20 18 0 -14 -16 -16 -16', hy='12 16 4 -6 -4 8 18 20 20 20',
                lap='18 24 12 0 8 60 92 96 94 94', lao='20 28 18 10 14 30 42 46 46 46', lae='24 30 20 10 14 24 14 8 8 8', rap='-6 -10 0 6 10 50 76 80 78 78', rao='16 22 14 8 12 26 36 38 38 38', rae='10 16 14 10 12 24 26 22 22 22', lfx='-2 -4 -8 -16 -22 -20 -8 -8 -8 -8', rfx='-6 -9 -14 -22 -28 -26 -10 -10 -10 -10', lfm='0 6 28 58 70 66 40 40 40 40', rfm='6 12 38 64 74 70 40 40 40 40', limp='0 0 0 0 0 .3 1 1 1 1', lfy='0 0 1 2 3 4 5 5 5 5', rfy='0 0 1 2 3 4 5 5 5 5', core='.2 .5 1.1 .5 .8 .1 0 0 0 0', glow='.05 .2 .28 .05 .2 -.1 -.4 -.5 -.7 -1'),
)
tr = lambda nm: (lambda i, n, g: fin(T[nm].at(i)))
CLIPS = dict(idle=(6, True, idle), move=(10, True, move), windup=(5, False, tr('windup')), attack=(6, False, tr('attack')), shoot=(6, False, tr('shoot')), slam=(8, False, tr('slam')), hit=(3, False, tr('hit')), death=(10, False, tr('death')))
