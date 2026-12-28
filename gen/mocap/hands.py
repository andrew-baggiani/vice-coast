"""Hands at rest: fingers curled the way they hang when nobody thinks about them."""
import numpy as np
from retarget import *
FN = BONES[NC + 2:] # thumb_01_l ... pinky_03_r
def info(who='cal'):
    J = rest(who); g = lambda b: J[BI[b]]; o = {}
    for s in 'lr':
        d = un(g('middle_01_' + s) - g('hand_' + s)); k = g('index_01_' + s) - g('pinky_01_' + s); n = un(np.cross(d, k)); n = n if n @ [-1 if s == 'l' else 1, 0, 0] > 0 else -n; o[s] = (d, un(k - d * (k @ d)), n)
        for f in ('thumb', 'index', 'middle', 'ring', 'pinky'):
            a, b, c = (g(f'{f}_0{i}_{s}') for i in (1, 2, 3)); u, v = un(b - a), un(c - b); print(who, s, f, 'dir', np.round([u @ d, u @ o[s][1], u @ n], 2), 'bend', np.round(np.degrees(np.arccos(np.clip(u @ v, -1, 1))), 1), 'to palm', np.round(np.degrees(np.arcsin(v @ n) - np.arcsin(u @ n)), 1))
    return o
def pose(curl, close=(0, 0, 0, 0), thumb=((0, 0, 0), (0, 0, 0), (0, 0, 0)), who='cal'):
    """curl: per finger (knuckle, middle, tip) in degrees; close: sideways towards the middle finger; thumb: per joint (across the palm, towards the fingers, roll)"""
    J = rest(who); g = lambda b: J[BI[b]]; Q = {}
    for s in 'lr':
        d = un(g('middle_01_' + s) - g('hand_' + s)); k = g('index_01_' + s) - g('pinky_01_' + s); k = un(k - d * (k @ d)); n = un(np.cross(d, k)); n = n if n @ [-1 if s == 'l' else 1, 0, 0] > 0 else -n
        for i, f in enumerate(('index', 'middle', 'ring', 'pinky')):
            p = [g(f'{f}_0{j}_{s}') for j in (1, 2, 3)]; u = un(p[1] - p[0]); v = un(p[2] - p[1]); ax = un(np.cross(u * .25 + d * .75, n)) # knuckles bend side by side
            for j in range(3): R = aa(ax, np.radians(curl[i][j])); R = R @ aa(n, np.radians(close[i] * (1 if s == 'l' else -1))) if j == 0 else R; Q[f'{f}_0{j + 1}_{s}'] = m2q(R[None])[0]
        for j in range(3):
            a, b, c = thumb[j]; Q[f'thumb_0{j + 1}_{s}'] = m2q((aa(np.cross(d, n), np.radians(a)) @ aa(np.cross(k, d), np.radians(b)) @ aa(d, np.radians(c if s == 'l' else -c)))[None])[0]
    return [float(round(x, 4)) for b in FN for x in Q[b]]
if __name__ == '__main__': info('cal'); info('miko')
