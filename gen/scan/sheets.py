"""Grass cards from photographed blades, and the sheet of wall stains (drips, splash marks, rust), all from ambientCG (CC0). usage: python3 sheets.py"""
import paths
import numpy as np, os; from PIL import Image, ImageFilter; from scipy.ndimage import label, find_objects, distance_transform_edt, gaussian_filter
Z = paths.LIB + 'z/'; S = paths.SITE + 'tex/'; srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
def im(r, n, ch, mode='RGB'): return Image.open(f'{Z}{r}/{n}/1K-JPG/{n}_1K-JPG_{ch}.jpg').convert(mode)
def blades(n):
    c, o = im('ambientcg-atlases', n, 'Color'), im('ambientcg-atlases', n, 'Opacity', 'L'); L, k = label(np.asarray(o) > 90); out = []
    for s in find_objects(L):
        h, w = s[0].stop - s[0].start, s[1].stop - s[1].start
        if max(h, w) < 220: continue
        b = (s[1].start, s[0].start, s[1].stop, s[0].stop); a = o.crop(b); q = c.crop(b); q.putalpha(a); ys, xs = np.nonzero(np.asarray(a) > 90); cov = np.cov(np.stack([xs, ys])); w_, v = np.linalg.eigh(cov); d = v[:, 1]; ang = np.degrees(np.arctan2(d[0], d[1])); q = q.rotate(-ang, expand=True, resample=Image.BICUBIC); q = q.crop(q.getchannel('A').point(lambda p: 255 if p > 60 else 0).getbbox()); A = np.asarray(q.getchannel('A')) > 90; t, bt = A[:A.shape[0] // 6].sum(), A[-A.shape[0] // 6:].sum(); q = q if bt > t else q.rotate(180); out.append(q)
    return out
def turf():
    B = blades('Foliage001') + blades('Foliage006')[:4]; r = np.random.default_rng(5); W, H = 1024, 512; im_ = Image.new('RGBA', (W, H), (0, 0, 0, 0)); print(len(B), 'blades', [b.size for b in B])
    for i in range(230):
        q = B[r.integers(len(B))]; h = int(H * r.uniform(.42, .96) * (.75 + .25 * r.random())); w = max(7, int(r.uniform(8, 15))); q = q.resize((w, h), Image.LANCZOS); g = r.uniform(.62, 1.12); y = r.random() ** 3; q = Image.merge('RGBA', [*[c.point(lambda p, k=k: min(255, int(p * k))) for c, k in zip(q.split()[:3], (g * (1 + .35 * y), g * (1 + .08 * y), g * (1 - .1 * y)))], q.getchannel('A')]); lean = r.normal(0, 11); q = q.rotate(lean, expand=True, resample=Image.BICUBIC, center=None); x = int(r.uniform(30, W - 30) - q.width / 2 - lean * h / 130); im_.alpha_composite(q, (max(0, min(W - q.width, x)), max(0, H - q.height + 6))) if q.width < W and q.height - 6 <= H else None
    a = np.asarray(im_).astype(np.float32) / 255; A, C = a[..., 3], a[..., :3]; i = distance_transform_edt(A < .4, return_distances=False, return_indices=True); C = C[i[0], i[1]]; y = np.linspace(1, 0, H)[:, None, None]; C = C * (.50 + .58 * y ** .8); C = C * [.96, .92, .80]; f = lambda z: Image.fromarray((np.clip(z, 0, 1) * 255 + .5).astype('u1')); f(C).resize((512, 256), Image.LANCZOS).save(S + 'scan/turf_c.webp', quality=84, method=6); f(np.clip(A * 1.15, 0, 1)).resize((512, 256), Image.LANCZOS).save(S + 'scan/turf_m.webp', quality=78, method=6); b = Image.new('RGB', (W, H), '#7d6a50'); b.paste(f(C), (0, 0), f(A)); b.save(paths.TMP + 'turf.jpg')
def walls():
    n = 1024; o = lambda k: np.asarray(im('ambientcg-decals', k, 'Opacity', 'L').resize((n, n), Image.LANCZOS)).astype(np.float32) / 255; dk = lambda k: 1 - np.asarray(im('ambientcg-decals', k, 'Color', 'L').resize((n, n), Image.LANCZOS)).astype(np.float32) / 255 * .6
    def crop(a, t=.03): ys = np.nonzero(a.max(1) > t)[0]; xs = np.nonzero(a.max(0) > t)[0]; q = a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]; return np.asarray(Image.fromarray(q).resize((n, n), Image.LANCZOS))
    def tile(a, k=96): w = np.linspace(0, 1, k)[None]; a = a.copy(); a[:, :k] = a[:, :k] * w + a[:, -k:] * (1 - w) if 0 else a[:, :k] * w + np.roll(a, -(n - k), 1)[:, :k] * (1 - w); return a
    R = np.maximum(tile(crop(o('Leaking004'))), .7 * np.roll(tile(crop(o('Leaking001'))), n // 3, 1)); G = np.maximum(tile(crop(o('Leaking008'))), .7 * np.roll(tile(crop(o('Leaking007'))), n // 2, 1)); rs = crop(o('Leaking006')); B = np.zeros((n, n), np.float32); r = np.random.default_rng(3)
    for k in range(9): w, h = int(r.uniform(26, 60)), int(n * r.uniform(.35, .95)); q = np.asarray(Image.fromarray(rs).resize((w, h), Image.LANCZOS)); x = int((k + r.uniform(.2, .8)) * (n - 70) / 9); B[:h, x:x + w] = np.maximum(B[:h, x:x + w], q)
    print('means', R.mean(), G.mean(), B.mean()); A = np.stack([R, G, B], -1); u = Image.fromarray((np.clip(srgb(A), 0, 1) * 255 + .5).astype('u1')); fl = Image.new('RGB', (8, 8), (128, 128, 210)); u.save(paths.TMP + 'walls.jpg')
    for z in (1024, 512): u.resize((z, z), Image.LANCZOS).save(f'{S}t10_{z}.webp', quality=78, method=6); fl.resize((z, z)).save(f'{S}n10_{z}.webp', quality=80, method=6)
    print({f: os.path.getsize(S + f) // 1024 for f in ('t10_1024.webp', 't10_512.webp', 'n10_1024.webp', 'scan/turf_c.webp', 'scan/turf_m.webp')})
turf(); walls()
