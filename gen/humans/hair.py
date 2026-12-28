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
def cards(S, roots, length, width, direction, gravity=.2, segs=4, seed=0, lift=.02, uvcol=lambda r: 0, cols=4, curl=0., weight=None, round_=.75, taper=.8, cross=False):
    P, N, B = roots; r = np.random.default_rng(seed); V, F, U, SW, MD, NR, AO = [], [], [], [], [], [], []; nv = 0
    for i in range(len(P)):
        p, n, b = P[i], N[i], B[i]; L = length(p, r) if callable(length) else length
        if L <= .02: continue
        W = (width(p, r) if callable(width) else width) * r.uniform(.85, 1.15); d = norm(direction(p, n, r)); col = uvcol(r); u0, u1 = col / cols, (col + 1) / cols
        if r.random() < .5: u0, u1 = u1, u0
        for x in range(2 if cross else 1):
            q = p - n * (lift(p) if callable(lift) else lift); e = d.copy(); sd = norm(np.cross(e, norm(r.normal(size=3) * .5 + n * (0 if x == 0 else 1) + np.array([.01, .02, .03])))); sd = sd if x == 0 else norm(np.cross(e, sd)); pts = []
            for k in range(segs + 1):
                t = k / segs; w = W * (1 - (1 - taper) * t) * (.75 + .25 * min(1, t * 4)); pts.append((q.copy(), sd.copy(), w, t)); q = q + e * L / segs; e = norm(e + np.array([0, -1., 0]) * gravity / segs * (1 + t) + r.normal(size=3) * curl / segs)
            for q, sd_, w, t in pts:
                for sg, u in ((-1, u0), (1, u1)): V.append(q + sd_ * w * sg * .5); U.append((u, 1 - t)); SW.append(SWB[b] if weight is None else weight(q)); MD.append(SHAPES[b]); AO.append(.42 + .58 * t ** .7)
            for k in range(segs): a = nv + k * 2; F += [(a, a + 1, a + 2), (a + 1, a + 3, a + 2)]
            nv += 2 * (segs + 1)
    V = np.array(V); F = np.array(F); U = np.array(U); m = Mesh(V, F, U[F], np.array(SW), np.array(MD), 'hair'); m.ao = np.array(AO); m.round = round_; m.centre = S.c; return m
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
    at = C + D * r[:, None]; e = B.J['eye_l']; w = smooth(w, 2)[:, 0] * (mh.sst(e[1] - .90, e[1] - .72, at[:, 1]) if reg == 'scalp' else 1); t = mh.sst(lo, lo + soft, w); ear = (np.hypot((at[:, 1] - e[1] + .13) / .36, (at[:, 2] - e[2] + .82) / .20) < .95) & (np.abs(at[:, 0]) > .55); R = np.random.default_rng(seed); T = thick(D, C + D * r[:, None]); full = smooth(np.where(w > .1, r, np.median(r[w > .5])) + T, even)[:, 0]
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
