"""Wordless choir: additive glottal source through moving formants, many independent singers. Own synthesis."""
import numpy as np
from numba import njit
from dsp import SR, rng, svf_bp, lp, hp
# (freq, dB, bandwidth) of five vocal-tract resonances
F = {
 'B': dict(a=[(600,0,70),(1040,-7,80),(2250,-12,100),(2450,-14,120),(2750,-22,130)],
           o=[(400,0,50),(750,-11,80),(2400,-23,100),(2600,-22,120),(2900,-38,130)],
           u=[(330,0,50),(600,-18,80),(2400,-32,100),(2675,-30,120),(2950,-36,130)],
           m=[(250,0,60),(900,-26,120),(2200,-38,140),(2500,-42,150),(2900,-50,160)],
           e=[(400,0,50),(1620,-12,80),(2400,-11,100),(2800,-15,120),(3100,-20,130)]),
 'T': dict(a=[(650,0,80),(1080,-6,90),(2650,-11,120),(2900,-14,130),(3250,-22,140)],
           o=[(400,0,60),(800,-10,80),(2600,-16,100),(2800,-18,120),(3000,-28,130)],
           u=[(350,0,60),(620,-18,70),(2700,-25,100),(2900,-24,120),(3300,-34,130)],
           m=[(270,0,60),(1000,-26,120),(2300,-38,140),(2700,-42,150),(3100,-50,160)],
           e=[(420,0,70),(1700,-14,80),(2600,-12,100),(3200,-16,120),(3580,-22,130)]),
 'A': dict(a=[(800,0,90),(1150,-5,100),(2800,-20,130),(3500,-34,140),(4950,-56,150)],
           o=[(450,0,80),(800,-9,90),(2830,-19,110),(3500,-30,130),(4950,-55,140)],
           u=[(340,0,70),(700,-16,80),(2700,-32,110),(3500,-40,130),(4950,-60,140)],
           m=[(300,0,70),(1100,-28,130),(2500,-42,150),(3300,-48,160),(4800,-60,160)],
           e=[(420,0,70),(1700,-20,90),(2700,-26,110),(3500,-34,130),(4950,-58,140)]),
 'S': dict(a=[(860,0,100),(1200,-6,110),(2900,-26,130),(3900,-30,140),(4950,-50,150)],
           o=[(480,0,90),(850,-11,100),(2830,-22,120),(3800,-28,130),(4950,-50,140)],
           u=[(360,0,80),(750,-16,90),(2700,-34,120),(3800,-40,130),(4950,-56,140)],
           m=[(320,0,80),(1150,-28,130),(2600,-42,150),(3600,-48,160),(4900,-60,160)],
           e=[(420,0,80),(1950,-18,100),(2800,-22,120),(3600,-28,130),(4950,-50,140)])}
def form(part, v): return np.array(F[part][v], float)

TAB = np.sin(np.arange(8193)/8192*2*np.pi)
@njit(cache=True, fastmath=True)
def _sing(f0, amp, bright, FT, H, ph0, blk, TAB):
    """f0, amp, bright at control rate; FT (nctl, 5, 3) formants"""
    nc = f0.shape[0]; n = (nc-1)*blk; out = np.zeros(n); ph = ph0
    a0 = np.zeros(H); a1 = np.zeros(H)
    sr = 44100.
    phase = np.empty(n); 
    for c in range(nc-1):
        for i in range(blk):
            f = f0[c]+(f0[c+1]-f0[c])*i/blk
            ph += f/sr; phase[c*blk+i] = ph
    A = np.zeros((nc, H))
    for c in range(nc):
        for h in range(H):
            f = f0[c]*(h+1)
            if f > 7500: break
            s = 0.0
            for k in range(5):
                Fk = FT[c, k, 0]; B = FT[c, k, 2]*1.6; d = (f*f-Fk*Fk)/(f*B)
                s += FT[c, k, 1]/np.sqrt(1+d*d)
            A[c, h] = amp[c]*s*(h+1)**(-bright[c])
    for h in range(H):
        if A[:, h].max() < 1e-6: continue
        w = h+1.; off = ((h*h*.37) % 6.28)/6.283185
        for c in range(nc-1):
            x0 = A[c, h]; dx = (A[c+1, h]-x0)/blk
            if x0 < 1e-7 and A[c+1, h] < 1e-7: continue
            for i in range(blk):
                j = c*blk+i
                q = w*phase[j]+off; q = (q-np.floor(q))*8192; k = int(q); out[j] += (x0+dx*i)*(TAB[k]+(TAB[k+1]-TAB[k])*(q-k))
    return out

def smooth_noise(r, n, rate, ctl):
    k = max(4, int(n*rate/ctl)+4); p = r.standard_normal(k)
    return np.interp(np.linspace(0, k-1.001, n), np.arange(k), p)

import hashlib, os
VCACHE = '../vcache/'; os.makedirs(VCACHE, exist_ok=True)
VCAL = {}
def _cal(part, v):
    if (part, v) not in VCAL:
        from dsp import lufs, db
        m = dict(B=46, T=55, A=64, S=72)[part]; VCAL[(part, v)] = db(-24-lufs(_singers(m, 2.0, v, part=part, n=3, vel=90, seed=5, breath=0)))
    return VCAL[(part, v)]
def sing(midi, dur, vowel='o', **k):
    p = k.get('part') or ('B' if midi < 52 else 'T' if midi < 60 else 'A' if midi < 69 else 'S')
    c = np.sqrt(_cal(p, vowel)*_cal(p, k.get('vowel2') or vowel)); return _raw(midi, dur, vowel, **k)*c
def _raw(midi, dur, *a, **k):
    h = VCACHE+hashlib.md5(repr(('v2', round(float(midi), 3), round(dur, 4), a, sorted(k.items()))).encode()).hexdigest()+'.npy'
    if os.path.exists(h): return np.load(h).astype(np.float64)
    x = _singers(midi, dur, *a, **k); t = f'{h}.{os.getpid()}.npy'; np.save(t, x.astype(np.float32)); os.replace(t, h); return x
def _singers(midi, dur, vowel='o', part=None, n=5, att=.35, rel=.7, vel=80, seed=0, vib=1.0, spread=.8, vowel2=None, scoop=1.0, breath=1.0):
    """one choir-section note -> (2, N). dur in seconds; vowel2 = morph target"""
    if part is None: part = 'B' if midi < 52 else 'T' if midi < 60 else 'A' if midi < 69 else 'S'
    r = rng(('sing', midi, dur, vowel, part, seed)); blk = 64; ctl = SR/blk
    N = dur+rel; nc = int(N*ctl)+2; t = np.arange(nc)/ctl; out = np.zeros((2, (nc-1)*blk+int(.09*SR)))
    f = 440*2**((midi-69)/12); lvl = (vel/90)**1.5
    for s in range(n):
        dt = r.normal(0, 9); rate = r.uniform(4.9, 6.1); dep = r.uniform(12, 30)*vib
        von = np.clip((t-r.uniform(.25, .7))/.8, 0, 1)
        ratec = rate*(1+.05*smooth_noise(r, nc, 1.2, ctl))
        c = dt+6*smooth_noise(r, nc, 2.5, ctl)+3*smooth_noise(r, nc, 9, ctl)+dep*von*np.sin(2*np.pi*np.cumsum(ratec)/ctl+r.uniform(0, 6.28))
        c -= scoop*r.uniform(20, 70)*np.exp(-t/.07)
        a = att*r.uniform(.8, 1.3); e = np.clip(t/a, 0, 1); e = np.sin(e*np.pi/2)**1.5
        re = rel*r.uniform(.8, 1.15); q = np.clip((t-dur)/re, 0, 1); e = e*np.cos(q*np.pi/2)**2
        e = e*(1+.07*smooth_noise(r, nc, 3, ctl))*(.86+.14*np.clip(t/max(dur*.5, .2), 0, 1))
        sc = r.uniform(.95, 1.06)
        A = form(part, vowel); B = form(part, vowel2 or vowel); m = np.clip(t/max(dur, .1), 0, 1)[:, None, None]
        m = m*m*(3-2*m); FT = A[None]*(1-m)+B[None]*m
        FT = FT.copy(); FT[:, :, 0] *= sc; FT[:, 0, 0] = np.maximum(FT[:, 0, 0], f*1.02)  # tract tuning
        FT[:, :, 1] = 10**(FT[:, :, 1]/20)
        br = np.clip(1.25-.45*(vel-60)/60*1.0, .75, 1.6)+.25*(1-e)
        x = _sing(f*2**(c/1200), e*lvl, br*np.ones(nc), FT, int(min(48, 7500/f)), r.uniform(0, 1), blk, TAB)
        if breath:
            z = r.standard_normal(len(x)); ei = np.interp(np.arange(len(x)), np.arange(nc)*blk, e)
            zz = sum(FT[0, k, 1]*svf_bp(z, np.full(len(z), FT[0, k, 0]), FT[0, k, 0]/(FT[0, k, 2]*3)) for k in range(4))
            x = x+hp(zz, 300)*ei*lvl*.011*breath
        p = .5+(s/(max(n-1, 1))-.5)*spread; d = int(r.uniform(0, .05)*SR)
        d2 = int(abs(p-.5)*.0008*SR)
        gl, gr = np.cos(p*np.pi/2), np.sin(p*np.pi/2)
        out[0, d+(d2 if p > .5 else 0):][:len(x)] += x*gl; out[1, d+(0 if p > .5 else d2):][:len(x)] += x*gr
    return out/np.sqrt(n)*.16
