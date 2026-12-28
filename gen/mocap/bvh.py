"""Reads the CMU motion capture recordings (BVH conversion by Bruce Hahne) and works out where every joint is."""
import numpy as np, os
SRC = os.environ.get('CMU', '/home/claude/mocap/cmu/data'); UNIT = .056444 # one unit of these files in metres
def path(n): return f'{SRC}/{int(n.split("_")[0]):03d}/{n}.bvh'
class Bvh:
    def __init__(s, n):
        L = open(path(n)).read().split('\n'); s.name = []; s.par = []; s.off = []; s.ch = []; st = []; i = 0; end = 0
        while not L[i].startswith('MOTION'):
            t = L[i].split()
            if t and t[0] in ('ROOT', 'JOINT'): s.name.append(t[1]); s.par.append(st[-1] if st else -1); st.append(len(s.name) - 1)
            elif t and t[0] == 'End': end = 1
            elif t and t[0] == 'OFFSET':
                if end: s.tip = getattr(s, 'tip', {}); s.tip[st[-1]] = np.array(t[1:4], float)
                else: s.off.append(np.array(t[1:4], float))
            elif t and t[0] == 'CHANNELS': s.ch.append([c for c in t[2:]])
            elif t and t[0] == '}':
                if end: end = 0
                else: st.pop()
            i += 1
        s.n = int(L[i + 1].split()[1]); s.dt = 1 / 120; D = np.array([l.split() for l in L[i + 3:i + 3 + s.n] if l.strip()], float); s.n = len(D); s.D = D; s.id = {k: j for j, k in enumerate(s.name)}
        s.off = np.array(s.off) * UNIT; N = len(s.name); R = np.zeros((s.n, N, 3, 3)); c = 0
        for j in range(N):
            M = np.repeat(np.eye(3)[None], s.n, 0)
            for q in s.ch[j]:
                v = D[:, c]; c += 1
                if q.endswith('position'):
                    if j == 0: s.root = getattr(s, 'root', np.zeros((s.n, 3))); s.root[:, 'XYZ'.index(q[0])] = v * UNIT
                else: M = M @ axis('XYZ'.index(q[0]), np.radians(v))
            R[:, j] = M
        s.L = R; s.G = np.zeros_like(R); s.P = np.zeros((s.n, N, 3))
        for j in range(N):
            p = s.par[j]
            if p < 0: s.G[:, j] = R[:, j]; s.P[:, j] = s.root
            else: s.G[:, j] = s.G[:, p] @ R[:, j]; s.P[:, j] = s.P[:, p] + (s.G[:, p] @ s.off[j])
def axis(a, t):
    c, s = np.cos(t), np.sin(t); M = np.zeros(t.shape + (3, 3)); M[..., a, a] = 1; b, d = (a + 1) % 3, (a + 2) % 3; M[..., b, b] = c; M[..., d, d] = c; M[..., d, b] = s; M[..., b, d] = -s; return M
