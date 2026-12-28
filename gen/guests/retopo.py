"""a light clean mesh out of a heavy one: one closed skin wrapped round it, few triangles, more of them where people look"""
from load import *
import cv2, bake, scipy.sparse as sp
from scipy.spatial import cKDTree
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); un = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
class Warp: # stretches space round a few places and can undo it: whatever gets bigger is given more triangles
    def __init__(w, spots): # (centre, how much, full within, gone beyond)
        w.s = []; r = np.linspace(0, 3, 6001)
        for c, f, a, b in spots: m = 1 + (f - 1) * (1 - sst(a, b, r)); w.s.append((np.asarray(c, float), r, np.r_[0, np.cumsum((m[1:] + m[:-1]) / 2) * (r[1] - r[0])]))
    def _go(w, P, c, x, y): d = P - c; r = np.linalg.norm(d, axis=1); return c + d * (np.interp(r, x, y) / np.maximum(r, 1e-9))[:, None]
    def __call__(w, P):
        for c, r, R in w.s: P = w._go(P, c, r, R)
        return P
    def back(w, P):
        for c, r, R in w.s[::-1]: P = w._go(P, c, R, r)
        return P
def stretch(J, face, f=2.3, h=1.7): # the later centres have to be where the earlier steps moved them
    L = [(face, f, .09, .24)]; W = Warp(L)
    for s in 'lr': c = (J['hand_' + s] + J['middle_02_' + s]) / 2; L.append((W(c[None])[0], h, .07, .18)); W = Warp(L)
    return W
def simplify(V, N, T, n, k=.10, err=1.): return bake.simp(np.ascontiguousarray(T.reshape(-1), np.uint32), np.ascontiguousarray(V, np.float32), np.ascontiguousarray((N * k).astype(np.float32)), np.ones(3, np.float32) * .12, n * 3, err).reshape(-1, 3)
def compact(T): u, i = np.unique(T, return_inverse=True); return u, i.reshape(-1, 3)
def pieces(T, n): # connected pieces, by corner
    from scipy.sparse.csgraph import connected_components as cc
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]]); return cc(sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]
def surface(V, T, step, seed=0): # points all over the surface, about one per step squared: place, triangle, weights
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; k = np.maximum(1, np.ceil(ar / step ** 2 * 1.6)).astype(int); t = np.repeat(np.arange(len(T)), k); r = np.random.default_rng(seed); u = r.random((len(t), 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; w = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1); w[np.r_[0, np.cumsum(k)[:-1]]] = 1 / 3; return (V[T[t]] * w[..., None]).sum(1), t, w
def hull(V, T, h): # the outside of whatever this is, as one closed clean surface: what air can reach through gaps wider than about two cells
    from scipy import ndimage as nd; from skimage.measure import marching_cubes
    lo = V.min(0) - 6 * h; n = np.ceil((V.max(0) + 6 * h - lo) / h).astype(int); S, t, w = surface(V, T, h * .45); W = np.zeros(n, bool); W[tuple(((S - lo) / h).astype(int).T)] = True
    I = np.argwhere(nd.binary_dilation(W, iterations=1)); tr = cKDTree(S); d, _ = tr.query(lo + (I + .5) * h, workers=2); W[:] = False; W[tuple(I[d < h * .87].T)] = True
    L, _ = nd.label(~W); F = nd.gaussian_filter((L != L[0, 0, 0]).astype(np.float32), .9); X, Tm, _, _ = marching_cubes(F, .5); return lo + (X + .5) * h, Tm[:, ::-1].astype(int), S, t, w, tr
def graph(T, n): e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); G = sp.csr_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)); G = (G > 0).astype(float); return sp.diags(1 / np.maximum(np.asarray(G.sum(1)).ravel(), 1)) @ G
def vnormals(V, T): f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, k], f) for k in range(3)]; return un(N)
def shrink(X, T, S, SN, tr, h, it=6): # laid onto the real surface along its own normals; where it only spans a gap it stays
    G = graph(T, len(X)); X = X.copy()
    for k in range(it):
        N = vnormals(X, T); d, i = tr.query(X, k=6, workers=2); c = d + np.where((SN[i] * N[:, None]).sum(-1) < .35, h * 3, 0); o = np.argsort(c, 1)[:, :3]; r = np.arange(len(X))[:, None]; c = c[r, o]; i = i[r, o]; w = np.exp(-(c / (h * .6)) ** 2) + 1e-9; w /= w.sum(1, keepdims=True); off = (((S[i] - X[:, None]) * SN[i]).sum(-1) * w).sum(1); near = np.clip(1.9 - c[:, 0] / (h * 1.3), 0, 1); L = G @ X - X; Ln = (L * N).sum(1, keepdims=True) * N
        X = X + N * (np.clip(off, -2 * h, 2 * h) * near * .85)[:, None] + (L - Ln) * .5 + Ln * (.30 if k < it - 2 else .10)
    return X
def seen(V, T, rays=140): # share of the directions in front of a triangle from which it can be seen
    from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    c = V[T].mean(1); n = un(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])); S = rs.EmbreeScene(); TriangleMesh(S, V[T].astype(np.float32)); k = np.arange(rays) + .5; ph = np.arccos(1 - 2 * k / rays); th = np.pi * (1 + 5 ** .5) * k; D = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1); o = np.zeros(len(T)); m = np.zeros(len(T))
    for d in D: f = n @ d > .10; o[f] += S.run((c[f] + n[f] * 1e-3).astype(np.float32), np.tile(d, (f.sum(), 1)).astype(np.float32)) < 0; m[f] += 1
    return o / np.maximum(m, 1)
def loops(T): # the open edges, joined up into rings
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]).astype(np.int64); m = int(e.max()) + 1; k = e[:, 0] * m + e[:, 1]; o = e[~np.isin(k, e[:, 1] * m + e[:, 0])]; nx = {}; [nx.setdefault(int(a), []).append(int(b)) for a, b in o]; R = []
    while nx:
        a = next(iter(nx)); path = [a]; at = {a: 0}
        while True:
            q = nx.get(path[-1])
            if not q: break
            b = q.pop(); 
            if not q: del nx[path[-1]]
            if b in at: R.append(path[at[b]:]); [at.pop(v) for v in path[at[b] + 1:]]; path = path[:at[b] + 1]
            else: at[b] = len(path); path.append(b)
        if path[-1] in nx and not nx[path[-1]]: del nx[path[-1]]
    return [r for r in R if len(r) > 2]
def mend(X, T, big=60): # closes small holes, each with a point in its middle
    R = [r for r in loops(T) if len(r) <= big]; nv = []; nt = []; n = len(X)
    for r in R:
        if len(r) == 3: nt.append([r[2], r[1], r[0]]); continue
        nv.append(X[r].mean(0)); c = n + len(nv) - 1; nt += [[r[(i + 1) % len(r)], r[i], c] for i in range(len(r))]
    return (np.vstack([X, nv]) if nv else X), (np.vstack([T, nt]) if nt else T), len(R)
def knit(X, T): # making a mesh lighter leaves fins, doubled triangles and edges where three meet: gone, so that every edge joins two
    for _ in range(8):
        n = len(T); q = np.sort(T, 1); par = ((T[:, 0] < T[:, 1]).astype(int) + (T[:, 1] < T[:, 2]) + (T[:, 2] < T[:, 0]) == 2) * 2 - 1; _, inv = np.unique(q, axis=0, return_inverse=True); inv = inv.reshape(-1); net = np.bincount(inv, par); first = {}; keep = np.zeros(n, bool)
        for i in np.argsort(inv, kind='stable'):
            g = inv[i]
            if net[g] and par[i] == np.sign(net[g]) and g not in first: first[g] = 1; keep[i] = True
        T = T[keep]; ar = np.linalg.norm(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]), axis=1); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); t = np.tile(np.arange(len(T)), 3); m = int(T.max()) + 1; k = e[:, 0].astype(np.int64) * m + e[:, 1]; o = np.lexsort((-ar[t], k)); d = np.r_[False, k[o][1:] == k[o][:-1]]; drop = np.unique(t[o][d]) # the biggest of those that run along an edge the same way stays
        if not len(drop) and len(T) == n: break
        T = np.delete(T, drop, 0)
    return T
def untangle(X, T, it=12): # folded triangles are smoothed out until they lie the way their neighbours do
    G = graph(T, len(X)); X = X.copy()
    for _ in range(it):
        f = un(np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]])); A = np.zeros((len(X), 3)); [np.add.at(A, T[:, k], f) for k in range(3)]; b = (f * un(A[T].sum(1))).sum(1) < .15
        if not b.any(): break
        v = np.unique(T[b]); X[v] = .35 * X[v] + .65 * (G @ X)[v]
    return X, int(b.sum())
def light(g, face, n=15000, h=.0044, say=print): # -> places, triangles, bone weights (one column per name in g['ids'])
    V, T = g['V'], g['T']; Wp = stretch(g['J'], face); P = Wp(V); X, Tm, S, t, w, tr = hull(P, T, h); fn = un(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]])); m0 = len(Tm)
    Tm = knit(X, simplify(X, vnormals(X, Tm), Tm, 150000, k=.03)); u, Tm = compact(Tm); X = X[u]
    # these models have holes, air gets in: whatever cannot be seen from outside goes
    v = seen(X, Tm); c = pieces(Tm, len(X)); A = v > .015; nb_ = np.zeros(len(X)); cn = np.zeros(len(X))
    for _ in range(4): nb_[:] = 0; cn[:] = 0; [(np.add.at(nb_, Tm[:, k], A), np.add.at(cn, Tm[:, k], 1.)) for k in range(3)]; A = (nb_ / np.maximum(cn, 1))[Tm].mean(1) > .5
    Tm = Tm[A]; c = pieces(Tm, len(X)); ct = np.bincount(c[Tm[:, 0]]); Tm = Tm[ct[c[Tm[:, 0]]] > .01 * len(Tm)]; u, Tm = compact(Tm); X, Tm, k0 = mend(X[u], Tm); X, _ = untangle(X, Tm); X = shrink(X, Tm, S, fn[t], tr, h); X, k1 = untangle(X, Tm); say('  outside', len(Tm), 'holes closed', k0, 'left', [len(r) for r in loops(Tm)][:12], 'folds left', k1)
    L = knit(X, simplify(X, vnormals(X, Tm), Tm, n)); u, L = compact(L); Y, L, _ = mend(X[u], L, 16); L = knit(Y, L); Y, L, _ = mend(Y, L, 16); Y, k1 = untangle(Y, L); k = len(g['ids']); W0 = np.zeros((len(V), k)); np.add.at(W0, (np.repeat(np.arange(len(V)), g['ji'].shape[1]), g['ji'].reshape(-1)), g['jw'].reshape(-1)); d, i = tr.query(Y, k=8); q = 1 / (d + 3e-4); q /= q.sum(1, keepdims=True); W = ((W0[T[t[i]]] * w[i][..., None]).sum(2) * q[..., None]).sum(1); G = graph(L, len(Y)); W = .7 * W + .3 * (G @ W); W /= W.sum(1, keepdims=True); say('  wrapped', m0, '->', len(L), 'triangles, folds left', k1); return Wp.back(Y), L, W
