"""a texture layout made for people: every limb seen from its own four sides, the face rolled out in one piece, more pixels where people look"""
from retopo import *
import rectpack, numba as nb
Z = np.array([0, 0, 1.]); PART8 = [('head', ['head', 'neck_01', 'eye_l', 'eye_r']), ('torso', ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'clavicle_l', 'clavicle_r'])] + [(f'{a}_{s}', [f'{b}_{s}' for b in B]) for s in 'lr' for a, B in (('arm', ('upperarm', 'lowerarm')), ('hand', ('hand', *(f'{f}_0{i}' for f in ('thumb', 'index', 'middle', 'ring', 'pinky') for i in (1, 2, 3)))), ('leg', ('thigh', 'calf')), ('foot', ('foot', 'ball')))]
def neighbours(T): # per triangle the three across its edges, -1 where there is none
    n = len(T); e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); s = np.sort(e, 1); k = s[:, 0].astype(np.int64) << 32 | s[:, 1]; o = np.argsort(k, kind='stable'); ks = k[o]; A = np.full(3 * n, -1); same = np.where(ks[1:] == ks[:-1])[0]; A[o[same]] = o[same + 1]; A[o[same + 1]] = o[same]; return np.where(A >= 0, A % n, -1).reshape(3, n).T
def flood(A, lab): # connected pieces of equal label
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    n = len(A); i = np.repeat(np.arange(n), 3); j = A.reshape(-1); m = (j >= 0) & (lab[i] == lab[j]); return cc(sp.csr_matrix((np.ones(m.sum()), (i[m], j[m])), (n, n)), directed=False)[1]
@nb.njit(cache=True)
def cover(uv, tid, W, H): # which triangles lie on top of others: uv in cells
    own = np.full((H, W), -1, np.int32); bad = np.zeros(len(uv), np.int32); tot = np.zeros(len(uv), np.int32)
    for t in range(len(uv)):
        a, b, c = uv[t, 0], uv[t, 1], uv[t, 2]; den = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(den) < 1e-12: continue
        for y in range(max(0, int(min(a[1], b[1], c[1]))), min(H, int(max(a[1], b[1], c[1])) + 2)):
            for x in range(max(0, int(min(a[0], b[0], c[0]))), min(W, int(max(a[0], b[0], c[0])) + 2)):
                px, py = x + .5, y + .5; w1 = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / den; w2 = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / den
                if w1 >= 0 and w2 >= 0 and w1 + w2 <= 1:
                    tot[t] += 1
                    if own[y, x] >= 0: bad[t] += 1
                    else: own[y, x] = t
    return bad, tot
def layout(V, T, W, BI, J, oval, S=2048, room=None, dens=None, pad=4, say=print):
    """V, T a closed light mesh, W its bone weights, oval the outline of the face (x, y) -> uv per corner of every triangle, free box for extras"""
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ar = np.linalg.norm(fn, axis=1) / 2; n = un(fn); c = V[T].mean(1); A = neighbours(T); nt = len(T); Wt = W[T].mean(1); P = np.stack([Wt[:, [BI[b] for b in B if b in BI]].sum(1) for _, B in PART8], 1); name = [a for a, _ in PART8]
    def vote(L, it, own=1.1): # a label for each triangle that its neighbours mostly share
        for _ in range(it): q = np.zeros((nt, L.shape[1])); [np.add.at(q, (np.arange(nt)[A[:, k] >= 0], L.argmax(1)[A[A[:, k] >= 0, k]]), 1.) for k in range(3)]; L = L * own + q * .5; L /= L.max(1, keepdims=True)
        return L.argmax(1)
    part = vote(P.copy(), 6); fx = oval.mean(0); ax = np.array([fx[0], 0, J['head'][2] + .012]); rad = c - ax; rad[:, 1] = 0; R = np.linalg.norm(rad, axis=1); rad /= R[:, None]; th = np.arctan2(rad[:, 0], rad[:, 2])
    dirs = []; U = []; score = np.full((nt, 7), -9.)
    for i, nm in enumerate(name):
        m = part == i; s = nm[-1]
        if nm == 'head': F = [(Z, .1), (-Z, 0), (np.array([1., 0, 0]), 0), (np.array([-1., 0, 0]), 0), (np.array([0, 1., 0]), -.12), (np.array([0, -1., 0]), -.05)]
        elif nm == 'torso': F = [(Z, .22), (-Z, .22), (np.array([1., 0, 0]), 0), (np.array([-1., 0, 0]), 0), (np.array([0, 1., 0]), -.15), (np.array([0, -1., 0]), -.1)]
        elif nm[:4] == 'foot': F = [(np.array([0, 1., 0]), .05), (np.array([0, -1., 0]), .05), (np.array([1., 0, 0]), 0), (np.array([-1., 0, 0]), 0), (Z, 0), (-Z, 0)]
        else:
            if nm[:4] == 'hand': a = un(J['middle_02_' + s] - J['hand_' + s]); q = J['index_01_' + s] - J['pinky_01_' + s]; b = un(np.cross(a, q)); bias = .35
            else: p0, p1 = (('upperarm_', 'hand_') if nm[:3] == 'arm' else ('thigh_', 'foot_')); a = un(J[p1 + s] - J[p0 + s]); b = un(Z - (Z @ a) * a); bias = .12
            q = un(np.cross(a, b)); F = [(b, bias), (-b, bias), (q, 0), (-q, 0), (a, -.2), (-a, -.2)]
        dirs.append(F + [F[0]] * (7 - len(F)))
        for k, (d, bi) in enumerate(F): dot = n[m] @ d; score[m, k] = np.where(dot > .12, dot + bi, dot - 1)
        if nm == 'head': dot = (n * rad).sum(1)[m]; po = (oval - fx) * 1.07 + fx; ins = np.array([cv2.pointPolygonTest(po.astype(np.float32).reshape(-1, 1, 2), (float(a), float(b)), False) >= 0 for a, b in c[m][:, :2]]) & (c[m][:, 2] > J['head'][2]) & (np.abs(th[m]) < 1.5); score[m, 6] = score[m, 0]; score[m, 0] = np.where(ins & (dot > -.05), dot + 1.6, -4)
    lab = score.argmax(1); r = np.random.default_rng(0)
    for it in range(40):
        q = np.zeros((nt, 7))
        for k in range(3): m = (A[:, k] >= 0) & (part[A[:, k]] == part); np.add.at(q, (np.where(m)[0], lab[A[m, k]]), .40)
        new = (score + q).argmax(1); f = r.random(nt) < .6; lab = np.where(f, new, lab)
    key = part * 10 + lab
    for it in range(12): # scraps join the piece next to them if they can be seen from there at all
        C = flood(A, key); a_ = np.bincount(C, ar); cnt = np.bincount(C); small = ((a_[C] < .0009) | (cnt[C] < 14)) & (key != 0)
        if not small.any(): break
        best = np.full(nt, -9.); to = key.copy()
        for k in range(3):
            j = A[:, k]; m = small & (j >= 0) & (C[j] != C) & ((part[j] == part) | (it > 8)) & (a_[C[j]] > a_[C]) & (key[j] != 0); s_ = np.where(m, np.where(part[j] == part, score[np.arange(nt), key[j] % 10], -4.) + .001 * a_[C[j]], -9); f = s_ > np.maximum(best, -.98 if it < 5 else np.where((cnt[C] < 5) | (a_[C] < .00025), -5., -1.5)); to[f] = key[j][f]; best[f] = s_[f]
        if (to == key).all(): break
        key = to
    C = flood(A, key)
    # flat coordinates of every piece, in metres
    uv = np.zeros((nt, 3, 2))
    def flat(sel, i, k):
        X = V[T[sel]]; d = dirs[i][k][0]; nm = name[i]
        if nm == 'head' and k == 0: q = X - ax; t = np.arctan2(q[..., 0], q[..., 2]); return np.stack([t * .088, -X[..., 1]], -1)
        up = np.array([0, 1., 0]) if abs(d[1]) < .9 and nm[:3] not in ('arm', 'han') else (un(J['hand_' + nm[-1]] - J['upperarm_' + nm[-1]]) if nm[:3] in ('arm', 'han') else Z); up = un(up - (up @ d) * d); rt = np.cross(up, d); return np.stack([X @ rt, -(X @ up)], -1)
    out = []; todo = [np.where(C == q)[0] for q in range(C.max() + 1)]
    while todo:
        sel = todo.pop(); i, k = divmod(key[sel[0]], 10); u = flat(sel, i, k); q = u - u.reshape(-1, 2).min(0); wh = q.reshape(-1, 2).max(0); g = 700. if name[i] in ('head',) or name[i][:4] == 'hand' else 420.
        o = np.argsort(-(n[sel] @ dirs[i][k][0])); bad, tot = cover(q[o] * g, o, int(wh[0] * g) + 3, int(wh[1] * g) + 3); over = np.zeros(len(sel), bool); over[o] = (bad > .35 * tot) & (tot > 3)
        if over.any() and not over.all():
            sub = np.zeros(nt, int) - 1; sub[sel[over]] = 1; sub[sel[~over]] = 2; c2 = flood(A, sub); ids = np.unique(c2[sel]); 
            if len(ids) > 1: todo += [sel[c2[sel] == a] for a in ids]; continue
        out.append((sel, i, k, q))
    de = {'head': 1.3, 'torso': 1., 'arm': .95, 'hand': 1.3, 'leg': .85, 'foot': .8, 'face': 4.2}; de.update(dens or {}); fc = de['face']; items = []
    for sel, i, k, q in out: f = fc if (name[i] == 'head' and k == 0 and ar[sel].sum() > .004) else de[name[i].split('_')[0]]; t_ = ar[sel].sum(); f *= .6 if t_ < .0004 else 1; q = q * f; wh = q.reshape(-1, 2).max(0); items.append([sel, q, wh])
    lo, hi, best = 200., 4000., None; room = room or (0, 0)
    for _ in range(15):
        s = (lo + hi) / 2; sz = [(int(np.ceil(w * s)) + 2 * pad + 1, int(np.ceil(h * s)) + 2 * pad + 1) for _, _, (w, h) in items]
        if max(max(a) for a in sz) > S: hi = s; continue
        p = rectpack.newPacker(rotation=True, pack_algo=rectpack.MaxRectsBssf, sort_algo=rectpack.SORT_LSIDE); [p.add_rect(*a, rid=i) for i, a in enumerate(sz)]
        bins = [(S, S - room[1], 0, room[1])] + ([(S - room[0], room[1], room[0], 0)] if room[0] else []) # the kept corner is top left; the rest goes under it and beside it
        [p.add_bin(*b[:2]) for b in bins]; p.pack(); r_ = p.rect_list()
        if len(r_) == len(items): best = (s, {a[5]: (a[1] + bins[a[0]][2], a[2] + bins[a[0]][3], a[3], a[4]) for a in r_}); lo = s
        else: hi = s
    s, B = best
    for i, (sel, q, (w, h)) in enumerate(items):
        x, y, bw, bh = B[i]; q = q * s; turned = (bw, bh) != (int(np.ceil(w * s)) + 2 * pad + 1, int(np.ceil(h * s)) + 2 * pad + 1)
        if turned: q = np.stack([h * s - q[..., 1], q[..., 0]], -1) # a quarter turn, not mirrored
        uv[sel] = (q + pad + (x, y)) / S
    ch = np.zeros(nt, int); [ch.__setitem__(it[0], i) for i, it in enumerate(items)]; use = sum(cv2.contourArea(cv2.convexHull((uv[it[0]].reshape(-1, 2) * S).astype(np.float32))) for it in items) / S / S; say('  sheet: pieces', len(items), 'pixels a metre', round(s), 'on the face', round(s * fc), 'filled about', round(use, 2)); return uv, (0, 0, *room), ch, part
