"""Shared orchestra, percussion paths and figuration helpers."""
from perf import *; from theory import *; import synth
P1 = VC+'Membranophones/Struck Membranophones/'; ID = VC+'Idiophones/Struck Idiophones/'; V1 = VS+'VSCO 1 Percussion/'; MS = VS+'Miscellania Raw/'
FD = lambda s='L', v=3, r=1: P1+f'Frame Drum/HDrum{s}_Hit_v{v}_rr{r}_Sum.wav'
FM = lambda s='L', v=3, r=1: P1+f'Frame Drum/HDrum{s}_HitMuted_v{v}_rr{r}_Sum.wav'
BD = lambda v=5, r=1: P1+f'Bass Drum 1/BDrumNew_hit_v{v}_rr{r}_Sum.wav'
BD2 = lambda d='ff': P1+f'Bass Drum 2/bassdrum_hit_{d}.wav'
GONG = lambda d='mf': V1+f'varMetal/Gong/gong_hit_{d}.wav'
CYM = lambda n='cresc_4s': ID+f'Suspended Cymbal 1/susCymb1_{n}.wav'
ANV = lambda h=1, v=2: ID+f'Anvil/Anvil_Hit{h}_v{v}_rr1_Mid.wav'
BRK = lambda n='BrakeDrum1_Hammer_v2_rr1': ID+f'Brake Drum/{n}_Mid.wav'
LOG = lambda h='Lo', v=2: ID+f'Slit Drum/LogDrum{h}_MedM_v{v}_rr1_Sum.wav'
TOM = lambda h='L', n='HitM_v2_rr1': P1+f'Tom {2 if h=="L" else 1}/Mallet/Tom{h}_{n}_Mid.wav'
MET = lambda i=1: MS+f'Misc 1/metal_hit{i}.wav'
CELLO = lambda: Inst('cello_solo', 7, vib=(15, 5.3, .35))
VIOLA = lambda: Inst('violin', -7, vib=None)
PANS = dict(vlns=-.38, vlas=.12, celli=.34, cbs=.45)
def strings(st, lv=-28, expr=None, send=-7, space=None, sfx='', dyn=18, parts='cbs celli vlas vlns', **k):
    sp = space or st.pc.space
    return {p: st.track('str_'+p+sfx, p+sfx, lv=lv+dict(cbs=0, celli=0, vlas=-2, vlns=-2)[p], pan=PANS[p], width=.7, sends={sp: send}, expr=expr, dyn=dyn, eqs=[('high', 6500, -3, .7)] if p != 'cbs' else [], **k) for p in parts.split()}
def pad(tr, voices, vel=70, **k):
    for p, v in zip(('cbs', 'celli', 'vlas', 'vlns'), voices): tr[p].line(v, vel=vel, glide=False, **{**dict(ov=.22, fade=.22, skip=.06), **k})
def arp(t, pr, pat, lo, hi, vel=70, step=.5, swing=0, accent=(1.0, .8, .9, .75), let=2.5, rnd=None, skip=0.):
    """broken chords: pat = indices into the ascending chord tones between lo..hi, None = rest"""
    r = rnd or t.r; k = 0
    for b, d, s in pr:
        pcs, bass, *_ = chord(s); T = [p for p in range(int(M(lo)), int(M(hi))+1) if p % 12 in pcs]
        a = [p for p in T if p % 12 == bass]; T = [q for q in T if q >= a[0]] if a else T
        for i in range(int(round(d/step))):
            q = pat[k % len(pat)] if not callable(pat) else pat(k, i); k += 1
            if q is None or (skip and i and r.random() < skip): continue
            t.n(b+i*step+(swing if i % 2 else 0), max(step, min(let, d-i*step+.4)), T[min(q, len(T)-1)], vel*accent[i % len(accent)]*r.uniform(.92, 1.06))
def bell(st, name='bell', lv=-32, inst='tubular', shift=0, send=-3, space=None, pan=.2, **k):
    return st.track(name, Inst(inst, shift), lv=lv, pan=pan, sends={space or st.pc.space: send}, **k)
def ost(t, pr, cell, tones, vel=85, art=.5, lo='C2', acc=1.18, var=.0, bars=None):
    """low-string ostinato. cell: list of (offset beats, tone index, accent 0/1, dur); tones: semitones above the chord bass, placed >= lo; cell length = sum"""
    L = sum(c[3] for c in cell)
    for b, d, s in pr:
        pcs, bass, root, q = chord(s); base = int(M(lo)); base += (bass-base) % 12; x = 0.
        while x < d-1e-6:
            for o, i, a, l in cell:
                if x+o >= d-1e-6: break
                p = base+(tones[i] if not callable(tones) else tones(i, pcs, bass, base))
                if var and t.r.random() < var: continue
                t.n(b+x+o, l*art, p, vel*(acc if a else .86)*t.r.uniform(.95, 1.05))
            x += L
def tone(i, pcs, bass, base):
    """chord-aware ladder: 0 root,1 next chord tone ..."""
    T = sorted([(p-bass) % 12 for p in pcs]); return T[i % len(T)]+12*(i//len(T))
KIT = {  # name: velocity layers (soft -> hard), each a list of round robins
 'frame': [[FD('L',2,1),FD('L',2,2)],[FD('L',3,1),FD('L',3,2)]], 'frameS': [[FD('S',2,1),FD('S',2,2)],[FD('S',3,1),FD('S',3,2)]],
 'mute': [[FM('L',2,1),FM('L',2,2)],[FM('L',3,1),FM('L',3,2)]], 'muteS': [[FM('S',2,1),FM('S',2,2)],[FM('S',3,1),FM('S',3,2)]],
 'bass': [[BD(3,1),BD(3,2)],[BD(5,1),BD(5,2)],[BD(7,1),BD(7,2)]], 'big': [[BD2('mp1'),BD2('mp2')],[BD2('mf1'),BD2('mf2')],[BD2('f'),BD2('ff')]],
 'tom': [[TOM('L','HitM_v2_rr1')],[TOM('L','HitM_v2_rr2')] if os.path.exists(TOM('L','HitM_v2_rr2')) else [TOM('L','HitM_v2_rr1')]],
 'log': [[LOG('Lo',1)],[LOG('Lo',2)],[LOG('Lo',3)]], 'logH': [[LOG('Hi',1)],[LOG('Hi',2)],[LOG('Hi',3)]],
 'anvil': [[ANV(1,1),ANV(2,1)],[ANV(1,2),ANV(2,2)],[ANV(1,3),ANV(2,3)]], 'brake': [[BRK('BrakeDrum1_Hammer_v1_rr1'),BRK('BrakeDrum2_Hammer1_v1_rr1')],[BRK('BrakeDrum1_Hammer_v2_rr1'),BRK('BrakeDrum2_Hammer1_v2_rr1')],[BRK('BrakeDrum1_Hammer_v3_rr1'),BRK('BrakeDrum2_Hammer3_v3_rr1')]],
 'side': [[P1+'Snare Drum, Rope Tension/RopeSnare_sidestick_Main_vl2_rr1.wav',P1+'Snare Drum, Rope Tension/RopeSnare_sidestick_Main_vl2_rr2.wav']],
 'rope': [[P1+'Snare Drum, Rope Tension/RopeSnare_stick_Main_vl1_rr1.wav',P1+'Snare Drum, Rope Tension/RopeSnare_stick_Main_vl1_rr2.wav']]}
def drum(t, kind, pat, beat, step=.25, rep=1, g=0, pitch=0., cut=None, fill=None):
    """pat: chars 1-9 = hit strength, '.' rest, spaces ignored. fill replaces the last repetition"""
    k = 0; S = KIT[kind]; cut = cut or (1.0 if kind in ('big', 'bass') else None)      # dense low drums are damped so the sub can breathe
    for q in range(rep):
        P = (fill if fill and q == rep-1 else pat).replace(' ', '').replace('|', '')
        for i, c in enumerate(P):
            if c == '.': continue
            v = int(c); l = S[min(len(S)-1, int((v-1)/9*len(S)))]
            t.hit(l[k % len(l)], beat+(q*len(P)+i)*step, g-(9-v)*2.6, pitch+t.r.normal(0, .12), cut=cut); k += 1
        L = len(P)*step
    return beat+rep*L
def ostp(t, pr, pat, step=.5, lo='D2', vel=85, art=.6, g0=0):
    """tokens: '.', chord-ladder index, 'h' semitone above bass, 'w' whole tone above, 'l' whole tone below; '!' accent"""
    P = pat.split(); k = 0
    for b, d, s in pr:
        pcs, bass, *_ = chord(s); base = int(M(lo)); base += (bass-base) % 12; T = sorted({(p-bass) % 12 for p in pcs})
        for i in range(int(round(d/step))):
            w = P[k % len(P)]; k += 1
            if w == '.': continue
            a = w.endswith('!'); w = w.rstrip('!')
            o = dict(h=1, w=2, l=-2).get(w); o = o if o is not None else T[int(w) % len(T)]+12*(int(w)//len(T))
            t.n(b+i*step, step*art, base+o, vel*(1.22 if a else .88)*t.r.uniform(.94, 1.06))
SFZP = [(0,.35),(.06,1.),(.3,.62),(1,.5)]; CRES = [(0,.15),(.75,.8),(1,1.)]; SFC = [(0,.4),(.05,1),(.25,.45),(.9,1.)]
def stab(t, beat, dur, chordtxt, vowel='a', vel=100, n=5, **k):
    for p in chordtxt.split(): t.voice(beat, dur, M(p), vowel, vel, n=n, **{**dict(att=.05, rel=.45, scoop=.4, vib=.6), **k})
def pluckt(t, txt, beat, vel=70, let=3., stagger=.02, **k):
    for b0, d, ps, v in parse(txt, beat):
        for i, p in enumerate(ps):
            if t.off: continue
            t.midi.append((b0, d, p, v or vel)); t.put(synth.st(synth.pluck(p+k.get('cents', 0)/100, let, (v or vel)*t.r.uniform(.94, 1.05), t.r)), t.pc.sec(b0)+i*stagger+t.r.normal(0, .009))
def windbed(pc, r, lo=180, hi=1400):
    x = np.stack([synth.pnoise(pc.L, r, lo, hi, -3) for _ in range(2)]); m = synth.pslow(pc.L, r, .12, .015)**2.2; m2 = synth.pslow(pc.L, r, .3, .03)
    return x*(m*(.5+.5*m2))*.1
def satb(t, pr, sop=None, vowel='u', vowel2=None, vel=70, n=4, rg=(('E2','E3'),('C3','F4'),('F3','A4'),('A4','F5')), sc=None, r=None, skip=(), **k):
    W = lead(pr, rg, sop=sop)
    for i, v in enumerate(W):
        if i in skip: continue
        t.choir(flow(v, sc, r or t.r, .5, .4) if sc and i else tie(v, 8), vowel=vowel, vowel2=vowel2, vel=vel, n=n, **{**dict(att=.6, rel=1.1), **k})
    return W
def cut(P, a, b): return [(x, min(d, b-x), h) for x, d, h in P if a <= x < b]
def drops(t, notes, lv_=0):
    for b, p, g, pn in notes: t.midi.append((b, .5, M(p), 60)); t.put(synth.st(synth.tdrop(440*2**((M(p)-69)/12), g=db(g)), pn), t.pc.sec(b))
def drips(t, r, n, a, b, lo=-24, hi=-12):
    for _ in range(n): t.put(synth.st(synth.drop(r, g=db(r.uniform(lo, hi))), r.uniform(-.85, .85)), t.pc.sec(r.uniform(a, b)))
def bend(pc, pts):
    b = pc.beat(np.arange(0, pc.L, 512)/SR); return np.interp(np.arange(pc.L), np.arange(0, pc.L, 512), curve(pts, b, pc.beats if pc.loop else None))
def finish(pc, only=None, eqs=(('peak',300,-1.2,.8),('high',5200,3.2,.6)), drive=.55, save=True, **mk):
    import ears, time; out = '../wav/'; os.makedirs(out, exist_ok=True); R = {}
    for st in pc.stems:
        if only and st.name not in only: continue
        x = st.mix(); n_ = int(2.5*SR)
        if not pc.loop: x[:, -n_:] *= np.cos(np.linspace(0, np.pi/2, n_))**2
        y = master(x, st.target, pc.loop, st.m.get('drive', drive), eqs=st.m.get('eqs', eqs), **mk); R[st.name] = y
        print(ears.stats(st.name, y)); print('   ', ' '.join(f'{k}:{v:.0f}' for k, v in st.levels.items()))
        if save: sf.write(out+st.name+'.wav', y.T, SR, subtype='FLOAT')
    if save:
        os.makedirs(out+'../midi', exist_ok=True); pc.midi(out+'../midi/'+pc.name+'.mid')
        json.dump(dict(bpm=round(pc.bpm, 3), key=pc.key, samples=pc.L, beats=pc.beats, loop=pc.loop, stems=[s.name for s in pc.stems]), open(out+pc.name+'.json', 'w'))
        ears.show([(k, v) for k, v in R.items()], out+pc.name+'.png')
    return R
