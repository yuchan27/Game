"""Performance layer: score notation, tempo map, sfizz note rendering, legato, expression, stems, MIDI export."""
import numpy as np, re, os, sys, soundfile as sf, mido, json
import pysfizz
from scipy.ndimage import map_coordinates
from dsp import *
import voice
SFZ = '../sfz/'
VC = '../samples/vcsl/'; VS = '../samples/vsco-2-ce/'
NN = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def M(s):
    if not isinstance(s, str): return float(s)
    m = re.match(r'([A-G])([#b]*)(-?\d)$', s); return float(NN[m[1]]+m[2].count('#')-m[2].count('b')+12*(int(m[3])+1))
def parse(txt, beat=0.0):
    """'D5:2 C5:1.5@90 r:1 (D3,A3):4' -> [(beat, dur, [midi], vel|None)]; '|' ignored"""
    out = []
    for w in txt.replace('|', ' ').split():
        v = None
        if '@' in w: w, v = w.split('@'); v = float(v)
        p, d = w.rsplit(':', 1); d = float(eval(d))
        if p != 'r': out.append((beat, d, [M(q) for q in p.strip('()').split(',')], v))
        beat += d
    return out
def end(txt): return sum(float(eval(w.split('@')[0].rsplit(':', 1)[1])) for w in txt.replace('|', ' ').split())

ONLY = [a for a in sys.argv[1:] if not a.startswith("-") and not a.isdigit() and not a.startswith("sting")]      # stems to render; others only log MIDI
_SY = {}; _NC = {}; _CAL = {}
# virtual instruments: (sfz, sampler transpose) — body scaling: resampling a bass up a fifth gives a cello-sized body
def raw_note(name, midi, vel, dur, tail, rr=0):
    if name not in _SY:
        s = pysfizz.Synth(SR, 256); assert s.load_sfz_file(SFZ+name+'.sfz'), name; _SY[name] = s
    k = (name, midi, int(vel)//6, round(dur, 2), rr % 4)
    if k in _NC: return _NC[k]
    x = _SY[name].render_note(int(midi), int(np.clip(vel, 1, 127)), dur, dur+tail).astype(np.float32)
    if len(_NC) > 1500: _NC.clear()
    _NC[k] = x; return x
def warp(x, ratio):
    """time-varying resample; ratio array (len out)"""
    pos = np.cumsum(ratio)-ratio[0]; n = int(np.searchsorted(pos, x.shape[1]-2)); pos = pos[:n]
    i = pos.astype(int); f = (pos-i).astype(np.float32); X = np.pad(x, ((0, 0), (1, 3)))
    a, b, c, d = X[:, i], X[:, i+1], X[:, i+2], X[:, i+3]
    return b+.5*f*(c-a+f*(2*a-5*b+4*c-d+f*(3*(b-c)+d-a)))     # Catmull-Rom

class Inst:
    TAIL = dict(folkharp=3, harp=4, strumstick=1.5, dantranh=2, psalt_pluck=3, tubular=9, tubular2=12, chimes=6, vibes_bow=6, vibes_soft=5, glasses=3)
    def __init__(s, sfz, shift=0, vib=None, layers=None, tail=None):
        s.sfz, s.shift, s.vib = sfz, shift, vib; s.tail = tail or s.TAIL.get(sfz, 1.2); s.rr = 0
        if (sfz, shift) not in _CAL:
            f = [l for l in open(SFZ+sfz+'.sfz') if 'keycenter' in l]; ks = [int(re.search(r'keycenter=(\d+)', l)[1]) for l in f]
            m = int(np.median(ks)); L = []
            for q in (m-5, m, m+5):
                x = raw_note(sfz, q, 84, 1.5, .3); L.append(np.max(st_loud(x, .4, .1)))
            _CAL[(sfz, shift)] = db(-23-np.median(L))
        s.cal = _CAL[(sfz, shift)]
    def note(s, p, vel, dur, glide_from=None, legato=False, r=None, detune=0., vibd=None):
        q = p-s.shift; m = int(np.round(q)); frac = q-m+detune/100
        rate0 = 2**(s.shift/12); s.rr += 1
        x = raw_note(s.sfz, m, vel, max(.05, dur*rate0), s.tail, s.rr)
        needs = s.shift or abs(frac) > .004 or s.vib or glide_from is not None
        if needs:
            n = int((dur+s.tail)*SR); t = np.arange(n)/SR; c = np.full(n, frac*100.)
            if s.vib:
                dep, rt, on = s.vib; dep = dep if vibd is None else vibd; e = np.clip((t-on)/.9, 0, 1)
                w = rt*(1+.06*np.interp(t, np.linspace(0, t[-1]+.01, 12), r.standard_normal(12)))
                c = c+dep*e*np.sin(2*np.pi*np.cumsum(w)/SR)+np.interp(t, np.linspace(0, t[-1]+.01, int(dur*3)+4), r.normal(0, 4, int(dur*3)+4))
            if glide_from is not None: c = c+(glide_from-p)*100*np.exp(-(t/.035)**1.3)*.9
            x = warp(x, rate0*2**(c/1200))
        return x*s.cal

class Track:
    def __init__(s, stem, name, inst=None, gain=0, pan=0., width=1., sends=None, dry=0, expr=None, dyn=20, bright=(1100, 13000), eqs=(), hum=.010, jit=5, seed=None, det=3, lv=None, echo=None):
        s.echo = echo
        s.lv = lv; s.off = bool(ONLY) and stem.name not in ONLY
        s.stem, s.pc, s.name = stem, stem.pc, name; s.inst = Inst(inst) if isinstance(inst, str) else inst
        s.gain, s.pan, s.width, s.sends, s.dry, s.expr, s.dyn, s.bright, s.eqs = gain, pan, width, sends or {stem.pc.space: -6}, dry, expr, dyn, bright, list(eqs)
        s.buf = np.zeros((2, s.pc.L), np.float32); s.r = rng((s.pc.name, stem.name, name, seed)); s.hum, s.jit, s.det = hum, jit, det; s.midi = []; s.active = False
        stem.tracks.append(s)
    def at(s, b): return s.pc.sec(b)
    def put(s, x, sec, g=1.0, loop=None):
        if s.off: return
        s.active = True; add(s.buf, (x*g).astype(np.float32), int(round(sec*SR)), s.pc.loop if loop is None else loop)
    def n(s, beat, dur, p, vel=80, **k):
        """single note, dur in beats"""
        p = M(p); t0 = s.at(beat); t1 = s.at(beat+dur); r = s.r
        s.midi.append((beat, dur, p, vel))
        if s.off: return
        v = float(np.clip(vel+r.normal(0, s.jit), 5, 127))
        x = s.inst.note(p, v, t1-t0, r=r, detune=r.normal(0, s.det)+k.get('cents', 0))
        if 'sw' in k: x = swell(x, k['sw'], t1-t0)
        s.put(x, t0+r.normal(0, s.hum)+k.get('late', 0), k.get('g', 1.0))
    def play(s, txt, beat=0., vel=80, art=1.0, tr=0, roll=0., **k):
        """polyphonic text"""
        for b, d, ps, v in parse(txt, beat):
            for i, p in enumerate(ps): s.n(b+i*roll, d*art, p+tr, (v or vel)*(1-.03*i))
        return beat+end(txt)
    def line(s, txt, beat=0., vel=80, tr=0, ov=.09, glide=True, fade=.07, skip=.05, vibd=None, vfn=None, sw=None, art=1.0):
        """monophonic legato line with cross-faded transitions and slight portamento"""
        N = txt if isinstance(txt, list) else parse(txt, beat); prev = None; r = s.r
        for i, (b, d, ps, v) in enumerate(N):
            p = ps[0]+tr; nxt = N[i+1] if i+1 < len(N) else None
            slur = nxt is not None and abs(nxt[0]-(b+d)) < .02 and nxt[2][0] != ps[0]
            t0, t1 = s.at(b), s.at(b+d); dur = t1-t0+(ov if slur else -.02); vv = v or (vfn(b) if vfn else vel)
            s.midi.append((b, d, p, vv))
            if s.off: continue
            vv = np.clip(vv+r.normal(0, s.jit*.6), 5, 127)
            leg = prev is not None
            gf = prev if (leg and glide and abs(prev-p) <= 5 and s.inst.vib) else None
            x = s.inst.note(p, vv, max(dur, .08)+(skip if leg else 0), glide_from=gf, r=r, detune=r.normal(0, s.det)).copy()
            if leg:
                k = int(skip*SR); x = x[:, k:]; f = int(fade*SR); x[:, :f] *= np.sin(np.linspace(0, np.pi/2, f))**1.5
            if slur:
                e = int((dur)*SR); f = int((ov+.03)*SR)
                if e < x.shape[1]: x[:, max(0, e-f):e] *= np.cos(np.linspace(0, np.pi/2, min(f, e))); x = x[:, :e]
            if sw: x = swell(x, sw, dur)
            s.put(x, t0+(0 if leg else r.normal(0, s.hum*.6))); prev = p if slur else None
    def hit(s, path, beat, g=0., pitch=0., cut=None, off=0., fade=None, sec=None):
        """one-shot sample; g dB, pitch semitones"""
        s.midi.append((beat, .25, 36, np.clip(100+g*3, 1, 127)))
        if s.off: return
        x = oneshot(path); x = x[:, int(off*SR):]
        if pitch: x = warp(x, np.full(int(x.shape[1]/2**(pitch/12))+8, 2**(pitch/12)))
        if cut: x = x[:, :int(cut*SR)].copy(); f = int((fade or min(.08, cut*.5))*SR); x[:, -f:] *= np.linspace(1, 0, f)[:x.shape[1]]**2
        t = (s.at(beat) if sec is None else sec)+s.r.normal(0, s.hum*.5)
        s.put(x, t, db(g+s.r.normal(0, .6)))
    def voice(s, beat, dur, p, vowel='o', vel=80, tr=0, **k):
        p = M(p)+tr; t0, t1 = s.at(beat), s.at(beat+dur); s.midi.append((beat, dur, p, vel)); k.setdefault('seed', len(s.midi))
        if s.off: return
        s.put(voice.sing(p, t1-t0, vowel, vel=vel, **k), t0-.4*k.get('att', .35))
    def choir(s, txt, beat=0., vowel='o', vel=80, tr=0, **k):
        N = parse(txt, beat) if isinstance(txt, str) else txt
        for b, d, ps, v in N:
            for p in ps: s.voice(b, d, p, vowel, v or vel, tr, **k)
    def render(s):
        x = s.buf.astype(np.float64); L = s.pc.L
        if s.expr is not None:
            t = np.arange(0, L+256, 256)/SR; b = s.pc.beat(t); e = curve(s.expr, b, s.pc.beats if s.pc.loop else None)
            E = np.interp(np.arange(L), np.arange(len(e))*256, e); x = x*db((E-1)*s.dyn)
            if s.bright:
                lo, hi = s.bright; fc = lo*(hi/lo)**E
                def f(z):
                    q = min(2048, L); fz = fc if z.shape[-1] == L else np.concatenate([fc[-(z.shape[-1]-L-q):], fc, fc[:q]]); return np.stack([svf_lp(z[0], fz, .72), svf_lp(z[1], fz, .72)])
                x = circ(f, x) if s.pc.loop else f(x)
        if 'choir' in s.name and not s.eqs: s.eqs = [('hp', 90, 0, 1), ('peak', 430, -3, .8), ('high', 2300, 4.5, .7)]
        if s.eqs: g = lambda z: eq(z, *s.eqs); x = circ(g, x) if s.pc.loop else g(x)
        m, sd = (x[0]+x[1])/2, (x[0]-x[1])/2*s.width; l, r_ = m+sd, m-sd; a = (s.pan+1)*np.pi/4
        x = np.stack([l*np.cos(a), r_*np.sin(a)])*np.sqrt(2) if s.pan else np.stack([l, r_])
        if s.echo:                       # tempo echoes: (beats, dB, pan)
            y = x.copy()
            for b, g, pn in s.echo:
                d = int(b*60/s.pc.bpm*SR); z = lp(np.roll(x, d, 1) if s.pc.loop else np.pad(x, ((0, 0), (d, 0)))[:, :L], 5200, 1)*db(g); a = (pn+1)*np.pi/4; m = z.mean(0)*1.41; y += np.stack([m*np.cos(a), m*np.sin(a)])
            x = y
        if s.lv is not None: x = x*db(s.lv-lufs(np.stack([x.mean(0)]*2)))
        return x*db(s.gain)
def swell(x, pts, dur):
    """per-note envelope: pts [(fraction of dur, gain)]"""
    t = np.arange(x.shape[1])/SR/max(dur, .02); f, g = zip(*pts); return x*np.interp(t, f, g).astype(np.float32)
def curve(pts, b, period=None):
    P = sorted(pts); bx = np.array([p[0] for p in P], float); v = np.array([p[1] for p in P], float)
    if period: bx = np.concatenate([[bx[-1]-period], bx, [bx[0]+period]]); v = np.concatenate([[v[-1]], v, [v[0]]])
    i = np.clip(np.searchsorted(bx, b, 'right')-1, 0, len(bx)-2); u = np.clip((b-bx[i])/np.maximum(bx[i+1]-bx[i], 1e-9), 0, 1)
    u = u*u*(3-2*u); return v[i]*(1-u)+v[i+1]*u
_OS = {}
def oneshot(path):
    if path not in _OS:
        x, sr = sf.read(path, always_2d=True, dtype='float32'); x = x.T
        if x.shape[0] == 1: x = np.repeat(x, 2, 0)
        if sr != SR:
            import soxr; x = soxr.resample(x.T, sr, SR).T
        pk = np.abs(x).max(); e = np.abs(x).max(0); on = max(0, int(np.argmax(e > pk*.05))-int(.002*SR)); x = x[:, on:]
        l = np.max(st_loud(x, .2, .02)) if x.shape[1] > .25*SR else -20
        _OS[path] = x*min(db(-18-l), .7/pk*1.0 if pk else 1)        # normalised one-shots
    return _OS[path]

class Stem:
    def __init__(s, pc, name, target=-18., **m): s.pc, s.name, s.target, s.m = pc, name, target, m; s.tracks = []; s.beds = []; s.off = bool(ONLY) and name not in ONLY; pc.stems.append(s)
    def track(s, name, inst=None, **k): return Track(s, name, inst, **k)
    def bed(s, x, gain=0, sends=None): s.beds.append((x, gain, sends or {}))
    def mix(s, solo=None):
        L = s.pc.L; out = np.zeros((2, L)); buses = {}; s.levels = {}
        for t in s.tracks:
            if not t.active or (solo and t.name not in solo): continue
            x = t.render(); s.levels[t.name] = lufs(np.stack([x.mean(0)]*2)); out += x*db(t.dry)
            for sp, g in t.sends.items(): buses[sp] = buses.get(sp, 0)+x*db(g)
            t.buf = np.zeros((2, 1)) if solo is None else t.buf
        for x, g, sd in s.beds:
            out += x*db(g)
            for sp, q in sd.items(): buses[sp] = buses.get(sp, 0)+x*db(q+g)
        for sp, x in buses.items(): w = fftconv(np.asarray(x), space(sp), s.pc.loop); lc = lambda z: hp(z, 115, 2); out += circ(lc, w) if s.pc.loop else lc(w)      # keep the room out of the sub
        if 'wow' in s.m:                 # periodic slow pitch drift, identical for partner stems
            t = np.arange(L)/L; d = np.zeros(L)
            for cents, cyc, ph in s.m['wow']: d += cents/1200*.6931*L/(2*np.pi*cyc)*(np.sin(2*np.pi*(cyc*t+ph))-np.sin(2*np.pi*ph))
            q = np.arange(L)+d; i = np.floor(q).astype(int); f = q-i; X = lambda k: out[:, (i+k) % L]; a, b, c, e = X(-1), X(0), X(1), X(2)
            out = b+.5*f*(c-a+f*(2*a-5*b+4*c-e+f*(3*(b-c)+e-a)))
        return out
class Piece:
    def __init__(s, name, seconds, beats, tempo=None, loop=True, space='cathedral', key='D minor'):
        """tempo: [(beat, relative speed)] shaped then normalised so `beats` last exactly `seconds`"""
        s.name, s.L, s.beats, s.loop, s.space, s.key = name, int(round(seconds*SR)), float(beats), loop, space, key; s.stems = []
        g = np.linspace(0, beats, int(beats*24)+1); v = curve(tempo, g, beats if loop else None) if tempo else np.ones_like(g)
        dt = np.diff(g)/((v[1:]+v[:-1])/2); T = np.concatenate([[0], np.cumsum(dt)]); k = seconds/T[-1]; s._g, s._T = g, T*k; s.bpm = 60*beats/seconds; s.tv = v/(k*1.0)*60
    def sec(s, b):
        q, r = divmod(b, s.beats) if s.loop else (0, b)
        if not s.loop and b > s.beats: return s._T[-1]+(b-s.beats)*60/s.bpm
        if not s.loop and b < 0: return b*60/s.bpm
        return float(np.interp(r, s._g, s._T)+q*s._T[-1])
    def beat(s, t): return np.interp(t, s._T, s._g)
    def stem(s, name, target=-18., **m): return Stem(s, name, target, **m)
    def midi(s, path):
        mf = mido.MidiFile(ticks_per_beat=480); tt = mido.MidiTrack(); mf.tracks.append(tt); last = 0
        for i in range(0, len(s._g)-1, 12):
            tk = int(s._g[i]*480); j = min(i+12, len(s._g)-1); us = int((s._T[j]-s._T[i])/(s._g[j]-s._g[i])*1e6)
            tt.append(mido.MetaMessage('set_tempo', tempo=us, time=tk-last)); last = tk
        ch = 0
        for st in s.stems:
            for t in st.tracks:
                if not t.midi: continue
                tr = mido.MidiTrack(); mf.tracks.append(tr); tr.append(mido.MetaMessage('track_name', name=f'{st.name}:{t.name}')); ev = []
                for b, d, p, v in t.midi:
                    p = int(np.clip(round(p), 0, 127)); b = max(b, 0); ev += [(int(b*480), 1, p, int(np.clip(v, 1, 127))), (int((b+d)*480)-1, 0, p, 0)]
                ev.sort(); last = 0
                for tk, on, p, v in ev: tk = max(tk, last); tr.append(mido.Message('note_on', channel=ch % 16, note=p, velocity=v if on else 0, time=tk-last)); last = tk
                ch += 1
        mf.save(path)
