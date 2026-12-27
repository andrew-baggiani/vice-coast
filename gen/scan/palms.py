"""Palms for the game, modelled here leaf by leaf (no scan to be had): a coconut palm, a royal palm and a cabbage palm.
Fronds are built from single leaflets, photographed flat, and hung on the crown as bent strips; far pictures are taken of the finished palm.
usage: python3 palms.py tiles | palm royal sabal     out: like trees.py"""
import sys, json, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import paths
from common import *; from PIL import Image, ImageFilter; from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
OUT = paths.OUT; AW, AH = 2048, 1024; FW, FH = 1536, 341
def leafmat():
    m = bpy.data.materials.new('leaf'); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; c = N.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'col'; N.links.new(c.outputs[0], b.inputs['Base Color']); return m
class Leaves:
    def __init__(s): s.V, s.F, s.C = [], [], []
    def strip(s, pts, wid, col, up=(0, 0, 1), fold=.25): # a leaflet: folded along its middle, coloured from base to tip
        n = len(pts); b = len(s.V); up = np.array(up, float)
        for i in range(n):
            t = pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]; t /= np.linalg.norm(t) + 1e-9; sd = np.cross(up, t); sd /= np.linalg.norm(sd) + 1e-9; w = wid[i] / 2
            s.V += [pts[i] - sd * w - up * w * fold, pts[i] + up * w * fold * .4, pts[i] + sd * w - up * w * fold]; c = np.array(col[i]); s.C += [c * .94, c * 1.22, c]
        for i in range(n - 1): q = b + i * 3; s.F += [(q, q + 1, q + 4, q + 3), (q + 1, q + 2, q + 5, q + 4)]
    def mesh(s, name='l'):
        me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in s.V], [], s.F); k = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); k.data.foreach_set('color', np.c_[np.clip(np.array(s.C), 0, 1), np.ones(len(s.C))].astype(np.float32).ravel()); me.materials.append(leafmat()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def frond(seed, L=4.6, Wm=.98, kind='green', N=104):
    r = np.random.default_rng(seed); q = Leaves(); dead = kind == 'dead'; G = np.array([.105, .165, .040]) if not dead else np.array([.30, .205, .105]); Y = np.array([.30, .30, .075]) if not dead else np.array([.42, .30, .17]); B = np.array([.26, .17, .075])
    x = lambda t: np.array([t * L, .10 * math.sin(t * 2.2 + seed) * t, .02]); n = 26; q.strip([x(i / n) + [0, 0, .03] for i in range(n + 1)], [.075 * (1 - i / n) ** .8 + .010 for i in range(n + 1)], [(Y * 1.15 if not dead else B * 1.2) for i in range(n + 1)], fold=.5)
    for sd in (-1, 1):
        for i in range(N):
            t = .15 + .85 * (i + r.uniform(-.3, .3)) / N; t = min(t, .998)
            if r.random() < (.04 if not dead else .28): continue
            f = min(1, .42 + (t - .15) * 2.3) if t < .42 else 1 - .72 * ((t - .42) / .58) ** 1.7; l = Wm * 1.06 * f * r.uniform(.90, 1.06); a = math.radians(78 - 46 * t ** 1.2 + r.normal(0, 4 if not dead else 11)); p = x(t); K = 7; d = np.array([math.cos(a), sd * math.sin(a), 0]); w = .047 * (.75 + .25 * f) * r.uniform(.55, 1.05); bend = r.uniform(.10, .34) * (1 if not dead else 2.2); pts = [p.copy()]; brk = r.integers(3, 6) if r.random() < (.05 if not dead else .35) else 99
            for k in range(K): ang = a - bend * (k / K) ** 1.2 - (r.uniform(.5, 1.2) if k >= brk else 0); pts.append(pts[-1] + np.array([math.cos(ang), sd * math.sin(ang), 0]) * l / K)
            z = r.uniform(-.02, .03); pts = [u + [0, 0, z * (j / K)] for j, u in enumerate(pts)]; g = r.uniform(.72, 1.22); y = r.random(); C = []
            for k in range(K + 1): u = k / K; c = G * g * (1 - .1 * u) + Y * (.10 + .20 * u ** 2) * (y ** 2); c = c * (1 - .85 * max(0, u - (.80 if y > .55 else .93)) / .2) + B * .85 * max(0, u - (.80 if y > .55 else .93)) / .2; C.append(c)
            q.strip(pts, [w * (.55 + .45 * min(1, k * .7)) * (1 - (k / K) ** 3 * .92) for k in range(K + 1)], C, up=(0, 0, 1))
    return q
def fan(seed, dead=False): # a cabbage palm leaf: a fan with a bent midrib, split to threads at the tips
    r = np.random.default_rng(seed); q = Leaves(); G = np.array([.115, .175, .060]) if not dead else np.array([.33, .235, .13]); Y = np.array([.30, .32, .10]) if not dead else np.array([.44, .33, .20]); R = 1.0; q.strip([np.array([0, -1.05 + .30 * i, 0]) for i in range(5)], [.05, .045, .04, .035, .02], [Y] * 5, fold=.5); n = 58
    for i in range(n):
        u = (i + .5) / n * 2 - 1; a = u * 2.45; c = np.array([0, .10 - .20 * abs(u), 0]); l = R * (1.0 - .22 * abs(u) ** 2) * r.uniform(.93, 1.03) * (r.uniform(.5, 1) if dead else 1); d = np.array([math.sin(a), math.cos(a), 0]); g = r.uniform(.78, 1.18); K = 8; pts = [c]; ang = a + r.normal(0, .02); bd = r.normal(0, .10) + (.35 * u)
        for k in range(K): e = ang + bd * (k / K) ** 2; pts.append(pts[-1] + np.array([math.sin(e), math.cos(e), 0]) * l / K)
        z = .02 * (i % 2); w = [.012 + .070 * (k / K) * (1 if k / K < .62 else max(.10, 1 - (k / K - .62) / .38 * .95)) for k in range(K + 1)]; C = [G * g * (1 + .15 * (k / K)) + Y * (.25 * (k / K) ** 3) for k in range(K + 1)]; q.strip([p + [0, 0, z] for p in pts], w, C)
        if r.random() < .5: q.strip([pts[5] + [0, 0, .01], pts[7] + r.normal(0, .03, 3) * [1, 1, 0], pts[8] + r.normal(0, .06, 3) * [1, 1, 0]], [.004, .003, .002], [Y * .9] * 3)
    return q
def bleed(c, a, thr=.35): i = distance_transform_edt(a < thr, return_distances=False, return_indices=True); return c[i[0], i[1]]
def shot(q, cx, cy, w, h, W, H, spp=48): # flat photograph
    reset(); q.mesh(); R = cam((cx, cy, 0), (0, 0, 1), w, h, up=(0, 1, 0), dist=6); s = bpy.context.scene; s.render.pixel_aspect_x = 1; dc, al, nr, ao = passes(W, H, spp, .05, R); lit = .72 + .34 * np.clip(nr[..., 0] * .35 + nr[..., 1] * .45 + .35, 0, 1); return dc * (.55 + .45 * ao)[..., None] * lit[..., None], al
def ringbark(kind, W, H): # palm trunks: ring scars, fine cracks. kind coco | royal | boots
    b = np.asarray(Image.open(f"{paths.LIB}bark/{'Bark010' if kind == 'royal' else 'Bark003'}/1K-JPG/{'Bark010' if kind == 'royal' else 'Bark003'}_1K-JPG_Color.jpg").convert('RGB').resize((1024, 1024))).astype(np.float32) / 255; b = lin(b); r = np.random.default_rng(5); y, x = np.mgrid[0:H, 0:W].astype(np.float32); v = b[(y * 1.6).astype(int) % 1024, (x * 1024 / W).astype(int) % 1024]; g = v.mean(-1, keepdims=True); base = np.array({'coco': (.29, .245, .195), 'royal': (.40, .385, .345), 'boots': (.25, .20, .15)}[kind]); c = base * (.45 + .55 * g / g.mean()) if kind != 'royal' else base * (.75 + .25 * g / g.mean())
    per = lambda n, s: gaussian_filter(np.random.default_rng(n).normal(size=(H, W)), s, mode='wrap') / gaussian_filter(np.random.default_rng(n).normal(size=(H, W)), s, mode='wrap').std()
    if kind == 'boots': # crossed stubs of old leaves
        for k in range(26):
            for sd in (-1, 1):
                yy = (k + .5 * (sd > 0)) * H / 13 % H; xx = np.arange(W); 
        u = (x / W * 5 + .11 * per(11, 16)) % 1; vv = (y / H * 6 + .10 * per(12, 16)) % 1; d = np.minimum(np.abs(u - vv), np.abs(u - vv + 1)); d = np.minimum(d, np.abs(u - vv - 1)); e = np.minimum(np.abs(u + vv - 1), np.minimum(np.abs(u + vv), np.abs(u + vv - 2))); m = np.exp(-(np.minimum(d, e) / (.10 + .03 * per(13, 9))) ** 2) * (1 + .25 * per(14, 6)) + .12 * per(3, (6, 1.2)); c = c * (.40 + 1.15 * np.clip(m, 0, 1.2))[..., None]; c[..., 0] *= 1.06
        return c * (.85 + .15 * per(9, 14))[..., None]
    n = 18 if kind == 'coco' else 11; w = per(1, (9, 46)) * .0042 + per(2, (26, 60)) * .0045; t = (y / H + w) * n; f = t % 1; sc = np.exp(-((f - .5) / (.07 if kind == 'coco' else .05)) ** 2); ed = np.exp(-((f - .60) / .05) ** 2); k = np.array([np.random.default_rng(40 + int(i)).uniform(.82, 1.12) for i in range(n + 2)]); c = c * k[np.clip((t % n).astype(int), 0, n)][..., None] * (1 - (.42 if kind == 'coco' else .22) * sc + (.22 if kind == 'coco' else .10) * ed)[..., None]
    cr = per(6, (16, 1.1)); c *= (1 - (.30 if kind == 'coco' else .10) * np.clip(cr - .8, 0, 1.5) / 1.5)[..., None]; st = per(7, (60, 9)); c *= (1 - (.16 if kind == 'coco' else .20) * np.clip(st - .3, 0, 2) / 2)[..., None]; li = per(8, 7); c = c * (1 - .25 * np.clip(li - 1.1, 0, 1))[..., None] + np.array([.40, .42, .36]) * (.22 * np.clip(li - 1.1, 0, 1))[..., None]; return c
def tiles():
    A = np.zeros((AH, AW, 3), np.float32); M = np.zeros((AH, AW), np.float32)
    for i, q in enumerate((frond(1), frond(2, N=96), frond(3, kind='dead', N=80))): c, a = shot(q, 2.35, 0, 4.7, 4.7 * FH / FW * 1.0, FW, FH) if 0 else frshot(q); A[i * FH:(i + 1) * FH, :FW] = bleed(c, a); M[i * FH:(i + 1) * FH, :FW] = a
    A[:768, 1536:1792] = ringbark('coco', 256, 768); A[:768, 1792:] = ringbark('royal', 256, 768); y, x = np.mgrid[0:256, 0:256] / 255.; n = gaussian_filter(np.random.default_rng(3).normal(size=(256, 256)), (24, 2)); n /= n.std(); A[768:, 1536:1792] = np.array([.16, .235, .075]) * (.88 + .10 * n + .10 * y)[..., None] * (1 - .35 * np.exp(-(y / .06) ** 2))[..., None]
    for k in range(4): # green and brown coconuts, lit from above
        cx, cy = (k % 2 + .5) / 2, (k // 2 + .5) / 2; d = np.hypot(x - cx, y - cy) / .25; m = d < 1.3; z = np.sqrt(np.clip(1 - d ** 2, 0, 1)); s = .45 + .55 * np.clip(z * .6 - (y - cy) / .25 * .6 + .2, 0, 1); A[768:, 1792:][m] = (np.array([[.23, .27, .07], [.30, .25, .08], [.24, .15, .07], [.27, .30, .08]][k]) * (s * (.92 + .08 * n))[..., None])[m]
    M[:, FW:] = 1; sv(srgb(A), 'palm_c.png'); sv(M, 'palm_m.png')
    A = np.zeros((AH, AW, 3), np.float32); M = np.zeros((AH, AW), np.float32)
    for i in range(6): c, a = shot(fan(20 + i, i > 3), 0, 0, 2.2, 2.2, 512, 512); X, Y = i % 3 * 512, i // 3 * 512; A[Y:Y + 512, X:X + 512] = bleed(c, a); M[Y:Y + 512, X:X + 512] = a
    A[:512, 1536:] = ringbark('coco', 512, 512); A[512:, 1536:] = ringbark('boots', 512, 512); M[:, 1536:] = 1; sv(srgb(A), 'sabal_c.png'); sv(M, 'sabal_m.png')
def frshot(q): # the frond is long: photograph it in true proportion, then squeeze its width to the tile
    c, a = shot(q, 2.32, 0, 4.68, 4.68 * (640 / 1536), 1536, 640, 40); f = lambda z: np.asarray(Image.fromarray(z.astype(np.float32)).resize((FW, FH), Image.BOX)); al = f(a); rgb = np.stack([f(c[..., k] * a) for k in range(3)], -1) / np.maximum(al, 1e-3)[..., None]; return rgb, al
sv = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(OUT + n)
HALF = 4.68 * (640 / 1536) / 2 # half the width of a frond tile in metres
class Tree:
    def __init__(s): s.P, s.N, s.U, s.C, s.S, s.I = [], [], [], [], [], []
    def grid(s, P, N, U, C, leaf): # rows x cols
        r, c = len(P), len(P[0]); b = len(s.P)
        for i in range(r):
            for j in range(c): s.P.append(P[i][j]); n = np.array(N[i][j], float); s.N.append(n / (np.linalg.norm(n) + 1e-9)); s.U.append(U[i][j]); s.C.append(C[i][j]); s.S.append(leaf)
        for i in range(r - 1):
            for j in range(c - 1): q = b + i * c + j; s.I += [q, q + 1, q + c + 1, q, q + c + 1, q + c]
def uv(px, py): return (px / AW, 1 - py / AH)
def trunk(T, path, rad, H, tile, rep, k=10, y0=0, y1=1, shade=lambda t: 1): # tile: x0, x1, y0, y1 in pixels; rep: metres covered by one tile
    n = max(2, int(math.ceil((y1 - y0) * H / rep))); 
    for q in range(n): # one copy of the picture after another, every second one upside down so it joins
        a, b = y0 + (y1 - y0) * q / n, y0 + (y1 - y0) * (q + 1) / n; R = 4; P, N, U, C = [], [], [], []
        for i in range(R + 1):
            t = a + (b - a) * i / R; c = path(t); f = i / R; f = f if q % 2 == 0 else 1 - f; P.append([c + np.array([math.cos(j / k * 2 * math.pi), math.sin(j / k * 2 * math.pi), 0]) * rad(t) for j in range(k + 1)]); N.append([(math.cos(j / k * 2 * math.pi), math.sin(j / k * 2 * math.pi), .05) for j in range(k + 1)]); U.append([uv(tile[0] + 1 + (tile[1] - tile[0] - 2) * j / k, tile[3] - 1 - (tile[3] - tile[2] - 2) * f) for j in range(k + 1)]); C.append([shade(t)] * (k + 1))
        T.grid(P, N, U, C, 0)
def hang(T, top, az, el, L, row, g, seg=7, droop=1., side=1., flip=False, c0=1., roll=0): # a frond: a strip bent by its own weight, its leaflets hanging from the midrib
    t_ = np.linspace(0, 1, seg + 1); p = np.array(top, float); P, N, U, C = [], [], [], []; e = el; h = np.array([math.cos(az), math.sin(az), 0]); sd0 = np.array([-math.sin(az), math.cos(az), 0]); W = HALF * L / 4.68 * side; up = np.array([0, 0, 1.])
    for i, t in enumerate(t_):
        if i: e = el - g * (t ** 1.35); p = p + (h * math.cos(e) + up * math.sin(e)) * L / seg
        ax = h * math.cos(e) + up * math.sin(e); nn = -h * math.sin(e) + up * math.cos(e); ro = roll * t; sd = sd0 * math.cos(ro) + nn * math.sin(ro); nn = nn * math.cos(ro) - sd0 * math.sin(ro); d1, d2 = .22 + .35 * t * droop, .55 + .65 * droop * (.4 + .6 * t); a = sd * math.cos(d1) - nn * math.sin(d1); b = sd * math.cos(d2) - nn * math.sin(d2); a_ = -sd * math.cos(d1) - nn * math.sin(d1); b_ = -sd * math.cos(d2) - nn * math.sin(d2)
        P.append([p + a_ * W * .45 + b_ * W * .55, p + a_ * W * .45, p, p + a * W * .45, p + a * W * .45 + b * W * .55]); s_ = sd; N.append([nn * .75 - s_ * .65, nn - s_ * .35, nn, nn + s_ * .35, nn * .75 + s_ * .65]); X = FW * (.004 + .99 * t); Y0 = row * FH; f = [1, .725, .5, .275, 0] if not flip else [0, .275, .5, .725, 1]; U.append([uv(X, Y0 + 1 + (FH - 2) * q) for q in f]); sh = c0 * (.62 + .38 * min(1, t * 1.8)); C.append([sh * .92, sh, sh * 1.04, sh, sh * .92])
    T.grid(P, N, U, C, 1)
def ball(T, c, r, k): # coconut
    X, Y = 1792 + k % 2 * 128, 768 + k // 2 * 128; P, N, U, C = [], [], [], []
    for i in range(4):
        a = -1.35 + 2.7 * i / 3; P.append([np.array(c) + np.array([math.cos(j) * math.cos(a), math.sin(j) * math.cos(a), math.sin(a) * 1.2]) * r for j in np.linspace(0, 2 * math.pi, 7)]); N.append([(math.cos(j) * math.cos(a), math.sin(j) * math.cos(a), math.sin(a)) for j in np.linspace(0, 2 * math.pi, 7)]); U.append([uv(X + 20 + 88 * j / 6, Y + 108 - 88 * i / 3) for j in range(7)]); C.append([.8] * 7)
    T.grid(P, N, U, C, 0)
def palm(): # coconut palm: leaning, slender, heavy fronds
    T = Tree(); H = 9.2; r = np.random.default_rng(8); path = lambda t: np.array([1.35 * t ** 1.9, .12 * math.sin(t * 5), t * H]); rad = lambda t: .150 - .035 * t + .17 * math.exp(-t * H * 1.7) + .010 * math.sin(t * 40); trunk(T, path, rad, H, (1536, 1792, 0, 768), 2.3, shade=lambda t: .70 + .30 * min(1, t * 6) - .30 * max(0, (t - .9) / .1)); top = path(1.0); n = 25
    for f in range(n): u = f / (n - 1); az = f * 2.39996 + r.normal(0, .10); el = math.radians(82 - 108 * u ** .92) + r.normal(0, .06); L = (3.6 + 1.2 * min(1, u * 3)) * r.uniform(.94, 1.06); hang(T, top + [math.cos(az) * .06, math.sin(az) * .06, .05 - .28 * u], az, el, L, int(r.random() < .5), 1.25 + .45 * r.random() - .55 * u, droop=.8 + .8 * u, flip=r.random() < .5, c0=1.05 - .30 * u, roll=r.normal(0, .5), side=.92)
    for f in range(3): az = 1.1 + f * 2.2; hang(T, top + [math.cos(az) * .10, math.sin(az) * .10, -.35], az, math.radians(-48 - 8 * f), 3.3, 2, .55, seg=5, droop=1.6, c0=.95, side=.7)
    for k in range(9): a = k * 2.4; ball(T, top + [math.cos(a) * .27, math.sin(a) * .27, -.42 - .10 * (k % 3)], .125, k % 4)
    return T, 'palm'
def royal(): # royal palm: a column of a trunk, a green shaft, a full head
    T = Tree(); H = 11.0; r = np.random.default_rng(9); path = lambda t: np.array([.05 * math.sin(t * 3), 0, t * H]); rad = lambda t: .215 + .055 * math.sin(min(1, t * 1.15) * math.pi) - .055 * t + .10 * math.exp(-t * H * 2); trunk(T, path, rad, H, (1792, 2048, 0, 768), 3.0, shade=lambda t: .82 + .18 * min(1, t * 8)); top = path(1.0); sh = lambda t: top + np.array([0, 0, 1.65 * t]); trunk(T, sh, lambda t: .185 - .085 * t + .035 * math.sin(t * math.pi), 1.65, (1536, 1792, 768, 1024), 1.7, shade=lambda t: 1.); top = sh(1.0); n = 18
    for f in range(n): u = f / (n - 1); az = f * 2.39996 + r.normal(0, .08); el = math.radians(80 - 88 * u) + r.normal(0, .05); L = (3.4 + .7 * min(1, u * 3)) * r.uniform(.95, 1.05); hang(T, top + [math.cos(az) * .05, math.sin(az) * .05, -.05 - .22 * u], az, el, L, int(r.random() < .5), 1.45 + .3 * r.random() - .3 * u, droop=1.0 + .5 * u, flip=r.random() < .5, c0=1.05 - .25 * u, roll=r.normal(0, .35), side=.98)
    hang(T, top + [.08, 0, -1.6], 2.2, math.radians(-55), 2.9, 2, .5, seg=5, droop=1.6, c0=.95, side=.6); return T, 'palm'
def sabal(): # cabbage palm: a round head of fans over a rough trunk
    T = Tree(); H = 6.4; r = np.random.default_rng(10); path = lambda t: np.array([.25 * math.sin(t * 2.4), .1 * t, t * H]); rad = lambda t: .185 + .02 * math.sin(t * 9) + .05 * math.exp(-t * H * 2); trunk(T, path, rad, H * .72, (1536, 2048, 0, 512), 2.2, y1=.72, shade=lambda t: .75 + .25 * min(1, t * 5)) if 0 else None
    p1 = lambda t: path(t * .74); trunk(T, p1, lambda t: rad(t * .74), H * .74, (1536, 2048, 0, 512), 2.2, shade=lambda t: .75 + .25 * min(1, t * 5)); p2 = lambda t: path(.74 + .26 * t); trunk(T, p2, lambda t: .20 + .085 * t, H * .26, (1536, 2048, 512, 1024), 1.6, shade=lambda t: .95 - .35 * t); top = path(1.0); n = 40
    for f in range(n):
        u = f / (n - 1); az = f * 2.39996 + r.normal(0, .12); el = math.radians(86 - 142 * u) + r.normal(0, .08); d = np.array([math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)]); L = r.uniform(.95, 1.25); q = int(r.integers(4)) if u < .90 else 4 + int(r.integers(2)); X, Y = q % 3 * 512, q // 3 * 512; sz = r.uniform(.95, 1.12) * 1.02; c = top + [0, 0, -.15 - .35 * u] + d * L; up = np.array([0, 0, 1.]); sd = np.cross(up, d); sd /= np.linalg.norm(sd) + 1e-6; nn = np.cross(d, sd); g = .55 + .35 * r.random(); P, N, U, C = [], [], [], []; sh = 1.05 - .42 * u
        for i in range(5):
            t = i / 4; w = t * 2 - 1; along = c + d * w * sz * (1 - .12 * max(0, w)) - up * g * max(0, w + .15) ** 2 * sz * .75; row, nr, ur, cr = [], [], [], []
            for j in range(3): s_ = j - 1; row.append(along + sd * s_ * sz - nn * (.30 * abs(s_)) * sz * (.4 + .6 * t) - up * .10 * abs(s_)); nr.append(nn * .8 + d * .35 + sd * s_ * .45 + up * .2); ur.append(uv(X + 3 + 506 * j / 2, Y + 509 - 506 * t)); cr.append(sh * (.60 + .40 * min(1, t * 1.6)))
            P.append(row); N.append(nr); U.append(ur); C.append(cr)
        T.grid(P, N, U, C, 1)
    return T, 'sabal'
def finish(key):
    t0 = time.time(); T, tx = {'palm': palm, 'royal': royal, 'sabal': sabal}[key](); P = np.array(T.P); N = np.array(T.N); reset(); me = bpy.data.meshes.new('t'); me.from_pydata([tuple(p) for p in P], [], [tuple(T.I[i:i + 3]) for i in range(0, len(T.I), 3)]); L = me.uv_layers.new(name='UVMap'); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); L.uv.foreach_set('vector', np.array(T.U, np.float32)[vi].ravel()); k = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); cc = np.array(T.C, np.float32); k.data.foreach_set('color', np.c_[cc, cc, cc, np.ones(len(cc))].astype(np.float32).ravel())
    m = bpy.data.materials.new('t'); m.use_nodes = True; G = m.node_tree; b = G.nodes['Principled BSDF']; i1 = G.nodes.new('ShaderNodeTexImage'); i1.image = bpy.data.images.load(OUT + tx + '_c.png'); i2 = G.nodes.new('ShaderNodeTexImage'); i2.image = bpy.data.images.load(OUT + tx + '_m.png'); i2.image.colorspace_settings.name = 'Non-Color'; v = G.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'col'; x = G.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; G.links.new(i1.outputs[0], x.inputs[6]); G.links.new(v.outputs[0], x.inputs[7]); G.links.new(x.outputs[2], b.inputs['Base Color']); gt = G.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .4; G.links.new(i2.outputs[0], gt.inputs[0]); G.links.new(gt.outputs[0], b.inputs['Alpha']); me.materials.append(m); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o)
    H = P[:, 2].max(); W2 = np.abs(P[:, :2]).max() * 1.02; F = 256; fc = np.zeros((F, F * 8, 3), np.float32); fm = np.zeros((F, F * 8), np.float32); w = max(2 * W2, H * 1.02); SS = 3
    for k in range(8):
        a = k * np.pi / 4; R = cam((0, 0, H * .5), (np.sin(a), -np.cos(a), .06), w, w, dist=80); dc, al, nr, ao = passes(F * SS, F * SS, 16, H * .10, R); lit = .66 + .34 * np.clip(np.abs(nr[..., 1]) * .7 + .35, 0, 1); f = lambda z: z.reshape(F, SS, F, SS, -1).mean((1, 3)); A = f(al)[..., 0]; col = f(dc * (.45 + .55 * ao ** .8)[..., None] * lit[..., None] * al[..., None]) / np.maximum(A, 1e-3)[..., None]; fc[:, k * F:(k + 1) * F] = bleed(col, A); fm[:, k * F:(k + 1) * F] = np.clip(A * 1.25, 0, 1)
    yup = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); wood = int((np.array(T.S) == 0).sum()); json.dump(dict(p=np.round(yup(P), 3).ravel().tolist(), n=np.round(yup(N), 3).ravel().tolist(), u=np.round(np.array(T.U), 4).ravel().tolist(), c=np.round(T.C, 3).tolist(), s=T.S, i=[int(q) for q in T.I], h=float(H), w=float(w), wood=wood, tex=tx), open(OUT + key + '.json', 'w')); sv(srgb(fc), key + '_fc.png'); sv(fm, key + '_fm.png'); print(key, 'tris', len(T.I) // 3, 'verts', len(P), 'h', round(H, 2), 'w', round(w, 2), round(time.time() - t0), 's', flush=True)
if __name__ == '__main__':
    for a in sys.argv[1:]: tiles() if a == 'tiles' else finish(a)
