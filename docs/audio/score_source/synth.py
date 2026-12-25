"""Own synthesis: periodic drones, water, wind, metal, strings (Karplus-Strong), glass, whispers."""
import numpy as np, scipy.fft as F
from numba import njit
from dsp import *
def pnoise(L, r, lo, hi, slope=0.):
    """perfectly periodic noise band (random-phase spectrum); slope dB/oct"""
    f = F.rfftfreq(L, 1/SR); A = np.zeros(len(f)); m = (f >= lo) & (f <= hi); A[m] = (f[m]/max(lo, 20))**(slope/6.02)
    e = np.minimum(1, (f-lo)/(lo*.3+1)); e = np.clip(e, 0, 1)*np.clip((hi-f)/(hi*.25), 0, 1); A *= np.where(m, e, 0)
    X = A*np.exp(2j*np.pi*r.random(len(f))); x = F.irfft(X, L); return x/np.sqrt((x**2).mean())
def pslow(L, r, fmax=.15, fmin=0.):
    """periodic slow random curve in 0..1 built from few harmonics of the loop"""
    T = L/SR; K = max(2, int(fmax*T)); k0 = max(1, int(fmin*T)); n = 4096*4; t = np.arange(n)/n; x = np.zeros(n)
    for k in range(k0, K+1): x += r.normal()*np.cos(2*np.pi*(k*t+r.random()))/k**.35
    x -= x.min(); x /= x.max(); return np.interp(np.arange(L), np.arange(n+1)*L/n, np.append(x, x[0]))
@njit(cache=True, fastmath=True)
def _osc(out, k, ph, sw, amp):
    """adds amp*sw(t)*sin(2pi(k n/L+ph)); k integer -> exactly periodic"""
    L = out.shape[0]; dc, ds = np.cos(2*np.pi*k/L), np.sin(2*np.pi*k/L); M = sw.shape[0]-1
    c = 1.; s = 0.
    for n in range(L):
        if n % 4096 == 0:
            a = 2*np.pi*(((k*n) % L)/L+ph); c = np.cos(a); s = np.sin(a)
        u = n*M/L; i = int(u); out[n] += amp*(sw[i]+(sw[i+1]-sw[i])*(u-i))*s
        c, s = c*dc-s*ds, s*dc+c*ds
def drone(L, hz, r, partials=14, tilt=1.25, beat=.35, move=.05, inh=0., odd=1.0):
    """periodic additive drone: each partial is 4 slightly detuned loop-harmonic sines with slow independent swells"""
    T = L/SR; out = np.zeros((2, L))
    for h in range(1, partials+1):
        f = hz*h*np.sqrt(1+inh*h*h)
        if f > 9000: break
        a = h**-tilt*(odd if h % 2 == 0 else 1); sw = .25+.75*pslow(4096*4, r, move*T*SR/(4096*4))**1.5; sw = np.append(sw, sw[0])
        for ch in range(2):
            for q in range(4): _osc(out[ch], int(round((f+(q-1.5)*beat*r.uniform(.5, 1.2)*(1+.1*h))*T)), r.random(), sw, a*(1, .55, .8, .4)[q])
    return out/np.sqrt((out**2).mean())*.1
def drop(r, f=None, g=1., dep=.25, tau=None, wet=.5):
    """bubble-chirp water drop, mono: impact tick + rising cavity tone"""
    f = f or r.uniform(500, 1600); tau = tau or r.uniform(.03, .09); n = int(SR*(tau*8+.06)); t = np.arange(n)/SR
    x = np.sin(2*np.pi*np.cumsum(f*(1+dep*(1-np.exp(-t/(tau*1.2)))-dep))/SR)*np.exp(-t/tau)*np.minimum(1, t/.0015)
    d = int(r.uniform(.012, .03)*SR); y = np.zeros(n+d); y[d:] += x
    k = int(.006*SR); y[:k] += r.standard_normal(k)*np.exp(-np.arange(k)/(.0012*SR))*.12*wet; return y*g
def tdrop(hz, dur=1.6, g=1.):
    """tuned drop: rings on exact pitch with small rise, for melodic fragments"""
    n = int(dur*SR); t = np.arange(n)/SR; f = hz*(1-.10*np.exp(-t/.018)); ph = 2*np.pi*np.cumsum(f)/SR
    x = np.sin(ph)*np.exp(-t/.28)+.22*np.sin(2.0*ph+1)*np.exp(-t/.10)+.10*np.sin(3.01*ph)*np.exp(-t/.05); x *= np.minimum(1, t/.002); return x*g*.4
def st(x, p=0.):
    a = (p+1)*np.pi/4; return np.stack([x*np.cos(a), x*np.sin(a)])*np.sqrt(2)
@njit(cache=True, fastmath=True)
def _ks(ex, N, frac, g, d, n):
    y = np.zeros(n); buf = np.zeros(N+2); i = 0; l1 = 0.; ap = 0.; px = 0.; C = (1-frac)/(1+frac)
    for k in range(n):
        o = buf[i]; s = g*((1-d)*o+d*l1); l1 = o; z = C*s+px-C*ap; px = s; ap = z
        v = z+(ex[k] if k < ex.shape[0] else 0.); buf[i] = v; y[k] = o; i += 1
        if i >= N: i = 0
    return y
def pluck(midi, dur, vel, r, damp=.35, t60=4., pos=.17, body=True, course=4.):
    """double-course gut lute: two Karplus-Strong strings, comb-shaped pluck point, wooden body resonances"""
    n = int(dur*SR); out = np.zeros(n); f0 = 440*2**((midi-69)/12)
    for c in (0, 1):
        f = f0*2**((c-.5)*course/1200)*(1+r.normal(0, .0003)); P = SR/f-damp; N = int(P-.2); fr = P-N; g = 10**(-3/(f*t60*(1 if midi < 60 else .75)))
        m = int(P); e = r.standard_normal(m); e = lp(e, 1200+vel*45, 2); e -= e.mean(); q = max(1, int(m*pos)); e2 = np.concatenate([e, np.zeros(q)]); e2[q:] -= e
        d = int(c*r.uniform(.002, .006)*SR); y = _ks(e2, N, fr, g, damp, n); out[d:] += y[:n-d]
    out = hp(out, 60)
    if body: out = out*.7+.55*bp(out, 95, 135, 1)+.6*bp(out, 190, 260, 1)+.35*bp(out, 380, 520, 1)
    k = int(.012*SR); out[:k] += bp(r.standard_normal(k), 900, 3500, 1)*np.linspace(1, 0, k)**2*.02*vel/80
    out *= np.minimum(1, (np.arange(n)[::-1])/(.05*SR)); return out/(np.abs(out).max()+1e-9)*(vel/100)**1.4*.5
def metal(r, f0, dur, n=24, inh=1.0, bright=1., g=1.):
    """struck/bowed plate: dense inharmonic modes"""
    N = int(dur*SR); t = np.arange(N)/SR; x = np.zeros(N)
    for i in range(n):
        f = f0*(1+i*.74*inh+r.uniform(-.2, .3)+.02*i*i)
        if f > 14000: break
        x += np.sin(2*np.pi*f*t+r.random()*6.28)*np.exp(-t/(dur/5/(1+.12*i/bright)))*r.uniform(.3, 1)/(1+.25*i/bright)
    return x/np.abs(x).max()*g
def whisper(r, dur, n=1):
    """breathy unvoiced syllables, no words"""
    N = int(dur*SR); x = np.zeros((2, N)); V = [(700, 1200, 2600), (400, 900, 2500), (320, 1900, 2700), (500, 1700, 2500), (300, 700, 2400)]
    for _ in range(n):
        p = r.uniform(0, .4); pan = r.uniform(-.9, .9)
        while p < dur-.5:
            l = r.uniform(.08, .28); m = int(l*SR); z = r.standard_normal(m); a, b = V[r.integers(5)], V[r.integers(5)]; y = np.zeros(m)
            for k in range(3): y += svf_bp(z, np.linspace(a[k], b[k], m)*1.1, 6.)*(1, .7, .45)[k]
            if r.random() < .35: y += bp(z, 4500, 9500)*np.exp(-np.arange(m)/(.04*SR))*.5
            y *= np.sin(np.linspace(0, np.pi, m))**.8; i = int(p*SR); q = min(m, N-i); x[:, i:i+q] += st(y, pan)[:, :q]*r.uniform(.4, 1); p += l*r.uniform(.8, 1.3)+(r.uniform(.2, .7) if r.random() < .2 else 0)
    return x*.25
