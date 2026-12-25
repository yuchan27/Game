"""independent checks on the DELIVERED files (decoded), not on the masters"""
import json, sys, numpy as np, soundfile as sf, pyloudnorm as pl, subprocess, os
from concurrent.futures import ProcessPoolExecutor
from dsp import *
from catalog import C, REG
O = '../out/'
D = {i['id']: i for i in json.load(open(O+'music.json'))['items']}
def rd(i): return sf.read(O+D[i]['file'], always_2d=True)[0].T
def pair(ids):
    X = [rd(i) for i in ids]; n = {x.shape[1] for x in X}; r = {}
    if len(ids) == 2:
        for f in (.25, .5, .75): m = X[0]*np.cos(f*np.pi/2)+X[1]*np.sin(f*np.pi/2); r[f] = (round(lufs(m), 1), round(true_peak(m), 1))
        r['both=1'] = (round(lufs(X[0]+X[1]), 1), round(true_peak(X[0]+X[1]), 1))
    else: r['0+1'] = (round(lufs(X[0]+X[1]), 1), round(true_peak(X[0]+X[1]), 1)); m = X[0]+X[1]+X[2]; r['0+1+2'] = (round(lufs(m), 1), round(true_peak(m), 1))
    return ids, n, r
def rep(i):
    """self-similarity: highest chroma+onset correlation with itself at 4..32 s lags (1 = literal loop)"""
    x = rd(i).mean(0); import scipy.signal as sg; f, t, S = sg.stft(x, SR, nperseg=8192, noverlap=8192-4410); S = np.log1p(200*np.abs(S)); b = [(f >= a) & (f < a*2**(1/6)) for a in 80*2**(np.arange(36)/6)]; M = np.stack([S[k].mean(0) for k in b if k.any()]); M = M-M.mean(1, keepdims=True); M /= M.std(1, keepdims=True)+1e-9; T = M.shape[1]
    v = [(float((M*np.roll(M, l, 1)).mean()), l/10) for l in range(40, min(320, T//2))]; return i, max(v)
def f2(i): x = rd(i); return i, pl.Meter(SR).integrated_loudness(x.T) if x.shape[0] == 2 and x.shape[1] > SR else None, int((np.abs(x) >= .999).sum()), float(np.abs(x.mean(1)).max())
if __name__ == '__main__':
    miss = [i for i in C if i not in D]; print('files', len(D), 'missing', miss)
    with ProcessPoolExecutor(4) as ex:
        for ids, n, r in ex.map(pair, [[k+'_explore', k+'_combat'] for k in REG]+[['boss_1', 'boss_2'], ['village_0', 'village_1', 'village_2']]): print(ids[0], 'equal' if len(n) == 1 else 'LENGTH MISMATCH', n, r)
        L = [i for i in D if D[i]['file'].endswith('ogg')]
        for i, l, c, dc in ex.map(f2, L): 
            if abs(l-D[i]['lufs']) > .15 or c or dc > 1e-3: print('level/clip/dc', i, l, D[i]['lufs'], c, dc)
        print('self-similarity (max r @ lag s):', ', '.join(f'{i} {a:.2f}@{b}' for i, (a, b) in ex.map(rep, [i for i in L if not i.startswith('amb')])))
