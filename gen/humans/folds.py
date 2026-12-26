"""Creases for every garment: tension folds that fan out of the armpits and crotch, bunching above the belt and round elbows and
knees, stacking at the ankle, pleats in skirts, and a stitched hem. Heights are worked out on the body (decimetres), then turned into
the garment's normal map and a little shade in its colour, so they follow the cloth whatever its texture layout."""
import numpy as np, cv2, mh, paint
from pieces import BI
from scipy.spatial import cKDTree
S = 1024
wrap = lambda a: (a + np.pi) % (2 * np.pi) - np.pi
def _stroke(a, b, R, st): # a: angle round the limb, b: distance along it. st rows: a0, b0, slope, length, width, height, bend
    H = np.zeros(len(a), np.float32)
    for a0, b0, th, L, w, A, k in st:
        x = wrap(a - a0) * R; y = b - b0; c, s = np.cos(th), np.sin(th); u = x * c + y * s; i = np.flatnonzero(np.abs(u) < L / 2)
        if not len(i): continue
        q = u[i]; v = (-x[i] * s + y[i] * c - k * q * q) / w; j = np.abs(v) < 3; i, q, v = i[j], q[j], np.abs(v[j]); H[i] += A * (1 - (2 * q / L) ** 2) ** 2 * (np.exp(-v * v) - .40 * np.exp(-((v - 1.55) / .75) ** 2))
    return H
def _waves(a, R, y, r, n, kx, ky, A): # soft undulation, long along one direction; whole waves round the limb, so there is no seam
    H = np.zeros(len(a), np.float32)
    for _ in range(n): H += A * np.sin(a * round(kx * r.uniform(.6, 1.5) * R) * (1 if r.random() < .5 else -1) + y * ky * r.uniform(.4, 1.5) + r.uniform(0, 6.28) + .8 * np.sin(y * ky * 1.7 + a + r.uniform(0, 6.28))) / n ** .5
    return H
def _limb(J, P, a, b, c, out): # distance along shoulder-elbow-wrist (or hip-knee-ankle) and angle round it; 0 faces `out`
    A, B, C = J[a], J[b], J[c]; l1 = np.linalg.norm(B - A); l2 = np.linalg.norm(C - B); d1, d2 = (B - A) / l1, (C - B) / l2; t1 = (P - A) @ d1; t2 = (P - B) @ d2; k = t1 > l1; t = np.where(k, l1 + t2, t1); d = np.where(k[:, None], d2, d1); q = P - np.where(k[:, None], B + d2 * t2[:, None], A + d1 * t1[:, None])
    e1 = out - d * (d @ out)[:, None]; e1 /= np.linalg.norm(e1, axis=1, keepdims=True); e2 = np.cross(d, e1); return np.arctan2((q * e2).sum(1), (q * e1).sum(1)), t, l1, np.linalg.norm(q, axis=1)
def heights(B, m, P, W, r, gap):
    J = B.J; H = np.zeros(len(P), np.float32); U = r.uniform; sgn = lambda: 1 if r.random() < .5 else -1; g = lambda *n: W[:, [BI[k] for k in n]].sum(1)
    crotch = J['thigh_l'][1] - .55; low = P[:, 1] < crotch - .5; skirt = low.sum() > 400 and (np.abs(P[low, 0]) < .14).mean() > .035
    for sd, s in (('l', 1), ('r', -1)):
        i = np.flatnonzero((g(f'upperarm_{sd}', f'lowerarm_{sd}', f'hand_{sd}') > .45) & (P[:, 0] * s > 0))
        if len(i) > 150:
            a, t, l1, R = _limb(J, P[i], f'upperarm_{sd}', f'lowerarm_{sd}', f'hand_{sd}', np.array([0, -1., 0])); rr = float(np.median(R)); end = np.percentile(t, 98); st = [(U(-.9, .9), U(.35, 1.25), U(.35, .85) * sgn(), U(.55, 1.0), U(.06, .095), U(.030, .048), U(-.2, .2)) for _ in range(8)]
            if end > l1 + .5: st += [(U(1.2, 5.0), l1 + U(-.42, .48), U(-.35, .35), U(.6, 1.1), U(.06, .09), U(.038, .056), U(-.3, .3)) for _ in range(10)] + [(U(-3.1, 3.1), end - U(.18, 1.0), U(-.22, .22), U(.9, 2.0), U(.06, .09), U(.028, .045), U(-.15, .15)) for _ in range(8)]
            else: st += [(U(-3.1, 3.1), end - U(.2, .8), 1.57 + U(-.4, .4), U(.5, .9), U(.08, .13), U(.022, .036), 0) for _ in range(5)]
            H[i] += _stroke(a, t, rr, st) + _waves(a, rr, t, r, 4, 9., 2.2, .009)
        i = np.flatnonzero((g(f'thigh_{sd}', f'calf_{sd}', f'foot_{sd}') > .5) & (P[:, 0] * s > 0)) if not skirt else []
        if len(i) > 200:
            a, t, l1, R = _limb(J, P[i], f'thigh_{sd}', f'calf_{sd}', f'foot_{sd}', np.array([0, 0, 1.])); rr = float(np.median(R)); end = np.percentile(t, 98.5); inn = -s * np.sign(np.cross([0, -1., 0], [0, 0, 1.])[0]) * 1.2; st = [(inn * U(.35, 1.0), U(.25, 1.5), -np.sign(inn) * U(.12, .75), U(.8, 1.7), U(.07, .12), U(.030, .050), U(-.12, .12)) for _ in range(9)] + [(U(1.9, 4.4), U(.1, .9), U(-.5, .5), U(.7, 1.3), U(.07, .11), U(.028, .044), 0) for _ in range(6)] + [(U(-1.6, 1.6), U(1.2, 3.0), 1.57 + U(-.16, .16), U(1.4, 2.6), U(.14, .20), U(.018, .030), 0) for _ in range(3)]
            if end > l1 + .8: st += [(U(1.9, 4.4), l1 + U(-.45, .5), U(-.30, .30), U(.8, 1.4), U(.07, .10), U(.040, .060), U(-.2, .2)) for _ in range(9)] + [(U(-1.2, 1.2), l1 + U(-.6, .7), U(-.5, .5), U(.6, 1.0), U(.08, .12), U(.024, .036), 0) for _ in range(4)]
            if end > l1 * 1.72: st += [(U(-3.1, 3.1), end - U(.12, 1.35), U(-.20, .20), U(1.1, 2.4), U(.07, .11), U(.036, .058), U(-.12, .12)) for _ in range(13)]
            elif end < l1 * 1.2: st += [(U(-3.1, 3.1), end - U(.3, .9), 1.57 + U(-.3, .3), U(.8, 1.3), U(.10, .16), U(.026, .040), 0) for _ in range(6)]
            H[i] += _stroke(a, t, rr, st) + _waves(a, rr, t, r, 4, 6., 1.4, .010)
    zc = (J['spine_02'][2] + J['spine_03'][2]) / 2; a = np.arctan2(P[:, 0], P[:, 2] - zc); y = P[:, 1]; i = np.flatnonzero((g('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck_01', 'clavicle_l', 'clavicle_r') > .4) & (y > crotch))
    if len(i) > 300:
        R = float(np.median(np.hypot(P[i, 0], P[i, 2] - zc))); y0 = np.percentile(y[i], 2); ya = J['upperarm_l'][1] - 1.0; top = np.percentile(y[i], 98); st = []
        if top > ya: # it covers the chest
            for s in (1, -1):
                for f in (1, -1):
                    for k in range(9): th = U(.20, 1.25); L = U(1.0, 2.8); o = s * (1.57 - f * U(.15, .60)); d = -s * f; st.append((o + d * np.cos(th) * L / 2 / R, ya - U(-.25, .75) - np.sin(th) * L / 2, -d * th if d > 0 else th, L, U(.055, .13), U(.018, .044), U(-.14, .14)))
                st += [(s * 1.57 + U(-.5, .5), U(y0 + .7, max(ya - .6, y0 + .9)), 1.57 + U(-.25, .25), U(1.2, 3.0), U(.09, .18), U(.016, .034), U(-.05, .05)) for _ in range(7)]
            if y0 < J['pelvis'][1] + 1.6: st += [(U(-3.1, 3.1), y0 + U(.18, 1.35), U(.05, .55) * sgn(), U(.8, 2.6), U(.055, .13), U(.016, .042), U(-.12, .12)) for _ in range(38)]
        else: st += [(U(-3.1, 3.1), U(y0, top), U(.05, .4) * sgn(), U(.6, 1.2), U(.07, .11), U(.020, .034), 0) for _ in range(6)]
        w = np.clip((y[i] - y0 - .9) / .8, 0, 1); H[i] += _stroke(a[i], y[i], R, st) + (_waves(a[i], R, y[i], r, 5, 5.5, 1.1, .013) * w + _waves(a[i], R, y[i], r, 5, 1.6, 6.5, .011) * (1 - w)) * np.clip((top - y[i]) / 1.6, .15, 1)
    i = np.flatnonzero(y < J['pelvis'][1] + .3) if skirt else []
    if skirt and np.median(gap[i]) < .20: # close fitting: only the pull across the hips
        R = float(np.median(np.hypot(P[i, 0], P[i, 2] - zc))); H[i] += _stroke(a[i], y[i], R, [(U(-3.1, 3.1), J['pelvis'][1] - U(.2, 2.2), U(.05, .35) * sgn(), U(.8, 2.0), U(.07, .12), U(.018, .034), U(-.1, .1)) for _ in range(16)])
    elif skirt:
        lo = np.percentile(y[i], 1); u = np.clip((J['pelvis'][1] + .3 - y[i]) / max(J['pelvis'][1] + .3 - lo, .5), 0, 1); n = r.integers(9, 14); ph = r.uniform(0, 6.28, 3); q = a[i] * n + 1.1 * np.sin(a[i] * 3 + ph[0]) + .6 * np.sin(a[i] * 5 + ph[1] + y[i] * .5); H[i] += (np.abs(np.sin(q / 2)) ** 1.4 * 2 - 1).astype(np.float32) * .085 * u ** .8 * (.75 + .25 * np.sin(a[i] * 2 + ph[2]))
    return H
def rims(m): # points along open edges and folded hems
    E = {}; n = np.cross(m.V[m.F[:, 1]] - m.V[m.F[:, 0]], m.V[m.F[:, 2]] - m.V[m.F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    for k in range(3):
        for f, (a, b) in enumerate(zip(m.F[:, k], m.F[:, (k + 1) % 3])): E.setdefault((min(a, b), max(a, b)), []).append(f)
    e = np.array([q for q, f in E.items() if len(f) == 1 or len(f) == 2 and n[f[0]] @ n[f[1]] < -.2])
    if not len(e): return None
    return np.concatenate([m.V[e[:, 0]] * (1 - t) + m.V[e[:, 1]] * t for t in (0, .33, .67)])
def apply(B, m, seed=1, k=1.):
    r = np.random.default_rng(seed); pos, mk = paint.uvmap(m.UV, m.V[m.F], S, S); W = paint.uvmap(m.UV, m.SW[m.F][..., :22], S, S)[0]; ii = np.flatnonzero(mk.ravel())
    if len(ii) < 800: return m
    P = pos.reshape(-1, 3)[ii].astype(float); gap = cKDTree(B.P[:13380]).query(P, workers=2)[0]; h = heights(B, m, P, W.reshape(-1, W.shape[2])[ii], r, gap); loose = np.clip(.5 + gap / .30, .5, 1.15); h = .085 * np.tanh(h * loose * k / .085)
    d = None; e = rims(m)
    if e is not None: d = cKDTree(e).query(P, workers=2)[0]; h = h * np.clip(d / .35, .25, 1) + .010 * np.clip((.24 - d) / .03, 0, 1) - .016 * np.exp(-((d - .20) / .022) ** 2)
    H = np.zeros(S * S, np.float32); H[ii] = h; H = H.reshape(S, S); M = mk.astype(np.float32); fil = paint.grow(np.dstack([H, pos]), mk, 6); H = fil[..., 0]; Q = fil[..., 1:]
    gx = lambda a: cv2.Sobel(a, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = lambda a: cv2.Sobel(a, cv2.CV_32F, 0, 1, ksize=3) / 8; lx = np.maximum(np.linalg.norm(gx(Q), axis=2), 1e-4); ly = np.maximum(np.linalg.norm(gy(Q), axis=2), 1e-4); med = np.median(lx[mk]), np.median(ly[mk]); lx = np.clip(lx, med[0] * .4, med[0] * 3); ly = np.clip(ly, med[1] * .4, med[1] * 3)
    x = np.clip(-gx(H) / lx, -.9, .9) * M; yv = np.clip(gy(H) / ly, -.9, .9) * M
    if m.nor is not None: n = cv2.resize(m.nor[..., :3], (S, S), interpolation=cv2.INTER_AREA) * 2 - 1; z = np.maximum(n[..., 2], .3); x = x + n[..., 0] / z; yv = yv + n[..., 1] / z
    n = np.dstack([x, yv, np.ones_like(x)]); m.nor = (n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5).astype(np.float32)
    s = .20 / max(sum(med) / 2, 1e-4); cav = H - cv2.GaussianBlur(H * M, (0, 0), s) / np.maximum(cv2.GaussianBlur(M, (0, 0), s), .05); sh = 1 + np.clip(cav * 6.5, -.34, .12)
    if d is not None: D = np.ones(S * S, np.float32); D[ii] = 1 - .16 * np.exp(-((d - .20) / .02) ** 2); sh = sh * D.reshape(S, S)
    sh = np.where(mk, sh, 1).astype(np.float32); a = m.alb; al = np.repeat(a[..., None], 3, 2) if a.ndim == 2 else a; hh, ww = al.shape[:2]
    if hh < S: al = cv2.resize(al, (S, S), interpolation=cv2.INTER_LINEAR); hh = ww = S
    sh = cv2.resize(sh, (ww, hh), interpolation=cv2.INTER_LINEAR)[..., None]; c = paint.srgb(np.clip(paint.lin(al[..., :3]) * sh, 0, 1)); m.alb = np.dstack([c, al[..., 3]]) if al.shape[2] == 4 else c; m.alb = m.alb.astype(np.float32); return m

def openings(m, least=2.5): # points round the real openings: neck, sleeves, waist, hems. Pockets and lapels do not count
    _, w = np.unique(np.round(m.V * 200).astype(np.int64), axis=0, return_inverse=True); f = w.reshape(-1)[m.F]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); p = np.concatenate([m.F[:, [0, 1]], m.F[:, [1, 2]], m.F[:, [2, 0]]]); e.sort(1); _, k, c = np.unique(e[:, 0] * (1 << 32) + e[:, 1], return_index=True, return_counts=True); k = k[(c == 1) & (e[k, 0] != e[k, 1])]
    if not len(k): return None
    e, p = e[k], p[k]; par = {}
    def find(a):
        while par.setdefault(a, a) != a: a = par[a]
        return a
    for a, b in e: par[find(a)] = find(b)
    r = np.array([find(a) for a in e[:, 0]]); L = np.linalg.norm(m.V[p[:, 0]] - m.V[p[:, 1]], axis=1); ok = np.array([L[r == q].sum() > least for q in r])
    return np.concatenate([m.V[p[ok, 0]] * (1 - t) + m.V[p[ok, 1]] * t for t in (0, .33, .67)]) if ok.any() else None
def reveal(B, ms): # keep a little skin inside every sleeve, collar and trouser leg, so nobody looks hollow; where cloth lies over it, it is tucked well under
    from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    import mh, pieces
    P = B.P[:13380]; W = pieces.SWB[:13380]; limb = W[:, [BI[k + s] for k in ('upperarm', 'lowerarm', 'thigh', 'calf') for s in ('_l', '_r')]].sum(1) > .55; neck = (P[:, 1] > B.J['spine_03'][1] + .9) & (np.abs(P[:, 0]) < 1.5); was = B.hide[:13380].copy(); sc = rs.EmbreeScene(); any_ = False
    for m in ms:
        if m.kind != 'cloth': continue
        TriangleMesh(sc, m.V[m.F].astype(np.float32)); any_ = True; e = openings(m)
        if e is not None: d = cKDTree(e).query(P, workers=2)[0]; B.hide[:13380][(d < .45) & limb] = False; B.hide[:13380][(d < .32) & neck] = False
    k = np.flatnonzero(was & ~B.hide[:13380])
    if not any_ or not len(k): return
    q = np.asarray(mh.BF); q = q[(q < 13380).all(1)]; n = np.zeros((13380, 3)); fn = np.cross(P[q[:, 2]] - P[q[:, 0]], P[q[:, 3 if q.shape[1] > 3 else 1]] - P[q[:, 1]])
    for c in range(q.shape[1]): np.add.at(n, q[:, c], fn)
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); o = P[k] - n[k] * .3; t = sc.run(o.astype(np.float32), n[k].astype(np.float32), query='DISTANCE', dists=2.); over = t - .3; push = np.where(t < 1.99, np.clip(.12 - over, 0, .4), 0); B.P[k] -= n[k] * push[:, None]
