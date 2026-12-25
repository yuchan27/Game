"""81 combat / UI effects: layered from CC0 recordings and own synthesis. mono."""
from kit import *
from p_amb import creak
import voice as VO
def z(sec): return np.zeros(int(sec*SR))
def t_(n): return np.arange(n)/SR
def put(b, x, at=0., g=0.):
    i = int(at*SR); m = min(len(x), len(b)-i)
    if m > 0: b[i:i+m] += x[:m]*db(g)
    return b
def nrm(x): return x/(np.abs(x).max()+1e-9)
def smp(path, pitch=0., cut=None, off=0.):
    x = oneshot(path).mean(0).astype(float)[int(off*SR):]
    if pitch: x = warp(x[None], np.full(int(len(x)/2**(pitch/12))+8, 2**(pitch/12)))[0]
    if cut: x = x[:int(cut*SR)].copy(); f = max(8, int(len(x)*.5)); x[-f:] *= np.linspace(1, 0, f)**1.6
    return nrm(x)
def env(n, a, d, p=1.): t = t_(n); return np.minimum(1, t/max(a, 1e-4))*np.exp(-np.maximum(0, t-a)/d)**p
def noise(r, n): return r.standard_normal(n)
def whoosh(r, dur, f, q=1.4, peak=.5, sharp=2.2):
    """air: noise through a band that follows blade speed; f = (start, peak, end) Hz"""
    n = int(dur*SR); u = np.linspace(0, 1, n); sp = np.where(u < peak, (u/peak)**sharp, ((1-u)/(1-peak))**(sharp*.8)); fc = np.where(u < peak, f[0]+(f[1]-f[0])*sp, f[2]+(f[1]-f[2])*sp)
    x = svf_bp(noise(r, n), fc, q)+.5*svf_bp(noise(r, n), fc*2.1, q*1.6)+.35*svf_bp(noise(r, n), np.minimum(fc*4.3, 15000), 1.2); return nrm(x*sp**1.4)
def thump(f0, f1, dur, bend=.03): n = int(dur*SR); t = t_(n); return np.sin(2*np.pi*np.cumsum(f1+(f0-f1)*np.exp(-t/bend))/SR)*np.exp(-t/(dur/4.5))*np.minimum(1, t/.0015)
def click(r, ms=3, lo=1500, hi=12000): n = int(ms*8/1000*SR); return nrm(bp(noise(r, n)*np.exp(-t_(n)/(ms/1000)), lo, hi))
def grains(r, dur, rate, lo, hi, gd=.006, dec=.3):
    """crunch / debris: random short filtered bursts, density decays"""
    x = z(dur+.1); k = int(rate*dur)
    for _ in range(k):
        t = min(dur, r.exponential(dec)); n = int(gd*r.uniform(.4, 2.2)*SR)+8; fc = np.exp(r.uniform(np.log(lo), np.log(hi))); put(x, svf_bp(noise(r, n), np.full(n, fc), 2.5)*np.exp(-t_(n)/(gd*.5)), t, r.uniform(-14, 0)-t/dec*3)
    return nrm(x)
def ring(r, f0, dur, n=9, inh=1.): return synth.metal(r, f0, dur, n, inh, .8)
def verb(x, sp='room', g=-14, tail=.3): y = np.concatenate([x, z(tail)]); return y+sg.fftconvolve(hp(y, 190), space(sp)[0])[:len(y)]*db(g)
def vox(r, dur, f, v=('a', 'o'), rough=.5, breath=.3, bright=1.0, scale=1.):
    """creature / human effort voice: jittered glottal pulses with sub-harmonic roughness through moving formants. f: [(frac, Hz)]"""
    n = int(dur*SR); u = np.linspace(0, 1, n); f0 = np.interp(u, *zip(*f)); jit = np.interp(t_(n), np.linspace(0, dur, int(dur*38)+3), r.normal(0, 1, int(dur*38)+3)); f0 = f0*(1+.05*rough*jit); ph = np.cumsum(f0)/SR
    s = 2*(ph % 1)**2.2-.62; sub = 1-rough*.55*(np.sin(np.pi*ph) > .25); s = s*sub; s = np.diff(s, prepend=s[0])*4+s*.4; e_ = noise(r, n)*(.3+.7*(ph % 1))
    x = s+breath*e_*.6; A, B = VO.form('B', v[0]), VO.form('B', v[1]); y = np.zeros(n)
    for k in range(5): y += svf_bp(x, (A[k,0]+(B[k,0]-A[k,0])*u)*scale, 5.)*db((A[k,1]+B[k,1])/2*bright)
    return nrm(y)
def cloth(r, dur, g=1.): n = int(dur*SR); e_ = np.interp(t_(n), np.linspace(0, dur, int(dur*26)+3), r.random(int(dur*26)+3)**2)*np.sin(np.linspace(0, np.pi, n))**.6; return nrm(bp(noise(r, n), 700, 6500, 1)*e_)*g
def jingle(r, dur, k=6, lo=2400, hi=6500):
    x = z(dur+.4)
    for _ in range(k): put(x, ring(r, r.uniform(lo, hi), r.uniform(.12, .4), 5), r.uniform(0, dur), r.uniform(-14, 0))
    return nrm(x)
MH = [2,3,4,5,6,7,8,9,10,11]
def sword_swing(r, v): d = r.uniform(.30,.38); b = z(.6); put(b, whoosh(r, d, (450,2500+250*v,700), 1.5, .55), .02); put(b, whoosh(r, d*.8, (1800,6500,2200), 3., .6), .05, -9); put(b, ring(r, 2900+180*v, .5, 7), .02+d*.45, -29); return b
def sword_hit_flesh(r, v): b = z(.75); put(b, click(r, 2), 0, -4); put(b, thump(170, 58, .3), .003, -1); put(b, smp(BD2('mf1'), 3+v, .3), .002, -6); put(b, grains(r, .16, 420, 250, 2200, .007, .05), .006, -3); put(b, whoosh(r, .16, (3500,5200,1500), 1.3, .15), 0, -8); put(b, grains(r, .3, 90, 180, 900, .012, .12), .06, -10); return sat(verb(b), 1.4)
def sword_hit_armor(r, v): b = z(1.2); put(b, click(r, 1.5, 2500), 0, -2); put(b, smp(MET([3,6,9][v-1]), r.uniform(-3,1), .8), .001, -1); put(b, ring(r, 1500+230*v, .9, 12), .002, -9); put(b, smp(ANV(v,2), r.uniform(1,4), .5), 0, -11); put(b, thump(150, 65, .22), 0, -4); put(b, grains(r, .2, 200, 4000, 12000, .003, .06), .004, -14); return sat(verb(b, 'room', -13), 1.3)
def hammer_swing(r, v): d = r.uniform(.52,.62); b = z(.85); put(b, whoosh(r, d, (120,720+60*v,160), 1.1, .62, 2.6), .02); put(b, whoosh(r, d*.7, (500,1900,400), 1.5, .65), .1, -10); put(b, smp(MS+'Misc 1/chain_grind.wav', 2, .3, .3+.2*v), .05, -30); return b
def hammer_hit(r, v): b = z(1.9); put(b, click(r, 4, 600, 9000), 0, -3); put(b, thump(130, 36, .8, .045), 0, 1); put(b, smp(BD2('ff'), -2, 1.0), 0, -2); put(b, smp(BRK(f'BrakeDrum{1 if v!=2 else 2}_Hammer{"" if v!=2 else "3"}_v3_rr1'), -9-v, .8), .002, -7); put(b, grains(r, .5, 260, 300, 5000, .01, .13), .012, -5); put(b, smp(MS+f'Misc 1/brick_scrape{"" if v==1 else "2"}.wav', -4, .7, .1*v), .06, -16); return sat(verb(b, 'nave', -15, .6), 1.9)
def crossbow(r, v): b = z(.95); put(b, click(r, 2, 1200, 7000), 0, -6); put(b, smp(LOG('Hi',2), 5+v, .12), .0, -8); f = 98+6*v; n = int(.5*SR); t = t_(n); s = np.sin(2*np.pi*np.cumsum(f*(1+.5*np.exp(-t/.02)))/SR)+.6*np.sin(4*np.pi*np.cumsum(f*1.01*(1+.4*np.exp(-t/.02)))/SR); put(b, lp(sg.sawtooth(2*np.pi*f*1.5*t), 1800)*np.exp(-t/.05)+s*np.exp(-t/.09), .012, -4); put(b, thump(240, 90, .15), .012, -2); put(b, whoosh(r, .34, (3800,3000,900), 1.6, .1, 1.2), .02, -9); put(b, smp(MS+f'Misc 2/spoons_fun.wav', -2, .1, .1*v), .05, -22); return sat(verb(b), 1.2)
def handgonne(r, v): b = z(2.4); n = int(1.8*SR); t = t_(n); put(b, click(r, 1.5, 1500, 15000), 0, 0); x = noise(r, n); y = svf_lp(x, 350+9000*np.exp(-t/.035)+1500*np.exp(-t/.2), .8)*(np.exp(-t/.06)+.28*np.exp(-t/.32)); put(b, nrm(y), .001, 0); put(b, thump(150, 34, .9, .05), .0, 1); put(b, smp(BD2('ff'), -4, 1.), 0, -4); put(b, grains(r, .5, 120, 1500, 7000, .004, .2), .05, -16); put(b, nrm(bp(noise(r, int(.05*SR)), 3000, 9000)*np.linspace(1,0,int(.05*SR))), 0, -5); return sat(verb(b, 'cavern', -11, .8), 2.6)
def coil(r, v):
    b = z(1.5); n = int(.42*SR); t = t_(n); f = np.interp(t, [0,.42], [90,380+40*v]); ch = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*np.linspace(0,1,n)**2; put(b, bp(ch, 200, 6000), 0, -15); m = int(.7*SR); u = t_(m); gate = (np.interp(u, np.linspace(0,.7,95), r.random(95)) > .42).astype(float); gate = lp(gate, 900, 1); arc = noise(r, m)*(.35+.65*np.abs(np.sin(2*np.pi*60*u))**3)*gate*np.exp(-u/.22); put(b, nrm(hp(arc, 1400)), .42, -2); put(b, nrm(np.sin(2*np.pi*np.cumsum(3800*np.exp(-u/.10)+160+300*gate)/SR)*np.exp(-u/.12)), .42, -8); put(b, thump(210, 48, .4), .42, -1); put(b, click(r, 1, 3000, 16000), .42, 0); return sat(verb(b, 'hall', -16, .5), 1.8)
def acid(r, v): b = z(1.7); put(b, whoosh(r, .22, (300,1100,500), 1.2, .4), 0, -5); put(b, grains(r, .25, 260, 300, 2500, .01, .09), .16, 0); [put(b, synth.drop(r, r.uniform(200,900), dep=.5, tau=r.uniform(.02,.05)), r.uniform(.16,1.0), r.uniform(-14,-4)) for _ in range(16)]; n = int(1.4*SR); t = t_(n); put(b, nrm(hp(noise(r, n), 3200)*np.clip(.5+.5*np.interp(t, np.linspace(0,1.4,130), r.standard_normal(130)), 0, 2)*np.exp(-t/.42)), .18, -7); return verb(b, 'room', -16)
def mortar(r, v): b = z(2.5); put(b, thump(105, 41, .7, .06), 0, 1); n = int(.6*SR); t = t_(n); put(b, nrm(svf_bp(noise(r, n), 260*np.exp(-t/.25)+95, 3.5)*np.exp(-t/.13)), 0, -1); put(b, click(r, 5, 300, 5000), 0, -5); put(b, smp(BD2('f'), -5+v*.7, 1.1), 0, -3); put(b, smp(BRK('BrakeDrum1_YarnM_v3_rr1'), -10+v, .9), .004, -9); put(b, whoosh(r, .9, (900,650,260), 2.5, .1, 1.), .06, -15); put(b, jingle(r, .3, 5, 700, 2200), .14, -24); return sat(verb(b, 'cavern', -13, .7), 1.8)
def dodge(r, v): b = z(.75); put(b, cloth(r, .34), 0, -2); put(b, whoosh(r, .30, (200,900+80*v,250), 1., .45), .02, -4); put(b, grains(r, .16, 200, 300, 2600, .008, .06), .30, -6); put(b, thump(120, 60, .14), .30, -7); put(b, jingle(r, .25, 5), .06, -23); return verb(b, 'room', -18)
def player_hurt(r, v): b = z(.95); put(b, smp(MET([4,7,10][v-1]), -4, .3), 0, -11); put(b, thump(160, 60, .22), 0, -3); put(b, grains(r, .1, 260, 300, 1800, .008, .04), 0, -9); f = [118,108,126][v-1]; put(b, vox(r, .34+.05*v, [(0,f*1.25),(.15,f*1.45),(1,f*.72)], ('a','o') if v != 2 else ('e','a'), .55, .5, .8)*env(int((.34+.05*v)*SR), .015, .17), .035, 0); put(b, bp(noise(r, int(.3*SR)), 500, 3000)*env(int(.3*SR), .06, .08)*.12, .36, 0); return verb(b, 'room', -13)
def knockdown(r, v): b = z(1.5); put(b, thump(120, 42, .4), .0, 0); put(b, smp(BD2('mf1'), 0, .5), 0, -3); put(b, smp(MET([5,8,11][v-1]), -6, .5), .01, -7); put(b, jingle(r, .35, 9, 900, 4200), .02, -13); put(b, grains(r, .3, 200, 250, 2800, .009, .1), .01, -7); d = r.uniform(.17,.24); put(b, thump(100, 48, .25), d, -5); put(b, smp(MET([9,3,6][v-1]), -3, .3), d+.01, -14); put(b, cloth(r, .3), d, -12); put(b, vox(r, .3, [(0,115),(1,72)], ('o','u'), .7, 1.4)*env(int(.3*SR), .02, .11), .05, -11); return sat(verb(b, 'room', -12), 1.4)
def getup(r, v): b = z(1.5); put(b, cloth(r, .55), 0, -4); put(b, jingle(r, .5, 8, 1400, 4800), .1, -14); put(b, grains(r, .3, 90, 300, 2400, .012, .2), .25, -9); put(b, vox(r, .42, [(0,88),(.5,108+4*v),(1,90)], ('u','o'), .7, 1.6, 1.2)*np.sin(np.linspace(0,np.pi,int(.42*SR))), .2, -9); put(b, thump(105, 58, .16), .72, -6); put(b, grains(r, .1, 150, 400, 3000, .007, .04), .72, -9); put(b, smp(MET(8), -2, .2), .74, -21); return verb(b, 'room', -16)
def drink(r, v):
    b = z(1.75); put(b, thump(520, 300, .05), 0, -5); put(b, click(r, 2, 700, 5000), 0, -9)
    for k in range(3): at = .26+k*r.uniform(.33,.37); f = r.uniform(230,300); put(b, synth.drop(r, f, dep=.55, tau=.045), at, 0); put(b, synth.drop(r, f*1.5, dep=.4, tau=.03), at+.045, -6); put(b, lp(noise(r, int(.09*SR)), 900)*env(int(.09*SR), .02, .025), at-.02, -14); put(b, thump(150, 95, .1), at+.02, -7)
    n = int(.4*SR); put(b, nrm(bp(noise(r, n), 600, 3800)*np.sin(np.linspace(0,np.pi,n))**2), 1.32, -17); [put(b, synth.drop(r, r.uniform(700,1500)), r.uniform(.2,1.2), -17) for _ in range(5)]; return verb(b, 'room', -18)
def stance_break(r, v): b = z(2.2); put(b, click(r, 2, 1500, 15000), 0, 1); put(b, smp(MS+f'Misc 1/glass_break{[4,2,8][v-1]}.wav', -10, .9), .004, -8); put(b, smp(MET([14,13,11][v-1]), -7, 1.2), 0, -2); put(b, smp(ANV(v,3), -5, 1.0), 0, -7); put(b, thump(190, 32, 1.0, .07), 0, 2); put(b, smp(V1+'varMetal/Gong/gong_smack_1.wav', -6, 1.6), 0, -8); put(b, ring(r, 620+50*v, 1.6, 14), 0, -13); return sat(verb(b, 'nave', -11, .8), 2.)
def critical(r, v): b = z(1.9); s = whoosh(r, .16, (600,5200,7000), 1.8, .92, 3.); put(b, s, 0, -7); a = .15; put(b, click(r, 2, 2000, 16000), a, 1); put(b, whoosh(r, .24, (6500,5000,900), 1.3, .05, 1.), a, -3); put(b, thump(180, 38, .8, .05), a, 2); put(b, smp(BD2('ff'), 0, .8), a, -3); put(b, grains(r, .22, 420, 250, 2600, .008, .07), a, -3); put(b, ring(r, 2300+160*v, 1.1, 10), a, -15); put(b, smp(MET([6,3,9][v-1]), -2, .5), a, -10); return sat(verb(b, 'hall', -13, .6), 1.9)
def step(r, v, kind):
    b = z(.5); w = r.uniform(.9,1.1); h = r.uniform(.055,.085)
    if kind == 'stone': put(b, thump(135*w, 68, .10), 0, -3); put(b, click(r, 3, 800, 5200), 0, -5); put(b, grains(r, .09, 260, 900, 6000, .004, .035), .004, -9); put(b, click(r, 3, 700, 3800), h, -9); put(b, grains(r, .08, 160, 1200, 7000, .004, .03), h, -13); put(b, jingle(r, .08, 2), .01, -30); return verb(b, 'hall', -17)
    if kind == 'mud': put(b, thump(110*w, 52, .15), 0, -3); put(b, grains(r, .15, 300, 200, 1500, .012, .05), 0, 0); [put(b, synth.drop(r, r.uniform(170,480), dep=.55, tau=r.uniform(.018,.04)), .05+r.uniform(0,.16), r.uniform(-9,-3)) for _ in range(4)]; n = int(.16*SR); put(b, nrm(svf_bp(noise(r, n), np.linspace(400,1500,n), 3.)*np.sin(np.linspace(0,np.pi,n))**2), .15, -11); return verb(b, 'room', -22)
    put(b, thump(125*w, 74, .1), 0, -4); put(b, click(r, 2, 1500, 8000), 0, -5); put(b, smp(BRK('BrakeDrum1_YarnM_v2_rr1'), -3+v, .28), 0, -5); put(b, ring(r, 690*w, .32, 10, .8), .002, -11); put(b, ring(r, 1240*w, .2, 7), h, -14); put(b, click(r, 2, 1500, 7000), h, -11); return verb(b, 'hall', -15)
def beast(r, v, death):
    d = [1.9,2.2,2.0][v-1] if death else [1.15,1.4,1.0][v-1]; b = z(d+.4); f = [56,48,66][v-1]
    fr = [(0,f*1.9),(.12,f*2.7),(.4,f*1.7),(1,f*.7)] if death else [(0,f*.9),(.35,f*1.35),(.7,f*1.2),(1,f*.85)]; n = int(d*SR); e = np.interp(np.linspace(0,1,n), [0,.06,.3,.65,1], [0,1,.85,.4,0]) if death else np.interp(np.linspace(0,1,n), [0,.18,.5,.8,1], [0,.7,1,.6,0])
    rg = 1-.55*(.5+.5*np.sin(2*np.pi*np.cumsum(np.interp(np.linspace(0,1,n), [0,1], [34,19] if death else [22,29]))/SR))**2
    for sc, g, k in ((.62,0,1.),(.80,-4,1.012),(.5,-6,.5)): put(b, vox(r, d, [(u, h*k) for u, h in fr], ('o','a') if not death else ('a','u'), 1.1, .7, .75, sc)*e*rg, 0, g)
    put(b, nrm(bp(noise(r, n), 300, 2600)*e*rg), 0, -13)
    if death: put(b, thump(85, 38, .4), d*.8, -4); put(b, grains(r, .3, 120, 250, 1800, .01, .1), d*.8, -12); [put(b, synth.drop(r, r.uniform(150,350), dep=.5, tau=.05), d*r.uniform(.5,.9), -15) for _ in range(5)]
    return sat(verb(b, 'hall', -13, .5), 2.2)
def ui_move(r, v): b = z(.14); put(b, smp(LOG('Hi',1), [7,9,5][v-1], .07), 0, 0); put(b, click(r, 1.2, 1500, 6000), 0, -12); return b
def ui_confirm(r, v): b = z(.9); m = [50,53,55][v-1]; put(b, nrm(synth.pluck(m, .8, 76, r)), 0, 0); put(b, nrm(synth.pluck(m+7, .8, 70, r)), .055, -3); put(b, smp(FM('L',2,1), 2, .2), 0, -6); return verb(b, 'chamber', -14)
def ui_paper(r, v): b = z(.6); put(b, cloth(r, .34), 0, -2); n = int(.3*SR); e = np.interp(t_(n), np.linspace(0,.3,34), r.random(34)**3); put(b, nrm(hp(noise(r, n), 2200)*e), .02, 0); put(b, grains(r, .3, 150, 1800, 9000, .003, .12), .03, -5); return b
def pickup(r, v): b = z(1.1); put(b, cloth(r, .13), 0, -10); put(b, jingle(r, .07, 4, 1800, 5200), .02, -9); m = [74,76,79][v-1]; x = raw_note('chimes', m, 80, .5, .6).mean(0).astype(float); put(b, nrm(x), .05, -1); put(b, thump(230, 150, .07), 0, -8); return verb(b, 'chamber', -13)
def gate(r, v):
    b = z(3.6); put(b, smp(MS+'Misc 1/chain_grind.wav', -4-v, 2.2, .2*v), 0, -8); put(b, nrm(lp(creak(r, 2.1, 52+5*v, 1.2), 3800)), .05, -5); n = int(2.1*SR); put(b, nrm(lp(noise(r, n), 140)*np.sin(np.linspace(0,np.pi,n))**.5), .05, -7); a = 2.2
    put(b, thump(95, 31, 1.0, .06), a, 2); put(b, smp(BD2('ff'), -4, 1.1), a, -2); put(b, smp(MET([14,13,11][v-1]), -11, 1.3), a, -2); put(b, smp(BRK('BrakeDrum2_Hammer3_v3_rr1'), -11, 1.0), a+.01, -6); put(b, jingle(r, .3, 6, 500, 1800), a+.12, -17); return sat(verb(b, 'cavern', -10, 1.), 1.7)
LV = dict(sword_swing=-23, sword_hit_flesh=-16, sword_hit_armor=-15.5, hammer_swing=-21, hammer_hit=-13, crossbow=-17, handgonne=-12, coil=-15.5, acid=-18, mortar=-13, dodge=-23, player_hurt=-17, knockdown=-16, getup=-23, drink=-22, stance_break=-12.5, critical=-12.5, step_stone=-26, step_mud=-26, step_metal=-25, beast_growl=-17, beast_death=-15.5, ui_move=-26, ui_confirm=-21, ui_paper=-27, pickup=-21, gate=-15)
HEAVY = dict(hammer_hit=(-6,7), handgonne=(-8,9), mortar=(-6,7), gate=(-7,5), critical=(-4,3), stance_break=(-5,3), knockdown=(-3,3), sword_hit_flesh=(-3,3), step_stone=(-4,5), step_metal=(-3,3), beast_growl=(-2,4), beast_death=(-2,4), player_hurt=(-3,2))
def mom(x): return float(np.max(st_loud(np.stack([x, x])/np.sqrt(2), min(.4, len(x)/SR*.9), .02)))
if __name__ == '__main__':
    from catalog import SFX; import ears; I = int(sys.argv[1]); X = {}
    for s in SFX[I::4]:
        for v in (1,2,3):
            r = rng(f'{s}{v}'); x = step(r, v, s[5:]) if s.startswith('step') else beast(r, v, s.endswith('death')) if s.startswith('beast') else globals()[s](r, v)
            x = hp(x, 32)
            if s in HEAVY: x = eq(x, ('low', 85, HEAVY[s][0], .7), ('high', 1800, HEAVY[s][1], .6), ('peak', 420, 2, .7))
            e = np.abs(x); k = np.where(e > e.max()*10**(-56/20))[0][-1]; x = x[:min(len(x), k+int(.03*SR))]; f = min(int(.04*SR), len(x)//4); x[-f:] *= np.linspace(1, 0, f)**1.5; x[:16] *= np.linspace(0, 1, 16)
            y = np.stack([x, x])
            for _ in range(4): y = limiter(np.pad(y*db(LV[s]-mom(y[0])), ((0,0),(256,256))), -1.6, .0015, .05)[:, 256:-256]
            X[f'{s}_{v}'] = y; sf.write(f'../wav/sfx_{s}_{v}.wav', y[0], SR, subtype='FLOAT'); print(f"{s}_{v}: {len(x)/SR:.2f}s mom {mom(y[0]):.1f} TP {true_peak(y):.1f}", end=' | ')
        print()
    ears.show(list(X.items())[:9], f'../wav/sfx{I}.png', 16000, 10)
