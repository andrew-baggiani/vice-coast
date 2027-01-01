"""python make.py [names]: a person from the library -> a person of the game (skeleton, moving face, four levels of detail, two pictures)"""
from sheets import *
from faces import *
import rig, eyes, mouth, bake, mh
from rig import Rig, PI, PARTS
from fit import BONES, body_faces, base, SHAPES
from pieces import BI
from scipy.interpolate import RBFInterpolator; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from cast import CAST
from fingers import stiff, bend_hands
BT = body_faces(); BOX = dict(patch=(4, 4, 248, 184), ball=(258, 4, 184), lashc=(448, 4, 200, 34), mpatch=(448, 44, 250, 132), teeth=(704, 4, 152, 86), tongue=(862, 4, 78, 86), dark=(946, 4, 12, 86))
lab = lambda c: cv2.cvtColor((np.asarray(c, np.float32).reshape(1, -1, 3) / 255).astype(np.float32), cv2.COLOR_RGB2LAB)[0]
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, .04045) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, .0031308) ** (1 / 2.4) - .055)
def unlight(c, sk, head): # c 0..1, sk the skin's own colour: shade and shine that somebody painted on are mostly taken off again. Painted shade is redder than the skin, brows and stubble are not
    Yw = np.array([.2126, .7152, .0722]); a, b = lin(c), lin(sk); Y = np.maximum(a @ Yw, 1e-5); Ys = b @ Yw; q = a / Y[:, None]; qs = b / Ys; t = Y / Ys; red = q[:, 0] / np.maximum(q[:, 1], 1e-3) / (qs[0] / qs[1]); w = sst(1.03, 1.26, red) * (1 - sst(.60, 1.05, t)); hi = sst(1.0, 1.7, t); u = np.where(t < 1, t ** (1 - .46 * w), np.where(t < 1.2, t ** .78, 1.2 ** .78 * (np.maximum(t, 1.2) / 1.2) ** np.where(head, .38, .78))); k = np.maximum(.88 * w, .45 * hi)[:, None]; return srgb(np.clip((q * (1 - k) + qs * k) * (u * Ys)[:, None], 0, 1))
def unfold(V, N, t): # a triangle that looks inwards is a crease folded over itself: turned round, it takes the light like the skin beside it
    bad = (np.cross(V[t[:, 1]] - V[t[:, 0]], V[t[:, 2]] - V[t[:, 0]]) * N[t].sum(1)).sum(1) < 0; t = t.copy(); t[bad] = t[bad][:, [0, 2, 1]]; return t
def calm(X, T, L, c): # the skin that will be cut open is smoothed first, so the cut has a clean edge
    G = graph(T, len(X)); X = X.copy(); ew = np.linalg.norm(L[33, :2] - L[133, :2]); w = np.zeros(len(X)); z0 = np.nanmin(L[[33, 263, 61, 291], 2]) - .035
    S = ([(L[[33, 133]].mean(0), ew * .88, ew * .56), (L[[263, 362]].mean(0), ew * .88, ew * .56)] if c.get('lid', 1) else []) + ([(L[[13, 14]].mean(0), abs(L[291, 0] - L[61, 0]) * .70, ew * .62)] if c.get('lip', 1) else [])
    for q, a, b in S: w = np.maximum(w, 1 - sst(1.05, 1.55, np.hypot((X[:, 0] - q[0]) / a, (X[:, 1] - q[1]) / b)))
    w = (w * (X[:, 2] > z0) * .55)[:, None]
    for _ in range(14): X = X * (1 - w) + (G @ X) * w
    return X
class Guest(Rig):
    def __init__(s, n, say=print):
        s.n = n; s.c = c = CAST[n]; s.say = say; g = s.g = guest(f'{os.environ.get("GUEST_GLB", WK)}/{n}.glb'); L = of_guest(g, n); fc = np.nanmean(L[[1, 152, 10]], 0); fc[2] = g['J']['head'][2] + .05; X, T, W = light(g, fc, c.get('n', 15000), say=say); X = calm(X, T, L, c); ids = {b: k for k, b in enumerate(g['ids'])}; uv, box, ch, part = layout(X, T, W, ids, g['J'], L[OVAL][:, :2], room=(1024, 200), dens=c.get('dens'), say=say); s.sh = paint(g, X, T, uv, face=(L[4][0], L[152][1] - .02, g['J']['head'][2] + .015), say=say); s.box = box
        ew = (np.linalg.norm(L[33, :2] - L[133, :2]) + np.linalg.norm(L[263, :2] - L[362, :2])) / 2; k = s.k = .308 / ew; s.H = c['h'] / (X[:, 1].max() - X[:, 1].min()) # decimetres in which the eyes are as wide as the tools expect; back to real size at the end
        s.L = L * k; s.X = X * k; s.XT = T; q = np.round(uv.reshape(-1, 2) * 16384).astype(np.int64); key = T.reshape(-1).astype(np.int64) << 32 | q[:, 0] << 16 | q[:, 1]; _, fi, inv = np.unique(key, return_index=True, return_inverse=True); vi = T.reshape(-1)[fi]; s.V = s.X[vi]; s.N = rnormals(s.X, T)[vi]; s.UV = uv.reshape(-1, 2)[fi]; s.T = inv.reshape(-1, 3); s.weld = vi; s.W = np.zeros((len(X), len(BONES))); [s.W.__setitem__((slice(None), BI[b]), W[:, j]) for b, j in ids.items()]; s.lib = part
        s.pos = s.sh['P'] * k; s.K = s.sh['K']; s.P, s.J = base(**c['base']); s.tg = {b: v * k for b, v in g['J'].items()}
        for q, a, b, i in (('r', 33, 133, 468), ('l', 263, 362, 473)): e = (s.L[a] + s.L[b]) / 2; s.tg['eye_' + q] = np.array([e[0], e[1], np.nanmax(s.L[[a, b, i], 2]) - .17])
        s.D = s.sh['d'].copy(); s.Nm = s.sh['n'].clip(0, 255).astype(np.uint8)
    def head(s): # the base head laid over this one, by every point the face finder knows
        A = of_base(s.P, s.J, s.key()); B = s.L; ix = np.array([i for i in dict.fromkeys(ALL) if np.isfinite(A[i]).all() and np.isfinite(B[i]).all()]); w = np.where(np.isin(ix, UPR + LOR + UPL + LOL + LIPS), 2., 1.); a, b = A[ix], B[ix]
        for _ in range(3): k, R, t = rig.similarity(a, b, w); r = b - (k * a @ R.T + t); w = w * np.where(np.abs(r[:, 2]) > 2.5 * np.median(np.abs(r[:, 2])) + .04, .05, 1.)
        ok = w > .3; s.hk, s.hR, s.ht = k, R, t; s.rbf = RBFInterpolator(k * a[ok] @ R.T + t, r[ok], kernel='thin_plate_spline', smoothing=3e-3); s.say('  head: scale', round(k, 3), 'left over', np.abs(r[ok]).mean(0).round(3), 'points', ok.sum())
        e = np.nanmean(s.L[[468, 473], 2]); m = (s.L[13] + s.L[14]) / 2; s.LB = dict(nose=s.L[4], mouth=m, chin=s.L[152], eye_l=s.L[473], eye_r=s.L[468], corner_l=s.L[291], corner_r=s.L[61], brow_l=s.L[334], brow_r=s.L[105], ear_l=np.array([s.L[454][0], m[1] + .6, e - .72]), ear_r=np.array([s.L[234][0], m[1] + .6, e - .72])); s.tg['head'] = s.tg['head']
    def key(s): return 'b_' + '_'.join(f'{k[0]}{v}' for k, v in sorted(s.c['base'].items()))
    def joints(s):
        s.head(); s.targets(); s.rotations(); s.R['head'] = s.R['eye_l'] = s.R['eye_r'] = s.hR; s.rest(); Q = s.hk * s.P @ s.hR.T + s.ht; f = np.linalg.norm(s.P - s.J['head'], axis=1) < 4; Q[f] += s.rbf(Q[f]); s.B = Q
    # ---- what each triangle is made of
    def kinds(s):
        T = s.T; K, on = s.K, s.K >= 0; D = cv2.GaussianBlur(s.D, (0, 0), 1.2); n = len(T); k = K[on]; ct = np.maximum(np.bincount(k, minlength=n), 1); mean = lambda I: np.stack([np.bincount(k, I[on][:, i], minlength=n) / ct for i in range(I.shape[2])], 1); c = lab(mean(D)); L = s.L; ok = [i for i in (50, 280, 205, 425, 151, 9, 101, 330) if np.isfinite(L[i]).all()]; tr = cKDTree(s.pos[on]); sk = []
        for i in ok: sk.append(D[on][tr.query_ball_point(L[i], .06)])
        sk = np.median(lab(np.concatenate(sk)), 0); d = np.hypot((c[:, 1] - sk[1]), (c[:, 2] - sk[2])); Lx = c[:, 0] - sk[0]; like = (d < 15) & (Lx > s.c.get('pale', -34)) & (Lx < 26); dim = (d < 17) & (Lx > -48) & (Lx < 26); p = s.V[T].mean(1); W = s.W[s.weld][T].mean(1); g = lambda *b: W[:, [BI[x] for x in b if x in BI]].sum(1); hands = sum(g(*(f'{f}_0{i}_{q}' for f in ('thumb', 'index', 'middle', 'ring', 'pinky') for i in (1, 2, 3)), 'hand_' + q) for q in 'lr'); hd = g('head', 'neck_01'); lo = sum(g('lowerarm_' + q) for q in 'lr'); up = sum(g('upperarm_' + q) for q in 'lr'); th = sum(g('thigh_' + q) for q in 'lr'); ca = sum(g('calf_' + q) for q in 'lr'); ft = sum(g('foot_' + q, 'ball_' + q) for q in 'lr'); to = g('pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r')
        may = hd > .5; b = s.c.get('bare', 'hands').split()
        for w_, a in (('hands', hands + .4 * lo), ('forearms', hands + lo), ('arms', hands + lo + up + .3 * to), ('shins', ca), ('legs', ca + th), ('feet', ft), ('chest', to), ('neck', hd + to * (p[:, 1] > s.tg['spine_03'][1]))): may |= (w_ in b) & (a > .5)
        P = np.full(n, PI['top']); mr = mean(s.sh['m']) if 'm' in s.sh else np.tile([.8, 0.], (n, 1)); low = th + ca + ft > .5; P[low] = PI['bottom']; ar_ = np.linalg.norm(np.cross(s.V[T[:, 1]] - s.V[T[:, 0]], s.V[T[:, 2]] - s.V[T[:, 0]]), axis=1); part_of = np.stack([ft, ca, th, to + up + lo], 1).argmax(1)
        for q in range(4): # leather, rubber and polish: decided for boots, shins, thighs and the upper body as a whole, or it comes out in patches
            m_ = (part_of == q) & ~(may & like)
            if m_.any(): o_ = np.argsort(mr[m_, 0]); w_ = np.cumsum(ar_[m_][o_]); P[m_ & (mr[m_, 0][o_][np.searchsorted(w_, w_[-1] * .5)] < .62)] = PI['shoes']
        if s.c.get('metal'): P[mr[:, 1] > .55] = PI['metal']
        P[may & like] = PI['skin']; P[(hd > .5) & dim & (p[:, 1] < L[152][1] + .1) & (p[:, 1] > L[152][1] - .8) & (np.abs(p[:, 0] - L[152][0]) < .75)] = PI['skin']; hair = (hd > .55) & ~like & (p[:, 1] > L[152][1] - (.2 if s.c.get('long') else -.1)); P[hair] = PI['hair']; oval = np.array([cv2.pointPolygonTest(((L[OVAL][:, :2] - L[4][:2]) * .93 + L[4][:2]).astype(np.float32).reshape(-1, 1, 2), (float(a), float(b_)), False) >= 0 for a, b_ in p[:, :2]]) & (p[:, 2] > s.tg['head'][2] + .2); P[oval & (hd > .5)] = PI['skin']
        A = neighbours(s.XT)
        for _ in range(4): V = np.zeros((n, len(PARTS))); V[np.arange(n), P] += 1.3; [np.add.at(V, (np.where(A[:, k] >= 0)[0], P[A[A[:, k] >= 0, k]]), 1.) for k in range(3)]; P = V.argmax(1)
        if (P == PI['hair']).sum() < .10 * (hd > .5).sum(): P[(hd > .5) & (P == PI['hair'])] = PI['skin'] # nobody has that little hair
        for _ in range(2): # an island in something else is what is round it: a light strand is hair, a fold in a pink top is no skin
            on2 = [(np.where(A[:, k] >= 0)[0], A[A[:, k] >= 0, k]) for k in range(3)]; I_, J_ = [np.concatenate(q) for q in zip(*on2)]; e = P[I_] == P[J_]; nc, comp = connected_components(coo_matrix((np.ones(e.sum()), (I_[e], J_[e])), (n, n)), directed=False); size = np.bincount(comp, ar_); lab_ = np.zeros(nc, int); lab_[comp] = P; total = ar_.sum()
            small = (size < .006 * total) & np.isin(lab_, [PI[q] for q in ('skin', 'hair', 'top', 'bottom')]); keep_ = np.zeros(nc, bool); keep_[np.unique(comp[(oval & (hd > .5)) | (hands > .5)])] = True; small &= ~keep_; vote = np.zeros((nc, len(PARTS))); x = ~e; np.add.at(vote, (comp[I_[x]], P[J_[x]]), np.minimum(ar_[I_[x]], ar_[J_[x]]) ** .5); go = small & (vote.sum(1) > 0); P = np.where(go[comp], vote.argmax(1)[comp], P)
        s.part = P; s.skin = sk; s.say('  made of', {q: int((P == i).sum()) for i, q in enumerate(PARTS) if (P == i).any()}, 'skin Lab', sk.round(0)); return P
    # ---- the painted skin: no red glow in the corners, no black holes round the ears
    def tidy(s):
        on = s.K >= 0; sk = s.skin; m = np.zeros_like(on); m[on] = s.part[s.K[on]] == PI['skin']; p = s.pos[m]; L = s.L; pin = lambda I, k: np.array([[(q - c) * k + c for q in L[I][:, :2]] for c in [L[I][:, :2].mean(0)]][0]).astype(np.float32).reshape(-1, 1, 2); front = p[:, 2] > s.tg['head'][2] + .2; ins = lambda P, e=.02: np.array([sst(-e, e, cv2.pointPolygonTest(P, (float(a), float(b)), True)) if f else 0. for (a, b), f in zip(p[:, :2], front)]); face = ins(pin(OVAL, 1.02)) > .5; lips = ins(pin([61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146], 1.12), .05); inn = np.maximum(ins(pin(UPR + LOR[::-1], .97)), ins(pin(UPL + LOL[::-1], .97))); free = np.maximum(lips, inn)[:, None]
        rgb = s.D[m].clip(0, 255) / 255; tone = cv2.cvtColor(np.asarray(sk, np.float32).reshape(1, 1, 3), cv2.COLOR_LAB2RGB)[0, 0].astype(float).clip(.02, 1); s.D[m] = (rgb * free + unlight(rgb, tone, p[:, 1] > L[152][1] - .3) * (1 - free)) * 255; c = lab(s.D[m]); knee = lambda x, lo, hi, k=.25: np.where(x > hi, hi + (x - hi) * k, np.where(x < lo, lo + (x - lo) * k, x)); a = c - sk; o = a.copy(); o[:, 1] = knee(a[:, 1], -7, 7, .2); o[:, 2] = knee(a[:, 2], -7, 11, .3); low = np.where(face, -99, s.c.get('floor', -24)); o[:, 0] = np.where(a[:, 0] < low, low + (a[:, 0] - low) * .25, a[:, 0]); up_ = sst(.0, .25, p[:, 1] - L[4][1]) * (p[:, 1] > L[152][1] - .3); o[:, 0] = np.where(o[:, 0] > 7, o[:, 0] - (o[:, 0] - 7) * .68 * up_, o[:, 0]); # shine painted on the upper half of a face, where no white beard can be meant
        o = a * free + o * (1 - free) + sk; s.D[m] = cv2.cvtColor(o.astype(np.float32).reshape(1, -1, 3), cv2.COLOR_LAB2RGB)[0].clip(0, 1) * 255
    # ---- face shapes from the base head, by nearness
    def shapes(s):
        B = s.B; f = np.linalg.norm(s.P[BT].mean(1) - s.J['head'], axis=1) < 3.2; F_ = BT[f]; r = np.random.default_rng(5); fn = np.cross(B[F_[:, 1]] - B[F_[:, 0]], B[F_[:, 2]] - B[F_[:, 0]]); ar = np.linalg.norm(fn, axis=1); fn /= ar[:, None] + 1e-9; m = 160000; t = r.choice(len(F_), m, p=ar / ar.sum()); u = r.random((m, 2)); fl = u.sum(1) > 1; u[fl] = 1 - u[fl]; b = np.stack([1 - u.sum(1), u[:, 0], u[:, 1]], 1); S = (B[F_[t]] * b[..., None]).sum(1); Ms = (SHAPES[F_[t]] * b[..., None, None]).sum(1); s.smp = (S, fn[t], Ms)
        V, N = s.X, vnormals(s.X, s.XT); near = np.where(np.linalg.norm(V - s.LB['nose'], axis=1) < 2.6)[0]; d, i = cKDTree(S).query(V[near], k=48); fac = (fn[t][i] * N[near][:, None]).sum(-1); c = d + np.where(fac < .1, .9, 0) * (1 - np.clip(fac, -1, .1)); o = np.argsort(c, 1)[:, :10]; j = np.take_along_axis(i, o, 1); c = np.take_along_axis(c, o, 1); q = np.exp(-(c - c[:, :1]) / .12); q /= q.sum(1, keepdims=True); MD = np.zeros((len(V), 13, 3)); MD[near] = np.einsum('ij,vmj->vmi', s.hR, (Ms[j] * q[..., None, None]).sum(1)) * s.hk
        Pm = np.zeros((len(V), len(PARTS))); [np.add.at(Pm, (s.XT[:, k], s.part), 1) for k in range(3)]; hs = np.clip((s.W[:, BI['head']] + s.W[:, BI['neck_01']]) * 1.2, 0, 1); dist = np.full(len(V), 9.); dist[near] = d[:, 0]; sk = np.where(Pm[:, PI['skin']] > 0, np.exp(-np.maximum(dist - .14, 0) * 6), np.exp(-np.maximum(dist - .05, 0) * 16)); MD *= (sk * hs)[:, None, None]; G = graph(s.XT, len(V))
        for _ in range(2): MD = .6 * MD + .4 * (G @ MD.reshape(len(V), -1)).reshape(MD.shape)
        s.MD = MD
    # ---- real eyes, real mouth
    def hints(s):
        L = s.L; n = s.n; x0, y0 = s.box[0], s.box[1]; at = lambda k: (BOX[k][0] + x0, BOX[k][1] + y0, *BOX[k][2:]); mid = np.mean([(L[33, 0] + L[263, 0]) / 2, (L[133, 0] + L[362, 0]) / 2, L[168, 0]]); mir = lambda I: np.stack([2 * mid - L[I][:, 0], L[I][:, 1]], 1); up = (L[UPR][:, :2] + mir(UPL)) / 2; lo = (L[LOR][:, :2] + mir(LOL)) / 2; f = s.c.get('open', 1.); cy = (up[:, 1] + lo[:, 1]) / 2; up[1:-1, 1] = np.maximum(up[1:-1, 1], cy[1:-1] + .02) * f + cy[1:-1] * (1 - f); lo[1:-1, 1] = np.minimum(lo[1:-1, 1], cy[1:-1] - .02) * f + cy[1:-1] * (1 - f)
        for q in (up, lo): q[:, 0] = np.maximum.accumulate(q[:, 0] + np.arange(len(q)) * 1e-4)
        ri = float(np.clip(np.mean([np.linalg.norm(L[a, :2] - L[b, :2]) for a, b in ((469, 471), (474, 476))]) / 2, .058, .067)); on = s.K >= 0; ps, cs = s.pos[on], s.D[on]; col = []
        for i in (468, 473): e = np.hypot(ps[:, 0] - L[i, 0], ps[:, 1] - L[i, 1]) / ri; yy = ps[:, 1] - L[i, 1]; m = (e > .45) & (e < .80) & (yy < .3 * ri) & (np.abs(ps[:, 2] - L[i, 2]) < .2); col.append(cs[m])
        col = np.concatenate(col); a = np.median(col, 0) if len(col) > 20 else np.array([80, 56, 38.]); a = np.array(s.c.get('iris', np.clip(a * 1.05, (34, 24, 18), (150, 150, 160)))); fem = s.c['base']['gender'] == 0; eyes.EYE[n] = dict(view=(.5, 0, 1., 0, 1.), up=[(x, -y) for x, y in up], lo=[(x, -y) for x, y in lo], mid=mid, ri=ri, iris=(tuple(a), tuple(a * .5), tuple(np.clip(a * 1.35 + 8, 0, 200))), lash=s.c.get('lash', .050 if fem else .032), patch=at('patch'), ball=at('ball'), lashc=at('lashc'), fem=fem, soft=s.c.get('soft', .74), wide=1.)
        cx = (L[61, 0] + L[291, 0]) / 2; hw = abs(L[291, 0] - L[61, 0]) / 2 * .97; mouth.MOUTH[n] = dict(c=(cx, (L[13, 1] + L[14, 1]) / 2), hw=hw, hole=(hw * 1.40, .19), patch=at('mpatch'), teeth=at('teeth'), tongue=at('tongue'), dark=at('dark'), lips=s.c.get('lips', (.96, .88, .88)), wide=1.)
        s.say('  eye width', round(up[-1, 0] - up[0, 0], 3), 'open', round((up[4] - lo[4])[1], 3), 'iris', round(ri, 3), a.round(0), 'mouth', round(hw, 3))
    def build(s):
        s.joints(); s.kinds(); s.tidy(); s.shapes(); s.hints(); n = s.n; w = s.weld; V, N, UV, W, MD, T, P = s.V, s.N, s.UV, s.W[w], s.MD[w], s.T, s.part; Pt = P.copy(); D, Nm = s.D, s.Nm; T0, P0 = T, P; flatD = None
        on = s.K >= 0; b = s.LB
        s.lidshade = lambda X: np.ones(len(X)); s.lips = 0
        def step(k, f): # one that cannot be cut keeps its painted eyes or closed mouth
            nonlocal V, N, UV, W, MD, T0, P0
            if not s.c.get(k, 1): return 0
            d, m_ = D.copy(), Nm.copy()
            for _ in range(5):
                try: V, N, UV, W, MD, T0, P0 = f(n, s, V, N, UV, W, MD, T0, P0, D, Nm); return 1
                except eyes.Wide as e: D[:], Nm[:] = d, m_; (eyes.EYE if k == 'lid' else mouth.MOUTH)[n]['wide'] *= e.args[0] * 1.02; s.say('  picture shows more:', k, round(e.args[0], 2))
                except AssertionError as e: D[:], Nm[:] = d, m_; s.say('  LEFT CLOSED:', k, e); return 0
            return 0
        step('lid', eyes.insert); s.lips = step('lip', mouth.insert)
        free = np.zeros_like(on); x, y = s.box[:2]
        for q in BOX.values(): free[y + q[1]:y + q[1] + (q[3] if len(q) > 3 else q[2]), x + q[0]:x + q[0] + q[2]] = True
        bleed(D, on | free); X, MDx = s.unpose(V, W, MD); _, Nx = s.unpose(V, W, N); Nx = un(Nx); al = np.concatenate([T0, T]); pl = np.concatenate([P0, Pt]); k = al * 16 + pl[:, None]; uq, inv = np.unique(k.reshape(-1), return_inverse=True); src = uq // 16; part = uq % 16; inv = inv.reshape(-1, 3); L0, L1 = inv[:len(T0)], inv[len(T0):]; V2 = V; V, N, UV, W, MD = X[src], Nx[src], UV[src], W[src], MDx[src]
        gy = V[:, 1].min(); O = np.clip(bake.ao(V, N, L0, L0, rays=64), .05, 1); O = np.where(part == PI['eye'], O * s.lidshade(V2[src]), O); O = np.where(part == PI['mouth'], np.maximum(O, .80), O)
        if s.lips: dk = mouth.MOUTH[n]['dark']; O = np.where((part == PI['mouth']) & (np.abs(UV[:, 0] * 2048 - dk[0] - dk[2] / 2) < dk[2] / 2 + 1) & (np.abs(UV[:, 1] * 2048 - dk[1] - dk[3] / 2) < dk[3] / 2 + 1), .16, O)
        hd = W[:, BI['head']] > .6; O = np.where(hd & (part == PI['skin']), np.maximum(O, .45 + .55 * O), np.maximum(O, .25 + .75 * O)) # the pictures already carry some of the shade
        att = np.hstack([N * .6, UV * 1.]).astype(np.float32); wt = np.array([1, 1, 1, .8, .8], np.float32); pos = V.astype(np.float32); f1 = L1.reshape(-1).astype(np.uint32)
        def simp(tn, err): ix = bake.simp(f1, pos, att, wt, tn * 3, err); return ix if len(ix) < tn * 3 * 1.5 else bake.sloppy(f1, pos, tn * 3)
        Ls = [L0.reshape(-1).astype(np.uint32), simp(6500, 1.), simp(2300, 3.), simp(620, 9.)]; flip = lambda I: unfold(V, N, np.asarray(I).reshape(-1, 3).astype(int)).reshape(-1).astype(np.uint32); Ls = [bake.vcache(flip(l), len(V)) for l in Ls]; cat = np.concatenate(Ls); _, fi = np.unique(cat, return_index=True); used = cat[np.sort(fi)]; rm = np.full(len(V), -1); rm[used] = np.arange(len(used)); Ls = [rm[l].reshape(-1, 3) for l in Ls]; V, N, UV, W, MD, part, O = (x_[used] for x_ in (V, N, UV, W, MD, part, O)); top = np.argsort(-W, 1)[:, :4]; q = np.take_along_axis(W, top, 1); q /= q.sum(1, keepdims=True); w8 = np.round(q * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); J = np.array([s.Jr[b_] for b_ in BONES]); off = np.array([0, gy, 0]); m = s.H / s.k; s.say('  levels', [len(l) for l in Ls], 'corners', len(V), 'height', round((V[:, 1].max() - gy) * m, 3)); part = np.where(part == PI['hair'], PI['accent'], part)
        col = lambda *P_: '#%02x%02x%02x' % tuple(int(v) for v in np.median(s.D[on][np.isin(Pt[s.K[on]], [PI[a] for a in P_])], 0).clip(0, 255)) if np.isin(Pt, [PI[a] for a in P_]).any() else '#55504a'; s.dye = dict(top=col('top'), bottom=col('bottom'), shoes=col('shoes', 'bottom'), skin=col('skin'))
        return dict(name=n, V=(V - off) * m, N=N, UV=UV, si=top, sw=w8, part=part, ao=O, L=Ls, J=(J - off) * m, MD=MD * m, tint=[])
if __name__ == '__main__':
    import time, fcntl
    for n in [a for a in sys.argv[1:] if a[0] != '-'] or CAST:
        t = time.time(); print(n, flush=True)
        try: s = Guest(n); c = s.build(); stiff(c) and not CAST[n].get('gloves') and bend_hands(c)
        except Exception as e: print('  FAILED', n, repr(e)[:300], flush=True); continue
        out = f'{REPO}/site/js/folk/x_{CAST[n]["role"]}.js'; z = bake.pack(c, out); D = Image.fromarray(s.D.clip(0, 255).astype(np.uint8)); Nm = Image.fromarray(s.Nm); D.save(WK + n + '_d2.png'); Nm.save(WK + n + '_n2.png'); size = 0
        info = f'{REPO}/site/js/folk/guests.js'; I = {}; lock = open(WK + 'guests.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX) # two of these may run side by side
        if os.path.exists(info): t_ = open(info).read(); I = json.loads(t_[t_.index('{'):t_.rindex('}') + 1])
        e = CAST[n]; g_ = dict(sex='f' if e['base']['gender'] == 0 else 'm', dyes=[s.dye], from_=n); [g_.__setitem__(k, e[k]) for k in ('like', 'town', 'sand') if k in e]; 
        if 'group' in e: g_['role'] = e['group']
        I[e['role']] = g_
        with open(info, 'w') as f_: f_.write('// built by gen/guests/make.py; not in the public repo\nexport default ' + json.dumps(I, separators=(',', ':')) + '\n')
        lock.close()
        for q in (512, 1024):
            for k, im, ql in (('a', D, 86), ('n', Nm, 86)): p = f'{REPO}/site/tex/p/x_{CAST[n]["role"]}_{k}_{q}.webp'; im.resize((q, q), Image.LANCZOS if k == 'a' else Image.BOX).save(p, quality=ql, method=6); size += os.path.getsize(p)
        print('  packed', z // 1024, 'KB, pictures', size // 1024, 'KB,', round(time.time() - t), 's', flush=True)
