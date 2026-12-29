"""Painted detail for the cars: lamps, grilles, seams, badges, plates and the outline of the windows, projected onto the body
from the side, the top, the front and the rear into one picture per car (site/tex/cars/<kind>.webp, three layers under each other).
The shader in site/js/automodels.js reads it back, so outlines stay crisp however few triangles a car has.
Run: python3 carart.py [kind ...]        All lengths are metres in car space: x left, y up, z forward."""
import numpy as np, cv2, sys, os
from PIL import Image, ImageFont, ImageDraw
from sdf import *
from cars import S, shape, march
W, H, Y1, Z1 = 1536, 1356, 1.90, 2.72
K = W / (2 * Z1)  # pixels per metre
PAN = dict(S=(0, 0, 520, W), T=(528, 0, 300, W), F=(836, 0, 520, 612), R=(836, 624, 520, 612))  # row, column, height, width
hx = lambda c: np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)])
FD = '/usr/share/fonts'
def font(n, px):
    for r, _, f in os.walk(FD):
        if n in f: return ImageFont.truetype(os.path.join(r, n), px)
    return ImageFont.truetype('DejaVuSans-Bold.ttf', px)
class Art:
    def __init__(s, o):
        s.o = o; s.sh = sh = shape(o); P = []; s.at = {}; n = 0
        for k, (r0, c0, h, w) in PAN.items():
            r, c = np.mgrid[0:h, 0:w] + .5; half = (h // 2, w // 2); R, C = [cv2.resize(m, half[::-1], interpolation=cv2.INTER_AREA).ravel() for m in (r, c)]; one = np.ones(len(R)); dr, st = {
                'S': ([-1., 0, 0], np.stack([one * 1.35, Y1 - R / K, C / K - Z1], 1)), 'T': ([0, -1., 0], np.stack([R / K, one * 2.3, C / K - Z1], 1)),
                'F': ([0, 0, -1.], np.stack([(C - 306) / K, Y1 - R / K, one * 3.0], 1)), 'R': ([0, 0, 1.], np.stack([-(C - 306) / K, Y1 - R / K, -one * 3.0], 1))}[k]
            q, ok = march(sh.hull, st, np.array(dr), far={'S': 1.35, 'T': 2.3}.get(k, 5.6)); q = cv2.resize(q.reshape(*half, 3).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR).astype(float)
            full = {'S': (1, 2), 'T': (0, 2), 'F': (0, 1), 'R': (0, 1)}[k]  # the two known coordinates are exact
            ex = {'S': (None, Y1 - r / K, c / K - Z1), 'T': (r / K, None, c / K - Z1), 'F': ((c - 306) / K, Y1 - r / K, None), 'R': (-(c - 306) / K, Y1 - r / K, None)}[k]
            for a in full: q[..., a] = ex[a]
            P.append(q.reshape(-1, 3)); s.at[k] = (n, h, w); n += h * w
        s.P = np.concatenate(P); s.Q = np.abs(s.P) * [1, 0, 0] + s.P * [0, 1, 1]; s.x, s.y, s.z = s.Q.T; s.sx = s.P[:, 0]; s.n = n
        s.C = np.zeros((n, 3)); s.A = np.zeros(n); s.M = np.zeros(n); s.E = np.zeros(n); s.Ht = np.zeros(n); s.pan = np.concatenate([np.full(h * w, i) for i, (_, h, w) in enumerate(s.at.values())]); s.win = np.maximum(sh.win(s.P), sh.ghs(s.P) - .02) if sh.gp is not None else np.full(n, 1.)
        if o.get('open'): s.win = np.maximum(s.win, o['open'](s.P) - .02)
    def cov(s, d):  # one texel wide edge, whatever the slope of the surface
        o = np.empty(s.n)
        for n0, h, w in s.at.values():
            m = d[n0:n0 + h * w].reshape(h, w); gy, gx = np.gradient(m); g = np.clip(np.hypot(gx, gy), 5e-4, .02); o[n0:n0 + h * w] = np.clip(.5 - m / g, 0, 1).ravel()
        return o
    def mix(s, a, col, rough=.4, metal=0, em=0.):
        col = hx(col) if isinstance(col, str) else np.asarray(col); a = np.clip(a, 0, 1); k = 1 - a; s.C = s.C * k[:, None] + col * a[:, None]; s.A = s.A * k + a; s.M = s.M * k + (np.clip(rough, 0, .98) / 2 + (.5 if metal else 0)) * a; s.E = s.E * k + em * a
    def fill(s, d, col, rough=.4, metal=0, em=0., h=0.):  # h: how far this part stands out, in millimetres
        a = s.cov(d); s.mix(a, col, rough, metal, em)
        if h: s.Ht = np.where(d < .004, np.maximum(-h, 0) * 0 + h * np.clip(-d / .004 + .5, 0, 1), s.Ht)
    def groove(s, d, w=.0032, k=.8):  # a shut line
        s.mix(.42 * np.exp(-(d / .011) ** 2) * k, '#000000', .6); s.fill(d - w, '#050506', .8); s.Ht -= 6 * np.exp(-(d / .0045) ** 2) * k
    def line(s, u, v, pts, w=.0032, k=.8, lim=None):
        d = pline(u, v, catmull(pts, 8, False) if len(pts) > 2 else pts); s.groove(np.maximum(d, lim) if lim is not None else d, w, k)
    def text(s, t, u, v, cu, cv_, hgt, col, rough=.15, metal=1, fnt='ArchivoBlack-Regular.ttf', lim=None, em=0., sp=0, h=2.):  # u runs along the words, v up
        f = font(fnt, 160); im = Image.new('L', (int(sum(f.getlength(c) + sp * 160 for c in t)) + 80, 260)); dr = ImageDraw.Draw(im); x = 40
        for c in t: dr.text((x, 200), c, 255, font=f, anchor='ls'); x += f.getlength(c) + sp * 160
        cap = f.getbbox('H', anchor='ls'); ch = -cap[1]; m = cv2.GaussianBlur(np.array(im, np.float32) / 255, (0, 0), max(.4, ch / (hgt * K) * .32)); k = ch / hgt; mx = (u - cu) * k + im.width / 2; my = 200 - (v - (cv_ - hgt / 2)) * k
        a = sample(m, mx, my)
        if lim is not None: a = a * (lim < 0)
        s.mix(np.clip(a * 1.3, 0, 1), col, rough, metal, em); s.Ht = s.Ht * (1 - a) + h * a
    # ---- parts
    def lamp(s, d, eyes=(), strip=0, ribs=0, tint='#dfe7ef'):  # head lamp: black surround, chrome bowl, projector eyes, light strip
        z = s.z > 0; d = np.where(z, d, 9.); s.fill(d - .005, '#08090b', .3, h=-1); f = .5 + .5 * np.clip(-d / .05, 0, 1); s.fill(d + .004, np.outer(f, hx('#3a4048')), .10, 1, .06, h=-5)
        if ribs: s.mix(s.cov(d + .008) * (.5 + .5 * np.cos(s.x * ribs)) * .55, '#c9d2da', .12, 1, .12)
        for cx, cy, r in eyes:
            e = np.where(z, np.hypot(s.x - cx, s.y - cy), 9.); e = np.maximum(e, d + r); s.fill(e - r, '#dfe5ea', .08, 1, .1, h=2); s.fill(e - r * .86, '#0c0e11', .2, h=-4); g = np.clip(1 - e / (r * .8), 0, 1); s.fill(e - r * .72, np.outer(.55 + .45 * g ** .5, hx('#f7fbff')), .05, 0, .35 + .65 * g ** .6, h=5)
        if strip: k = np.maximum(np.abs(d + .013) - .0055, (s.y - strip) if strip > 0 else (-strip - s.y)); s.fill(np.where(z, k, 9.), '#ffffff', .15, 0, 1., h=1)
    def tail(s, d, bars=.030, off=0., tint='#c41219'):  # tail lamp with glowing bars
        d = np.where(s.z < 0, d, 9.); s.fill(d - .005, '#0a0405', .3, h=-1); f = .45 + .55 * np.clip(-d / .03, 0, 1); s.fill(d + .003, np.outer(f, hx('#7e0a10')), .08, 0, .35, h=3); u = (s.y + off) % bars - bars / 2; s.fill(np.maximum(np.abs(u) - bars * .17, d + .013), tint, .08, 0, 1., h=5)
    def grille(s, d, kind='mesh', z=1, col='#454a50', step=.03):
        d = np.where(s.z * z > 0, d, 9.); s.fill(d - .004, '#101214', .4, h=0); s.fill(d, '#040506', .7, h=-7); a, b = s.sx, s.y; lat = lambda v: np.abs((v % step) - step / 2)
        if kind == 'mesh': k = np.minimum(lat(a + b), lat(a - b)) - .0021
        elif kind == 'slat': k = lat(b) - step * .2
        elif kind == 'bars': k = lat(a) - step * .24
        else: r3 = 1.7320508; u, v = a / step, b / step; q = [np.maximum(np.abs(u - i - np.round(u - i)) * r3 / 2 * 1.1547, np.abs(v / r3 * 2 - i - np.round(v / r3 * 2 - i)) * r3 / 2) for i in (0, .5)]; k = .36 * step - np.minimum(*q) * step
        s.fill(np.maximum(k, d + .002), col, .32, 1, h=0)
    def plate(s, x, y, words, z=-1, col='#1c5fae'):
        u = s.sx * z; d = np.maximum(rbox2(u - x * 0, s.y - y, .158, .052, .012), 0 if 0 else np.where(s.z * z > 0, -9, 9)); s.fill(d - .012, '#1a1c1f', .4, h=2); s.fill(d, '#f4efe0', .45, h=3); lim = d + .004; s.fill(np.maximum(d, np.abs(d + .006) - .0012), col, .4)
        s.text('LAST RESORT', u, s.y, 0, y + .033, .012, col, .4, 0, 'Inter-Bold.otf', lim, sp=.05, h=3); s.text(words, u, s.y, 0, y - .011, .047, '#12305c', .4, 0, 'Inter-ExtraBold.otf', lim, sp=.04, h=4)
    def seal(s, chrome=0, frame='#08090a'):  # rubber round the windows, only where the glasshouse is the surface
        d = s.win; g = s.sh.ghs(s.P); s.fill(np.maximum(np.maximum(d - .017, -d - .03), g - .010), frame, .55, h=-1)
        if chrome: s.fill(np.maximum(np.abs(d - .021) - .0045, g - .013), '#dfe3e6', .12, 1, h=2)
    def save(s, name):
        A = np.maximum(s.A, 1e-6); C = s.C / A[:, None]; M = s.M / A; E = s.E; out = np.zeros((H * 3, W, 3), np.uint8); out[H:2 * H] = (0, 40, 128); out[2 * H:] = (0, 255, 0); wd = np.clip(.5 + s.win / .256, 0, 1); ht = np.clip(.5 + s.Ht / 16, 0, 1)
        for k, (n0, h, w) in s.at.items():
            r0, c0 = PAN[k][:2]; f = lambda v: v[n0:n0 + h * w].reshape(h, w, -1); c, a = f(C).astype(np.float32), f(s.A).astype(np.float32)[..., 0]; m = f(M).astype(np.float32)[..., 0]
            b = cv2.GaussianBlur(a, (0, 0), 3) + 1e-6; un = a < .02; ok = b > 1e-3; c2 = cv2.GaussianBlur(c * a[..., None], (0, 0), 3) / b[..., None]; m2 = cv2.GaussianBlur(m * a, (0, 0), 3) / b; c[un] = np.where(ok[..., None], c2, 0)[un]; m[un] = np.where(ok, m2, .2)[un]  # colour bleeds a little past each edge so it filters cleanly
            L = [c, np.stack([a, m, f(ht)[..., 0]], -1), np.stack([f(E)[..., 0], f(wd)[..., 0], np.zeros((h, w))], -1)]
            for i, l in enumerate(L):
                l = np.clip(l * 255 + .5, 0, 255).astype(np.uint8); g = 4; r1, c1 = r0 + h, c0 + w; out[i * H + r0:i * H + r1, c0:c1] = l
                if r0: out[i * H + r0 - g:i * H + r0, c0:c1] = l[:1]
                if r1 + g <= H: out[i * H + r1:i * H + r1 + g, c0:c1] = l[-1:]
                if c0: out[i * H + r0:i * H + r1, c0 - g:c0] = l[:, :1]
                if c1 + g <= W: out[i * H + r0:i * H + r1, c1:c1 + g] = l[:, -1:]
        os.makedirs('../site/tex/cars', exist_ok=True); p = f'../site/tex/cars/{name}.webp'; Image.fromarray(out).save(p, lossless=True, quality=70, method=5); print(name, os.path.getsize(p) // 1024, 'KB', flush=True); return out
def sample(m, x, y):  # bilinear, zero outside
    x0 = np.floor(x).astype(int); y0 = np.floor(y).astype(int); fx = x - x0; fy = y - y0; h, w = m.shape; o = np.zeros(len(x)); k = np.flatnonzero((x0 >= 0) & (y0 >= 0) & (x0 < w - 1) & (y0 < h - 1)); X, Y, u, v = x0[k], y0[k], fx[k], fy[k]
    o[k] = (m[Y, X] * (1 - u) + m[Y, X + 1] * u) * (1 - v) + (m[Y + 1, X] * (1 - u) + m[Y + 1, X + 1] * u) * v; return o
def rbox2(u, v, a, b, r): x = np.abs(u) - a + r; y = np.abs(v) - b + r; return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - r
def apps(s, part):  # outlines already drawn in cars.py
    d = np.full(s.n, 9.)
    for p, vol, (z0, z1), (y0, y1), off in s.o['apps']:
        if p == part: d = np.minimum(d, np.maximum(vol(s.P, s.Q), np.maximum(np.maximum(z0 - s.z, s.z - z1), np.maximum(y0 - s.y, s.y - y1))))
    return d
def common(s, hood, trunk, fuel, rocker, doors, chrome=0):
    o = s.o; side = np.where(np.isin(s.pan, [0]) | (s.x > .55), -9., 9.); up = s.y - .25
    for ln_, w in o.get('lines', []): s.line(s.z, s.y, ln_, lim=side)
    top = np.where(s.y > o['cy'], -9., 9.)
    if hood: # shut lines of the bonnet: down the sides, along the nose, and the cowl under the windscreen
        z0, z1, x0, x1, y1 = hood; e = np.interp(s.z, [z0, z1], [x0, x1]); s.groove(np.maximum(np.maximum(np.abs(s.x - e), np.maximum(z0 - s.z, s.z - z1)), top)); s.groove(np.maximum(np.maximum(np.abs(s.z - z1 + .10 * (s.x / x1) ** 2), s.x - x1), top) if y1 is None else np.maximum(np.maximum(np.abs(s.y - y1), s.x - x1), z1 - .1 - s.z))
        c = np.maximum(np.maximum(np.abs(s.z - z0 + .06 * (s.x / x0) ** 2) - .022, s.x - x0 - .02), top); s.fill(c, '#0b0c0d', .7, h=-5); s.fill(np.maximum(c + .004, np.abs((s.z * 90) % 1 - .5) / 90 - .0018), '#24272a', .6, h=-2)
    if trunk:
        z0, z1, x0, x1, y0 = trunk; e = np.interp(s.z, [z1, z0], [x1, x0]); s.groove(np.maximum(np.maximum(np.abs(s.x - e), np.maximum(z1 - s.z, s.z - z0)), np.where(s.y > y0, -9., 9.))); s.groove(np.maximum(np.maximum(np.abs(s.z - z0), s.x - x0), np.where(s.y > o['cy'] + .1, -9., 9.))); r = np.where(s.z < z1 + .3, -9., 9.); s.groove(np.maximum(np.maximum(np.abs(s.y - y0), s.x - x1), r)); s.groove(np.maximum(np.maximum(np.abs(s.x - x1), np.maximum(y0 - s.y, s.z - z1)), r))
    if fuel: s.groove(np.maximum(np.abs(rbox2(s.z - fuel[0], s.y - fuel[1], fuel[2], fuel[2], fuel[2] if len(fuel) < 4 else .02)), side))
    if rocker: s.fill(s.y - rocker, '#0d0e10', .6, h=1)
    for z in o['axles']: s.mix(np.clip(1 - (np.hypot(s.z - z, s.y - o['wr']) - o['wr'] - .055) / .035, 0, 1) ** 2 * .55 * (s.x > .5), '#000000', .5)  # shade round the wheel arch
def emblem(s, x, y, r, z=1, col='#e8ecef'):
    u, v = s.sx, s.y; fr = np.where(s.z * z > 0, 0, 9.); d = np.hypot(u - x, (v - y)) + fr; s.fill(d - r, col, .12, 1, h=4); s.fill(d - r * .82, '#0d1a2b', .2, h=2); w = np.abs(v - y - r * .30 * np.sin((u - x) / r * 3.6)) - r * .11; s.fill(np.maximum(w + fr, d - r * .7), col, .12, 1, h=4); s.fill(np.hypot(u - x - r * .22, v - y - r * .40) - r * .17 + fr, '#ff7a3c', .2, h=3)
def marlin(s):
    s.seal(0); common(s, (1.02, 1.78, .60, .50, None), (-1.32, -2.08, .60, .62, .87), (-1.0, .80, .05), .245, 1)
    s.lamp(apps(s, 4), [(.60, .622, .038), (.72, .652, .034)], strip=-.60); s.fill(np.maximum(np.maximum(np.abs(s.y - .585) - .008, np.abs(s.x - .86) - .05), 1.2 - s.z), '#ff8a1c', .15, 0, 1., h=2)
    g = apps(s, 8); s.grille(g, 'mesh', 1, step=.026); s.grille(np.maximum(apps(s, 2), np.where(s.z > -1.3, -9., 9.)), 'slat', 0 or -1, step=.045, col='#2a2d31'); d = apps(s, 2); s.fill(np.where(s.z < -1.6, d, 9.), '#0c0d0f', .6, h=-3)
    for x in (-.42, -.21, 0, .21, .42): s.fill(np.maximum(np.maximum(np.abs(s.sx - x) - .006, np.abs(s.y - .34) - .06), s.z + 1.7), '#24272b', .5, h=8)
    t = apps(s, 5); s.tail(t, .05, -.80 + .025); s.fill(np.maximum(rbox2(s.x - .70, s.y - .735, .055, .012, .006), s.z + 1.7), '#ffffff', .15, 0, .8, h=2); s.plate(0, .60, '305 MIA'); s.text('MARLIN GTS', -s.sx, s.y, 0, .720, .034, '#e9edf0', lim=s.z + 1.6, sp=.12)
    emblem(s, 0, .575, .036); v = np.maximum(poly(s.z, s.y, [(-.62, .50), (-.92, .74), (-.98, .72), (-.90, .46)]), .55 - s.x); s.fill(v - .004, '#17191c', .4); s.fill(v + .004, '#030304', .8, h=-8)
    for k in range(3): s.fill(np.maximum(np.maximum(np.abs(s.z - 1.30 + k * .075) - .012, np.abs(s.x - .30) - .15), .7 - s.y), '#0a0b0c', .7, h=-5)  # bonnet slots
def brawler(s):
    s.seal(1); common(s, (1.06, 2.26, .64, .70, None), (-1.80, -2.31, .66, .70, .70), (-1.62, .83, .05), 0, 1)
    d = apps(s, 8); s.fill(np.where(s.z > 0, np.abs(d - .008) - .009, 9.), '#dfe3e6', .12, 1, h=5); s.grille(d, 'slat', 1, step=.034, col='#3d4247')
    for cx, r in ((.68, .078), (.48, .062)):
        e = np.where(s.z > 0, np.hypot(s.x - cx, s.y - .70), 9.); a = np.arctan2(s.y - .70, s.x - cx); s.fill(e - r - .010, '#eef1f3', .08, 1, h=6); s.fill(e - r, np.outer(.62 + .16 * np.cos(a * 22) + .22 * np.clip(1 - e / r, 0, 1), hx('#e6ecf1')), .06, 1, .25 + .5 * np.clip(1 - e / r, 0, 1), h=2); s.fill(e - r * .36, '#ffffff', .05, 0, 1., h=5)
    s.tail(apps(s, 5), .0386, .0193 - .80 + .0193, '#d8161c'); s.fill(np.where(s.z < 0, np.abs(box(s.x - .55, s.y - .80, .292, .070, .02)) - .006, 9.), '#dfe3e6', .12, 1, h=4)
    s.fill(np.maximum(rbox2(s.x - .30, s.y - .62, .05, .022, .008), s.z + 1.9), '#ffffff', .15, 0, .8, h=2); s.plate(0, .62, 'V8 454'); s.text('BRAWLER', -s.sx, s.y, 0, .905, .040, '#eef1f3', lim=s.z + 1.9, sp=.22, fnt='Anton-Regular.ttf'); s.text('454', s.sx, s.y, .30, .70, .036, '#f0b23a', lim=1.9 - s.z)
    m = np.maximum(rbox2(s.z - 2.12, s.y - .70, .062, .022, .006), .5 - s.x); s.fill(m - .005, '#dfe3e6', .12, 1, h=2); s.fill(m, '#ff8a1c', .15, 0, 1., h=3); m = np.maximum(rbox2(s.z + 2.12, s.y - .74, .06, .02, .006), .5 - s.x); s.fill(m - .005, '#dfe3e6', .12, 1, h=2); s.fill(m, '#b5141a', .15, 0, .8, h=3)
    for k in range(2): s.fill(np.maximum(np.maximum(rbox2(s.z - .92 + k * .11, s.y - .72, .016, .085, .012), .5 - s.x), 0 * s.x - 1), '#050506', .8, h=-7)  # gills behind the front wheel
    s.fill(np.maximum(np.abs(s.y - .335) - .012, np.maximum(np.abs(s.z) - .92, .5 - s.x)), '#dfe3e6', .14, 1, h=3)
def calypso(s):
    s.seal(1); common(s, (1.36, 2.12, .66, .60, None), (-1.78, -2.24, .62, .64, .80), (-1.72, .84, .06, 1), .285, 1)
    s.lamp(apps(s, 4), [(.60, .685, .034), (.70, .700, .030)], strip=.68); s.fill(np.maximum(np.maximum(apps(s, 4) + .006, .80 - s.x), 0 * s.x - 9), '#ff8a1c', .12, 0, 1., h=3)
    g = np.where(s.y > .45, apps(s, 8), 9.); s.fill(np.where(s.z > 0, np.abs(g - .008) - .010, 9.), '#dfe3e6', .12, 1, h=5); s.grille(g, 'bars', 1, step=.036, col='#8f969c'); s.grille(np.where(s.y < .45, apps(s, 8), 9.), 'mesh', 1, step=.03); emblem(s, 0, .61, .045)
    for x in (.76,): e = np.where(s.z > 0, np.hypot(s.x - x, s.y - .36), 9.); s.fill(e - .045, '#0c0d0f', .4, h=-3); s.fill(e - .032, '#f2f6fa', .06, 0, .5, h=3)
    s.tail(apps(s, 5), .034, -.90 + .017); s.fill(np.maximum(rbox2(s.x - .44, s.y - .80, .07, .02, .01), s.z + 1.9), '#ffffff', .15, 0, .8, h=2); s.plate(0, .78, 'CLP 882'); s.text('CALYPSO', -s.sx, s.y, 0, .935, .028, '#eef1f3', lim=s.z + 1.8, sp=.3, fnt='Inter-Bold.otf')
    s.fill(np.maximum(np.maximum(np.abs(s.y - .34) - .055, s.x - .62), s.z + 2.0), '#0e0f11', .6, h=-3)
    m = np.maximum(rbox2(s.z + 1.98, s.y - .62, .07, .016, .008), .5 - s.x); s.fill(m, '#b5141a', .15, 0, .7, h=2)
    s.fill(np.maximum(np.abs(s.y - .455) - .011, np.maximum(np.maximum(-.90 - s.z, s.z - .90), .5 - s.x)), '#dfe3e6', .14, 1, h=3)
def gator(s):
    s.seal(0); common(s, (1.42, 2.50, .74, .78, None), None, (-1.02, 1.02, .07, 1), .47, 1); ax = [np.hypot(s.z - z, s.y - .42) for z in s.o['axles']]
    f = np.minimum(*ax); s.fill(np.maximum(np.maximum(f - .555, .84 - s.x), .36 - s.y), '#131517', .75, h=7)  # flared arches
    for a in np.linspace(.2, np.pi - .2, 7):
        for z in s.o['axles']: s.fill(np.maximum(np.hypot(s.z - z - np.cos(a) * .518, s.y - .42 - np.sin(a) * .518) - .009, .5 - s.x), '#4a4e52', .3, 1, h=9)
    g = apps(s, 8); s.fill(np.where(s.z > 0, np.abs(g - .014) - .017, 9.), '#dfe3e6', .12, 1, h=7); s.grille(g, 'slat', 1, step=.05, col='#2f3338'); s.fill(np.maximum(np.where(s.z > 0, np.abs(s.y - .965) - .040, 9.), g + .002), '#dfe3e6', .14, 1, h=6); s.text('GATOR', s.sx, s.y, 0, .965, .046, '#101317', .4, 0, lim=np.maximum(2.2 - s.z, g + .01), sp=.16, h=4)
    l = apps(s, 4); s.lamp(l, [(.78, .975, .040), (.78, .885, .040)], ribs=300); s.fill(np.maximum(np.maximum(np.abs(s.y - .93) - .10, .905 - s.x), 2.40 - s.z), '#ff8a1c', .15, 0, 1., h=2)
    t = apps(s, 5); s.tail(t, .05, 0.); s.fill(np.maximum(np.maximum(np.abs(s.y - .86) - .022, t + .008), s.z + 2.56), '#ffffff', .12, 0, .8, h=3)
    r = np.where(s.z < -2.4, -9., 9.); q = rbox2(s.sx, s.y - .97, .80, .215, .03); s.groove(np.maximum(np.abs(q), r)); s.fill(np.maximum(rbox2(s.sx, s.y - 1.10, .13, .032, .015), r), '#0c0d0f', .5, h=-5); s.fill(np.maximum(rbox2(s.sx, s.y - 1.105, .10, .015, .01), r), '#dfe3e6', .15, 1, h=4)
    s.text('GATOR', -s.sx, s.y, 0, .935, .115, '#14161a', .5, 0, 'Anton-Regular.ttf', lim=s.z + 2.4, sp=.10, h=-2); s.plate(0, .72, 'BYU 4X4')
    s.groove(np.maximum(np.abs(s.z + .80), np.where((s.x > .5), -9., 9.)), .005)
def manatee(s):
    s.seal(0); common(s, (1.44, 2.22, .72, .68, None), None, (-1.74, .92, .075, 1), 0, 1); s.fill(np.maximum(s.y - .475, .5 - s.x), '#141618', .7, h=3); s.fill(np.maximum(np.maximum(s.y - .475, 2.0 - np.abs(s.z)), 0 * s.x - 9), '#141618', .7, h=3)
    for z in s.o['axles']: d = np.hypot(s.z - z, s.y - .40); s.fill(np.maximum(np.maximum(d - .515, .5 - s.x), .3 - s.y), '#141618', .7, h=4)
    g = apps(s, 8); s.fill(np.where(s.z > 0, np.abs(g - .010) - .013, 9.), '#dfe3e6', .12, 1, h=6); s.grille(g, 'hex', 1, step=.05, col='#3b4046'); emblem(s, 0, .80, .062)
    s.lamp(apps(s, 4), [(.60, .868, .032), (.70, .876, .030)], strip=.85); s.fill(np.maximum(np.maximum(apps(s, 4) + .008, .82 - s.x), 0 * s.x - 9), '#ff8a1c', .12, 0, 1., h=3)
    for x in (.70,): e = np.where(s.z > 0, np.hypot(s.x - x, s.y - .52), 9.); s.fill(e - .052, '#0a0b0c', .4, h=-4); s.fill(e - .036, '#f2f6fa', .06, 0, .5, h=3)
    s.tail(apps(s, 5), .045, 0.); r = np.where(s.z < -2.0, -9., 9.); s.groove(np.maximum(np.abs(rbox2(s.sx, s.y - 1.02, .74, .42, .05)), r)); s.fill(np.maximum(rbox2(s.x - .87, s.y - .86, .045, .02, .008), r), '#ffffff', .12, 0, .8, h=2); s.plate(0, .80, 'MNT 270'); s.text('MANATEE', -s.sx, s.y, 0, .925, .032, '#eef1f3', lim=s.z + 1.9, sp=.35)
    s.fill(np.maximum(np.abs(s.y - .50) - .010, np.maximum(np.abs(s.z) - .92, .5 - s.x)), '#dfe3e6', .14, 1, h=3)
def box(u, v, a, b, r): return rbox2(u, v, a, b, r)
ART = dict(marlin=marlin, brawler=brawler, calypso=calypso, gator=gator, manatee=manatee)
if __name__ == '__main__':
    import time
    for k in sys.argv[1:] or ART:
        t = time.time(); o = dict(S[k]); s = Art(o); ART[k](s); s.save(k); print(k, round(time.time() - t, 1), 's')
