"""analysis 'listening': spectrogram + loudness + band balance picture and numbers"""
import numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, scipy.signal as sg
from dsp import *
def logspec(x, n=4096, hop=1024):
    m = x.mean(0) if x.ndim == 2 else x; f, t, S = sg.stft(m, SR, nperseg=n, noverlap=n-hop, boundary=None); return f, t, 20*np.log10(np.abs(S)+1e-7)
def show(items, path, fmax=12000, w=16):
    k = len(items); fig, ax = plt.subplots(2*k, 1, figsize=(w, 4.2*k), gridspec_kw=dict(height_ratios=[4, 1]*k), squeeze=False); ax = ax[:, 0]
    for i, (nm, x) in enumerate(items):
        n = 8192 if x.shape[1] > 20*SR else 2048; f, t, S = logspec(x, n, max(256, x.shape[1]//1600)); S -= S.max()
        ax[2*i].pcolormesh(t, f, S, vmin=-75, vmax=0, cmap='magma', shading='auto', rasterized=True); ax[2*i].set_yscale('log'); ax[2*i].set_ylim(30, fmax); ax[2*i].set_title(nm, fontsize=9); ax[2*i].set_yticks([50,100,200,500,1000,2000,5000,10000]); ax[2*i].set_yticklabels(['50','100','200','500','1k','2k','5k','10k'])
        l = st_loud(x, min(3, x.shape[1]/SR/6), min(1, x.shape[1]/SR/60)); ax[2*i+1].plot(np.linspace(0, x.shape[1]/SR, len(l)), l); ax[2*i+1].set_ylim(max(l.max()-30, -60), l.max()+2); ax[2*i+1].set_xlim(0, x.shape[1]/SR); ax[2*i+1].grid()
    plt.tight_layout(); plt.savefig(path, dpi=70); plt.close()
BANDS = [(30,80),(80,160),(160,320),(320,640),(640,1280),(1280,2560),(2560,5120),(5120,10240),(10240,18000)]
def balance(x):
    m = x if x.ndim == 2 else x[None]; f, P = sg.welch(m, SR, nperseg=8192); P = P.sum(0); T = P.sum()
    return ' '.join(f'{10*np.log10(P[(f>=a)&(f<b)].sum()/T+1e-12):.0f}' for a, b in BANDS)
def stats(nm, x):
    l = st_loud(x, 3, 1) if x.shape[1] > 4*SR else np.array([lufs(x)]); g = l[l > l.max()-35]; c = np.corrcoef(x[0], x[1])[0, 1] if x.shape[0] == 2 else 1
    return f'{nm:18s} {x.shape[1]/SR:6.1f}s LUFS {lufs(x):6.1f} TP {true_peak(x):5.1f} LRA~{np.percentile(g,95)-np.percentile(g,10):4.1f} st[{l.min():.0f},{l.max():.0f}] corr {c:.2f} bands {balance(x)}'
