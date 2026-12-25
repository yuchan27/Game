"""Harmony helpers: chord parsing, dynamic-programming voice leading, suspensions/passing tones."""
import re, itertools, numpy as np
from perf import M
PC = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
Q = {'':[0,4,7],'m':[0,3,7],'5':[0,7],'sus4':[0,5,7],'sus2':[0,2,7],'m7':[0,3,7,10],'maj7':[0,4,7,11],'7':[0,4,7,10],'dim':[0,3,6],'m7b5':[0,3,6,10],
     'add9':[0,2,4,7],'madd9':[0,2,3,7],'m9':[0,2,3,7,10],'m6':[0,3,7,9],'6':[0,4,7,9],'aug':[0,4,8],'mM7':[0,3,7,11],'7sus4':[0,5,7,10],'b5':[0,4,6],'dim7':[0,3,6,9],'maj9':[0,2,4,7,11],'q':[0,5,10]}
def pc(s): return (PC[s[0]]+s.count('#')-s[1:].count('b')) % 12
def chord(sym):
    m = re.match(r'([A-G][#b]?)([^/]*)(?:/([A-G][#b]?))?$', sym); r = pc(m[1]); pcs = [(r+i) % 12 for i in Q[m[2]]]
    return pcs, (pc(m[3]) if m[3] else r), r, Q[m[2]]
def prog(txt, beat=0.):
    out = []
    for w in txt.replace('|', ' ').split():
        s, d = w.rsplit(':', 1); d = float(eval(d)); out.append((beat, d, s)); beat += d
    return out
def lead(pr, ranges, sop=None, close=True):
    """ranges bottom->top; voice 0 takes the bass note. returns list of voices, each [(beat,dur,[p],None)].
    sop: optional {index: midi} forcing the top voice."""
    nv = len(ranges); cand = []
    for i, (b, d, s) in enumerate(pr):
        pcs, bass, root, q = chord(s); opts = []
        for v, (lo, hi) in enumerate(ranges):
            a = [p for p in range(int(M(lo)), int(M(hi))+1) if (p % 12 == bass if v == 0 else p % 12 in pcs)]
            if v == nv-1 and sop and i in sop: a = [int(M(sop[i]))]
            opts.append(a)
        C = []
        for c in itertools.product(*opts):
            if any(c[k+1] <= c[k] for k in range(nv-1)): continue
            if any(c[k+1]-c[k] > (12 if k else 19) for k in range(nv-1)): continue
            have = {p % 12 for p in c}; third = [(root+x) % 12 for x in q if x in (3, 4, 2, 5)]
            cost = 0
            if third and not have & set(third): cost += 14
            if len(q) > 3 and (root+q[-1]) % 12 not in have: cost += 5
            if root not in have: cost += 6
            for t in third: cost += 3*max(0, sum(p % 12 == t for p in c)-1)
            if c[1]-c[0] < 5 and c[0] < 50: cost += 6
            cost += .05*sum(abs(c[k]-(M(ranges[k][0])+M(ranges[k][1]))/2) for k in range(nv))
            C.append((cost, c))
        C.sort(); cand.append(C[:160]); assert C, s
    best = [[(c, None) for c, _ in cand[0]]]
    for i in range(1, len(pr)):
        row = []
        A = np.array([c for _, c in cand[i-1]]); base = np.array([x[0] for x in best[-1]])
        for cost, c in cand[i]:
            mv = np.abs(A-np.array(c)); t = base+(mv*np.array([.4]+[1.]*(nv-1))+(mv > 5)*3+(mv > 8)*6).sum(1)
            for x in range(nv):
                for y in range(x+1, nv):
                    iv = (c[y]-c[x]) % 12
                    if iv in (0, 7): t = t+(((A[:, y]-A[:, x]) % 12 == iv) & (A[:, x] != c[x]) & ((c[y]-A[:, y])*(c[x]-A[:, x]) > 0))*7
            j = int(np.argmin(t)); row.append((t[j]+cost, j))
        best.append(row)
    k = int(np.argmin([x[0] for x in best[-1]])); path = []
    for i in range(len(pr)-1, -1, -1): path.append(cand[i][k][1]); k = best[i][k][1]
    path.reverse(); return [[(pr[i][0], pr[i][1], [float(path[i][v])], None) for i in range(len(pr))] for v in range(nv)]
def tie(v, mx=12):
    """merge repeated notes"""
    out = []
    for b, d, p, x in v:
        if out and out[-1][2] == p and abs(out[-1][0]+out[-1][1]-b) < 1e-6 and out[-1][1]+d <= mx: out[-1] = (out[-1][0], out[-1][1]+d, p, x)
        else: out.append((b, d, p, x))
    return out
def flow(v, scale, rnd, sus=.6, pas=.6):
    """add suspensions on falling steps and passing notes through thirds"""
    S = {(pc(x)) for x in scale.split()}; out = []
    for i, (b, d, p, x) in enumerate(v):
        prev = v[i-1][2][0] if i else None; nx = v[i+1][2][0] if i+1 < len(v) else None; p0 = p[0]; s0, l = b, d
        if prev and 1 <= prev-p0 <= 2 and d >= 3 and rnd.random() < sus:
            h = 1. if d < 6 else 2.; out.append((b, h, [prev], x)); s0 += h; l -= h
        if nx and 3 <= abs(nx-p0) <= 4 and l >= 2 and rnd.random() < pas:
            mids = [q for q in range(int(min(p0, nx))+1, int(max(p0, nx))) if q % 12 in S]
            if mids: h = min(1., l/2); out += [(s0, l-h, [p0], x), (s0+l-h, h, [float(mids[len(mids)//2])], x)]; continue
        out.append((s0, l, [p0], x))
    return tie(out, 16)
