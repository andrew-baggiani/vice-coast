"""python see.py role [out.png]: a finished person as the game stores it, drawn without the game: poses, and the face at work"""
from load import *
import look, bake, base64, zlib, re
from fit import BONES, PAR, rot, un
from pieces import MORPHS
from PIL import Image
X_, Y_, Z_ = np.eye(3)
def unpack(path):
    s = open(path).read(); j = json.loads(s[s.index('{'):s.rindex('}') + 1]); b = np.frombuffer(zlib.decompress(base64.b64decode(j['z'])), np.uint8); p = 0; n = j['n']
    def und(cnt, w, bits):
        nonlocal p; o = []
        for _ in range(w):
            if bits == 16: a = b[p:p + cnt].astype(np.int64) | b[p + cnt:p + 2 * cnt].astype(np.int64) << 8; p += 2 * cnt; o.append(np.cumsum(a) & 65535)
            else: o.append(np.cumsum(b[p:p + cnt].astype(np.int64)) & 255); p += cnt
        return np.stack(o, 1)
    s8 = lambda a: np.where(a > 127, a - 256, a); V = np.array(j['lo']) + und(n, 3, 16) / 65535 * (np.array(j['hi']) - j['lo']); N = s8(und(n, 3, 8)) / 127; UV = und(n, 2, 16) / 65535; si = und(n, 4, 8); sw = und(n, 4, 8) / 255; part = und(n, 1, 8)[:, 0]; ao = und(n, 1, 8)[:, 0] / 255; I = und(sum(j['lod']), 1, 16)[:, 0]; ids = und(j['m'], 1, 16)[:, 0]; md = s8(und(j['m'], 39, 8)).reshape(-1, 13, 3) * np.array(j['ms'])[None, :, None] / 127; MD = np.zeros((n, 13, 3)); MD[ids] = md; L = []; o = 0
    for c in j['lod']: L.append(I[o:o + c].reshape(-1, 3)); o += c
    return dict(V=V, N=N, UV=UV, si=si, sw=sw, part=part, ao=ao, L=L, MD=MD, J=np.array(j['J']), tint=j['tint'])
def pose(c, Q={}, face={}): # Q local turns per bone, face amounts per shape
    V = c['V'].copy(); [V.__iadd__(c['MD'][:, MORPHS.index(k)] * a) for k, a in face.items()]; O, P = {}, {}
    for i, b in enumerate(BONES): p = PAR[b]; q = Q.get(b, np.eye(3)); O[b] = q if p is None else O[p] @ q; P[b] = c['J'][i] if p is None else P[p] + O[p] @ (c['J'][i] - c['J'][BONES.index(p)])
    A = np.stack([O[b] for b in BONES]); T = np.stack([P[b] - O[b] @ c['J'][i] for i, b in enumerate(BONES)]); M = (A[c['si']] * c['sw'][..., None, None]).sum(1); d = dict(c); d['V'] = np.einsum('vij,vj->vi', M, V) + (T[c['si']] * c['sw'][..., None]).sum(1); d['N'] = un_(np.einsum('vij,vj->vi', M, c['N'])); return d
un_ = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9); down = dict(upperarm_l=rot(Z_, -.62), upperarm_r=rot(Z_, .62), lowerarm_l=rot(un(np.array([1, .8, 0])), -.25), lowerarm_r=rot(un(np.array([1, -.8, 0])), -.25)); POSES = {'rest': {}, 'down': down, 'run': dict(upperarm_l=rot(X_, .9) @ rot(Z_, -.6), lowerarm_l=rot(un(np.array([1, .6, 0])), -.9), upperarm_r=rot(X_, -.7) @ rot(Z_, .6), lowerarm_r=rot(un(np.array([1, -.6, 0])), -.9), thigh_l=rot(X_, -1.0), calf_l=rot(X_, 1.0), thigh_r=rot(X_, .45), calf_r=rot(X_, .9), spine_02=rot(Y_, .2)), 'sit': dict(thigh_l=rot(X_, -1.45), thigh_r=rot(X_, -1.45), calf_l=rot(X_, 1.4), calf_r=rot(X_, 1.4), upperarm_l=rot(X_, -.6), upperarm_r=rot(X_, -.6)), 'arms up': dict(upperarm_l=rot(Z_, 1.7), upperarm_r=rot(Z_, -1.7), head=rot(Y_, .6))}
if __name__ == '__main__':
    r = sys.argv[1]; c = unpack(f'{REPO}/site/js/folk/x_{r}.js'); im = lambda k: np.asarray(Image.open(f'{REPO}/site/tex/p/x_{r}_{k}_1024.webp').convert('RGB')).astype(np.float32) / 255; c['A'] = im('a'); c['Nm'] = im('n'); meta = dict(dye={}); B = None; hd = c['J'][BONES.index('head')]; a = []
    F = [({}, .0), ({}, .75), (dict(blink=1), .0), (dict(smile=.9, squint=.25), .35), (dict(jaw=.75, wide=.9, browUp=.7), .35), (dict(teeth=.8, browDown=.9, squint=.5), -.35)]
    for f, y in F: a.append(look.shot(pose(c, {}, f), meta, B, y, W=400, H=470, r=.72, fov=26, up=.075)[..., :3])
    b = []
    for k, (q, y) in enumerate((('rest', .4), ('down', .5), ('down', 3.4), ('run', .9), ('sit', .7), ('arms up', .3))): d = pose(c, POSES[q]); d = dict(d, J=np.tile(np.array([[0, .86 if q != 'arms up' else 1.0, 0]]), (len(BONES), 1))); b.append(look.shot(d, meta, B, y, lod=0 if k else 0, W=400, H=620, r=4.6, fov=26, up=0.)[..., :3])
    z = np.vstack([np.hstack(a), np.hstack(b)]); look.cv2.imwrite(sys.argv[2] if len(sys.argv) > 2 else WK + r + '_see.png', z)
