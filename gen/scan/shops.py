"""Renders what is behind shop windows: 16 real little sets, lit and photographed from the pavement. usage: python3 shops.py <index ...>, then "depth" and "shell" (the room without its loose furniture, and how far away that is) with the same numbers
The front of each set fills the picture exactly; the back wall (5.2 m in) takes the middle half. The game undoes that perspective, so the picture has depth."""
import sys, time, random; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import paths
from common import *; from PIL import Image, ImageDraw, ImageFont, ImageFilter; import glob, bmesh
M = 'polyhaven-models-'; W, H, DP, CD = 5.0, 3.5, 5.2, 5.2; OUT = paths.OUT + 'shop/'; os.makedirs(OUT, exist_ok=True)
FONT = [f for f in glob.glob('/usr/share/fonts/**/*.ttf', recursive=True) if 'Bold' in f and 'Italic' not in f]; FD = {}
for rep in sorted(glob.glob(Z + M + '*')):
    for d in glob.glob(rep + '/*/1k'): FD[d.split('/')[-2]] = glob.glob(d + '/*.gltf')[0]
cache = {}
def tex(repo, n, m):
    p = f'{Z}{repo}/{n}/1K-JPG/{n}_1K-JPG_{m}.jpg'
    if not os.path.exists(p): os.system(f'git -C {Z}{repo} checkout -q HEAD -- {n}/1K-JPG/{n}_1K-JPG_{m}.jpg 2>/dev/null')
    return p if os.path.exists(p) else None
def pbr(repo, n, size=1.6, tint=None, rough=1):
    k = (n, size, tint)
    if k in cache: return cache[k]
    m = bpy.data.materials.new(n); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; tc = N.nodes.new('ShaderNodeTexCoord'); mp = N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; N.links.new(tc.outputs['Object'], mp.inputs[0])
    for ch, inp in (('Color', 'Base Color'), ('Roughness', 'Roughness')):
        p = tex(repo, n, ch)
        if not p: continue
        t = N.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=True); t.projection = 'BOX'; t.projection_blend = .1; t.image.colorspace_settings.name = 'sRGB' if ch == 'Color' else 'Non-Color'; N.links.new(mp.outputs[0], t.inputs[0]); o = t.outputs[0]
        if ch == 'Color' and tint: x = N.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; N.links.new(o, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); o = x.outputs[2]
        N.links.new(o, b.inputs[inp])
    cache[k] = m; return m
def flat(c, rough=.5, metal=0, emit=0, trans=0):
    k = ('f', c, rough, metal, emit, trans)
    if k in cache: return cache[k]
    m = bpy.data.materials.new('f'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; col = tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)); b.inputs['Base Color'].default_value = (*[float(lin(np.float64(v))) for v in col], 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value; b.inputs['Emission Strength'].default_value = emit
    if trans: b.inputs['Transmission Weight'].default_value = trans
    cache[k] = m; return m
def pic(img, rough=.5, emit=0):
    p = f'{paths.TMP}lbl{len(cache)}_{os.getpid()}.png'; img.save(p); m = bpy.data.materials.new('p'); m.use_nodes = True; N = m.node_tree; b = N.nodes['Principled BSDF']; t = N.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); N.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if emit: N.links.new(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    cache[('p', len(cache))] = m; return m
def mesh(n, v, f, mats, mi=None, uv=None):
    me = bpy.data.meshes.new(n); me.from_pydata(v, [], f); [me.materials.append(m) for m in (mats if isinstance(mats, list) else [mats])]
    if mi: me.polygons.foreach_set('material_index', mi)
    if uv: L = me.uv_layers.new(name='UVMap'); L.uv.foreach_set('vector', [c for q in uv for p in q for c in p])
    o = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(o); return o
def box(x, y, z, w, d, h, mat, bev=.008):
    a, b, c = w / 2, d / 2, h; o = mesh('b', [(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (-a, -b, c), (a, -b, c), (a, b, c), (-a, b, c)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat); o.location = (x, y, z)
    if bev: m = o.modifiers.new('b', 'BEVEL'); m.width = min(bev, min(w, d, h) * .3); m.segments = 2
    return o
def quad(x, y, z, w, h, mat, ang=0): # upright panel facing the street
    o = mesh('q', [(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)], [(0, 1, 2, 3)], mat, uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]]); o.location = (x, y, z); o.rotation_euler[2] = ang; return o
lib = {}
def put(n, x, y, z=0, a=0, s=1, only=None, on=True):
    if n not in FD: print('missing', n); return None
    if n not in lib:
        L = [o for o in load(FD[n]) if o.type == 'MESH']; c = bpy.data.collections.new(n)
        for o in L:
            [q.objects.unlink(o) for q in list(o.users_collection)]; M4 = o.matrix_world.copy(); o.parent = None; o.matrix_world = M4; c.objects.link(o)
        bpy.context.view_layer.update(); P = np.concatenate([np.array([(o.matrix_world @ mathutils.Vector(q))[:] for q in o.bound_box]) for o in L]); lib[n] = (c, P.min(0), P.max(0))
    c, lo, hi = lib[n]; e = bpy.data.objects.new(n, None); e.instance_type = 'COLLECTION'; e.instance_collection = c; bpy.context.scene.collection.objects.link(e); e.rotation_euler[2] = a; e.scale = (s,) * 3; k = mathutils.Matrix.Rotation(a, 3, 'Z') @ mathutils.Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])) * s; e.location = (x - k[0], y - k[1], z - k[2]) if on else (x, y, z); return e
size = lambda n: (put(n, 0, -99), lib[n][2] - lib[n][1])[1]
def area(x, y, z, w, d, e, col=(1, .93, .82), rot=(0, 0, 0)):
    l = bpy.data.lights.new('a', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = w, d; l.energy = e; l.color = col; o = bpy.data.objects.new('a', l); o.location = (x, y, z); o.rotation_euler = rot; bpy.context.scene.collection.objects.link(o); return o
def bulb(x, y, z, e, col=(1, .78, .5), r=.05): l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new('p', l); o.location = (x, y, z); bpy.context.scene.collection.objects.link(o)
def text(t, w, h, fg, bg, fs=None, sub=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); fs = fs or int(h * .5); f = ImageFont.truetype(FONT[0], fs)
    while d.textlength(t, font=f) > w * .9: fs -= 2; f = ImageFont.truetype(FONT[0], fs)
    d.text((w / 2, h * (.42 if sub else .5)), t, fill=fg, font=f, anchor='mm')
    if sub: d.text((w / 2, h * .8), sub, fill=fg, font=ImageFont.truetype(FONT[0], max(8, int(h * .14))), anchor='mm')
    return im
WORDS = 'SOLAR CRISP|MANGO POP|TIDEWATER|BIG GULL|PALMETTO|NITE OWL|CORAL BAY|SUNDAZE|KEY LIME|ROCKET|GOLD COAST|FIZZBERG|DOLCE|LAGOON|PEPE|HARVEST|MARISOL|ZEST|BAYOU|STARLINE|DRIFT|HALO|NIMBUS|TROPIC'.split('|')
def labels(seed, cols): # a sheet of 8 x 8 made-up packages
    r = random.Random(seed); S = Image.new('RGB', (1024, 1024))
    for j in range(8):
        for i in range(8):
            a, b = r.choice(cols), r.choice(cols); im = Image.new('RGB', (128, 128), a); d = ImageDraw.Draw(im); k = r.random()
            if k < .35: d.rectangle((0, 70, 128, 128), fill=b)
            elif k < .6: d.ellipse((14, 44, 114, 144), fill=b)
            elif k < .8: d.polygon([(0, 128), (128, 60), (128, 128)], fill=b)
            t = r.choice(WORDS); fs = 26; f = ImageFont.truetype(FONT[0], fs)
            while d.textlength(t, font=f) > 116: fs -= 1; f = ImageFont.truetype(FONT[0], fs)
            d.text((64, 34), t, fill='#fff' if sum(im.getpixel((64, 10))) < 420 else '#222', font=f, anchor='mm'); d.rectangle((8, 112, 60, 118), fill='#fff'); d.ellipse((44, 70, 84, 104), fill=r.choice(cols)); S.paste(im, (i * 128, j * 128))
    return pic(S.filter(ImageFilter.GaussianBlur(.6)), .45)
def packs(x0, x1, y, z, hr, dp, mat, seed, wr=(.10, .20), gap=.012):
    r = random.Random(seed); V, F, U, x = [], [], [], x0
    while x < x1:
        w, h = r.uniform(*wr), r.uniform(*hr); n = r.choice([1, 2, 2, 3]); c = r.randrange(64); u, v = (c % 8) / 8, 1 - (c // 8 + 1) / 8
        for q in range(n):
            if x + w > x1: x = x1; break
            b = len(V); yy = y + r.uniform(0, .02); V += [(x, yy, z), (x + w, yy, z), (x + w, yy + dp, z), (x, yy + dp, z), (x, yy, z + h), (x + w, yy, z + h), (x + w, yy + dp, z + h), (x, yy + dp, z + h)]; F += [(b, b + 1, b + 5, b + 4), (b + 1, b + 2, b + 6, b + 5), (b + 3, b, b + 4, b + 7), (b + 4, b + 5, b + 6, b + 7)]; q_ = lambda a, b_, c_, d: [(u + a / 8, v + b_ / 8), (u + c_ / 8, v + b_ / 8), (u + c_ / 8, v + d / 8), (u + a / 8, v + d / 8)]; U += [q_(0, 0, 1, 1), q_(.02, .55, .1, .95), q_(.02, .55, .1, .95), q_(.02, .9, .1, .98)]; x += w + gap * r.random()
        x += gap
    if V: mesh('packs', V, F, mat, uv=U)
BOT = {'wine': [(.0, .038), (.19, .038), (.215, .030), (.235, .014), (.30, .013), (.302, .016), (.315, .016)], 'liq': [(0, .045), (.17, .045), (.19, .035), (.205, .016), (.245, .015), (.247, .021), (.275, .021)], 'beer': [(0, .030), (.13, .030), (.165, .014), (.215, .012), (.225, .014)], 'jar': [(0, .045), (.11, .045), (.12, .040), (.122, .046), (.145, .046)]}
def bottles(x0, x1, y, z, seed, kinds=('wine', 'liq'), cols=('#1d3a22', '#4a2a14', '#d9c9a0', '#8fb7b5', '#7a1f1a', '#c98a2e'), gap=.035, lab=None):
    r = random.Random(seed); x = x0
    while x < x1:
        k = r.choice(kinds); P = BOT[k]; c = r.choice(cols); n = r.choice([1, 2, 3]); s = r.uniform(.92, 1.1); R = max(p[1] for p in P); lc = r.choice(['#efe6d0', '#1b1b1f', '#8a1f22', '#e9d9a8', '#23436b'])
        for q in range(n):
            if x + 2 * R > x1: x = x1 + 1; break
            V, F, mi, m = [], [], [], 10
            for h, rr in P: V += [(math.cos(a * 2 * math.pi / m) * rr, math.sin(a * 2 * math.pi / m) * rr, h * s) for a in range(m)]
            for i in range(len(P) - 1):
                for a in range(m): F.append((i * m + a, i * m + (a + 1) % m, (i + 1) * m + (a + 1) % m, (i + 1) * m + a)); mi.append(2 if i >= len(P) - 2 else 0)
            b = len(V); h0, h1 = P[0][0] + .04, P[1][0] * .82
            for h in (h0, h1): V += [(math.cos(a * 2 * math.pi / m) * (R + .001), math.sin(a * 2 * math.pi / m) * (R + .001), h * s) for a in range(m)]
            for a in range(m): F.append((b + a, b + (a + 1) % m, b + m + (a + 1) % m, b + m + a)); mi.append(1)
            o = mesh('bt', V, F, [flat(c, .08), flat(lc, .6), flat(r.choice(['#b8912f', '#151515', '#8a1f22']), .4)], mi); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.location = (x + R, y + r.uniform(-.01, .02), z); o.rotation_euler[2] = r.uniform(0, 6); x += 2 * R + .006
        x += gap * r.random()
def side(s, y0, y1, h, n, dp, mat, fill, back=None): # shelves along the left (-1) or right (1) wall; fill(length, height, i) puts goods facing the street, then turned
    L = y1 - y0; Zs = [.10 + (h - .16) * i / n for i in range(n)]
    for zz in Zs + [h - .03]: box(s * (W / 2 - dp / 2), (y0 + y1) / 2, zz - .025, dp, L, .025, mat, .003)
    for k in range(int(L / 1.1) + 2): y = min(y1, y0 + k * 1.1); box(s * (W / 2 - dp / 2), y, 0, dp, .03, h, mat, .003)
    if back: box(s * (W / 2 - .01), (y0 + y1) / 2, 0, .012, L, h, back, 0)
    for i, zz in enumerate(Zs):
        a = set(bpy.data.objects); fill(L, zz, i)
        for o in set(bpy.data.objects) - a: p = o.location.copy(); r = s * -math.pi / 2; c, q = math.cos(r), math.sin(r); o.location = (s * (W / 2 - dp) + p.x * c - p.y * q, (y0 + y1) / 2 + p.x * q + p.y * c, p.z); o.rotation_euler[2] += r
def shelfunit(x, y, w, h, n, dp, mat, back=None, z0=.12): # returns shelf heights
    for s in (-1, 1): box(x + s * (w / 2 - .015), y, 0, .03, dp, h, mat, .003)
    Zs = [z0 + (h - z0 - .05) * i / n for i in range(n)]
    for zz in Zs + [h - .03]: box(x, y, zz - .025, w - .03, dp, .025, mat, .003)
    if back: box(x, y + dp / 2 - .008, 0, w, .012, h, back, 0)
    return Zs
def shirt(x, y, z, c, a=0, s=1, seed=0): # hanging, seen from the front
    r = random.Random(seed); P = [(-.17, .0), (-.40, -.16), (-.33, -.30), (-.22, -.22), (-.23, -.70), (.23, -.70), (.22, -.22), (.33, -.30), (.40, -.16), (.17, .0), (.07, -.05), (-.07, -.05)]; bm = bmesh.new(); vs = [bm.verts.new((p[0] * s, 0, p[1] * s)) for p in P]; bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=5, use_grid_fill=True)
    for v in bm.verts: v.co.y = .035 * math.sin(v.co.x * 24 + r.random() * .2 + seed) * min(1, max(0, -v.co.z * 2.2)) - .05 * (1 - (v.co.x / .42) ** 2)
    me = bpy.data.meshes.new('s'); bm.to_mesh(me); bm.free(); me.materials.append(flat(c, .9)); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('s', me); o.location = (x, y, z); o.rotation_euler[2] = a; md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = .012; bpy.context.scene.collection.objects.link(o)
def rail(x, y, L, z, seed, pal, a=0): # a clothes rail, garments edge on
    r = random.Random(seed); ca, sa = math.cos(a), math.sin(a); st = flat('#2a2b2d', .35, .8)
    for s in (-1, 1): o = box(x + s * L / 2 * ca, y + s * L / 2 * sa, 0, .025, .025, z, st, .003); box(x + s * L / 2 * ca, y + s * L / 2 * sa, 0, .05 if sa else .05, .5, .025, st, .003)
    o = box(x, y, z - .02, L, .025, .025, st, .003); o.rotation_euler[2] = a; u = -L / 2 + .06
    while u < L / 2 - .05:
        c = r.choice(pal)
        for q in range(r.choice([2, 3, 4])):
            h = r.uniform(.72, .82) if z < 1.5 else r.uniform(.8, 1.05); w = .42; n = 6; V, F = [], []
            for i in range(n + 1):
                t = i / n; ww = w * (.55 + .45 * min(1, t * 3)); V += [(-.010 - .012 * math.sin(t * 5 + q), -ww / 2, -t * h), (.010 + .014 * math.sin(t * 4 + q), -ww / 2, -t * h), (.012, ww / 2, -t * h), (-.012, ww / 2, -t * h)]
            for i in range(n): b = i * 4; F += [(b + k, b + (k + 1) % 4, b + 4 + (k + 1) % 4, b + 4 + k) for k in range(4)]
            F += [(0, 1, 2, 3)]; o = mesh('g', V, F, flat(c, .92)); o.location = (x + u * ca, y + u * sa, z - .10); o.rotation_euler[2] = a + r.uniform(-.12, .12); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; u += r.uniform(.035, .055)
            if u > L / 2 - .05: break
        u += .02
def folded(x, y, z, seed, pal, n=5, w=.26):
    r = random.Random(seed)
    for i in range(n): o = box(x + r.uniform(-.008, .008), y + r.uniform(-.008, .008), z + i * .034, w, .30, .032, flat(r.choice(pal), .95), .012)
def books(x0, x1, y, z, seed, dp=.18, hr=(.18, .27)):
    r = random.Random(seed); x = x0; C = ['#6d1f22', '#1f3b4d', '#c9b083', '#2d4a34', '#a85a2a', '#e6dcc4', '#3a2b45', '#17191d', '#7a8a8f', '#b8862f']
    while x < x1 - .02: w = r.uniform(.018, .05); h = r.uniform(*hr); o = box(x + w / 2, y + dp / 2, z, w * .94, dp, h, flat(r.choice(C), .7), .002); o.rotation_euler[1] = r.uniform(-.02, .02) if r.random() < .9 else .22; x += w
def room(*a, **k):
    b = set(bpy.data.objects); room_(*a, **k)
    for o in set(bpy.data.objects) - b: o['room'] = 1
def room_(wall, floor, ceil='#e8e4dc', trim=None, backwall=None):
    w = wall if not isinstance(wall, str) else flat(wall, .85); bw = backwall or w; e = .02
    mesh('floor', [(-W / 2, 0, 0), (W / 2, 0, 0), (W / 2, DP, 0), (-W / 2, DP, 0)], [(0, 1, 2, 3)], floor); mesh('ceil', [(-W / 2, 0, H), (-W / 2, DP, H), (W / 2, DP, H), (W / 2, 0, H)], [(0, 1, 2, 3)], flat(ceil, .9) if isinstance(ceil, str) else ceil)
    mesh('l', [(-W / 2, 0, 0), (-W / 2, DP, 0), (-W / 2, DP, H), (-W / 2, 0, H)], [(0, 1, 2, 3)], w); mesh('r', [(W / 2, DP, 0), (W / 2, 0, 0), (W / 2, 0, H), (W / 2, DP, H)], [(0, 1, 2, 3)], w); mesh('bk', [(-W / 2, DP, 0), (W / 2, DP, 0), (W / 2, DP, H), (-W / 2, DP, H)], [(0, 1, 2, 3)], bw)
    if trim: box(0, DP - .015, 0, W, .03, .12, flat(trim, .5), .004); [box(s * (W / 2 - .015), DP / 2, 0, .03, DP, .12, flat(trim, .5), .004) for s in (-1, 1)]
def sun(k=1): area(0, -.25, H * .55, W, H, 95 * k, (.86, .93, 1.), (math.pi / 2, 0, 0)) # daylight from the street
def tracks(n=4, e=26, col=(1, .90, .75)):
    for i in range(n):
        for yy in (1.4, 3.6): x = -W / 2 + (i + .5) * W / n; box(x, yy, H - .22, .07, .07, .16, flat('#1b1c1e', .4), .01); area(x, yy, H - .24, .10, .10, e, col)
WF, TL, TZ, PP, BR, PL, CO, MB, CP = ['ambientcg-materials-' + q for q in ('wood-floor', 'tiles', 'terrazzo', 'painted-plaster', 'bricks', 'planks', 'concrete', 'marble', 'carpet')]
def s0(): # clothes
    room('#d9d2c6', pbr(WF, 'WoodFloor007', 2.2), trim='#f0ece4', backwall=pbr(BR, 'Bricks025', 1.8, (.95, .93, .9))); sun(.8); tracks(4, 34); pal = ['#e9e4d8', '#2b3442', '#8a8f86', '#b9603e', '#1d1e22', '#c9b28c', '#5c6b52', '#7d8fa3']; rail(-1.55, 3.2, 1.5, 1.45, 1, pal); rail(1.45, 3.4, 1.7, 1.45, 2, pal); rail(-2.1, 1.6, 1.6, 1.45, 3, pal, math.pi / 2)
    for i, c in enumerate(['#e9e4d8', '#2b3442', '#b9603e', '#5c6b52', '#1d1e22']): shirt(-1.7 + i * .85, DP - .08, 2.75, c, seed=i)
    box(.5, 1.5, .72, 1.5, .8, .05, pbr(PL, 'Planks020', 1.2)); [box(.5 + a * .65, 1.5 + b * .3, 0, .06, .06, .72, flat('#2a2b2d', .4, .7)) for a in (-1, 1) for b in (-1, 1)]; [folded(-.05 + i * .36, 1.5, .77, i, pal, 4 + i % 3) for i in range(4)]; put('ornate_mirror_01', 2.3, 2.3, .2, -math.pi / 2, 1.5); put('vintage_suitcase', 1.7, 1.2, 0, .5)
def s1(): # bar
    room(pbr(PL, 'Planks008', 1.5, (.55, .5, .45)), pbr(WF, 'WoodFloor005', 2), ceil='#2a2522', backwall=pbr(BR, 'Bricks025', 1.7, (.62, .52, .48))); sun(.45); wd = pbr(PL, 'Planks020', 1.4, (.55, .42, .34))
    for q, x in enumerate((-1.55, 0, 1.55)):
        zs = shelfunit(x, 4.85, 1.5, 2.7, 3, .32, wd, None, 1.05); [bottles(x - .70, x + .70, 4.80, zz, q * 7 + i) for i, zz in enumerate(zs)]; area(x, 4.62, 2.72, 1.3, .06, 14, (1, .72, .4))
    box(0, 4.75, 0, 4.7, .5, .98, wd); box(0, 3.35, 0, 4.5, .55, 1.02, wd); box(0, 3.3, 1.02, 4.7, .75, .055, pbr(MB, 'Marble006', 1.5)); [put('bar_chair_round_01', -1.75 + i * .88, 2.62, 0, i) for i in range(5)]
    for i in range(4): put('hanging_industrial_lamp', -1.7 + i * 1.13, 3.3, 2.15, 0, 1); bulb(-1.7 + i * 1.13, 3.3, 2.12, 16, (1, .66, .34))
    put('CashRegister_01', 1.75, 3.35, 1.075, math.pi + .3, .8); bottles(-1.9, -1.2, 3.45, 1.075, 90, ('beer',)); put('round_wooden_table_02', -1.6, 1.1, 0); put('dining_chair_02', -2.05, .8, 0, 1.2); put('dining_chair_02', -1.1, 1.5, 0, -2.2); put('round_wooden_table_02', 1.5, 1.2, 0); put('dining_chair_02', 1.95, .9, 0, -1)
def s2(): # sneakers and streetwear
    room('#e4e2de', pbr(CO, 'Concrete023', 2.2), trim='#222222'); sun(.9); tracks(5, 30, (1, .96, .9)); w = pbr(PL, 'Planks020', 1.2, (1.05, 1, .92)); r = random.Random(4); C = ['#e9e7e2', '#1a1b1e', '#9b2d25', '#27496d', '#c8a24a', '#6f7a72', '#d7a9a0']
    def shoe(x, y, z, a, c, s=1):
        P = [(-.14, .0, .05), (-.13, .0, .10), (-.05, 0, .105), (.02, 0, .075), (.09, 0, .055), (.14, 0, .035)]; V, F = [], []
        for q, _, h in P: ww = .036 + .010 * math.sin((q + .14) * 11); V += [(q, -ww, .022), (q, ww, .022), (q, ww * .62, h), (q, -ww * .62, h)]
        for i in range(5): b = i * 4; F += [(b + k, b + 4 + k, b + 4 + (k + 1) % 4, b + (k + 1) % 4) for k in range(4)]
        F += [(3, 2, 1, 0), (20, 21, 22, 23)]; o = mesh('sh', V, F, flat(c, .6)); md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = 2; o.location = (x, y, z); o.rotation_euler[2] = a; o.scale = (s,) * 3; so = box(0, 0, 0, .29, .088, .026, flat('#efece4', .6), .012); so.location = (x, y, z); so.rotation_euler[2] = a; so.scale = (s,) * 3
    for row in range(5):
        zz = .55 + row * .48; box(0, 5.02, zz - .03, 4.4, .30, .025, w, .003); [shoe(-2.0 + i * .40 + r.uniform(-.02, .02), 4.98, zz, .35 + r.uniform(-.1, .1), r.choice(C), 1.12) for i in range(11)]
        for sx in (-1, 1):
            box(sx * 2.36, 3.0, zz - .03, .28, 3.2, .025, w, .003); [shoe(sx * 2.32, 1.6 + i * .42, zz, math.pi / 2 + .3 * sx, r.choice(C), 1.12) for i in range(8)]
    box(0, 2.1, 0, 1.6, .5, .45, flat('#c9b89a', .85), .05); box(.9, 3.4, 0, .55, .55, .9, w, .01); shoe(.9, 3.4, .9, .6, '#9b2d25', 1.3); box(-.9, 3.4, 0, .55, .55, .7, w, .01); shoe(-.9, 3.4, .7, 2.4, '#e9e7e2', 1.3)
def s3(): # pawn shop
    room(pbr(PP, 'PaintedPlaster012', 2, (.9, .88, .8)), pbr(CP, 'Carpet012', 1.2, (.6, .6, .7)), trim='#3a2f28'); sun(.7); tracks(3, 30); st = flat('#8d9094', .4, .6)
    for q, x in enumerate((-1.6, 0, 1.6)):
        zs = shelfunit(x, 4.9, 1.5, 2.5, 4, .42, pbr(PL, 'Planks008', 1.2, (.8, .7, .6))); T = [['Television_01', 'boombox'], ['Camera_01', 'cassette_player', 'vintage_video_camera'], ['alarm_clock_01', 'mantel_clock_01', 'portable_cassette_player', 'gaming_console'], ['vintage_radio_transceiver', 'classic_laptop']]
        for i, zz in enumerate(zs):
            xx = x - .62
            for n in T[(i + q) % 4] * 2:
                sw = size(n)[0]; sc = 1.0
                if xx + sw > x + .7: break
                put(n, xx + sw / 2, 4.86, zz, random.Random(q * 9 + i).uniform(-.2, .2)); xx += sw + .06
    box(0, 2.9, 0, 4.2, .55, .85, flat('#3c2d22', .5)); box(0, 2.9, .85, 4.2, .55, .28, flat('#cfe0e2', .05, trans=.9), 0); [put(n, -1.8 + i * .42, 2.9, .88, i) for i, n in enumerate(['pocket_watch', 'Camera_01', 'vintage_lighter', 'alarm_clock_01', 'Camera_01', 'portable_cassette_player', 'mantel_clock_01', 'Camera_01', 'cassette_player']) if n in FD]
    for i in range(4): put('Ukulele_01', -1.9 + i * .5, 5.1, 2.65, 0, 1.25)
    put('vintage_grandfather_clock_01', 2.15, 3.9, 0, -math.pi / 2); put('television_02', -2.0, 1.5, 0, .6); put('vintage_suitcase', 1.9, 1.3, 0, -.6); put('baseball_bat', 2.3, 1.7, 0, .3)
def s4(): # bakery
    room(pbr(TL, 'Tiles010', 1.3), pbr(TL, 'Tiles014', 1.6), trim=None); sun(.9); wd = pbr(PL, 'Planks020', 1.3, (1, .9, .8)); [put('hanging_industrial_lamp', x, 3.0, 2.3) for x in (-1.35, 1.35)]; [bulb(x, 3.0, 2.26, 26, (1, .75, .46)) for x in (-1.35, 1.35)]; area(0, 2.6, H - .03, 3.4, 1.6, 70)
    box(0, 2.7, 0, 4.0, .75, .92, wd, .012); box(0, 2.68, .92, 4.1, .8, .04, pbr(MB, 'Marble006', 1.4)); L = ['croissant', 'carrot_cake', 'strawberry_chocolate_cake', 'hamburger_buns']; r = random.Random(2)
    for i in range(6): n = L[i % 4]; x = -1.65 + i * .66; box(x, 2.6, .96, .5, .36, .02, flat('#d9d2c4', .4), .005); [put(n, x + dx, 2.6 + dy, .98, r.uniform(0, 6)) for dx, dy in (((-.13, -.06), (.02, .06), (.15, -.05)) if n in ('croissant',) else ((0, 0),))]
    for i, zz in enumerate((1.25, 1.75, 2.25)): box(0, 5.0, zz - .03, 4.3, .34, .03, wd, .003); [put(('hamburger_buns', 'croissant')[(i + k) % 2], -1.9 + k * .42, 4.96, zz, r.uniform(0, 6), 1.1) for k in range(10)]
    quad(0, DP - .02, 2.65, 2.2, .55, pic(text('FRESH BREAD', 660, 165, '#f3ead6', '#26211d'), .8)); put('CashRegister_01', 1.75, 2.75, .96, math.pi - .2, .8); put('wicker_basket_01', -1.9, 1.4, 0); put('round_wooden_table_01', 1.2, 1.0, 0, 0, .9); put('dining_chair_02', 1.9, .9, 0, -1.4)
def s5(): # books and records
    room('#7d8a80', pbr(WF, 'WoodFloor014', 2.4), trim='#3b2a20'); sun(.7); tracks(3, 32, (1, .85, .65)); wd = pbr(PL, 'Planks008', 1.3, (.75, .55, .42))
    for q, x in enumerate((-1.62, 0, 1.62)): zs = shelfunit(x, 4.92, 1.56, 2.9, 7, .30, wd, flat('#33261d', .8)); [books(x - .74, x + .74, 4.80, zz, q * 11 + i) for i, zz in enumerate(zs)]
    for s in (-1, 1): side(s, 1.2, 4.6, 2.6, 6, .28, wd, lambda L, zz, i, s=s: books(-L / 2, L / 2, .02, zz, 50 + i * 3 + s), flat('#33261d', .8))
    box(0, 2.5, .70, 1.9, .9, .05, wd); [box(a * .85, 2.5 + b * .35, 0, .07, .07, .70, wd) for a in (-1, 1) for b in (-1, 1)]; r = random.Random(5); [box(-.7 + i * .34, 2.3 + (i % 2) * .32, .75 + j * .035, .20, .27, .033, flat(r.choice(['#6d1f22', '#1f3b4d', '#c9b083', '#e6dcc4', '#a85a2a']), .6), .003) for i in range(5) for j in range(r.choice([2, 4, 5]))]; put('mid_century_lounge_chair', 1.6, 1.2, 0, 2.4); put('desk_lamp_arm_01', .7, 2.6, .75, 1); put('potted_plant_01', -1.9, .9, 0)
def s6(): # barber
    room(pbr(PP, 'PaintedPlaster017', 2, (.62, .72, .70)), pbr(TL, 'Tiles012', 1.7), trim='#e8e2d6'); sun(.9); wd = pbr(PL, 'Planks020', 1.2, (.6, .45, .36)); area(0, 2.8, H - .03, 3.6, 1.4, 80, (1, .96, .9))
    for i, x in enumerate((-1.6, 0, 1.6)): box(x, 5.0, .82, 1.25, .36, .06, wd); box(x, 5.0, 0, 1.2, .32, .8, wd); put('hanging_picture_frame_01', x, 5.12, 1.15, 0, 1) if 0 else None; box(x, 5.17, 1.05, 1.0, .03, 1.35, wd); quad(x, 5.145, 1.10, .9, 1.25, flat('#cdd9dc', .04, 1)); put('BarberShopChair_01', x, 3.4, 0, math.pi + .25 * (i - 1)); bottles(x - .5, x + .1, 4.95, .88, i + 40, ('jar', 'beer'), ('#8fb7b5', '#d9c9a0', '#2f5f8f')); area(x, 4.9, 2.5, .9, .08, 14)
    put('sofa_02', -1.5, 1.2, 0, 0, .9); put('wall_clock', 1.0, 5.16, 2.65); put('potted_plant_02', 2.1, .8, 0, 0, 1.3)
def s7(): # hardware
    room('#cfcabd', pbr(CO, 'Concrete023', 2.4, (.85, .84, .82))); sun(.8); [area(x, y, H - .03, .25, 1.6, 34, (.95, .98, 1)) for x in (-1.4, 1.4) for y in (1.4, 3.8)]; mt = flat('#4c5358', .5, .5); lb = labels(3, ['#c8442e', '#e0a52e', '#27496d', '#efe9dc', '#2c2d30', '#4f7a4a']); T = ['metal_jerrycan', 'spray_paint_bottles', 'all_purpose_cleaner', 'bleach_bottle', 'multi_cleaner_bottle', 'lubricant_spray', 'cleaner_tin_01', 'metal_toolbox', 'Drill_01', 'drain_cleaner', 'multi_cleaner_5_litre']; r = random.Random(8)
    def fill(x0, x1, y, zz, k):
        xx = x0
        while xx < x1 - .1:
            n = r.choice(T); sz = size(n)
            for _ in range(r.choice([2, 3, 4])):
                if xx + sz[0] > x1: break
                put(n, xx + sz[0] / 2, y, zz); xx += sz[0] + .02
            xx += .03
    for q, x in enumerate((-1.62, 0, 1.62)):
        zs = shelfunit(x, 4.88, 1.56, 2.6, 5, .40, mt)
        for i, zz in enumerate(zs): (fill if (i + q) % 2 else lambda a, b, c, d, k: packs(a, b, c - .16, d, (.18, .34), .3, lb, k))(x - .74, x + .74, 4.86, zz, q * 5 + i)
    for s in (-1, 1): side(s, .9, 4.5, 2.3, 5, .42, mt, lambda L, zz, i, s=s: packs(-L / 2, L / 2, .02, zz, (.16, .32), .32, lb, i + 60 + s))
    put('metal_tool_chest', 0, 3.2, 0); put('ladder_sectioned_01', -.9, 4.4, 0); [put('cement_bag', .9, 1.4, i * .12, .1 * i) for i in range(3)]; put('metal_toolbox', .1, 1.5, 0, .4)
def s8(): # corner shop
    room('#dcd8cc', pbr(TL, 'Tiles036', 1.9, (.86, .85, .82))); sun(.9); [area(x, y, H - .03, .28, 2.0, 46, (.94, .98, 1)) for x in (-1.3, 1.3) for y in (1.4, 3.8)]; mt = flat('#e3e1da', .5); L = L_ = [labels(11 + i, c) for i, c in enumerate((['#d8402c', '#f2c230', '#1e6fb0', '#ffffff', '#3c8f4a'], ['#f08a24', '#6a2c86', '#19a0a8', '#f7f2e4', '#d8402c'], ['#20324f', '#e9d8a8', '#b8292f', '#5a9a3c', '#ffffff']))]
    for q, x in enumerate((-1.65, 0, 1.65)): zs = shelfunit(x, 4.86, 1.6, 2.35, 5, .44, mt, flat('#cfcdc6', .7)); [packs(x - .77, x + .77, 4.66, zz, (.16, .36), .34, L[(q + i) % 3], q * 5 + i) for i, zz in enumerate(zs)]
    for x in (-1.35, 1.35): zs = shelfunit(x, 2.7, 1.5, 1.5, 4, .7, mt); [packs(x - .72, x + .72, 2.38, zz, (.14, .28), .5, L[i % 3], i + 40) for i, zz in enumerate(zs)]; packs(x - .7, x + .7, 2.45, 1.48, (.14, .26), .4, L[1], 77)
    side(1, 1.7, 4.5, 2.1, 5, .40, mt, lambda L, zz, i: packs(-L / 2, L / 2, .02, zz, (.15, .32), .3, L_[i % 3], i + 90)); fr = flat('#23262a', .4, .3); side(-1, 1.7, 4.5, 2.2, 5, .55, fr, lambda L, zz, i: bottles(-L / 2, L / 2, .08, zz, i + 70, ('beer', 'liq'), ('#c8442e', '#2f8f5a', '#e0a52e', '#d9e6ea', '#2a5fa0', '#e9e2cf'), .02), flat('#dfe9ee', .5)); area(-W / 2 + .5, 3.1, 2.1, .08, 2.7, 26, (.85, .95, 1), (0, 0, 0))
    for i, (n, c) in enumerate((('bananas', 0), ('food_apple_01', 1), ('food_lime_01', 1), ('lemon', 1), ('food_pears_asian_01', 1))): x = -1.7 + i * .72; put('plastic_crate_03', x, .95, .42, 0, 1); [put(n, x + (k % 4 - 1.5) * .09, .85 + (k // 4) * .09, .60 + .05 * (k % 3 == 0), k, 1) for k in range(12 if c else 3)]; box(x, .95, 0, .5, .4, .42, pbr(PL, 'Planks020', 1))
    quad(0, DP - .02, 2.75, 3, .5, pic(text('COLD DRINKS  ·  SNACKS  ·  ICE', 1200, 200, '#fff', '#b8292f'), .6))
def s9(): # gallery
    room('#f0eeea', pbr(CO, 'Concrete023', 3, (.8, .8, .8))); sun(1); tracks(5, 34, (1, .97, .92)); r = random.Random(3)
    def art(i):
        im = Image.new('RGB', (400, 300), r.choice(['#e8dfcf', '#22303c', '#c96f4a', '#dfe4e2'])); d = ImageDraw.Draw(im)
        for _ in range(26 if i % 2 else 7): x, y, w = r.randrange(400), r.randrange(300), r.randrange(20, 170); getattr(d, r.choice(['ellipse', 'rectangle']))((x - w / 2, y - w / 2, x + w / 2, y + w / 2 * r.uniform(.3, 1)), fill=r.choice(['#c96f4a', '#22303c', '#d9b25a', '#5f7f7a', '#efe7d8', '#8a2f2a', '#101418']))
        return pic(im.filter(ImageFilter.GaussianBlur(1.5)), .7)
    for i, (x, w, h) in enumerate(((-1.7, 1.0, 1.25), (-.2, 1.5, 1.1), (1.5, 1.1, 1.5))): box(x, 5.17, 1.05, w + .08, .05, h + .08, flat('#1c1c1c', .4)); quad(x, 5.13, 1.09, w, h, art(i))
    for s in (-1, 1): quad(s * 2.47, 3.2, 1.1, 1.5, 1.2, art(5 + s), -s * math.pi / 2)
    for x, y, n, h, sc in ((-1.2, 2.6, 'marble_bust_01', 1.05, 1.2), (1.1, 3.0, 'horse_statue_01', .95, 1.6), (0, 1.5, 'bronze_whale_statue', .9, 1.4)): box(x, y, 0, .45, .45, h, flat('#f4f2ee', .7), .004); put(n, x, y, h, .4, sc)
def s10(): # furniture
    room(pbr(PP, 'PaintedPlaster017', 2, (.80, .76, .70)), pbr(WF, 'WoodFloor010', 2.4), trim='#f2eee6'); sun(.9); tracks(4, 28); put('sofa_03', -.9, 4.3, 0, 0, 1); put('modern_coffee_table_01', -.8, 3.0, 0); put('mid_century_lounge_chair', 1.3, 3.5, 0, -.8); put('modern_wooden_cabinet', 1.35, 4.95, 0, 0); put('ceramic_vase_01', 1.0, 4.95, .6); put('brass_vase_01', 1.7, 4.95, .6); put('ArmChair_01', 1.75, 1.7, 0, -2.2); put('Sofa_01', -1.35, 1.6, 0, .5); put('side_table_01', .5, 1.6, 0); put('ceramic_vase_02', .5, 1.6, .6)
    for i, x in enumerate((-1.8, -.9, 0)): put('hanging_picture_frame_0%d' % (i + 1), x, 5.15, 1.6, 0, 1.3)
    put('Chandelier_02', 0, 2.8, 2.3); bulb(0, 2.8, 2.4, 30); put('potted_plant_01', 2.15, 4.4, 0); put('wooden_display_shelves_01', -2.2, 3.4, 0, math.pi / 2)
def s11(): # restaurant
    room(pbr(PP, 'PaintedPlaster012', 2, (.85, .75, .62)), pbr(TZ, 'Terrazzo012', 1.5, (.9, .86, .8)), trim='#2d3b36', backwall=pbr(TL, 'Tiles032', 1.1)); sun(.75)
    for x in (-1.45, 0, 1.45):
        for y in (1.2, 2.9): put('round_wooden_table_01', x, y, 0, 0, .85); put('dining_chair_02', x - .55, y, 0, math.pi / 2); put('dining_chair_02', x + .55, y, 0, -math.pi / 2); bottles(x - .06, x + .05, y, .66, int(x * 3 + y), ('wine',)); put('modern_ceiling_lamp_01', x, y, 1.75, 0, 1); bulb(x, y, 1.72, 12, (1, .74, .45))
    box(0, 4.7, 0, 4.2, .6, 1.0, pbr(PL, 'Planks020', 1.3, (.6, .45, .36))); box(0, 4.7, 1.0, 4.3, .7, .05, pbr(MB, 'Marble006', 1.4)); box(0, 5.05, 1.7, 3.8, .26, .03, pbr(PL, 'Planks020', 1)); bottles(-1.8, 1.8, 5.05, 1.73, 12); area(0, 4.6, 2.5, 3.6, .1, 30, (1, .8, .55)); put('potted_plant_01', -2.2, 4.3, 0); put('potted_plant_02', 2.2, .7, 0, 0, 1.3)
def s12(): # drugstore
    room('#e6ebe8', pbr(TL, 'Tiles036', 1.6)); sun(1); [area(x, 2.6, H - .03, .3, 4, 80, (.95, 1, 1)) for x in (-1.3, 1.3)]; mt = flat('#f3f3f0', .4); L = [labels(31 + i, c) for i, c in enumerate((['#ffffff', '#1c78b8', '#e6f2f6', '#4aa564'], ['#ffffff', '#e8667a', '#f6d8dc', '#7a5aa8']))]
    for q, x in enumerate((-1.65, 0, 1.65)): zs = shelfunit(x, 4.9, 1.58, 2.3, 6, .32, mt, flat('#dfe6e4', .6)); [packs(x - .76, x + .76, 4.76, zz, (.10, .24), .22, L[(i + q) % 2], q * 7 + i, (.06, .13)) for i, zz in enumerate(zs)]
    quad(0, DP - .02, 2.5, 3.4, .6, pic(text('PHARMACY', 1020, 180, '#ffffff', '#1f8a5a'), .5, 1.2)); box(0, 3.3, 0, 3.4, .6, .95, flat('#eef1ee', .35), .02); box(0, 3.3, .95, 3.5, .7, .04, flat('#1f8a5a', .4)); put('classic_laptop', .9, 3.35, .99, math.pi)
    for s in (-1, 1): side(s, 1.6, 4.4, 2.2, 6, .30, mt, lambda K, zz, i, s=s: packs(-K / 2, K / 2, .02, zz, (.10, .24), .22, L[(i + (s > 0)) % 2], i + 95 + s, (.06, .13)), flat('#dfe6e4', .6))
    for s in (-1, 1): zs = shelfunit(s * 1.25, 1.5, 1.0, 1.25, 3, .5, mt); [packs(s * 1.25 - .47, s * 1.25 + .47, 1.28, zz, (.12, .26), .36, L[i % 2], i + 80, (.07, .14)) for i, zz in enumerate(zs)]
def s13(): # surf shop
    room(pbr(PL, 'Planks020', 1.6, (1.15, 1.1, 1.02)), pbr(WF, 'WoodFloor033', 2.2), ceil='#efece4'); sun(1); tracks(4, 30); r = random.Random(6)
    for i in range(7):
        L = r.uniform(1.8, 2.5); V, F, n = [], [], 14; c = r.choice(['#e9e2cf', '#2f6f86', '#c9583c', '#e3b94f', '#f2efe8', '#5f8f86'])
        for k in range(n + 1): t = k / n; w = .27 * math.sin(math.pi * min(1, .06 + t * .92)) ** .55; V += [(-w, .02 * math.sin(t * 3), t * L), (w, .02 * math.sin(t * 3), t * L), (w, .06, t * L), (-w, .06, t * L)]
        for k in range(n): b = k * 4; F += [(b + q, b + (q + 1) % 4, b + 4 + (q + 1) % 4, b + 4 + q) for q in range(4)]
        o = mesh('surf', V, F, [flat(c, .18), flat('#f4f1ea', .18)], [1 if (k // 4) in (4, 5, 9) else 0 for k in range(len(F))]); o.location = (-2.05 + i * .68, 4.95, .05); o.rotation_euler = (-.09, r.uniform(-.03, .03), 0)
    pal = ['#e9e2cf', '#2f6f86', '#c9583c', '#e3b94f', '#24303a', '#8fb0a8']; rail(-1.5, 2.6, 1.6, 1.4, 5, pal); rail(1.4, 2.8, 1.6, 1.4, 6, pal); box(0, 1.5, .7, 1.4, .8, .05, pbr(PL, 'Planks020', 1)); [box(a * .6, 1.5 + b * .3, 0, .06, .06, .7, pbr(PL, 'Planks020', 1)) for a in (-1, 1) for b in (-1, 1)]; [folded(-.5 + i * .33, 1.5, .75, i + 20, pal, 4) for i in range(4)]; put('fishermans_hat', .1, 1.25, .75); put('potted_plant_01', 2.15, 1.0, 0); put('lifebuoy', -2.2, 1.0, 0) if 'lifebuoy' in FD else None
def s14(): # office
    room('#dedcd6', pbr(CP, 'Carpet012', 1.4, (.9, .9, 1)), trim='#c9c6be'); sun(.9); [area(x, y, H - .02, .6, 1.2, 44, (.96, .98, 1)) for x in (-1.3, 1.3) for y in (1.5, 3.7)]
    for x, y, a in ((-1.4, 2.2, 0), (1.4, 2.2, 0), (-1.4, 4.0, 0), (1.4, 4.0, 0)): put('metal_office_desk', x, y, 0, a, .8); put('classic_laptop', x, y, .62, math.pi); put('desk_lamp_arm_01', x + .5, y, .62, 1, .8); put('modern_arm_chair_01', x, y + .75, 0, 0, .8)
    put('drawer_cabinet', 0, 4.95, 0); put('potted_plant_01', -2.2, .8, 0); put('potted_plant_01', 2.2, .8, 0); put('wall_clock', 0, 5.16, 2.4)
def s15(): # to let
    room(pbr(PP, 'PaintedPlaster015', 2.2, (.9, .88, .84)), pbr(CO, 'Concrete023', 2.2, (.7, .68, .64)), ceil='#9d9a92'); sun(.8); bulb(.3, 2.8, 2.7, 24); put('ladder_sectioned_01', -1.4, 3.6, 0, .3); [put('cement_bag', 1.6, 3.9, i * .12, .15 * i) for i in range(4)]; put('cardboard_box_01', .6, 2.4, 0, .4, 1.4) if 'cardboard_box_01' in FD else None; put('plastic_crate_03', 1.0, 2.0, 0, 1); put('metal_stool_02', -.4, 3.2, 0); quad(0, .06, 1.35, 1.7, .95, pic(text('FOR LEASE', 680, 380, '#fff', '#b8292f', 110, '305 · 555 · 0148'), .7))
def frame(x, z, w, h, m, y=None): y = y or DP - .02; box(x, y, z, w + .08, .03, h + .08, flat('#1c1c1c', .4)); quad(x, y - .025, z + .04, w, h, m)
def art2(i):
    r = random.Random(i); im = Image.new('RGB', (300, 220), r.choice(['#d9c9ad', '#2b3b46', '#8fa39a', '#c98f6a'])); d = ImageDraw.Draw(im)
    for _ in range(9): x, y, w = r.randrange(300), r.randrange(220), r.randrange(30, 150); d.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2 * .6), fill=r.choice(['#c98f6a', '#2b3b46', '#e8dcc3', '#6f8580', '#a34d3a', '#d6ae5f']))
    return pic(im.filter(ImageFilter.GaussianBlur(2.5)), .7)
def s16(): # home: living room
    room('#cfc6b6', pbr(WF, 'WoodFloor007', 2.2, (.8, .75, .7)), trim='#ece7dc'); sun(1); box(0, 2.9, .0, 3.4, 2.2, .02, pbr(CP, 'Carpet012', 1.4, (.95, .82, .7)), .01); put('sofa_03', -.6, 4.5, 0, 0, 1); put('modern_coffee_table_01', -.5, 3.0, .02); put('mid_century_lounge_chair', 1.5, 3.3, 0, -.9); put('potted_plant_01', 2.05, 4.7, 0, 0, 1.3); frame(-.9, 1.65, 1.3, .9, art2(3)); frame(.6, 1.7, .7, .8, art2(4)); put('wooden_bookshelf_worn', 2.25, 1.9, 0, -math.pi / 2); put('side_table_01', -2.1, 4.6, 0); put('ceramic_vase_01', -2.1, 4.6, .55); put('modern_ceiling_lamp_01', 0, 2.8, 2.35, 0, 1.2); bulb(0, 2.8, 2.3, 60, (1, .82, .6)); bulb(-2.0, 4.4, 1.3, 14); put('Television_01', -2.0, 2.2, .5, math.pi / 2, 1.3); put('modern_wooden_cabinet', -2.15, 2.2, 0, math.pi / 2, .8)
def s17(): # home: bedroom
    room(pbr(PP, 'PaintedPlaster017', 2, (.68, .74, .78)), pbr(CP, 'Carpet012', 1.3, (1, .95, .85)), trim='#ece7dc'); sun(1); w = pbr(PL, 'Planks020', 1.2, (.7, .55, .45)); box(0, 4.1, .12, 1.9, 2.1, .22, w, .02); box(0, 4.05, .34, 1.85, 2.0, .24, flat('#e9e4da', .95), .08); box(0, 3.6, .50, 1.98, 1.25, .13, flat('#5f7480', .95), .06); box(0, 5.12, .1, 2.1, .08, 1.15, w, .02)
    for s in (-1, 1): o = box(s * .46, 4.78, .60, .72, .42, .16, flat('#f4f1ea', .95), .075); o.rotation_euler[0] = .3; put('side_table_01', s * 1.45, 4.85, 0, 0, 1); put('desk_lamp_arm_01', s * 1.45, 4.85, .55, s, .8); bulb(s * 1.35, 4.7, 1.15, 14)
    frame(0, 1.65, 1.5, .9, art2(7)); put('vintage_cabinet_01', -2.1, 2.9, 0, math.pi / 2, .9); put('ornate_mirror_01', 2.35, 2.8, .5, -math.pi / 2, 1.6); put('potted_plant_02', 2.0, 1.6, 0, 0, 1.4); put('modern_ceiling_lamp_01', 0, 2.8, 2.5, 0, 1); bulb(0, 2.8, 2.45, 45, (1, .84, .64))
def s18(): # home: kitchen
    room('#e3ddcf', pbr(TL, 'Tiles036', 1.6, (.8, .74, .66)), trim='#ece7dc', backwall=pbr(TL, 'Tiles010', 1.1)); sun(1); c = flat('#5d7268', .5); t = pbr(MB, 'Marble006', 1.4); k = flat('#b8923f', .3, .9)
    for i in range(7): x = -2.1 + i * .7; box(x, 4.9, .1, .68, .58, .78, c, .006); box(x + .24, 4.59, .62, .02, .03, .14, k, .004)
    box(0, 4.88, .88, 4.95, .66, .04, t)
    for i in (0, 1, 2, 5, 6): x = -2.1 + i * .7; box(x, 5.02, 1.55, .68, .34, .85, c, .006); box(x + .24, 4.84, 1.62, .02, .03, .14, k, .004)
    box(.35, 4.86, .86, .75, .56, .07, flat('#1a1b1d', .15, .5)); box(.35, 5.0, 1.75, .9, .5, .10, flat('#a9adaf', .3, .9)); box(.35, 5.1, 1.85, .34, .3, 1.6, flat('#a9adaf', .3, .9)); put('vintage_microwave', -1.6, 4.85, .92); put('tea_set_01', -.6, 4.75, .92); put('bananas', 1.5, 4.7, .92); [put('food_apple_01', 1.7 + i * .09, 4.62, .92, i) for i in range(3)]
    box(2.1, 3.7, 0, .75, .72, 1.85, flat('#d8dad8', .3, .4), .03); box(0, 2.7, 0, 2.2, .8, .88, c, .01); box(0, 2.7, .88, 2.4, .95, .045, t); [put('bar_chair_round_01', -.75 + i * .75, 2.0, 0, i) for i in range(3)]; put('ceramic_vase_02', .7, 2.7, .925); [put('caged_hanging_light', x, 2.7, 2.1) for x in (-.6, .6)]; [bulb(x, 2.7, 2.05, 24, (1, .8, .55)) for x in (-.6, .6)]; area(0, 3.4, H - .03, 2, 1, 40, (1, .92, .8))
def s19(): # home: dining and desk
    room(pbr(PP, 'PaintedPlaster012', 2, (1.05, .95, .85)), pbr(WF, 'WoodFloor014', 2.4, (.9, .85, .8)), trim='#ece7dc'); sun(1); put('round_wooden_table_01', .2, 2.8, 0, 0, 1.15); [put('dining_chair_02', .2 + math.cos(a) * .85, 2.8 + math.sin(a) * .85, 0, a - math.pi / 2 + math.pi) for a in (.3, 1.7, 3.2, 4.7)]; put('brass_vase_01', .2, 2.8, .8); put('vintage_cabinet_01', -1.4, 4.9, 0); put('mantel_clock_01', -1.4, 4.9, 1.3) if 0 else None; put('Chandelier_02', .2, 2.8, 2.2); bulb(.2, 2.8, 2.35, 60, (1, .8, .56)); frame(.5, 1.5, .8, 1.1, art2(11)); frame(1.6, 1.6, .7, .9, art2(12)); put('potted_plant_01', 2.05, 4.6, 0, 0, 1.4); put('vintage_grandfather_clock_01', -2.2, 3.2, 0, math.pi / 2); put('drawer_cabinet', 1.3, 4.95, 0)
S = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19]
QUICK = bool(os.environ.get('QUICK'))
def stays(o): # what you see past the furniture: the room, and whatever stands or hangs along its walls
    if o.type == 'EMPTY' and o.instance_collection: _, lo, hi = next(v for v in lib.values() if v[0] == o.instance_collection); loose = True; P = [o.matrix_world @ mathutils.Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    elif o.type == 'MESH' and not o.get('room'): loose = False; P = [o.matrix_world @ mathutils.Vector(q) for q in o.bound_box]
    else: return True
    X, Y, Z_ = zip(*[p[:] for p in P]); side = min(X) > W / 2 - .75 or max(X) < .75 - W / 2; return min(Y) > DP - 1 or side and (not loose or min(Z_) > .9)
def clear(): # takes out everything that stands about in the room: this is what shows when you look past a chair
    bpy.context.view_layer.update()
    for o in list(bpy.context.scene.collection.all_objects):
        if not stays(o): o.hide_render = True
def shoot(i, spp=90, shell=False):
    if QUICK: spp = 24
    global cache, lib
    t = time.time(); s = reset(); cache, lib = {}, {}; s.render.film_transparent = False; s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .7, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = .12; S[i]()
    if shell: clear()
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); o.location = (0, -CD, H / 2); o.rotation_euler = (math.pi / 2, 0, 0); c.sensor_fit = 'HORIZONTAL'; c.sensor_width = W; c.lens = CD; c.clip_start = CD - .3 if 0 else .1; s.camera = o; rx = 320 if QUICK else 512 if shell else 640; s.render.resolution_x = rx; s.render.resolution_y = int(rx * H / W); s.cycles.samples = spp; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02; s.cycles.max_bounces = 7; s.cycles.diffuse_bounces = 4; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 4
    try: s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception as e: print('no denoiser', e); s.cycles.use_denoising = False
    s.view_settings.view_transform = 'AgX' if 'AgX' in [v.name for v in type(s.view_settings).bl_rna.properties['view_transform'].enum_items] else 'Filmic'; s.view_settings.look = 'None'; s.view_settings.exposure = .55; s.render.image_settings.file_format = 'PNG'; s.render.filepath = f"{OUT}{'w' if shell else 'q' if QUICK else ''}{i:02d}.png"; bpy.ops.render.render(write_still=True); print('shop', i, round(time.time() - t), 's', flush=True)
def depth(i, shell=False): # how far away each point is: 0 at the glass, 1 at the back wall
    global cache, lib
    s = reset(); cache, lib = {}, {}; S[i](); shell and clear(); c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); o.location = (0, -CD, H / 2); o.rotation_euler = (math.pi / 2, 0, 0); c.sensor_fit = 'HORIZONTAL'; c.sensor_width = W; c.lens = CD; s.camera = o; s.render.resolution_x, s.render.resolution_y = 640, 448; s.cycles.samples = 1; s.cycles.max_bounces = 0; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01; s.view_layers[0].use_pass_z = True; im = s.render.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '32'; f = tempfile.mktemp(suffix='.exr'); s.render.filepath = f; bpy.ops.render.render(write_still=True); e = OpenEXR.File(f); C = {}; [C.update({(p.name() if callable(p.name) else str(p.name)) + '|' + k: c for k, c in p.channels.items()}) for p in e.parts]; os.remove(f); z = next(c.pixels for n, c in C.items() if 'Depth' in n or n.endswith('.Z')).astype(np.float32); z = np.clip((z - CD) / DP, 0, 1); Image.fromarray((z * 65535).astype(np.uint16)).save(f"{OUT}{'y' if shell else 'z'}{i:02d}.png"); print('depth', i, z.min(), z.max(), z[224, 320], z[300, 100], flush=True)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'depth': [depth(int(i)) for i in a[1:]]
    elif a[0] == 'shell': [(shoot(int(i), 72, True), depth(int(i), True)) for i in a[1:]]
    else: [shoot(int(i)) for i in a]
