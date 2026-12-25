"""Builds SFZ maps (tuned, onset-trimmed, looped) from raw CC0 sample folders, for sfizz."""
import numpy as np, soundfile as sf, re, os, glob, json, sys
from concurrent.futures import ProcessPoolExecutor
from dsp import SR, lp, hp
NN = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def note(s):
    m = re.match(r'([A-Ga-g])([#b]?)(-?\d)$', s)
    return NN[m[1].upper()]+{'#':1,'b':-1,'':0}[m[2]]+12*(int(m[3])+1)
VEL = {'ppp':1,'pp':2,'p':3,'mp':4,'mf':5,'f':6,'ff':7,'fff':8,'soft':2,'med':4,'loud':6}
NOTE = re.compile(r'(?:^|[_\-\. ])([A-G][#b]?-?\d)(?=$|[_\-\. ])')

def f0(x, sr, guess):
    """fundamental near midi `guess` (tries octaves): returns midi float, confidence"""
    n = len(x); best = None
    a = int(min(.25*sr, n*.2)); seg = x[a:a+int(1.0*sr)]
    if len(seg) < sr*.12: seg = x[:int(sr)]
    seg = seg-seg.mean(); seg = seg*np.hanning(len(seg)); N = 1 << int(np.ceil(np.log2(len(seg)*4)))
    S = np.abs(np.fft.rfft(seg, N)); fr = np.fft.rfftfreq(N, 1/sr)
    def score(m):
        f = 440*2**((m-69)/12); tot = 0
        for h, w in zip(range(1, 9), [1, .9, .8, .6, .5, .4, .3, .3]):
            c = f*h
            if c > sr*.45: break
            i = np.searchsorted(fr, [c*2**(-8/1200), c*2**(8/1200)]); tot += w*np.sqrt(S[i[0]:i[1]+1].max())
        return tot
    res = {}
    for o in (-24, -12, 0, 12, 24):
        g = guess+o
        if g < 14 or g > 110: continue
        ms = g+np.arange(-70, 71, 2)/100; s = [score(m) for m in ms]; i = int(np.argmax(s)); res[o] = (s[i], ms[i])
    return res

def analyse(a):
    path, m, loop = a
    x, sr = sf.read(path, always_2d=True, dtype='float32'); mono = x.mean(1)
    if np.sqrt((mono**2).mean()) < .3*np.sqrt((x**2).mean()): mono = x[:, 0]
    pk = np.abs(mono).max()+1e-9
    e = np.convolve(np.abs(mono), np.ones(64)/64, 'same'); on = int(np.argmax(e > pk*.04)); on = max(0, on-int(.004*sr))
    d = dict(path=path, m=m, on=on, n=len(mono), sr=sr, pk=float(pk))
    body = mono[on+int(.1*sr):on+int(1.6*sr)]; body = body if len(body) > 100 else mono
    d['rms'] = float(np.sqrt((body**2).mean()+1e-12))
    if m is not None:
        r = f0(mono[on:], sr, m); d['res'] = {k: (float(v[0]), float(v[1])) for k, v in r.items()}
    if loop:
        n = len(mono); y = mono; env = np.sqrt(np.convolve(y**2, np.ones(sr//10)/(sr//10), 'same'))
        pkv = np.percentile(env, 90); ok = np.where(env > .45*pkv)[0]; a0, b0 = ok[0], ok[-1]
        ls = int(a0+(b0-a0)*.30); w = int(.12*sr); xf = .35
        ds = 4; yy = y[::ds]; W = w//ds; ref = yy[ls//ds:ls//ds+W]; best = (-9, 0)
        lo, hi = int(a0+(b0-a0)*.72), int(b0-w-.05*sr)
        if hi-lo > w and ls > xf*sr:
            rn = np.sqrt((ref**2).sum())+1e-9
            cc = np.correlate(yy[lo//ds:hi//ds+W], ref, 'valid'); en = np.convolve(yy[lo//ds:hi//ds+W]**2, np.ones(W), 'valid')
            q = cc/(np.sqrt(np.abs(en[:len(cc)]))*rn+1e-9); i = int(np.argmax(q)); le = lo//ds*ds+i*ds
            # refine at full rate
            r2 = y[ls:ls+w]; c = [(float((y[le+k:le+k+w]*r2).sum()), k) for k in range(-6, 7)]; le += max(c)[1]
            d['loop'] = (ls, le-1, xf, float(q[i]))
    return d

def build(name, files, out, loop=False, rel=.3, octave=None, tune=True, vels=None, mode='pitched', extra='', keyspan=None, level=True, pat=None):
    """files: list of paths. Groups by note / velocity / rr."""
    P = []
    for f in sorted(files):
        b = os.path.splitext(os.path.basename(f))[0]
        m = None
        if mode == 'pitched':
            q = (pat or NOTE).findall(b)
            if not q: continue
            m = note(q[0])
        v = re.search(r'_(?:v|vl|dyn)(\d)(?=_|$)', b); v = int(v[1]) if v else None
        if v is None:
            z = re.search(r'[_\- ](ppp|pp|p|mp|mf|fff|ff|f)(?=\d|_|$)', b); v = VEL[z[1]] if z else 1
        P.append((f, m, v))
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(analyse, [(f, m, loop) for f, m, _ in P]))
    if mode == 'pitched' and octave is None:   # vote octave offset
        tot = {}
        for d in R:
            b = max(v[0] for v in d['res'].values())
            for k, v in d['res'].items(): tot[k] = tot.get(k, 0)+v[0]/b*(1 if k == 0 else .97)
        octave = max(tot, key=lambda k: tot[k]); 
    L = ['<control>', '<global>', f'ampeg_release={rel}', 'amp_veltrack=70', extra]
    vs = sorted({v for *_, v in P}); info = []
    lev = {}
    for v in vs: lev[v] = np.median([d['rms'] for d, p in zip(R, P) if p[2] == v])
    for v in vs:
        notes = {}
        for (f, m, vv), d in zip(P, R):
            if vv == v: notes.setdefault(m, []).append(d)
        ks = sorted(notes, key=lambda z: z or 0); i = vs.index(v)
        bounds = vels or [int(round(127*((j)/len(vs))**.9)) for j in range(len(vs)+1)]
        lov, hiv = bounds[i]+(1 if i else 1), bounds[i+1]
        for j, m in enumerate(ks):
            g = notes[m]
            if mode == 'pitched':
                c = m+octave
                lo = 0 if j == 0 else (ks[j-1]+m)//2+1+octave
                hi = 127 if j == len(ks)-1 else (m+ks[j+1])//2+octave
                if keyspan: lo = max(lo, c-keyspan); hi = min(hi, c+keyspan)
            else: c = lo = hi = 60
            for r, d in enumerate(g):
                s = f"<region> sample={os.path.abspath(d['path'])} lokey={lo} hikey={hi} pitch_keycenter={c} lovel={lov} hivel={hiv} offset={d['on']}"
                if len(g) > 1: s += f' seq_length={len(g)} seq_position={r+1}'
                if mode == 'pitched' and tune and octave in d['res']:
                    dev = (d['res'][octave][1]-c)*100
                    if abs(dev) <= 65: s += f' tune={-int(round(dev))}'; info.append(dev)
                if level:   # even out note-to-note level gently (60%)
                    vol = np.clip(-20*np.log10(d['rms']/lev[v])*.6, -7, 7); s += f' volume={vol:.2f}'
                if 'loop' in d: s += f" loop_mode=loop_continuous loop_start={d['loop'][0]} loop_end={d['loop'][1]} loop_crossfade={d['loop'][2]}"
                else: s += ' loop_mode=' + ('no_loop' if mode == 'pitched' else 'one_shot')
                L.append(s)
    os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'w').write('\n'.join(L)+'\n')
    ks = sorted({p[1]+octave for p in P}) if mode == 'pitched' else []
    lq = [d['loop'][3] for d in R if 'loop' in d]
    print(f"{name:22s} files={len(P):3d} vl={len(vs)} oct={octave} range={ks[:1]}..{ks[-1:]} tune med={np.median(info) if info else 0:+.0f} spread={np.std(info) if info else 0:.0f} len={np.median([d['n']/d['sr'] for d in R]):.1f}s loops={len(lq)} q={np.median(lq) if lq else 0:.2f}")
