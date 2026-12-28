"""Generated hair: curved cards grown from the scalp (curls, afro, locs, beards), caps, glasses and jewellery."""
import numpy as np, cv2, mh, paint
from pieces import Mesh, BI, SWB, SHAPES, BONES, tris, MORPHS
norm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
T_, U_ = tris(mh.BF, mh.BFU, mh.BUV)
def scalp(): # 0..1 per base vertex from the painted hairline
    a = paint.gray(paint._sk('skin_young_african_male.jpg')); b = paint.gray(paint._sk('skin_young_african_male_bare.jpg')); m = np.clip((paint.blur(b, 6) - paint.blur(a, 6)) / .06, 0, 1); m[:, :1250] = 0; o = np.zeros(len(mh.BP)); u = U_.reshape(-1, 2); i = T_.reshape(-1); px = np.clip((u[:, 0] * 2048).astype(int), 0, 2047); py = np.clip(((1 - u[:, 1]) * 2048).astype(int), 0, 2047); o[i] = m[py, px]; e = mh.joints(mh.BP)['eye_l']; ear = np.hypot((mh.BP[:, 1] - e[1] + .13) / .36, (mh.BP[:, 2] - e[2] + .82) / .20); return np.where(np.abs(mh.BP[:, 0]) > .5, o * mh.sst(.85, 1.25, ear), o) # nothing grows on the ears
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
def ball(n=3): # evenly spaced directions: an icosahedron split n times
    g = (1 + 5 ** .5) / 2; V = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]; V = norm(np.array(V, float)); F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]); G = np.arange(20)
    for _ in range(n):
        E = np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); u, iv = np.unique(E, axis=0, return_inverse=True); iv = iv.reshape(-1); m = len(F); o = len(V); a, b, c = (o + iv[k * m:(k + 1) * m] for k in range(3)); V = norm(np.vstack([V, (V[u[:, 0]] + V[u[:, 1]]) / 2])); st = lambda *t: np.stack(t, 1); F = np.vstack([st(F[:, 0], a, c), st(a, F[:, 1], b), st(c, b, F[:, 2]), st(a, b, c)]); G = np.tile(G, 4)
    return V, F, G
def cast_(B, C, D, reg): # how far out the head is from C in each direction, the weight of a region there, and the bones and mouth shapes of that spot
    from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
    k = (T_ < 13380).all(1) & (B.P[T_][..., 1].min(1) > B.J['neck_01'][1] + .15); s = rs.EmbreeScene(); TriangleMesh(s, B.P[T_[k]].astype(np.float32)); q = s.run((C + D * 6).astype(np.float32), (-D).astype(np.float32), query='INTERSECT', output=1); h = q['primID'] >= 0; t = T_[k][np.where(h, q['primID'], 0)]; b = np.stack([1 - q['u'] - q['v'], q['u'], q['v']], 1) * h[:, None]; mix = lambda x: np.einsum('nk,nk...->n...', b, x[t]); return np.where(h, 6 - q['tfar'], 0), mix(region(reg)), mix(SWB), mix(SHAPES)
def biggest(F, keep, n): # only the largest connected patch, so nothing is left on the neck
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    f = F[keep]; e = np.vstack([f[:, [0, 1]], f[:, [1, 2]]]); c = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1]; o = keep.copy(); o[keep] = c[f[:, 0]] == np.bincount(c[f[:, 0]]).argmax(); return o
def mop(B, thick, n=3, lo=.35, soft=.35, lump=.05, seed=1, even=6, reg='scalp', C=None, rise=.6, only=None, body=None): # a rounded body of hair on the skull or jaw; thick(dir, spot) is its depth
    S = Scalp(B); C = S.c if C is None else C; D, F, G = ball(n); r, w, sw, md = cast_(B, C, D, reg); w = w if only is None else w * only(C + D * r[:, None]); E = np.unique(np.sort(np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); deg = np.bincount(E.reshape(-1), minlength=len(D))[:, None]
    def smooth(x, k):
        x = x.reshape(len(x), -1).astype(float)
        for _ in range(k): y = np.zeros_like(x); np.add.at(y, E[:, 0], x[E[:, 1]]); np.add.at(y, E[:, 1], x[E[:, 0]]); x = x * .4 + y / deg * .6
        return x
    at = C + D * r[:, None]; e = B.J['eye_l']; w = smooth(w, 2)[:, 0] * (mh.sst(e[1] - .90, e[1] - .72, at[:, 1]) if reg == 'scalp' else 1); t = mh.sst(lo, lo + soft, w); ear = (np.hypot((at[:, 1] - e[1] + .13) / .36, (at[:, 2] - e[2] + .82) / .20) < .93) & (np.abs(at[:, 0]) > .55); R = np.random.default_rng(seed); T = thick(D, C + D * r[:, None]); full = smooth(np.where(w > .1, r, np.median(r[w > .5])) + T, even)[:, 0]
    if body is not None: rb, wb = body(D); own = t >= wb; full = np.maximum(rb, np.where(w > .3, r + .08, 0)); r = np.where(own, r, rb * .82); t = np.maximum(t, wb); w = np.maximum(w, wb); ear[:] = False; T = T * 0
    q = np.where(w > .02, r - .03 + (np.maximum(full, r + T * .75) + .03 - r) * t ** rise, r - .06); q += t * lump * np.cos(D @ R.normal(size=3) * 9) * np.cos(D @ R.normal(size=3) * 8); keep = (w[F] > .04).any(1) & (r[F] > 0).all(1) & ~ear[F].any(1); keep &= (body is not None) | (reg != 'scalp') | (w[F] > .04).all(1) | (D[F][..., 1].mean(1) > -.25); keep = biggest(F, keep, len(D)); V = C + D * q[:, None]; u, iv = np.unique(F[keep], return_inverse=True); f = iv.reshape(-1, 3); G = G[keep]; V = V[u]; d = D[u]
    # every twentieth of the ball shares one square of the picture, so curls stay sharp on a small texture
    A, _, _ = ball(0); base = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]); a, b, c = (A[base[G][:, k]] for k in range(3)); U = np.zeros((len(f), 3, 2))
    for k in range(3): x = d[f[:, k]]; nrm = np.cross(b - a, c - a); x = x * ((a * nrm).sum(1) / (x * nrm).sum(1))[:, None]; ar = lambda p, q_, z: (np.cross(q_ - p, z - p) * nrm).sum(1) / (nrm * nrm).sum(1); l1, l2 = ar(x, c, a), ar(x, a, b); U[:, k] = np.stack([.02 + .96 * np.clip(l1 + l2 * .5, 0, 1), .02 + .96 * np.clip(l2, 0, 1)], 1)
    m = Mesh(V, f, U, np.tile(bone('head')(0), (len(V), 1)) if reg == 'scalp' else sw[u], np.zeros((len(V), len(MORPHS), 3)) if reg == 'scalp' else md[u], 'hair'); m.round = .55; m.centre = C; m.cover = t[u]; m.tint = True; m.keep = True; return m
def tuck(m, n, size, seed=2, tilt=.45, out=.05, cols=2, lo=.10, bend=.35, edge=.70, flow=None, tall=1., lift=.0, only=None): # patches of curls laid over a body of hair like shingles, so its outline is made of curls
    R = np.random.default_rng(seed); N = norm(m.normals()); f = m.F; a, b, c = (m.V[f[:, k]] for k in range(3)); ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) * np.where(m.cover[f].min(1) > lo, 1, 0); t = R.choice(len(f), n * 5, p=ar / ar.sum()); u = R.random((n * 5, 2)); g = u.sum(1) > 1; u[g] = 1 - u[g]; bc = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1)[..., None]; P = (m.V[f[t]] * bc).sum(1); Q = norm((N[f[t]] * bc).sum(1)); C = (m.cover[f[t]] * bc[..., 0]).sum(1); keep = []
    for i in range(len(P)):
        if len(keep) >= n: break
        if only is not None and not only(P[i]): continue
        if keep and (np.linalg.norm(P[keep] - P[i], axis=1) < size * .34).any(): continue
        keep.append(i)
    V, F_, U, AO, SW, MD = [], [], [], [], [], []; nv = 0
    for i in keep:
        s = size * R.uniform(.75, 1.25) * (edge + (1 - edge) * C[i]); nn = norm(Q[i] + R.normal(size=3) * tilt * .6); x = norm(np.cross(nn, R.normal(size=3) if flow is None else flow(P[i]) + R.normal(size=3) * .16)); y = np.cross(nn, x); o = P[i] + Q[i] * out * R.uniform(-.6, 1.3); k = R.integers(0, cols * cols); u0, v0 = (k % cols) / cols, (k // cols) / cols; h = R.uniform(.45, 1.); bi = f[t[i], bc[i, :, 0].argmax()]
        for r_ in range(3):
            for q in range(2): yy = r_ - 1; V.append(o + (x * (q - .5) + y * yy * .5 * tall) * s - Q[i] * s * (bend * .5 * yy * yy + lift * yy)); SW.append(m.SW[bi]); MD.append(m.MD[bi]); U.append((u0 + q / cols, v0 + r_ / 2 / cols)); AO.append(.55 + .45 * h)
        F_ += [(nv, nv + 1, nv + 2), (nv + 1, nv + 3, nv + 2), (nv + 2, nv + 3, nv + 4), (nv + 3, nv + 5, nv + 4)]; nv += 6
    V = np.array(V); F_ = np.array(F_); U = np.array(U); r = Mesh(V, F_, U[F_], np.array(SW), np.array(MD), 'hair'); r.ao = np.array(AO); r.round = .92; r.centre = m.centre; r.tint = True; r.keep = True; return r
def curlset(S=512, cols=2, coil=(8, 13), n=150, seed=3, th=4.6): # ragged clumps of tight curls, seen from outside the head
    R = np.random.default_rng(seed); K = 2; W = S // cols; out = np.zeros((S, S, 4), np.float32)
    for c in range(cols * cols):
        col = np.full((W * K, W * K), .10, np.float32); al = np.zeros_like(col); P = []
        cv2.ellipse(al, (W * K // 2, W * K // 2), (int(W * K * .30), int(W * K * .27)), R.random() * 90, 0, 360, 1., -1, cv2.LINE_AA)
        for i in range(n): a = R.random() * 6.28; q = .42 * R.random() ** .42; P.append((W / 2 + np.cos(a) * q * W, W / 2 + np.sin(a) * q * W, i / n))
        for x, y, dp in P:
            r = R.uniform(*coil) * W / 256; tn = R.uniform(1.4, 2.6); t = np.linspace(0, tn * 6.2832, int(18 * tn)); ax = R.random() * 6.28; e = R.uniform(.45, .95); dr = R.uniform(.12, .34) * r; px = r * np.cos(t); py = r * e * np.sin(t); lx = px + dr * (t - t.mean()); X = x + lx * np.cos(ax) - py * np.sin(ax); Y = y + lx * np.sin(ax) + py * np.cos(ax); b = R.uniform(.55, 1.0) * (.55 + .45 * dp); lit = .5 + .5 * np.sin(t); w = max(1, int(round(th * K * W / 256 * R.uniform(.7, 1.1))))
            for k in range(len(t) - 1): p0 = (int(X[k] * K * 8), int(Y[k] * K * 8)); p1 = (int(X[k + 1] * K * 8), int(Y[k + 1] * K * 8)); cv2.line(col, p0, p1, float(b * (.30 + .75 * lit[k])), w, cv2.LINE_AA, 3); cv2.line(al, p0, p1, 1., w, cv2.LINE_AA, 3)
        out[(c // cols) * W:(c // cols + 1) * W, (c % cols) * W:(c % cols + 1) * W] = paint._card(col, al, W, W)
    return out[::-1].copy()
def fall(B, bottom=-1.05, top=.12, side=.16, back=.20, flare=.10, under=.0, open_=60, part=0., n=130, width=.26, wave=.0, seed=20, bangs=False, layer=.10, segs=8, hat=None): # straight or wavy long hair: a smooth body, and over it locks that start at the parting, lie on the head and drop from where it is widest
    S = Scalp(B); e = S.eye; C = S.c; yb = e + bottom; yw = e + .22; R = np.random.default_rng(seed); NA, NE = 73, 61; az_, el_ = np.linspace(-np.pi, np.pi, NA), np.linspace(-1.36, np.pi / 2, NE); a, b = np.meshgrid(az_, el_, indexing='ij'); D = np.stack([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)], -1); r0, w, _, _ = cast_(B, C, D.reshape(-1, 3), 'scalp'); r0 = r0.reshape(NA, NE); w = w.reshape(NA, NE); thick = lambda q: side + (back - side) * mh.sst(1.7, 2.6, np.abs(q))
    y0 = C[1] + r0 * np.sin(b); h0 = r0 * np.cos(b); rw = np.array([np.interp(yw, y0[k][r0[k] > 0], h0[k][r0[k] > 0]) for k in range(NA)]); f = np.fft.rfft(rw[:-1]); f[4:] = 0; rw = np.fft.irfft(f, NA - 1); rw = np.append(rw, rw[0])[:, None] # the head's outline where it is widest
    hi = r0 + top + (thick(a) - top) * mh.sst(.75, .15, np.sin(b)); rr = np.maximum(hi, .8)
    for _ in range(14): y = C[1] + rr * np.sin(b); k = np.clip((yw - y) / (yw - yb), 0, 1.15); rr = rr * .4 + .6 * (rw + thick(a) + flare * k - under * mh.sst(.70, 1., k) ** 1.5) / np.cos(b)
    k = mh.sst(.22, -.10, np.sin(b)); rr = np.where(r0 > 0, hi, rr) * (1 - k) + rr * k; rr = cv2.GaussianBlur(np.vstack([rr[-7:-1], rr, rr[1:7]]).astype(np.float32), (0, 0), 1.1)[6:-6]
    def look(T, q, l): x = (np.asarray(q) + np.pi) / (2 * np.pi) * (NA - 1); z = (np.asarray(l) + 1.36) / (np.pi / 2 + 1.36) * (NE - 1); i, j = np.clip(x.astype(int), 0, NA - 2), np.clip(z.astype(int), 0, NE - 2); u, v = np.clip(x - i, 0, 1), np.clip(z - j, 0, 1); return (T[i, j] * (1 - v) + T[i, j + 1] * v) * (1 - u) + (T[i + 1, j] * (1 - v) + T[i + 1, j + 1] * v) * u
    at = lambda q, l, r: C + np.stack([np.sin(q) * np.cos(l), np.sin(l), np.cos(q) * np.cos(l)], -1) * np.asarray(r)[..., None]; fine = np.linspace(-1.36, 1.5, 200)
    def last(q, y): v = look(rr, np.full(200, q), fine) * np.sin(fine) + C[1]; return np.interp(y, v, fine) # elevation where a column reaches a height
    def brow(q): v = look(w, np.full(200, q), fine); g = np.where((v > .4) & (fine > .1))[0]; return fine[g[0]] if len(g) else .6
    O = np.radians(open_); col = np.concatenate([np.linspace(-np.pi, -O, 13), np.linspace(-O, O, 13), np.linspace(O, np.pi, 13)]); free = np.concatenate([np.ones(13), np.zeros(13), np.ones(13)]).astype(bool); rows = 14; V, uv = [], []
    for q, fr in zip(col, free):
        if fr: lo = last(q, yb + .02 * np.sin(q * 23)); l = np.linspace(np.pi / 2, lo, rows + 1); r = look(rr, np.full(rows + 1, q), l)
        elif bangs: lo = last(q, e + .20 + .10 * abs(q)); l = np.linspace(np.pi / 2, lo, rows + 1); r = look(r0, np.full(rows + 1, q), l) + top * (1 - .45 * np.linspace(0, 1, rows + 1) ** 3)
        else: lo = brow(q); l = np.linspace(np.pi / 2, lo, rows + 1); t = np.linspace(0, 1, rows + 1); r = look(r0, np.full(rows + 1, q), l); r = r + (look(rr, np.full(rows + 1, q), l) - r) * (1 - t ** 5) - .03 * t ** 5
        if hat is not None: l = np.linspace(min(np.pi / 2, last(q, e + hat + .06)), l[-1], rows + 1); r = look(rr if fr else r0, np.full(rows + 1, q), l) + (0 if fr else top * .5); r = r - .10 * mh.sst(e + hat - .22, e + hat, C[1] + r * np.sin(l)) # flat under the hat
        p = at(np.full(rows + 1, q), l, r); V.append(p); uv.append(np.stack([np.full(rows + 1, (q + np.pi) / 6.28318), 1 - np.append(0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))) / 3.4], 1))
    V = np.concatenate(V); uv = np.concatenate(uv); m = rows + 1; F = np.array([t for i in range(len(col) - 1) if abs(col[i + 1] - col[i]) > 1e-6 for j in range(rows) for t in ((i * m + j, i * m + j + 1, i * m + m + j), (i * m + j + 1, i * m + m + j + 1, i * m + m + j))]); low = lambda y: mh.sst(e - 2.1, e - 1.0, y); hb, sb = bone('head')(0), bone('spine_03')(0); skin = lambda V: hb * low(V[:, 1:2]) + sb * (1 - low(V[:, 1:2])); m = Mesh(V, F, uv[F], skin(V), np.zeros((len(V), len(MORPHS), 3)), 'hair'); m.round = .30; m.centre = C; m.tint = m.keep = True; ang = lambda p: (np.arctan2(p[0] - C[0], p[2] - C[2]), np.arcsin(np.clip((p[1] - C[1]) / np.linalg.norm(p - C), -1, 1))); V, F, U, AO = [], [], [], []; nv = 0
    for i in range(n + (45 if bangs else 0)):
        kind = 'bang' if i >= n else 'side' if i % 5 < 3 else 'back'
        if kind == 'side': z = R.uniform(-.55, .93); p = np.array([part * (1 if z > -.2 else .5), .95, z]); s = 1 if R.random() < .5 + part * .4 else -1; g = np.array([s, .1, R.normal(-.05, .25)])
        elif kind == 'back': c = R.uniform(-1.3, 1.3); p = np.array([part * .5, .95, -.35]); g = np.array([np.sin(c), 0, -np.cos(c)])
        else: c = R.uniform(-1, 1) * O * .98; p = np.array([c * .30, .95, .20]); g = np.array([c * .8, 0, 1.])
        p = C + p; end = yb + R.uniform(-.05, layer) if kind != 'bang' else e + .16 + R.uniform(-.03, .05) + .10 * abs(c); off = R.uniform(-.010, .035); wd = width * R.uniform(.7, 1.25) * (.8 if kind == 'bang' else 1); P = []; ph = R.random() * 6.28; q = g.copy()
        for _ in range(90): # let it fall
            x, l = ang(p); r = (look(r0, x, l) + top * .75 if kind == 'bang' else look(rr, x, l)) + off
            if kind != 'bang' and p[1] < e + .52 and abs(x) < O - .03: x = np.sign(x or 1) * (O - .03); r = look(rr, x, l) + off
            p = at(x, l, r); P.append(p)
            if p[1] < end: break
            if hat is not None and p[1] > e + hat - .02: P = []
            nn = norm(p - C); q = norm(q * .80 + np.array([0, -1., 0]) * (.10 + .30 * mh.sst(C[1] + .9, C[1] + .2, p[1]))); q = norm(q - nn * (q @ nn) * (1 if p[1] > yw else .6)); p = p + q * .05
        if len(P) < 6: continue
        P = np.array(P); t = np.linspace(0, 1, segs + 1); ix = t * (len(P) - 1); P = np.stack([np.interp(ix, np.arange(len(P)), P[:, k]) for k in range(3)], 1); T = norm(np.gradient(P, axis=0)); nn = norm(P - C - np.array([0, 1., 0]) * np.minimum(0, P[:, 1:2] - C[1])); X = norm(np.cross(T, nn)); P = P + X * (np.sin(ph + t * 6.28 * 1.6) * wave * t)[:, None] + nn * (np.sin(ph * 1.7 + t * 6.28 * 1.9) * wave * .6 * t)[:, None]; k = R.integers(0, 4); u0, v0 = (k % 2) / 2, (k // 2) / 2; ww = wd * (.55 + .45 * np.minimum(1, t * 4)) * (1 - .25 * t); tone = R.uniform(.72, 1.)
        for j in range(segs + 1):
            for sg in (0, 1): V.append(P[j] + X[j] * ww[j] * (sg - .5)); U.append((u0 + sg / 2, v0 + (1 - t[j]) / 2)); AO.append(tone)
        F += [(nv + 2 * j + a, nv + 2 * j + b, nv + 2 * j + c) for j in range(segs) for a, b, c in ((0, 1, 2), (1, 3, 2))]; nv += 2 * segs + 2
    V = np.array(V); F = np.array(F); U = np.array(U); r = Mesh(V, F, U[F], skin(V), np.zeros((len(V), len(MORPHS), 3)), 'hair'); r.ao = np.array(AO); r.round = .45; r.centre = C; r.tint = r.keep = True; return m, r
def tail(B, tie, n=70, L=1.5, r=.15, seed=31, back=.75, segs=7, width=.17): # a ponytail: locks from the tie over a soft core
    R = np.random.default_rng(seed); tie = np.asarray(tie, float); hb, sb = bone('head')(0), bone('spine_03')(0); e = B.J['eye_l'][1]; low = lambda y: mh.sst(e - 2.2, e - .9, y); skin = lambda V: hb * low(V[:, 1:2]) + sb * (1 - low(V[:, 1:2]))
    def run(p, d, l, g): # a lock under its own weight
        P = [p]; 
        for k in range(segs): d = norm(d + np.array([0, -1., 0]) * g * (.5 + k / segs)); P.append(P[-1] + d * l / segs)
        return np.array(P)
    mid = run(tie, norm(np.array([0, .25, -back])), L * .92, .55); t = np.linspace(0, 1, segs + 1); wide = r * (.45 + .75 * np.sin(np.minimum(1, t * 1.25 + .12) * np.pi) ** .8); wide[-1] = .02; m = tube(mid, wide, 8, None, (1, 1)); m.SW = skin(m.V); m.MD = np.zeros((len(m.V), len(MORPHS), 3)); m.kind = 'hair'; m.round = .3; m.centre = mid[2]; m.tint = m.keep = True; V, F, U, AO = [], [], [], []; nv = 0
    for i in range(n):
        a = R.random() * 6.28318; o = np.array([np.cos(a), np.sin(a), 0]); P = run(tie + o * .06, norm(np.array([0, .25, -back]) + o * [.34, .30, 0] + R.normal(size=3) * .05), L * R.uniform(.80, 1.08), R.uniform(.50, .62)); P += (o * wide[:, None] * .9 * R.uniform(.75, 1.15)); T = norm(np.gradient(P, axis=0)); nn = norm(P - mid + o * .02); X = norm(np.cross(T, nn)); k = R.integers(0, 4); u0, v0 = (k % 2) / 2, (k // 2) / 2; ww = width * R.uniform(.7, 1.2) * (.5 + .5 * np.minimum(1, t * 3)) * (1 - .3 * t); tone = R.uniform(.72, 1.)
        for j in range(segs + 1):
            for sg in (0, 1): V.append(P[j] + X[j] * ww[j] * (sg - .5)); U.append((u0 + sg / 2, v0 + (1 - t[j]) / 2)); AO.append(tone)
        F += [(nv + 2 * j + a_, nv + 2 * j + b_, nv + 2 * j + c_) for j in range(segs) for a_, b_, c_ in ((0, 1, 2), (1, 3, 2))]; nv += 2 * segs + 2
    V = np.array(V); F = np.array(F); U = np.array(U); q = Mesh(V, F, U[F], skin(V), np.zeros((len(V), len(MORPHS), 3)), 'hair'); q.ao = np.array(AO); q.round = .35; q.centre = mid[2]; q.tint = q.keep = True; return m, q
def sheet(S=512, seed=6, n=1500): # combed hair, side by side, no gaps
    R = np.random.default_rng(seed); K = 2; im = np.full((S * K, S * K), .62, np.float32)
    for _ in range(n):
        x = R.random() * S; y = R.uniform(-S * .4, S * .8); L = R.uniform(.3, .9) * S; t = np.linspace(0, 1, 14); X = x + np.sin(R.random() * 6.28 + t * R.uniform(1, 4)) * R.uniform(0, 4); b = R.uniform(.45, 1.)
        for ox in (0, -S, S):
            for k in range(13): cv2.line(im, (int((X[k] + ox) * K * 8), int((y + L * t[k]) * K * 8)), (int((X[k + 1] + ox) * K * 8), int((y + L * t[k + 1]) * K * 8)), float(b), int(R.uniform(1.4, 3.4) * K), cv2.LINE_AA, 3)
    g = cv2.resize(im, (S, S), interpolation=cv2.INTER_AREA); return np.dstack([g, g, g, np.ones_like(g)]).astype(np.float32)
def lockset(S=512, cols=2, n=46, seed=3, th=5., wave=(.010, .035), spread=.30, long=False): # ragged locks, roots at the top, strands ending where they like
    R = np.random.default_rng(seed); K = 2; W = S // cols; out = np.zeros((S, S, 4), np.float32)
    for c in range(cols * cols):
        col = np.full((W * K, W * K), .3, np.float32); al = np.zeros_like(col)
        for i in range(n):
            x0 = np.clip(R.normal(.5, spread * .62), .06, .94); y0 = R.uniform(.02, .34) * (1 - abs(x0 - .5) * .6); ln = R.uniform(.38, .66) * (1.15 - abs(x0 - .5) * .9); y0, ln = (y0 * .5, ln * 1.35) if long else (y0, ln); t = np.linspace(0, 1, 26); a = R.random() * 6.28 + t * 6.28 * R.uniform(.7, 1.9); X = x0 + (x0 - .5) * -.10 * t + R.normal(0, .05) * t + R.uniform(*wave) * np.sin(a); Y = np.minimum(y0 + ln * t, .985); b = R.uniform(.50, 1.05) * (.62 + .38 * i / n); lit = .74 + .26 * np.cos(a + .6)
            for k in range(25): w = max(1, int(round(th * K * W / 256 * (1 - .72 * t[k]) * min(1, .45 + t[k] * 4)))); p0 = (int(X[k] * W * K * 8), int(Y[k] * W * K * 8)); p1 = (int(X[k + 1] * W * K * 8), int(Y[k + 1] * W * K * 8)); cv2.line(col, p0, p1, float(b * lit[k] * (.60 + .45 * t[k])), w, cv2.LINE_AA, 3); cv2.line(al, p0, p1, 1., w, cv2.LINE_AA, 3)
        out[(c // cols) * W:(c // cols + 1) * W, (c % cols) * W:(c % cols + 1) * W] = paint._card(col, al, W, W)
    return out
def ringset(S=512, seed=3): # long loose ringlets, four to a picture
    W = S // 2; out = np.zeros((S, S, 4), np.float32)
    for c in range(4): out[(c // 2) * W:(c // 2 + 1) * W, (c % 2) * W:(c % 2 + 1) * W] = paint.ringlets(W, W, 3 + c % 2, .13, 2.1 + .3 * c, seed + c, 13, 2.2)
    return out
def felt(S=128, seed=4): n = paint.blur(np.random.default_rng(seed).random((S, S)).astype(np.float32), 1.1); n = np.clip(.72 + (n - .5) * 2.2, .3, 1); return np.dstack([n, n, n, np.ones_like(n)]).astype(np.float32) # short dense hair, no direction
def curlbase(S=256, seed=9): # the same curls with nothing showing through, for the body underneath
    a = curlset(S * 2, 1, (3.4, 5.6), 2400, seed, 2.3); q = a[S // 2:S // 2 + S, S // 2:S // 2 + S]; return np.dstack([q[..., :3] * q[..., 3:] * .72, np.ones((S, S), np.float32)]).astype(np.float32)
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
