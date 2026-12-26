"""MakeHuman (CC0) data access: base body, shape targets, fitted clothes/hair, rig, weights, face shapes.
Paths point at the unpacked npm package `ara3d-data`, the MPFB2 checkout and the `anny` wheel (face units)."""
import gzip, json, struct, re, os, itertools
import numpy as np
SRC = os.environ.get('HUMAN_SRC', '/home/claude/src')
ARA = SRC + '/ara/package/assets/'; MPFB = SRC + '/mpfb2/src/mpfb/data/'; FACE = os.environ.get('FACE_SRC', '/tmp/pipdl/a/anny/data/faceunits01/targets/faceunits/')
T = {'Uint32Array': '<u4', 'Uint16Array': '<u2', 'Uint8Array': 'u1', 'Float32Array': '<f4', 'Int16Array': '<i2'}
def pack(path):
    b = gzip.decompress(open(path, 'rb').read()); n = struct.unpack('<I', b[4:8])[0]; h = json.loads(b[8:8 + n]); o0 = 8 + n; o0 += (-o0) % 4
    out = {}
    for a in h['arrays']: out[a['name']] = np.frombuffer(b, T[a['type']], a['length'], o0 + a['offset'])
    return h['meta'], out
_m, BASE = pack(ARA + 'base.pack'); BP = BASE['positions'].reshape(-1, 3).astype(np.float64); BF = BASE['faceVerts'].reshape(-1, 4).astype(int); BFU = BASE['faceUVs'].reshape(-1, 4).astype(int); BUV = BASE['uvs'].reshape(-1, 2)
_tm, _ta = pack(ARA + 'targets.pack'); TG = _tm['targets']
def target(name):
    o, n, s = TG[name]; a = _ta; sl = slice(o, o + n)
    f = lambda k: (np.cumsum(a[k + 'lo'][sl].astype(np.int64) | (a[k + 'hi'][sl].astype(np.int64) << 8)) & 0xffff ^ 0x8000) - 0x8000 # stored as 16 bit differences
    idx = np.cumsum(a['idx'][sl].astype(np.int64))
    return idx, np.stack([f('x'), f('y'), f('z')], 1) * s
VG = json.load(open(MPFB + 'mesh_metadata/basemesh_vertex_groups.json'))
def group(n): return np.concatenate([np.arange(a, b + 1) for a, b in VG[n]])
RIG = json.load(open(MPFB + 'rigs/standard/rig.game_engine.json')); _w = json.load(open(MPFB + 'rigs/standard/weights.game_engine.json'))['weights']
CAT = json.load(open(ARA + 'catalog.json'))
def tri(v, lo, hi): # MakeHuman style three way split of a 0..1 slider
    a = max(0, v * 2 - 1); b = max(0, 1 - v * 2); return {hi: a, lo: b, 'average' + hi[3:]: 1 - a - b}
def body(gender=1., age=.5, muscle=.5, weight=.5, height=.5, prop=.7, race=(0, 0, 1), cup=.5, firm=.5, detail=None):
    P = BP.copy(); G = {'male': gender, 'female': 1 - gender}
    if age < .5: young = max(0, (age - .1875) * 3.2); child = max(0, min(1, 5.333 * age) - young); A = {'young': young, 'child': child, 'old': 0}
    else: old = age * 2 - 1; A = {'old': old, 'young': 1 - old, 'child': 0}
    M = tri(muscle, 'minmuscle', 'maxmuscle'); W = tri(weight, 'minweight', 'maxweight'); H = tri(height, 'minheight', 'maxheight'); Pr = {'idealproportions': max(0, prop * 2 - 1), 'uncommonproportions': max(0, 1 - prop * 2)}
    s = sum(race); R = dict(zip(('african', 'asian', 'caucasian'), [r / s for r in race]))
    add = lambda n, w: _apply(P, n, w)
    for g, a in itertools.product(G, A):
        for r in R: add(f'macrodetails/{r}-{g}-{a}', G[g] * A[a] * R[r])
        for m, w in itertools.product(M, W):
            k = G[g] * A[a] * M[m] * W[w]; add(f'macrodetails/universal-{g}-{a}-{m}-{w}', k)
            for h in ('minheight', 'maxheight'): add(f'macrodetails/height/{g}-{a}-{m}-{w}-{h}', k * H[h])
            for p in Pr: add(f'macrodetails/proportions/{g}-{a}-{m}-{w}-{p}', k * Pr[p])
            if g == 'female' and a != 'child':
                C = tri(cup, 'mincup', 'maxcup'); F = tri(firm, 'minfirmness', 'maxfirmness')
                for c, f in itertools.product(C, F): add(f'breast/{g}-{a}-{m}-{w}-{c}-{f}', k * C[c] * F[f])
    for n, w in (detail or {}).items(): two(P, n, w)
    return P
def _apply(P, n, w):
    if abs(w) < 1e-4 or n not in TG: return
    i, d = target(n)
    if len(i): P[i] += d * w
PAIRS = [('decr', 'incr'), ('down', 'up'), ('in', 'out'), ('backward', 'forward'), ('concave', 'convex'), ('compress', 'uncompress')]
def two(P, n, w): # signed slider name such as 'eyes/eye-scale' (both sides) or 'nose/nose-hump'
    c, k = n.split('/'); names = [k] if not (c + '/l-' + k + '-incr' in TG or c + '/l-' + k + '-up' in TG or c + '/l-' + k + '-out' in TG or c + '/l-' + k + '-convex' in TG) else ['l-' + k, 'r-' + k]
    for m in names:
        if c + '/' + m in TG: _apply(P, c + '/' + m, w); continue
        for a, b in PAIRS:
            if c + '/' + m + '-' + b in TG: _apply(P, c + '/' + m + '-' + (b if w > 0 else a), abs(w)); break
        else: raise KeyError(n)
class Proxy:
    def __init__(s, file):
        s.meta, a = pack(ARA + file); s.ref = a['refs'].reshape(-1, 3).astype(int); s.w = a['weights'].reshape(-1, 3).astype(float); s.off = a['offsets'].reshape(-1, 3).astype(float); s.uv = a['uvs'].reshape(-1, 2); s.hide = a['deleteVerts'].astype(int)
        s.f, s.fu = [], []; o = 0
        for n in map(int, a['faceSizes']): s.f.append(a['faceVerts'][o:o + n]); s.fu.append(a['faceUVs'][o:o + n]); o += 4 if len(a['faceVerts']) == 4 * len(a['faceSizes']) else n
        s.mat = s.meta.get('material', {})
    def fit(s, P):
        sc = [abs(P[q[0]][i] - P[q[1]][i]) / q[2] if q else 1. for i, q in enumerate(s.meta['scale'] or [None] * 3)]
        return (P[s.ref] * s.w[..., None]).sum(1) + s.off * sc
JO = {}
def joints(P): # head positions of the game rig, metres, plus the eye centres
    J = {}
    for n, b in RIG['bones'].items() if 'bones' in RIG else RIG.items():
        h = b['head']; st = h['strategy']
        if st == 'CUBE': J[n] = P[group(h['cube_name'])].mean(0)
        elif st == 'VERTEX': J[n] = P[h['vertex_index']]
        elif st == 'MEAN': J[n] = P[h['vertex_indices']].mean(0)
        else: raise ValueError(st)
    for s in 'lr': J['eye_' + s] = P[group(f'joint-{s}-eye')].mean(0)
    return J
def weights():
    names = [n for n in _w if _w[n]]; W = np.zeros((len(BP), len(names)));
    for j, n in enumerate(names):
        for i, w in _w[n]: W[i, j] = w
    return names, W
def faceunit(n):
    out = np.zeros_like(BP)
    for l in open(FACE + n + '.target'):
        if l[0] == '#' or not l.strip(): continue
        q = l.split(); out[int(q[0])] = [float(x) for x in q[1:4]]
    return out
def sst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def toon(P, head=1.1, eyes=1., hands=1.05, feet=1.05, neck=1.0):
    """Gentle caricature on top of the anatomy: every vertex (helpers and joints too) moves by position, so clothes and bones follow."""
    P = P.copy(); J = joints(P); n = J['neck_01']; h = J['head']; y0 = n[1] + .15; y1 = h[1] + .25
    w = sst(y0, y1, P[:, 1]) * (np.abs(P[:, 0]) < 1.6); c = np.array([0, h[1] - .1, h[2] + .2]); s = 1 + (head - 1) * w[:, None]; Q = c + (P - c) * s; P = np.where(w[:, None] > 0, Q, P)
    for k, sc in (('hand_', hands), ('foot_', feet)):
        for sd in 'lr':
            j = J[k + sd]; e = J[('lowerarm_' if k == 'hand_' else 'calf_') + sd]; ax = (j - e) / np.linalg.norm(j - e); t = (P - j) @ ax; near = np.linalg.norm(P - j, axis=1) < 3.2; side = np.sign(j[0]) * P[:, 0] > .3
            if k == 'hand_': w = sst(-.25, .25, t) * near * side
            else: w = sst(j[1] + .6, j[1] - .1, P[:, 1]) * side * (P[:, 1] < j[1] + .7)
            P += (P - j) * ((sc - 1) * w)[:, None]
    return P
