"""the pictures of the heavy model moved onto the sheet of the light one: colour, fine relief, roughness"""
from charts import *
from faces import Rays
@nb.njit(cache=True)
def raster(uv, S): # uv per corner of every triangle, in pixels -> triangle and weights for every pixel
    K = np.full((S, S), -1, np.int32); B = np.zeros((S, S, 2), np.float32)
    for t in range(len(uv)):
        a, b, c = uv[t, 0], uv[t, 1], uv[t, 2]; den = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(den) < 1e-9: continue
        for y in range(max(0, int(min(a[1], b[1], c[1])) - 1), min(S, int(max(a[1], b[1], c[1])) + 2)):
            for x in range(max(0, int(min(a[0], b[0], c[0])) - 1), min(S, int(max(a[0], b[0], c[0])) + 2)):
                px, py = x + .5, y + .5; w1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / den; w2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / den
                if w1 >= -.002 and w2 >= -.002 and w1 + w2 <= 1.002: K[y, x] = t; B[y, x, 0] = w1; B[y, x, 1] = w2
    return K, B
def bil(I, x, y): I = I.astype(np.float32); x = np.asarray(x, np.float32); y = np.asarray(y, np.float32); return np.concatenate([cv2.remap(I, x[i:i + 30000].reshape(1, -1), y[i:i + 30000].reshape(1, -1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] for i in range(0, len(x), 30000)])
def mips(im, n): L = [im.astype(np.float32)]; [L.append(cv2.resize(L[-1], (L[-1].shape[1] // 2, L[-1].shape[0] // 2), interpolation=cv2.INTER_AREA)) for _ in range(n)]; return L
def tri(L, u, v, lod): # sharp or soft, depending on how many pixels fall into one
    lod = np.clip(lod, 0, len(L) - 1.001); a = lod.astype(int); f = (lod - a)[:, None]; o = np.zeros((len(u), L[0].shape[2]), np.float32)
    for k in range(len(L)):
        for w, m in ((1 - f, a == k), (f, a + 1 == k)):
            if m.any(): H, W = L[k].shape[:2]; o[m] += bil(L[k], u[m] * W - .5, v[m] * H - .5).reshape(m.sum(), -1) * w[m]
    return o
def frames(V, T, UV): # directions in which u and v grow on every triangle
    a, b, c = (V[T[:, i]] for i in range(3)); p, q, r = (UV[:, i] for i in range(3)); d1, d2 = q - p, r - p; e1, e2 = b - a, c - a; det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; det = np.where(np.abs(det) < 1e-14, 1e-14, det)[:, None]; return (e1 * d2[:, 1:] - e2 * d1[:, 1:]) / det, (e2 * d1[:, :1] - e1 * d2[:, :1]) / det
def paint(g, X, L, uv, S=2048, reach=.009, face=None, say=print):
    """g the heavy model, X, L, uv the light one -> dict of sheets: d colour 0..255, n relief as the game stores it, m roughness and metal, P where each pixel sits, K its triangle"""
    K, B = raster(uv * S, S); on = K >= 0; k = K[on]; b = np.concatenate([1 - B[on].sum(1, keepdims=True), B[on]], 1).astype(float); Nv = rnormals(X, L); P = (X[L[k]] * b[..., None]).sum(1); n = un((Nv[L[k]] * b[..., None]).sum(1)); V, T, N = g['V'], g['T'], g['N']; R = Rays(V, T); hit = np.full(len(P), -1); w = np.zeros((len(P), 3)); best = np.full(len(P), 9.); fn = un(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]))
    for d, sg, lim in ((.0055, 1, .0085), (.0018, 1, reach), (.0018, -1, reach)): # the outermost layer near the place first, then closer in, then outwards
        q = hit < 0; o = P[q] + n[q] * d * sg; r = R.S.run(o.astype(np.float32), (-n[q] * sg).astype(np.float32), output=1); i = r['primID']; f = np.abs(r['tfar'] - d); ok = (i >= 0) & (f < lim); ok[ok] &= (fn[i[ok]] * n[q][ok]).sum(1) > .25; j = np.where(q)[0][ok]; hit[j] = i[ok]; best[j] = f[ok]; w[j] = np.stack([1 - r['u'] - r['v'], r['u'], r['v']], 1)[ok]
    miss = np.where(hit < 0)[0]; s_, t_, w_ = surface(V, T, .0035); d, i = cKDTree(s_).query(P[miss], k=12, workers=2); c = d + np.where((fn[t_[i]] * n[miss][:, None]).sum(-1) < .15, .03, 0); j = i[np.arange(len(miss)), c.argmin(1)]; hit[miss] = t_[j]; w[miss] = w_[j]; Fw = np.zeros(len(P)); hF, wF = hit.copy(), w.copy()
    if face is not None: # on the head only what can be seen from somewhere outside counts, seen from the side it faces most; the front view first. Layers underneath stay out of it
        j = np.where(P[:, 1] > face[1])[0]; bs = np.full(len(j), -9.); far = .5
        for yaw, pit in [(0, 0)] + [(y, 0) for y in (38, -38, 76, -76, 114, -114, 150, -150, 180)] + [(y, p_) for p_ in (45, -32) for y in (0, 72, -72, 144, -144)] + [(0, 88)]:
            a_, b_ = np.radians(yaw), np.radians(pit); d = np.array([np.sin(a_) * np.cos(b_), np.sin(b_), np.cos(a_) * np.cos(b_)]); c_ = n[j] @ d; sc = c_ + (.3 if not yaw and not pit else 0); q = np.where((c_ > .26) & (sc > bs))[0]
            if not len(q): continue
            r = R.S.run((P[j[q]] + d * far).astype(np.float32), np.tile(-d.astype(np.float32), (len(q), 1)), output=1); i = r['primID']; f = np.abs(r['tfar'] - far); ok = (i >= 0) & (f < .012); ok[ok] &= fn[i[ok]] @ d > .05; q = q[ok]; bs[q] = sc[q]; k_ = j[q]; hF[k_] = i[ok]; wF[k_] = np.stack([1 - r['u'] - r['v'], r['u'], r['v']], 1)[ok]; Fw[k_] = np.clip((.012 - f[ok]) / .004, 0, 1)
        q = Fw > .5; hit[q], hF[q] = hF[q].copy(), hit[q].copy(); w[q], wF[q] = wF[q].copy(), w[q].copy(); Fw[q] = 1 - Fw[q] # the stronger one also gives the relief; Fw: how much of the other
    say('  painted', len(P), 'pixels,', len(miss), 'by the nearest place')
    c = T[hit]; q = (g['UV'][c] * w[..., None]).sum(1); D0 = np.asarray(g['im']['d']); a0 = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1); U = g['UV'][T]; ua = np.abs((U[:, 1, 0] - U[:, 0, 0]) * (U[:, 2, 1] - U[:, 0, 1]) - (U[:, 2, 0] - U[:, 0, 0]) * (U[:, 1, 1] - U[:, 0, 1])); den = np.sqrt(ua / np.maximum(a0, 1e-12)); a1 = np.linalg.norm(np.cross(X[L[:, 1]] - X[L[:, 0]], X[L[:, 2]] - X[L[:, 0]]), axis=1); u1 = np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1])); mine = np.sqrt(u1 / np.maximum(a1, 1e-12)) * S
    lod = lambda size: np.log2(np.maximum(np.clip(den[hit], 0, np.percentile(den, 98)) * size / np.maximum(mine[k], 1.), 1e-3)); out = dict(on=on, K=K); full = lambda v, ch, bg=0.: (lambda a: (a.__setitem__(on, v), a)[1])(np.full((S, S, ch), bg, np.float32)); c0 = tri(mips(D0, 3), q[:, 0], q[:, 1], lod(D0.shape[0])); m = Fw > .004
    if m.any(): qF = (g['UV'][T[hF[m]]] * wF[m][..., None]).sum(1); c0[m] = c0[m] * (1 - Fw[m, None]) + tri(mips(D0, 3), qF[:, 0], qF[:, 1], lod(D0.shape[0])[m]) * Fw[m, None]
    out['d'] = full(c0, 3); out['P'] = full(P, 3)
    wn = un((N[c] * w[..., None]).sum(1))
    if 'n' in g['im']: M = np.asarray(g['im']['n']); t = tri(mips(M, 2), q[:, 0], q[:, 1], lod(M.shape[0])) / 127.5 - 1; Tg, Bg = frames(V, T, U); Tg, Bg = un(Tg[hit]), un(Bg[hit]); wn = un(Tg * t[:, :1] - Bg * t[:, 1:2] + wn * np.maximum(t[:, 2:], .2))
    Tl, Bl = frames(X, L, uv); Tl, Bl = un(Tl[k]), un(Bl[k]); A = np.stack([Tl, Bl, n], 2) + np.eye(3) * 1e-6; s = np.linalg.solve(A, wn[..., None])[..., 0]; s = un(np.where((s[:, 2:] < .15), s * (1, 1, 0) + (0, 0, .15), s)); out['n'] = full(np.concatenate([s[:, :2] * 127.5 + 127.5, np.full((len(s), 1), 255.)], 1), 3, 128.); out['n'][..., 2] = 255
    if 'm' in g['im']: M = np.asarray(g['im']['m']); out['m'] = full(tri(mips(M, 2), q[:, 0], q[:, 1], lod(M.shape[0]))[:, 1:] / 255, 2)
    return out
def bleed(D, on, far=14): # every edge continues a little way past itself, so nothing foreign shows at a distance
    from scipy.ndimage import distance_transform_edt
    d, ix = distance_transform_edt(~on, return_indices=True); m = (d > 0) & (d < far); D[m] = D[ix[0][m], ix[1][m]]; D[d >= far] = D[on].mean(0); return D
