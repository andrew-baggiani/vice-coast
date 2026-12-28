"""Close-ups of finished characters from three sides, without a browser or a build: python3 look.py bigman,cop1 [out.png]. Half a minute each."""
import sys, os, time, pickle, numpy as np, cv2
import bake, cast, paint
from wardrobe import PART
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
K = {v: k for k, v in PART.items()}
def tex(im, uv):
    h, w = im.shape[:2]; n = len(uv); C = 4096
    if not n: return np.zeros((0, im.shape[2]), np.float32)
    k = -(-n // C) * C; q = np.zeros((k, 2), np.float32); q[:n] = uv; q = q.reshape(-1, C, 2); return cv2.remap(im, (q[..., 0] * w - .5) % w, (q[..., 1] * h - .5) % h, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).reshape(k, -1)[:n]
def shot(c, meta, B, yaw, lod=0, W=440, H=520, r=.86, fov=30, up=.05):
    V, N, UV, T = c['V'], c['N'], c['UV'], c['L'][lod]; s = rs.EmbreeScene(); TriangleMesh(s, V[T].astype(np.float32)); dye = np.ones((len(V), 3))
    for p in np.unique(c['part']):
        d = meta['dye'].get(K[p]); m = c['part'] == p
        if p in c['tint'] and d: dye[m] = paint.lin(paint.hexc(d)) * 2
    hd = c['J'][[i for i, b in enumerate(bake.BONES) if b == 'head'][0]] + [0, up, 0]; f = np.array([np.sin(yaw), .0, np.cos(yaw)]); eye = hd + f * r + [0, .05, 0]; z = hd - eye; z /= np.linalg.norm(z); x = np.cross(z, [0, 1, 0]); x /= np.linalg.norm(x); y = np.cross(x, z); t = np.tan(np.radians(fov / 2)); SS = 2; w, h = W * SS, H * SS
    px, py = np.meshgrid(((np.arange(w) + .5) / w * 2 - 1) * t * w / h, (1 - (np.arange(h) + .5) / h * 2) * t); D = (z + px[..., None] * x + py[..., None] * y).reshape(-1, 3); D /= np.linalg.norm(D, axis=1, keepdims=True); O = np.repeat(eye[None], len(D), 0)
    A = c['A'].astype(np.float32); Nm = c['Nm'].astype(np.float32); sun = np.array([.55, .62, .56]); sun /= np.linalg.norm(sun); ca, sa = np.cos(yaw), np.sin(yaw); sun = np.array([sun[0] * ca + sun[2] * sa, sun[1], -sun[0] * sa + sun[2] * ca])
    def trace(O, D, n=14, tmax=9.):
        O = O.copy(); alive = np.arange(len(O)); out = np.full(len(O), -1); BU = np.zeros((len(O), 2)); P = np.zeros((len(O), 3))
        for _ in range(n):
            if not len(alive): break
            q = s.run(O[alive].astype(np.float32), D[alive].astype(np.float32), query='INTERSECT', output=1); hit = q['primID'] >= 0; a = alive[hit]; pid = q['primID'][hit]; u = q['u'][hit]; v = q['v'][hit]; dist = q['tfar'][hit]; b = np.stack([1 - u - v, u, v], 1); uv = (UV[T[pid]] * b[..., None]).sum(1); al = tex(Nm, uv)[:, 2]; ok = al > .5; i = a[ok]; out[i] = pid[ok]; BU[i] = np.stack([u, v], 1)[ok]; P[i] = O[i] + D[i] * dist[ok, None]; k = a[~ok]; O[k] += D[k] * (dist[~ok, None] + 1e-4); alive = k
        return out, BU, P
    pid, bu, P = trace(O, D); im = np.zeros((len(D), 3)); im[:] = np.array([.42, .55, .68]) * (1 - .25 * py.reshape(-1, 1)); h_ = pid >= 0; q = pid[h_]; b = np.stack([1 - bu[h_].sum(1), bu[h_, 0], bu[h_, 1]], 1)[..., None]; uv = (UV[T[q]] * b).sum(1); n = (N[T[q]] * b).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; part = c['part'][T[q, 0]]; hair_ = part == PART['hair']; d = D[h_]; g = np.cross(V[T[q, 1]] - V[T[q, 0]], V[T[q, 2]] - V[T[q, 0]]); fl = np.sign(-(g * d).sum(1)); n = n * np.where(hair_ | (fl == 0), 1, fl)[:, None]
    e1, e2 = V[T[q, 1]] - V[T[q, 0]], V[T[q, 2]] - V[T[q, 0]]; du, dv = UV[T[q, 1]] - UV[T[q, 0]], UV[T[q, 2]] - UV[T[q, 0]]; det = du[:, 0] * dv[:, 1] - du[:, 1] * dv[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None]; tg = (e1 * dv[:, 1:2] - e2 * du[:, 1:2]) / det; bt = (e2 * du[:, 0:1] - e1 * dv[:, 0:1]) / det; nn = lambda a: a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-9); tg = nn(tg - n * (tg * n).sum(1, keepdims=True)); bt = nn(bt - n * (bt * n).sum(1, keepdims=True)); m = tex(Nm, uv); t_ = m[:, :2] * 2 - 1; n2 = nn(tg * t_[:, :1] + bt * t_[:, 1:2] + n * np.sqrt(np.clip(1 - (t_ ** 2).sum(1, keepdims=True), .05, 1)))
    al = paint.lin(tex(A, uv)) * (dye[T[q]] * b).sum(1); ao = (c['ao'][T[q]][..., None] * b).sum(1); sp, _, _ = trace(P[h_] + n * 2e-3, np.repeat(sun[None], len(q), 0), 8); sh = (sp < 0)[:, None]; nl = np.clip((n2 * sun).sum(1, keepdims=True), 0, 1); sky = .5 + .5 * n2[:, 1:2]; col = al * (nl * sh * np.array([3.0, 2.7, 2.2]) + ao * (sky * np.array([.62, .72, .86]) + (1 - sky) * np.array([.34, .30, .25]))); H_ = nn(sun[None] - d); th = (nn(nn(bt + (tg * t_[:, :1] - n * t_[:, 1:2]) * 1.4) + n2 * .1) * H_).sum(1, keepdims=True); col += np.where(hair_[:, None], (np.clip(1 - th * th, 0, 1) ** 12 * al * .5 + .04 * np.clip(1 - th * th, 0, 1) ** 42) * sh * ao * 1.2, 0); im[h_] = col; im = im * .9; im = np.clip((im * (2.51 * im + .03)) / (im * (2.43 * im + .59) + .14), 0, 1) ** (1 / 2.2); im = cv2.resize(im.reshape(h, w, 3).astype(np.float32), (W, H), interpolation=cv2.INTER_AREA); return (im[..., ::-1] * 255).astype(np.uint8)
def one(n):
    try: return one_(n)
    except Exception as e: print(n, 'FAILED', repr(e)[:300], flush=True); return np.zeros((520, 1320, 3), np.uint8)
def one_(n):
    t = time.time(); B, ms, sk, meta = cast.CAST[n](); c = bake.finish(n, B, ms, sk, 1024, **meta.get('bake', {})); ims = [shot(c, meta, B, a) for a in (.45, -1.3, 2.6)]; print(n, [len(l) for l in c['L']], '%.0fs' % (time.time() - t), flush=True); return np.hstack(ims)
if __name__ == '__main__':
    from multiprocessing import Pool
    names = sys.argv[1].split(','); out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/look.png'
    r = [one(n) for n in names] if os.environ.get('ONE') else Pool(2).map(one, names, 1)
    if len(r) > 1: r = [np.hstack(r[i:i + 2]) for i in range(0, len(r) - 1, 2)] + ([np.hstack([r[-1], r[-1] * 0])] if len(r) % 2 else [])
    cv2.imwrite(out, np.vstack(r))
