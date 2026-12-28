"""Atlas, shading data, detail levels and packing for one finished character."""
import numpy as np, cv2, json, zlib, base64, os, ctypes, mh, paint, hair, folds
CF = float
from pieces import *
from wardrobe import PART
import rectpack
from embreex import rtcore_scene as rs, rtcore as rc
from embreex.mesh_construction import TriangleMesh
_l = ctypes.CDLL('/tmp/meshopt.so'); _U = ctypes.POINTER(ctypes.c_uint); _F = ctypes.POINTER(ctypes.c_float); _z = ctypes.c_size_t; _c = ctypes.c_float; _v = ctypes.c_void_p # g++ -O3 -shared -fPIC over zeux/meshoptimizer src
_l.meshopt_simplifyWithAttributes.restype = _z; _l.meshopt_simplifyWithAttributes.argtypes = [_U, _U, _z, _F, _z, _z, _F, _z, _F, _z, _v, _z, _c, ctypes.c_uint, _F]
_l.meshopt_simplifySloppy.restype = _z; _l.meshopt_simplifySloppy.argtypes = [_U, _U, _z, _F, _z, _z, _v, _z, _c, _F]; _l.meshopt_optimizeVertexCache.argtypes = [_U, _U, _z, _z]; _P = lambda a, t: a.ctypes.data_as(t)
def simp(ix, pos, att, wt, n, err, lock=False): d = np.zeros(len(ix), np.uint32); e = _c(0); r = _l.meshopt_simplifyWithAttributes(_P(d, _U), _P(ix, _U), len(ix), _P(pos, _F), len(pos), 12, _P(att, _F), att.shape[1] * 4, _P(wt, _F), len(wt), None, n, err, 5 if lock else 4, ctypes.byref(e)); return d[:r].copy()
def sloppy(ix, pos, n): d = np.zeros(len(ix), np.uint32); e = _c(0); r = _l.meshopt_simplifySloppy(_P(d, _U), _P(ix, _U), len(ix), _P(pos, _F), len(pos), 12, None, n, 1e3, ctypes.byref(e)); return d[:r].copy()
def rim(ix, pos): # length of all open edges, counting points in the same place as one
    f = ix.reshape(-1, 3); u = np.unique(f); _, w = np.unique(np.round(pos[u] * 2000).astype(np.int64), axis=0, return_inverse=True); g = np.zeros(len(pos), np.int64); g[u] = w.reshape(-1); f2 = g[f]; e = np.concatenate([f2[:, [0, 1]], f2[:, [1, 2]], f2[:, [2, 0]]]); p = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e.sort(1); _, i, c = np.unique(e[:, 0] * (1 << 32) + e[:, 1], return_index=True, return_counts=True); o = p[i[c == 1]]; return float(np.linalg.norm(pos[o[:, 0]] - pos[o[:, 1]], axis=1).sum())
def vcache(ix, nv): d = np.zeros(len(ix), np.uint32); ix = np.ascontiguousarray(ix, np.uint32); _l.meshopt_optimizeVertexCache(_P(d, _U), _P(ix, _U), len(ix), nv); return d
SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../site'))
def _islands(m): # face groups whose texture boxes do not overlap
    c = m.comps(True); n = c.max() + 1; bx = np.zeros((n, 4)); u = m.UV; lo = u.min(1); hi = u.max(1)
    for k in range(2): b = np.full(n, 9.); np.minimum.at(b, c, lo[:, k]); bx[:, k] = b; b = np.full(n, -9.); np.maximum.at(b, c, hi[:, k]); bx[:, k + 2] = b
    g = np.arange(n); order = np.argsort(-(bx[:, 2] - bx[:, 0]) * (bx[:, 3] - bx[:, 1])); R = []
    for i in order:
        a = bx[i]; hit = None
        for r in R:
            b = r['b']; ox = min(a[2], b[2]) - max(a[0], b[0]); oy = min(a[3], b[3]) - max(a[1], b[1]); ar = max((a[2] - a[0]) * (a[3] - a[1]), 1e-9)
            if ox > 0 and oy > 0 and ox * oy / ar > .35: hit = r; break
        if hit: hit['i'].append(i); b = hit['b']; hit['b'] = [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
        else: R.append({'b': list(a), 'i': [i]})
    out = []
    for r in R: f = np.isin(c, r['i']); out.append((f, r['b']))
    if len(out) > 14: # many tiny scraps: keep together
        big = sorted(out, key=lambda q: -(q[1][2] - q[1][0]) * (q[1][3] - q[1][1])); keep = big[:12]; rest = big[12:]; f = np.any([q[0] for q in rest], 0); b = np.array([q[1] for q in rest]); keep.append((f, [b[:, 0].min(), b[:, 1].min(), b[:, 2].max(), b[:, 3].max()])); out = keep
    return out
def atlas(ms, S, dens):
    pad = max(2, S // 256); items = []
    for mi, m in enumerate(ms):
        for f, b in _islands(m): w = max(b[2] - b[0], .004); h = max(b[3] - b[1], .004); k = dens(m); items.append([mi, f, b, w * k * m.alb.shape[1] / 2048, h * k * m.alb.shape[0] / 2048])
    lo, hi = .02, 4.; best = None
    for _ in range(18):
        s = (lo + hi) / 2; p = rectpack.newPacker(rotation=False, pack_algo=rectpack.MaxRectsBssf); sz = [(max(3, int(np.ceil(i[3] * s * S))) + pad * 2, max(3, int(np.ceil(i[4] * s * S))) + pad * 2) for i in items]
        if max(max(q) for q in sz) > S: hi = s; continue
        for i, q in enumerate(sz): p.add_rect(*q, rid=i)
        p.add_bin(S, S); p.pack(); r = p.rect_list()
        if len(r) == len(items): best = (s, {q[5]: q[1:5] for q in r}); lo = s
        else: hi = s
    A = np.full((S, S, 3), .5, np.float32); N = np.zeros((S, S, 3), np.float32); N[..., :2] = .5; N[..., 2] = 1; newuv = [np.zeros_like(m.UV) for m in ms]
    for i, (mi, f, b, _, _) in enumerate(items):
        x, y, w, h = best[1][i]; m = ms[mi]; iw, ih = w - 2 * pad, h - 2 * pad; H, W = m.alb.shape[:2]; du = (b[2] - b[0]) / iw; dv = (b[3] - b[1]) / ih; du = max(du, 1e-6); dv = max(dv, 1e-6)
        U = (b[0] + (np.arange(w) - pad + .5) * du) * W - .5; V = (1 - b[3] + (np.arange(h) - pad + .5) * dv) * H - .5
        def samp(im):
            hh, ww = im.shape[:2]; fx, fy = du * ww, dv * hh; k = max(fx, fy); src = im
            if k > 1.3: src = cv2.GaussianBlur(im, (0, 0), sigmaX=max(.01, .42 * fx), sigmaY=max(.01, .42 * fy), borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REPLICATE)
            gx, gy = np.meshgrid(((U + .5) / W * ww - .5).astype(np.float32), ((V + .5) / H * hh - .5).astype(np.float32)); return cv2.remap(src, gx, gy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP if (b[0] < -.02 or b[2] > 1.02 or b[1] < -.02 or b[3] > 1.02) else cv2.BORDER_REPLICATE)
        c = samp(m.alb); A[y:y + h, x:x + w] = c[..., :3]
        if m.nor is not None: n = samp(m.nor); N[y:y + h, x:x + w, 0] = n[..., 0]; N[y:y + h, x:x + w, 1] = 1 - n[..., 1] # stored for v running down the image
        if c.shape[2] == 4: N[y:y + h, x:x + w, 2] = c[..., 3]
        uv = m.UV[f]; newuv[mi][f] = np.stack([(x + pad + (uv[..., 0] - b[0]) / du) / S, (y + pad + (b[3] - uv[..., 1]) / dv) / S], -1)
    # keep only texels that some triangle uses; everything else becomes a bleed of its neighbours, then a flat colour
    M = np.zeros((S, S), np.uint8)
    for u in newuv:
        for t in np.round(u * S * 16 - 8).astype(np.int32): cv2.fillConvexPoly(M, t, 1, cv2.LINE_8, 4)
    M = cv2.dilate(M, np.ones((2 * pad + 1,) * 2, np.uint8)); A = paint.grow(A, M.astype(bool), 8); far = cv2.dilate(M, np.ones((17, 17), np.uint8)) == 0; A[far] = A[~far].mean(0); N[M == 0, :2] = .5
    return A, N, newuv, best[0]
def ao(V, N, T, occ, rays=72, dist=5.):
    s = rs.EmbreeScene(); TriangleMesh(s, V[occ].astype(np.float32)); r = np.random.default_rng(1); hit = np.zeros(len(V)); 
    for k in range(rays):
        d = r.normal(size=V.shape); d /= np.linalg.norm(d, axis=1, keepdims=True); d = N + d * .98; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); o = V + N * .035 + d * .01; h = s.run(o.astype(np.float32), d.astype(np.float32), query='DISTANCE', dists=dist); hit += np.clip(1 - h / dist, 0, 1) ** .6 * (h < dist * .999)
    return 1 - hit / rays
def finish(name, B, ms, skin_alb, S=1024, budgets=(14000, 4500, 1300, 420), dens=None, head2=None, hi=False):
    folds.reveal(B, [m for q in ms for m in (q if isinstance(q, list) else [q])]); sk = B.skin(); sk.alb = skin_alb; g = paint.gray(skin_alb); sk.nor = paint.height_normal(g - paint.blur(g, 7), 7.); sk.tint = False; ms = [sk] + [m for q in ms for m in (q if isinstance(q, list) else [q])]
    for i, m in enumerate(ms):
        if m.kind == 'cloth': folds.apply(B, m, sum(map(ord, name)) * 7 + i, .6 if m.nor is not None and np.ptp(m.nor[..., 0]) > .3 else 1.)
    D = dict(skin=.95, cloth=.46, shoes=.26, hair=.36, hat=.3, brow=.6, lash=.5, mouth=.16, eye=.55, metal=.1, glass=.1, extra=.3); 
    if dens: D.update(dens)
    # the face gets the most texels
    hd = sk.UV.mean(1)[:, 0] > .635; hd &= (sk.UV.mean(1)[:, 1] > .14) & (sk.UV.mean(1)[:, 1] < .84); a, b = sk.sub(hd), sk.sub(~hd)
    for q in (a, b): q.alb, q.nor, q.tint = sk.alb, sk.nor, False
    a.tag = 'head'; b.tag = 'limb'; ms = [a, b] + ms[1:]; A, N_, UV, k = atlas(ms, S, lambda m: D['skin'] if m.tag == 'head' else .30 if m.tag == 'limb' else D[m.kind]); out = []; base = 0
    P, No, Uv, Sw, Md, Pt, Ao, Tr, Kd = [], [], [], [], [], [], [], [], []
    for m, uv in zip(ms, UV):
        n = m.normals()
        if m.kind == 'hair' and hasattr(m, 'round'): c = m.V - m.centre; c /= np.linalg.norm(c, axis=1, keepdims=True); n = n * np.sign((n * c).sum(1, keepdims=True) + 1e-6); n = hair.norm(n * (1 - m.round) + c * m.round)
        q = np.round(uv.reshape(-1, 2) * 8192).astype(np.int64); key = m.F.reshape(-1).astype(np.int64) * 8193 * 8193 * 16 + q[:, 0] * 8193 * 16 + q[:, 1] * 16 + np.repeat(m.part, 3); _, first, inv = np.unique(key, return_index=True, return_inverse=True); vi = m.F.reshape(-1)[first]
        P.append(m.V[vi]); No.append(n[vi]); Uv.append(uv.reshape(-1, 2)[first]); Sw.append(m.SW[vi]); Md.append(m.MD[vi] if m.MD is not None else np.zeros((len(vi), len(MORPHS), 3))); Pt.append(np.repeat(m.part, 3)[first]); Ao.append(m.ao[vi] if hasattr(m, 'ao') else m.geo[vi] if hasattr(m, 'geo') else np.ones(len(vi))); Tr.append(inv.reshape(-1, 3) + base); Kd.append((base, base + len(vi), m)); base += len(vi)
    V, N, UVv, SW, MD, PT, A0 = map(np.concatenate, (P, No, Uv, Sw, Md, Pt, Ao)); T = np.concatenate(Tr); solid = np.concatenate([np.full(len(t), k[2].kind in ('skin', 'cloth', 'shoes', 'hat', 'extra')) for t, k in zip(Tr, Kd)]); O = ao(V, N, T, T[solid]); O = np.where(PT == PART['mouth'], np.maximum(O, .5) , O); O = np.clip(O, .05, 1) * A0
    for lo, hi_, m in Kd:
        if m.kind in ('brow', 'lash'): O[lo:hi_] = 1
        if m.kind == 'mouth': z = V[lo:hi_, 2]; O[lo:hi_] = (.30 + .66 * mh.sst(z.max() - .62, z.max() - .10, z)) * (1 if m.tag == 'teeth' else .8) # light only reaches the front
        if m.kind == 'eye': r = np.abs(V[lo:hi_, 1] - B.J['eye_l'][1]); O[lo:hi_] = np.clip(1.05 - mh.sst(.02, .16, V[lo:hi_, 1] - B.J['eye_l'][1]) * .55 - r * .5, .3, 1)
    # detail levels are index lists into the same vertices
    att = np.hstack([N * .6, UVv * 1.5]).astype(np.float32); wt = np.array([1, 1, 1, 1, 1], np.float32); L = []; pos = V.astype(np.float32)
    share = {0: dict(head=1., limb=.7, cloth=1., hair=1., shoes=.5, mouth=.10, eye=1., brow=1., lash=1., hat=1., metal=1., glass=1.), 1: dict(head=.9, limb=.5, cloth=1., hair=.8, shoes=.45, mouth=0, eye=.6, brow=.5, lash=0, hat=.7, metal=.2, glass=.7), 2: dict(head=.7, limb=.5, cloth=1., hair=.7, shoes=.5, mouth=0, eye=0, brow=0, lash=0, hat=.7, metal=0, glass=.5), 3: dict(head=.6, limb=.4, cloth=1., hair=.6, shoes=.4, mouth=0, eye=0, brow=0, lash=0, hat=.7, metal=0, glass=0)}
    for lv, bud in enumerate(budgets):
        cnt = [len(t) * share[lv]['mouth' if m.kind == 'mouth' else m.tag or m.kind if (m.tag or m.kind) in share[lv] else 'cloth'] for t, (_, _, m) in zip(Tr, Kd)]; whole = [lv == 0 and (m.kind == 'cloth' and len(t) <= 4300 or getattr(m, 'keep', False)) for t, (_, _, m) in zip(Tr, Kd)]; f = min(1, max(bud - .55 * sum(len(t) for t, w, k in zip(Tr, whole, Kd) if w and k[2].kind == 'cloth'), bud * .5) / max(sum(c for c, w in zip(cnt, whole) if not w), 1)); R = [] # small garments stay as they are up close
        for t, c, (lo, hi_, m), w in zip(Tr, cnt, Kd, whole):
            if c <= 0: continue
            k = max(8, int(c * f)); ix = t.reshape(-1).astype(np.uint32)
            if w: k = len(t)
            if m.kind == 'mouth': k = min(len(t), (1300 if m.tag == 'teeth' else 260) if bud > 20000 else (700 if m.tag == 'teeth' else 120)); ix = simp(ix, pos, att[:, 3:].copy(order='C'), np.array([.2, .2], np.float32), k * 3, .02); R.append(vcache(ix, len(V))); continue
            if k < len(t) * .98:
                if m.kind == 'hair' and hasattr(m, 'ao') and lv < 3: # generated cards: thin out whole cards, not corners
                    seg = next((q for q in range(2, min(41, len(t)), 2) if t[q:].min() > t[:q].max()), 8 if len(t) % 8 == 0 else 6); nc = len(t) // seg; t = t[:nc * seg]; keep = np.sort(np.random.default_rng(3).permutation(nc)[:max(6, int(nc * k / len(t)))]); ix = t.reshape(nc, seg, 3)[keep].reshape(-1).astype(np.uint32)
                else:
                    ix = simp(ix, pos, att, wt, k * 3, .35 if lv < 2 else 1.5, m.kind == 'cloth' and lv < 2); n = len(ix) # collars and hems keep their edge
                    if m.kind == 'cloth' and lv < 3: # no holes: ask for more triangles until the garment keeps its area and gains no open edges
                        ar = lambda i: np.linalg.norm(np.cross(pos[i[1::3]] - pos[i[::3]], pos[i[2::3]] - pos[i[::3]]), axis=1).sum(); full = t.reshape(-1).astype(np.uint32); q = k; a0, b0 = ar(full), rim(full, pos); ka, kb = ((.985, .30), (.96, 1.5), (.90, 8.))[lv]
                        while (ar(ix) < a0 * ka or rim(ix, pos) > b0 + kb) and q < len(t) * .9: q = int(q * 1.3) + 8; ix = simp(full, pos, att, wt, q * 3, (.12, .25, .8)[lv], lv < 2)
                        n = len(ix); k = max(k, q)
                    if n > k * 3 * 1.5 and lv >= 1: q = sloppy(np.ascontiguousarray(t.reshape(-1), np.uint32), pos, k * 3); ix = q if len(q) else ix
            R.append(vcache(ix, len(V)))
        L.append(np.concatenate(R).reshape(-1, 3))
    u = np.unique(np.concatenate(L)); rm = np.full(len(V), -1); used = []; seen = np.zeros(len(V), bool)
    for l in L:
        for i in l.reshape(-1):
            if not seen[i]: seen[i] = True; used.append(i)
    used = np.array(used); rm[used] = np.arange(len(used)); L = [rm[l] for l in L]; V, N, UVv, SW, MD, PT, O = (x[used] for x in (V, N, UVv, SW, MD, PT, O)); top = np.argsort(-SW, 1)[:, :4]; w = np.take_along_axis(SW, top, 1); w /= w.sum(1, keepdims=True); w8 = np.round(w * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); gy = V[:, 1].min(); J = np.array([B.J[b] for b in BONES]); off = np.array([0, gy, 0]); tint = sorted({int(p) for m in ms if m.tint for p in np.unique(m.part)})
    return dict(name=name, V=(V - off) * .1, N=N, UV=UVv, si=top, sw=w8, part=PT, ao=O, L=L, J=(J - off) * .1, MD=MD * .1, A=A, Nm=N_, tint=tint, scale=k)
def enc(a, bits): # difference filter then byte planes: small after deflate
    a = np.asarray(a).astype(np.int64); a = a.reshape(len(a), -1); o = []
    for c in range(a.shape[1]):
        d = np.diff(a[:, c], prepend=0) & ((1 << bits) - 1); o.append((d & 255).astype(np.uint8).tobytes())
        if bits == 16: o.append((d >> 8).astype(np.uint8).tobytes())
    return b''.join(o)
def pack(c, path, meta=None):
    V = c['V']; lo, hi = V.min(0), V.max(0); q = np.round((V - lo) / (hi - lo) * 65535); n = len(V); mv = np.abs(c['MD']).max((1, 2)) > 1e-4; ids = np.where(mv)[0]; M = c['MD'][ids]; sc = np.abs(M).max((0, 2)) + 1e-9; blob = enc(q, 16) + enc(np.round(c['N'] * 127).astype(np.int64) & 255, 8) + enc(np.round(np.clip(c['UV'], 0, 1) * 65535), 16) + enc(c['si'], 8) + enc(c['sw'], 8) + enc(c['part'], 8) + enc(np.round(c['ao'] * 255), 8); I = np.concatenate([l.reshape(-1) for l in c['L']]); assert n < 65536; blob += enc(I, 16) + enc(ids, 16) + enc(np.round(M / sc[None, :, None] * 127).reshape(len(ids), -1).astype(np.int64) & 255, 8); z = zlib.compress(blob, 9)
    h = dict(id=c['name'], n=n, lo=lo.round(5).tolist(), hi=hi.round(5).tolist(), lod=[len(l) * 3 for l in c['L']], J=c['J'].round(5).tolist(), m=len(ids), ms=sc.round(6).tolist(), tint=c['tint'], len=len(blob)); h.update(meta or {}); os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write('export default ' + json.dumps(h, separators=(',', ':'))[:-1] + ',"z":"' + base64.b64encode(z).decode() + '"}\n'); return len(z)
def save_tex(c, stem, sizes, q=86):
    from PIL import Image
    for s in sizes:
        for k, im in (('a', c['A']), ('n', c['Nm'])): i = cv2.resize(im, (s, s), interpolation=cv2.INTER_AREA) if im.shape[0] != s else im; Image.fromarray((i * 255 + .5).clip(0, 255).astype(np.uint8)).save(f'{stem}_{k}_{s}.webp', quality=q if k == 'a' else 88, method=6)
