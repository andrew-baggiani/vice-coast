"""Cuts seamless loops out of the recordings: one clean stride for walking and running, a long quiet stretch for standing."""
import numpy as np
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
from retarget import *
def avgq(L): # mean rotation of a stack [k, n, b, 4]
    r = L[0]; s = np.sign((L * r).sum(-1, keepdims=True)); s[s == 0] = 1; return un((L * s).mean(0))
def slerp(a, b, u): d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); t = np.arccos(d); s = np.sin(t); u = np.asarray(u)[..., None]; return un(np.where(s < 1e-5, a * (1 - u) + b * u, (np.sin((1 - u) * t) * a + np.sin(u * t) * b) / np.maximum(s, 1e-9)))
def stride(take, N=32, skip=.12, turn=14, back=1):
    """every step in the take, left ones mirrored onto right ones, averaged into one step; the stride is that step and its mirror image"""
    Q = cont(m2q(take.L)); p = take.p.copy(); W, P = fk(take.J, take.L, p); sg = .25 / take.dt; fw = W[:, 0, :, 2].copy(); fw[:, 1] = 0; fw = un(gaussian_filter1d(fw, sg, axis=0, mode='nearest')) # which way the hips are going
    d = gaussian_filter1d(((P[:, BI['foot_l']] - P[:, BI['foot_r']]) * fw).sum(1), 3); lim = .35 * np.percentile(np.abs(d), 98); gap = int(.2 / take.dt); a, _ = find_peaks(d, height=lim, distance=gap); b, _ = find_peaks(-d, height=lim, distance=gap); ev = sorted([(i, 0) for i in a] + [(i, 1) for i in b]); e0 = int(skip / take.dt); ev = [e for e in ev if e0 <= e[0] < take.n - e0]; steps = []; H = N // 2; vel = []; out = []
    for (i, si), (j, sj) in zip(ev, ev[1:]):
        if si == sj or j - i > .95 / take.dt: continue
        g = p[j] - p[i]; dist = np.hypot(g[0], g[2]); tn = np.arccos(np.clip((fw[i] * fw[j]).sum(), -1, 1)); off = np.arccos(np.clip((g[0] * fw[(i + j) // 2, 0] + g[2] * fw[(i + j) // 2, 2]) * back / max(dist, 1e-6), -1, 1))
        if np.degrees(tn) > turn or np.degrees(off) > 25: continue
        out.append((i, j, si, dist / ((j - i) * take.dt)))
    med = np.median([o[3] for o in out])
    for i, j, si, sp in out:
        if abs(sp / med - 1) > .22: continue
        q, r = resample(Q, p, np.linspace(i, j, H + 1)); g = r[-1] - r[0]; h = np.arctan2(g[0], g[2]) + (np.pi if back < 0 else 0); Y = aa([0, 1, 0], -h); q = q.copy(); q[:, 0] = m2q(Y @ q2m(q[:, 0])); r = r @ Y.T; vel.append(((j - i) * take.dt, r[-1, 2] - r[0, 2])); r = r.copy(); u = np.linspace(0, 1, H + 1); r[:, 2] -= r[0, 2] + (r[-1, 2] - r[0, 2]) * u; f = P[i:j + 1, [BI['foot_l'], BI['foot_r']]] @ Y.T; r[:, 0] -= f[:, :, 0].mean() # the line half way between the feet
        if si: q, r = mirror(q, r)
        steps.append((q, r))
    q = avgq(np.stack([s[0] for s in steps])); r = np.mean([s[1] for s in steps], 0); q = cont(q)
    # the end of a step has to be the mirror image of its beginning
    mq, mr = mirror(q[:1], r[:1]); u = np.linspace(0, 1, H + 1); w = (u ** 2 * (3 - 2 * u))[:, None]; t0, _ = mirror(q[-1:], r[-1:]); end = slerp(q[-1:], mq, np.full((1, NC), .5)); beg = mirror(end, r[:1])[0]; q = np.stack([un(q[k] + (beg[0] * np.sign((beg[0] * q[0]).sum(-1, keepdims=True)) - q[0]) * (1 - w[k]) + (end[0] * np.sign((end[0] * q[-1]).sum(-1, keepdims=True)) - q[-1]) * w[k]) for k in range(H + 1)]); y = (r[0] + r[-1] * [-1, 1, 1]) / 2; r = r + (y - r[0]) * (1 - w) + (y * [-1, 1, 1] - r[-1]) * w
    q2, r2 = mirror(q, r); Qo = cont(np.concatenate([q[:-1], q2[:-1]])); po = np.concatenate([r[:-1], r2[:-1]]); T_ = 2 * np.mean([v[0] for v in vel]); sp = np.mean([v[1] / v[0] for v in vel]); return dict(q=Qo, p=po, d=T_, v=float(sp), steps=len(steps), J=take.J)
def still(take, d, blend=.9, hz=3.2, fps=12, step=.25, lo=0, hi=None):
    """the calmest stretch of d seconds, its end melted into its beginning"""
    Q = cont(m2q(take.L)); p = take.p; n = int(d / take.dt); bl = int(blend / take.dt); W, P = fk(take.J, take.L, p); F = np.concatenate([P[:, BI['foot_l']], P[:, BI['foot_r']]], 1); best = None; hi = take.n if hi is None else int(hi / take.dt)
    for a in range(int(lo / take.dt), hi - n - bl, int(step / take.dt)):
        f = F[a:a + n + bl]; mv = np.abs(f - np.median(f, 0)).max(); e = np.linalg.norm(p[a:a + bl] - p[a + n:a + n + bl], axis=1).mean() + .25 * (1 - np.abs((Q[a:a + bl] * Q[a + n:a + n + bl]).sum(-1))).sum(1).mean() * 4; c = e + mv * 1.5
        if best is None or c < best[0]: best = (c, a, mv, e)
    c, a, mv, e = best; u = np.linspace(0, 1, bl); u = u * u * (3 - 2 * u); q = Q[a:a + n].copy(); r = p[a:a + n].copy(); q[:bl] = slerp(Q[a + n:a + n + bl], Q[a:a + bl], np.repeat(u[:, None], NC, 1)); r[:bl] = p[a + n:a + n + bl] * (1 - u[:, None]) + p[a:a + bl] * u[:, None]
    q = cont(q); sg = 1 / take.dt / (2 * np.pi * hz); s = 1 if (q[0] * q[-1]).sum(-1).min() > 0 else None
    fl = np.sign((q[0] * q[-1]).sum(-1)); qq = np.concatenate([q * fl[None, :, None] if 0 else q, q[:1]]); q = un(gaussian_filter1d(q, sg, axis=0, mode='wrap') if s else gaussian_filter1d(q, sg, axis=0, mode='nearest')); r = gaussian_filter1d(r, sg, axis=0, mode='wrap'); m = int(round(d * fps)); q, r = resample(np.concatenate([q, q[:1]]), np.concatenate([r, r[:1]]), np.arange(m) / m * n); r = r - np.array([r[:, 0].mean(), 0, r[:, 2].mean()]); return dict(q=q, p=r, d=d, v=0., at=a * take.dt, move=mv, seam=e, J=take.J)

def wild(c, k): # the same movement with more or less of it: {bone: factor}
    q = c['q'].copy()
    for b, f in k.items():
        for n in ([b] if b in BI else [b + '_l', b + '_r']): i = BI[n]; m = q[:, i] * np.sign((q[:, i] * q[0, i]).sum(1, keepdims=True)); m = un(m.mean(0)); R = q2m(m).T @ q2m(q[:, i]); d = m2q(R); d = d * np.sign(d[:, 3:]); a = 2 * np.arccos(np.clip(d[:, 3], -1, 1)); x = d[:, :3] / np.maximum(np.linalg.norm(d[:, :3], axis=1, keepdims=True), 1e-9); q[:, i] = m2q(q2m(m) @ np.stack([aa(x[j], a[j] * f) for j in range(len(q))]))
    return {**c, 'q': cont(q)}
def bend(c, k): # constant extra bend in world axes {bone: (degrees forward, turn, side)}
    W, P = fk(c['J'], q2m(c['q']), c['p']); L = q2m(c['q'])
    for b, (x, y, z) in k.items(): i = BI[b]; R = aa([1, 0, 0], np.radians(x)) @ aa([0, 1, 0], np.radians(y)) @ aa([0, 0, 1], np.radians(z)); q = PAR[i]; G = R @ W[:, i]; L[:, i] = (T(W[:, q]) @ G) if q >= 0 else G
    return {**c, 'q': cont(m2q(L))}
def floor(c, run=0): # soles back on the ground after the body has been changed, and the true speed of the planted foot
    W, P = fk(c['J'], q2m(c['q']), c['p']); J = c['J']; pts = [BI[b] for b in ('foot_l', 'foot_r', 'ball_l', 'ball_r')]; h = np.stack([P[:, b, 1] - J[b][1] for b in pts], 1); low = h.min(1); p = c['p'].copy(); n = len(p)
    if run: # touch down only where the foot is lowest, twice a stride
        m = (low <= np.roll(low, 1)) & (low <= np.roll(low, -1)); on = np.where(low < np.percentile(low, run))[0]; x = np.concatenate([on - n, on, on + n]); p[:, 1] -= gaussian_filter1d(np.interp(np.arange(n), x, np.tile(low[on], 3)), 1, mode='wrap')
    else: p[:, 1] -= gaussian_filter1d(low, .8, mode='wrap')
    W, P = fk(J, q2m(c['q']), p); v = []
    for b in ('ball_l', 'ball_r'): z = P[:, BI[b], 2]; y = P[:, BI[b], 1]; dz = -(np.roll(z, -1) - np.roll(z, 1)) / (2 * c['d'] / n); m = y < y.min() + .018; v.append(np.median(dz[m]))
    return {**c, 'p': p, 'v': float(np.mean(v))}
def plant(c): # both feet stay exactly where they stand
    J = c['J']; L = q2m(c['q']); p = c['p'].copy(); W, P = fk(J, L, p)
    for sd in 'lr':
        t, k, f, b = (BI[x + sd] for x in ('thigh_', 'calf_', 'foot_', 'ball_')); at = np.median(P[:, f], 0); at[1] = J[f][1]; F = W[:, f]; z = F[:, :, 2].mean(0); y = np.arctan2(z[0], z[2]); Wf = aa([0, 1, 0], y)
        for i in range(len(p)): Wt, Wk = limb(P[i, t], P[i, k], P[i, f], at, W[i, t], W[i, k]); L[i, t] = W[i, 0].T @ Wt; L[i, k] = Wt.T @ Wk; L[i, f] = Wk.T @ Wf; L[i, b] = np.eye(3)
    return {**c, 'q': cont(m2q(L))}
def turn_to(a, b): a, b = un(a), un(b); x = np.cross(a, b); s = np.linalg.norm(x); return np.eye(3) if s < 1e-9 else aa(x / s, np.arctan2(s, a @ b))
def limb(h, k, f, to, Wt, Wk): # two-bone reach, knee keeps pointing where it did
    u, l = k - h, f - k; l1, l2 = np.linalg.norm(u), np.linalg.norm(l); d = to - h; D = min(np.linalg.norm(d), (l1 + l2) * .9995); n = un(d); e = u - n * (u @ n); fw = Wt[:, 2]; e = e + .02 * (fw - n * (fw @ n)); e = un(e); a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); K = n * a + e * np.sqrt(max(l1 * l1 - a * a, 0)); R1 = turn_to(u, K); l_ = R1 @ l; R2 = turn_to(l_, n * D - K); return R1 @ Wt, R2 @ R1 @ Wk
def lower(c, dy, dz=0.): # knees bend, feet stay
    J = c['J']; L = q2m(c['q']); W, P = fk(J, L, c['p']); p = c['p'] - [0, dy, -dz]; _, N = fk(J, L, p)
    for sd in 'lr':
        t, k, f = (BI[x + sd] for x in ('thigh_', 'calf_', 'foot_'))
        for i in range(len(p)): Wt, Wk = limb(N[i, t], N[i, k], N[i, f], P[i, f], W[i, t], W[i, k]); L[i, t] = W[i, 0].T @ Wt; L[i, k] = Wt.T @ Wk; L[i, f] = Wk.T @ W[i, f]
    return {**c, 'q': cont(m2q(L)), 'p': p}
def gaze(c, k=.6, pitch=-2.): # the head keeps to the way ahead and moves k times as much; the neck shares it
    L = q2m(c['q']); W, P = fk(c['J'], L, c['p']); h, n, s = BI['head'], BI['neck_01'], BI['spine_03']; q = m2q(W[:, h]); q = un((q * np.sign((q * q[0]).sum(1, keepdims=True))).mean(0)); d = m2q(q2m(q).T @ W[:, h]); d = d * np.sign(d[:, 3:]); a = 2 * np.arccos(np.clip(d[:, 3], -1, 1)); v = d[:, :3] / np.maximum(np.linalg.norm(d[:, :3], axis=1, keepdims=True), 1e-9); H = aa([1, 0, 0], np.radians(-pitch)) @ q2m(np.concatenate([v * np.sin(a * k / 2)[:, None], np.cos(a * k / 2)[:, None]], 1)); N = q2m(slerp(m2q(W[:, s]), m2q(H), np.full(len(H), .55))); L[:, n] = T(W[:, s]) @ N; L[:, h] = T(N) @ H; return {**c, 'q': cont(m2q(L))}
def tall(c, dz=-.045, k=.995, most=.035): # stand up as straight as the longest step allows; hips back over the feet
    J = c['J']; L = q2m(c['q']); W, P = fk(J, L, c['p']); best = 0
    for dy in np.linspace(0, most, 36):
        r = max(np.linalg.norm(P[:, BI['foot_' + s]] - (P[:, BI['thigh_' + s]] + [0, dy, dz]), axis=1).max() / (np.linalg.norm(J[BI['calf_' + s]] - J[BI['thigh_' + s]]) + np.linalg.norm(J[BI['foot_' + s]] - J[BI['calf_' + s]])) for s in 'lr')
        if r <= k: best = dy
    return lower(c, -best, dz)
KNEE = ([-.10, -.05, 0, .04, .08, .13, .19, .27, .36, .44, .50, .56, .62], [26, 9, 4, 9, 14, 1, 1, .5, 0, .15, 11, 24, 40]) # how far a knee bends while its foot is down, by part of a stride since the heel landed; between .13 and .44 in shares from 'straight' to 'loaded'
def knee(u, load, straight):
    x, y = KNEE; y = np.array(y, float); m = (np.array(x) >= .13) & (np.array(x) <= .44); y[m] = straight + (load - straight) * y[m]; return np.interp((np.asarray(u) + .10) % 1 - .10, x, y)
def vault(c, load=17., straight=7., most=.05, toe=1.): # people walk over a nearly straight leg, their hips rise and fall with it; the recordings have everybody walking with bent knees
    J = c['J']; L = q2m(c['q']); W, P = fk(J, L, c['p']); n = len(L); p = c['p'].copy(); hip = P[:, 0]; B = {s: [BI[b + s] for b in ('thigh_', 'calf_', 'foot_', 'ball_')] for s in 'lr'}; u0 = np.arange(n) / n; Y = np.zeros(n); S = np.zeros(n); U = {}
    for k, s in enumerate('lr'):
        t, k_, f, b = B[s]; u = U[s] = (u0 - .5 * k) % 1; # a stride begins when the left foot is furthest forward, which is when its heel lands
        l1, l2 = np.linalg.norm(J[k_] - J[t]), np.linalg.norm(J[f] - J[k_]); D = np.sqrt(l1 ** 2 + l2 ** 2 + 2 * l1 * l2 * np.cos(np.radians(knee(u, load, straight)))); d = P[:, t] - P[:, f]; flat = d[:, 0] ** 2 + d[:, 2] ** 2; y = P[:, f, 1] + np.sqrt(np.maximum(D ** 2 - flat, .01)) - (P[:, t, 1] - hip[:, 1])
        v = (u + .5) % 1 - .5; w = np.clip((v + .03) / .09, 0, 1) * np.clip((.53 - u) / .09, 0, 1) * (u < .6) + 1e-6; w = w * w * (3 - 2 * w); Y += w * y; S += w
    Y = gaussian_filter1d(Y / S, 1.1, mode='wrap'); lo, hi = Y.min(), Y.max(); Y = lo + (Y - lo) * min(1, most / (hi - lo)); p[:, 1] = Y; _, N = fk(J, L, p)
    for s in 'lr':
        t, k_, f, b = B[s]; l1, l2 = np.linalg.norm(J[k_] - J[t]), np.linalg.norm(J[f] - J[k_]); u = U[s]; K = knee(u, load, straight); reach = lambda a: np.sqrt(l1 ** 2 + l2 ** 2 + 2 * l1 * l2 * np.cos(np.radians(a)))
        for i in range(n):
            to, Wf, Wb = P[i, f].copy(), W[i, f], W[i, b]; want = reach(K[i] if u[i] > .40 and u[i] < .62 else 3.5)
            if u[i] < .72: # pushing off: the heel comes up as far as this leg needs, over the toes
                R = 0
                while np.linalg.norm(to - N[i, t]) > want and R < 42: R += .5; Q = aa([1, 0, 0], np.radians(R)) @ W[i, f]; to = P[i, b] - Q @ (J[b] - J[f]); Wf = Q
            if np.linalg.norm(to - N[i, t]) > reach(3.5): to = N[i, t] + un(to - N[i, t]) * reach(3.5)
            Wt, Wk = limb(N[i, t], N[i, k_], N[i, f], to, W[i, t], W[i, k_]); L[i, t] = W[i, 0].T @ Wt; L[i, k_] = Wt.T @ Wk; L[i, f] = Wk.T @ Wf; L[i, b] = Wf.T @ Wb
    q = cont(m2q(L)); fl = np.sign((q[0] * q[-1]).sum(-1))[None, :, None]
    return {**c, 'q': cont(un(gaussian_filter1d(q, .55, axis=0, mode='wrap'))) if (fl > 0).all() else q, 'p': p}
