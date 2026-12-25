from biped import *
NAME = 'rot_wing'; TILE = 192; ANCHOR = .70; STRIDE = 60
FLY = 13        # hover height of the feet above the ground origin (px of world z)
MATS = dict(
    flesh=Mat('1a0f0b 38231a 5c3c2b 84583d ae7f58', noise=(1.9, .11), edge=.12, bias=.0),
    bone=Mat('38231a 5c3c2b 84583d ae7f58 d6ab7d f0dcb6', noise=(2, .05), edge=.12, prio=1.15, bias=-.12),
    skull=Mat('5c3c2b 84583d ae7f58 d6ab7d f0dcb6', noise=(2, .05), edge=.12, prio=1.3, bias=-.02),
    wing=Mat('1f0d0a 431c16 6b3024 8f4632 ad6248', noise=(3.0, .10), edge=.05, bias=.17, crease=2.6, thin=True),
    horn=Mat('1a0f0b 33241b 5a4433 806650', noise=None, edge=.10, prio=1.3),
    rag=Mat('14100d 2a231b 463a2a 6b2f1c', noise=(2, .12), edge=.06, crease=.5),
    rust=Mat('2b130b 5c2c16 824d28 a3764a c9a070', noise=(1.8, .10), spec=.25, edge=.14, crease=.4),
    hole=Mat('0b0605', noise=None, lines=False, prio=1.6), ember=Mat('c2410c ffb347', glow=True, prio=2.6, off='0b0605'),
)
wl = [(-6, 5, 52), (-12, 13, 65), (-14, 26, 66), (-15, 41, 54)]      # shoulder, elbow, wrist, tip of leading finger
J = dict(root=(-2, 0, 32), chest=(-1, 0, 41), neck=(6, 0, 52), head=(14, 0, 56), hip=(-2, 5, 31), knee=(6, 8, 21), ankle=(-3.5, 8.5, 11), ball=(1.5, 9, 3), toe=(7, 9.6, 1.4),
         shoulder=(3, 10, 49), elbow=(-2, 14.5, 38), wrist=(4, 16, 28), hand=(6, 16, 24.5), chains=dict(cf=('pelvis', [(4, 0, 32), (5, 0, 26), (5, 0, 20)]), cb=('pelvis', [(-6, 0, 32), (-8, 0, 25), (-8, 0, 17)])))
def build():
    c = Creature(NAME, MATS); skeleton(c, J); B = c.bones; c.bone('can', 'pelvis', (-3, -8.5, 32), (-3, -10, 22)); c.bone('neck2', 'neck', (10, 0, 54), (14, 0, 56)); B['head']['parent'] = 'neck2'; c.order.remove('head'); c.order.append('head')
    for n, s in SIDES:
        p = [V(x, y * s, z) for x, y, z in wl]; c.bone(n + 'w1', 'chest', p[0], p[1]); c.bone(n + 'w2', n + 'w1', p[1], p[2])
        for k, tip in enumerate([(-15, 43, 52), (-17, 37, 36), (-17, 27, 27), (-15, 17, 28)]):      # four fingers fan from the wrist, two joints each
            t = V(tip[0], tip[1] * s, tip[2]); m = p[2] * .52 + t * .48 + V(-1.5, 2.2 * s * (1 - k * .4), 3 - k); c.bone(f'{n}f{k}a', n + 'w2', p[2], m); c.bone(f'{n}f{k}b', f'{n}f{k}a', m, t)
    # gaunt torso
    pr = [('pelvis', 'E', (-2, 0, 32), (4.8, 5.8, 4)), ('spine', (-2.4, 0, 34), (-1.5, 0, 40), 3.6, 4.6), ('chest', 'E', (0, 0, 46), (6.8, 7.6, 7.6), 24), ('chest', (2, 0, 50), (7, 0, 53), 5, 3.6), ('neck', (6, 0, 52.5), (10, 0, 54.5), 3.4, 2.8), ('neck2', (10, 0, 54.5), (15, 0, 57), 2.8, 2.8)]
    for s in (1, -1): pr += [('chest', (-3, 3 * s, 51), (2.6, 9 * s, 49.5), 3.0, 3.2)]
    cv = [q for i in range(4) for s in (1, -1) for q in (('chest', (7.2 - i * 1.3, 1.5 * s, 48.6 - i * 2.7), (2.6 - i, 8.0 * s, 49.6 - i * 2.7), 1.0, 1.0), ('chest', (2.6 - i, 8 * s, 49.6 - i * 2.7), (-7.5, 2.5 * s, 51 - i * 2.6), .95, .9))]
    c.flesh(pr, 'flesh', k=.9, vox=.9, carve=cv); 
    for x, z in [(-7.2, 44), (-6.8, 47), (-5.6, 50), (-3, 53), (2, 55.2), (7, 56.4)]: c.spike('chest' if x < 6 else 'neck', (x + 1.4, 0, z - .5), (x - 1.8, 0, z + 1.9), 1.5, 'bone', tone=-.05)
    c.tube([(-7.0, -5, 52), (0, -7.6, 54), (6.6, -2, 47.5), (5.6, 5, 41), (-3, 7.4, 39)], [1.2, 1.2], 'chest', 'rust', n=18, seg=6, tone=-.12); c.tube([(-7.0, -5, 52), (-8, 0, 46), (-3, 7.4, 39)], [1.2, 1.2], 'chest', 'rust', n=10, seg=6, tone=-.12)
    # horned beast skull
    i0 = len(c.V)
    c.flesh([('head', 'E', (16.5, 0, 59.4), (5.2, 4.5, 4.4)), ('head', (19, 0, 58.6), (26, 0, 53.2), 3.2, 1.8), ('head', (26, 0, 53.4), (27.4, 0, 50.6), 1.7, .7), ('head', (18.5, 2.8, 61), (22, 2.4, 59.2), 1.4, 1), ('head', (18.5, -2.8, 61), (22, -2.4, 59.2), 1.4, 1), ('head', (15, 3.2, 56.6), (19.5, 2.4, 55.4), 1.7, 1.2), ('head', (15, -3.2, 56.6), (19.5, -2.4, 55.4), 1.7, 1.2)], 'skull', k=.6, vox=.7,
            carve=[('head', 'E', (20.2, 3.8, 58.4), (2.2, 1.9, 1.9)), ('head', 'E', (20.2, -3.8, 58.4), (2.2, 1.9, 1.9)), ('head', (25.6, 1.4, 54.4), (24.6, 1.6, 55), .8, .7), ('head', (25.6, -1.4, 54.4), (24.6, -1.6, 55), .8, .7)], tone=lambda v: .06 * np.clip((v[:, 2] - 55) / 5, -1, 1) + .06 * (np.abs(v[:, 1]) < .6))
    for s in (1, -1):
        c.ball('head', (21.0, 2.7 * s, 59.6), (2.0, 1.5, 1.7), 'hole'); c.ball('head', (22.4, 3.4 * s, 60.0), .7, 'ember')
        c.horn('head', [(15, 3 * s, 62.5), (11.6, 5.6 * s, 65.6), (8.2, 7.6 * s, 70), (8.2, 7.2 * s, 75), (10.8, 5.6 * s, 79)], 2.2, .4, 'horn', bands=8, band=.16)
    c.flesh([('head', (16, 0, 54.6), (23, 0, 52.2), 1.6, .8)], 'bone', vox=.8, tone=lambda v: -.15)
    c.scale_parts(i0, (14, 0, 57), 1.06)
    # belt, rags, chain and canister
    c.lathe('pelvis', (-2, 0, 31.4), (-2, 0, 35), [(0, 5.8), (.2, 6.5), (.8, 6.5), (1, 5.9)], 'rust', flat=1.15, ref=(1, 0, 0), tone=-.08); c.ball('pelvis', (4.7, 0, 33.2), (.9, 2, 1.7), 'rust', tone=.12)
    c.cloth(['pelvis', 'cf1', 'cf2'], [(3.6, -4.4, 32), (4.8, 0, 32), (3.6, 4.4, 32)], (.05, 0, -1), 13, 'rag', rag=.7, seed=3, out=(1, 0, 0), nv=6); c.cloth(['pelvis', 'cb1', 'cb2'], [(-4, 6.4, 32), (-8.2, 2, 32), (-8.2, -2, 32), (-4, -6.4, 32)], (-.1, 0, -1), 16, 'rag', rag=.65, seed=6, out=(-1, 0, 0), nv=6)
    q = V(-3, -10.4, 0); c.lathe('can', q + V(0, 0, 18.5), q + V(0, 0, 30.5), [(0, 3.2), (.05, 3.9, 'rust', .1), (.16, 3.9, 'rust', .06), (.18, 3.5), (.80, 3.5), (.82, 3.9, 'rust', .1), (.90, 3.8, 'rust', .08), (1, 2.0, 'rust', .05)], 'rust', seg=14, tone=.02); c.lathe('can', q + V(0, 0, 30.4), q + V(0, 0, 32.4), [(0, 1.3), (1, 1.3)], 'bone', tone=-.1)
    c.rbox('can', q + V(0, -3.6, 24.5), (1.7, .5, 2.2), 'horn', tone=.2)
    for i in range(9): t = i / 8; c.ball('can', (3 - 11 * t, -7.6 - 3.2 * math.sin(math.pi * t), 31.6 - 8.5 * math.sin(math.pi * t) * (.8 if i % 2 else .92)), (.95, .75, .95), 'rust', tone=.10 * (i % 2), nu=6, nv=5)
    # wings: bones first, then ragged membrane between the fingers
    for n, s in SIDES:
        P = [B[n + 'w1']['head'], B[n + 'w2']['head'], B[n + 'w2']['tail']]; w1, w2 = n + 'w1', n + 'w2'
        c.flesh([(w1, P[0], P[1], 2.1, 1.3), (w1, 'E', P[0] * .75 + P[1] * .25, (2.4, 2.4, 2.4)), (w1, P[1], P[1], 1.9, 1.9), (w2, P[1], P[2], 1.3, 1.1), (w2, P[2], P[2], 1.7, 1.7)], 'bone', k=.6, vox=.85); c.spike(w2, P[2] + V(0, 0, 1), P[2] + V(3.4, 1.5 * s, 5.6), 1.2, 'horn')
        fing = []
        for k in range(4):
            a, b = f'{n}f{k}a', f'{n}f{k}b'; p0, p1, p2 = B[a]['head'], B[b]['head'], B[b]['tail']; r = 1.0 - .08 * k
            c.tube([p0, p0 * .5 + p1 * .5, p1, p1 * .45 + p2 * .55 + V(0, .8 * s, 0), p2], [r, r * .9, r * 1.0, r * .7, .3], [a, a, b, b], 'bone', n=15, seg=6); c.ball(b, p1, r * 1.25, 'bone', tone=.05, nu=7, nv=5); fing.append((a, b, p0, p1, p2))
        # rows of (point, weights) along each strut; the last strut is the arm root/flank
        def strut(k, q):
            if k < 4:
                a, b, p0, p1, p2 = fing[k]; q2 = q * 2; return (p0 + (p1 - p0) * q2, {a: 1.0}) if q2 <= 1 else (p1 + (p2 - p1) * (q2 - 1), {b: 1.0} if q2 > 1.15 else {a: .5, b: .5})
            pts = [(P[1], {w1: 1.0}), (P[0] * .6 + P[1] * .4, {w1: 1.0}), (V(-6.4, 5.4 * s, 44), {'chest': 1.0}), (V(-6.5, 5.6 * s, 37), {'spine': 1.0})]; q3 = q * 3; i = min(2, int(q3)); f = q3 - i
            m = {}; 
            for kk, vv in pts[i][1].items(): m[kk] = m.get(kk, 0) + vv * (1 - f)
            for kk, vv in pts[i + 1][1].items(): m[kk] = m.get(kk, 0) + vv * f
            return pts[i][0] * (1 - f) + pts[i + 1][0] * f, m
        rs = np.random.RandomState(4); nu, nv = 9, 13
        for k in range(4):
            vs, wt, tn = [], [], []; part_len = 1.0
            for i in range(nu):
                u = i / (nu - 1); sc = 1 - (.20 + .05 * k) * math.sin(math.pi * u) - (.09 * abs(math.sin(u * 9 + k)) if 0 < u < 1 else 0)      # scalloped, torn trailing edge
                for j in range(nv):
                    q = j / (nv - 1) * sc; (pa, wa), (pb, wb) = strut(k, q), strut(k + 1, q); x = pa * (1 - u) + pb * u + V(-1.6 * math.sin(math.pi * u) * q, 0, 0); m = {}
                    for kk, vv in wa.items(): m[kk] = m.get(kk, 0) + vv * (1 - u)
                    for kk, vv in wb.items(): m[kk] = m.get(kk, 0) + vv * u
                    vs.append(x); wt.append(m); tn.append(.12 * math.cos(2 * math.pi * u) - .16 * q + .02 + (.05 if j == nv - 1 else 0))
            f = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1) if not (rs.rand() < .035 and 4 < j < nv - 2 and 0 < i < nu - 2)]
            names = sorted({a for m in wt for a in m}); c.add(vs, f, {a: np.array([m.get(a, 0) for m in wt]) for a in names}, 'wing', np.array(tn))
        # thin arms, bird legs with talons
        S, E, W, H = (np.array(mirror(J[k]) if s < 0 else J[k], float) for k in ('shoulder', 'elbow', 'wrist', 'hand')); a = n + 'a'
        c.flesh([(a + '1', 'E', S, (3.1, 2.9, 3.3)), (a + '1', S, E, 2.1, 1.35), (a + '2', E, W, 1.6, 1.15), (a + '2', E, E, 1.8, 1.8), (a + '3', W, H, 1.4, 1.9)], 'bone', k=.6, vox=.85, tone=lambda v: -.10)
        for y in (-1.4, 0, 1.4): c.tube([H + V(.8, y * s, -.6), H + V(2.6, y * 1.6 * s, -3), H + V(1.8, y * 1.6 * s, -5.6)], [.95, .8, .25], a + '3', 'bone', n=6, seg=5, tone=-.12)
        L_ = [B[f'{n}l{i}']['head'] for i in (1, 2, 3, 4)] + [B[n + 'l4']['tail']]; l = n + 'l'
        c.flesh([(l + '1', L_[0], L_[1], 3.5, 2.0), (l + '2', L_[1], L_[2], 2.0, 1.25), (l + '2', L_[1], L_[1], 2.3, 2.3), (l + '3', L_[2], L_[3], 1.6, 1.7), (l + '3', L_[2], L_[2], 1.9, 1.9)], 'bone', k=.7, vox=.85, tone=lambda v: -.10)
        for y, L in ((-3.4, .8), (0, 1.1), (3.4, .85)):
            t0, t1 = L_[3], L_[3] + (L_[4] - L_[3]) * L + V(0, y, 0); c.tube([t0, (t0 + t1) / 2 + V(0, 0, 1.2), t1], [1.5, 1.2, 1.0], l + '4', 'bone', n=7, seg=6, tone=-.06); c.spike(l + '4', t1 + V(-.4, 0, .3), t1 + V(2.8, y * .2, -2.0), 1.0, 'horn', tone=.15)
        c.spike(l + '4', L_[3], L_[3] + V(-4.4, 0, -1), 1.2, 'horn', tone=.1)
    return c
C = build(); FEET = None; PLANTED = None
# hover pose: body pitched forward, legs trailing
BASE = dict(bz=FLY, bp=14, np=-8, hp=-18, lap=4, lae=22, lao=10, rap=4, rae=22, rao=10, lfx=-7, rfx=-10, lfz=FLY + 4, rfz=FLY + 1.5, lfm=34, rfm=42, cbp=6)
def fin(q, base=BASE):
    q = Fr(q); p = solve(C, q, base); g = q.ground
    for n, s in SIDES:       # wing: up = flap angle (+ raises), sw = sweep back, fo = fold 0 open .. 1 closed against the back
        k = n + 'w'; up, sw, fo = q.get('up', 0) + q.get(k + 'up', 0), q.get('sw', 0) + q.get(k + 'sw', 0), q.get('fo', 0) + q.get(k + 'fo', 0); lag = q.get('lag', 0)
        p.fk(k + '1', up * s, 0, sw * s); p.fk(k + '2', (up * .35 + lag * .5 - fo * 20) * s, 0, (fo * 34) * s)
        for i in range(4):
            f = n + 'f' + str(i); p.fk(f + 'a', (lag + up * .12 - fo * (58 - 14 * i)) * s, 0, fo * 14 * s); p.fk(f + 'b', (lag * .8 - fo * 6) * s, 0, 0)
    c = -(math.radians(14)); p.fk('can', q.canr, q.canp - (q.get('bp', 0) + base.get('bp', 0)) * .7); p.fk('neck2', 0, q.np * .4, q.ny * .5); p.fk('head', q.hr, q.hp + base.get('hp', 0), q.hy)
    p.done(); return p
def flap(t, amp=1.0):
    """wing-beat: fast down-stroke with open membrane, folded recovery"""
    w = 2 * math.pi * t; u = math.cos(w) + .22 * math.cos(2 * w); return dict(up=(-5 + 34 * u) * amp, lag=(24 if math.sin(w) > 0 else 10) * math.sin(w) * amp, fo=-.04 + .16 * max(0, -math.sin(w)) , sw=8 * math.sin(w) * amp), -math.sin(w - .5)
def idle(i, n, g):
    t = i / n; f, b = flap(t, .85); w = 2 * math.pi * t
    return fin(dict(f, bz=2.8 * b, cp=2 * b, np=-3 * b, hp=2 * b, hy=[0, 0, 6, 8, 4, 0][i], lap=4 * b, rap=-4 * b, lfz=2.8 * b + 1.2 * math.sin(w - 1), rfz=2.8 * b + 1.5 * math.sin(w - 1.6), lfm=5 * b, rfm=5 * b, cbp=6 * b, cfp=6 * b, canp=5 * math.sin(w - 1)))
def move(i, n, g):
    t = i / n; f, b = flap(t, 1.05); w = 2 * math.pi * t
    return fin(dict(f, bz=3.6 * b, bp=12, bx=1, cp=3 * b, np=-10 - 3 * b, hp=-6 + 3 * b, lap=-18 + 5 * b, rap=-18 - 5 * b, lae=12, rae=12, lfx=-7, rfx=-8, lfz=4 + 3.6 * b + 1.5 * math.sin(w - 1), rfz=4 + 3.6 * b + 1.5 * math.sin(w - 1.7), lfm=20 + 6 * b, rfm=20 + 6 * b, cbp=22 + 8 * b, cfp=16 + 6 * b, canp=12 + 6 * math.sin(w - 1)))
T = dict(
    # climbs, wings thrown high and wide, talons drawn forward
    windup=Track(5, bx='-2 -5 -7 -8 -8.5', bz='3 8 11 12.5 13', bp='-6 -14 -20 -22 -23', cp='0 -2 -4 -4 -4', np='4 8 10 11 11', hp='2 4 4 4 4', up='14 28 38 42 43', lag='-10 -14 0 8 10', fo='.1 .0 -.10 -.16 -.16', sw='2 4 6 6 6', lfx='6 16 22 24 24', rfx='6 16 22 24 24', lfz='4 12 16 18 18.5', rfz='4 12 15 17 17.5', lfm='-14 -40 -54 -58 -58', rfm='-14 -44 -60 -66 -66', lap='10 30 44 50 50', rap='10 30 44 50 50', lao='8 22 30 32 32', rao='8 22 30 32 32', cbp='-6 -14 -10 -8 -8', cfp='-6 -10 -8 -8 -8', canp='-6 -12 -8 -4 -4'),
    # swoop: talons rake through at ground level, one hard down-stroke, climbs out
    attack=Track(6, bx='6 17 18 12 6 1', bz='2 -9 -9 -4 2 0', bp='-18 10 20 14 4 0', cp='-4 6 8 4 0 0', np='6 -10 -16 -10 -2 0', hp='4 -8 -10 -6 0 0', up='16 -38 -52 -14 24 22', lag='34 26 10 -10 -4 0', fo='-.1 -.08 -.02 .12 .04 0', sw='6 -6 -14 -4 6 2', lfx='28 34 22 8 2 0', rfx='28 32 18 4 0 0', lfz='6 -9 -9 0 2 0', rfz='6 -8.5 -8 0 2 0', lfm='-56 -34 6 10 2 0', rfm='-62 -40 4 10 2 0', lap='50 40 10 0 4 0', rap='50 40 10 0 4 0', lao='26 10 4 8 6 0', rao='26 10 4 8 6 0', cbp='6 26 24 6 -4 0', cfp='8 20 14 4 0 0', canp='10 24 14 -4 -4 0'),
    hit=Track(3, bx='-7 -8 -3', bz='-2 -5 -2', bp='-24 -20 -6', roll='14 18 6', cy='10 12 4', np='14 10 2', hp='-10 -6 0', hy='18 22 6', hr='16 18 6', up='22 -4 6', lag='-14 14 4', fo='.12 .22 .05', lwup='-22 -28 -8', lap='30 40 12', rap='24 34 10', lao='20 26 8', rao='20 26 8', lfx='6 8 2', rfx='4 6 2', lfz='-1 -4 -1', rfz='-1 -4 -1', lfm='-20 -26 -6', rfm='-16 -22 -6', cbp='-14 -6 0', cfp='-10 -4 0', canp='-14 4 2'),
    # wings fail, spirals down, crumples on its front with wings splayed
    death=Track(10, bx='-5 -6 -5 -3 0 2 3 3 3 3', bz='0 1 -4 -13 -25 -37.5 -35.5 -37.2 -37.5 -37.5', bp='-22 -26 -10 14 40 64 60 64 64 64', roll='10 20 26 20 8 2 5 4 4 4', cp='-4 -6 -2 4 4 -2 -6 -5 -5 -5', yaw='0 4 10 14 16 16 16 16 16 16', np='14 10 0 4 6 -14 -8 -14 -14 -14', hp='-8 -4 4 8 0 -16 -22 -26 -26 -26', hy='12 18 14 4 -6 -14 -20 -24 -24 -24', hr='10 16 14 6 0 0 0 0 0 0',
                up='20 -4 16 34 28 -12 -32 -40 -42 -42', lag='-24 10 -24 -30 -20 16 8 2 0 0', fo='.1 .25 .28 .2 .1 .0 .05 .06 .06 .06', lwup='-10 -26 -26 -14 -6 0 0 -2 -2 -2', rwup='8 14 10 4 0 0 4 2 2 2', sw='0 0 4 4 0 -8 -10 -12 -12 -12', lap='30 50 50 40 30 64 74 78 78 78', rap='24 44 46 40 34 56 64 68 68 68', lao='20 30 34 30 30 40 44 48 48 48', rao='20 30 34 30 30 40 44 48 48 48', lae='0 0 0 0 0 -8 -14 -16 -16 -16', rae='0 0 0 0 0 -8 -14 -16 -16 -16',
                lfx='6 8 6 2 0 -2 -3 -3 -3 -3', rfx='4 6 6 4 2 0 0 0 0 0', lfz='0 0 -2 -5 -5 -4 -4 -4 -4 -4', rfz='0 0 -1 -3 -4 -5 -5 -5 -5 -5', lfm='-14 -16 0 6 6 4 4 4 4 4', rfm='-10 -14 0 6 6 4 4 4 4 4', limp='.2 .4 .7 1 1 1 1 1 1 1', cbp='-16 -10 6 14 10 -8 -10 -10 -10 -10', cfp='-12 -8 4 10 8 0 0 0 0 0', canp='-10 -4 8 10 4 0 0 0 0 0', canr='0 0 0 0 0 0 20 30 30 30', glow='0 0 0 -.3 -.5 -.6 -.6 -1 -1 -1'),
)
tr = lambda nm: (lambda i, n, g: fin(T[nm].at(i)))
CLIPS = dict(idle=(6, True, idle), move=(10, True, move), windup=(5, False, tr('windup')), attack=(6, False, tr('attack')), hit=(3, False, tr('hit')), death=(10, False, tr('death')))
