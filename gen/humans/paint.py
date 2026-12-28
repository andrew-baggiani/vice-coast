"""Textures: photo skins blended to a target tone, cloth with original prints, generated hair strands, eyes and shoes. Images are float RGB(A) 0..1, sRGB, row 0 = v 1."""
import numpy as np, cv2, ctypes, functools, os, mh
TX = mh.ARA + 'textures/'; L = ctypes.CDLL('/tmp/fast.so'); fp = ctypes.POINTER(ctypes.c_float)
def uvmap(UV, val, W, H): # UV (m,3,2), val (m,3,C) -> image, mask
    uv = np.ascontiguousarray(np.stack([UV[..., 0], 1 - UV[..., 1]], -1), np.float32); v = np.ascontiguousarray(val, np.float32); C = v.shape[2]; img = np.zeros((H, W, C), np.float32); m = np.zeros((H, W), np.uint8)
    L.raster(W, H, len(uv), uv.ctypes.data_as(fp), v.ctypes.data_as(fp), C, img.ctypes.data_as(fp), m.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte))); return img, m.astype(bool)
def grow(img, m, n=24): # bleed colours outwards so mip levels do not pick up background
    img = img.copy(); m = m.copy(); k = np.ones((3, 3), np.uint8)
    while n > 0:
        r = 1; w = cv2.blur(m.astype(np.float32), (3, 3)); b = cv2.blur(img * m[..., None], (3, 3)); b = b if b.ndim == 3 else b[..., None]; new = (w > 0) & ~m; img[new] = b[new] / w[new][:, None]; m |= new; n -= 1
    return img
@functools.lru_cache(24)
def rd(f, size=None):
    i = cv2.imread(TX + f, cv2.IMREAD_UNCHANGED); a = None
    if i.ndim == 2: i = cv2.cvtColor(i, cv2.COLOR_GRAY2BGR)
    if size and i.shape[0] != size: i = cv2.resize(i, (size, size), interpolation=cv2.INTER_AREA if size < i.shape[0] else cv2.INTER_CUBIC)
    i = i.astype(np.float32) / 255; return i[..., [2, 1, 0, 3]] if i.shape[2] == 4 else i[..., ::-1].copy()
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
lin = lambda c: np.where(c <= .04045, c / 12.92, ((np.maximum(c, 0) + .055) / 1.055) ** 2.4); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
gray = lambda i: i[..., :3] @ np.array([.3, .59, .11], np.float32); blur = lambda i, s: cv2.GaussianBlur(i, (0, 0), s)
def noise(h, w, s, seed=0):
    r = np.random.default_rng(seed); return cv2.resize(r.random((max(2, int(h / s)), max(2, int(w / s)))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
B2 = 2048; _T, _TU = None, None
def _bt():
    global _T, _TU
    if _T is None: import pieces; _T, _TU = pieces.tris(mh.BF, mh.BFU, mh.BUV)
    return _T, _TU
@functools.lru_cache(4)
def field(name): # soft masks painted from anatomy, in skin texture space
    T, U = _bt(); P = mh.body(1, .5); J = mh.joints(P); h = J['head']; eye = (J['eye_l'] + J['eye_r']) / 2; X, Y, Z = P.T; ax = np.abs(X); mo = np.array([0, (P[mh.group('helper-upper-teeth')][:, 1].min() + P[mh.group('helper-lower-teeth')][:, 1].max()) / 2, 0]); d = lambda c, r: np.exp(-(((P - c) / r) ** 2).sum(1)); s = lambda c, r: d(c, r) + d(np.array([-c[0], c[1], c[2]]), r)
    if name == 'beard': side = mh.sst(.42, .66, ax); v = mh.sst(-(mo[1] + .12 + .75 * side), -(mo[1] - .10 + .55 * side), -Y) * mh.sst(mo[1] - .95, mo[1] - .60, Y) * mh.sst(h[2] + .10, h[2] + .45, Z) * (1 - np.exp(-((ax / .30) ** 4 + ((Y - mo[1]) / .13) ** 4)))
    elif name == 'mous': v = np.exp(-((ax / .36) ** 4 + ((Y - mo[1] - .165 + ax * .22) / .075) ** 4)) * mh.sst(h[2] + .7, h[2] + 1., Z)
    elif name == 'cheek': v = s(np.array([.42, eye[1] - .42, eye[2] - .05]), np.array([.28, .22, .5]))
    elif name == 'nose': v = d(np.array([0, eye[1] - .42, eye[2] + .45]), np.array([.22, .2, .4]))
    elif name == 'lid': v = s(np.array([abs(J['eye_l'][0]), eye[1] + .12, eye[2]]), np.array([.28, .12, .4]))
    elif name == 'lips': v = np.exp(-((ax / .30) ** 4 + ((Y - mo[1]) / .115) ** 4)) * mh.sst(h[2] + .8, h[2] + 1., Z)
    elif name == 'nape': v = mh.sst(eye[1] - .92, eye[1] - .70, Y)
    elif name == 'under': v = s(np.array([abs(J['eye_l'][0]), eye[1] - .2, eye[2]]), np.array([.22, .08, .4]))
    im, _ = uvmap(U, v[T][..., None], B2, B2); return blur(im[..., 0], 3)
def _sk(f): i = rd(f, B2)[..., :3].copy(); return i
def skin(mix, tone, scalp=0., hair='#1c1210', beard=0., mous=0., smooth=0., blush=.0, lips=None, lid=None, freckles=0, seed=1, rosy='#d4685a'):
    """mix: {skin id: weight}. tone: target colour of the lit face."""
    out = 0; ks = sum(mix.values())
    for k, w in mix.items(): out = out + np.log(np.maximum(lin(_sk(f'skin_{k}_bare.jpg')), 2e-3)) * (w / ks)
    i = np.exp(out).astype(np.float32); fc = i[1000:1100, 1700:1780].reshape(-1, 3).mean(0); t = lin(hexc(tone))
    ref = np.median(i[700:1300, 1560:1760].reshape(-1, 3), 0); i *= (t / ref); lo = blur(i, 110); i = i * np.clip(t / np.maximum(lo, 1e-3), .45, 2.2) ** .62; hi = i / np.maximum(blur(i, 34), 1e-4); i = blur(i, 34) * .5 + i * .5 if smooth > .9 else i
    if smooth: g = cv2.bilateralFilter(i.astype(np.float32), 9, .06, 7); i = g * smooth + i * (1 - smooth)
    lc = i / np.maximum(ref * (t / ref), 1e-4); 
    def tint(mask, col, k): nonlocal i; a = (mask * k)[..., None]; i = i * (1 - a) + (i * .35 + lin(hexc(col)) * .65 * np.clip(gray(i) / max(gray(t[None])[0], .02), .3, 1.6)[..., None]) * a
    if blush: tint(field('cheek') + field('nose') * .30, rosy, blush * .8)
    if lips: tint(np.clip(field('lips') * 1.2, 0, 1), lips, .8)
    if lid: tint(np.clip(field('lid'), 0, 1), lid, .6)
    if freckles:
        r = np.random.default_rng(seed); m = np.zeros((B2, B2), np.float32); f = field('cheek') + field('nose') * .7
        for _ in range(9000):
            x, y = r.integers(1300, 2040), r.integers(400, 1700)
            if r.random() < f[y, x] * freckles: cv2.circle(m, (int(x), int(y)), int(r.integers(1, 4)), float(.25 + r.random() * .5), -1, cv2.LINE_AA)
        i *= 1 - blur(m, .8)[..., None] * np.array([.35, .5, .6])
    hc = lin(hexc(hair)); st = np.random.default_rng(seed + 5).random((B2, B2)).astype(np.float32); st = blur(st, .9); st = np.clip((st - .5) * 9 + .5, 0, 1)
    if scalp:
        a = gray(_sk('skin_young_african_male.jpg')); b = gray(_sk('skin_young_african_male_bare.jpg')); m = np.clip((blur(b, 2) - blur(a, 2)) / .07, 0, 1); m[:, :1250] = 0; m *= field('nape'); full = mh.sst(.70, .98, blur(m, 5)) * mh.sst(.55, .65, scalp); m = np.maximum(np.clip(m * (.55 + .75 * st) * scalp, 0, 1), full)[..., None]; i = i * (1 - m) + hc * (.5 + .9 * st[..., None] * (1 - full[..., None] * .6)) * m # stubble at the edge, solid where hair lies over it
    for k, n in ((beard, 'beard'), (mous, 'mous')):
        if k: m = np.clip(field(n) * k * (.35 + .9 * st), 0, .92)[..., None]; i = i * (1 - m) + hc * (.6 + .6 * st[..., None]) * m
    return np.clip(srgb(i), 0, 1).astype(np.float32)
def height_normal(h, k): # tangent space normal from a height image (v up)
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8; n = np.stack([-gx * k, gy * k, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5
def eye(col, size=512, rim='#1c120c'):
    s = size; y, x = np.mgrid[0:s, 0:s].astype(np.float32); x = (x + .5) / s * 2 - 1; y = (y + .5) / s * 2 - 1; r = np.hypot(x, y); a = np.arctan2(y, x); R = .385; c = lin(hexc(col)); im = np.ones((s, s, 3), np.float32) * lin(hexc('#efe8e2')); im *= (1 - .30 * np.clip((r - .55) / .45, 0, 1) ** 1.5)[..., None]; im[..., 1:] *= (1 - .16 * np.clip((r - .5) / .5, 0, 1))[..., None]
    n = noise(s, s, 6, 3); rng = np.random.default_rng(4); v = np.zeros((s, s), np.float32)
    for _ in range(46):
        th = rng.random() * 6.28; q = [(.98, th)]
        for k in range(9): q.append((q[-1][0] - .045, q[-1][1] + rng.normal() * .05))
        cv2.polylines(v, [np.array([[(p * np.cos(t) + 1) * s / 2, (p * np.sin(t) + 1) * s / 2] for p, t in q]).astype(np.int32)], False, .5, 1, cv2.LINE_AA)
    im *= 1 - blur(v, .7)[..., None] * np.array([.05, .35, .35]); f = np.zeros_like(r); ph = rng.random(9) * 6.28
    for k, w in enumerate((23, 41, 67, 97, 139)): f += np.sin(a * w + ph[k] + r * 14 * np.sin(k + 1)) / (k + 1.6)
    t = np.clip(r / R, 0, 1); iris = c * (.42 + 1.0 * np.clip(.5 + f * .32, 0, 1.3) * (1 - .35 * t))[..., None] * (1.35 - .75 * mh.sst(.45, 1., t))[..., None]; iris += c * (np.exp(-((t - .42) / .13) ** 2) * .55)[..., None] * np.array([1.5, 1.15, .7]); lb = mh.sst(.80, 1., t)[..., None]; iris = iris * (1 - lb * .82) + lin(hexc(rim)) * lb * .6
    m = 1 - mh.sst(R - .022, R + .022, r)[..., None]; im = im * (1 - m) + iris * m; p = 1 - mh.sst(.148, .172, r)[..., None]; im = im * (1 - p) + .004 * p; return np.clip(srgb(im), 0, 1).astype(np.float32)
def ringlets(w, h, n, amp, turns, seed, strands_=11, th=2.2, fill=.6): # ribbons of hair wound into springs: far side dark, near side lit
    r = np.random.default_rng(seed); S = 2; W, H = w * S, h * S; col = np.zeros((H, W), np.float32); al = np.zeros((H, W), np.float32); R = []
    for i in range(n): R.append((r.uniform(.24, .76) if n > 2 else (i + .5) / n, r.uniform(-.04, .06), r.uniform(.70, .98), amp * r.uniform(.8, 1.2), turns * r.uniform(.85, 1.15), r.random() * 6.28, r.normal(0, .06), r.uniform(.8, 1.15), 1 if r.random() < .5 else -1))
    for front in (0, 1):
        for cx, y0, ln, A, tn, ph, dr, br, hand in R:
            per = ln / tn
            for j in range(strands_):
                o = (j / (strands_ - 1) - .5) * per * fill; b2 = br * r.uniform(.72, 1.1) * (1.08 - .5 * abs(j / (strands_ - 1) - .5) * 2); k = int(26 * tn); t = np.linspace(0, 1, k); a = ph + t * 6.2832 * tn; tap = np.minimum(1, t * 6) * (1 - .45 * t ** 2); x = cx + dr * t + hand * A * tap * np.sin(a) + r.normal(0, .004); y = y0 + t * ln + o * (1 - .5 * t) + per * .16 * np.cos(a); z = np.cos(a)
                for q in range(k - 1):
                    if (z[q] > 0) != bool(front): continue
                    v = b2 * ((.40 + .62 * z[q] ** .8 + .25 * max(0, z[q]) ** 8) if front else .20 + .10 * (1 + z[q])) * (.70 + .42 * t[q]); p0 = (int(x[q] * W * 8), int(y[q] * H * 8)); p1 = (int(x[q + 1] * W * 8), int(y[q + 1] * H * 8)); tw = max(1, int(round(th * S * (1 - .55 * t[q])))); cv2.line(col, p0, p1, float(v), tw, cv2.LINE_AA, 3); cv2.line(al, p0, p1, 1., tw, cv2.LINE_AA, 3)
    return _card(col, al, w, h)
def _card(col, al, w, h):
    col = cv2.resize(col, (w, h), interpolation=cv2.INTER_AREA); al = cv2.resize(al, (w, h), interpolation=cv2.INTER_AREA); c = np.where(al > .02, col / np.maximum(al, .02), 0); m = al > .3; c = grow(c[..., None], m, 40)[..., 0]; c = np.where(m | (c > 0), c, .4); return np.dstack([c, c, c, np.clip(al * 1.15, 0, 1)]).astype(np.float32)
def strands(kind, w=256, h=512, seed=0): # one clump card: RGBA, root at the top
    if kind == 'curl': return ringlets(w, h, 5, .125, 3.3, seed)
    if kind == 'spring': return ringlets(w, h, 3, .17, 2.4, seed, 15, 2.6)
    if kind == 'coil': return ringlets(w, h, 13, .062, 6.5, seed, 7, 1.8, .7)
    r = np.random.default_rng(seed); S = 2; W, H = w * S, h * S; col = np.zeros((H, W), np.float32); al = np.zeros((H, W), np.float32); n = {'wave': 120, 'straight': 170, 'fuzz': 220}[kind]
    for i in range(n):
        x0 = r.normal(.5, .17 if kind != 'fuzz' else .24); ln = r.uniform(.62, .98) if i % 5 else r.uniform(.35, .6); y0 = r.uniform(-.02, .05) if kind != 'fuzz' else r.uniform(0, .55); ph = r.random() * 6.28; amp = {'wave': r.uniform(.015, .05), 'straight': r.uniform(0, .014), 'fuzz': r.uniform(.01, .05)}[kind]; fr = {'wave': r.uniform(1, 2.2), 'straight': 1., 'fuzz': r.uniform(1, 2.5)}[kind]; dr = r.normal(0, .10); br = r.uniform(.45, 1.); k = 60; t = np.linspace(0, 1, k); y = y0 + t * ln * (1 if kind != 'fuzz' else .5); a = ph + t * 6.28 * fr; x = x0 + dr * t + amp * np.sin(a) * np.minimum(1, t * 5); lit = .55 + .45 * np.cos(a + .6) if kind == 'wave' else np.ones(k) * .9; th = {'wave': 3., 'straight': 2.6, 'fuzz': 2.4}[kind] * S
        for q in range(k - 1): tw = max(1, int(round(th * (1 - .75 * t[q])))); p0 = (int(x[q] * W * 8), int(y[q] * H * 8)); p1 = (int(x[q + 1] * W * 8), int(y[q + 1] * H * 8)); cv2.line(col, p0, p1, float(br * (.45 + .75 * lit[q]) * (.62 + .5 * t[q])), tw, cv2.LINE_AA, 3); cv2.line(al, p0, p1, 1., tw, cv2.LINE_AA, 3)
    return _card(col, al, w, h)
# ---- original fabric prints, drawn in texture space (u,v in repeats)
def pattern(kind, h, w, scale, cols, seed=3):
    c = [lin(hexc(x)) for x in cols]; im = np.ones((h, w, 3), np.float32) * c[0]; r = np.random.default_rng(seed); s = scale; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    def leaf(cx, cy, L_, a, col, wd=.32, ribs=True):
        t = np.linspace(0, 1, 14); W_ = np.sin(t * np.pi) ** .8 * L_ * wd; dx, dy = np.cos(a), np.sin(a); pts = [(cx + dx * L_ * u - dy * q, cy + dy * L_ * u + dx * q) for u, q in zip(t, W_)] + [(cx + dx * L_ * u + dy * q, cy + dy * L_ * u - dx * q) for u, q in zip(t[::-1], W_[::-1])]; cv2.fillPoly(im, [np.array(np.array(pts) * 8, np.int32)], tuple(map(float, col)), cv2.LINE_AA, 3)
        if ribs: cv2.line(im, (int(cx * 8), int(cy * 8)), (int((cx + dx * L_ * .95) * 8), int((cy + dy * L_ * .95) * 8)), tuple(map(float, col * .6)), max(1, int(L_ * .03)), cv2.LINE_AA, 3)
    if kind == 'hibiscus':
        n = int(h * w / (s * s) * 1.5)
        for k in range(n):
            cx, cy = r.random() * w, r.random() * h
            for q in range(3): leaf(cx, cy, s * r.uniform(.5, .75), r.random() * 6.28, c[3 + q % 2], .24)
        P = []
        for _ in range(4000):
            p = r.random(2) * [w, h]
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (s * .95) ** 2 for q in P): P.append(p)
        for cx, cy in P:
            a0 = r.random() * 6.28; R = s * r.uniform(.30, .42)
            for q in range(5):
                a = a0 + q * 1.2566; ex, ey = cx + np.cos(a) * R * .55, cy + np.sin(a) * R * .55; cv2.ellipse(im, (int(ex * 8), int(ey * 8)), (int(R * .62 * 8), int(R * .44 * 8)), np.degrees(a), 0, 360, tuple(map(float, c[1] * (.90 + .1 * (q % 2)))), -1, cv2.LINE_AA, 3); cv2.line(im, (int(cx * 8), int(cy * 8)), (int((cx + np.cos(a) * R * .8) * 8), int((cy + np.sin(a) * R * .8) * 8)), tuple(map(float, c[2])), max(1, int(R * .06)), cv2.LINE_AA, 3)
            cv2.circle(im, (int(cx * 8), int(cy * 8)), int(R * .17 * 8), tuple(map(float, c[2])), -1, cv2.LINE_AA, 3)
    elif kind == 'palm':
        for _ in range(int(h * w / (s * s) * 2.2)):
            cx, cy, a0 = r.random() * w, r.random() * h, r.random() * 6.28
            for q in range(9): leaf(cx, cy, s * (.62 - abs(q - 4) * .055), a0 + (q - 4) * .26, c[1 + r.integers(0, len(c) - 1)], .09, False)
    elif kind == 'flamingo' or kind == 'pelican':
        P = []
        for _ in range(3000):
            p = r.random(2) * [w, h]
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > (s * .9) ** 2 for q in P): P.append(p)
        for cx, cy in P: # small bird mark of our own: body, neck, legs
            f = 1 if r.random() < .5 else -1; col = tuple(map(float, c[1])); k = s * .4; pt = lambda *a: np.array([[(cx + f * u * k) * 8, (cy + v * k) * 8] for u, v in a], np.int32)
            cv2.ellipse(im, (int(cx * 8), int(cy * 8)), (int(k * .48 * 8), int(k * .28 * 8)), -20 * f, 0, 360, col, -1, cv2.LINE_AA, 3); cv2.polylines(im, [pt((.35, -.1), (.62, -.35), (.45, -.62), (.6, -.88), (.8, -.82))], False, col, max(2, int(k * .13)), cv2.LINE_AA, 3); cv2.polylines(im, [pt((0, .2), (.03, .95))], False, tuple(map(float, c[2])), max(1, int(k * .06)), cv2.LINE_AA, 3); cv2.fillPoly(im, [pt((.78, -.9), (1.08, -.7), (.8, -.74))], tuple(map(float, c[2])), cv2.LINE_AA, 3)
    elif kind == 'stripe': im = np.where((((x / s) % 1) < .5)[..., None], c[0], c[1]).astype(np.float32)
    elif kind == 'hstripe': im = np.where((((y / s) % 1) < .42)[..., None], c[1], c[0]).astype(np.float32)
    elif kind == 'plaid':
        a = ((x / s) % 1); b = ((y / s) % 1); m1 = (a < .4) * 1.; m2 = (b < .4) * 1.; k = (m1 + m2) / 2; im = c[0] * (1 - k[..., None]) + c[1] * k[..., None]; l = ((np.abs(a - .7) < .03) | (np.abs(b - .7) < .03))[..., None]; im = np.where(l, c[-1], im).astype(np.float32)
    elif kind == 'dots': im = np.where((np.hypot((x / s) % 1 - .5, ((y / s) + ((x // s) % 2) * .5) % 1 - .5) < .2)[..., None], c[1], c[0]).astype(np.float32)
    elif kind == 'tiedye':
        a = np.arctan2(y - h * .45, x - w * .5); q = np.hypot(y - h * .45, x - w * .5) / s; v = (a / 6.283 * 3 + q * .35 + noise(h, w, s * .3, 5) * .4) % 1 * len(c); i0 = v.astype(int) % len(c); f = (v % 1)[..., None]; f = f * f * (3 - 2 * f); C = np.stack(c); im = (C[i0] * (1 - f) + C[(i0 + 1) % len(c)] * f).astype(np.float32)
    elif kind == 'camo':
        im = np.ones((h, w, 3), np.float32) * c[0]
        for k in range(1, len(c)): im[noise(h, w, s * .5, seed + k) > .56] = c[k]
    return im # linear
