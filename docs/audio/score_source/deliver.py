"""encode masters -> delivery files, verify decoded length/seam/level, write music.json"""
import sys, os, json, subprocess, glob, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
from dsp import *; from catalog import C
B = '../'; W = B+'wav/'; O = B+'out/'
def seam(x):
    """third-difference step at the join vs 99th percentile of its own neighbourhood (dB); <= ~6 dB is indistinguishable from the signal"""
    y = np.concatenate([x[:, -SR:], x[:, :SR]], 1).mean(0); d = np.abs(np.diff(y, 3)); n = np.concatenate([d[SR-3000:SR-10], d[SR+10:SR+3000]])
    k = 20*np.log10(d[SR-4:SR+2].max()+1e-9); return float(k), float(k-20*np.log10(np.percentile(n, 99)+1e-9))
def one(i):
    c = C[i]; src = W+i+'.wav'
    if not os.path.exists(src): return None
    ogg = c['folder'] in ('music', 'ambience'); dst = f"{O}{c['folder']}/{i}.{'ogg' if ogg else 'wav'}"; x = sf.read(src, always_2d=True)[0].T
    if not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
        if ogg:
            if c['loop']:
                import oggloop; r_ = oggloop.encode(x, dst)
            else:
              t = src+'.tmp24.wav'; r = np.random.default_rng(1); sf.write(t, x.T, SR, subtype='PCM_24')
              subprocess.run(['oggenc', '-Q', '-q', '6', t, '-o', dst], check=True); os.remove(t)
        else:
            r = np.random.default_rng(1); d = (r.random(x.shape)-r.random(x.shape))/32768 if c['folder'] == 'stingers' else 0; sf.write(dst, np.clip(x+d, -1, 1).T, SR, subtype='PCM_16')
    y, sr = sf.read(dst, always_2d=True); y = y.T; assert sr == SR
    j = {}
    base = i
    for q in (i, i.rsplit('_', 1)[0]):
        if os.path.exists(W+q+'.json'): j = json.load(open(W+q+'.json')); break
    r = dict(id=i, file=f"{c['folder']}/{os.path.basename(dst)}", title=c['title'], samples=y.shape[1], seconds=round(y.shape[1]/SR, 3), channels=y.shape[0], tempo_bpm=j.get('bpm'), key=j.get('key'), beats=j.get('beats'), loop=c['loop'], stem_partners=c['partner'], lufs=round(lufs(y if y.shape[0] == 2 else np.repeat(y, 2, 0)/np.sqrt(2)), 1), true_peak_dbtp=round(true_peak(y), 1), bytes=os.path.getsize(dst))
    if c['folder'] == 'sfx': r.update(tempo_bpm=None, key=None)
    if c['loop']: a, b = seam(y); r['seam_step_db'] = round(a, 1); r['seam_vs_signal_db'] = round(b, 1)
    r['src_samples'] = x.shape[1]; return r
if __name__ == '__main__':
    with ProcessPoolExecutor(4) as ex: R = [r for r in ex.map(one, C) if r]
    D = {r['id']: r for r in R}; bad = 0
    for r in R:
        w = []
        if r['samples'] != r.pop('src_samples'): w.append('LENGTH CHANGED')
        for p in r['stem_partners']:
            if p in D and D[p]['samples'] != r['samples']: w.append('PARTNER LENGTH '+p)
        if r['true_peak_dbtp'] > -1: w.append('TP')
        if r['loop'] and r['seam_vs_signal_db'] > 6 and r['seam_step_db'] > -70: w.append('SEAM?')
        if r['bytes'] > 4e6: w.append('SIZE')
        if r['file'].startswith(('music', 'ambience')) or w: print(f"{r['id']:20s} {r['samples']:9d} {r['lufs']:6.1f} TP {r['true_peak_dbtp']:5.1f} seam {r.get('seam_step_db')} ({r.get('seam_vs_signal_db')}) {r['bytes']/1e6:.2f}MB {' '.join(w)}")
        bad += len(w)
    json.dump(dict(game='涸井騎士', format='OGG Vorbis q6 44.1 kHz stereo (music, ambience); WAV 44.1 kHz 16-bit (stingers stereo, sfx mono)', note='stem_partners share identical sample counts, tempo map and key; start them on the same frame and cross-fade by volume', items=R), open(O+'music.json', 'w'), ensure_ascii=False, indent=1)
    print(len(R), 'of', len(C), 'warnings', bad, 'missing', [i for i in C if i not in D][:60] if len(R) > 90 else len(C)-len(R))
