# ambience has no musical downbeat: rotate each bed so that the loop point falls where the codec join is smoothest
import sys, soundfile as sf, numpy as np, oggloop
from deliver import *
i = sys.argv[1]; x = sf.read(W+i+'.wav')[0].T; best = None
for k in range(8):
    y = np.roll(x, -k*int(6.37*SR), 1); g, v = oggloop.encode(y, W+i+'.t.ogg')
    if best is None or v < best[0]: best = (v, k, y)
    if v <= 0: break
os.remove(W+i+'.t.ogg'); sf.write(W+i+'.wav', best[2].T, SR, subtype='FLOAT'); print(i, best[:2])
