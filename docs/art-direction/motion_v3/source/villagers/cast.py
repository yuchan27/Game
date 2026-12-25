"""The eight villagers of the dry well: palettes, models, poses, clips, portrait set-ups."""
from human import *
TAN = '3b1c16 63321f 925337 bd8158 dcab7c f1d2a4'; WEATHER = '34190f 552c1a 7f4a2d a8704a c89a6c e2c195'; PALE = '3a211c 653f32 966652 c0937a dfbc9f f3dfc6'
LINEN = '2e2620 544839 80705a ab9a7c cfc19f ebe2c4'; GWOOL = '2b2826 4c4741 757065 9f998a c5bfae e4dfce'; LEATHER = '24130c 4a2715 7a4322 a9652f'; SCORCH = '1c120e 36231a 573926 7b5436 9c7249'
IRON = '1a202b 2c3644 435164 5e7088 a9bccb'; WOOD = '2a1a10 4a301c 70492a 966840 b98a58'; OCHRE = '35210e 62411b 8f6429 b58740 d2aa64'; RED = '3a1212 64201c 8f3a2c b45a44 cd8066'; BLUE = '101626 1d2a44 2f4263 465d82 667fa1'
CLOAK = '241f19 443b30 675d4c 8a7f69 aea288'; FUR = '2a1a12 4e3322 795437 a47c55 c8a67c'; BONE = '54463a 988168 c9b78e efe6c8'; BRASS = '3a1f0a 7a4612 b9761b e8a92f ffe07a'; GREY = '2f2b2a 5a5450 8c857d bdb6aa e2ddd0'; WHITE = '4a4541 8c857d c4beb2 f0ece0'; UMBER = '1f1510 3a2a1e 5a4431 7d6349'
def mats(skin, **k):
    sk = skin.split(); b = dict(skin=Mat(skin, noise=(1.2, .03), crease=1.6, spec=.10, edge=.08, bias=.09), lip=Mat(f'{sk[0]} {sk[1]} {sk[2]} {sk[3]}', noise=None, lines=False, prio=1.05), eye=Mat('0a0607', noise=None, lines=False, prio=2.6))
    b.update({a: (m if isinstance(m, Mat) else Mat(m, noise=(2.2, .06), crease=1.2, edge=.10, bias=.07)) for a, m in k.items()}); return b
def facial(iris): return dict(sclera=Mat('5a4a40 a08c78 d2c0a4 e8dcc0', noise=None, lines=False, prio=1.2), iris=Mat(iris, noise=None, lines=False, prio=1.5), lash=Mat('150a08 2a1510', noise=None, lines=False, prio=1.5), spark=Mat('fff6dc', glow=True, prio=3))
def M(m, **k): return Mat(m, **{**dict(noise=(2.0, .06), crease=1.2, edge=.10, bias=.08), **k})
def metal(m, **k): return M(m, **{**dict(spec=.35, edge=.16, noise=None, crease=.8), **k})
def noid(mats, hi): return mats if hi else {k: v for k, v in mats.items() if k not in ('sclera', 'iris', 'lash', 'spark')}
def torso(c, J, mat, ch=(6.8, 10.6, 9.6), wa=(6.2, 8.8, 8), hp=(6.6, 9.0, 6), z=(65, 55.5, 48), tone=None, paint=None, disp=None, part=None, trap=2.8):
    ops = [(E_('chest', (-.4, 0, z[0]), ch), 0), (E_('spine', (0, 0, z[1]), wa), 2.5)] + ([] if c.hi else [(E_('pelvis', (-.2, 0, z[2]), hp), 2.5)])
    for s in (1, -1): S = side(J, 'shoulder', s); ops.append((C_('chest', S * V(1, .72, 1) + V(0, 0, .6), V(-1, 2.0 * s, 74.5), trap, trap * .9), 2))
    return c.sculpt(ops, mat, .5 if c.hi else 1.0, tone=tone, paint=paint, disp=disp, part=part, lo=V(-30, -40, 44) if c.hi else None)
def neck(c, J, r=(3.7, 3.4), mat='skin', b=(-1.4, 0, 70), old=0):
    h = J['head'] + V(-.6, 0, 3); ops = [(C_('neck', b, h, *r), 0)]
    if c.hi: ops += [(C_('neck', (4.0, 1.0 * s, 71.5), h + V(-1.5, 3.2 * s, 0), .55 + .1 * old, .7), .8) for s in (1, -1)] + [(E_('neck', (3.1, 0, 75.5), (1, .9, 1.1)), .8)]
    c.sculpt(ops, mat, .35 if c.hi else .9, tone=-.03)
def tunicw(q, th, P):
    k = smooth(q, .05, .9) * .8; l = smooth(P[..., 1], -4, 4); return {'pelvis': (1 - k) + 0 * l, 'll1': k * l, 'rl1': k * (1 - l)}
def longw(a=.1, b=1.0, top='pelvis'):
    def w(q, th, P): k = smooth(q, a, b) * .97 + 0 * th; return {top: 1 - k, 'ground': k}
    return w
def belt(c, z, rx, ry, mat='leather', h=1.5, x=0, bone='pelvis', buckle='brass', tilt=0):
    th = np.linspace(0, 2 * np.pi, 40, endpoint=False); P = np.stack([np.stack([x + (rx + o) * np.cos(th), (ry + o) * np.sin(th), z + dz + tilt * np.cos(th)], 1) for dz, o in ((-h, -.3), (-h, .5), (h, .5), (h, -.3))], 1); c.sheet(P, bone, mat, np.array([[0, 0, .12, .1]]) + np.zeros((40, 4)), closed=True)
    if buckle: c.rbox(bone, (x + rx + .7, 0, z + tilt), (.6, 1.9, 1.7), buckle, tone=.1); c.rbox(bone, (x + rx + 1.2, 0, z + tilt), (.3, .9, .8), mat, tone=-.3)
def wrinkle(a=.35, cell=2.4, seed=4, st=V(1, 1, .45)): return lambda G: a * (vnoise(G * st, cell, seed) - .5) * 2
def bucket(c, bone, top, r=4.4, h=8, hoop=3.6, mat='wood'):
    """staved pail hanging below `top` (grip point)"""
    t = V(*top) - V(0, 0, hoop + 1); c.lathe(bone, t, t - V(0, 0, h), [(0, r - .9, 'dark'), (0, r), (.12, r + .05), (.13, r + .35, 'iron', .1), (.27, r + .2, 'iron'), (.28, r - .2), (.72, r - .7), (.73, r - .4, 'iron', .1), (.87, r - .6, 'iron'), (.88, r - 1), (1, r - 1.1)], mat, seg=18)
    a = np.linspace(0, np.pi, 9); c.tube([t + V(0, math.cos(x) * r, math.sin(x) * hoop) for x in a], [.5, .5], bone, 'iron', n=14, seg=6)
def coil(c, pts, bone, r=1.0, k=3, mat='rope', off=(.9, .5), turns=14):
    pts = np.array(pts, float); cen = pts[:-1].mean(0)
    for i in range(k): q = cen + (pts - cen) * (1 + .05 * (i - 1)) + V(0, 0, 0) + unit(np.cross(pts[1] - cen, pts[3] - cen)) * off[0] * (i - (k - 1) / 2); c.rope(q, r, bone, mat, turns=turns, n=60, seg=7, tone=.03 * (i - 1))
def std(q): return q
NIL = {}
def base_pose(c, q, B): p = solve(c, q, B); return p
def fit(c, n=30):
    """sprite palettes: merge the closest colours of different ramps until the villager fits 32 with outline"""
    ms = {id(m): m for m in c.mats.values()}.values(); lab = lambda h: (lambda r: V(.55 * r[0] + .7 * r[1] + .2 * r[2], .8 * (r[0] - r[1]), .6 * (r[1] - r[2])))(V(*hexrgb(h)))
    while True:
        use = {}
        for i, m in enumerate(ms):
            for h in m.ramp + (m.alt[0] if m.alt else []): use.setdefault(h, set()).add(i)
        L = [h for h in use if h not in ('0a0607', '1c100d')]
        if len(L) <= n: return
        d, a, b = min((np.linalg.norm(lab(a) - lab(b)) + 60 * bool(use[a] & use[b]), a, b) for i, a in enumerate(L) for b in L[i + 1:]); a, b = (a, b) if len(use[a]) >= len(use[b]) else (b, a)
        for m in ms: m.ramp = [a if h == b else h for h in m.ramp]; m.alt = ([a if h == b else h for h in m.alt[0]], *m.alt[1:]) if m.alt else None
class Role:
    def __init__(s, name, hi=False, X=None): s.name, s.hi, s.X = name, hi, X or {}; s.port = {}; s.TILE = 136; s.ANCHOR = .77; s.build(); (None if hi else fit(s.C))

# =====================================================================  老陳  blacksmith
class forge_master(Role):
    zh = '老陳'; sub = '鐵匠'
    def build(s):
        c = s.C = Human(s.name, noid(mats(TAN, scar=M('63321f 8f3a2c b8604a d08a6c', lines=False), linen=M(LINEN), apron=M(SCORCH, alt=('1c120e 1c120e 36231a 36231a 573926', 6.0, .60), bias=.15), hair=M(GREY, noise=(1.0, .10), crease=.9, bias=.14), iron=metal(IRON), wool=M(UMBER), wood=M('4a2715 7a4322 a9652f', crease=.8), **facial('1c1a16 3f3a2c 6d6a50 98967a')), s.hi), s.hi); hi = s.hi
        c.mats['boot'] = M('1c120e 36231a 573926'); c.mats['leather'] = c.mats['boot']; c.mid = {m: i + 1 for i, m in enumerate(c.mats)}
        J = rig(c, dict(ap=('pelvis', [(8, 0, 46), (9, 0, 34), (9.5, 0, 24)])), shoulder=(-.8, 14.2, 70.5), elbow=(-2, 18.6, 57), wrist=(1.5, 19.6, 44.2), hand=(2.4, 19.6, 38), hip=(0, 5.6, 46.5), knee=(1.4, 7.0, 26), ankle=(-.5, 7.6, 7), ball=(4.6, 8.4, 2), toe=(9.8, 9.6, 1.6), head=(1.2, 0, 79))
        legs(c, J, 'wool', 'boot', 6.2, 4.8, 3.6, boottop=15)
        ds = wrinkle(.5, 2.6)
        torso(c, J, 'linen', (8.0, 13.0, 10), (8.8, 11.6, 9.5), (8.2, 11, 6.5), disp=ds if hi else None, trap=3.4)
        c.garment([(0, 0, 53, 8.8, 11.6), (0, 0, 44, 9.0, 11.8), (0, 0, 35, 9.4, 12.2)], 'linen', tunicw, n=9, amp=(.1, 1.0), seed=3) if not hi else None
        def scars(q): n_ = vnoise(q, 2.3, 11); return np.where((n_ > .60) & (q[:, 2] < 60), 'scar', 'skin')
        for sd in (1, -1):
            S, El, W = (side(J, k, sd) for k in ('shoulder', 'elbow', 'wrist')); n = 'l' if sd > 0 else 'r'; a = n + 'a'
            c.sculpt([(E_(a + '1', S + V(0, .6 * sd, -1.6), (5.2, 4.8, 5.8)), 0), (C_(a + '1', S, El, 4.6, 3.9), 1.2), (E_(a + '1', S * .55 + El * .45 + V(1.0, 0, 0), (4.4, 4.0, 5.2)), 1), (E_(a + '2', El * .72 + W * .28 + V(.2, .3 * sd, 0), (4.6, 4.5, 5.6)), 1.2), (C_(a + '2', El, W, 4.0, 2.9), .8)], 'skin', .45 if hi else .85, paint=scars)
            hand(c, J, sd, (70, 70) if sd > 0 else (18, 20), k=1.18)
            c.lathe(a + '2', El * .12 + W * .88, El * .02 + W * .98, [(0, 3.3), (.1, 3.8, 'apron', .1), (.9, 3.7, 'apron', .1), (1, 3.1)], 'apron', seg=14)
        # apron: bib + skirt, straps, belt
        def aw(q, th, P): z = P[..., 2]; k = smooth(-z, -50, -26) * .7; l = smooth(P[..., 1], -5, 5); ch = smooth(z, 54, 62); sp = smooth(z, 46, 54) * (1 - ch); r = 1 - ch - sp; return {'chest': ch, 'spine': sp, 'pelvis': r * (1 - k), 'll1': r * k * l, 'rl1': r * k * (1 - l)}
        rw = [(0, 0, 70.5, 7.6, 7.4), (0, 0, 64, 9.0, 10.5), (0, 0, 55, 10.0, 12.6), (0, 0, 45, 10.0, 13.0), (0, 0, 32, 10.6, 13.6), (0, 0, 20, 11.2, 14.2)]
        wid = lambda P, q, th: P
        c.garment(rw, 'apron', aw, n=4, amp=(0, .8), seed=5, arc=(-52, 52), rag=1.2, ft=.05, hem=-.12, tone=lambda: 0 if False else 0) if False else c.garment(rw, 'apron', aw, n=4, amp=(0, .8), seed=5, arc=(-54, 54), rag=1.4, ft=.06, hem=-.10)
        for sd in (1, -1): c.strip([(7.6, 5.4 * sd, 70), (4, 5.2 * sd, 76.4), (-3, 4.6 * sd, 77.2), (-8.4, 1.5 * sd, 70)], 1.8, lambda p: p - V(-.5, p[1] * .4, 66), 'chest', 'leather', .16, th=.6)
        belt(c, 52.5, 10.2, 12.9, 'leather', 1.5, buckle='iron', bone='spine')
        if not hi:
            h0 = V(3.5, -13.8, 53); c.tube([h0 + V(0, -.6, 3), h0 + V(-1, -1.6, -11)], [.95, 1.1], 'pelvis', 'wood', n=6, seg=7); c.rbox('pelvis', h0 + V(.1, -.8, 4.6), (4.6, 2.2, 2.2), 'iron', tone=.08)
            W = J['wrist']; g = W + V(.8, -1.8, -5.4)                       # tongs lie along the thumb axis of the left fist
            for u in (1, -1): c.tube([g + V(-9, 1.0 * u, .4 * u), g + V(0, .9 * u, 0), g + V(7, .25 * u, 0), g + V(10, -1.6 * u, 0), g + V(13.5, -1.7 * u, 0), g + V(16, -.35 * u, 0)], [.6, .7, .85, .85, .75, .6], 'la3', 'iron', n=20, seg=6, tone=.05)
            c.ball('la3', g + V(7.2, 0, .5), (1.2, 1.2, 1.0), 'iron', tone=.16)
        neck(c, J, (5.0, 4.6), old=1)
        X = s.X; soot = lambda v: -.10 * smooth(vnoise(v, 2.6, 21), .60, .72) * (v[:, 2] < 12)
        F, H = head(c, J, 1.0, dict(w=1.10, jaw=1.10, age=.85, nose=1.05, nosew=1.35, brow=1.25, brows=1.7, full=.35, lip=.9), X, tone=soot)
        # beard: mass + clumps, moustache
        def bt(P): y = np.abs(P[..., 1]); L = np.interp(P[..., 0], [-1, 1, 3.5, 5.5, 8, 10], [10.5, 9.4, 6.9, 5.2, 4.2, 4.0]); return np.where(P[..., 0] > -1.2, np.clip((L - P[..., 2]) * .8, -.8, .7), -.8) - 2.0 * np.exp(-((P[..., 2] - 4.45) / .55) ** 2 - (y / 2.0) ** 2) * (P[..., 0] > 6)
        shell(c, F, bt, 'hair', tone=lambda v: combed(v, 30, .10) - .05, lo=V(-2, -10, -3), hi=V(11, 10, 12)); c.sculpt([(E_('head', (5.2, 0, .4), (3.5, 5.4, 3.8)), 0), (E_('head', (5.8, 0, -3.0 if hi else -3.6), (2.4, 3.6, 3.4 if hi else 4.6)), 1.6)], 'hair', .3 if hi else .7, tone=lambda v: combed(v, 22, .14), part=c.pid)
        def br(rs): y = rs.uniform(-5.4, 5.4); return F.hit((3.0, y * .6, 1.5 + abs(y) * .6 + rs.uniform(-1.2, 2.2)), (1, .35 * np.sign(y) * abs(y) / 5, -.1), 12) if False else F.front(np.array(y * .95), np.array(max(.9, 1.0 + abs(y) * .55 + rs.uniform(-.6, 1.8)))) + V(-.2, 0, 0)
        strands(c, br, lambda rs, p: V(.30, p[1] * .05, -1), 7.6, .55 if hi else 1.0, 'hair', 120 if hi else 22, 3, .25, .35, None, m=6)
        for sd in (1, -1):
            for i in range(14 if hi else 3): q = i / (13 if hi else 2); a = F.front(np.array((.3 + 2.2 * q) * sd), np.array(5.9 - .25 * q)); c.tube([a + V(.0, 0, .1), a + V(.55, .9 * sd, -.7), a + V(.1, 1.9 * sd, -2.4 - .5 * q)], [.34 if hi else .75, .42 if hi else .8, .06], 'head', 'hair', n=8, seg=6, tone=.10 * math.sin(i * 2.3) + .05)
        for sd in (1, -1):                                                  # a last fringe of hair behind the ears
            strands(c, lambda rs: F.hit((-3.5 - rs.uniform(0, 4), 14 * sd, 8.5 + rs.uniform(-2, 2.5)), (.25, -sd, 0)), V(-.6, 0, -.8), 2.6, .3 if hi else .7, 'hair', 40 if hi else 5, 9 + sd, .4, .2, F, m=5)
        endhead(c)
        s.B = dict(bp=2, cp=5, np=-6, hp=-8); c.scaled(1.0)
    def frame(s, q):
        c = s.C; p = solve(c, q, s.B)
        for n, sd in SIDES:
            t = q.get(n + 'w'); 
            if t is None: t = V(3.0, 20.5 * sd, 46)
            f, pm = q.get(n + 'hd', V(.55, .05 * sd, -.8)), q.get(n + 'pm', V(0, -sd, 0)); arm(p, n, t, f, pm, q.get(n + 'pole'))
        p.fk('ground'); face_(p, q.blink, q.talk); return p
    IDLE = Loop(12, rw={0: (4, -20.5, 46.5), 2: (12.5, -9, 52), 3: (12, -8, 45), 4: (12.5, -9.5, 51), 5: (12, -7.5, 44), 7: (3.5, -20.5, 46.5)}, rhd={0: (.4, 0, -1), 2: (.2, .75, -.6), 5: (.2, .75, -.6), 7: (.4, 0, -1)}, rpm={0: (0, 1, 0), 2: (-1, .15, 0), 5: (-1, .15, 0), 7: (0, 1, 0)}, rpole={0: (-.45, -.75, -.5), 8: (-.45, -.75, -.5), 9: (.3, -1, .2), 10: (-.9, -.7, .3), 11: (-.6, -.75, -.3)}, by={0: 1.6, 5: 1.6, 8: -1.8, 11: -.6}, cr={0: 0, 7: 0, 9: -7, 10: -5, 11: -1}, cy={0: 0, 3: 5, 7: 0, 9: -5}, hy={0: 0, 3: 3, 7: 0, 9: -12, 11: -3}, hp={0: 0, 2: 8, 5: 8, 7: 0}, hr={0: 0, 9: 6, 11: 0}, blink={0: 0, 7: 0, 8: 1, 9: 0})
    def idle(s, i, n, g): q = s.IDLE.at(i); w = 2 * math.pi * i / n; q['bz'] = .35 * math.sin(w) - .4; q['cp'] = 1.4 * math.sin(w + .6); q['lw'] = V(4.5, 20.5, 46.6 + .4 * math.sin(w)); q['lhd'] = V(.35, 0, -1); return s.frame(q)
    TALK = Loop(8, rw={0: (13, -12, 59), 1: (15, -12, 67), 2: (15, -15, 69), 4: (13.5, -7, 57), 6: (14, -20, 65)}, rhd={0: (.8, .2, .1), 2: (.8, -.2, .5), 4: (.8, .4, -.2), 6: (.7, -.5, .2)}, rpm={0: (0, .6, .8), 2: (0, .4, .9), 4: (0, .8, .6), 6: (-.1, .2, 1)}, hy={0: 0, 2: -5, 4: 3, 6: -3}, hp={0: -2, 1: 5, 3: -3, 5: 5, 7: -1}, hr={0: 0, 3: 4, 6: -3}, talk={0: 0, 1: 1, 2: .3, 3: 1, 4: 0, 5: .9, 6: .4, 7: .8}, cy={0: 0, 2: 5, 5: -3})
    def talk(s, i, n, g): q = s.TALK.at(i); w = 2 * math.pi * i / n; q['bz'] = .4 * math.sin(w) - .4; q['by'] = .5 * math.cos(w); q['lw'] = V(4.5, 20.5, 46.6 + .5 * math.sin(w + 1)); q['lhd'] = V(.35, 0, -1); return s.frame(q)
    CL = dict(idle=(12, True), talk=(8, True))
    PORT = dict(k=5.0, focus=(0, .8, 82), X=dict(up=.82, browz=-.55, outer=.2, gz=1), soft=dict(up=.60, inner=.85, browz=.1, smile=-.35, gz=-16, gy=-4), pose=dict(cp=3, np=-2, hp=-4), softpose=dict(cp=6, np=5, hp=6, hr=-4, hy=-3))

# =====================================================================  阿洛  pedlar
class scrap_merchant(Role):
    zh = '阿洛'; sub = '行商'
    def build(s):
        c = s.C = Human(s.name, noid(mats(TAN, coat=M(OCHRE), linen=M('544839 80705a ab9a7c cfc19f'), leather=M(LEATHER), wood=M('2a1a10 4a301c 70492a 966840'), hair=M('1a0f0c 34201a 553527 7d543a', noise=(1, .08)), iron=metal('1a202b 435164 a9bccb'), brass=metal('7a4612 b9761b ffe07a', prio=1.2), glow=Mat('e8a92f ffe58a', glow=True, prio=2), **facial('20140c 4a2e18 7a5228 a87a40')), s.hi), s.hi); hi = s.hi
        for a, b in dict(boot='leather', wool='wood', patch='leather', patch2='linen', rope='linen', dark='wood').items(): c.mats[a] = c.mats[b]
        c.mid = {m: i + 1 for i, m in enumerate(c.mats)}
        J = rig(c, dict(ska=('chest', [(-12.5, 15.5, 80), (-12.5, 15.5, 66)]), skb=('chest', [(-12, -15.5, 73), (-12, -15.5, 60)]), pot=('chest', [(-21, 5, 58), (-21, 5, 49)]), lan=('chest', [(-7, -15.5, 92), (-7, -15.5, 79)])), shoulder=(-.8, 11.4, 70.5), elbow=(-2, 14.8, 57.5), wrist=(1.5, 15.6, 44.6), hand=(2.4, 15.8, 38.6), hip=(0, 4.4, 46.5), knee=(1.2, 4.9, 26), ankle=(-.5, 5.4, 7), ball=(4.6, 6, 2), toe=(9.6, 6.9, 1.6), head=(1.6, 0, 79))
        legs(c, J, 'wool', 'boot', 4.6, 3.6, 2.8, wrap='linen', boottop=11)
        torso(c, J, 'linen', (6.0, 9.4, 9), (5.6, 7.6, 8), (6, 8, 6))
        ds = wrinkle(.55, 2.4) if hi else None; 
        for sd in (1, -1): sleeve(c, J, sd, 'coat', (4.0, 3.4, 3.4, 3.3), .96, cuff='coat', disp=ds); hand(c, J, sd, (15, 20) if sd > 0 else (30, 45), spread=1.0 if sd > 0 else .3)
        def cw(q, th, P): z = P[..., 2]; ch = smooth(z, 54, 63); r = 1 - ch; k = smooth(-z, -50, -28) * .7; l = smooth(P[..., 1], -5, 5); return {'chest': ch, 'pelvis': r * (1 - k), 'll1': r * k * l, 'rl1': r * k * (1 - l)}
        rw = [(-1, 0, 75.5, 4.6, 5.4), (-1, 0, 73.0, 6.8, 9.5), (-.6, 0, 66, 7.4, 11.2), (-.3, 0, 55, 7.2, 9.6), (-.3, 0, 47, 8.0, 10.6), (-.3, 0, 36, 9.4, 12.6), (-.3, 0, 25, 10.4, 14)]
        c.garment(rw, 'coat', cw, n=8, amp=(0, 1.3), seed=8, arc=(14, 346), rag=1.6, ft=.08)
        def on(z, th, o=.35): r_ = np.array(rw); f = lambda i: np.interp(-z, -r_[:, 2], r_[:, i]); return V(f(0) + (f(3) + o) * math.cos(th), (f(4) + o) * math.sin(th), z)
        for z, th, w_, h_, m_, bn in ((62, .75, 2.6, 2.4, 'patch2', 'chest'), (42, .85, 2.7, 3.0, 'patch', None), (36, -.7, 3.0, 2.6, 'patch2', None), (40, 2.4, 3, 3, 'patch', None), (34, 3.8, 3, 2.6, 'patch2', None)):
            if hi and z < 50: continue
            P = np.array([[on(z + b * h_, th + a * w_ / 11, .75) for b in (-1, 0, 1)] for a in (-1, -.3, .3, 1)]); c.sheet(P, bn or cw(None, None, P), m_, .05)
        belt(c, 53, 7.9, 10.3, 'leather', 1.0, buckle='brass', bone='spine')
        # collar + neckcloth
        c.garment([(-.6, 0, 77.6, 6.6, 6.8), (-.8, 0, 74.6, 7.0, 7.6), (-.8, 0, 72.4, 8.4, 10)], 'coat', lambda q, th, P: {'chest': 1 + 0 * P[..., 0]}, n=3, amp=(.3, .3), arc=(24, 336), tone=.08); c.rope([(5.0, 0, 74.5), (3.0, 4.6, 75.6), (-3, 4.6, 76.4), (-3, -4.6, 76.4), (3, -4.6, 75.6), (5.0, 0, 74.5)], 1.25, 'chest', 'patch2', turns=5)
        neck(c, J, (3.2, 3.0))
        # pack frame
        b = 'chest'; X0 = -12.5
        for y in (7.5, -7.5): c.tube([(X0, y, 40), (X0, y * 1.03, 70), (X0 - 1, y * .93, 107)], [1.0, .9], b, 'wood', n=10, seg=7, tone=.08)
        for z in (44, 58, 74, 90, 104): c.tube([(X0 - .4, -9.5, z), (X0 - .4, 9.5, z + .6)], [.85, .85], b, 'wood', n=5, seg=6, tone=.10)
        c.tube([(X0 - 1, -7, 95), (X0 + 1, -11, 94.4), (X0 + 5.5, -15.5, 92) if not hi else (X0 - 1, -17.5, 90)], [.9, .7], b, 'wood', n=8, seg=6, tone=.10)
        for z, l, r, m_ in ((50, 10.5, 5.6, 'linen'), (60.5, 11.5, 5.4, 'coat'), (80, 11.5, 4.6, 'leather'), (89.5, 11.5, 4.8, 'linen'), (99, 9.5, 4.2, 'coat')):
            c.tube([(X0 - 5.4, -l, z), (X0 - 5.8, 0, z + .5), (X0 - 5.4, l, z)], [r * .92, r, r * .92], b, m_, n=18, seg=16, bandn=4, bump=.03, tone=-.02)
            for sd in (1, -1): c.lathe(b, (X0 - 5.4, l * sd, z), (X0 - 5.4, (l + .3) * sd, z), [(0, r * .9), (.5, r * .62, m_, -.25), (1, r * .3, m_, .1)], m_, seg=14)
            for y in (-l * .55, l * .55): c.lathe(b, (X0 - 5.7, y - .7, z + .3), (X0 - 5.7, y + .7, z + .3), [(0, r + .1), (.1, r + .55, 'leather' if m_ != 'leather' else 'linen', .05), (.9, r + .55, 'leather' if m_ != 'leather' else 'linen', .05), (1, r + .1)], m_, seg=16)
        c.lathe(b, (X0 - 6, 1, 69), (X0 - 6, 1, 76), [(0, 2.5), (.2, 5.2), (.7, 5.6), (.85, 4.4), (.86, 5.4, 'iron', .1), (1, 5.2, 'iron', .1), (1, 4, 'dark')], 'iron', seg=16)
        def skin_(bn, t, L, r): c.sculpt([(E_(bn, V(*t) + V(0, 0, -L * .62), (r * .62, r, L * .40)), 0), (C_(bn, V(*t) + V(0, 0, -L * .35), V(*t) + V(0, 0, -1.2), r * .45, .8), 1.5), (E_(bn, V(*t) + V(r * .6, r * .2, -L * .55), (.9, r * .5, L * .3)), 1, '-')], 'leather', .4 if hi else .8, tone=.06); c.ball(bn, V(*t) + V(0, 0, -1.2), (1.0, 1.0, .7), 'linen'); c.tube([V(*t) + V(0, 0, 3), V(*t) - V(0, 0, 1)], [.35, .35], bn, 'linen', n=4, seg=5)
        skin_('ska1', (-12.5, 15.5, 77), 15, 5.0); skin_('skb1', (-12, -15.5, 70), 14, 4.8); skin_('ska1', (-18.5, 14, 72), 12, 4.0)
        if not hi: c.lathe('pot1', (-21, 5, 47), (-21, 5, 52), [(0, 2.4), (.2, 4.0), (.8, 4.2), (.82, 4.7, 'iron', .1), (1, 4.6, 'iron', .1), (1, 3.6, 'dark')], 'iron', seg=14)
        L = V(X0 + 5.5, -15.5, 92) if not hi else V(X0 - 1, -17.5, 90); c.tube([L, L - V(0, 0, 3)], [.35, .35], 'lan1', 'iron', n=4, seg=5); t = L - V(0, 0, 3)
        c.lathe('lan1', t, t - V(0, 0, 10), [(0, .6), (.05, 1.2), (.22, 2.9), (.26, 3.3, 'brass', .15), (.32, 3.3, 'brass'), (.33, 2.3, 'glow'), (.78, 2.3, 'glow'), (.79, 3.3, 'brass', .1), (.92, 3.3, 'brass'), (1, 2.4)], 'brass', seg=12)
        for a in (.4, 1.97, 3.54, 5.1): c.tube([t + V(2.8 * math.cos(a), 2.8 * math.sin(a), -3), t + V(2.8 * math.cos(a), 2.8 * math.sin(a), -8)], [.4, .4], 'lan1', 'brass', n=3, seg=5)
        for sd in (1, -1): c.strip([(X0 + 1, 6.4 * sd, 76), (-3, 6.8 * sd, 77.0), (4, 7.0 * sd, 74.2), (7.6, 7.2 * sd, 67), (5.2, 9.4 * sd, 59), (X0 + 1, 8.5 * sd, 52)], 2.0, lambda p: p - V(-1, p[1] * .5, 64), 'chest', 'leather', .10, th=.9)
        X = s.X; F, H = head(c, J, 1.0, dict(w=.94, jaw=.92, gaunt=.55, nose=1.15, nosew=.95, hook=.6, age=.32, brows=1.0, cheek=1.05), X, stubble=.10)
        t_ = lambda P: np.clip(hairline(P, .3) * .5, -.8, .75) + .25 * (vnoise(P, 1.8, 3) - .5); shell(c, F, t_, 'hair', tone=lambda v: combed(v))
        strands(c, lambda rs: scalp(F, rs, (-1, .85), (.3, 1)), lambda rs, p: unit(p - V(-1, 0, 12)) * .28 + V(-.75 + .25 * rs.uniform(-1, 1), .10 * p[1] + .25 * rs.uniform(-1, 1), -.1), 4.4 if hi else 4.6, .34 if hi else .9, 'hair', 420 if hi else 18, 5, .7, .7, F, m=6, out=.72 if hi else .15)
        c.tube([F.hit((-14, 0, 12), (1, 0, 0)) + V(.5, 0, 0), (-10.5, .5, 11.4), (-11.8, 1.0, 7.5), (-11, 1.2, 3.8)], [1.4, 1.7, 1.2, .2], 'head', 'hair', n=12, seg=8, bandn=2, bump=.06)
        for sd in (1, -1):                                                 # thin moustache and chin tuft
            for i in range(9 if hi else 1): q = i / 8; a = F.front(np.array((.4 + 1.9 * q) * sd), np.array(5.75 - .3 * q)); c.tube([a + V(.05, 0, 0), a + V(.2, .5 * sd, -.35), a + V(-.1, 1.1 * sd, -.9)], [.2 if hi else .5, .2 if hi else .5, .04], 'head', 'hair', n=6, seg=5)
        strands(c, lambda rs: F.front(np.array(rs.uniform(-1.2, 1.2)), np.array(rs.uniform(1.0, 2.6))), V(.3, 0, -1), 2.2, .22 if hi else .7, 'hair', 26 if hi else 3, 8, .2, .2, None, m=5)
        endhead(c); s.B = dict(bp=4, cp=8, np=-10, hp=-17, lfx=3, rfx=-2); c.scaled(.90)
    def frame(s, q):
        c = s.C; p = solve(c, q, s.B)
        for n, sd in SIDES: arm(p, n, q.get(n + 'w', V(3, 17 * sd, 46)), q.get(n + 'hd', V(.4, 0, -1)), q.get(n + 'pm', V(0, -sd, 0)), q.get(n + 'pole'))
        w = q.sw; 
        for b, k in (('ska1', 1), ('skb1', -.8), ('pot1', .7), ('lan1', 1.2)): hang(p, b, q.swr * k, w * k)
        p.fk('ground'); face_(p, q.blink, q.talk); return p
    IDLE = Loop(12, lw={0: (13.5, 5.5, 57.5), 4: (13, 5, 57), 5: (7, 8, 66), 7: (7, 8, 65), 8: (13.5, 5.5, 57.5)}, lhd={0: (.85, -.3, .35), 4: (.85, -.3, .35), 5: (-.3, .3, 1), 7: (-.3, .3, 1), 8: (.85, -.3, .35)}, lpm={0: (0, 0, 1), 4: (0, 0, 1), 5: (-1, 0, 0), 7: (-1, 0, 0), 8: (0, 0, 1)},
        rw={0: (13.5, -6.0, 61), 1: (14.2, -4.6, 59.4), 2: (13.6, -5.6, 61), 3: (14.6, -3.8, 59.4), 4: (13.8, -5.2, 61), 5: (7, -8, 66), 7: (7, -8, 65), 8: (13.2, -7, 61), 9: (13.8, -5.2, 59.4), 10: (13.2, -6.4, 61), 11: (14, -5.0, 59.4)}, rhd={0: (.6, .75, -.2), 4: (.6, .75, -.2), 5: (-.3, -.3, 1), 7: (-.3, -.3, 1), 8: (.6, .75, -.2)}, rpm={0: (0, .2, -1), 4: (0, .2, -1), 5: (-1, 0, 0), 7: (-1, 0, 0), 8: (0, .2, -1)},
        bz={0: 0, 4: 0, 5: -3.2, 6: 1.2, 7: -1.4, 8: 0}, bp={0: 0, 4: 1, 5: 6, 6: -1, 7: 2, 8: 0}, cr={0: 0, 4: 0, 5: 4, 6: -4, 7: 2, 8: 0}, by={0: .6, 5: 1.5, 6: -1.2, 9: -.6}, hy={0: 6, 4: 6, 6: -10, 8: 4}, hp={0: 4, 4: 4, 6: -2, 8: 4}, hr={0: 3, 5: 0, 6: -4, 9: 3}, sw={0: 0, 4: 0, 5: -9, 6: 11, 7: -8, 8: 5, 9: -3, 10: 1}, swr={0: 0, 5: 4, 6: -7, 7: 5, 8: -3, 10: 0}, blink={0: 0, 1: 0, 2: 1, 3: 0})
    def idle(s, i, n, g): q = s.IDLE.at(i); w = 2 * math.pi * i / n; q['bz'] += .3 * math.sin(w); return s.frame(q)
    TALK = Loop(8, lw={0: (13, 10, 60), 2: (13, 18, 68), 4: (13, 7, 58), 6: (13.5, 16, 65)}, rw={0: (13, -10, 61), 2: (13, -6, 58), 4: (13, -19, 69), 6: (13, -8, 60)}, lhd={0: (.9, .1, .2), 2: (.8, .5, .4), 4: (.9, -.2, .1), 6: (.8, .4, .3)}, rhd={0: (.9, 0, .3), 2: (.9, .3, .1), 4: (.8, -.5, .4), 6: (.9, 0, .2)}, lpm={0: (0, -.4, .9)}, rpm={0: (0, .4, .9)}, hy={0: 0, 2: 7, 4: -6, 6: 3}, hp={0: 0, 1: 6, 3: -3, 5: 6, 7: 0}, hr={0: 0, 2: 5, 5: -5}, talk={0: .2, 1: 1, 2: .2, 3: .9, 4: 0, 5: 1, 6: .7, 7: 0}, cr={0: 0, 2: 2, 5: -2}, sw={0: 0, 2: 3, 5: -3}, swr={0: 0, 3: 2, 6: -2})
    def talk(s, i, n, g): q = s.TALK.at(i); q['bz'] = .4 * math.sin(2 * math.pi * i / n); return s.frame(q)
    CL = dict(idle=(12, True), talk=(8, True))
    PORT = dict(k=5.1, focus=(-1.2, 0, 84), X=dict(up=.88, inner=.25, smile=.2, gy=2), soft=dict(up=.66, lo=.75, inner=.6, browz=.45, smile=.85, cheekup=.8, open=.35, gz=-3), pose=dict(cp=5, np=-3, hp=-6), softpose=dict(cp=7, np=-1, hp=-3, hr=5, hy=2))

# =====================================================================  艾達  blind keeper of the well
class repair_robot(Role):
    zh = '艾達'; sub = '守井人'
    def build(s):
        c = s.C = Human(s.name, noid(mats('34201a 5a372a 8a5a42 b4866a d2ab8a e8cdb0', wool=M(GWOOL, bias=-.02), veil=M('544839 80705a ab9a7c ebe2c4'), rope=M('4a301c 80603a b08a55 dcbb84', crease=.8, noise=None, prio=1.3, bias=.14), silver=metal('2c3644 7e93aa dfe8ee', prio=1.4), hair=M('757065 c5bfae e4dfce'), leather=M('24130c 4a2715 7a4322'), **facial('1c1a16 3f3a2c 6d6a50 98967a')), s.hi), s.hi); hi = s.hi
        (c.mats.update(skin=Mat('4a2c24 744a3a a06c52 c4967a dfbb9c f1dac0', noise=(1.2, .03), crease=1.6, spec=.08, edge=.08, bias=.20), lip=Mat('4a1f1a 8a463a ac6452 c98a74', noise=None, lines=False, prio=1.15, bias=.12)) if hi else 0); c.mats['boot'] = c.mats['leather']; c.mats['band'] = M('6e675c a39c8e d3cdbf f6f2e6', crease=.35, prio=1.15, bias=.12); c.mid = {m: i + 1 for i, m in enumerate(c.mats)}
        J = rig(c, dict(bell=('chest', [(8.4, 0, 66), (8.8, 0, 56)])), shoulder=(-.8, 10.2, 69), elbow=(-2, 13.2, 56.5), wrist=(1.5, 14, 44.4), hand=(2.4, 14.2, 39), hip=(0, 4.0, 46.5), knee=(1.2, 4.3, 26), ankle=(-.5, 4.8, 7), ball=(4.4, 5.2, 2), toe=(9, 5.8, 1.6), head=(3.2, 0, 78), neck=(.4, 0, 72.6))
        legs(c, J, 'wool', 'boot', 4.6, 3.4, 2.6)
        ds = wrinkle(.6, 2.6) if hi else None; torso(c, J, 'wool', (6.4, 9.0, 9), (6.2, 7.8, 8), (6.8, 8.6, 6), disp=ds, trap=2.6)
        for sd in (1, -1): sleeve(c, J, sd, 'wool', (3.9, 3.9, 4.2, 4.9), .92, disp=ds, tone=lambda v: -.05 * (v[:, 2] < 48)); hand(c, J, sd, (8, 12) if sd < 0 else (35, 45), k=.93, spread=.8 if sd < 0 else 0)
        rw = [(0, 0, 70, 6.6, 8.8), (0, 0, 60, 7.4, 9.0), (.2, 0, 52, 7.4, 8.8), (0, 0, 44, 8.6, 10), (0, 0, 24, 11, 12.4), (0, 0, 2.6, 13.4, 14.8)]
        def dw(q, th, P): z = P[..., 2]; ch = smooth(z, 52, 62); g = smooth(-z, -46, -8) * .97; return {'chest': ch, 'pelvis': (1 - ch) * (1 - g), 'ground': (1 - ch) * g}
        c.garment(rw, 'wool', dw, n=9, amp=(0, 1.9), seed=12, ft=.11, rag=.5); c.rope([(7.6, 0, 52.4), (5, 6.6, 52.6), (-5, 6.6, 53.4), (-5, -6.6, 53.4), (5, -6.6, 52.6), (7.6, 0, 52.4)], .8, 'spine', 'rope', turns=16, n=48)
        for y in (.6, -.8): c.rope([(8.2, y, 52), (9.6, y * 2, 45), (10.4, y * 2.6, 36)], .6, 'pelvis', 'rope', turns=5)
        # well rope: three turns from the right shoulder to the left hip
        pth = [(2, -9.4, 74.6), (8.2, -4, 68), (9.4, 3, 59.5), (7.4, 8.8, 50.5), (0, 11.4, 47), (-7, 8.8, 50.5), (-8.8, 1.5, 60), (-7.2, -5.5, 70), (2, -9.4, 74.6)]
        for i in range(3): o = (i - 1) * 2.3; c.rope([V(*p) + V(.35 * abs(i - 1), o * .75, o * .75) for p in pth], 1.25, 'chest', 'rope', turns=26 if hi else 15, n=110, seg=7, tone=(.12, -.14, .05)[i])
        # bell on a cord
        c.tube([(3, 4.0, 74.5), (7.8, 1.6, 69.5), (9.6, 0, 66)], [.32, .32], 'chest', 'leather', n=10, seg=5); c.tube([(3, -4.0, 74.5), (7.8, -1.6, 69.5), (9.6, 0, 66)], [.32, .32], 'chest', 'leather', n=10, seg=5)
        b0 = V(10.6, 0, 66); c.lathe('bell1', b0, b0 - V(0, 0, 6.2), [(0, .5), (.08, 1.5), (.35, 1.9), (.75, 2.3), (.95, 3.1), (1, 3.0)], 'silver', seg=16); c.ball('bell1', b0 - V(0, 0, 6.4), .8, 'leather')
        neck(c, J, (3.2, 3.0), old=1)
        X = s.X; F, H = head(c, J, .95, dict(w=.96, jaw=.86, chin=.85, nose=1.0, nosew=1.05, hook=.5, age=1.0, gaunt=.35, lip=.85, brows=0), X, ears=(0, 0) if not hi else (1, 1), eyes=False)
        # brows are white and thin, blindfold knotted at the side
        band = lambda P: .62 - .9 * np.clip(np.abs(P[..., 2] - (10.55 + .02 * P[..., 0])) - 2.0, 0, 2) + .16 * np.sin(P[..., 2] * 4.2 + P[..., 1] * .6) * (1 if hi else 0)
        flat = [(E_('head', (6.6, 3.0 * sd, 10.5), (1.5, 2.2, 1.6)), 1.0) for sd in (1, -1)] + [(E_('head', (7.2, 0, 10.8), (1.1, 1.8, 1.3)), .8)]
        shell(c, F, band, 'band', tone=lambda v: .06 * np.sin(v[:, 2] * 4.2 + v[:, 1] * .6), extra=flat, lo=V(-11, -10, 6.5), hi=V(12, 10, 14.5))
        # white hair at the temples, wimple and hood
        for sd in (1, -1): strands(c, lambda rs: F.hit((rs.uniform(1, 4.5), 9 * sd, 15.5 + rs.uniform(-1, 1)), (0, -sd, 0)), V(-.15, .1 * sd, -1), 6.5, .26 if hi else .6, 'hair', 26 if hi else 3, 4 + sd, .5, .3, F, m=6)
        hood = lambda P: np.clip((P[..., 2] - np.interp(P[..., 0], [-10, 0, 3, 5.4, 7.2, 8.6], [-6, -6, 1.5, 12.6, 14.6, 15.2])) * .75, -1.2, 1.9) - 2.0 * np.clip(P[..., 0] - 9.2, 0, 2) + .22 * np.sin(P[..., 0] * 1.4 + P[..., 2] * .35)
        shell(c, Field(F.ops[:3]), hood, 'wool', tone=lambda v: .05 * np.sin(v[:, 0] * 1.4 + v[:, 2] * .35) + .10 * (np.abs(hood(v) - .9) < .35), extra=[(E_('head', (-3.2, 0, 7), (7.2, 7.6, 9)), 2.5), (E_('head', (-6.5, 0, 14), (5, 5.0, 5)), 3)], lo=V(-16, -13, -4), vox=.3 if hi else .7)
        wim = lambda P: np.clip((np.interp(P[..., 0], [-6, 0, 2.2, 4.5, 6.2, 9], [30, 30, 24, 2.2, .2, -1.2]) - P[..., 2]) * .5, -1, .5)
        shell(c, F, wim, 'veil', lo=V(-9, -9, -3), hi=V(9, 9, 17), vox=.3 if hi else .7)
        endhead(c)
        c.sculpt([(E_('chest', (-1.4, 0, 73.8), (8.6, 9.6, 3.6)), 0), (E_('neck', (0, 0, 76.4), (6.4, 6.6, 3.4)), 2)], 'wool', .45 if hi else .9, disp=(lambda G: .5 * np.sin(G[..., 2] * 1.7 + G[..., 0] * .5 + np.abs(G[..., 1]) * .3)) if hi else None, tone=lambda v: .08 * np.sin(v[:, 2] * 1.7 + v[:, 0] * .5 + np.abs(v[:, 1]) * .3))
        s.B = dict(bp=4, sp=7, cp=12, np=-6, hp=-20); c.scaled(.965)
    def frame(s, q):
        c = s.C; p = solve(c, q, s.B)
        arm(p, 'l', q.get('lw', V(10, 7, 53)), q.get('lhd', V(.5, -.85, 0)), q.get('lpm', V(-1, -.3, .2)), q.get('lpole')); arm(p, 'r', q.get('rw', V(15, -11, 50)), q.get('rhd', V(1, .1, .15)), q.get('rpm', V(.05, 0, -1)), q.get('rpole'), space='ground' if q.rs else 'chest')
        hang(p, 'bell1', q.swr, q.sw); p.fk('ground', t=(q.gx, q.gy, 0)); face_(p, 0, q.talk); return p
    IDLE = Loop(12, rw={0: (15.5, -3.5, 47), 3: (21, -10, 57.5), 5: (22, -10, 54), 8: (22, -9, 54), 10: (15.5, -3.5, 47)}, rhd={0: (.7, .7, -.2), 3: (.9, .1, .45), 5: (1, .1, .02), 8: (1, .15, .02), 10: (.7, .7, -.2)}, rpm={0: (-.4, .4, -.8), 3: (.4, 0, -.9), 5: (0, 0, -1), 8: (0, 0, -1), 10: (-.4, .4, -.8)}, hr={0: 0, 3: 10, 7: 13, 10: 0}, hy={0: 0, 3: -8, 7: -11, 10: 0}, hp={0: 0, 5: -3, 7: -4, 11: 0}, bp={0: 0, 5: 2, 8: 2, 11: 0}, cr={0: 0, 5: 2, 8: 2, 11: 0}, sw={0: 0, 3: -4, 5: 4, 7: -3, 9: 3, 11: 0})
    def idle(s, i, n, g): q = s.IDLE.at(i); w = 2 * math.pi * i / n; q['bz'] = .4 * math.sin(w); q['rs'] = 1; q['swr'] = 2 * math.sin(w); q['gx'] = .4 * math.sin(w + 1); return s.frame(q)
    TALK = Loop(8, rw={0: (16, -9, 62), 2: (17, -14, 70), 4: (16, -5, 61), 6: (15.5, -15, 67)}, rhd={0: (.9, .3, .3), 2: (.8, -.1, .6), 4: (.9, .4, .2), 6: (.8, -.2, .5)}, rpm={0: (-.2, .3, .9), 4: (-.3, .6, .7)}, hy={0: 0, 2: -6, 5: 5}, hp={0: 0, 1: 4, 3: -3, 5: 4, 7: -1}, hr={0: 2, 2: 7, 5: -4}, talk={0: 0, 1: .8, 2: .1, 3: .9, 4: 0, 5: .8, 6: .5, 7: 0}, sw={0: 0, 2: 4, 4: -4, 6: 3})
    def talk(s, i, n, g): q = s.TALK.at(i); w = 2 * math.pi * i / n; q['bz'] = .3 * math.sin(w); q['swr'] = 2 * math.cos(w); return s.frame(q)
    CL = dict(idle=(12, True), talk=(8, True))
    PORT = dict(k=4.5, focus=(2, .5, 77.2), X=dict(smile=-.05), soft=dict(smile=.95, cheekup=.45, open=0), pose=dict(cp=6, np=0, hp=-10), softpose=dict(cp=6, np=-2, hp=-12, hr=9, hy=-4))

# =====================================================================  艾倫  hunter
class wasteland_survivor(Role):
    zh = '艾倫'; sub = '獵人'
    def build(s):
        c = s.C = Human(s.name, noid(mats(TAN, leather=M('241710 46301e 6b4a2e 8f683f b08a58', spec=.08), fur=M(FUR, noise=(1.0, .14), crease=.7), scarf=M(RED), sleeve=M('1f2320 353c35 525b4e 767f6c'), hair=M('0f0b0c 1f1715 3a2c24 5c4636', noise=(1, .14), bias=.0), wood=M('4a301c 70492a b98a58', crease=.8), iron=metal('2c3644 5e7088 a9bccb'), **facial('18221c 34483a 5c7a5c 8fae84')), s.hi), s.hi); hi = s.hi
        for a, b in dict(boot='leather', wool='hair', brass='wood', string='fur').items(): c.mats[a] = c.mats[b]
        c.mats['wool'] = M('1f1715 38291f 543f2f'); c.mats['feather'] = M('a47c55 e2ddd0', noise=None, lines=False); c.mats['bow'] = M('70492a b98a58 dfb882', crease=.8, prio=1.25, bias=.12, noise=None); c.mid = {m: i + 1 for i, m in enumerate(c.mats)}
        J = rig(c, dict(sc=('chest', [(6.5, 4.5, 71), (8.4, 5.4, 63), (8.8, 5.8, 54)]))); W0 = J['wrist']
        legs(c, J, 'wool', 'boot', 4.9, 3.8, 2.9, boottop=18)
        ds = wrinkle(.45, 2.6) if hi else None; torso(c, J, 'leather', (6.6, 10.0, 9.6), (5.8, 8.2, 8), (6.2, 8.6, 6), disp=ds)
        for sd in (1, -1):
            sleeve(c, J, sd, 'sleeve', (4.0, 3.3, 3.2, 2.7), .97, disp=ds); hand(c, J, sd, (25, 35)); S, E, W = (side(J, k, sd) for k in ('shoulder', 'elbow', 'wrist')); a = 'la' if sd > 0 else 'ra'
            c.lathe(a + '2', E + (W - E) * .38, E + (W - E) * .95, [(0, 3.4), (.04, 3.9, 'leather', .12), (.3, 3.7), (.32, 3.95, 'fur', .05), (.42, 3.9, 'fur', .05), (.44, 3.5), (.75, 3.3), (.77, 3.6, 'fur', .05), (.87, 3.5, 'fur', .05), (.9, 3.2, 'leather', .1), (1, 2.9)], 'leather', seg=14)
            c.sculpt([(E_('chest', S + V(0, -.6 * sd, 1.0), (4.9, 4.6, 4.2)), 0)], 'leather', .5 if hi else .9, tone=lambda v: .08 * (v[:, 2] < S[2] - 1.0), w=a + '1')
        c.garment([(0, 0, 54, 6.6, 9.0), (0, 0, 46, 7.6, 10), (0, 0, 36, 8.8, 11.4)], 'leather', tunicw, n=6, amp=(.1, 1.0), seed=4, rag=.8, hem=.08) if not hi else None
        belt(c, 53, 7.0, 9.4, 'wool', 1.4, buckle='iron', bone='spine')
        if hi:
            for z in (58, 62, 66): c.tube([(6.2 + .1 * (z - 58), -1.4, z), (6.6 + .1 * (z - 58), 1.4, z + 1.4)], [.28, .28], 'chest', 'fur', n=5, seg=5)
        # fur collar, scarf with a hanging end
        def cr(a, o=0): return V(-.8 + (6.6 + o) * math.cos(a), (8.2 + o) * math.sin(a), 73.4 - 1.6 * math.cos(a))
        c.tube([cr(a) for a in np.linspace(.55, 2 * np.pi - .55, 14)], [2.0, 2.7, 2.7, 2.0], 'chest', 'fur', n=40, seg=10)
        rs0 = np.random.RandomState(5)
        for i in range(260 if hi else 46):
            a = rs0.uniform(.5, 5.78); b = rs0.uniform(-.6, 2.4); o = V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)); p0 = cr(a) + o * 2.0; d = unit(o + V(0, 0, -.7) + rs0.uniform(-.3, .3, 3)); l = rs0.uniform(1.4, 2.4) * (1 if hi else 1.1); c.tube([p0, p0 + d * l * .6, p0 + d * l + V(0, 0, -.5)], [.42 if hi else .8, .3 if hi else .55, .05], 'chest', 'fur', n=5, seg=5, tone=rs0.uniform(-.14, .14))
        for i, (z, r, k_) in enumerate(((73.2, 1.9, 6.0), (75.6, 1.8, 5.2), (77.2, 1.4, 4.7))): c.tube([(-.2 + k_ * math.cos(a), k_ * 1.06 * math.sin(a), z + .5 * math.sin(a * 2 + i) - .9 * math.cos(a)) for a in np.linspace(0, 2 * np.pi, 13)], [r, r], 'neck' if i else 'chest', 'scarf', n=44, seg=9, flat=1.0, bandn=0, tone=.04 * i)
        c.sculpt([(E_('chest', (6.2, 3.2, 72.6), (2.0, 2.2, 1.9)), 0)], 'scarf', .4 if hi else .8, tone=.08)
        c.cloth(['chest', 'sc1', 'sc2'], [(7.0, 2.0, 72), (7.8, 3.8, 72), (6.8, 5.6, 71.4)], (.07, .06, -1), 19, 'scarf', rag=.35, seed=6, out=(1, .2, 0), wave=.6, nv=12)
        neck(c, J, (3.7, 3.4))
        # bow and quiver across the back
        if not hi or True:
            up = unit(V(-.05, .55, 1)); mid = V(-9.0, 1, 63); bk = unit(np.cross(up, V(1, 0, 0))); P = [mid + up * (u * 34) + V(-1, 0, 0) * (4.2 * (1 - u * u) - 1.0) + V(0, 0, 0) for u in np.linspace(-1, 1, 11)]
            c.tube(P, [.7, 1.2, 1.45, 1.2, .7], 'chest', 'bow', n=34, seg=7, tone=.05); c.tube([P[0], P[-1]], [.28, .28], 'chest', 'string', n=8, seg=5, tone=.15)
            q0, q1 = V(-9.5, 7.6, 50), V(-9.5, -8.0, 73); c.lathe('chest', q0, q1, [(0, 2.6), (.05, 3.0, 'leather', .1), (.12, 2.7), (.8, 3.2), (.82, 3.6, 'fur', .1), (.93, 3.7, 'fur', .1), (1, 3.3), (1, 2.4, 'wool')], 'leather', seg=14)
            for i, (a, b_) in enumerate(((.9, .5), (-1.1, .6), (0, -1.2), (1.2, -1.0), (-.6, 1.5))): d = unit(q1 - q0); o = V(0, a * .8, a * .5) + V(b_, 0, 0); t = q1 + o + d * (6.0 + .8 * (i % 3)); c.tube([q1 + o, t], [.3, .3], 'chest', 'wood', n=3, seg=5); [c.sheet(np.array([[t - d * 4 + e * .3, t + e * .3], [t - d * 4.6 + e * 1.5, t - d * .6 + e * 1.5]]), 'chest', 'feather', .15) for e in (V(1, 0, 0), V(-.5, .7, .3), V(-.5, -.7, -.3))]
            c.strip([(-7, -8, 73.5), (1, -7.2, 76.2), (7.0, -2.5, 67), (7.6, 4, 59), (3, 9.4, 53.4), (-7, 7.4, 52)], 1.5, lambda p: p - V(-.5, p[1] * .4, 63), 'chest', 'wool', .12, th=.8)
        if not hi: k0 = V(4.0, -9.6, 53); c.tube([k0 + V(1, 0, 4.4), k0 + V(.4, -.2, 0)], [1.0, 1.0], 'pelvis', 'wood', n=5, seg=7, tone=.15); c.rbox('pelvis', k0 + V(.4, -.2, 0), (1.8, 1.0, .5), 'iron'); c.tube([k0 + V(.3, -.3, -.5), k0 + V(-1.2, -.7, -9.5)], [1.4, .5], 'pelvis', 'leather', n=5, seg=7, flat=.6, tone=.12)
        X = s.X; F, H = head(c, J, 1.0, dict(w=.97, jaw=1.03, chin=1.05, gaunt=.25, nose=1.02, brow=1.12, brows=1.25, age=.06, lip=.95), X, stubble=.07)
        t_ = lambda P: np.clip(hairline(P, .1) * .5, -.8, .62) + .28 * (vnoise(P, 1.5, 3) - .5); shell(c, F, t_, 'hair', tone=lambda v: combed(v))
        strands(c, lambda rs: scalp(F, rs, (-1, .85), (.2, 1)), lambda rs, p: unit(p - V(-1, 0, 11)) * .9 + V(.55, .6 * rs.uniform(-1, 1), .25), 2.7 if hi else 3.6, .32 if hi else .8, 'hair', 340 if hi else 40, 5, .5, .7, F, m=5, out=.6 if hi else .15, vary=.13 if hi else .22)
        strands(c, lambda rs: F.front(np.array(rs.uniform(-4, 4)), np.array(17.0 + rs.uniform(-.2, .8))), lambda rs, p: V(.8, .25 + .3 * rs.uniform(-1, 1), .25), 2.9 if hi else 3.6, .30 if hi else .8, 'hair', 26 if hi else 7, 15, 1.3, .3, F, m=6)
        if hi: a = F.front([3.9, 4.35, 4.5], [13.9, 12.6, 11.9]); c.tube(a + V(.04, 0, 0), [.10, .16, .08], 'head', 'lip', n=8, seg=5, tone=.35)
        endhead(c); s.B = dict(cp=1, np=-4, hp=-10, lfy=1, rfy=1, lft=8, rft=8); c.scaled(1.0)
    CROSS = dict(lw=(10.5, -4.6, 58.6), rw=(9.4, 6.4, 61.6), lhd=(-.25, -1, .22), rhd=(-.3, 1, -.15), lpm=(-1, .1, 0), rpm=(-1, 0, 0))
    def frame(s, q):
        c = s.C; p = solve(c, q, s.B)
        for n, sd in SIDES: arm(p, n, q.get(n + 'w', s.CROSS[n + 'w']), q.get(n + 'hd', s.CROSS[n + 'hd']), q.get(n + 'pm', s.CROSS[n + 'pm']), q.get(n + 'pole', V(-.25, .95 * sd, -.45)))
        p.fk('sc1', q.swr, q.sw - 3); p.fk('sc2', q.swr, q.sw * .8); p.fk('ground'); face_(p, q.blink, q.talk); return p
    X_ = CROSS
    IDLE = Loop(12, hy={0: 0, 1: 0, 3: 34, 5: 34, 7: 0}, hr={0: 0, 3: 3, 7: 0, 9: -5, 11: 0}, hp={0: 0, 3: -3, 7: 5, 9: 5, 11: 0}, cy={0: 0, 3: 6, 5: 6, 7: 0}, rw={0: X_['rw'], 5: X_['rw'], 7: (11.5, -.5, 68.5), 8: (12.2, -2.0, 66), 9: (11.5, -.5, 68.5), 11: X_['rw']}, rhd={0: X_['rhd'], 5: X_['rhd'], 7: (-.45, .55, .7), 9: (-.45, .55, .7), 11: X_['rhd']}, rpm={0: X_['rpm'], 7: (-.8, -.2, -.3), 9: (-.8, -.2, -.3), 11: X_['rpm']}, lw={0: X_['lw'], 6: X_['lw'], 7: (10.5, -3.0, 57), 9: (10.5, -3.0, 57), 11: X_['lw']}, by={0: -.8, 6: 1, 11: -.6}, sw={0: 0, 7: 6, 8: -5, 9: 5, 10: -2}, blink={0: 0, 1: 0, 2: 1, 3: 0})
    def idle(s, i, n, g): q = s.IDLE.at(i); w = 2 * math.pi * i / n; b = .5 + .5 * math.sin(w); q['bz'] = .5 * b - .3; q['cp'] = -1.6 * b; q['swr'] = 2.5 * math.sin(w); return s.frame(q)
    TALK = Loop(8, rw={0: (13, -10, 60), 2: (14, -16, 68), 4: (14, -6, 59), 6: (13, -18, 66)}, rhd={0: (.8, .4, .2), 2: (.75, -.3, .5), 4: (.8, .4, .1), 6: (.7, -.4, .5)}, rpm={0: (-.1, .5, .8)}, rpole={0: (-.45, -.7, -.5)}, lw={0: (9.5, 1, 56)}, lhd={0: (.1, -1, .2)}, hy={0: 0, 2: -6, 4: 6, 6: -2}, hp={0: 0, 1: 4, 3: -3, 5: 5, 7: 0}, hr={0: 0, 3: -4, 6: 4}, talk={0: 0, 1: 1, 2: .4, 3: 0, 4: .9, 5: .3, 6: 1, 7: 0}, sw={0: 0, 3: 3, 6: -2}, cy={0: 0, 2: 4, 5: -3})
    def talk(s, i, n, g): q = s.TALK.at(i); q['bz'] = .3 * math.sin(2 * math.pi * i / n); return s.frame(q)
    CL = dict(idle=(12, True), talk=(8, True))
    PORT = dict(k=5.1, focus=(0, .8, 83), X=dict(up=.85, browz=-.45, outer=.1, gy=6), soft=dict(up=.68, inner=.9, browz=.1, smile=-.25, gz=-14, gy=-14), pose=dict(cp=0, np=-2, hp=-4), softpose=dict(cp=3, np=4, hp=5, hy=-5, hr=-3))

# =====================================================================  米婭  scribe
class guild_clerk(Role):
    zh = '米婭'; sub = '書記'
    def build(s):
        c = s.C = Human(s.name, noid(mats(PALE, dress=M(BLUE, bias=.07), linen=M('80705a ab9a7c cfc19f ebe2c4'), hair=M('2a1410 4c281a 7a4526 a9683a', noise=(1, .08)), leather=M(LEATHER), page=M('ab9a7c cfc19f f3ecd2', crease=.6, noise=None, prio=1.1), ink=M('101626 1d2a44', lines=False, prio=1.25), brass=metal('7a4612 e8a92f'), feather=M('9a917c e2ddd0 f6f2e4', noise=None, prio=1.5, crease=.6), **facial('241610 4e3018 80542a b0824a')), s.hi), s.hi); hi = s.hi
        c.mats['boot'] = c.mats['leather']; (c.mats.update(skin=Mat('4a2a24 7c4a3c ab7560 cf9f86 e6c3a8 f5e2ca', noise=(1.2, .02), crease=1.6, spec=.06, edge=.06, bias=.075), lip=Mat('4e1f1c 8a3f36 b0604f cc8570', noise=None, lines=False, prio=1.15, bias=.05)) if hi else 0); c.mid = {m: i + 1 for i, m in enumerate(c.mats)}
        J = rig(c, dict(book=('chest', [(13, 5, 57), (13, 5, 62)])), shoulder=(-.8, 10.4, 70), elbow=(-2, 13.4, 57.3), wrist=(1.5, 14.2, 45), hand=(2.4, 14.4, 39.4), hip=(0, 4.2, 46.5), knee=(1.2, 4.5, 26), ankle=(-.5, 4.6, 7), ball=(4.4, 5.0, 2), toe=(9, 5.6, 1.6), head=(.6, 0, 79))
        legs(c, J, 'dress', 'boot', 4.6, 3.4, 2.6)
        ds = wrinkle(.35, 2.4) if hi else None; torso(c, J, 'dress', (6.0, 8.8, 8.8), (5.2, 6.9, 8), (6.8, 8.8, 6), disp=ds, trap=2.4)
        c.sculpt([(E_('chest', (2.4, 2.8 * sd, 64.0), (3.7, 3.9, 4.2)), 1.5) for sd in (1, -1)], 'dress', .5 if hi else 1.0, part=c.pid)
        for sd in (1, -1):
            sleeve(c, J, sd, 'dress', (3.6, 3.4, 3.4, 3.4), .22, disp=ds); S, E, W = (side(J, k, sd) for k in ('shoulder', 'elbow', 'wrist')); a = 'la' if sd > 0 else 'ra'; d = unit(W - E)
            c.lathe(a + '2', E + d * 1.5, E + d * 4.4, [(0, 3.2), (.05, 4.0, 'linen', .05), (.45, 4.3, 'linen', .1), (.5, 3.8, 'linen', -.1), (.95, 4.0, 'linen', .05), (1, 3.0)], 'linen', seg=14); forearm(c, J, sd, r=(2.6, 1.95)); hand(c, J, sd, (45, 55) if sd < 0 else (30, 25), k=.92, tips='ink' if sd < 0 else None)
        rw = [(0, 0, 58, 5.6, 7.4), (.2, 0, 53, 5.6, 7.2), (0, 0, 46, 7.6, 9.6), (0, 0, 26, 10.4, 12.2), (0, 0, 5, 13.2, 14.8)]
        def dw(q, th, P): z = P[..., 2]; ch = smooth(z, 50, 58); g = smooth(-z, -46, -10) * .97; return {'spine': ch, 'pelvis': (1 - ch) * (1 - g), 'ground': (1 - ch) * g}
        if not hi: c.garment(rw, 'dress', dw, n=10, amp=(0, 1.9), seed=22, ft=.12, hem=.10)
        belt(c, 53.4, 5.9, 7.6, 'leather', 1.1, buckle='brass', bone='spine')
        c.sculpt([(E_('pelvis', (4.5, -7.8, 46.5), (2.4, 1.9, 3.0)), 0)], 'leather', .8, tone=.08) if not hi else None
        # linen collar + lacing
        c.garment([(.0, 0, 76.4, 4.4, 4.4), (-.4, 0, 74.4, 5.8, 6.6), (-.2, 0, 71.6, 7.2, 8.6)], 'linen', lambda q, th, P: {'chest': 1 + 0 * P[..., 0]}, n=4, amp=(.05, .25), arc=(9, 351), seed=2)
        if hi:
            for z in (69, 66, 63): c.tube([(6.6, -1.2, z), (7.2, 1.2, z + 1.4)], [.22, .22], 'chest', 'linen', n=4, seg=5); c.tube([(7.2, -1.2, z + 1.4), (6.6, 1.2, z)], [.22, .22], 'chest', 'linen', n=4, seg=5)
        neck(c, J, (3.0, 2.7))
        # ledger: thick, open, resting on the left forearm
        if not hi:
            o = V(13, 5, 58); i0 = len(c.V)
            for u in (1, -1):
                c.rbox('book1', o + V(0, 4.9 * u, -.9), (6.3, 5.0, .55), 'leather', e=.2, tone=.06); c.rbox('book1', o + V(0, 4.5 * u, .4), (5.7, 4.5, 1.15), 'page', e=.25)
                for k_ in range(4): c.tube([o + V(3.6 - 2.3 * k_, (4.5 - 3.0) * u, 1.6), o + V(3.6 - 2.3 * k_, (4.5 + 2.6) * u, 1.6)], [.32, .32], 'book1', 'ink', n=3, seg=4) if (u > 0 or k_ < 2) else None
            W = side(J, 'wrist', -1); g = W + V(3.6, 1.6, -5.8); c.tube([g + V(-1.0, .8, -2.6), g + V(.3, 0, 0), g + V(3.2, -1.0, 5.0)], [.12, .4, .35], 'ra3', 'feather', n=7, seg=5); c.tube([g + V(1.2, -.3, 1.4), g + V(3.6, -1.4, 6.2), g + V(4.6, -2.4, 11.5)], [.5, 1.5, .2], 'ra3', 'feather', n=9, seg=6, flat=.4, tone=.12)
        X = s.X; F, H = head(c, J, .97, dict(w=.95, jaw=.74, chin=.72, nose=.55, nosew=.72, cheek=.85, full=.75, brow=.35, brows=.85, eye=1.3, eyex=3.25, lip=1.3, age=0, lashes=1), X, tone=(lambda v: -.12 * smooth(vnoise(v, .62, 31), .70, .78) * (np.abs(v[:, 2] - 8.2) < 1.8) * (np.abs(v[:, 1]) < 4.8) - .16 * np.exp(-((v[:, 1] - 4.1) / .9) ** 2 - ((v[:, 2] - 6.6) / .35) ** 2)) if hi else None)
        if hi:
            for y, z, ry, rz in ((3.55, 6.9, .75, .34), (4.3, 6.35, .5, .26)): q = F.front(np.array(y), np.array(z)); c.sculpt([(E_('head', q + V(-.12, 0, 0), (.32, ry, rz)), 0)], 'ink', .12)
        L = lambda P: P[..., 2] - .35 * np.abs(P[..., 1]) * (P[..., 0] > 3) + .9 * (P[..., 0] > 3) - np.interp(P[..., 0], [-9, -4, -.5, 1.5, 3.2, 5.2, 8], [2.6, 3.4, 6.4, 11.0, 13.8, 15.2, 15.8]); part_ = lambda v: (.10 * np.sin(np.arctan2(v[:, 1], v[:, 2] - 9) * 60 + 3 * np.sin(v[:, 0] * .8)) if hi else 0) + .13 * np.sin(np.arctan2(v[:, 1], v[:, 2] - 9) * 24 + 3 * np.sin(v[:, 0] * .5)) * np.cos(v[:, 0] * .35)
        shell(c, F, lambda P: np.clip(L(P) * .5, -.8, .85) + .12 * np.sin(np.arctan2(P[..., 1], P[..., 2] - 9) * 24) * (P[..., 0] < 7) - .35 * np.exp(-(P[..., 1] / .35) ** 2) * (P[..., 0] > -2), 'hair', tone=part_)
        bun = V(-8.2, 0, 17.0); c.sculpt([(E_('head', bun, (4.0, 4.6, 3.9)), 0)], 'hair', .25 if hi else .7, tone=lambda v: .16 * np.sin(np.arctan2(v[:, 1], v[:, 2] - 17) * 3 + np.linalg.norm(v - bun, axis=1) * 2 + v[:, 0] * 2.2), disp=(lambda G: .3 * np.sin(np.arctan2(G[..., 1], G[..., 2] - 17) * 3 + G[..., 0] * 2.2)) if hi else None)
        q0, q1 = bun + V(1.2, -6.4, -2.6), bun + V(-.8, 6.0, 2.2); c.tube([q0, q1], [.22, .3] if hi else [.7, .8], 'head', 'feather', n=6, seg=5)
        qq = [q1, q1 + V(-.6, 3.2, 2.6), q1 + V(-2.2, 5.2, 6.4)]; c.tube(qq, [.7, 1.6, .15] if hi else [1.1, 2.1, .7], 'head', 'feather', n=14, seg=8, flat=.25 if hi else .7, tone=.05); c.tube([q + V(.4, 0, 0) for q in qq], [.16, .1], 'head', 'linen', n=8, seg=5, tone=-.2)
        for sd in (1, -1): strands(c, lambda rs: F.hit((rs.uniform(1.2, 2.6), 9 * sd, 13.4 + rs.uniform(-1, 1.2)), (0, -sd, 0)), V(.05, .02 * sd, -1), 7.5, .18 if hi else .5, 'hair', 9 if hi else 2, 44 + sd, .5, .12, F, m=8)
        endhead(c); s.B = dict(cp=2, np=0, hp=-13); c.scaled(.955)
    def frame(s, q):
        c = s.C; p = solve(c, q, s.B); p.fk('book1', q.bkr, q.bkp - 24, 0, (q.bkx, 0, q.bkz)); arm(p, 'l', (11.0, 11.0, 54.6), (.55, -.85, .12), (0, 0, 1), (-.4, .8, -.6), space='chest'); 
        arm(p, 'r', q.get('rw', V(11, -5, 62)), q.get('rhd', V(.62, .7, -.35)), q.get('rpm', V(-.3, .1, -1)), (-.4, -.85, -.35)); p.fk('ground', t=(q.gx, q.gy, 0)); face_(p, q.blink, q.talk); return p
    IDLE = Loop(12, rw={0: (10.5, -5.6, 61), 1: (11.2, -3.4, 60.6), 2: (10.4, -5.4, 60.6), 3: (11, -3.0, 60.2), 4: (10.2, -5.2, 60.2), 5: (10.6, -3.4, 60), 6: (9.5, -10.5, 63.5), 10: (9.5, -10.5, 63.5), 11: (10, -7.5, 62)}, rhd={0: (.62, .7, -.35), 5: (.62, .7, -.35), 7: (.5, .5, .6), 10: (.5, .5, .6), 11: (.6, .65, 0)}, hp={0: 8, 5: 8, 6: 2, 8: 13, 9: 13, 11: 7}, hy={0: 4, 5: 5, 6: -6, 8: 6, 11: 4}, np={0: 4, 6: 0, 8: 8, 9: 8, 11: 4}, bkz={0: 0, 7: 0, 8: 5.5, 9: 5.5, 11: 0}, bkp={0: 0, 7: 0, 8: -8, 9: -8, 11: 0}, talk={0: 0, 7: 0, 8: .55, 9: .55, 10: 0}, blink={0: 0, 5: 0, 6: 1, 7: 0}, by={0: -.7, 6: .7})
    def idle(s, i, n, g): q = s.IDLE.at(i); w = 2 * math.pi * i / n; q['bz'] = .35 * math.sin(w); q['gx'] = .3 * math.sin(w); q['gy'] = .3 * math.cos(w); return s.frame(q)
    TALK = Loop(8, rw={0: (12, -9, 63), 2: (12, -15, 71), 4: (13, -7, 62), 6: (11.5, -16, 69)}, rhd={0: (.7, .4, .3), 2: (.6, 0, .8), 4: (.8, .5, .1), 6: (.6, -.1, .7)}, rpm={0: (-.3, .7, .5)}, hy={0: 0, 2: 5, 4: -5, 6: 2}, hp={0: -3, 1: 3, 3: -5, 5: 3, 7: -4}, hr={0: 0, 2: 5, 5: -4}, talk={0: 0, 1: .9, 2: .3, 3: 1, 4: .2, 5: .9, 6: 0, 7: .7}, np={0: -4}, cy={0: 0, 2: 3, 5: -3})
    def talk(s, i, n, g): q = s.TALK.at(i); w = 2 * math.pi * i / n; q['bz'] = .3 * math.sin(w); q['gx'] = .3 * math.sin(w); return s.frame(q)
    CL = dict(idle=(12, True), talk=(8, True))
    PORT = dict(k=5.2, focus=(-1.4, .3, 82.5), X=dict(up=.86, lo=.9, browz=.3, outer=.35, smile=.18, gy=3), soft=dict(up=.74, lo=.6, inner=.55, browz=.45, smile=.8, cheekup=.9, gz=-3), pose=dict(cp=0, np=1, hp=-3), softpose=dict(cp=2, np=2, hp=1, hr=7, hy=2))

# =====================================================================  赫伯  old scout
class route_scout(Role):
    zh = '赫伯'; sub = '老斥候'
    def build(s):
        c = s.C = Human(s.name, noid(mats(WEATHER, cloak=M(CLOAK, spec=.10, bias=.05), hat=M('2a1a12 46301f 6b4c32 8f6c4a'), wool=M('24261f 3f4236 5f6350 84876f'), leather=M(LEATHER), wood=M('4a301c 70492a b98a58', crease=.8), hair=M(WHITE, noise=(1, .08)), bone=M(BONE, noise=None, prio=1.5, crease=.6, bias=.2), **facial('1c2430 3c4c5c 6e8494 a4b8c0')), s.hi), s.hi); hi = s.hi
        c.mats['boot'] = c.mats['leather']; c.mats['cord'] = c.mats['leather']; c.mats['iron'] = c.mats['wool']; c.mid = {m: i + 1 for i, m in enumerate(c.mats)}
        J = rig(c, dict(), shoulder=(-.8, 11.8, 70.5), head=(2.2, 0, 78.4)); c.bone('staff', 'ground', (15, -15, 0), (15, -15, 90)); c.bone('wm1', 'staff', (15.5, -16.6, 86), (15.5, -16.6, 72)); c.bone('wn1', 'staff', (15.5, -13.4, 84), (15.5, -13.4, 72))
        legs(c, J, 'wool', 'boot', 4.8, 3.8, 2.9, boottop=17)
        ds = wrinkle(.5, 2.8) if hi else None; torso(c, J, 'wool', (6.6, 9.8, 9.4), (6, 8.2, 8), (6.4, 8.8, 6), disp=ds)
        c.garment([(0, 0, 54, 6.8, 9.0), (0, 0, 46, 7.8, 10), (0, 0, 33, 9.4, 12)], 'wool', tunicw, n=7, amp=(.1, 1.2), seed=4, rag=1) if not hi else None
        belt(c, 53, 7.2, 9.4, 'leather', 1.3, buckle='bone', bone='spine')
        for sd in (1, -1): sleeve(c, J, sd, 'wool', (4.0, 3.4, 3.3, 2.9), .97, cuff='leather', disp=ds); hand(c, J, sd, (72, 75) if sd < 0 else (30, 40), k=1.02)
        def cw(q, th, P): z = P[..., 2]; ch = smooth(z, 50, 64); g = smooth(-z, -50, -12) * .85; return {'chest': ch, 'pelvis': (1 - ch) * (1 - g), 'ground': (1 - ch) * g}
        rw = [(-.6, 0, 76.4, 4.8, 5.4), (-.8, 0, 74.2, 7.4, 11.0), (-1, 0, 69, 9.2, 16.4), (-1.6, 0, 58, 9.8, 18.4), (-2, 0, 42, 10.8, 18.6), (-2.4, 0, 26, 12, 18.8), (-2.6, 0, 11, 13.2, 19.6)]
        for a_, sg in (((20, 291), 0),): c.garment(rw, 'cloak', cw, n=11, amp=(.1, 2.0), seed=31, arc=a_, rag=2.6, ft=.10, hem=-.05)
        c.garment([(-.4, 0, 78.2, 6.0, 6.4), (-.6, 0, 75.8, 7.2, 8.6), (-.8, 0, 73, 9.4, 13.4), (-1, 0, 68.4, 10.6, 17.2)], 'cloak', lambda q, th, P: {'chest': 1 + 0 * P[..., 0]}, n=7, amp=(.2, .8), seed=9, arc=(10, 350), rag=1.2, tone=.07)
        c.lathe('chest', (6.6, 0, 74.4), (8.0, 0, 74.2), [(0, 2.2), (.4, 2.3), (1, 1.4)], 'bone', seg=12)
        neck(c, J, (3.5, 3.2), old=1)
        # staff with bone waymarks
        P0 = V(15, -15, 0)
        if not hi:
            c.tube([P0, P0 + V(.3, .3, 30), P0 + V(-.4, -.2, 62), P0 + V(.3, .4, 92), P0 + V(1.8, 1.2, 97)], [1.1, 1.15, 1.2, 1.35, 1.0], 'staff', 'wood', n=30, seg=8, bandn=6, bump=.08, tone=.05); c.lathe('staff', P0 + V(0, 0, 84), P0 + V(.2, .2, 88), [(0, 1.3), (.1, 1.9), (.9, 1.9), (1, 1.3)], 'cord', seg=10)
            for b, o, zs in (('wm1', V(1.0, -3.6, 0), (81, 75.6, 70.2)), ('wn1', V(1.6, 3.4, 0), (79, 73.6))):
                c.tube([P0 + o * .5 + V(0, 0, 86), P0 + o + V(0, 0, 84.5), P0 + o + V(0, 0, zs[-1])], [.3, .3], b, 'cord', n=8, seg=5)
                for i, z in enumerate(zs): c.tube([P0 + o + V(0, -.4, z + 2.0), P0 + o + V(0, 0, z), P0 + o + V(0, .4, z - 2.0)], [1.7, 1.0, 1.7], b, 'bone', n=8, seg=7, tone=.05 * i)
        X = s.X; F, H = head(c, J, 1.0, dict(w=.96, gaunt=.8, jaw=.98, nose=1.15, nosew=1.1, hook=.8, age=1.0, brow=1.15, brows=1.35, lip=.75), X, ears=(0, 1), stubble=.05)
        t_ = lambda P: np.clip(hairline(P, .2) * .4, -.8, .6); shell(c, F, t_, 'hair', tone=lambda v: combed(v))
        for sd in (1, -1):                                                 # long thin hair, leaving the scarred ear bare on the left
            strands(c, lambda rs: F.hit((rs.uniform(-8.5, -4.2 if sd > 0 else -1), 12 * sd, 11 + rs.uniform(-3, 2)), (.15, -sd, 0)), V(-.15, .12 * sd, -1), 11, .36 if hi else .9, 'hair', 60 if hi else 7, 14 + sd, .4, .3, F, m=9)
        for sd in (1, -1):
            for i in range(26 if hi else 2): q = i / (25 if hi else 1); a = F.front(np.array((.05 + 2.3 * q) * sd), np.array(6.0 - .3 * q)); c.tube([a, a + V(.45, .45 * q * sd, -.7), a + V(.25, (.12 + 1.6 * q) * sd, -1.9 - .5 * q), a + V(-.3, (.2 + 2.1 * q) * sd, -2.5 - 3.3 * q)], [.28 if hi else .7, .36 if hi else .8, .3 if hi else .6, .05], 'head', 'hair', n=10, seg=6, tone=.12 * math.sin(i * 2.1))
        strands(c, lambda rs: F.front(np.array(rs.uniform(-2.2, 2.2)), np.array(rs.uniform(.9, 2.4))), V(.25, 0, -1), 3.2, .22 if hi else .7, 'hair', 40 if hi else 4, 18, .2, .3, None, m=5)
        # wide felt hat pushed back on the head
        ax = unit(V(-.42, .05, 1)); bz = V(-1.2, 0, 14.6); nu = 72 if hi else 40; R = align(V(0, 0, 1), ax); a = np.linspace(0, 2 * np.pi, nu, endpoint=False); rr = [(6.0, -.6), (7.8, -.25), (8.4, -.1), (10.8, -.35), (13.2, -.5), (15.4, -.2), (15.9, .15), (15.4, .35), (13.0, .1), (10.0, .25), (7.6, .6), (7.35, 2.6), (6.9, 5.4), (6.1, 7.3), (4.2, 7.6), (2.0, 7.0), (.05, 6.9)]; k = 1.0
        P = np.zeros((nu, len(rr), 3)); 
        for j, (r, z) in enumerate(rr): w_ = max(0, (r - 9) / 6); P[:, j, 0] = r * np.cos(a) * k * (1.05 - .06 * w_); P[:, j, 1] = r * np.sin(a) * k * .98; P[:, j, 2] = z + w_ * (1.1 * np.cos(2 * a + .4) - .7 + .5 * np.sin(3 * a)) - (1.3 * np.exp(-(np.sin(a) / .35) ** 2) if 6 < z else 0)
        c.sheet(P @ R.T + bz, 'head', 'hat', np.array([[-.15] * 3 + [-.1] * 3 + [.12] * 2 + [0] * 9]) + .04 * np.sin(a * 5)[:, None], closed=True)
        c.lathe('head', bz + ax * .7, bz + ax * 2.6, [(0, 7.55), (.05, 7.75, 'cord', .05), (.95, 7.45, 'cord', .05), (1, 7.2)], 'cord', seg=30)
        for i in range(3): o = bz + R @ V(7.7 * math.cos(.75 + .3 * i), 7.6 * math.sin(.75 + .3 * i), 1.6); c.tube([o + V(0, 0, 1.5), o - V(0, 0, 1.2)], [.55, .3], 'head', 'bone', n=5, seg=6)
        endhead(c); s.B = dict(bp=3, cp=7, np=-8, hp=-14); c.scaled(.945)
    def frame(s, q):
        c = s.C; p = solve(c, q, s.B); p.fk('ground'); tl = rot(q.str_, q.stp); p.fk('staff', abs_rot=tl); hang(p, 'wm1', 2 * q.swr, 1.5 * q.sw); hang(p, 'wn1', -1.5 * q.swr, q.sw * 1.2 + 2)
        P0 = V(15, -15, 0); z = q.get('gz', 63); gp = (p.D['staff'] @ np.append((P0 + V(0, 0, z)) * c.S, 1))[:3] / c.S       # grip point on the staff
        up = tl[:, 2]; f = unit(V(.55, .55, .0)); f = unit(f - up * (f @ up)); pm = unit(np.cross(up, f)) * 1.0; arm(p, 'r', gp - f * 4.0 - pm * 1.9, f, pm, (-.5, -.8, -.4), space=None)
        arm(p, 'l', q.get('lw', V(5, 15.0, 49)), q.get('lhd', V(.4, -.1, -.9)), q.get('lpm', V(-.1, -1, 0)), q.get('lpole')); p.fk('ground', t=(0, 0, 0)); face_(p, q.blink, q.talk); return p
    IDLE = Loop(12, bx={0: 0, 3: 2.2, 6: 2.4, 9: .4, 11: 0}, by={0: 0, 3: -1.8, 7: -1.8, 10: 0}, bp={0: 0, 3: 4, 6: 4, 9: 0}, cr={0: 0, 3: 3, 6: 3, 9: 0}, hy={0: 0, 1: 0, 4: 30, 6: 30, 9: -20, 10: -20}, hp={0: 0, 4: -8, 6: -8, 9: -5, 11: 0}, stp={0: 0, 3: 2.5, 6: 2.5, 9: 0}, sw={0: 0, 3: -4, 5: 4, 7: -3, 9: 3, 11: 0}, swr={0: 1, 6: -2}, blink={0: 0, 1: 0, 2: 1, 3: 0})
    def idle(s, i, n, g): q = s.IDLE.at(i); w = 2 * math.pi * i / n; q['bz'] = .35 * math.sin(w); return s.frame(q)
    TALK = Loop(8, lw={0: (14, 9, 61), 2: (15, 15, 69), 4: (14, 5, 59), 6: (14, 17, 66)}, lhd={0: (.9, -.2, .2), 2: (.8, .3, .5), 4: (.9, -.3, 0), 6: (.8, .4, .3)}, lpm={0: (0, -.5, .8)}, hy={0: 0, 2: 6, 5: -6}, hp={0: 0, 1: 5, 3: -4, 5: 5, 7: -1}, hr={0: 0, 2: -4, 5: 4}, talk={0: 0, 1: 1, 2: .2, 3: .9, 4: .3, 5: 1, 6: 0, 7: .6}, sw={0: 0, 2: 3, 5: -3}, swr={0: 0, 4: 2}, cy={0: 0, 2: -4, 5: 3})
    def talk(s, i, n, g): q = s.TALK.at(i); q['bz'] = .3 * math.sin(2 * math.pi * i / n); return s.frame(q)
    CL = dict(idle=(12, True), talk=(8, True))
    PORT = dict(k=4.75, focus=(0, .8, 82.5), X=dict(up=.66, lo=.8, browz=-.35, gy=3, gz=2), soft=dict(up=.5, lo=.7, inner=.65, browz=.3, smile=.35, cheekup=.6, gz=-8), pose=dict(cp=2, np=-3, hp=-7), softpose=dict(cp=5, np=2, hp=0, hr=4))

# =====================================================================  well workers
class _worker(Role):
    CL = dict(idle=(12, True), move=(8, True), fear=(6, False)); STRIDE = 40; DUTY = .58
    def move(s, i, n, g):
        t = i / n; w = 2 * math.pi * t; q = walk_feet(t, g, s.STRIDE, s.DUTY, 5.5); q = {k: v / (1 if k.endswith('m') else 1) for k, v in q.items()}; c2 = math.cos(2 * w - 1.0); s1 = math.cos(w - .15)
        q.update(bz=-3.0 - 2.2 * (g - 1) - 1.0 * c2, by=1.5 * math.sin(w - .25), roll=-1.2 * math.sin(w - .25), py=-6 * s1, sy=5 * s1, cy=6 * s1, hy=-5 * s1, hp=1.5 * c2, bp=3); return s.walkarms(q, w, i)
class well_worker_a(_worker):
    zh = '井工甲'; sub = '挑水工'
    def build(s):
        c = s.C = Human(s.name, noid(mats(WEATHER, tunic=M('2a1e16 4a3626 6e5339 927350 b39470'), linen=M(LINEN), wool=M('26282c 40434a 5e636b'), leather=M(LEATHER), hair=M('1f1510 3a2a1e 5a4431'), wood=M('4a301c 70492a 966840 b98a58', crease=.8), iron=metal('1a202b 435164 a9bccb'), **facial('20140c 4a2e18 7a5228 a87a40')), s.hi), s.hi)
        c.mats['boot'] = c.mats['leather']; c.mats['rope'] = c.mats['linen']; c.mats['dark'] = c.mats['hair']; c.mid = {m: i + 1 for i, m in enumerate(c.mats)}
        J = rig(c, dict(bk=('la3', [(2.4, 17.9, 39), (2.4, 17.9, 26)])), shoulder=(-.8, 13, 70), elbow=(-2, 17, 57), wrist=(1.5, 18.2, 44.6), hand=(2.4, 18.2, 38.6), head=(1.4, 0, 78.6), hip=(0, 5.2, 46.5), knee=(1.2, 5.9, 26), ankle=(-.5, 6.2, 7), ball=(4.6, 6.8, 2), toe=(9.6, 7.8, 1.6))
        legs(c, J, 'wool', 'boot', 5.6, 4.4, 3.3, wrap='linen', boottop=10); torso(c, J, 'tunic', (7.4, 11.6, 9.8), (7.6, 10, 9), (7.4, 10, 6))
        for sd in (1, -1): sleeve(c, J, sd, 'tunic', (4.4, 4.0, 3.9, 3.8), .30, cuff='tunic'); forearm(c, J, sd, r=(3.4, 2.5), t0=.15); hand(c, J, sd, (75, 70) if sd > 0 else (20, 30), k=1.1)
        c.garment([(0, 0, 54, 8.0, 10.6), (0, 0, 46, 8.8, 11.6), (0, 0, 32, 10.4, 13.4)], 'tunic', tunicw, n=8, amp=(.1, 1.3), seed=14, rag=1.2); belt(c, 53, 8.3, 10.9, 'leather', 1.3, buckle='iron', bone='spine')
        c.garment([(-.4, 0, 76.4, 5.4, 5.8), (-.4, 0, 73.4, 7.4, 9.0)], 'linen', lambda q, th, P: {'chest': 1 + 0 * P[..., 0]}, n=5, amp=(.2, .3), arc=(14, 346)); neck(c, J, (4.2, 3.9))
        pth = [(1, -9.4, 76.0), (8.0, -5, 69), (9.6, 2.5, 60), (8.2, 9.6, 51), (0, 12.4, 47.5), (-8, 9.6, 51), (-9.2, 1.5, 61), (-7.4, -6, 71.5), (1, -9.4, 76.0)]
        for i in range(3): o = (i - 1) * 1.8; c.rope([V(*p) + V(.35 * abs(i - 1), o * .75, o * .75) for p in pth], 1.0, 'chest', 'rope', turns=26, n=100, seg=7, tone=.05 * (i - 1) - .02)
        bucket(c, 'bk1', (2.6, 16.6, 39.4), 5.2, 9, 4.6)
        F, H = head(c, J, 1.0, dict(w=1.05, jaw=1.08, nosew=1.25, full=.3, brows=1.3, age=.3), {}, ears=(0, 0)); 
        cap = lambda P: np.clip(np.minimum(hairline(P, -.6), 30) * .5, -.8, .7); shell(c, F, cap, 'linen', tone=lambda v: .06 * np.sin(v[:, 1] * 1.3) - .10 * (np.abs(v[:, 1]) < .35))
        for sd in (1, -1): c.tube([F.hit((1.4, 12 * sd, 7), (0, -sd, 0)), F.hit((3, 12 * sd, 3), (0, -sd, .1)), (4.5, .8 * sd, -.3)], [.5, .45], 'head', 'linen', n=8, seg=5)
        bt = lambda P: np.where(P[..., 0] > -.6, np.clip((np.interp(P[..., 0], [-1, 1, 3.5, 5.5, 8, 10], [8.5, 7.6, 5.6, 4.6, 3.9, 3.8]) - P[..., 2]) * .8, -.8, .8), -.8); shell(c, F, bt, 'hair', tone=lambda v: combed(v), lo=V(-2, -10, -3), hi=V(11, 10, 12)); m = F.front([-2.6, 0, 2.6], [5.0, 5.9, 5.0]); c.tube(m + V(.1, 0, 0), [.5, .8, .5], 'head', 'hair', n=7, seg=6)
        endhead(c); s.B = dict(bp=3, cp=5, np=-6, hp=-11); c.scaled(.965)
    def frame(s, q):
        c = s.C; p = solve(c, q, s.B); 
        for n, sd in SIDES: arm(p, n, q.get(n + 'w', V(2.5, 19.5 * sd, 46)), q.get(n + 'hd', V(.12, 0, -1)), q.get(n + 'pm', V(0, -sd, 0)), q.get(n + 'pole'), space=q.get(n + 'sp', 'chest'))
        R = p.D['la3'][:3, :3]; hang(p, 'bk1', q.swr, q.sw); p.fk('ground'); face_(p, q.blink, q.talk); return p
    IDLE = Loop(12, rw={0: (2.5, -19.5, 46), 2: (2.5, -19.5, 46), 5: (8.6, -6.5, 86), 6: (9.0, -2.5, 86.5), 7: (8.6, -6.5, 86), 9: (2.5, -19.5, 46)}, rhd={0: (.15, 0, -1), 2: (.15, 0, -1), 5: (-.3, .9, .3), 7: (-.3, .9, .3), 9: (.15, 0, -1)}, rpm={0: (0, 1, 0), 2: (0, 1, 0), 5: (-1, -.2, 0), 7: (-1, -.2, 0), 9: (0, 1, 0)}, rpole={0: (-.45, -.75, -.5), 3: (-.45, -.75, -.5), 5: (.2, -1, -.1), 7: (.2, -1, -.1), 9: (-.45, -.75, -.5)}, hp={0: 0, 5: 8, 7: 8, 9: -4, 11: 0}, hy={0: 0, 5: 4, 7: -4, 9: 12, 11: 2}, by={0: 1.4, 5: -1.4, 9: .6}, cr={0: 0, 5: 3, 8: 0}, sw={0: 1, 3: -2, 6: 2, 9: -2}, blink={0: 0, 5: 0, 6: 1, 7: 0})
    def idle(s, i, n, g): q = s.IDLE.at(i); w = 2 * math.pi * i / n; q['bz'] = .4 * math.sin(w) - .3; q['cp'] = 1.3 * math.sin(w); q['swr'] = 2 * math.sin(w + 1); return s.frame(q)
    def walkarms(s, q, w, i): sn = math.cos(w - .3); q['rw'] = V(3.5 + 9 * sn, -18.6, 47 + 2.0 * abs(sn)); q['lw'] = V(2.5 - 2.5 * sn, 20.0, 46); q['rhd'] = V(.25 + .3 * sn, .1, -1); q['sw'] = 9 * math.sin(w - .8); q['swr'] = 4 * math.cos(w); q['by'] = q['by'] + .5; q['cr'] = 2.5; return s.frame(Fr(q))
    FEAR = Loop(6, False, bz={0: -2, 1: -7, 2: -13, 3: -16, 5: -16.5}, bp={0: -4, 1: 6, 2: 14, 3: 18, 5: 19}, sp={0: -2, 2: 8, 3: 10}, cp={0: -4, 2: 10, 3: 13}, bx={0: -2, 2: -4, 3: -5}, np={0: -4, 2: 6, 3: 8}, hp={0: -6, 2: 2, 3: 6, 5: 2}, hy={0: 10, 2: -6, 4: 5, 5: -3}, rw={0: (12, -14, 66), 1: (13, -10, 80), 2: (9, -5, 92), 3: (6, -3.5, 94)}, rhd={0: (.2, .3, 1), 1: (0, .5, .9), 2: (-.6, .8, .1), 3: (-.7, .7, -.2)}, rpm={0: (1, 0, 0), 2: (0, 0, -1), 3: (-.2, 0, -1)}, rpole={0: (.2, -.9, -.4), 3: (.7, -.8, 0)}, lw={0: (5, 21, 48), 2: (11, 12, 56), 3: (12, 8, 58)}, lhd={0: (.3, .2, -1), 2: (.5, -.5, -.7), 3: (.4, -.6, -.7)}, sw={0: -10, 1: 14, 2: -8, 3: 4, 5: 0}, lfx={0: -3, 2: 3, 3: 4}, rfx={0: 3, 2: -4, 3: -5}, rfm={0: 0, 2: 22, 3: 34}, lfm={0: 8, 1: 0}, talk={0: 1, 5: .8})
    def fear(s, i, n, g): return s.frame(s.FEAR.at(i))
class well_worker_b(_worker):
    zh = '井工乙'; sub = '掘井工'
    def build(s):
        c = s.C = Human(s.name, noid(mats(TAN, dress=M('1f2a22 35463a 516552 758a70'), scarf=M('2a2530 4c4454 756a78 a0949a'), linen=M(LINEN), leather=M(LEATHER), wood=M('4a301c 70492a 966840 b98a58', crease=.8), iron=metal('1a202b 435164 7e93aa a9bccb'), **facial('20140c 4a2e18 7a5228 a87a40')), s.hi), s.hi)
        c.mats['boot'] = c.mats['leather']; c.mats['rope'] = c.mats['linen']; c.mats['dark'] = c.mats['leather']; c.mats['hair'] = c.mats['leather']; c.mats['wool'] = M('24130c 4a2715 5a4431 7d6349'); c.mid = {m: i + 1 for i, m in enumerate(c.mats)}
        J = rig(c, dict(bk=('pelvis', [(-5, 11.5, 50), (-5, 11.5, 40)])), shoulder=(-.8, 11, 70), elbow=(-2, 14.2, 57.3), wrist=(1.5, 15, 44.8), hand=(2.4, 15.2, 39), head=(1.0, 0, 78.8))
        legs(c, J, 'wool', 'boot', 5.0, 3.8, 2.9, boottop=16); torso(c, J, 'dress', (6.4, 9.4, 9), (5.8, 7.6, 8), (7.0, 9.2, 6), trap=2.5); c.sculpt([(E_('chest', (3.4, 3.1 * sd, 64.5), (3.8, 3.7, 3.7)), 1.5) for sd in (1, -1)], 'dress', 1.0, part=c.pid)
        for sd in (1, -1): sleeve(c, J, sd, 'linen', (3.9, 3.7, 3.7, 3.6), .42, cuff='linen'); forearm(c, J, sd, r=(2.9, 2.2), t0=.2); hand(c, J, sd, (75, 70), k=1.0)
        c.garment([(0, 0, 55, 6.6, 8.4), (0, 0, 46, 8.4, 10.6), (0, 0, 26, 11.4, 14.2)], 'dress', tunicw, n=9, amp=(.1, 1.7), seed=17, rag=1.0, hem=-.06); c.garment([(.6, 0, 54, 6.8, 8.4), (.8, 0, 45, 8.6, 10.6), (1, 0, 30, 11.2, 13.4)], 'linen', tunicw, n=5, amp=(0, 1.0), seed=6, arc=(-46, 46), rag=.8, tone=-.04)
        belt(c, 53.4, 6.9, 8.8, 'leather', 1.2, buckle='iron', bone='spine'); neck(c, J, (3.3, 3.0))
        c.garment([(-.2, 0, 77.0, 5.0, 5.2), (-.4, 0, 74.6, 6.8, 7.6), (-.4, 0, 70.6, 8.0, 9.8)], 'scarf', lambda q, th, P: {'chest': 1 + 0 * P[..., 0]}, n=6, amp=(.15, .7), seed=3, rag=2)
        bucket(c, 'bk1', (-5, 12.6, 51), 3.9, 6.8, 2.8)
        a = np.linspace(0, 2 * np.pi, 14); [c.rope([V(1 + 2.6 * math.cos(x) + .5 * i, -10.6 - .6 * i, 46.5 + 4.6 * math.sin(x)) for x in a], .85, 'pelvis', 'rope', turns=14, n=40, seg=6, tone=.05 * i) for i in range(3)]
        W = side(J, 'wrist', -1); g = W + V(.8, 1.7, -5.0)                    # spade along the thumb axis: blade up behind the shoulder
        c.tube([g + V(-15, 0, 0), g + V(34, 0, 0)], [.95, .95], 'ra3', 'wood', n=14, seg=7, tone=.08); c.tube([g + V(-15, 0, -3), g + V(-15, 0, 3)], [.95, .95], 'ra3', 'wood', n=4, seg=6, tone=.05)
        P = np.array([[g + V(32 + 13 * u - (3.0 * abs(v) ** 2.2 if u > .9 else 0), .5 - 1.2 * (1 - v * v) + .4 * u, 4.2 * v * (1 - .12 * u)) for u in np.linspace(0, 1, 6)] for v in np.linspace(-1, 1, 9)]); c.sheet(P, 'ra3', 'iron', np.array([[-.05, 0, 0, .04, .10, .2]]) + np.zeros((9, 6))); c.sheet(P[::-1] + V(0, .5, 0), 'ra3', 'iron', -.05); c.tube([g + V(28, 0, 0), g + V(37, -.4, 0)], [1.4, .8], 'ra3', 'iron', n=5, seg=7, tone=.1)
        F, H = head(c, J, .98, dict(w=.97, jaw=.9, chin=.88, nose=.92, nosew=1.0, full=.35, brow=.85, brows=.9, lip=1.1, age=.15), {}, ears=(0, 0), browmat='leather')
        shell(c, F, lambda P: np.clip(hairline(P, .4) * .5, -.8, .45), 'leather', tone=lambda v: combed(v)); ks = lambda P: np.clip((P[..., 2] - np.interp(P[..., 0], [-9, -4, 0, 2, 4, 6, 8], [2.0, 3.0, 7.2, 12.6, 16.0, 17.6, 18.0])) * .5, -.8, 1.15) + .1 * np.sin(P[..., 0] * 1.6 + P[..., 2])
        shell(c, F, ks, 'scarf', tone=lambda v: .07 * np.sin(v[:, 0] * 1.6 + v[:, 2])); c.sculpt([(E_('head', (-9.6, 0, 7.4), (1.8, 2.2, 1.7)), 0), (C_('head', (-9.8, .8, 7), (-11.6, 2.4, 1.6), 1.2, .8), .5), (C_('head', (-9.8, -.8, 7), (-11.4, -2.6, 2.4), 1.2, .8), .5)], 'scarf', .7)
        endhead(c); s.B = dict(bp=2, cp=3, np=-5, hp=-10); c.scaled(.94)
    SHO = dict(rw=(9.5, -13.5, 57.5), rhd=(.2, .35, .95), rpm=(-.8, .5, .0))
    def frame(s, q):
        c = s.C; p = solve(c, q, s.B); arm(p, 'l', q.get('lw', V(3.5, 16.5, 46.5)), q.get('lhd', V(.2, 0, -1)), q.get('lpm', V(0, -1, 0)), q.get('lpole'))
        # right hand grips the shaft: spade direction `sd` (blade end), palm turned to the body
        d = unit(q.get('sd', V(-.62, -.12, .85))); f = q.get('rhd', V(.55, .75, .1)); f = unit(f - d * (f @ d)); pm = np.cross(d, f)
        arm(p, 'r', q.get('rw', V(9.0, -12.5, 57)), f, pm if q.get('flip', 0) < .5 else -pm, q.get('rpole', V(-.45, -.8, -.5))); hang(p, 'bk1', q.swr, q.sw); p.fk('ground'); face_(p, q.blink, q.talk); return p
    IDLE = Loop(12, lw={0: (3.5, 16.5, 46.5), 4: (3.5, 16.5, 46.5), 6: (6.5, 11.5, 52.5), 9: (6.5, 11.5, 52.5), 11: (3.8, 16, 47)}, lhd={0: (.2, 0, -1), 4: (.2, 0, -1), 6: (.3, -.9, -.3), 9: (.3, -.9, -.3), 11: (.2, 0, -1)}, by={0: 1.3, 5: -1.5, 9: -1.3}, hy={0: 0, 2: 16, 4: 16, 6: 0, 8: -14, 10: -10}, hp={0: 0, 3: -4, 6: 4, 9: 0}, hr={0: 0, 7: 5, 11: 0}, cr={0: 0, 5: 3, 9: 2, 11: 0}, rw={0: (9.0, -12.5, 57), 6: (9.2, -12.5, 58.5), 8: (9.0, -12.5, 56.6), 11: (9.0, -12.5, 57)}, sw={0: 1, 5: -3, 8: 2}, blink={0: 0, 6: 0, 7: 1, 8: 0})
    def idle(s, i, n, g): q = s.IDLE.at(i); w = 2 * math.pi * i / n; q['bz'] = .35 * math.sin(w); q['cp'] = 1.2 * math.sin(w); return s.frame(q)
    def walkarms(s, q, w, i): sn = math.cos(w - .3); q['lw'] = V(4.0 - 10 * sn, 15.8, 48 + 2.0 * abs(sn)); q['lhd'] = V(.35 - .3 * sn, 0, -1); q['rw'] = V(9.0 + .8 * sn, -12.5, 57 + .6 * math.cos(2 * w)); q['sd'] = V(-.62, -.12, .85 + .05 * math.cos(2 * w)); q['sw'] = 8 * math.sin(w); q['swr'] = 5 * math.cos(w); return s.frame(Fr(q))
    FEAR = Loop(6, False, bz={0: -2, 1: -7, 2: -13, 3: -16.5, 5: -17}, bp={0: -5, 1: 5, 2: 12, 3: 16, 5: 17}, sp={0: -2, 2: 8, 3: 10}, cp={0: -4, 2: 10, 3: 14}, bx={0: -3, 2: -4, 3: -5}, np={0: -4, 2: 6, 3: 9}, hp={0: -6, 2: 2, 3: 6, 5: 1}, hy={0: -10, 2: 8, 4: -4, 5: 3}, rw={0: (11, -11, 62), 2: (12.5, -7, 64), 3: (12.5, -5.5, 64)}, sd={0: (-.5, -.2, .85), 1: (-.2, .1, 1), 2: (-.35, .5, .8), 3: (-.5, .62, .65)}, lw={0: (9, 14, 64), 1: (12, 11, 70), 2: (13.5, 7.5, 74), 3: (13.0, 6.0, 74)}, lhd={0: (.5, 0, 1), 1: (.4, -.3, .9), 2: (.3, -.8, .4), 3: (.2, -.9, .3)}, lpm={0: (1, 0, 0), 2: (-.8, 0, -.4)}, lpole={0: (.1, .9, -.4)}, sw={0: -12, 1: 12, 2: -8, 3: 4, 5: 0}, lfx={0: -3, 2: 3, 3: 4}, rfx={0: 3, 2: -4, 3: -5}, rfm={0: 0, 2: 22, 3: 34}, talk={0: 1, 5: .8})
    def fear(s, i, n, g): return s.frame(s.FEAR.at(i))
ORDER = 'forge_master scrap_merchant repair_robot wasteland_survivor guild_clerk route_scout well_worker_a well_worker_b'.split()
def make(name, hi=False, X=None): return globals()[name](name, hi, X)
