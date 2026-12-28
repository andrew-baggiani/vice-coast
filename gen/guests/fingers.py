"""python fingers.py [roles]: hands that came as one stiff piece get fingers that bend. Finds the five tips on the finished hand, follows each finger down to where it leaves the palm, sets the joints and shares out the pull.
make.py calls bend_hands() at the end; run by hand it mends the packed files of everybody whose hands are stiff."""
import importlib.util, sys, pathlib; _s = importlib.util.spec_from_file_location('gpaths', pathlib.Path(__file__).with_name('paths.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); WK, REPO = _m.WK, _m.REPO
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix, diags
from scipy.signal import find_peaks
from fit import BONES
BI = {b: i for i, b in enumerate(BONES)}; FING = ('thumb', 'index', 'middle', 'ring', 'pinky'); un = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def arc(a, b): # the turn that takes direction a to b
    a, b = un(a), un(b); x = np.cross(a, b); c = a @ b; K = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); return np.eye(3) + K + K @ K / (1 + c + 1e-9)
def dense(c): W = np.zeros((len(c['V']), len(BONES))); [np.add.at(W, (np.arange(len(W)), c['si'][:, k].astype(int)), c['sw'][:, k] / 255.) for k in range(4)]; return W / W.sum(1, keepdims=True)
def stiff(c): W = dense(c); return W[:, [BI[f'{f}_0{i}_{s}'] for f in FING for i in (1, 2, 3) for s in 'lr']].sum() < 5
def joints(Q, T, S): # Q the hand's corners in its own frame (along, across with the thumb up, thick; cm), T its triangles, S our own people's joints in the same frame. Answers with knuckle, middle, last joint and tip of every finger
    r = np.random.default_rng(1); u = r.random((len(T), 60, 2)); f = u.sum(2) > 1; u[f] = 1 - u[f]; A = Q[T]; X = (A[:, :1] + (A[:, 1:2] - A[:, :1]) * u[..., :1] + (A[:, 2:] - A[:, :1]) * u[..., 1:]).reshape(-1, 3); far = X[:, 0] > .5 * X[:, 0].max(); y0 = X[:, 1].min(); pr = np.zeros(int((X[:, 1].max() - y0) / .05) + 3); np.maximum.at(pr, ((X[far, 1] - y0) / .05).astype(int), X[far, 0]); pr = gaussian_filter1d(pr, 1.5); ys = y0 + .05 * np.arange(len(pr)); at = lambda y: float(np.interp(y, ys, pr))
    pk = find_peaks(np.r_[0, pr, 0], prominence=.10, distance=14)[0] - 1; top = pr.max(); xm = X[:, 1].argmax(); pk = [k for k in pk if pr[k] > .66 * top]; idx = max(pk, key=lambda k: ys[k]); yi = ys[idx]; low = ys[(pr > .62 * top)].min(); yp = min([ys[k] for k in pk if ys[k] < low + 1.5 and ys[k] < yi - 3.5], default=low + .75); yp = max(yp, yi - 8.2); tip = {}
    for f, u in zip(FING[1:], (0, .35, .67, 1.)): e = yi + (yp - yi) * u; k = min(pk, key=lambda k: abs(ys[k] - e)); y = ys[k] if abs(ys[k] - e) < .85 else e; tip[f] = np.array([at(y), y])
    sx = top / S['middle'][3][0]; kx = S['middle'][0][0] * sx; b = X[(np.abs(X[:, 0] - kx - 1.2) < .6) & (X[:, 1] < yi + 2.4)][:, 1]; hi, lo = np.percentile(b, 99.5) - .95, np.percentile(b, .5) + .85; out = {}
    def mid(p, r=.7): z = X[np.linalg.norm(X[:, :2] - p, axis=1) < r][:, 2]; return (z.min() + z.max()) / 2 if len(z) else 0.
    for f, u in zip(FING[1:], (0, .34, .67, 1.)): kn = np.array([S[f][0][0] * sx, hi + (lo - hi) * u]); le = [np.linalg.norm(S[f][j + 1] - S[f][j]) for j in range(3)]; out[f] = [np.r_[p, mid(p)] for p in (kn + (tip[f] - kn) * t for t in np.r_[0, np.cumsum(le) / sum(le)])]
    th = X[X[:, 1] > yi + 2.0]; e = th[(th[:, 1] + th[:, 0] * .45).argmax()]; k = S['thumb'][0] * [sx, 1, 1]; le = [np.linalg.norm(S['thumb'][j + 1] - S['thumb'][j]) for j in range(3)]; q = [k]
    for t in np.cumsum(le) / sum(le): p = k + (e - k) * t; nr = th[np.linalg.norm(th - p, axis=1) < 1.1]; q.append(p if t > .99 or len(nr) < 20 else p * .3 + nr.mean(0) * .7)
    out['thumb'] = q; return out
def bend_hands(c, say=print):
    """c: a finished person, V in metres in our rest pose. Changes si, sw, J and the resting curl of the fingers"""
    V, N, J, W = c['V'].copy(), c['N'].copy(), c['J'].copy(), dense(c); done = 0
    for s in 'lr':
        h = BI['hand_' + s]; o = J[h]; g = lambda b: J[BI[f'{b}_{s}']]; d_ = un(g('middle_01') - o); k_ = g('index_01') - g('pinky_01'); k_ = un(k_ - d_ * (k_ @ d_)); F = np.stack([d_, k_, np.cross(d_, k_) * (1 if s == 'l' else -1)], 1); Q = (V - o) @ F * 100; hv = W[:, h] > .5; S = {f: [(g(f'{f}_0{j}') - o) @ F * 100 for j in (1, 2, 3)] for f in FING}; J2 = {}
        for f in FING: S[f].append(S[f][2] + (S[f][2] - S[f][1]) * .92)
        seg = joints(Q, c['L'][0][hv[c['L'][0]].all(1)], S); lens = [np.linalg.norm(seg[f][3] - seg[f][0]) for f in FING]
        X = Q[hv]; idx = np.where(hv)[0]; own = np.full(len(X), -1)
        U = np.zeros((len(X), 5)); D = np.zeros((len(X), 5)) # how far along each finger, how far beside it
        for n_, f in enumerate(FING):
            q = np.array(seg[f]); best = np.full(len(X), 1e9); acc = 0.
            for j in range(3):
                a, b = q[j], q[j + 1]; l = np.linalg.norm(b - a); e = (b - a) / l; t = (X - a) @ e; tc = np.clip(t, None if j == 0 else 0, None if j == 2 else l) if 1 else t; di = np.linalg.norm(X - a - tc[:, None] * e, axis=1); better = di < best; best = np.where(better, di, best); U[:, n_] = np.where(better, acc + tc, U[:, n_]); acc += l
            D[:, n_] = best
        near = D.argmin(1); clear_ = np.sort(D, 1); own = np.where((clear_[:, 0] < .62 * clear_[:, 1]) & (U[np.arange(len(X)), near] > 2.2), near, -1) # plainly on one finger
        st = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); w5 = np.exp(-(D / np.array([1.15, .8, .8, .8, .75])) ** 2) + 1e-9; w5 /= np.maximum(w5.sum(1, keepdims=True), .35); hard = own >= 0; w5[hard] = 0; w5[hard, own[hard]] = 1; NW = np.zeros((len(X), 5, 3))
        for n_, f in enumerate(FING):
            q = seg[f]; l1, l2 = np.linalg.norm(q[1] - q[0]), np.linalg.norm(q[2] - q[1]); u = U[:, n_]; k0 = st(-1.0, 1.1, u) if f != 'thumb' else st(-.4, 2.6, u) * .9; k1 = st(l1 - .62, l1 + .62, u); k2 = st(l1 + l2 - .5, l1 + l2 + .5, u); NW[:, n_, 0] = k0 * (1 - k1); NW[:, n_, 1] = k1 * (1 - k2); NW[:, n_, 2] = k2
        NW *= w5[..., None]; far = (~hard) & (X[:, 0] < min(seg[f][0][0] for f in FING[1:]) - 1.2); NW[far, 1:] = 0
        t = c['L'][0]; loc = np.full(len(V), -1); loc[idx] = np.arange(len(idx)); t = loc[t[hv[t].all(1)]]; _, wd = np.unique(np.round(V[idx] * 2e4).astype(np.int64), axis=0, return_inverse=True); wd = wd.ravel(); m = wd.max() + 1; e = wd[np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])]; e = e[e[:, 0] != e[:, 1]]; G = coo_matrix((np.ones(2 * len(e)), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (m, m)).tocsr(); G.data[:] = 1; G = diags(1 / np.maximum(np.asarray(G.sum(1)).ravel(), 1)) @ G; cnt = np.bincount(wd, minlength=m); Y = np.stack([np.bincount(wd, NW.reshape(len(X), -1)[:, k], m) / cnt for k in range(15)], 1)
        for _ in range(4): Y = .5 * Y + .5 * (G @ Y) # where two fingers share their skin the pull goes over from one to the other gently
        NW = Y[wd].reshape(len(X), 5, 3);  hd = W[idx, h].copy(); R3 = {}; W[idx, h] = hd * (1 - NW.sum((1, 2)))
        for n_, f in enumerate(FING):
            for j in range(3): W[idx, BI[f'{f}_0{j + 1}_{s}']] += hd * NW[:, n_, j]; J2[f, j] = o + F @ (seg[f][j] / 100)
        # the way fingers rest: every finger bone turned to where our own people have it
        tipJ = {f: o + F @ (seg[f][3] / 100) for f in FING}; Vn, Nn = V.copy() * 0, N.copy() * 0; w0 = np.ones(len(V))
        for f in FING:
            pts = [J2[f, 0], J2[f, 1], J2[f, 2], tipJ[f]]; std = [J[BI[f'{f}_0{j}_{s}']] for j in (1, 2, 3)]; dd = [un(std[1] - std[0]), un(std[2] - std[1])]; ax = np.cross(dd[0], dd[1]); dd.append(un(dd[1] + (dd[1] - dd[0]) * .5) if f != 'thumb' else dd[1]); at = pts[0]
            for j in range(3):
                b = BI[f'{f}_0{j + 1}_{s}']; have = un(pts[j + 1] - pts[j]); want = un(have * .5 + dd[j] * .5) if f == 'thumb' or j == 0 else dd[j]; Rj = arc(have, want); wb = W[:, b]; on = wb > 0; Vn[on] += wb[on, None] * ((V[on] - pts[j]) @ Rj.T + at); Nn[on] += wb[on, None] * (N[on] @ Rj.T); w0[on] -= wb[on]; J[b] = at; at = at + want * np.linalg.norm(pts[j + 1] - pts[j])
        V = Vn + V * np.maximum(w0, 0)[:, None]; N = un(Nn + N * np.maximum(w0, 0)[:, None]); done += 1; say('  hand', s, 'fingers', np.round(lens, 1).tolist(), 'cm')
    if done: top = np.argsort(-W, 1)[:, :4]; q = np.take_along_axis(W, top, 1); q /= q.sum(1, keepdims=True); w8 = np.round(q * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); c.update(V=V, N=N, J=J, si=top, sw=w8)
    return done
if __name__ == '__main__':
    import glob, os, bake; from see import unpack; from cast import CAST
    for f in [f'{REPO}/site/js/folk/x_{a}.js' for a in sys.argv[1:]] or sorted(glob.glob(f'{REPO}/site/js/folk/x_*.js')):
        c = unpack(f); c['sw'] = np.round(c['sw'] * 255).astype(int); r = os.path.basename(f)[2:-3]
        if not stiff(c) or any(v['role'] == r and v.get('gloves') for v in CAST.values()): continue
        print(r)
        if bend_hands(c): import json; t = open(f).read(); c['name'] = json.loads(t[t.index('{'):t.rindex('}') + 1])['id']; print('  packed', bake.pack(c, f) // 1024, 'KB')
