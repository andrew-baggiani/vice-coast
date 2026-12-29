# Twenty summers on the beach: turns the clean print into maps for a sheet of enamelled steel. usage: python3 sign_wear.py <folder>   (reads print.png, ink.png, hole.txt; writes col, rough, metal, bump, and holes.json)
import sys, json, math, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d, zoom, distance_transform_edt as edt
D = sys.argv[1].rstrip('/') + '/'; R = np.random.default_rng(11)
img = np.asarray(Image.open(D + 'print.png').convert('RGB'), np.float32) / 255; ink = np.asarray(Image.open(D + 'ink.png').convert('L'), np.float32) / 255; H, W = ink.shape
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); C = lambda h: lin(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32))
def noise(cell, sx=1, sy=1):
    g = R.standard_normal((int(H / cell / sy) + 4, int(W / cell / sx) + 4)).astype(np.float32); n = zoom(g, (cell * sy, cell * sx), order=3)[:H, :W]; return (n - n.mean()) / n.std()
def fbm(cell, o=5, sx=1, sy=1): return sum(noise(max(cell / 2 ** i, 1.6), sx, sy) * .55 ** i for i in range(o)) / 1.18
Y, X = np.mgrid[0:H, 0:W].astype(np.float32); hx, hy, hw = map(float, open(D + 'hole.txt').read().split())
holes = [(hx + 4, hy - 6, hw * .245, .078, 21), (2706, 1409, 31, .024, 4), (2566, 214, 27, .022, 9)]; bolts = [(118, 236), (W - 118, 236), (118, H - 104), (W - 118, H - 104)]
def edge(i, th):   # how far out a hole reaches in each direction: torn, not drilled
    r = np.random.default_rng(holes[i][4]); return 1 + sum(r.uniform(.012, .05) * np.sin(k * th + r.uniform(0, 6.28)) for k in (2, 3, 5, 7, 11, 13))
dist = np.full((H, W), 1e9, np.float32); near = np.zeros((H, W), np.float32)
for i, (x, y, r, *_) in enumerate(holes): d = np.hypot(X - x, Y - y); th = np.arctan2(Y - y, X - x); q = d - r * edge(i, th); dist = np.minimum(dist, q); near = np.maximum(near, np.exp(-np.maximum(q, 0) / (r * .55)))
rim = np.minimum.reduce([X, Y, W - 1 - X, H - 1 - Y]); f1, f2, f3 = fbm(190, 6), fbm(60, 5), fbm(16, 4)
# enamel gone: round the holes, along the edges, at the bolts, and here and there
bd = np.minimum.reduce([np.hypot(X - x, Y - y) for x, y in bolts]); big = dist / (holes[0][2] * .50)
ray = np.zeros((H, W), np.float32); x, y, r = holes[0][:3]; th = np.arctan2(Y - y, X - x); rd = np.hypot(X - x, Y - y); rr = np.random.default_rng(5)
star = 1 + .42 * np.abs(np.sin(th * 4.5 + 1.1)) ** 3 + .20 * np.sin(th * 3 + 2) + .10 * np.sin(th * 11)
chip = np.maximum(ss(.10, -.10, rd / r - star * 1.16 + f3 * .05 + f2 * .03), 0)
for i, (x, y, r, *_) in enumerate(holes[1:], 1): d = np.hypot(X - x, Y - y); chip = np.maximum(chip, ss(.2, -.2, d / r - 1.9 - f3 * .28 - f2 * .15))
chip = np.maximum(chip, ss(2.02, 2.16, f2 * .55 + f3 * .40 + 2.3 * np.exp(-rim / 9) + 1.7 * np.exp(-bd / 44) + .22 * f1))
chip = np.maximum(chip, ss(3.05, 3.16, f2 * .85 + f3 * .55 + f1 * .45))
for _ in range(15): # scratches
    x, y, a, l = R.uniform(0, W), R.uniform(0, H), R.normal(.35, .5), R.uniform(90, 520); u = (X - x) * math.cos(a) + (Y - y) * math.sin(a); v = -(X - x) * math.sin(a) + (Y - y) * math.cos(a) + 9 * np.sin(u / 160 + x); chip = np.maximum(chip, (np.abs(v) < R.uniform(.7, 1.7)) * (u > 0) * (u < l) * (f3 > -.35) * .8)
chip = np.clip(gaussian_filter(chip, .8), 0, 1)
# rust: at the edge of the bare steel, soaked into the enamel round it, and running down from every wound
away = edt(chip < .5).astype(np.float32); inside = edt(chip >= .5).astype(np.float32); halo = np.exp(-away / 5) * (chip < .5) * .8
src = np.clip(np.exp(-bd / 34) * 1.5 + np.exp(-np.abs(dist) / 34) * 1.25, 0, 1.5) + halo * .22 * (f2 > 1.1); run = np.zeros((H, W), np.float32); acc = np.zeros(W, np.float32); wob = gaussian_filter1d(R.standard_normal((H, W)).astype(np.float32), 60, axis=0) if 0 else None; streak = ss(-.2, 1.5, fbm(26, 4, 1, 14))
for j in range(H): acc = np.maximum(acc * .9948, src[j] * (.25 + .75 * streak[j])); run[j] = acc
run = gaussian_filter(run, (6, 1.6)) * streak
# colours
sun = 1 + .035 * f1 + .02 * f2; col = lin(img) * sun[..., None]; red = (img[..., 0] - img[..., 2] > .4); bleach = np.clip(.10 + .07 * f1 + .16 * ss(.2, 1, X / W) * ss(1, .1, Y / H), 0, .5); col = np.where(red[..., None], col * (1 - bleach[..., None]) + C('#f0a084') * bleach[..., None], col * (1 - .02) + C('#4a4c4e') * .02)
yel = ss(-.6, 2.2, f1 + .6 * f2)[..., None] * .30; col = col * (1 - yel) + col * C('#fbe6bd') / C('#ffffff') * yel
grime = (np.clip(ss(.4, 2.4, fbm(44, 5, 1, 9) + .9 * ss(.55, 1.05, Y / H)) * .34 + ss(60, 0, rim) * .20, 0, .6) * np.where(img.mean(-1) < .3, .35, 1))[..., None]; col = col * (1 - grime) + C('#6d5a44') * grime * .8 + col * grime * .2
RUST = np.stack([np.interp(np.clip(.5 + .25 * f2 + .2 * f3, 0, 1), [0, .35, .7, 1], [C(c)[k] for c in ('#1e110c', '#3d1f10', '#693517', '#925324')]) for k in range(3)], -1).astype(np.float32)
s = np.clip(run * 1.25, 0, .82)[..., None]; col = col * (1 - s) + (C('#9a4c1a') * .75 + RUST * .25) * s; h = (halo * np.clip(.72 + .25 * f2, 0, 1))[..., None]; col = col * (1 - h) + (RUST + C('#7a3d18') * .4) * h
fresh = np.clip(near * 1.5 - .25 + .12 * f3, 0, 1) * ss(3, 12, inside); steel = C('#a9adae') * (1 + .10 * f3)[..., None]; bare = RUST * (1 - fresh[..., None]) + steel * fresh[..., None]; c = chip[..., None]; col = col * (1 - c) + bare * c; col = np.clip(col, .004, .96)
rough = np.clip(.24 + .07 * f2 + .05 * f3 + grime[..., 0] * .7 + s[..., 0] * .5, .12, .95) * (1 - chip) + chip * ((.82 + .06 * f3) * (1 - fresh) + (.34 + .08 * f3) * fresh); metal = np.clip(chip * fresh, 0, 1)
bump = (1 - chip) * (.62 + .10 * gaussian_filter(ink, 1.2) + .012 * f3) + chip * (.18 + .07 * f3 + .10 * f2 * (1 - fresh)) - .05 * run; bump = np.clip(bump, 0, 1)
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055)
Image.fromarray((srgb(col) * 255 + .5).astype(np.uint8)).save(D + 'col.png'); [Image.fromarray((np.clip(a, 0, 1) * 65535).astype(np.uint16)).save(D + n + '.png') for n, a in (('rough', rough), ('metal', metal), ('bump', bump))]
json.dump({'W': W, 'H': H, 'holes': holes, 'bolts': bolts, 'edge': [[float(v) for v in edge(i, np.linspace(0, math.tau, 720, endpoint=False))] for i in range(len(holes))]}, open(D + 'holes.json', 'w')); print('bare', round(float(chip.mean()), 3))
