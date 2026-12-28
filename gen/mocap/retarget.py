"""Puts a recording of a real person onto the game's skeleton: joint by joint, with feet that stay where they were put down."""
import numpy as np, json, re, zlib, base64, os
from scipy.ndimage import gaussian_filter1d
import bvh
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(HERE, '../../site/js')
def js(f): return json.loads(re.search(r'export default (\{.*\})', open(f).read(), re.S).group(1))
C = js(f'{SITE}/clips.js'); BONES = C['bones']; PAR = C['par']; NC = C['core']; BI = {b: i for i, b in enumerate(BONES)}
def rest(w): return np.array(js(f'{SITE}/folk/{w}.js')['J'], float)
# ---- small rotation toolbox: matrices inside, quaternions (x y z w) at the door
def un(v): return v / np.linalg.norm(v, axis=-1, keepdims=True)
def frame(d, a): d = un(np.asarray(d, float)); a = np.asarray(a, float); a = un(a - d * (a @ d)); return np.stack([d, a, np.cross(d, a)], 1)
def m2q(M):
    M = np.asarray(M); t = np.trace(M, axis1=-2, axis2=-1); q = np.empty(M.shape[:-2] + (4,)); c = np.stack([M[..., 0, 0], M[..., 1, 1], M[..., 2, 2], t], -1).argmax(-1)
    for k in range(4):
        m = c == k
        if not m.any(): continue
        A = M[m]; tt = t[m]
        if k == 3: q[m] = np.stack([A[:, 2, 1] - A[:, 1, 2], A[:, 0, 2] - A[:, 2, 0], A[:, 1, 0] - A[:, 0, 1], 1 + tt], -1)
        else: i, j, l = k, (k + 1) % 3, (k + 2) % 3; r = np.empty((len(A), 4)); r[:, i] = 1 - tt + 2 * A[:, i, i]; r[:, j] = A[:, j, i] + A[:, i, j]; r[:, l] = A[:, l, i] + A[:, i, l]; r[:, 3] = A[:, l, j] - A[:, j, l]; q[m] = r
    return un(q)
def q2m(q): x, y, z, w = np.moveaxis(un(np.asarray(q, float)), -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)
def aa(a, t): a = un(np.asarray(a, float)); t = np.asarray(t, float); q = np.concatenate([np.broadcast_to(a, t.shape + (3,)) * np.sin(t / 2)[..., None], np.cos(t / 2)[..., None]], -1); return q2m(q)
def cont(Q): Q = Q.copy(); s = np.sign((Q[:-1] * Q[1:]).sum(-1)); s[s == 0] = 1; Q[1:] *= np.cumprod(s, 0)[..., None]; return Q
T = lambda M: np.swapaxes(M, -1, -2)
# ---- the recording's own resting frames, measured from the files: limb direction and hinge
S20, C20 = np.sin(np.radians(20)), np.cos(np.radians(20)); NAMES = {'pelvis': 'Hips', 'spine_01': 'LowerBack', 'spine_02': 'Spine', 'spine_03': 'Spine1', 'neck_01': 'Neck', 'head': 'Head'}
def aligns(J):
    A = {b: np.eye(3) for b in NAMES}
    for s, x, L in (('l', 1, 'Left'), ('r', -1, 'Right')):
        g = lambda b: J[BI[f'{b}_{s}']]; ld = [x * S20, -C20, 0]; la = [C20, x * S20, 0]
        A['thigh_' + s] = frame(ld, la) @ frame(g('calf') - g('thigh'), [1, 0, 0]).T; A['calf_' + s] = frame(ld, la) @ frame(g('foot') - g('calf'), [1, 0, 0]).T
        o = g('ball') - g('foot'); y = np.radians(3.8) * x - np.arctan2(o[0], o[2]); A['foot_' + s] = A['ball_' + s] = aa([0, 1, 0], y)
        u, f = un(g('lowerarm') - g('upperarm')), un(g('hand') - g('lowerarm')); h = un(np.cross(u, f)); e = [0, -.867 * x, .5 * x]
        A['upperarm_' + s] = frame([x, 0, 0], e) @ frame(u, h).T; A['lowerarm_' + s] = frame([x, 0, 0], e) @ frame(f, h).T
        A['hand_' + s] = frame([x, 0, 0], [0, 0, 1]) @ frame(g('middle_01') - g('hand'), g('index_01') - g('pinky_01')).T
        NAMES.update({f'thigh_{s}': L + 'UpLeg', f'calf_{s}': L + 'Leg', f'foot_{s}': L + 'Foot', f'ball_{s}': L + 'ToeBase', f'clavicle_{s}': L + 'Shoulder', f'upperarm_{s}': L + 'Arm', f'lowerarm_{s}': L + 'ForeArm', f'hand_{s}': L + 'FingerBase'})
    return A
def fk(J, L, p): # local matrices -> world matrices and joint places
    n = len(L); W = np.empty((n, NC, 3, 3)); P = np.empty((n, NC, 3))
    for b in range(NC):
        q = PAR[b]
        if q < 0: W[:, b] = L[:, b]; P[:, b] = p
        else: W[:, b] = W[:, q] @ L[:, b]; P[:, b] = P[:, q] + W[:, q] @ (J[b] - J[q])
    return W, P
def loc(W): L = W.copy(); [L.__setitem__((slice(None), b), T(W[:, PAR[b]]) @ W[:, b]) for b in range(NC) if PAR[b] >= 0]; return L
class Take:
    """one recording on one body: L local rotations, p pelvis, both facing +z"""
    def __init__(s, n, who='cal', a=0, b=None, rate=1., travel=1, lean=0., head=0., hz=9., sole=None, air=0, headyaw=0., tilt=0., palm=None, hand=.4):
        B = bvh.Bvh(n); f = slice(int(a * 120), None if b is None else int(b * 120)); I = B.id; s.J = J = rest(who); A = aligns(J); G, P = B.G[f], B.P[f]; s.dt = 1 / 120 / rate; m = len(G)
        hip = P[:, I['LeftUpLeg']] - P[:, I['RightUpLeg']]; fw = np.cross(un(hip), [0, 1., 0]); d = P[-1, 0] - P[0, 0]; h = np.arctan2(d[0], d[2]) if travel else np.arctan2(fw[:, 0].mean(), fw[:, 2].mean()); 
        if travel < 0: h += np.pi
        Y = aa([0, 1, 0], -h); G = Y @ G; P = P @ Y.T; W = np.empty((m, NC, 3, 3))
        for b_ in range(NC): k = BONES[b_]; W[:, b_] = G[:, I[NAMES[k]]] @ A.get(k, np.eye(3))
        for sd in 'lr': W[:, BI['clavicle_' + sd]] = W[:, BI['spine_03']]
        leg = lambda q, i, j, k_: np.linalg.norm(q[i] - q[j]) + np.linalg.norm(q[j] - q[k_]); src = np.linalg.norm(B.off[I['LeftLeg']]) + np.linalg.norm(B.off[I['LeftFoot']]); s.k = leg(J, BI['thigh_l'], BI['calf_l'], BI['foot_l']) / src
        s.p = P[:, 0] * s.k; s.W = W; s.foot0 = P[:, [I['LeftFoot'], I['RightFoot']]] * s.k; s.toe0 = P[:, [I['LeftToeBase'], I['RightToeBase']]] * s.k
        # shoes: every person's markers sit a little differently, so 'flat on the floor' is learnt from the moments a foot stands still
        for i, sd in enumerate('lr'):
            for k_, R in zip(('foot_', 'ball_'), sole[i] if sole else level(W, s, i, sd)): W[:, BI[k_ + sd]] = W[:, BI[k_ + sd]] @ R
        # posture: how far this person's back and head lean is set by hand, everything else is theirs
        for k_, v in (('spine_01', lean * .3), ('spine_02', lean * .65), ('spine_03', lean)):
            if v: R = aa([1, 0, 0], np.radians(v)); [W.__setitem__((slice(None), BI[c]), R @ W[:, BI[c]]) for c in ([k_] if k_ != 'spine_03' else ['spine_03', 'clavicle_l', 'clavicle_r'])]
        if headyaw or tilt: W[:, BI['head']] = aa([0, 1, 0], np.radians(headyaw)) @ aa([0, 0, 1], np.radians(tilt)) @ W[:, BI['head']]; W[:, BI['neck_01']] = aa([0, 1, 0], np.radians(headyaw * .5)) @ W[:, BI['neck_01']]
        if head: W[:, BI['neck_01']] = aa([1, 0, 0], np.radians(head * .5)) @ W[:, BI['neck_01']]; W[:, BI['head']] = aa([1, 0, 0], np.radians(head)) @ W[:, BI['head']]
        # the wrist's twist belongs to the whole lower arm
        for sd in 'lr':
            u, h_ = BI['lowerarm_' + sd], BI['hand_' + sd]; ax = un(J[h_] - J[u]); x = 1 if sd == 'l' else -1
            if palm is not None: # which way the palms face when the arms hang: 0 = towards the thigh, 90 = backwards
                d_ = un(J[BI['middle_01_' + sd]] - J[h_]); k_ = J[BI['index_01_' + sd]] - J[BI['pinky_01_' + sd]]; n_ = un(np.cross(d_, k_)); n_ = n_ if n_[0] * x < 0 else -n_; a_ = W[:, u] @ ax; pn = W[:, h_] @ n_; m_ = np.array([-x * np.cos(np.radians(palm)), 0, -np.sin(np.radians(palm))]); flat = lambda v: un(v - a_ * (v * a_).sum(1, keepdims=True)); A_, B_ = flat(pn), flat(np.broadcast_to(m_, pn.shape)); g_ = np.arctan2((np.cross(A_, B_) * a_).sum(1), (A_ * B_).sum(1)); g_ = np.arctan2(np.sin(g_).mean(), np.cos(g_).mean()); W[:, h_] = np.stack([aa(v, g_) for v in a_]) @ W[:, h_]
            R = m2q(T(W[:, u]) @ W[:, h_]); t = 2 * np.arctan2(R[:, :3] @ ax, R[:, 3]); t = (t + np.pi) % (2 * np.pi) - np.pi; W[:, u] = W[:, u] @ aa(ax, t * .5)
            q = m2q(T(W[:, u]) @ W[:, h_]); q = q * np.sign(q[:, 3:]); a = 2 * np.arccos(np.clip(q[:, 3], -1, 1)); v = q[:, :3] / np.maximum(np.linalg.norm(q[:, :3], axis=1, keepdims=True), 1e-9); half = a * hand / 2; W[:, h_] = W[:, u] @ q2m(np.concatenate([v * np.sin(half)[:, None], np.cos(half)[:, None]], 1)) # two markers on a hand exaggerate how far it bends
        q = cont(m2q(loc(W))); sg = 120 / (2 * np.pi * hz); s.L = q2m(gaussian_filter1d(q, sg, axis=0, mode='nearest')); s.p = gaussian_filter1d(s.p, sg, axis=0, mode='nearest'); s.foot0 = gaussian_filter1d(s.foot0, sg, axis=0, mode='nearest'); s.n = m; s.air = air; s.ground()
    def ground(s): # soles on the floor: always when walking, only while a foot is down when running
        W, P = fk(s.J, s.L, s.p); pts = [BI[b] for b in ('foot_l', 'foot_r', 'ball_l', 'ball_r')]; low = np.min([P[:, b, 1] - s.J[b][1] for b in pts], 0)
        if s.air:
            v = np.stack([np.linalg.norm(np.gradient(s.toe0[:, i], s.dt, axis=0), axis=1) for i in (0, 1)], 1); on = np.where(v.min(1) < s.air)[0]; low = np.interp(np.arange(s.n), on, low[on])
        s.p[:, 1] -= gaussian_filter1d(low, .02 / s.dt, mode='nearest')
def level(W, s, i, sd):
    v = np.linalg.norm(np.gradient(gaussian_filter1d(s.toe0[:, i], 2, axis=0), s.dt, axis=0), axis=1) + np.linalg.norm(np.gradient(gaussian_filter1d(s.foot0[:, i], 2, axis=0), s.dt, axis=0), axis=1); m = v <= max(.25, np.percentile(v, 8)); out = []
    for k in ('foot_', 'ball_'):
        q = m2q(W[m, BI[k + sd]]); q = q * np.sign((q * q[0]).sum(1, keepdims=True)); M = q2m(un(q.mean(0))); u = M[:, 1]; ax = np.cross(u, [0, 1., 0]); l = np.linalg.norm(ax); R = aa(ax / max(l, 1e-9), np.arctan2(l, u[1])) if l > 1e-6 else np.eye(3); out.append(M.T @ R @ M)
    return out
def sole(n, **k): # borrow the soles from another take of the same person
    t = Take.__new__(Take); B = bvh.Bvh(n); J = rest(k.get('who', 'cal')); A = aligns(J); I = B.id; W = np.stack([B.G[:, I[NAMES[b]]] @ A.get(b, np.eye(3)) for b in BONES[:NC]], 1); t.dt = 1 / 120 / k.get('rate', 1); t.foot0 = B.P[:, [I['LeftFoot'], I['RightFoot']]]; t.toe0 = B.P[:, [I['LeftToeBase'], I['RightToeBase']]]; return [level(W, t, i, sd) for i, sd in enumerate('lr')]
MIR = [BI[b[:-2] + ('_r' if b.endswith('_l') else '_l')] if b.endswith(('_l', '_r')) else BI[b] for b in BONES[:NC]]
def mirror(Q, p): return Q[:, MIR] * [1, -1, -1, 1], p * [-1, 1, 1]
def resample(Q, p, t): # t in frames, may be fractional
    i = np.clip(np.floor(t).astype(int), 0, len(Q) - 2); f = np.clip(t - i, 0, 1)[:, None]; return un(Q[i] * (1 - f[..., None]) + Q[i + 1] * f[..., None]), p[i] * (1 - f) + p[i + 1] * f
