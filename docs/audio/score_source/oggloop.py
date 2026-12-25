"""Gapless Vorbis loops: encode tail+loop+head, then cut on packet boundaries so that sample 0 is already
overlap-added with the true loop neighbour. Output is an ordinary Ogg Vorbis stream of exactly L samples."""
import struct, subprocess, os, tempfile, numpy as np, soundfile as sf
SR = 44100
def _crc_table():
    T = []
    for i in range(256):
        r = i << 24
        for _ in range(8): r = ((r << 1) ^ 0x04c11db7) & 0xffffffff if r & 0x80000000 else (r << 1) & 0xffffffff
        T.append(r)
    return T
_T = _crc_table()
def crc(b):
    c = 0
    for x in b: c = ((c << 8) & 0xffffffff) ^ _T[((c >> 24) ^ x) & 255]
    return c
def packets(d):
    out, cur, i = [], b'', 0
    while i < len(d):
        assert d[i:i+4] == b'OggS'; n = d[i+26]; seg = d[i+27:i+27+n]; j = i+27+n
        for s in seg:
            cur += d[j:j+s]; j += s
            if s < 255: out.append(cur); cur = b''
        i = j
    return out
def page(pk, gran, serial, seq, flags):
    seg = b''.join(bytes([255]*(len(p)//255)+[len(p) % 255]) for p in pk); assert len(seg) <= 255
    h = b'OggS\0'+bytes([flags])+struct.pack('<qIII', gran, serial, seq, 0)+bytes([len(seg)])+seg; b = bytearray(h+b''.join(pk)); b[22:26] = struct.pack('<I', crc(b)); return bytes(b)
def _enc(w, q):
    t = tempfile.mkdtemp(); sf.write(t+'/a.wav', w.T, SR, subtype='PCM_24'); subprocess.run(['oggenc', '-Q', '-q', str(q), '--serial', '7', t+'/a.wav', '-o', t+'/a.ogg'], check=True)
    pk = packets(open(t+'/a.ogg', 'rb').read()); [os.remove(t+'/'+f) for f in os.listdir(t)]; os.rmdir(t); hd, au = pk[:3], pk[3:]
    e = hd[0][28]; bs = (1 << (e & 15), 1 << (e >> 4)); sz = [bs[(p[0] >> 1) & 1] for p in au]; pos = [0]
    for a, b in zip(sz, sz[1:]): pos.append(pos[-1]+a//4+b//4)
    return hd, au, pos
def encode(x, dst, q=6):
    """x (2, L) float, periodic"""
    L = x.shape[1]; H = 8192
    def pre(P, d):        # a discarded click d samples before the loop start steers the encoder's block grid; it never reaches the kept packets (support >= P-1024)
        y = x[:, -P:].copy()
        if d: y[:, P-d:P-d+64] += .6*np.sin(np.arange(64)*1.9)
        return y
    def step(f):       # third-difference at the join against its own neighbourhood, dB
        y = sf.read(f)[0].T; z = np.concatenate([y[:, -4000:], y[:, :4000]], 1).mean(0); e = np.abs(np.diff(z, 3)); n = np.concatenate([e[1000:3990], e[4010:7000]])
        a = 20*np.log10(e[3996:4002].max()+1e-9); return a-20*np.log10(np.percentile(n, 99)+1e-9) if a > -76 else -99
    best = None; good = 0; Q0 = q
    for q in [Q0+k*.2 for k in range(11)]:      # the join always sits on a packet boundary, so vary the quantiser a little instead
      for P, d in [(1024*40+o, 0) for o in (0, 64)]+[(1024*40+o, 2304+64*j) for j in range(140) for o in (0, 64)]:
          if P not in _enc(np.concatenate([pre(P, d), x[:, :30000]], 1), q)[2]: continue
          good += 1; f = dst+f'.c{good}'; _cut(x, pre(P, d), P, f, q, H); v = step(f)      # the codec error differs per block grid: keep the smoothest join
          if best is None or v < best[0]:
              if best: os.remove(best[1])
              best = (v, f)
          else: os.remove(f)
          break
      if best and best[0] <= 0: break
    if best is None: raise RuntimeError('no packet boundary')
    os.replace(best[1], dst); return good, round(best[0], 1)
def _cut(x, pr, P, dst, q, H):
    L = x.shape[1]; hd, au, pos = _enc(np.concatenate([pr, x, x[:, :H]], 1), q); assert P in pos
    k = pos.index(P); m = next(i for i, p in enumerate(pos) if p >= P+L); au, pos = au[k:m+1], [p-P for p in pos[k:m+1]]
    # headers: page 0 = id; comment+setup laced over following pages
    out = [page([hd[0]], 0, 7, 0, 2)]; body = hd[1:]; seq = 1
    lac = [(s, p) for p in body for s in ([255]*(len(p)//255)+[len(p) % 255])]; raw = b''.join(body); i = o = 0; cont = 0
    while i < len(lac):
        c = lac[i:i+255]; n = sum(s for s, _ in c); h = b'OggS\0'+bytes([cont])+struct.pack('<qIII', 0 if c[-1][0] < 255 else -1, 7, seq, 0)+bytes([len(c)])+bytes(s for s, _ in c); b = bytearray(h+raw[o:o+n]); b[22:26] = struct.pack('<I', crc(b)); out.append(bytes(b)); o += n; i += 255; seq += 1; cont = 1 if c[-1][0] == 255 else 0
    cur, seg = [], 0
    for i, p in enumerate(au):
        s = len(p)//255+1
        if cur and (seg+s > 255 or sum(map(len, cur)) > 4096): out.append(page(cur, pos[i-1], 7, seq, 0)); seq += 1; cur, seg = [], 0
        cur.append(p); seg += s
    out.append(page(cur, L, 7, seq, 4)); open(dst, 'wb').write(b''.join(out)); return
