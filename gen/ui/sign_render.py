# The sign as a thing: a sheet of steel with a real hole and a real dent, four bolts, evening light. usage: python3 sign_render.py <folder> <out.png> [width] [samples] [turn] [roll]
import sys, json, math, numpy as np, bpy
D = sys.argv[1].rstrip('/') + '/'; OUT = sys.argv[2]; RW = int(sys.argv[3]) if len(sys.argv) > 3 else 1000; SP = int(sys.argv[4]) if len(sys.argv) > 4 else 32; TURN = float(sys.argv[5]) if len(sys.argv) > 5 else 11; ROLL = float(sys.argv[6]) if len(sys.argv) > 6 else -2.2
J = json.load(open(D + 'holes.json')); W, H = J['W'], J['H']; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SP
try: S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception as e: print('no denoiser', e); S.cycles.use_denoising = False
# ---- the sheet: a grid whose points slide onto the outline, so that corners and holes are smooth
NX, NY = 880, 430; gx, gy = np.meshgrid(np.linspace(0, W, NX + 1), np.linspace(0, H, NY + 1)); RC = 62
def sdf(x, y):
    qx, qy = np.abs(x - W / 2) - W / 2 + RC, np.abs(y - H / 2) - H / 2 + RC; d = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - RC
    for (hx, hy, r, *_), e in zip(J['holes'], J['edge']): t = (np.arctan2(y - hy, x - hx) % math.tau) / math.tau * 720; e = np.array(e + e[:1]); d = np.maximum(d, r * np.interp(t, np.arange(721), e) - np.hypot(x - hx, y - hy))
    return d
cell = W / NX; x, y = gx.copy(), gy.copy()
for _ in range(5): d = sdf(x, y); e = .5; nx, ny = (sdf(x + e, y) - sdf(x - e, y)) / (2 * e), (sdf(x, y + e) - sdf(x, y - e)) / (2 * e); n = np.hypot(nx, ny) + 1e-6; k = (np.abs(d) < cell * .75) | (np.abs(sdf(gx, gy)) < cell * .75); x = np.where(k, x - d * nx / n, x); y = np.where(k, y - d * ny / n, y)
c = sdf((x[:-1, :-1] + x[1:, 1:]) / 2, (y[:-1, :-1] + y[1:, 1:]) / 2) < 0; inn = sdf(x, y) < .8; keep = c & inn[:-1, :-1] & inn[1:, 1:] & inn[1:, :-1] & inn[:-1, 1:]
z = np.zeros_like(x)
for (hx, hy, r, dep, s) in J['holes']: d = np.hypot(x - hx, y - hy); th = np.arctan2(y - hy, x - hx); q = np.maximum(d - r, 0) / r; z += dep * 1000 * (np.exp(-(q / .62) ** 1.25) * (1 + .22 * np.sin(th * 5 + s) + .12 * np.sin(th * 9 + 2)) + .28 * np.exp(-(q / 2.6) ** 2))
u, v = (x - W / 2) / 1000, (H / 2 - y) / 1000; z += 1000 * (.022 * np.sin(u * 1.9 + .6) * np.cos(v * 1.4) + .010 * np.sin(u * 5.1 + v * 3.3) + .16 * np.maximum(0, (u - v) / 1.55 - 1.02) ** 2 * 8 + .05 * np.maximum(0, (-u + v) / 1.6 - 1.05) * 1.6)
ids = -np.ones(x.shape, int); used = np.zeros(x.shape, bool); used[:-1, :-1] |= keep; used[1:, 1:] |= keep; used[1:, :-1] |= keep; used[:-1, 1:] |= keep; ids[used] = np.arange(used.sum()); V = np.stack([u[used], z[used] / 1000, v[used]], -1); jy, ix = np.nonzero(keep); Fc = np.stack([ids[jy, ix], ids[jy + 1, ix], ids[jy + 1, ix + 1], ids[jy, ix + 1]], -1)
me = bpy.data.meshes.new('plate'); me.from_pydata(V.tolist(), [], Fc.tolist()); uv = me.uv_layers.new(name='uv'); li = np.zeros(len(me.loops), int); me.loops.foreach_get('vertex_index', li); UV = np.stack([x[used] / W, 1 - y[used] / H], -1)[li]; uv.data.foreach_set('uv', UV.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool)); me.update(); ob = bpy.data.objects.new('plate', me); S.collection.objects.link(ob); so = ob.modifiers.new('thick', 'SOLIDIFY'); so.thickness = .013; so.offset = 1 if me.polygons[0].normal.y > 0 else -1; so.use_even_offset = False
root = bpy.data.objects.new('root', None); S.collection.objects.link(root); ob.parent = root
def mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; return m, m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes['Principled BSDF']
m, N, L, B = mat('enamel')
def tex(f, raw): t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(D + f + '.png'); t.interpolation = 'Cubic'; t.image.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; return t
co, ro, mt, bu = tex('col', 0), tex('rough', 1), tex('metal', 1), tex('bump', 1); L.new(co.outputs[0], B.inputs['Base Color']); L.new(ro.outputs[0], B.inputs['Roughness']); L.new(mt.outputs[0], B.inputs['Metallic']); b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .85; b.inputs['Distance'].default_value = .010; L.new(bu.outputs[0], b.inputs['Height']); L.new(b.outputs[0], B.inputs['Normal']); me.materials.append(m)
# bolts
m2, N2, L2, B2 = mat('bolt'); B2.inputs['Metallic'].default_value = .85; nz = N2.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 34; nz.inputs['Detail'].default_value = 6; cr = N2.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .44; cr.color_ramp.elements[0].color = (.30, .29, .275, 1); cr.color_ramp.elements[1].position = .60; cr.color_ramp.elements[1].color = (.17, .058, .018, 1); L2.new(nz.outputs[0], cr.inputs[0]); L2.new(cr.outputs[0], B2.inputs['Base Color']); B2.inputs['Roughness'].default_value = .5
for i, (bx, by) in enumerate(J['bolts']):
    px, pz = (bx - W / 2) / 1000, (H / 2 - by) / 1000; j = np.argmin(np.hypot(V[:, 0] - px, V[:, 2] - pz)); d0 = V[j, 1]
    for r, h, n, dy in ((.050, .012, 48, 0), (.034, .030, 6, .012)): bpy.ops.mesh.primitive_cylinder_add(vertices=n, radius=r, depth=h, location=(px, d0 - .002 - dy - h / 2, pz), rotation=(math.pi / 2, 0, .3 + i * .7)); o = bpy.context.object; o.data.materials.append(m2); o.parent = root; bv = o.modifiers.new('b', 'BEVEL'); bv.width = .0045; bv.segments = 3
root.rotation_euler = (math.radians(-3), math.radians(ROLL), math.radians(TURN))
# ---- evening: a warm low sun from the right, a sky that goes from peach to blue
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; N3, L3 = w.node_tree.nodes, w.node_tree.links; tc = N3.new('ShaderNodeTexCoord'); sp = N3.new('ShaderNodeSeparateXYZ'); rp = N3.new('ShaderNodeValToRGB'); mp = N3.new('ShaderNodeMapRange'); mp.inputs[1].default_value = -.35; mp.inputs[2].default_value = 1; L3.new(tc.outputs['Generated'], sp.inputs[0]); L3.new(sp.outputs[2], mp.inputs[0]); L3.new(mp.outputs[0], rp.inputs[0]); E = rp.color_ramp.elements; E[0].position = 0; E[0].color = (.045, .035, .04, 1); E[1].position = 1; E[1].color = (.13, .17, .36, 1)
for q, k in ((.24, (.10, .07, .07, 1)), (.27, (1.0, .52, .28, 1)), (.42, (.74, .42, .38, 1)), (.66, (.27, .27, .46, 1))): e = E.new(q); e.color = k
L3.new(rp.outputs[0], N3['Background'].inputs[0]); N3['Background'].inputs[1].default_value = .90
def sun(rx, rz, col, st, ang): l = bpy.data.lights.new('s', 'SUN'); l.color = col; l.energy = st; l.angle = math.radians(ang); o = bpy.data.objects.new('s', l); o.rotation_euler = (math.radians(rx), 0, math.radians(rz)); S.collection.objects.link(o)
sun(56, 44, (1, .82, .62), 2.95, 3); sun(80, -62, (.45, .72, 1), .55, 12)
cam = bpy.data.cameras.new('c'); cam.lens = 58; co_ = bpy.data.objects.new('c', cam); S.collection.objects.link(co_); S.camera = co_; asp = 2.02; co_.location = (.03, -5.86, -.12); co_.rotation_euler = (math.radians(91), 0, 0)
S.render.resolution_x = RW; S.render.resolution_y = round(RW / asp); S.render.film_transparent = True; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; S.view_settings.view_transform = 'Standard'; S.view_settings.look = 'None'; S.render.filepath = OUT; S.render.threads_mode = 'FIXED'; S.render.threads = 2; bpy.ops.render.render(write_still=True); print('done', OUT)
