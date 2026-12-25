"""Icon camera: 128x128 tile, three-quarter view, light from the upper left (same shading as the sprites)."""
import numpy as np, os, sys
from math import pi, sin, cos, radians
from r17_model import *
from r17_render import Stage, RIGHT, UPV, BACK
import r17_post as post
CAM = np.stack([RIGHT, UPV, BACK], 1)
def view(yaw=0, tilt=0, roll=0, base='side'):
    """object -> camera frame. side: X right, Z up, seen from -Y; flat: X right, Y up, seen from +Z; front: Y right, Z up, seen from +X"""
    B = {'side': [[1, 0, 0], [0, 0, 1], [0, -1, 0]], 'flat': [[1, 0, 0], [0, 1, 0], [0, 0, 1]], 'front': [[0, 1, 0], [0, 0, 1], [1, 0, 0]]}[base]
    return rot('z', radians(roll)) @ rot('x', radians(tilt)) @ rot('y', radians(yaw)) @ np.array(B, float)
def icon(st, L, R, size=128, fill=.85, ss=6, maxscale=9.):
    P = L['v'] @ R.T; lo, hi = P[:, :2].min(0), P[:, :2].max(0); k = min((size * fill - 2) / max(hi - lo), maxscale); c = (lo + hi) / 2
    P[:, :2] -= c; P[:, 2] -= P[:, 2].mean(); st.load(P @ CAM.T, L['f'], L['mat'], L['part'], L['bias'])
    r = st.shoot(P @ CAM.T, [0], k, ss)[0]; im, x, y = post.cell(r, min(k, 3.), ss); out = np.zeros((size, size, 4), 'u1')
    h, w = im.shape; X = (size - w) // 2; Y = (size - h) // 2; out[Y:Y + h, X:X + w] = post.PALA[im]; return out
