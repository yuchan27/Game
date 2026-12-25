"""60 s seamless ambience beds: periodic noise through periodic moving filters, plus events wrapped around the loop"""
from kit import *
L = 60*SR
def layer(r, lo, hi, slope, fc=None, q=2., amp=(.05,.12), gain=1., depth=.8):
    """wind layer: two decorrelated channels sharing slow gusts"""
    g = synth.pslow(L, r, amp[1], amp[0]*.3); out = []
    for ch in range(2):
        x = synth.pnoise(L, r, lo, hi, slope); m = (1-depth)+depth*np.clip(.75*g+.25*synth.pslow(L, r, .4, .05), 0, 1)**1.8
        if fc: f = fc[0]*(fc[1]/fc[0])**np.clip(.8*g+.2*synth.pslow(L, r, .5, .1), 0, 1); x = circ(lambda z: svf_bp(z, np.concatenate([f[-(len(z)-L-2048):], f, f[:2048]]), q), x, 2.)
        out.append(x*m)
    return np.stack(out)*gain*.1
def ev(buf, x, t, g=0, pan=None): add(buf, (synth.st(x, pan or 0) if x.ndim == 1 else x)*db(g), int(t*SR))
def smp(path, pitch=0, cut=None, lpf=None):
    x = oneshot(path).astype(float)
    if cut: x = x[:, :int(cut*SR)].copy(); f = int(cut*.4*SR); f = min(f, x.shape[1]); x[:, -f:] *= np.linspace(1, 0, f)**2
    if pitch: x = warp(x, np.full(int(x.shape[1]/2**(pitch/12))+8, 2**(pitch/12)))
    return lp(x, lpf) if lpf else x
def rev(x, sp, g): return x+fftconv(x, space(sp), True)*db(g)
def creak(r, dur, f=90, rough=1.):
    """stick-slip friction (wood, iron): accelerating impulse train through body modes"""
    n = int(dur*SR); rate = f*(.35+.65*np.interp(np.linspace(0,1,n), np.linspace(0,1,7), r.random(7)))*np.sin(np.linspace(.15,np.pi-.05,n))**.6; ph = np.cumsum(rate)/SR; im = np.diff(np.floor(ph), prepend=0)*(1+.7*rough*r.standard_normal(n)); y = sum(sg.lfilter(*sg.iirpeak(m*r.uniform(.95,1.05), 22, fs=SR), im)*a for m, a in ((430,1),(910,.8),(1530,.5),(2700,.3),(4100,.15))); return y/np.abs(y).max()*np.sin(np.linspace(0,np.pi,n))**.4
def amb_wind_road(r):
    x = layer(r, 30, 300, -4, gain=1.1)+layer(r, 150, 5000, -2, (260,900), 1.6, gain=1.5)+layer(r, 400, 8000, -1, (900,2400), 7, (.03,.2), .5, 1.)+layer(r, 2500, 12000, -2, gain=.10)
    for t in (7.3,21.9,38.4,52.6): n = int(r.uniform(.5,1.3)*SR); c = lp(r.standard_normal(n), 900)*np.sin(np.linspace(0,np.pi,n))*(.5+.5*np.abs(np.sin(np.cumsum(np.full(n, 6.28*r.uniform(7,11)/SR))))); ev(x, c, t, -20, r.uniform(-.8,.8))      # torn banner
    for t in (14.2,44.8): ev(x, lp(creak(r, 1.4, 45), 2500), t, -33, r.uniform(-.7,.7))
    return rev(x, 'cavern', -20)
def amb_marsh(r):
    x = layer(r, 40, 350, -3, gain=.8)+layer(r, 200, 3000, -3, (250,500), 1.2, gain=.5)+layer(r, 3500, 9000, -1, gain=.05)
    for _ in range(150): ev(x, synth.drop(r, r.uniform(140,520), dep=.45, tau=r.uniform(.03,.10)), r.uniform(0,60), r.uniform(-38,-20), r.uniform(-.9,.9))
    for _ in range(26): t0 = r.uniform(0,60); p = r.uniform(-.8,.8); f = r.uniform(180,300); [ev(x, synth.drop(r, f*(1+.08*k), dep=.4, tau=.05), t0+k*r.uniform(.05,.12), -24-k, p) for k in range(r.integers(3,8))]
    for t0 in (3,17.5,29,48.6):                       # frogs: pulsed low croak
        p = r.uniform(-.9,.9); f = r.uniform(170,240)
        for k in range(r.integers(2,5)): n = int(.34*SR); t = np.arange(n)/SR; c = sum(np.sin(2*np.pi*f*h*t)/h for h in range(1,9))*np.clip(np.sin(2*np.pi*27*t), 0, 1)**2*np.sin(np.linspace(0,np.pi,n)); ev(x, bp(c, 250, 1800), t0+k*.62+r.uniform(0,.05), -36, p)
    g = np.stack([synth.pnoise(L, r, 4200, 5200) for _ in range(2)])*np.clip(np.sin(2*np.pi*60*17*np.arange(L)/L), 0, 1)**3*synth.pslow(L, r, .15)**2; x += g*.004
    ev(x, lp(smp(ID+'Tubular Bells 1/chimes_D3_pp_rr3.wav', -31), 500), 24, -26); return rev(x, 'cavern', -14)
def amb_crystal(r):
    x = layer(r, 200, 6000, -2, (500,1400), 4, gain=.5)+layer(r, 60, 250, -3, gain=.35)
    for f in (523.25,784,1174.7,1568,2349): x += synth.drone(L, f, r, 3, 1.5, .5, .15)*db(-23-6*np.log2(f/523))*1.0
    for _ in range(46): f = r.choice([1046.5,1174.7,1568,1864.7,2093,2489,3136])*r.uniform(.996,1.004); ev(x, synth.metal(r, f, r.uniform(1.5,4), 6, .9, .5), r.uniform(0,60), r.uniform(-46,-31), r.uniform(-.95,.95))
    for t in (11,34,51): ev(x, synth.whisper(r, 3, 2), t, -24)
    for t, k in ((19.5,3),(43,6)): ev(x, lp(smp(MS+f'Misc 1/glass_break{k}.wav', -9), 3500), t, -34, r.uniform(-.7,.7))
    for _ in range(9): ev(x, synth.drop(r, r.uniform(900,1900)), r.uniform(0,60), r.uniform(-34,-26), r.uniform(-.8,.8))
    return rev(x, 'glass', -5)
def amb_furnace(r):
    x = layer(r, 28, 180, -3, gain=1.5, depth=.5)+layer(r, 120, 1200, -4, (180,420), 1.1, (.1,.6), 1.0, .6)+layer(r, 1500, 9000, -3, gain=.09)
    for _ in range(420): n = int(r.uniform(.001,.006)*SR); ev(x, r.standard_normal(n)*np.exp(-np.arange(n)/(n*.3)), r.uniform(0,60), r.uniform(-38,-18), r.uniform(-.8,.8))      # crackle
    for k in range(20): ev(x, smp(BD(3,1+k%2), -5, 1.2, 160), k*3.0, -19); ev(x, smp(BRK('BrakeDrum1_YarnM_v1_rr1'), -12, 1.5, 900), k*3+1.52, -31, .4)       # 3 s machine cycle
    for t in (8.2,26.1,44.3): n = int(2.2*SR); ev(x, hp(r.standard_normal((2,n)), 1200)*np.exp(-np.arange(n)/(.6*SR))*np.minimum(1,np.arange(n)/(.1*SR)), t, -37)
    for t, p in ((13.4,-9),(14.05,-9),(37.7,-11),(55.1,-8)): ev(x, smp(ANV(2,1), p, 2, 3000), t, -34, -.5)
    ev(x, smp(MS+'Misc 1/chain_grind.wav', -5, 4, 2500), 31, -36, .6); return rev(x, 'nave', -11)
def amb_city_wind(r):
    x = layer(r, 30, 220, -4, gain=.9)+layer(r, 150, 4000, -2, (330,820), 3.2, (.03,.12), 1.2)+layer(r, 300, 6000, -1, (620,1500), 11, (.02,.15), .55, 1.)
    x += layer(r, 200, 3000, 0, (438,466), 30, (.02,.1), .35, 1.)+layer(r, 2200, 11000, -1, gain=.055)                          # wind singing in broken organ pipes / windows
    for t, p in ((9,-24),(31.5,-26),(47,-23)): ev(x, lp(smp(ID+'Tubular Bells 1/chimes_D3_pp_rr3.wav', p), 1100), t, -35, r.uniform(-.6,.6))
    for t0 in (18.4,41.2): [ev(x, lp(smp(LOG('Hi',1), r.uniform(-3,3), .3), 3000), t0+k*.13*(1+k*.15), -34-k*2.5, .5-.2*k) for k in range(5)]                         # masonry crumbs
    for t in (25.3,56.2): ev(x, lp(creak(r, 2.0, 38), 1800), t, -35, -.5)
    return rev(x, 'cathedral', -8)
def amb_deep_water(r):
    x = layer(r, 26, 130, -3, gain=1.6, depth=.5)+layer(r, 80, 700, -5, (120,300), 1.5, (.05,.2), 1.0)+synth.drone(L, 36.7, r, 8, 1.2, .2)*.5+layer(r, 900, 7000, -2, gain=.05)
    for f0, per, g, p in ((1180,8,-14,-.6),(840,12,-13,.5),(1520,6,-19,.75),(620,15,-12,-.2)):
        for k in range(int(60/per)): ev(x, synth.drop(r, f0*r.uniform(.97,1.03), tau=.07), k*per+r.uniform(0,.9)+per*.3, g+r.uniform(-4,0), p)
    for _ in range(40): ev(x, synth.drop(r, r.uniform(110,300), dep=.5, tau=r.uniform(.05,.14)), r.uniform(0,60), r.uniform(-34,-24), r.uniform(-.7,.7))
    for t, s_, p, g in ((5,BRK('BrakeDrum1_Bowed_rr2'),-22,-30),(27,GONG('pp'),-19,-27),(46,BRK('BrakeDrum2_Bowed_rr1'),-24,-31)): ev(x, smp(s_, p, None, 700), t, g)
    return rev(x, 'cavern', -5)
def amb_village(r):
    x = layer(r, 60, 400, -3, gain=.45)+layer(r, 250, 5000, -2, (350,900), 1.4, gain=.55)+layer(r, 3000, 10000, -1, gain=.045)
    for t in (6.1,33.8): ev(x, lp(creak(r, 1.1, 60), 3000), t, -35, -.5)                                     # well-wheel
    for t0, p in ((12,-.7),(28.5,.8),(49,.3)):          # distant crows: rough descending calls
        for k in range(r.integers(2,4)): n = int(.32*SR); t = np.arange(n)/SR; f = (560-160*t/.32)*r.uniform(.95,1.05); c = sg.sawtooth(2*np.pi*np.cumsum(f)/SR)*(1+.8*np.sin(2*np.pi*70*t))*np.sin(np.linspace(0,np.pi,n))**.7; ev(x, bp(c+.4*r.standard_normal(n)*np.sin(np.linspace(0,np.pi,n)), 900, 2600), t0+k*.5, -39, p)
    for t, g in ((19.7,-33),(20.35,-35),(21.0,-34),(40.2,-36),(40.9,-35)): ev(x, smp(LOG('Hi',1), 4, .25, 2500), t, g, .6)            # someone chopping wood far off
    for _ in range(8): ev(x, synth.drop(r, r.uniform(700,1300)), r.uniform(0,60), r.uniform(-38,-31), .1)
    ev(x, lp(smp(ID+'Tubular Bells 2/TB_hit_A4_v2_1.wav', -20), 1600), 54, -39, -.3); return rev(x, 'nave', -17)
T = dict(amb_wind_road=-25, amb_marsh=-27, amb_crystal=-28, amb_furnace=-24, amb_city_wind=-26, amb_deep_water=-25, amb_village=-29)
if __name__ == '__main__':
    import ears; I = int(sys.argv[1])
    for n in list(T)[I::4]:
        y = master(globals()[n](rng(n)), T[n], True, .2, -3., eqs=(), glue=False); sf.write('../wav/'+n+'.wav', y.T, SR, subtype='FLOAT'); print(ears.stats(n, y))
