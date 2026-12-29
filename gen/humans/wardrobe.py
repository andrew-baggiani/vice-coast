"""Clothes: library garments cut, layered, recoloured and printed with our own designs."""
import numpy as np, cv2, mh, paint, hair
from PIL import Image, ImageDraw, ImageFont
from pieces import *
OUT = {o['id']: o for o in mh.CAT['outfits']}; CATS = {k: {x['id']: x for x in mh.CAT[k]} for k in ('shoes', 'hair', 'eyebrows', 'eyelashes', 'teeth', 'hats')}
PART = dict(skin=0, eye=1, mouth=2, brow=3, hair=4, top=5, bottom=6, accent=7, shoes=8, metal=9, hat=10, glass=11, extra=12, under=13, sole=14)
S2 = 2048
def flat(v=.5, s=512, seed=1, weave=.05): # plain cloth, slight weave; stored neutral, tinted in game
    n = np.random.default_rng(seed).random((s, s)).astype(np.float32); a = np.full((s, s), v, np.float32) * (1 + weave * (paint.blur(n, .8) - .5) * 4); return np.repeat(paint.srgb(a)[..., None], 3, 2)
def neutral(img, mask=None, keep=1., target=.5): # keep only light and shade so any dye works
    g = paint.lin(paint.gray(img)); m = np.median(g[mask]) if mask is not None else np.median(g); g = np.clip(target * (np.maximum(g, .002) / max(m, .002)) ** keep, 0, 1); return np.repeat(paint.srgb(g)[..., None].astype(np.float32), 3, 2)
def rdn(f): return paint.rd(f, S2)[..., :3] if f else None
def uvm(m, s=S2): return paint.uvmap(m.UV, np.zeros((len(m.F), 3, 1)), s, s)[1]
def arm(B, V): return np.where(V[:, 0] > 0, B.along(V, 'upperarm_l', 'lowerarm_l'), B.along(V, 'upperarm_r', 'lowerarm_r')), np.abs(V[:, 0]) > abs(B.J['upperarm_l'][0]) * .93
def leg(B, V): return np.where(V[:, 0] > 0, B.along(V, 'thigh_l', 'calf_l'), B.along(V, 'thigh_r', 'calf_r'))
def hatw(B, id='fedora01', straw=True): o = CATS['hats'][id]; m = B.wear(o['file'], 'hat', PART['hat'], hide=False); m.alb = neutral(rdn(o['material']['diffuse']), uvm(m), .35); m.tint = True; m.nor = rdn(o['material'].get('normal')); m.keep = len(m.F) < 2600; return m
def garment(B, oid, sel, ylo=-99, yhi=99, part='top'): # sel(mean y of component, faces) -> bool
    o = OUT[oid]; p = mh.Proxy(o['file']); m = B.wear(o['file'], hide=False, part=PART[part]); c = m.comps(); k = np.array([sel(m.V[np.unique(m.F[c == i])], int((c == i).sum())) for i in range(c.max() + 1)]); h = p.hide; y = B.P[h][:, 1]; B.hide[h[(y > ylo) & (y < yhi)]] = True; q = m.sub(k[c]); mt = o['material']; q.src = mt; q.nor = rdn(mt.get('normal')); return q
def shirt_tex(m, print_=None, scale=150, cols=None, decal=None, base=.5, seed=3, color=None):
    """albedo for a top. print_: pattern name (own colours) or None (neutral, dyed in game)"""
    s = S2
    if print_: a = paint.pattern(print_, s, s, scale, cols, seed); n = np.random.default_rng(2).random((s, s)).astype(np.float32); a = a * (1 + .10 * (paint.blur(n, 1.) - .5) * 4)[..., None]; m.tint = False
    else: a = paint.lin(flat(base, s)); m.tint = True
    if color: a = a / a.mean() * paint.lin(paint.hexc(color)); m.tint = False
    if decal is not None:
        img, box, side = decal; pos, mk = paint.uvmap(m.UV, m.V[m.F], s, s); N = m.normals(); nz = paint.uvmap(m.UV, N[m.F], s, s)[0][..., 2]; x0, y0, x1, y1 = box; h, w = img.shape[:2]; u = (pos[..., 0] - x0) / (x1 - x0) * side; u = u if side > 0 else u + 1; v = 1 - (pos[..., 1] - y0) / (y1 - y0); ok = mk & (u > 0) & (u < 1) & (v > 0) & (v < 1) & (nz * side > .05); q = cv2.remap(img, (u * (w - 1)).astype(np.float32), (v * (h - 1)).astype(np.float32), cv2.INTER_LINEAR); al = (q[..., 3] * ok)[..., None]; a = a * (1 - al) + paint.lin(q[..., :3]) * al * (1 if not m.tint else .5)
    m.alb = np.clip(paint.srgb(a), 0, 1).astype(np.float32); return m
def font(n, s): return ImageFont.truetype(f'/tmp/fonts/{n}.ttf', s)
def decal(kind, c1='#ffd23d', c2='#ff5a7a', c3='#17a69a', ink='#1c1430', text='LAST RESORT'): # original chest graphics
    im = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == 'sunset':
        for i in range(260): t = i / 260; a = [int(int(c1[j:j + 2], 16) * (1 - t) + int(c2[j:j + 2], 16) * t) for j in (1, 3, 5)]; y = 170 + i * 2; w = int((max(0, 260 ** 2 - (y - 430) ** 2)) ** .5); (i // 14 % 5 != 4 or i < 120) and d.rectangle([512 - w, y, 512 + w, y + 2], fill=(*a, 255))
        for sx, h in ((-150, 300), (120, 360)):
            x = 512 + sx; d.line([(x, 690), (x + 14, 690 - h)], fill=ink, width=16)
            for q in range(9): a = -2.9 + q * .33; d.polygon([(x + 14, 690 - h), (x + 14 + np.cos(a) * 80, 690 - h + np.sin(a) * 55 - 14), (x + 14 + np.cos(a) * 150, 690 - h + np.sin(a) * 60 + 40)], fill=ink)
        d.rectangle([230, 690, 794, 704], fill=c3); f = font('righteous', 118); w = d.textlength(text, font=f); d.text((512 - w / 2, 730), text, font=f, fill=ink)
    elif kind == 'word': f = font('bangers', 230); L = text.split('/'); y = 512 - len(L) * 115; [(d.text((512 - d.textlength(t, font=f) / 2, y + i * 215), t, font=f, fill=[c1, c2, c3][i % 3], stroke_width=9, stroke_fill=ink)) for i, t in enumerate(L)]
    elif kind == 'number': f = font('anton', 640); d.text((512 - d.textlength(text, font=f) / 2, 60), text, font=f, fill=c1, stroke_width=16, stroke_fill=ink)
    elif kind == 'bolt': d.ellipse([170, 170, 854, 854], fill=c2); d.polygon([(590, 210), (350, 560), (500, 560), (420, 820), (690, 450), (530, 450)], fill=c1, outline=ink, width=12)
    elif kind == 'badge': d.polygon([(512, 60), (640, 150), (820, 150), (820, 520), (512, 940), (204, 520), (204, 150), (384, 150)], fill='#e8c25a', outline='#7a5a1c', width=26); d.ellipse([372, 300, 652, 580], fill='#2b4a7c', outline='#7a5a1c', width=16); d.polygon([(512, 330), (545, 410), (630, 415), (562, 465), (588, 550), (512, 500), (436, 550), (462, 465), (394, 415), (479, 410)], fill='#f4f1ea')
    elif kind == 'wave': [d.arc([120 + i * 200, 380 + j * 90, 340 + i * 200, 560 + j * 90], 180, 360, fill=[c1, c2, c3][j % 3], width=34) for i in range(4) for j in range(3)]; f = font('righteous', 130); d.text((512 - d.textlength(text, font=f) / 2, 720), text, font=f, fill=c1)
    return np.asarray(im).astype(np.float32) / 255
def tee(B, fem=0, sleeve=.62, crop=None, loose=.0, **k):
    m = garment(B, 'female_casualsuit01' if fem else 'male_casualsuit04', lambda V, n: V[:, 1].mean() > 1.8, ylo=1.0 if fem else 1.5); 
    if sleeve is not None and sleeve < .6: t, a = arm(B, m.V); m = _keep(m, m.cut(np.where(a, sleeve - t, 1.), .12, .03)); _show_arm(B, sleeve)
    if crop is not None: m = _keep(m, m.cut(m.V[:, 1] - crop, .12, .03)); B.hide[(B.P[:, 1] < crop + .12) & (B.P[:, 1] > .5) & (np.abs(B.P[:, 0]) < 2.2)] = False
    if loose: m.push(loose * mh.sst(B.J['spine_03'][1] + 1.5, B.J['pelvis'][1], -m.V[:, 1] * 0 + m.V[:, 1] * 1.) * 0 + loose)
    return shirt_tex(m, **k)
def _keep(a, b): b.src = a.src; b.nor = a.nor; return b
def _keep2(m, v): q = m.sub(v[m.F].any(1)); q.alb, q.tint = m.alb, m.tint; return _keep(m, q)
def _show_arm(B, cut): t, a = arm(B, B.P); B.hide[a & (t > cut - .12)] = False
def shirt(B, sleeve=.80, opened=0., push=.0, **k): # button shirt worn loose; opened = gap at the chest in dm
    m = garment(B, 'male_casualsuit03', lambda V, n: V[:, 1].mean() > 1.8, ylo=1.5)
    if sleeve: t, a = arm(B, m.V); m = _keep(m, m.cut(np.where(a, sleeve - t, 1.), .16, .04)); _show_arm(B, sleeve)
    if push: m.push(push)
    if opened: top = B.J['neck_01'][1] - .15; g = opened * (.45 + .30 * np.clip(top - m.V[:, 1], 0, 6)); f = m.V[:, 2] > B.J['neck_01'][2] + .15; m = _keep(m, m.cut(np.where(f, np.abs(m.V[:, 0]) - g, 1.), .10, .05))
    return shirt_tex(m, **k)
def jeans(B, fem=0, cut=None, plain=0., part='bottom', print_=None, **k):
    m = garment(B, 'female_casualsuit01' if fem else 'male_casualsuit04', lambda V, n: V[:, 1].mean() < 0, yhi=.8 if fem else 1.85, part=part)
    if cut:
        m = _keep(m, m.cut(cut - leg(B, m.V), .16, .05)); f = leg(B, B.P); B.hide[(f > cut - .10) & (B.P[:, 1] < B.J['thigh_l'][1])] = False; m.push(.05 * mh.sst(.1, cut, leg(B, m.V)))
    if print_: return shirt_tex(m, print_, **k)
    a = rdn(m.src['diffuse']); mk = uvm(m); m.alb = neutral(a, mk, 1 - plain); m.tint = True; return m
def hotpants(B): m = garment(B, 'female_casualsuit02', lambda V, n: V[:, 1].mean() < .6 and n > 1000, ylo=-99, yhi=.8, part='bottom'); m.alb = neutral(rdn(m.src['diffuse']), uvm(m)); m.tint = True; return m
def leggings(B, stripe=1): m = garment(B, 'female_sportsuit01', lambda V, n: V[:, 1].mean() < 0, yhi=.95, part='bottom'); a = rdn(m.src['diffuse']); m.alb = a if stripe else neutral(a, uvm(m), .3); m.tint = not stripe; return m
def whole(B, oid, tint=False, part='top', split=None): # complete outfit with its own colours; split = waist height for a second part
    m = garment(B, oid, lambda V, n: True, part=part); m.alb = rdn(m.src['diffuse']) if not m.src['diffuse'].endswith('png') else paint.rd(m.src['diffuse'], S2); m.tint = tint
    if tint: m.alb = neutral(m.alb, uvm(m), .85)
    if split is not None: m.part = np.where(m.V[m.F].mean(1)[:, 1] > split, PART[part], PART['bottom'])
    return m
def recolor(m, fn): m.alb = np.clip(fn(m.alb), 0, 1).astype(np.float32); return m
def shoes(B, kind='sneaker', socks=True, scale=1.):
    if kind == 'sandal': return sandals(B)
    id = {'sneaker': 'shoes05', 'loafer': 'shoes04', 'oxford': 'shoes01', 'flat': 'shoes03', 'runner': 'shoes06', 'boot': 'shoes02'}[kind]; o = CATS['shoes'][id]; p = mh.Proxy(o['file']); m = B.wear(o['file'], 'shoes', PART['shoes'], hide=False); hid = p.hide; m.src = o['material']; m.nor = rdn(m.src.get('normal'))
    if not socks: lim = B.J['foot_l'][1] + .30; m = _keep(m, m.cut(lim - m.V[:, 1], .06, .03)); hid = hid[B.P[hid][:, 1] < lim - .08]
    B.hide[hid] = True; a = rdn(m.src['diffuse']).copy(); g = paint.gray(a); s = S2
    if kind in ('sneaker', 'runner'): # paint out every mark that belongs to someone else, then add our own panels
        y, x = np.mgrid[0:s, 0:s] / s; up = (y > .30) & (y < .96) & uvm(m); a8 = (np.clip(a, 0, 1) * 255).astype(np.uint8); cen = np.abs(x - .5)
        c = paint.lin(flat(.62, s, 5, .10))[..., 0]; sh = paint.blur(g, 46) / max(paint.blur(g, 46)[up].mean(), .01); c = c * np.clip(.62 + .38 * sh, .4, 1.25); lace = (cen < .13) & (y > .50) & (y < .76); L = np.where(lace & (np.sin(y * 210) > .1), .92, np.where(lace, .42, c)); L = np.where((y > .905) & (cen < .25), .30, L); L = np.where(np.abs(cen - .145) < .006, L * .55, L); L = np.where((np.abs(y - .80 + cen * .35) < .005) & (cen < .30), L * .6, L); heel = (y < .50) & (cen > .20) & up; L = np.where(heel, L * .72, L); a[up] = np.repeat(paint.srgb(np.clip(L, 0, 1))[..., None], 3, 2)[up]
        so = (y < .30) & uvm(m); a[so] = paint.srgb(np.clip(.60 + .10 * np.sign(np.sin(x * 160)), 0, 1))[so][:, None]; m.nor = None; m.tint = True; F = m.UV.mean(1); m.part = np.where(1 - F[:, 1] < .30, PART['sole'], PART['shoes']); sock = (F[:, 0] > .76) & (1 - F[:, 1] > .84); m.part[sock] = PART['under']; a[(x > .76) & (y > .84)] = paint.srgb(np.float32(.5)); lowy = m.V[:, 1].min(); m.part[(m.V[m.F][..., 1].max(1) < lowy + .42) & ~sock] = PART['sole']
    elif kind in ('loafer', 'flat', 'boot'): a = neutral(a, uvm(m), .7); m.tint = True
    else: m.tint = False
    m.alb = a; 
    if scale != 1:
        for sd in 'lr': j = B.J['foot_' + sd]; q = m.V[:, 0] * np.sign(j[0]) > 0; m.V[q] = j + (m.V[q] - j) * scale
    return m
def sandals(B):
    out = []; P = B.P[:13380]
    for sd in 'lr':
        j = B.J['foot_' + sd]; f = P[(np.sign(j[0]) * P[:, 0] > .1) & (P[:, 1] < j[1] - .15)]; y0 = f[:, 1].min(); low = f[f[:, 1] < y0 + .25]; hull = cv2.convexHull(low[:, [0, 2]].astype(np.float32))[:, 0]; c = hull.mean(0); th = np.linspace(0, 2 * np.pi, 33)[:-1]; ring = []
        for a in th:
            d = np.array([np.cos(a), np.sin(a)]); k = ((hull - c) @ d).max(); ring.append(c + d * (k * .97 + .05))
        ring = np.array(ring); w = np.zeros(len(BONES)); w[BI['foot_' + sd]] = .5; w[BI['ball_' + sd]] = .5
        def sw(V): t = mh.sst(j[2] + .55, j[2] + 1.0, V[:, 2]); W = np.zeros((len(V), len(BONES))); W[:, BI['foot_' + sd]] = 1 - t; W[:, BI['ball_' + sd]] = t; return W
        V = []; F = []; n = len(ring)
        for y, k in ((-.17, .96), (-.15, 1.), (-.03, 1.), (-.005, .97)): V += [[c[0] + (r[0] - c[0]) * k, y0 + y, c[1] + (r[1] - c[1]) * k] for r in ring]
        for l in range(3):
            for i in range(n): a, b = l * n + i, l * n + (i + 1) % n; F += [(a, a + n, b), (b, a + n, b + n)]
        V += [[c[0], y0 - .005, c[1]], [c[0], y0 - .17, c[1]]]; t0 = len(V) - 2
        for i in range(n): F += [(3 * n + i, t0, 3 * n + (i + 1) % n), (i, (i + 1) % n, t0 + 1)]
        V = np.array(V); F = np.array(F); U = np.stack([(V[:, 0] - V[:, 0].min()) / 1.4, (V[:, 2] - V[:, 2].min()) / 3.2], 1); m = Mesh(V, F, U[F], sw(V), None, 'shoes', PART['sole']); m.alb = flat(.5, 256); m.tint = True; m.nor = None; out.append(m)
        for z, w_ in ((j[2] + 1.35, .16), (j[2] + .55, .13)):
            nb = f[np.abs(f[:, 2] - z) < .10]
            if len(nb) < 5: continue
            xs = np.linspace(nb[:, 0].min() - .02, nb[:, 0].max() + .02, 9); path = [[xs[0], y0, z]]
            for x in xs: q = nb[np.abs(nb[:, 0] - x) < .14]; path.append([x, (q[:, 1].max() if len(q) else y0 + .2) + .025, z])
            path.append([xs[-1], y0, z]); path = np.array(path); path[1:-1, 1] = np.convolve(np.r_[path[1, 1], path[1:-1, 1], path[-2, 1]], [.25, .5, .25], 'valid'); m = hair.grid(lambda u, v: np.array([np.interp(u, np.linspace(0, 1, len(path)), path[:, k]) for k in range(3)]) + [0, .012 * np.sin(v * np.pi), (v - .5) * w_ * 2], 18, 3, PART['shoes'], 'shoes'); m.SW = sw(m.V); m.alb = flat(.5, 256); m.tint = True; m.nor = None; out.append(m)
    r = merge(out); r.alb = flat(.5, 256); r.tint = True; r.nor = None; r.kind = 'shoes'; return r
def acc(ms, alb=None, tint=True):
    for m in (ms if isinstance(ms, list) else [ms]): m.alb = alb if alb is not None else flat(.5, 128, 1, 0); m.tint = tint; m.nor = None
    return ms
def shades(B, part='glass', style=0): # sits on the bridge of the nose and the ears, both measured. 0: dark, straight top; 1: thin wire, rounder
    e = B.J['eye_l']; f = B.P[:13380]; br = f[(np.abs(f[:, 0]) < .06) & (np.abs(f[:, 1] - e[1]) < .12)][:, 2].max(); er = np.abs(f[(np.abs(f[:, 1] - e[1]) < .1) & (f[:, 2] < e[2] - .8) & (f[:, 2] > e[2] - 1.2)][:, 0]).max(); w, h, rr = (.252, .188, .017) if style == 0 else (.232, .205, .009); out = []; z0 = br + .035
    for s in (1, -1):
        cx = s * (w + .085); cy = e[1] - .035; wrap = lambda x: z0 - .10 * max(0, abs(x) - .10) ** 1.6 * 3.4
        def se(a, k): c, n = np.cos(a), np.sin(a); y = np.sign(n) * abs(n) ** (.62 if style == 0 else .85) * h; x = np.sign(c) * abs(c) ** (.70 if style == 0 else .88) * w * (1 + (.09 if style == 0 else .05) * y / h); return x * k, y * k
        def lens(u, v): x, y = se(u * 6.2832, v); X = cx + x; return [X, cy + y, wrap(X) + .012 * (1 - v * v)]
        def rim(u, v): a = v * 6.2832; x, y = se(u * 6.2832, 1); n = np.array([x / w, y / h]); n /= np.linalg.norm(n) + 1e-9; X = cx + x + n[0] * np.cos(a) * rr; return [X, cy + y + n[1] * np.cos(a) * rr * (1.5 if style == 0 and y > 0 else 1), wrap(X) + np.sin(a) * rr]
        out += [hair.grid(lens, 22, 2, PART['glass'], 'glass'), hair.grid(rim, 24, 4, PART['extra'], 'metal')]; x1 = cx + s * w * 1.05; q = np.array([[x1, cy + .09, wrap(x1)], [s * (er * .5 + abs(x1) * .5 + .02), cy + .10, e[2] - .10], [s * er * .985, cy + .10, e[2] - .45], [s * er * .985, cy + .08, e[2] - .86], [s * er * .97, cy - .10, e[2] - 1.06]]); out.append(hair.tube(q, max(rr * .8, .010), 4, hair.bone('head'))); out[-1].part[:] = PART['extra']; out[-1].kind = 'metal'
    y = cy + (.055 if style == 0 else .08); out.append(hair.tube(np.array([[-.095, y, wrap(.095)], [0, y + .022, z0 + .022], [.095, y, wrap(.095)]]), rr * .9, 5, hair.bone('head'))); out[-1].part[:] = PART['extra']; out[-1].kind = 'metal'
    for m in out: m.MD = None
    r = acc([merge([m for m in out if m.kind == 'glass']), merge([m for m in out if m.kind == 'metal'])])
    for m in r: m.keep = True
    return r
def chain(B, m_=None, drop=1.0, r=.028, links=54): # necklace lying on the chest: walk a ring around the neck, snapped outwards
    n = B.J['neck_01']; f = B.P[:13380] if m_ is None else np.vstack([B.P[:13380][~B.hide[:13380]], m_.V]); pts = []; c0 = np.array([0, n[1] + .02, n[2] + .1])
    for i in range(links):
        a = i / links * 2 * np.pi; fr = max(0, np.cos(a)); y = c0[1] + .10 - drop * fr ** 2.2; d = np.array([np.sin(a), 0, np.cos(a)]); near = f[(np.abs(f[:, 1] - y) < .22)]; q = near - [c0[0], 0, c0[2]]; al = (q[:, [0, 2]] @ d[[0, 2]]); lat = np.abs(q[:, 0] * d[2] - q[:, 2] * d[0]); al = al[lat < .16]; R = np.percentile(al, 96) if len(al) else .6; pts.append([c0[0] + d[0] * (R + .03), y, c0[2] + d[2] * (R + .03)])
    P = np.array(pts); P = (np.roll(P, 1, 0) + P * 2 + np.roll(P, -1, 0)) / 4; P = np.vstack([P, P[:1]]); q = B.P[:13380]
    def sw(v): return SWB[np.argmin(((q - v) ** 2).sum(1))]
    t = np.linspace(0, 1, links * 4 + 1); Q = np.stack([np.interp(t, np.linspace(0, 1, len(P)), P[:, k]) for k in range(3)], 1); m = hair.tube(Q, r * (1 + .42 * np.sin(t * links * 2 * np.pi)), 5, sw); m.part[:] = PART['metal']; m.kind = 'metal'; return acc(m)
def hoops(B, r=.17):
    f = B.P[:13380]; out = []
    for s in (1, -1):
        lobe = f[np.argmin(np.abs(f[:, 0] * s - .84) * 2 + np.abs(f[:, 1] - (B.J['eye_l'][1] - .55)) + np.abs(f[:, 2] - (B.J['eye_l'][2] - .85)))]; a = np.linspace(0, 2 * np.pi, 19); out.append(hair.tube(np.stack([np.full(19, lobe[0] + s * .02), lobe[1] - r + np.cos(a) * r, lobe[2] + np.sin(a) * r], 1), .02, 5, hair.bone('head'))); out[-1].part[:] = PART['metal']; out[-1].kind = 'metal'
    return acc(merge(out))
def watch(B, sd='l'):
    j = B.J['hand_' + sd]; e = B.J['lowerarm_' + sd]; ax = hair.norm(j - e); c = j - ax * .28; f = B.P[:13380]; q = f[np.linalg.norm(f - c, axis=1) < .75]; q = q[np.abs((q - c) @ ax) < .12]; a = hair.norm(np.cross(ax, [0, 1, .2])); b = np.cross(ax, a); c = q.mean(0); R = np.linalg.norm((q - c) - np.outer((q - c) @ ax, ax), axis=1); ra = np.abs((q - c) @ a).max() + .03; rb = np.abs((q - c) @ b).max() + .03; w = np.zeros(len(BONES)); w[BI['lowerarm_' + sd]] = 1
    band = hair.grid(lambda u, v: c + a * np.cos(u * 6.2832) * (ra + .02 * np.sin(v * np.pi)) + b * np.sin(u * 6.2832) * (rb + .02 * np.sin(v * np.pi)) + ax * (v - .5) * .20, 24, 3, PART['extra'], 'metal', w); up = max((a, -a, b, -b), key=lambda k: k @ np.array([0, 1, 0]) + k @ np.array([np.sign(j[0]), 0, 0]) * .8); rr = ra if abs(up @ a) > .5 else rb; o2 = np.cross(ax, up); face = hair.grid(lambda u, v: c + up * (rr + .05 * min(1, (1 - v) * 6)) + (ax * np.cos(u * 6.2832) + o2 * np.sin(u * 6.2832)) * .16 * v, 20, 6, PART['metal'], 'metal', w); return acc(merge([band, face]))
def cap(B, kind='plain', fat=0.): # fat: hair underneath. plain: six-panel cap; captain: peaked cap; visor: a peak and a band. Measured on the head, so nothing pokes through
    S = hair.Scalp(B); e = S.eye; cz = S.c[2] + .02; Y = lambda z: e + .46 + (z - (S.c[2] + .6)) * .22; C = np.array([0, Y(cz), cz]); a = np.arange(72) / 72 * 2 * np.pi; reach = lambda D: hair.cast_(B, C, D, 'scalp')[0]
    d = np.stack([np.sin(a), .22 * np.cos(a), np.cos(a)], 1); r = reach(hair.norm(d)) / np.linalg.norm(d, axis=1); f = np.fft.rfft(r); f[5:] = 0; r = np.maximum(np.fft.irfft(f, 72), r) + .035 + fat; R = lambda u: np.interp(u % 1, np.arange(73) / 72, np.append(r, r[0])); H = S.top - C[1]
    def ring(u, k=1., dr=0., h=0.): q = R(u) * k + dr; z = cz + np.cos(u * 6.28318) * q; return np.array([np.sin(u * 6.28318) * q, Y(z) + h, z])
    out = []; uni = kind == 'captain'; ink = lambda m, al, no=None, tint=True: (setattr(m, 'alb', al), setattr(m, 'nor', no), setattr(m, 'tint', tint), out.append(m))
    if kind != 'visor':
        if uni:
            P = [(1, .040, .20), (1, .050, .30), (1, .125, .47), (1, .225, .63), (1, .255, .70), (1, .235, .745), (.93, .10, .785), (.62, 0, H + .04), (.30, 0, H + .07), (.0, 0, H + .08)]; T = np.linspace(0, 1, len(P)); at = lambda v: [np.interp(v, T, [p[k] for p in P]) for k in range(3)]
            def crown(u, v): k, dr, h = at(v); p = ring(u, k, dr, 0); t = (p[2] - cz) / 1.1 * .5 + .5; return p + [0, h * (.90 + .26 * t) - (Y(p[2]) - C[1]) * mh.sst(.3, .8, h), 0]
            m = hair.grid(crown, 40, 9, PART['hat'], 'hat')
        else:
            def crown(u, v): t = v * np.pi / 2; fr = .5 + .5 * np.cos(u * 6.28318); return ring(u, max(0, np.cos(t)) ** (.74 - .26 * fr ** 2), .0, 0) * [1, 0, 1] + [0, Y(ring(u)[2]) * np.cos(t) + C[1] * (1 - np.cos(t)) + (H + .10) * np.sin(t) ** .92, 0]
            m = hair.grid(crown, 42, 9, PART['hat'], 'hat')
        q = m.V - C; l = np.linalg.norm(q, axis=1); need = reach(q / np.maximum(l, 1e-6)[:, None]) + .055; m.V = C + q * np.maximum(1, need / np.maximum(l, 1e-6))[:, None]; h = np.full((256, 512), .5, np.float32); h += (paint.blur(np.random.default_rng(2).random((256, 512)).astype(np.float32), .8) - .5) * .25
        if uni: cv2.line(h, (0, 112), (511, 112), 1.15, 7); cv2.line(h, (0, 122), (511, 122), .15, 3)
        else:
            for k in range(6):
                x = int((k + 0) / 6 * 512) % 512
                for xx in (x, x + 512): cv2.line(h, (xx, 0), (xx, 255), .05, 2); [cv2.line(h, (xx + s_, 0), (xx + s_, 255), .75, 1) for s_ in (-6, 6)]
                c = (int((k + .5) / 6 * 512), 150 - 40); cv2.circle(h, c, 5, .8, -1); cv2.circle(h, c, 2, 0., -1)
        h = h[::-1].copy(); al = np.clip(.735 + (paint.blur(h, 1) - .5) * .28, 0, 1); ink(m, np.repeat(al[..., None], 3, 2).astype(np.float32), paint.height_normal(paint.blur(h, .8), 3.)); hd = np.arange(len(B.P)) < 13380; B.hide[hd & (B.P[:, 1] > Y(B.P[:, 2]) + .20) & (B.P[:, 1] > e)] = True
        if not uni: t = C + [0, H + .10, 0]; ink(hair.grid(lambda u, v: t + [np.sin(u * 6.28318) * .055 * np.sin(v * 1.5708), .03 * np.cos(v * 1.5708), np.cos(u * 6.28318) * .055 * np.sin(v * 1.5708)], 8, 2, PART['hat'], 'hat'), flat(.5, 64, 1, 0))
    ink(hair.grid((lambda u, v: ring(u, 1, .052 + .012 * np.sin(v * np.pi), -.06 + v * .30)) if uni else (lambda u, v: ring(u, 1, .012 + .010 * np.sin(v * np.pi), -.07 + v * (.34 if kind == 'visor' else .13))), 40, 2, PART['accent' if uni else 'hat'], 'hat'), flat(.5, 128, 1, .02)); L = {'plain': .66, 'visor': .76}.get(kind, .44)
    def vis(u, v): t = (u - .5) * (2.15 if not uni else 2.3); p = ring(t / 6.28318, 1, .012 if not uni else .03, -.045); w = np.cos(t / (1.10 if not uni else 1.18) * 1.5708) ** (.50 if not uni else .60); k = np.array([np.sin(t) * .30, (-.20 if not uni else -.48) - .30 * np.sin(t) ** 2, np.cos(t)]); return p + k * L * v * w - [0, .10 * v * v * w * np.sin(t) ** 2 * (not uni), 0]
    ink(hair.grid(vis, 20, 5, PART['extra' if uni else 'hat'], 'hat'), flat(.5, 128, 1, 0)); ink(hair.grid(lambda u, v: vis(u, v) - [0, .022, 0], 20, 3, PART['extra' if uni else 'hat'], 'hat'), flat(.36, 64, 1, 0))
    if uni: # star badge and braid
        p0 = ring(0, 1, .14, .37); n = hair.norm(np.array([0, -.30, 1.])); up = hair.norm(np.array([0, 1., .30])); ink(hair.grid(lambda u, v: p0 + (np.array([1., 0, 0]) * np.sin(u * 6.28318) + up * np.cos(u * 6.28318)) * .155 * v * (1 if round(u * 16) % 2 == 0 or v < .6 else .74) + n * .045 * (1 - v * v), 16, 3, PART['metal'], 'hat'), flat(.5, 64, 1, 0))
        for h in (-.040, .0): t = hair.tube(np.array([ring(u, 1, .075, h) for u in np.linspace(-.19, .19, 15)]), .016, 5, hair.bone('head')); t.part[:] = PART['metal']; ink(t, flat(.5, 64, 1, 0))
    for m in out: W = np.zeros((len(m.V), len(BONES))); W[:, BI['head']] = 1; m.SW = W; m.MD = None; m.keep = True
    return out
def under_hat(B, m, brim=False): e = hair.Scalp(B); q = m.cut(e.eye + (.40 if brim else .52 + (m.V[:, 2] - (e.c[2] + .6)) * .22) - m.V[:, 1]); q.alb, q.nor, q.tint = m.alb, m.nor, m.tint; q.round, q.centre = m.round, m.centre; return q
def library_hair(B, id): o = CATS['hair'][id]; m = B.wear(o['file'], 'hair', PART['hair'], hide=False); im = paint.rd(o['material']['diffuse']); dy = o['material'].get('dye'); d = cv2.resize(paint.rd(dy)[..., :3], im.shape[1::-1]) if dy else im; a = im[..., 3:] if im.shape[2] == 4 else np.ones(im.shape[:2] + (1,), np.float32); mk = a[..., 0] > .5; g = neutral(d[..., :3], mk if mk.any() else None, .9); g = paint.grow(g, mk, 24) if mk.any() and not mk.all() else g; m.alb = np.dstack([g, a]).astype(np.float32); m.tint = True; n = o['material'].get('normal'); m.nor = cv2.resize(rdn(n), m.alb.shape[1::-1]) if n else None; m.round = .35; m.centre = hair.Scalp(B).c; return m
def face_bits(B, brow='eyebrow004', lash='eyelashes01', teeth=1):
    out = []
    for cat, id, k in (('eyebrows', brow, 'brow'), ('eyelashes', lash, 'lash')):
        if id: o = CATS[cat][id]; m = B.wear(o['file'], k, PART['brow'], hide=False); im = paint.rd(o['material']['diffuse']); m.alb = np.dstack([np.full(im.shape[:2] + (3,), .73, np.float32), im[..., 3]]); m.tint = True; m.nor = None; out.append(m)
    if teeth:
        dn = np.array([0, -.034, 0]); o = CATS['teeth']['teeth_base']; m = B.wear(o['file'], 'mouth', PART['mouth'], hide=False); m.V = m.V + dn; m.tag = 'teeth'; m.alb = np.clip(paint.rd(o['material']['diffuse'])[..., :3] * [1.12, 1.06, .95], 0, .93).astype(np.float32); m.tint = False; m.nor = None; out.append(m)
        o = mh.CAT['tongue']; m = B.wear(o['file'], 'mouth', PART['mouth'], hide=False); c = m.V.mean(0); m.V = (m.V - c) * [.90, .62, .92] + c + dn + [0, -.052, -.075]; m.tag = 'tongue'; m.alb = (paint.rd(o['material']['diffuse'])[..., :3] * [.72, .54, .54]).astype(np.float32); m.tint = False; m.nor = None; out.append(m)
    return out
def eyes(B, col='#7a4a22'):
    m = B.wear('proxies/eyes_low-poly.pack', 'eye', PART['eye'], hide=False); m.MD = None; m.SW = np.zeros((len(m.V), len(BONES))); L = m.V[:, 0] > 0; m.SW[L, BI['eye_l']] = 1; m.SW[~L, BI['eye_r']] = 1; UV = m.UV.reshape(-1, 2).copy(); f = m.F.reshape(-1); V = m.V[f]; j = np.where(V[:, :1] > 0, B.J['eye_l'], B.J['eye_r']); d = V - j; R = np.linalg.norm(d, axis=1).max(); front = d[:, 2] / R; r = np.hypot(d[:, 0], d[:, 1]) / R; r = np.where(front > 0, r, 1.); a = np.arctan2(d[:, 1], d[:, 0]); k = r * .86; m.UV = (np.stack([.5 + np.cos(a) * k * .5, .5 + np.sin(a) * k * .5], 1)).reshape(-1, 3, 2); m.alb = paint.eye(col); m.tint = False; m.nor = None; return m
