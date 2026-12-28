"""Garment and body pieces as triangle meshes that carry skin weights and face shapes, with tailoring operations (cut, hem, offset)."""
import numpy as np, mh
BONES = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'head'] + [b + s for s in ('_l', '_r') for b in ('clavicle', 'upperarm', 'lowerarm', 'hand')] + [b + s for s in ('_l', '_r') for b in ('thigh', 'calf', 'foot', 'ball')] + ['eye_l', 'eye_r'] + [f'{f}_0{i}_{s}' for s in 'lr' for f in ('thumb', 'index', 'middle', 'ring', 'pinky') for i in (1, 2, 3)]
BI = {b: i for i, b in enumerate(BONES)}
_n, _W = mh.weights(); SWB = np.zeros((len(mh.BP), len(BONES)))
for j, n in enumerate(_n): SWB[:, BI[n]] = _W[:, j]
SWB[SWB.sum(1) == 0, BI['spine_03']] = 1; SWB /= SWB.sum(1, keepdims=True)
_f = lambda *a: sum(mh.faceunit(n) * k for n, k in a); LR = lambda n, k=1.: ((n + 'Left', k), (n + 'Right', k))
MORPHS = ['blink', 'jaw', 'smile', 'frown', 'browUp', 'browDown', 'oo', 'ee', 'press', 'teeth', 'squint', 'wide', 'sneer']
SHAPES = np.stack([_f(*LR('eyeBlink')), _f(('jawOpen', 1)), _f(*LR('mouthSmile'), *LR('cheekSquint', .6), *LR('mouthDimple', .4)), _f(*LR('mouthFrown'), ('mouthShrugLower', .4)), _f(('browInnerUp', 1), *LR('browOuterUp', .8)), _f(*LR('browDown')), _f(('mouthFunnel', .7), ('mouthPucker', .6)), _f(*LR('mouthStretch', .7), *LR('mouthSmile', .25)), _f(*LR('mouthPress'), ('mouthRollLower', .4), ('mouthRollUpper', .4)), _f(*LR('mouthUpperUp', .8), *LR('mouthLowerDown', .9)), _f(*LR('eyeSquint'), *LR('cheekSquint', .5)), _f(*LR('eyeWide')), _f(*LR('noseSneer'))], 1)
_p = mh.BP; _c = np.exp(-((_p[:, 1] - 6.614) / .085) ** 2) * np.clip(1 - (_p[:, 0] / .22) ** 2, 0, 1) * (_p[:, 2] > 1.30) * (SHAPES[:, 1, 1] > -.13) * (np.arange(len(_p)) < 13380) # the upper lip: it rises a little when the jaw drops, so the upper teeth show
for _k, _y in ((1, .055), (2, .012)): SHAPES[:, _k, 1] += _y * _c
SHAPES[:, 1, 2] += .008 * _c
class Mesh:
    def __init__(s, V, F, UV, SW, MD=None, kind='cloth', part=0, tex=None):
        s.V, s.F, s.UV, s.SW, s.MD, s.kind, s.tex = np.asarray(V, float), np.asarray(F, int).reshape(-1, 3), np.asarray(UV, float).reshape(-1, 3, 2), SW, MD, kind, tex; s.part = np.full(len(s.F), part) if np.isscalar(part) else np.asarray(part); s.tag = ''
    def sub(s, m): # keep faces by mask, drop unused vertices
        r = Mesh(s.V, s.F[m], s.UV[m], s.SW, s.MD, s.kind, s.part[m], s.tex); r.tag = s.tag; return r.compact()
    def compact(s):
        u, i = np.unique(s.F, return_inverse=True); s.V, s.SW, s.F = s.V[u], s.SW[u], i.reshape(-1, 3); s.MD = s.MD[u] if s.MD is not None else None
        if hasattr(s, 'edge'): s.edge = s.edge[u]
        return s
    def normals(s): # smooth across UV seams because vertices are still shared here
        N = np.zeros_like(s.V); a, b, c = (s.V[s.F[:, k]] for k in range(3)); n = np.cross(b - a, c - a)
        for k in range(3): np.add.at(N, s.F[:, k], n)
        return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    def cut(s, d, hem=.0, thick=.05): # keep where d >= 0 (d per vertex); clean straight edges, optional folded hem
        d = np.where(np.abs(d) < 1e-5, 1e-5, d); k = d[s.F] > 0; n = k.sum(1); keep = n == 3; F = [s.F[keep]]; UV = [s.UV[keep]]; P = [s.part[keep]]; nv = len(s.V); new = {}; A = []; B = []; T = []
        def ed(a, b):
            q = (a, b) if a < b else (b, a)
            if q not in new: new[q] = nv + len(A); A.append(q[0]); B.append(q[1]); T.append(d[q[0]] / (d[q[0]] - d[q[1]]))
            return new[q]
        f2, u2, p2 = [], [], []
        for t in np.where((n == 1) | (n == 2))[0]:
            f = s.F[t]; u = s.UV[t]; o = []; ou = []
            for i in range(3):
                a, b = f[i], f[(i + 1) % 3]; ua, ub = u[i], u[(i + 1) % 3]
                if d[a] > 0: o.append(a); ou.append(ua)
                if (d[a] > 0) != (d[b] > 0): o.append(ed(a, b)); w = d[a] / (d[a] - d[b]); ou.append(ua + (ub - ua) * w)
            for i in range(1, len(o) - 1): f2.append((o[0], o[i], o[i + 1])); u2.append((ou[0], ou[i], ou[i + 1])); p2.append(s.part[t])
        if f2: F.append(np.array(f2)); UV.append(np.array(u2)); P.append(np.array(p2))
        r = Mesh(s.V, np.concatenate(F), np.concatenate(UV), s.SW, s.MD, s.kind, np.concatenate(P), s.tex); r.tag = s.tag
        if A:
            A, B, T = np.array(A), np.array(B), np.array(T)[:, None]; r.V = np.vstack([s.V, s.V[A] * (1 - T) + s.V[B] * T]); r.SW = np.vstack([s.SW, s.SW[A] * (1 - T) + s.SW[B] * T])
            if s.MD is not None: r.MD = np.concatenate([s.MD, s.MD[A] * (1 - T[..., None]) + s.MD[B] * T[..., None]])
            r.edge = np.r_[np.zeros(nv, bool), np.ones(len(A), bool)]
            if hem: r._hem(hem, thick)
        return r.compact()
    def _hem(s, w, t): # fold the cut edge inwards so it has thickness
        E = {}
        for f, u, p in zip(s.F, s.UV, s.part):
            for i in range(3):
                a, b = f[i], f[(i + 1) % 3]
                if s.edge[a] and s.edge[b]: E[(a, b)] = (u[i], u[(i + 1) % 3], p)
        E = {k: v for k, v in E.items() if (k[1], k[0]) not in E}
        if not E: return
        N = s.normals(); ids = np.unique(np.array(list(E))); m = {a: len(s.V) + i for i, a in enumerate(ids)}; c = np.zeros_like(s.V); cnt = np.zeros(len(s.V))
        for f in s.F: # inward direction along the surface = towards the interior of adjacent faces
            for i in range(3):
                if s.edge[f[i]]: c[f[i]] += s.V[f].mean(0) - s.V[f[i]]; cnt[f[i]] += 1
        g = c[ids]; g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); q = s.V[ids] + g * w - N[ids] * t
        s.V = np.vstack([s.V, q]); s.SW = np.vstack([s.SW, s.SW[ids]]); s.MD = np.concatenate([s.MD, s.MD[ids]]) if s.MD is not None else None; s.edge = np.r_[s.edge, np.zeros(len(ids), bool)]
        F, U, P = [], [], []
        for (a, b), (ua, ub, p) in E.items(): F += [(b, a, m[a]), (b, m[a], m[b])]; U += [(ub, ua, ua), (ub, ua, ub)]; P += [p, p]
        s.F = np.vstack([s.F, F]); s.UV = np.concatenate([s.UV, np.array(U)]); s.part = np.r_[s.part, P]
    def push(s, k, axis=None): # move along normals, k scalar or per vertex
        s.V = s.V + s.normals() * (k if np.isscalar(k) else np.asarray(k)[:, None]); return s
    def comps(s, uv=False): # connected component per face, by position or by UV island
        key = s.F if not uv else np.unique(np.round(s.UV.reshape(-1, 2), 5), axis=0, return_inverse=True)[1].reshape(-1, 3); par = np.arange(key.max() + 1)
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for a, b, c in key: ra, rb, rc = find(a), find(b), find(c); par[rb] = ra; par[find(c)] = ra
        return np.unique([find(a) for a in key[:, 0]], return_inverse=True)[1]
def tris(F, FU, UV):
    T, U = [], []
    for f, u in zip(F, FU):
        f = list(map(int, f)); u = list(map(int, u))
        for i in range(1, len(f) - 1):
            if len({f[0], f[i], f[i + 1]}) == 3: T.append((f[0], f[i], f[i + 1])); U.append((UV[u[0]], UV[u[i]], UV[u[i + 1]]))
    return np.array(T), np.array(U)
def merge(ms):
    o = 0; F = []
    for m in ms: F.append(m.F + o); o += len(m.V)
    M = [m.MD if m.MD is not None else np.zeros((len(m.V), len(MORPHS), 3)) for m in ms]
    r = Mesh(np.vstack([m.V for m in ms]), np.vstack(F), np.concatenate([m.UV for m in ms]), np.vstack([m.SW for m in ms]), np.concatenate(M), ms[0].kind, np.concatenate([m.part for m in ms]), ms[0].tex); r.tag = ms[0].tag; return r
class Body: # a shaped body plus everything worn on it
    def __init__(s, P): s.P = P; s.J = mh.joints(P); s.hide = np.zeros(len(P), bool)
    def wear(s, file, kind='cloth', part=0, hide=True, **k):
        p = mh.Proxy(file); V = p.fit(s.P); w = p.w[..., None]; F, U = tris(p.f, p.fu, p.uv); m = Mesh(V, F, U, (SWB[p.ref] * w).sum(1), (SHAPES[p.ref] * w[..., None]).sum(1), kind, part, **k)
        if hide: s.hide[p.hide] = True
        return m
    def skin(s, keep=None):
        keep = keep if keep is not None else ~s.hide; f = [i for i, q in enumerate(mh.BF) if keep[q].all()]; q = mh.BF[f]; F, U = tris(q, mh.BFU[f], mh.BUV); return Mesh(s.P, F, U, SWB, SHAPES, 'skin').compact()
    def along(s, V, a, b): # 0 at joint a, 1 at joint b
        A, B = s.J[a], s.J[b]; d = B - A; return (V - A) @ d / (d @ d)
