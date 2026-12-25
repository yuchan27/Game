"""Pass buffers -> pixel art: ramp shading, weighted-majority downsample, plate separation, hard outline."""
import numpy as np, numba as nb
from r17_model import *
hx = lambda s: [tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) for c in s.split()]
RAMP = {
    STEEL: hx('1a202b 2c3644 435164 5e7088 7e93aa a9bccb e6eff3'),
    BLADE: hx('435164 7a8194 a4a9b8 cfd3dd f6f8fa'),
    GOLD: hx('3a1f0a 7a4612 b9761b e8a92f ffe07a'),
    LEATHER: hx('24130c 4a2715 7a4322 a9652f'),
    MAIL: hx('0b0d13 151922 222936 2c3644'),
    CAPE: hx('2a060d 520a15 7f1019 a9191f cd2a27 ec5140'),
    SLIT: hx('0b0d13'),
    VIAL: hx('0c5a5a 17a39a 5ff0d8 d9fff4'), GLOW: hx('123238 1c5a60 2f8a88 5cc4b8 b4f4e4'),      # v3.1: repair fluid, teal-lit plate
}
from arms_mats import *                                   # v4: weapon / icon materials 15..30; indices of the older colours do not move
RAMP[STEELD] = [RAMP[MAIL][1]] + RAMP[STEEL][:6]; RAMP[WOOD] = RAMP[LEATHER]; RAMP[CAPEIN] = RAMP[CAPE][:4]
RAMP[GUN] = RAMP[MAIL][:3] + RAMP[STEEL][1:5]; RAMP[BUCKLE] = RAMP[GOLD]
OUT = {STEEL: '10131b', BLADE: '1a202b', GOLD: '1d0f07', LEATHER: '150b08', CAPE: '1c040a', VIAL: '06272b'}
PAL = [(0, 0, 0)]; R0 = np.zeros(32, 'i4'); RN = np.ones(32, 'i4'); RO = np.zeros(32, 'i4')
def _idx(c):
    if c not in PAL[1:]: PAL.append(c)
    return PAL.index(c, 1)
RTAB = np.zeros((32, 8), 'u1')
for m, r in RAMP.items():
    RN[m] = len(r)
    for i, c in enumerate(r): RTAB[m, i] = _idx(c)
_same = {STEELD: STEEL, MAIL: STEEL, SLIT: STEEL, GUN: STEEL, WOOD: LEATHER, CAPEIN: CAPE, BUCKLE: GOLD, GLOW: STEEL}
for m in RAMP: RO[m] = _idx(hx(OUT[_same.get(m, m)])[0])
for m, r in RAMPX.items():                                 # v4 colours are appended after every v3.1 colour
    r = hx(r); RAMP[m] = r; RN[m] = len(r)
    for i, c in enumerate(r): RTAB[m, i] = _idx(c)
    RO[m] = _idx(hx(OUTX[m])[0])
PALA = np.array([p + (255,) for p in PAL], 'u1'); PALA[0] = 0
#            steel dark  gold leath mail cape  in  blade slit wood gun buckle
WGT = np.ones(32, 'f4'); WGT[GOLD] = 1.55; WGT[SLIT] = 1.5; WGT[BLADE] = 1.5; WGT[BUCKLE] = 1.4; WGT[MAIL] = .9; WGT[WOOD] = 1.1; WGT[GUN] = 1.25; WGT[VIAL] = 2.2
A_ = np.zeros((32, 6), 'f4')     # ambient, diffuse, spec gain, spec power, sky-reflection gain, vertical streak gain
for m, v in {STEEL: (.17, .48, .36, 26, .08), STEELD: (.12, .44, .30, 20, .07), GOLD: (.24, .62, .40, 14, .10), LEATHER: (.14, .74, .15, 10, 0), WOOD: (.16, .74, .25, 12, 0),
             MAIL: (.05, .72, .12, 8, 0), CAPE: (.10, .70, .06, 8, 0), CAPEIN: (.02, .62, 0, 8, 0), BLADE: (.34, .60, .5, 10, .10), SLIT: (0, 0, 0, 1, 0), GUN: (.10, .55, .5, 14, .12), BUCKLE: (.3, .6, .5, 10, 0), VIAL: (.55, .40, .3, 10, 0), GLOW: (.26, .60, .3, 18, .05)}.items(): A_[m, :5] = v
for m, v in LITX.items(): A_[m, :6] = v
for m, v in WGTX.items(): WGT[m] = v
for m_, g_ in ((STEEL, .27), (STEELD, .20), (GOLD, .16), (GUN, .2), (WOOD, .08), (LEATHER, .08)): A_[m_, 5] = g_
LGT = np.array([-.52, .34, .78]); LGT /= np.linalg.norm(LGT); HV_ = LGT + [0, 0, 1]; HV_ /= np.linalg.norm(HV_)

@nb.njit(cache=True)
def downsample(mat, part, bias, n, z, hold, ss, A_, WGT, L, Hv, cover):
    H, W = mat.shape[0] // ss, mat.shape[1] // ss
    om = np.zeros((H, W), nb.uint8); op = np.zeros((H, W), nb.uint8); ot = np.zeros((H, W), nb.float32); oz = np.full((H, W), 1e5, nb.float32)
    vote = np.zeros(32, nb.float32); pv = np.zeros(256, nb.float32)
    for y in range(H):
        for x in range(W):
            vote[:] = 0; hit = 0
            for j in range(ss):
                for i in range(ss):
                    q = mat[y * ss + j, x * ss + i]
                    if q and not hold[y * ss + j, x * ss + i]: vote[q] += WGT[q]; hit += 1
            if hit < cover * ss * ss: continue
            m = np.argmax(vote); pv[:] = 0
            for j in range(ss):
                for i in range(ss):
                    if mat[y * ss + j, x * ss + i] == m and not hold[y * ss + j, x * ss + i]: pv[part[y * ss + j, x * ss + i]] += 1
            p = np.argmax(pv); t = 0.0; zz = 0.0; c = 0
            a = A_[m]
            for j in range(ss):
                for i in range(ss):
                    Y, X = y * ss + j, x * ss + i
                    if mat[Y, X] == m and part[Y, X] == p and not hold[Y, X]:
                        nx, ny, nz = n[Y, X]
                        d = max(0., nx * L[0] + ny * L[1] + nz * L[2]); s = max(0., nx * Hv[0] + ny * Hv[1] + nz * Hv[2]) ** a[3]
                        t += a[0] + a[1] * d + a[2] * s + a[4] * (ny * .8 - nx * .3) + a[5] * np.exp(-((nx + .34) / .24) ** 2) * (1 - .8 * max(0., ny)) + bias[Y, X]; zz += z[Y, X]; c += 1
            om[y, x] = m; op[y, x] = p; ot[y, x] = t / c; oz[y, x] = zz / c
    return om, op, ot, oz

@nb.njit(cache=True)
def finish(om, op, ot, oz, RTAB, RN, RO, k, is_hold):
    """k = px per unit. returns palette-index image padded by 1px"""
    H, W = om.shape; out = np.zeros((H + 2, W + 2), nb.uint8)
    for y in range(H):
        for x in range(W):
            m = om[y, x]
            if not m or is_hold[m]: continue
            t = ot[y, x]; z = oz[y, x]; dark = 0
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):          # plate separation: line falls on the farther plate
                Y, X = y + dy, x + dx
                if 0 <= Y < H and 0 <= X < W and om[Y, X] and op[Y, X] != op[y, x]:
                    g = (z - oz[Y, X]) / 1.0
                    thin = m == 3 or m == 8 or m == 9 or m == 12
                    if g > 5.0 and not thin: dark = max(dark, 3)
                    elif g > 5.0: dark = max(dark, 1)
                    elif g > 1.3 and not thin: dark = max(dark, 2)
            sh = 0                                                     # short cast shadow from up-left occluders
            for s in range(1, int(5 * k) + 1):
                Y, X = y - s, x - s
                if Y < 0 or X < 0: break
                if om[Y, X] and op[Y, X] != op[y, x]:
                    g = z - oz[Y, X] - s * .9 / k
                    if 1.2 < g < 22: sh = 1; break
            if sh: t -= .16
            i = int(np.floor(t * RN[m])); i = max(0, min(RN[m] - 1, i))
            if dark == 3: v = RO[m]
            else: v = RTAB[m, max(0, i - dark)]
            out[y + 1, x + 1] = v
    o2 = out.copy()
    for y in range(H + 2):
        for x in range(W + 2):
            if out[y, x]: continue
            if y >= 1 and x >= 1 and y <= H and x <= W and om[y - 1, x - 1]: continue   # hold-out pixels stay empty
            best = 1e9; v = 0
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                Y, X = y + dy, x + dx
                if 0 <= Y < H + 2 and 0 <= X < W + 2 and out[Y, X] and oz[Y - 1, X - 1] < best: best = oz[Y - 1, X - 1]; v = RO[om[Y - 1, X - 1]]
            if v: o2[y, x] = v
    return o2

def shrunk_holdout(bare, held, hold, px):
    """cape-only buffers minus an eroded torso silhouette (torso mask taken from the paired render)"""
    from scipy.ndimage import binary_erosion
    m = np.zeros(bare['mat'].shape, bool); dy, dx = (held['y0'] - bare['y0']) * SSF[0], (held['x0'] - bare['x0']) * SSF[0]
    h = (held['part'] > 0) & (held['part'] <= hold); h = binary_erosion(h, iterations=px); ys, xs = np.nonzero(h); ys = ys + dy; xs = xs + dx
    k = (ys >= 0) & (xs >= 0) & (ys < m.shape[0]) & (xs < m.shape[1]); m[ys[k], xs[k]] = True
    r = dict(bare); r['mat'] = np.where(m, 0, bare['mat']); return r
SSF = [4]

def cell(r, k=1.0, ss=4, hold_part=0, cover=.5, glow=None):
    """returns (index image, x0, y0) trimmed. parts <= hold_part (if >0) act as hold-out."""
    SSF[0] = ss
    mat, part = r['mat'].copy(), r['part']; hold = np.zeros(mat.shape, bool); ish = np.zeros(32, bool)
    if hold_part:
        h = (part > 0) & (part <= hold_part)
        mat[h] = 31; ish[31] = True
    r['bias'][r['back'] & (mat == CAPE)] -= .05; mat[r['back'] & (mat == CAPE)] = CAPEIN
    if glow:                                                        # (sx, sy, camera depth, radius): plate near the vial takes the teal ramp
        gx, gy, gz, gr = glow; yy, xx = np.mgrid[0:mat.shape[0], 0:mat.shape[1]]
        q = np.hypot(np.hypot((xx + .5) / ss + r['x0'] - gx, (yy + .5) / ss + r['y0'] - gy) / k, r['z'] - gz) / gr
        q = np.where(np.isin(mat, (STEEL, STEELD, MAIL)), q, 9); r['bias'] = r['bias'] + np.where(q < 1, .30 * (1 - q), 0).astype('f4'); mat[q < .92] = GLOW
    a = downsample(mat, part, r['bias'], r['n'].astype('f4'), r['z'], hold, ss, A_, WGT, LGT.astype('f4'), HV_.astype('f4'), cover)
    im = finish(*a, RTAB, RN, RO, k, ish)
    ys, xs = np.nonzero(im)
    if len(ys) == 0: return np.zeros((1, 1), 'u1'), 0, 0
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return im[y0:y1, x0:x1], int(r['x0'] - 1 + x0), int(r['y0'] - 1 + y0)

def paste(dst, c, cx, cy):
    im, x, y = c; h, w = im.shape; X, Y = cx + x, cy + y
    x0, y0, x1, y1 = max(0, -X), max(0, -Y), min(w, dst.shape[1] - X), min(h, dst.shape[0] - Y)
    if x1 <= x0 or y1 <= y0: return
    s = im[y0:y1, x0:x1]; d = dst[Y + y0:Y + y1, X + x0:X + x1]; d[s > 0] = PALA[s[s > 0]][:, :dst.shape[2]]
