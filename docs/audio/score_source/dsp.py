"""Core DSP: circular (loop-exact) mixing, filters, cathedral IR, mastering."""
import numpy as np, scipy.signal as sg
from numba import njit
SR = 44100
_FL = {}

def db(x): return 10 ** (x / 20)
def rng(seed): return np.random.default_rng(abs(hash_s(seed)))
def hash_s(s):
    h = 2166136261
    for c in str(s).encode(): h = ((h ^ c) * 16777619) & 0xffffffff
    return h

# ---------- filters (all accept (n,) or (2,n)) ----------
_SOS = {}
def lp(x, f, o=2): return sg.sosfilt(sg.butter(o, min(f, SR*.49), 'low', fs=SR, output='sos'), x, axis=-1)
def hp(x, f, o=2): return sg.sosfilt(sg.butter(o, f, 'high', fs=SR, output='sos'), x, axis=-1)
def bp(x, a, b, o=2): return sg.sosfilt(sg.butter(o, [a, min(b, SR*.49)], 'band', fs=SR, output='sos'), x, axis=-1)

@njit(cache=True, fastmath=True)
def _bq(x, b, a):
    n = x.shape[0]; y = np.empty(n); z1 = 0.; z2 = 0.; b0, b1, b2 = b; a1 = a[1]; a2 = a[2]
    for i in range(n):
        v = x[i]; u = b0*v+z1; z1 = b1*v-a1*u+z2+1e-25; z2 = b2*v-a2*u; y[i] = u
    return y
def _biquad(kind, f, g, q):
    A = 10 ** (g / 40); w = 2*np.pi*f/SR; c, s = np.cos(w), np.sin(w); al = s/(2*q)
    if kind == 'peak': b = [1+al*A, -2*c, 1-al*A]; a = [1+al/A, -2*c, 1-al/A]
    elif kind == 'low':
        r = 2*np.sqrt(A)*al
        b = [A*((A+1)-(A-1)*c+r), 2*A*((A-1)-(A+1)*c), A*((A+1)-(A-1)*c-r)]
        a = [(A+1)+(A-1)*c+r, -2*((A-1)+(A+1)*c), (A+1)+(A-1)*c-r]
    else:
        r = 2*np.sqrt(A)*al
        b = [A*((A+1)+(A-1)*c+r), -2*A*((A-1)+(A+1)*c), A*((A+1)+(A-1)*c-r)]
        a = [(A+1)-(A-1)*c+r, 2*((A-1)-(A+1)*c), (A+1)-(A-1)*c-r]
    return np.array(b)/a[0], np.array(a)/a[0]
def eq(x, *bands):
    """bands: (kind, f, gain_db, q)"""
    for k, f, g, q in bands:
        if k == 'hp': x = hp(x, f, 2); continue
        if k == 'lp': x = lp(x, f, 2); continue
        b, a = _biquad(k, f, g, q); x = np.stack([_bq(np.ascontiguousarray(c, dtype=np.float64), b, a) for c in np.atleast_2d(x)]).reshape(np.shape(x))
    return x

@njit(cache=True, fastmath=True)
def svf_lp(x, fc, q):
    """time-varying state-variable low-pass; fc array in Hz"""
    n = x.shape[0]; y = np.empty(n); i1 = 0.0; i2 = 0.0; k = 1/q
    for i in range(n):
        g = np.tan(np.pi*min(fc[i], 19000.)/44100.); a1 = 1/(1+g*(g+k)); a2 = g*a1; a3 = g*a2
        v3 = x[i]-i2; v1 = a1*i1+a2*v3; v2 = i2+a2*i1+a3*v3
        i1 = 2*v1-i1; i2 = 2*v2-i2; y[i] = v2
    return y
@njit(cache=True, fastmath=True)
def svf_bp(x, fc, q):
    n = x.shape[0]; y = np.empty(n); i1 = 0.0; i2 = 0.0; k = 1/q
    for i in range(n):
        g = np.tan(np.pi*min(fc[i], 19000.)/44100.); a1 = 1/(1+g*(g+k)); a2 = g*a1; a3 = g*a2
        v3 = x[i]-i2; v1 = a1*i1+a2*v3; v2 = i2+a2*i1+a3*v3
        i1 = 2*v1-i1; i2 = 2*v2-i2; y[i] = v1*k
    return y

# ---------- circular processing: wraps tail to head so loops are periodic by construction ----------
def circ(fn, x, pre=4.0):
    """Apply a causal filter fn to a periodic signal: pre-roll from its own tail."""
    p = min(int(pre*SR), x.shape[-1])
    L = x.shape[-1]; q = min(2048, L); return fn(np.concatenate([x[..., -p:], x, x[..., :q]], -1))[..., p:p+L]

def add(buf, sig, at, loop=True):
    """mix sig (2,n) into buf (2,L) at sample `at`; wraps if loop"""
    L = buf.shape[1]; n = sig.shape[1]
    if loop:
        at %= L; i = 0
        while i < n:
            m = min(n-i, L-at); buf[:, at:at+m] += sig[:, i:i+m]; i += m; at = 0
    else:
        if at < 0: sig = sig[:, -at:]; at = 0; n = sig.shape[1]
        m = min(n, L-at)
        if m > 0: buf[:, at:at+m] += sig[:, :m]

def fftconv(x, ir, loop):
    """x (2,L), ir (2,M). circular if loop."""
    L = x.shape[1]
    if loop:
        M = ir.shape[1]
        if M > L:
            k = -(-M//L); ir = np.pad(ir, ((0,0),(0,k*L-M))).reshape(2, k, L).sum(1)
        import scipy.fft as F
        n = L
        X = F.rfft(x, n, axis=1, workers=2); H = F.rfft(ir, n, axis=1, workers=2)
        return F.irfft(X*H, n, axis=1, workers=2)
    return sg.fftconvolve(x, ir, axes=1)[:, :L]

# ---------- spaces ----------
_IR = {}
def space(name='cathedral'):
    """Synthesised stereo impulse responses (own work). Band-wise RT60s, image-source-like
    sparse early reflections growing into a dense diffuse tail."""
    if name in _IR: return _IR[name]
    P = dict(  # rt60 low, mid, high, predelay ms, size (early spread ms), early gain, density onset
        cathedral=(7.0, 5.2, 1.9, 38, 130, .55), nave=(4.6, 3.6, 1.7, 24, 90, .6),
        chamber=(1.5, 1.2, .7, 8, 32, .8), cavern=(6.5, 4.2, 1.1, 55, 190, .6),
        glass=(3.0, 6.0, 4.5, 30, 110, .5), well=(3.8, 2.3, .8, 12, 40, 1.1), room=(.55, .42, .28, 3, 14, 1.0),
        hall=(2.6, 2.2, 1.2, 18, 60, .7))[name]
    lo, mid, hi, pre, size, eg = P; r = rng('ir'+name)
    n = int(SR*max(lo, mid, hi)*1.15); t = np.arange(n)/SR; out = np.zeros((2, n))
    edges = [40, 125, 250, 500, 1000, 2000, 4000, 8000, 15000]
    rts = np.interp(np.log2([70, 180, 350, 700, 1400, 2800, 5600, 11000]), np.log2([100, 900, 7000]), [lo, mid, hi])
    for ch in range(2):
        w = r.standard_normal(n)
        for i, rt in enumerate(rts):
            b = bp(w, edges[i], edges[i+1], 2)
            att = 1-np.exp(-t/(size/1000*.55))          # diffuse build-up
            out[ch] += b*np.exp(-6.91*t/rt)*att
    out /= np.sqrt((out**2).sum(1, keepdims=True))
    e = np.zeros((2, n))
    k = 26; times = np.sort(r.uniform(0, 1, k)**.8)*size/1000
    for j, tm in enumerate(times):
        g = np.exp(-tm/(size/1000)*1.6)*r.choice([-1, 1])*r.uniform(.5, 1)
        p = r.uniform(.15, .85)
        for ch, pg in enumerate((np.cos(p*np.pi/2), np.sin(p*np.pi/2))):
            d = int((tm+(ch-.5)*(p-.5)*-.0012)*SR); d = max(d, 0)
            if d < n: e[ch, d] += g*pg
    e = lp(e, 5200, 1); e = hp(e, 120, 1); e /= np.sqrt((e**2).sum(1, keepdims=True))
    ir = out+eg*.6*e
    ir = np.pad(ir, ((0, 0), (int(pre/1000*SR), 0)))
    ir = hp(ir, 45, 2)
    f = int(.05*SR); ir[:, -f:] *= np.linspace(1, 0, f)
    ir /= np.sqrt((ir**2).sum(1).mean())
    _IR[name] = ir
    return ir

# ---------- dynamics ----------
def sat(x, drive=1.0, os=2):
    """gentle tube-like saturation, oversampled, unity small-signal gain"""
    if drive <= 0: return x
    y = sg.resample_poly(x, os, 1, axis=-1); d = drive
    y = np.tanh(d*y+.08*d)-np.tanh(.08*d); y /= d*(1-np.tanh(.08*d)**2)
    return sg.resample_poly(y, 1, os, axis=-1)[..., :x.shape[-1]]

@njit(cache=True)
def _env(x, a, r):
    y = np.empty_like(x); s = x[0]
    for i in range(x.shape[0]):
        c = a if x[i] > s else r; s = c*s+(1-c)*x[i]; y[i] = s
    return y
def comp(x, thr=-20, ratio=2., att=.02, rel=.25, knee=6):
    det = np.sqrt((x**2).mean(0)+1e-12)
    e = _env(det, np.exp(-1/(att*SR)), np.exp(-1/(rel*SR)))
    l = 20*np.log10(e+1e-9); o = l-thr
    gr = np.where(o <= -knee/2, 0, np.where(o >= knee/2, o, (o+knee/2)**2/(2*knee)))*(1/ratio-1)
    return x*db(gr)

def limiter(x, ceil_db=-1.5, look=.004, rel=.12):
    """look-ahead limiter on 4x-oversampled peak detection"""
    c = db(ceil_db); up = np.abs(sg.resample_poly(x, 4, 1, axis=1)).max(0)
    n = x.shape[1]; pk = up[:4*n].reshape(n, 4).max(1)
    need = np.minimum(1, c/np.maximum(pk, 1e-9)); L = int(look*SR)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    m = minimum_filter1d(need, 2*L+1)
    g = -_env(-m, np.exp(-1/(.0008*SR)), np.exp(-1/(rel*SR)))   # fast down, slow up
    g = np.minimum(g, m); g = uniform_filter1d(g, L)
    return x*g

def true_peak(x): return 20*np.log10(np.abs(sg.resample_poly(x, 4, 1, axis=1)).max()+1e-12)
@njit(cache=True, fastmath=True)
def _kpow(x, b1, a1, b2, a2):
    n = x.shape[0]; y = np.empty(n+1); y[0] = 0; p1 = p2 = q1 = q2 = 0.; c = 0.
    for i in range(n):
        v = float(x[i]); u = b1[0]*v+p1; p1 = b1[1]*v-a1[1]*u+p2; p2 = b1[2]*v-a1[2]*u
        w = b2[0]*u+q1; q1 = b2[1]*u-a2[1]*w+q2; q2 = b2[2]*u-a2[2]*w; c += w*w; y[i+1] = c
    return y
def _kweight(x):
    b1, a1 = _biquad('high', 1681.97, 4.0, .7072); K = np.tan(np.pi*38.13547/SR); q = .5003270; n = 1+K/q+K*K; b2 = np.array([1., -2., 1.]); a2 = np.array([1., 2*(K*K-1)/n, (1-K/q+K*K)/n]); return sum(_kpow(np.ascontiguousarray(c, dtype=np.float64), b1, a1, b2, a2) for c in x)
def lufs(x):
    """ITU-R BS.1770-4 gated loudness (checked against pyloudnorm in qa.py)"""
    if x.ndim == 1: x = np.stack([x, x])/np.sqrt(2)
    c = _kweight(x); w = int(.4*SR); h = int(.1*SR); n = len(c)-1
    if n < w: return -0.691+10*np.log10(c[-1]/w+1e-12)
    i = np.arange(0, n-w+1, h); p = (c[i+w]-c[i])/w; l = -0.691+10*np.log10(p+1e-12); g = l > -70
    if not g.any(): return -99.
    t = -0.691+10*np.log10(p[g].mean())-10; return float(-0.691+10*np.log10(p[g & (l > t)].mean()))
def st_loud(x, win=3.0, hop=1.0):
    c = _kweight(np.atleast_2d(x)); w = min(int(win*SR), len(c)-1); i = np.arange(0, max(1, len(c)-1-w), int(hop*SR))
    return -0.691+10*np.log10((c[i+w]-c[i])/w+1e-12)

def master(x, target=-18., loop=True, drive=.55, ceil=-1.6, eqs=(), glue=True, width=1.0):
    """bus: HP -> EQ -> gentle glue -> saturation -> loudness -> true-peak limiter; periodic if loop"""
    def chain(y):
        y = hp(y, 26, 2)
        if eqs: y = eq(y, *eqs)
        y = y*g0
        if glue: y = comp(y, -17, 1.6, .035, .35, 10)
        if drive: y = sat(y, drive)
        return y
    if width != 1:
        m = (x[0]+x[1])/2; s = (x[0]-x[1])/2*width; x = np.stack([m+s, m-s])
    # mono-ise lows
    s = (x[0]-x[1])/2; f = (lambda z: hp(z, 95, 1)); s = circ(f, s) if loop else f(s); m = (x[0]+x[1])/2
    x = np.stack([m+s, m-s])
    g0 = db(target-lufs(x)); y = circ(chain, x) if loop else chain(x)
    for _ in range(3):
        g = db(target-lufs(y)); y2 = y*g
        lim = (lambda z: limiter(z, ceil))
        y2 = circ(lim, y2) if loop else lim(y2)
        if loop:  # limiter look-ahead sees the head after the tail
            p = int(.5*SR); z = lim(np.concatenate([(y*g)[:, -p*4:], y*g, (y*g)[:, :p]], 1)); y2 = z[:, p*4:p*4+y.shape[1]]
        if abs(lufs(y2)-target) < .1: break
        y = y2
    return y2
