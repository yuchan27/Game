"""Glue: assemble layer geometry, pose it, render+convert."""
import numpy as np, os
from r17_model import *; from r17_rig import *; import r17_post as post
G = build_all()
def cat(*names):
    v, f, m, p, b, bn = [], [], [], [], [], []; n = 0; po = 0
    for k in names:
        g = G[k]; V = np.concatenate(g.v); v.append(V); f += [tuple(i + n for i in q) for q in g.f]; m += g.mat; p += [q + po for q in g.part]; b += g.bias; bn += g.bone; n += len(V); po += g.np
    return dict(v=np.concatenate(v), f=f, mat=m, part=p, bias=b, bone=np.array(bn), np=po)
def with_cape(L):
    """append cape sheet + cowl (vertices supplied per frame)"""
    n = len(L['v']); F = [tuple(n + i for i in q) for k, q in enumerate(grid_faces(NV, NU, False)) if CMASK[k // (NU - 1), k % (NU - 1)] and CMASK[k // (NU - 1) + 1, k % (NU - 1) + 1]]
    L['ncape0'] = n; L['f'] = L['f'] + F; L['mat'] = L['mat'] + [CAPE] * len(F); L['part'] = L['part'] + [L['np'] + 1] * len(F); 
    fv = folds(); fb = .075 * (fv[:-1, :-1] + fv[1:, 1:]) / 2 / np.maximum(.35 + 2.1 * V_[:-1, None] ** .8, .3) * np.clip(V_[:-1, None] / .1, 0, 1)
    L['bias'] = L['bias'] + [fb[k // (NU - 1), k % (NU - 1)] for k in range((NV - 1) * (NU - 1)) if CMASK[k // (NU - 1), k % (NU - 1)] and CMASK[k // (NU - 1) + 1, k % (NU - 1) + 1]]; n += NV * NU
    for k, (V, Fc) in enumerate(cowl()):
        L['f'] = L['f'] + [tuple(n + i for i in q) for q in Fc]; L['mat'] = L['mat'] + [CAPE] * len(Fc); L['part'] = L['part'] + [L['np'] + 2 + k] * len(Fc); L['bias'] = L['bias'] + [.06 - .03 * k] * len(Fc); n += len(V)
    L['v'] = np.vstack([L['v'], np.zeros((n - len(L['v']), 3))]); return L
def pose_verts(L, M):
    V = np.zeros_like(L['v']); nb_ = len(L['bone'])
    for b in np.unique(L['bone']):
        k = np.nonzero(L['bone'] == b)[0]; V[k] = L['v'][k] @ M[b][:3, :3].T + M[b][:3, 3]
    return V
def cape_verts(L, V, P, cw, lift=LEGX):
    P = P + [0, 0, lift]; cw = [q + [0, 0, lift] for q in cw]
    n = L['ncape0']; V[n:n + NV * NU] = P.reshape(-1, 3); n += NV * NU
    for q in cw: V[n:n + len(q)] = q; n += len(q)
    return V
HOLDBONES = {'chest', 'head', 'shoL', 'shoR'}
def cape_layer():
    g = G['upper']; bn = np.array(g.bone); L = cat('upper'); keep = [i for i, q in enumerate(L['f']) if L['bone'][q[0]] in HOLDBONES]
    for k in ('f', 'mat', 'part', 'bias'): L[k] = [L[k][i] for i in keep]
    return with_cape(L)
def under(i): return (i % 32) <= 16            # cape drawn beneath the body for viewer-facing + pure side views

def full_layer(): return with_cape(cat('legs', 'upper', 'blade'))
_SIM = {}
def full_verts(L, cid, i, n):
    if cid not in _SIM: _SIM[cid] = cape_sim(cid, n, *FULL_DUR[cid])
    P, C = _SIM[cid][i]; M = bones(clip_pose(cid, i, n), f'{cid}{i}')
    return cape_verts(L, pose_verts(L, M), P, [q[0] @ C[:3, :3].T + C[:3, 3] for q in cowl()], 0), M
