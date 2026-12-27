"""Street furniture modelled here (lamps, signals, bins, meters, dumpsters, parasols ...), painted, worn and stained in Blender, then baked onto the same sheets as the scans.
Called by props.py; to look at one: python3 gear.py name ... -> gear.jpg in SCAN_TMP"""
import sys; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import paths
from common import *; from PIL import Image, ImageDraw, ImageFont, ImageFilter; import bmesh, glob, random
pi = math.pi; FNT = lambda s, k='Bold': ImageFont.truetype(next(f for f in sorted(glob.glob('/usr/share/fonts/**/*.ttf', recursive=True)) if k in f and 'Mono' not in f and 'Italic' not in f and 'Oblique' not in f), s)
hexl = lambda h: tuple(float(lin(np.float64(int(h[i:i + 2], 16) / 255))) for i in (1, 3, 5))
MC = {}
def paint(name, base, wear='#9a9c9b', rust=0., dirt=.5, rough=.45, edge=.5, img=None, grime=.5, cast=.12, var=.12):
    if name in MC: return MC[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links; B = N['Principled BSDF']; tc = N.new('ShaderNodeTexCoord')
    def noise(scale, det=4, st=(1, 1, 1)): mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = st; L.new(tc.outputs['Object'], mp.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = det; L.new(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def rng_(s, a, b, c=0., d=1.): q = N.new('ShaderNodeMapRange'); q.clamp = True; q.interpolation_type = 'SMOOTHSTEP'; [setattr(q.inputs[k], 'default_value', v) for k, v in zip((1, 2, 3, 4), (a, b, c, d))]; L.new(s, q.inputs[0]); return q.outputs[0]
    def op(o, a, b): q = N.new('ShaderNodeMath'); q.operation = o; q.use_clamp = o in ('ADD', 'SUBTRACT'); [L.new(v, q.inputs[i]) if hasattr(v, 'links') or hasattr(v, 'node') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return q.outputs[0]
    def mix(f, a, b, mode='MIX'): q = N.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = mode; L.new(f, q.inputs[0]) if hasattr(f, 'node') else setattr(q.inputs[0], 'default_value', f); [L.new(v, q.inputs[i]) if hasattr(v, 'node') else setattr(q.inputs[i], 'default_value', (*v, 1)) for i, v in ((6, a), (7, b))]; return q.outputs[2]
    if img is not None:
        p = f'{paths.TMP}gear_{name}.png'; img.save(p); t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p, check_existing=False); uv = N.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; L.new(uv.outputs[0], t.inputs[0]); col = t.outputs[0]
    else: col = hexl(base)
    ao = N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .14; ao.samples = 3; occ = rng_(ao.outputs['AO'], .35, .95, 1., 0.); bv = N.new('ShaderNodeBevel'); bv.inputs['Radius'].default_value = .009; bv.samples = 2; ge = N.new('ShaderNodeNewGeometry'); dt = N.new('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(bv.outputs[0], dt.inputs[0]); L.new(ge.outputs['Normal'], dt.inputs[1]); ed = rng_(dt.outputs['Value'], .995, .86, 0., 1.)
    n1, n2, st, big = noise(5.), noise(38., 6), noise(7., 5, (1, 1, .09)), noise(1.7, 3); sx = N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sx.inputs[0]); low = rng_(sx.outputs[2], .55, 0., 0., 1.)
    col = mix(1., col, mix(rng_(big, .25, .75), (1 - var,) * 3, (1 + var * .6,) * 3), 'MULTIPLY'); f = op('MULTIPLY', op('MULTIPLY', ed, rng_(n1, .38, .62)), edge); col = mix(f, col, hexl(wear))
    if rust: r = op('MULTIPLY', rng_(op('ADD', op('ADD', op('MULTIPLY', n1, .75), op('MULTIPLY', ed, .16)), op('ADD', op('MULTIPLY', occ, .14), op('MULTIPLY', low, .12))), .62 - .22 * rust, .72 - .18 * rust), 1.); col = mix(r, col, mix(n2, (.10, .036, .014), (.27, .115, .045)))
    else: r = None
    d = op('MULTIPLY', op('ADD', op('MULTIPLY', occ, .75), op('ADD', op('MULTIPLY', rng_(st, .52, .78), .38), op('MULTIPLY', op('MULTIPLY', low, rng_(n1, .3, .7)), grime))), dirt); col = mix(d, col, (.045, .038, .030)); L.new(col, B.inputs['Base Color'])
    ro = op('ADD', op('ADD', rough, op('MULTIPLY', d, .35)), op('MULTIPLY', n1, .10)); ro = op('ADD', ro, op('MULTIPLY', r, .4)) if r is not None else ro; L.new(ro, B.inputs['Roughness']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = cast; bp.inputs['Distance'].default_value = .004; L.new(op('ADD', op('MULTIPLY', n2, .5), op('MULTIPLY', r, .5)) if r is not None else n2, bp.inputs['Height']); L.new(bp.outputs[0], B.inputs['Normal']); MC[name] = m; return m
class Gear:
    def __init__(s): s.o = []
    def add(s, bm, mat, bev=0, smooth=.6, seg=1, uv=None):
        me = bpy.data.meshes.new('g'); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = bpy.data.objects.new('g', me); bpy.context.scene.collection.objects.link(o)
        if not me.uv_layers: me.uv_layers.new(name='UVMap')
        bpy.context.view_layer.objects.active = o
        if bev: m = o.modifiers.new('b', 'BEVEL'); m.width = bev; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = .6; bpy.ops.object.modifier_apply(modifier='b')
        s.o.append(o); return o
    def box(s, x, y, z, w, d, h, mat, bev=.006, top=1., rot=(0, 0, 0), topd=None): # z: underside
        bm = bmesh.new(); t2 = top if topd is None else topd; v = [bm.verts.new((sx * w / 2 * (top if q else 1), sy * d / 2 * (t2 if q else 1), h * q - (h / 2))) for q in (0, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [bm.faces.new([v[i] for i in f]) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; bm.transform(mathutils.Matrix.Translation((x, y, z + h / 2)) @ mathutils.Euler(rot).to_matrix().to_4x4()); return s.add(bm, mat, bev)
    def lathe(s, x, y, z, prof, mat, n=12, a0=0, cap=True): # prof: (radius, height) from the bottom up
        bm = bmesh.new(); R = [[bm.verts.new((x + r * math.cos(a0 + i / n * 2 * pi), y + r * math.sin(a0 + i / n * 2 * pi), z + h)) for i in range(n)] if r > 1e-4 else [bm.verts.new((x, y, z + h))] for r, h in prof]
        for a, b in zip(R, R[1:]):
            for i in range(n):
                j = (i + 1) % n
                if len(a) == 1: bm.faces.new((a[0], b[j], b[i])) if len(b) > 1 else None
                elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
                else: bm.faces.new((a[i], a[j], b[j], b[i]))
        if cap and len(R[-1]) > 1: bm.faces.new(R[-1])
        return s.add(bm, mat)
    def tube(s, P, r, mat, n=8, r2=None, cap=True):
        bm = bmesh.new(); P = [mathutils.Vector(p) for p in P]; rings = []; up = mathutils.Vector((0, 0, 1))
        for i, p in enumerate(P):
            t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); u = up if abs(t.dot(up)) < .95 else mathutils.Vector((1, 0, 0)); a = t.cross(u).normalized(); b = a.cross(t); q = r + ((r2 if r2 is not None else r) - r) * i / (len(P) - 1); rings.append([bm.verts.new(p + (a * math.cos(k / n * 2 * pi) + b * math.sin(k / n * 2 * pi)) * q) for k in range(n)])
        for a, b in zip(rings, rings[1:]): [bm.faces.new((a[k], b[k], b[(k + 1) % n], a[(k + 1) % n])) for k in range(n)]
        if cap: bm.faces.new(rings[0]); bm.faces.new(rings[-1][::-1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return s.add(bm, mat)
    def panel(s, x, y, z, w, h, mat, rot=0, tilt=0): # a printed face towards -y, with its own picture coordinates
        bm = bmesh.new(); U = bm.loops.layers.uv.new('UVMap'); v = [bm.verts.new(p) for p in ((-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2))]; f = bm.faces.new(v)
        for l, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): l[U].uv = q
        bm.transform(mathutils.Matrix.Translation((x, y, z)) @ mathutils.Euler((tilt, 0, rot)).to_matrix().to_4x4()); return s.add(bm, mat)
    def mesh(s, V, F, mat, bev=0, sol=0):
        bm = bmesh.new(); v = [bm.verts.new(p) for p in V]; [bm.faces.new([v[i] for i in f]) for f in F]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = s.add(bm, mat, bev)
        if sol: m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = sol; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='s')
        return o
    def join(s):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in s.o]; bpy.context.view_layer.objects.active = s.o[0]
        if len(s.o) > 1: bpy.ops.object.join()
        return s.o[0]
def bulb(): return paint('bulb', '#fff2d8', dirt=.05, edge=0, rough=.3)
def lamp():
    g = Gear(); p = paint('bronze', '#4a4a48', '#8d8f8e', .22, .55, .42); d = paint('darkcast', '#3a3b3b', '#85878a', .1, .5, .5)
    g.lathe(0, 0, 0, [(.20, 0), (.20, .035), (.165, .06), (.155, .10), (.150, .34), (.115, .44), (.098, .47), (.098, .52)], p, 12); g.lathe(0, 0, .5, [(.084, 0), (.056, 5.85), (.060, 5.86), (.060, 5.93), (.03, 5.97), (0, 5.98)], p, 10); g.box(0, -.082, .72, .085, .018, .24, d, .004); [g.lathe(.165 * math.cos(a), .165 * math.sin(a), .035, [(.016, 0), (.016, .035), (0, .036)], d, 6) for a in (.8, 2.36, 3.93, 5.5)]
    g.lathe(0, 0, 6.02, [(.074, 0), (.074, .20)], d, 10); g.tube([(0, -.05, 6.10), (0, -.45, 6.26), (0, -.95, 6.345), (0, -1.42, 6.36)], .032, p, 7, .027); g.box(0, -1.80, 6.255, .30, .78, .085, d, .02, top=.78, topd=.92); [g.box(-.10 + i * .04, -1.86, 6.33, .010, .46, .035, d, 0) for i in range(6)]; g.lathe(0, -1.55, 6.335, [(.035, 0), (.035, .06), (.02, .08), (0, .08)], d, 7); g.box(0, -1.84, 6.243, .235, .52, .014, bulb(), .003); g.box(0, -.10, 4.72, .05, .06, .10, d, .006); return g
def signal(): # bulbs and their colours are drawn by the game at x -3.4, z 5.5 / 5.14 / 4.78, in front of the housing
    g = Gear(); p = paint('galv', '#8f9494', '#b9bdbd', .16, .6, .5); k = paint('sigblack', '#232526', '#6d7071', 0, .45, .55); y = paint('sigyel', '#b78a1f', '#55534c', .0, .55, .5); d = paint('darkcast', '#3a3b3b', '#85878a', .1, .5, .5); w = paint('decal', '#c9c9c2', '#777777', 0, .5, .5)
    g.lathe(0, 0, 0, [(.24, 0), (.24, .04), (.17, .06), (.165, .40), (.135, .46)], p, 12); g.lathe(0, 0, .44, [(.130, 0), (.100, 5.45), (.103, 5.46), (.103, 5.52), (.04, 5.58), (0, 5.59)], p, 10); g.lathe(0, 0, 5.28, [(.135, 0), (.135, .34)], p, 10); g.tube([(-.08, .08, 5.42), (-1.4, .10, 5.52), (-2.8, .11, 5.56), (-4.15, .11, 5.57)], .078, p, 9, .045); g.lathe(-4.16, .11, 5.52, [(.05, 0), (.05, .1)], p, 8)
    X = -3.4; g.box(X, .055, 4.44, .62, .012, 1.38, k, 0); [g.box(X + sx * .295, .046, 4.44, .03, .008, 1.38, y, 0) for sx in (-1, 1)]; [g.box(X, .046, zz, .62, .008, .03, y, 0) for zz in (4.44, 5.79)]
    for i in range(3):
        zc = 5.5 - i * .36; g.box(X, -.05, zc - .172, .345, .20, .344, k, .02); g.lathe(X, 0, 0, [(0, 0)], k, 3) if 0 else None; bm = bmesh.new(); n = 10; A = [[bm.verts.new((X + r * math.cos(a), -.15 - q, zc + r * math.sin(a))) for a in np.linspace(-.35, pi + .35, n)] for r, q in ((.152, 0), (.156, .20), (.146, .20), (.142, 0))]; [bm.faces.new((a[j], a[j + 1], b[j + 1], b[j])) for a, b in zip(A, A[1:]) for j in range(n - 1)]; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); g.add(bm, k)
    g.box(X, .11, 5.02, .09, .10, .62, d, .006); g.box(-.24, 0, 2.28, .38, .20, .40, k, .02); g.box(-.24, -.11, 2.30, .30, .012, .34, paint('dgl', '#15191c', dirt=.2, rough=.2), .003); g.box(-.24, -.17, 2.68, .40, .16, .012, k, 0); g.box(0, -.15, 1.02, .11, .07, .18, y, .01); g.lathe(0, 0, 0, [(0, 0)], d, 3) if 0 else None; g.box(0, -.142, 1.24, .16, .006, .24, w, 0); g.lathe(-1.9, .1, 5.60, [(.05, 0), (.06, .05), (.045, .10), (0, .12)], w, 8); return g
def bin_():
    g = Gear(); p = paint('bingreen', '#2f3a35', '#80857f', .25, .6, .45); d = paint('darkcast', '#3a3b3b', '#85878a', .1, .5, .5); [g.box(.272 * math.cos(a), .272 * math.sin(a), .07, .012, .042, .78, p, 0, rot=(0, 0, a)) for a in np.linspace(0, 2 * pi, 22, endpoint=False)]; g.lathe(0, 0, .03, [(.24, 0), (.285, .015), (.285, .06), (.27, .07)], p, 18); g.lathe(0, 0, .82, [(.29, 0), (.29, .05), (.265, .06), (.262, .03)], p, 18, cap=False); g.lathe(0, 0, .08, [(.235, 0), (.235, .74)], d, 14); g.lathe(0, 0, .86, [(.30, 0), (.305, .02), (.27, .13), (.16, .20), (.145, .205), (.14, .16), (.13, .10)], p, 18); [g.box(.18 * math.cos(a), .18 * math.sin(a), 0, .05, .05, .05, d, 0) for a in (.6, 2.7, 4.8)]; return g
def front(title, col): # a made-up front page
    r = random.Random(title); im = Image.new('RGB', (180, 200), '#e9e4d6'); d = ImageDraw.Draw(im); f = FNT(24)
    while d.textlength(title, font=f) > 168: f = FNT(f.size - 1)
    d.rectangle((0, 0, 180, 34), fill=col); d.text((90, 17), title, fill='#fff', font=f, anchor='mm'); d.text((90, 50), r.choice(['GATOR ELECTED', 'STORM NAMED KEVIN', 'BRIDGE STUCK UP', 'BOAT IN POOL']), fill='#222', font=FNT(16), anchor='mm'); d.rectangle((12, 64, 110, 132), fill=r.choice(['#7d9aa8', '#a88c6a'])); d.polygon([(12, 132), (50, 92), (80, 118), (110, 86), (110, 132)], fill='#4c5d52')
    for y in range(66, 196, 6): d.line((118, y, 170 - r.random() * 14, y), fill='#8d897e'); [d.line((12, y, 106 - r.random() * 20, y), fill='#8d897e') for _ in [0] if y > 138]
    return im
def news():
    g = Gear(); d = paint('darkcast', '#3a3b3b', '#85878a', .1, .5, .5); s = paint('steel', '#8e9294', '#c0c4c4', .1, .5, .4)
    for i, (c, t) in enumerate((('#8a2a24', 'COASTER'), ('#274a6b', 'DAILY TIDE'), ('#b9b6aa', 'RENTALS'))):
        x = (i - 1) * .54; p = paint('news%d' % i, c, '#a5a59e', .28, .6, .45); g.box(x, 0, .30, .48, .42, .74, p, .02); g.box(x, .02, 0, .10, .10, .30, d, .004); g.box(x, .02, 0, .36, .34, .025, d, .004); g.box(x, .02, 1.04, .46, .36, .10, p, .02, top=.92, topd=.7); g.panel(x, -.2125, .70, .38, .42, paint('page%d' % i, '#ffffff', img=front(t, c), dirt=.35, edge=0, rough=.25, cast=0)); [g.box(x + q, -.214, .47, .02, .012, .46, p, 0) for q in (-.2, .2)]; [g.box(x, -.214, zz, .42, .012, .02, p, 0) for zz in (.47, .91)]; g.box(x + .10, -.05, 1.08, .16, .16, .15, s, .01); g.box(x, -.235, .955, .20, .03, .03, s, .004)
    return g
def meter():
    g = Gear(); p = paint('metergrey', '#5b6266', '#a4a8aa', .15, .55, .42); s = paint('steel', '#8e9294', '#c0c4c4', .1, .5, .4); g.lathe(0, 0, 0, [(.07, 0), (.07, .02), (.034, .03), (.030, 1.02), (.045, 1.03), (.045, 1.10)], s, 8); g.box(0, 0, 1.08, .165, .12, .20, p, .02, top=1.05); bm = bmesh.new(); n = 9; A = [[bm.verts.new((.086 * math.cos(a), y, 1.28 + .10 * math.sin(a))) for a in np.linspace(0, pi, n)] for y in (-.062, .062)]; [bm.faces.new((A[0][j], A[0][j + 1], A[1][j + 1], A[1][j])) for j in range(n - 1)]; bm.faces.new(A[0][::-1]); bm.faces.new(A[1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); g.add(bm, p); g.box(0, -.064, 1.285, .115, .006, .065, paint('lcd', '#6f8a78', dirt=.2, rough=.2, edge=0), 0); g.box(.02, -.068, 1.17, .05, .014, .05, s, .004); g.box(-.05, -.066, 1.20, .012, .012, .03, s, 0); g.box(0, -.064, 1.10, .11, .005, .045, paint('decal', '#c9c9c2', '#777777', 0, .5, .5), 0); return g
def cone():
    g = Gear(); o = paint('orange', '#c4511d', '#d98a5c', 0, .75, .7, .25, var=.2); w = paint('reflect', '#c8c8c2', '#8a8a85', 0, .6, .5, .1); k = paint('rubber', '#1f2021', '#4b4c4c', 0, .5, .85); g.box(0, 0, 0, .38, .38, .035, k, .012); R = lambda h: .135 - .105 * h / .68; H = [0, .20, .33, .42, .52, .68]
    for i, (a, b) in enumerate(zip(H, H[1:])): g.lathe(0, 0, .035, [(R(a) + (.002 if i in (1, 3) else 0), a), (R(b) + (.002 if i in (1, 3) else 0), b)], w if i in (1, 3) else o, 14, cap=i == 4)
    return g
def dumpster():
    g = Gear(); p = paint('dump', '#33503f', '#8a8f86', .62, .8, .5, .7); k = paint('lid', '#26282a', '#5e6062', 0, .75, .7); d = paint('darkcast', '#3a3b3b', '#85878a', .1, .5, .5); V = [(-1, -.52, .14), (1, -.52, .14), (1, .56, .14), (-1, .56, .14), (-1, -.62, 1.14), (1, -.62, 1.14), (1, .56, 1.36), (-1, .56, 1.36)]; g.mesh(V, [(0, 1, 2, 3), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], p, .012)
    for x in np.linspace(-.84, .84, 7): g.box(x, -.592, .20, .055, .055, .92, p, .008, rot=(.10, 0, 0))
    for s in (-1, 1): g.box(s * 1.035, 0, .74, .10, 1.06, .17, p, .012); [g.box(s * 1.01, y, .18, .05, .06, .96, p, .008) for y in (-.40, .42)]
    g.box(0, -.63, 1.10, 2.08, .07, .07, p, .01); g.box(0, .57, 1.33, 2.08, .07, .07, p, .01); [g.box(sx * .505, -.03, 1.275, .97, 1.24, .035, k, .012, rot=(.188, 0, 0)) for sx in (-1, 1)]; [g.box(sx * .505 + q, -.03, 1.305, .05, 1.1, .02, k, 0, rot=(.188, 0, 0)) for sx in (-1, 1) for q in (-.3, 0, .3)]; [g.lathe(sx * .82, sy * .40, 0, [(.05, 0), (.075, .02), (.075, .12), (.05, .14)], d, 8) for sx in (-1, 1) for sy in (-1, 1)]
    im = Image.new('RGB', (240, 90), '#33503f'); q = ImageDraw.Draw(im); q.text((120, 32), 'GULF HAUL', fill='#cfd0c2', font=FNT(34), anchor='mm'); q.text((120, 68), 'NO MATTRESSES', fill='#cfd0c2', font=FNT(18), anchor='mm'); g.panel(0, -.632, .74, .50, .20, paint('stencil', '#ffffff', img=im, rust=.3, dirt=.5, edge=0), tilt=.10); return g
def bollard():
    g = Gear(); p = paint('bollard', '#6c6f6d', '#a6a9a8', .12, .6, .45); g.lathe(0, 0, 0, [(.13, 0), (.13, .03), (.085, .045), (.082, .74), (.088, .75), (.088, .80), (.082, .81), (.082, .90), (.07, .95), (.03, .97), (0, .972)], p, 12); g.lathe(0, 0, .765, [(.0895, 0), (.0895, .025)], paint('reflect', '#c8c8c2', '#8a8a85', 0, .6, .5, .1), 12, cap=False); return g
def mailbox():
    g = Gear(); w = paint('post', '#8d7a62', '#b7a78e', 0, .7, .85, .6, cast=.5, var=.25); m = paint('boxgrey', '#9da2a2', '#c4c8c8', .18, .55, .4); g.box(0, 0, 0, .095, .095, 1.02, w, .006); g.box(0, -.06, .96, .09, .50, .05, w, .006); bm = bmesh.new(); n = 9; P = [(-.105, 0), (-.105, .10)] + [(.105 * math.cos(a), .10 + .105 * math.sin(a)) for a in np.linspace(pi, 0, n)][1:-1] + [(.105, .10), (.105, 0)]; A = [[bm.verts.new((x, y, 1.015 + z)) for x, z in P] for y in (-.33, .20)]; k = len(P); [bm.faces.new((A[0][j], A[0][(j + 1) % k], A[1][(j + 1) % k], A[1][j])) for j in range(k)]; bm.faces.new(A[0][::-1]); bm.faces.new(A[1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); g.add(bm, m, .004); g.box(0, -.345, 1.10, .05, .02, .035, m, .004); g.box(.118, .02, 1.10, .008, .025, .17, paint('flag', '#a3352a', dirt=.4), 0); g.box(.118, -.015, 1.24, .008, .09, .045, paint('flag', '#a3352a', dirt=.4), 0); im = Image.new('RGB', (120, 40), '#9da2a2'); ImageDraw.Draw(im).text((60, 20), '1427', fill='#1c1c1c', font=FNT(30), anchor='mm'); [g.panel(sx * .1065, -.08, 1.075, .14, .05, paint('no', '#ffffff', img=im, dirt=.4, edge=0), rot=sx * pi / 2) for sx in (-1, 1)]; return g
def sun(c1, c2, name): # a parasol: eight panels of canvas, a little slack between the ribs
    def f():
        g = Gear(); a = paint('alu', '#b9bcbc', '#8d8f8f', .05, .4, .4); W = [paint('cloth%s%d' % (name, i), c, dirt=.42, edge=0, rough=.9, cast=.25, var=.10) for i, c in enumerate((c1, c2))]; g.lathe(0, 0, 0, [(.021, 0), (.021, 1.32), (.017, 1.33), (.017, 2.46), (.03, 2.47), (.03, 2.50), (.012, 2.56), (0, 2.57)], a, 7)
        for k in range(8):
            t0, t1 = k * pi / 4, (k + 1) * pi / 4; V, F = [], []; rr = [(.03, 2.48), (.55, 2.36), (1.08, 2.14), (1.55, 1.86)]
            for r, z in rr:
                for j in range(3): t = t0 + (t1 - t0) * j / 2; s_ = 1 if j == 1 else 0; q = r * (math.cos(pi / 8) if s_ else 1); V.append((q * math.cos(t), q * math.sin(t), z - .045 * s_ * r))
            for i in range(3):
                for j in range(2): b = i * 3 + j; F.append((b, b + 1, b + 4, b + 3))
            n0 = len(V); V += [(x * 1.012, y * 1.012, z - (.17 if j != 1 else .13)) for j, (x, y, z) in enumerate(V[9:12])]; F += [(9, 10, n0 + 1, n0), (10, 11, n0 + 2, n0 + 1)]; g.mesh(V, F, W[k % 2], sol=.006); g.tube([(.03 * math.cos(t0), .03 * math.sin(t0), 2.44), (1.05 * math.cos(t0), 1.05 * math.sin(t0), 2.10)], .006, a, 4, cap=False); g.tube([(.03 * math.cos(t0), .03 * math.sin(t0), 1.85), (.62 * math.cos(t0), .62 * math.sin(t0), 2.28)], .005, a, 4, cap=False)
        return g
    return f
def lounger():
    g = Gear(); w = paint('teak', '#a58c70', '#c9b79c', 0, .5, .8, .5, cast=.5, var=.22); f = paint('mesh', '#cfc6b2', dirt=.35, edge=0, rough=.9, cast=.35); [g.box(s * .31, .18, .24, .045, 1.32, .07, w, .006) for s in (-1, 1)]; [g.box(s * .31, y, 0, .05, .055, .27, w, .006) for s in (-1, 1) for y in (-.42, .78)]; [g.box(0, y, .255, .60, .055, .025, w, .003) for y in np.linspace(-.42, .80, 13)]; [g.box(s * .29, -.80, .27, .035, .74, .05, w, .004, rot=(-.62, 0, 0)) for s in (-1, 1)] if 0 else None
    R = mathutils.Matrix.Translation((0, .84, .285)) @ mathutils.Euler((.62, 0, 0)).to_matrix().to_4x4()
    for s in (-1, 1): o = g.box(s * .29, .35, 0, .04, .72, .035, w, .004); o.data.transform(R)
    for y in np.linspace(.04, .68, 8): o = g.box(0, y, .01, .56, .055, .022, w, .003); o.data.transform(R)
    g.box(0, .19, .285, .55, 1.26, .05, f, .02); o = g.box(0, .36, .035, .55, .70, .05, f, .02); o.data.transform(R); o = g.box(0, .60, .08, .46, .18, .055, f, .025); o.data.transform(R); [g.lathe(s * .345, -.42, .09, [(0, 0)], w, 3) if 0 else None for s in (-1, 1)]; return g
def vent():
    g = Gear(); p = paint('galv', '#8f9494', '#b9bdbd', .3, .6, .5); g.box(0, 0, 0, .62, .62, .16, p, .01); g.lathe(0, 0, .16, [(.20, 0), (.20, .30), (.33, .30), (.36, .34), (.34, .40), (.20, .50), (0, .53)], p, 14); return g
def duct():
    g = Gear(); p = paint('galv', '#8f9494', '#b9bdbd', .3, .6, .5); g.box(0, 0, .25, 2.6, .55, .5, p, .012); [g.box(x, 0, .235, .035, .585, .53, p, .004) for x in (-1.3, -.65, 0, .65, 1.3)]; [g.box(x, 0, 0, .06, .4, .25, p, .004) for x in (-1.0, 1.0)]; g.box(1.48, 0, 0, .55, .6, .78, p, .012); g.box(1.78, 0, .1, .06, .48, .42, paint('dgl', '#15191c', dirt=.2, rough=.2), 0); return g
def tank():
    g = Gear(); w = paint('stave', '#7c5f45', '#a58a6c', 0, .75, .9, .4, cast=.6, var=.3); d = paint('rusty', '#5a4a40', '#8a7a70', .8, .6, .7); r = paint('tankroof', '#5d6163', '#8f9496', .5, .6, .6); [g.box(sx * .85, sy * .85, 0, .12, .12, 1.7, d, .008) for sx in (-1, 1) for sy in (-1, 1)]; [g.tube([(sx * .85, sy * .85, .2), (sx * .85, -sy * .85, 1.55)], .022, d, 5) for sx in (-1, 1) for sy in (-1, 1)]; [g.tube([(sx * .85, sy * .85, .2), (-sx * .85, sy * .85, 1.55)], .022, d, 5) for sx in (-1, 1) for sy in (-1, 1)]; g.box(0, 0, 1.68, 2.3, 2.3, .10, d, .008); [g.box(1.16 * math.cos(a), 1.16 * math.sin(a), 1.78, .05, .305, 2.3, w, .008, rot=(0, 0, a)) for a in np.linspace(0, 2 * pi, 24, endpoint=False)]; [g.lathe(0, 0, 1.78 + h, [(1.197, 0), (1.197, .035)], d, 24, cap=False) for h in (.15, .65, 1.2, 1.8, 2.15)]; g.lathe(0, 0, 4.06, [(1.32, 0), (1.30, .03), (.06, .72), (.06, .82), (0, .84)], r, 18); return g
GEAR = {  # name: builder, sheet cell
    'lamp': (lamp, 256), 'signal': (signal, 256), 'bin': (bin_, 256), 'news': (news, 256), 'meter': (meter, 128), 'cone': (cone, 128), 'dumpster': (dumpster, 256), 'bollard': (bollard, 128), 'mailbox': (mailbox, 128),
    'sun1': (sun('#c9654a', '#e6ddc9', 'a'), 128), 'sun2': (sun('#2f6d78', '#e6ddc9', 'b'), 128), 'sun3': (sun('#d8c48c', '#e9e2d0', 'c'), 128), 'lounger': (lounger, 128), 'vent': (vent, 128), 'duct': (duct, 128), 'tank': (tank, 256)}
def bake(name, n): # -> mesh with its own unwrap, colour, normal + roughness pictures (n x n)
    MC.clear(); reset(); f, _ = GEAR[name]; o = f().join(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free(); me = o.data; me.shade_smooth() if hasattr(me, 'shade_smooth') else None; me.set_sharp_from_angle(angle=.62); B = me.uv_layers.new(name='B'); me.uv_layers.active = B; bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=1.6 / n, area_weight=.0, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    S = 2; img = bpy.data.images.new('bk', n * S, n * S, float_buffer=True); s = bpy.context.scene; s.cycles.samples = 7; s.cycles.max_bounces = 0; s.render.bake.margin = 6; s.render.bake.use_selected_to_active = False
    for m in me.materials: t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = img; m.node_tree.nodes.active = t
    def go(ty):
        s.cycles.samples = {'DIFFUSE': 7, 'AO': 10, 'ROUGHNESS': 3, 'NORMAL': 2}[ty]; bpy.ops.object.bake(type=ty); a = np.array(img.pixels[:], np.float32).reshape(n * S, n * S, 4)[::-1]; return a.reshape(n, S, n, S, 4).mean((1, 3))
    s.render.bake.use_pass_direct = s.render.bake.use_pass_indirect = False; s.render.bake.use_pass_color = True; img.colorspace_settings.name = 'Non-Color'; col = go('DIFFUSE'); s.world.light_settings.distance = .5; ao = go('AO'); ro = go('ROUGHNESS'); nr = go('NORMAL'); c = srgb(np.clip(col[..., :3] * (.35 + .65 * ao[..., :1] ** .8), 0, 1)); N = np.concatenate([nr[..., :2], ro[..., :1]], -1); u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); return o, u8(c), u8(N)
if __name__ == '__main__':
    ims = []
    for k in sys.argv[1:]:
        o, c, N = bake(k, GEAR[k][1]); Image.fromarray(c).save(f'{paths.TMP}gear_{k}_c.png'); me = o.data; print(k, len(me.polygons), 'tris', flush=True); m = bpy.data.materials.new('v'); m.use_nodes = True; T = m.node_tree; t = T.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{paths.TMP}gear_{k}_c.png'); u = T.nodes.new('ShaderNodeUVMap'); u.uv_map = 'B'; T.links.new(u.outputs[0], t.inputs[0]); T.links.new(t.outputs[0], T.nodes['Principled BSDF'].inputs['Base Color']); me.materials.clear(); me.materials.append(m); P = np.array([(o.matrix_world @ v.co)[:] for v in me.vertices]); lo, hi = P.min(0), P.max(0); s = bpy.context.scene; s.world.use_nodes = True; s.world.node_tree.nodes['Background'].inputs[0].default_value = (.55, .68, .85, 1); s.world.node_tree.nodes['Background'].inputs[1].default_value = .8; l = bpy.data.lights.new('s', 'SUN'); l.energy = 3.2; l.angle = .02; q = bpy.data.objects.new('s', l); q.rotation_euler = (.8, .1, -.5); s.collection.objects.link(q)
        for v in ([(-.5, -1, .35)] if k not in ('lamp', 'signal') else [(-.5, -1, .25), (.2, -1, -.35)]):
            z = 1. if k not in ('lamp', 'signal') else .42; c3 = (lo + hi) / 2 if z == 1 else np.array([(lo[0] if k == 'signal' else 0) * .75, -1.0 if k == 'lamp' else 0, hi[2] - .8]); w = np.linalg.norm(hi - lo) * .8 * z; cam(c3, v, w, w); s.cycles.max_bounces = 3; s.cycles.samples = 40; s.render.resolution_x = s.render.resolution_y = 480; s.render.film_transparent = False; s.view_settings.view_transform = 'Standard'; s.render.image_settings.file_format = 'PNG'; s.render.filepath = f'{paths.TMP}gear_{k}{len(ims)}.png'; bpy.ops.render.render(write_still=True); ims.append(Image.open(s.render.filepath).convert('RGB'))
    C = 5; S = Image.new('RGB', (C * 480, (len(ims) + C - 1) // C * 480)); [S.paste(m, (i % C * 480, i // C * 480)) for i, m in enumerate(ims)]; S.save(paths.TMP + 'gear.jpg', quality=88)
