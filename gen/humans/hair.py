"""Generated hair: curved cards grown from the scalp (curls, afro, locs, beards), caps, glasses and jewellery."""
import numpy as np, mh, paint
from pieces import Mesh, BI, SWB, SHAPES, BONES, tris, MORPHS
norm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
T_, U_ = tris(mh.BF, mh.BFU, mh.BUV)
def scalp(): # 0..1 per base vertex from the painted hairline
    a = paint.gray(paint._sk('skin_young_african_male.jpg')); b = paint.gray(paint._sk('skin_young_african_male_bare.jpg')); m = np.clip((paint.blur(b, 6) - paint.blur(a, 6)) / .06, 0, 1); m[:, :1250] = 0; o = np.zeros(len(mh.BP)); u = U_.reshape(-1, 2); i = T_.reshape(-1); px = np.clip((u[:, 0] * 2048).astype(int), 0, 2047); py = np.clip(((1 - u[:, 1]) * 2048).astype(int), 0, 2047); o[i] = m[py, px]; return o
SC = None
def region(name):
    global SC
    if name == 'scalp':
        if SC is None: SC = scalp()
        return SC
    f = paint.field(name); o = np.zeros(len(mh.BP)); u = U_.reshape(-1, 2); i = T_.reshape(-1); o[i] = f[np.clip(((1 - u[:, 1]) * 2048).astype(int), 0, 2047), np.clip((u[:, 0] * 2048).astype(int), 0, 2047)]; return o
class Scalp:
    def __init__(s, B): s.B = B; s.P = B.P; m = Mesh(B.P, T_, U_, SWB, SHAPES); s.N = m.normals(); s.c = (B.J['eye_l'] + B.J['eye_r']) / 2 + np.array([0, .35, -.75]); s.top = B.P[:13380, 1].max(); s.eye = B.J['eye_l'][1]
    def roots(s, reg, n, seed=0, cond=None, mind=.0):
        r = np.random.default_rng(seed); w = region(reg)[T_].min(1); 
        if cond is not None: w = w * cond(s.P[T_].mean(1))
        a, b, c = (s.P[T_[:, k]] for k in range(3)); ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * np.where(w > .25, w, 0); t = r.choice(len(T_), n * 4, p=ar / ar.sum()); u = r.random((n * 4, 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; q = a[t] + (b - a)[t] * u[:, :1] + (c - a)[t] * u[:, 1:]; N = norm(s.N[T_[t]].mean(1)); keep = []
        for i in range(len(q)):
            if len(keep) >= n: break
            if mind and keep and (np.linalg.norm(q[keep] - q[i], axis=1) < mind).any(): continue
            keep.append(i)
        return q[keep], N[keep], T_[t[keep], 0]
def cards(S, roots, length, width, direction, gravity=.2, segs=4, seed=0, lift=.02, uvcol=lambda r: 0, cols=4, curl=0., weight=None, round_=.75, taper=.8, cross=False):
    P, N, B = roots; r = np.random.default_rng(seed); V, F, U, SW, MD, NR, AO = [], [], [], [], [], [], []; nv = 0
    for i in range(len(P)):
        p, n, b = P[i], N[i], B[i]; L = length(p, r) if callable(length) else length
        if L <= .02: continue
        W = (width(p, r) if callable(width) else width) * r.uniform(.85, 1.15); d = norm(direction(p, n, r)); col = uvcol(r); u0, u1 = col / cols, (col + 1) / cols
        if r.random() < .5: u0, u1 = u1, u0
        for x in range(2 if cross else 1):
            q = p - n * lift; e = d.copy(); sd = norm(np.cross(e, norm(r.normal(size=3) * .5 + n * (0 if x == 0 else 1) + np.array([.01, .02, .03])))); sd = sd if x == 0 else norm(np.cross(e, sd)); pts = []
            for k in range(segs + 1):
                t = k / segs; w = W * (1 - (1 - taper) * t) * (.75 + .25 * min(1, t * 4)); pts.append((q.copy(), sd.copy(), w, t)); q = q + e * L / segs; e = norm(e + np.array([0, -1., 0]) * gravity / segs * (1 + t) + r.normal(size=3) * curl / segs)
            for q, sd_, w, t in pts:
                for sg, u in ((-1, u0), (1, u1)): V.append(q + sd_ * w * sg * .5); U.append((u, 1 - t)); SW.append(SWB[b] if weight is None else weight(q)); MD.append(SHAPES[b]); AO.append(.42 + .58 * t ** .7)
            for k in range(segs): a = nv + k * 2; F += [(a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
            nv += 2 * (segs + 1)
    V = np.array(V); F = np.array(F); U = np.array(U); m = Mesh(V, F, U[F], np.array(SW), np.array(MD), 'hair'); m.ao = np.array(AO); m.round = round_; m.centre = S.c; return m
def atlas(kinds, seed=1): # four strand variants side by side, full UV square
    return np.hstack([paint.strands(k, 256, 512, seed + i) for i, k in enumerate(kinds)])
def tube(path, rad, sides=6, sw=None, uv=(1, 1), caps=True): # path (n,3), rad scalar/array
    n = len(path); rad = np.broadcast_to(rad, n); t = norm(np.gradient(path, axis=0)); a = norm(np.cross(t[0], [.3, .9, .1])); V, U = [], []
    for i in range(n):
        a = norm(a - t[i] * (a @ t[i])); b = np.cross(t[i], a)
        for k in range(sides + 1): th = k / sides * 2 * np.pi; V.append(path[i] + (a * np.cos(th) + b * np.sin(th)) * rad[i]); U.append((k / sides * uv[0], i / (n - 1) * uv[1]))
    F = [];
    for i in range(n - 1):
        for k in range(sides): q = i * (sides + 1) + k; F += [(q, q + 1, q + sides + 1), (q + 1, q + sides + 2, q + sides + 1)]
    V = np.array(V); F = np.array(F); U = np.array(U); W = np.zeros((len(V), len(BONES))); W[:, BI['head']] = 1; return Mesh(V, F, U[F], W if sw is None else np.array([sw(v) for v in V]), None, 'hair')
def bone(*n): w = np.zeros(len(BONES)); w[[BI[x] for x in n]] = 1 / len(n); return lambda p: w
def shell(B, cond, off, smooth=8, kind='cloth', part=0): # offset copy of body skin, used for caps and beanies
    m = Mesh(B.P, T_, U_, SWB, SHAPES, kind, part).sub(cond(B.P[T_].mean(1))); N = m.normals(); V = m.V + N * off; E = np.vstack([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]])
    k, cnt = np.unique(np.sort(E, 1), axis=0, return_counts=True); bd = np.unique(k[cnt == 1]); fx = np.zeros(len(V), bool); fx[bd] = True
    for _ in range(smooth):
        A = np.zeros_like(V); c = np.zeros(len(V)); np.add.at(A, k[:, 0], V[k[:, 1]]); np.add.at(A, k[:, 1], V[k[:, 0]]); np.add.at(c, k[:, 0], 1); np.add.at(c, k[:, 1], 1); q = A / np.maximum(c, 1)[:, None]; V = np.where(fx[:, None], V, V * .4 + q * .6)
    m.V = V; m.MD = None; W = np.zeros((len(V), len(BONES))); W[:, BI['head']] = 1; m.SW = W; return m
def solid(verts, faces, part=0, kind='metal', w=None): # flat helper for props; planar UVs
    V = np.array(verts, float); F = []
    for f in faces: F += [(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)]
    F = np.array(F); U = (V[:, :2] - V[:, :2].min(0)) / np.maximum(np.ptp(V[:, :2], axis=0), 1e-6); W = np.zeros((len(V), len(BONES))); W[:] = w if w is not None else bone('head')(0); return Mesh(V, F, U[F], W, None, kind, part)
def grid(fn, nu, nv, part=0, kind='metal', w=None, wrap=False): # parametric surface fn(u,v)->xyz
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); V = np.array([fn(a, b) for a, b in zip(u.ravel(), v.ravel())]); F = []; s = nu + 1
    for j in range(nv):
        for i in range(nu): q = j * s + i; F += [(q, q + 1, q + s), (q + 1, q + s + 1, q + s)]
    F = np.array(F); U = np.stack([u.ravel(), v.ravel()], 1); W = np.zeros((len(V), len(BONES))); W[:] = w if w is not None else bone('head')(0); return Mesh(V, F, U[F], W, None, kind, part)
