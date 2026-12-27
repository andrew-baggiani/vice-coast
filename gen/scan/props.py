"""Scanned street furniture -> one geometry file and two shared sheets (colour, and normal+roughness). usage: python3 props.py [name ...]"""
import sys, json, time, re, base64; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import paths
from common import *; from PIL import Image; import bmesh
OUT = paths.OUT; M = 'polyhaven-models-'
F, I, C, A, L, V, N, N5, O, E = [M + q for q in ('furniture', 'industrial-and-infrastructure', 'containers-and-storage', 'architecture', 'lighting', 'vehicles-and-transport', 'nature', 'nature-5', 'office-and-stationery', 'electronics-and-appliances')]
g = lambda r, n: f'{r}/{n}/1k/{n}_1k.gltf'
BENCH = 'arm_rest_01 arm_rest_02 back_support_l back_support_r crossbar legs_double legs_single seat seat_back suspended_support_01'.split()
P = {  # name: (file, triangles, sheet cell size, options)
    'hydrant': (g(I, 'fire_hydrant'), 620, 256, dict(only=['fire_hydrant', 'fire_hydrant_cap_01', 'fire_hydrant_cap_02', 'fire_hydrant_cap_03'])), 'oldlamp': (g(L, 'street_lamp_01'), 900, 256, {}), 'ubox': (g(I, 'utility_box_01'), 420, 256, {}), 'ubox2': (g(I, 'utility_box_02'), 420, 256, {}),
    'ac': (g(I, 'exterior_aircon_unit'), 620, 256, dict(only=['exterior_aircon_unit'])), 'ac2': (g(I, 'exterior_aircon_unit'), 620, 256, dict(only=['exterior_aircon_unit_rusted'])),
    'barrier': (g(I, 'concrete_road_barrier'), 420, 256, {}), 'barrier2': (g(I, 'concrete_road_barrier_02'), 420, 256, {}), 'can': (g(C, 'metal_trash_can'), 560, 256, dict(only=['metal_trash_can', 'metal_trash_can_handle_left', 'metal_trash_can_handle_right', 'metal_trash_can_lid'], lid=1)), 'bag': (g(C, 'trashbag'), 420, 256, {}),
    'carton': (g(C, 'cardboard_box_01'), 220, 256, {}), 'crate1': (g(C, 'plastic_crate_01'), 460, 256, {}), 'crate2': (g(C, 'plastic_crate_02'), 460, 256, {}), 'wcrate': (g(C, 'wooden_crate_01'), 420, 256, {}),
    'barrel': (g(C, 'barrel_03'), 360, 256, {}), 'barrel1': (g(C, 'Barrel_01'), 360, 256, {}), 'planter': (g(C, 'planter_box_02'), 420, 256, {}), 'seat': (g(F, 'modular_street_seating'), 1000, 256, dict(only=BENCH)),
    'table': (g(F, 'outdoor_table_chair_set_01'), 1000, 256, {}), 'mono': (g(F, 'plastic_monobloc_chair_01'), 520, 128, {}), 'picnic': (g(F, 'wooden_picnic_table'), 900, 256, {}), 'aboard': (g(O, 'standing_chalkboard_01'), 520, 256, {}),
    'covered': (g(V, 'covered_car'), 2400, 512, {}), 'tyre': (g(V, 'old_tyre'), 420, 128, {}), 'buoy': (g(V, 'lifebuoy'), 420, 128, {}), 'gen': (g(I, 'portable_generator'), 1100, 256, {}),
    'pot1': (g(N5, 'potted_plant_01'), 620, 256, {}), 'pot2': (g(N5, 'potted_plant_02'), 620, 256, {}), 'fernA': (g(N, 'fern_02'), 700, 256, dict(only=['fern_02_b'])), 'fernB': (g(N, 'fern_02'), 700, 256, dict(only=['fern_02_c'])),
    'anth': (g(N, 'anthurium_botany_01'), 1300, 256, dict(only=['anthurium_botany_01_a'])), 'anth2': (g(N, 'anthurium_botany_01'), 1000, 256, dict(only=['anthurium_botany_01_c'])), 'boom': (g(E, 'boombox'), 640, 256, {}),
    'seclight': (g(L, 'security_light'), 420, 128, {}), 'walllamp': (g(L, 'industrial_wall_lamp'), 300, 128, {}), 'camera': (g(I, 'security_camera_01'), 380, 128, {}), 'wet': (g(I, 'WetFloorSign_01'), 200, 128, {}), 'manhole': (g(I, 'water_manhole_cover'), 220, 256, {}),
    'log': (g(N, 'dead_tree_trunk_02'), 700, 256, {}), 'rock': (g(N, 'boulder_01'), 380, 256, {}), 'rocks': (g(N, 'coast_rocks_05'), 1400, 512, {}),
    'shut1': (g(A, 'rollershutter_window_01'), 560, 256, dict(only=['rollershutter_window_01'])), 'shut2': (g(A, 'rollershutter_window_01'), 560, 256, dict(only=['rollershutter_window_01_graffiti'])), 'shut3': (g(A, 'rollershutter_door'), 560, 256, dict(only=['rollershutter_door'])), 'shut4': (g(A, 'rollershutter_door'), 560, 256, dict(only=['rollershutter_door_graffiti'])),
}
SZ = 2048; cells = {}; sheet = np.zeros((SZ, SZ, 3), np.uint8); nsheet = np.zeros((SZ, SZ, 3), np.uint8); nsheet[:] = (128, 128, 200); free = []
class Pack:  # quad-tree of square cells
    def __init__(s): s.f = {SZ: [(0, 0)]}
    def get(s, n):
        k = n
        while k <= SZ and not s.f.get(k): k *= 2
        if k > SZ: raise SystemExit('sheet is full')
        x, y = s.f[k].pop(0)
        while k > n: k //= 2; s.f.setdefault(k, []).extend([(x + k, y), (x, y + k), (x + k, y + k)])
        return x, y
def img_of(sock):
    for l in sock.links:
        n = l.from_node; seen = [n]
        while seen:
            q = seen.pop()
            if q.type == 'TEX_IMAGE': return q.image
            for i in q.inputs: seen += [k.from_node for k in i.links]
def px(im, n): return np.asarray(Image.open(bpy.path.abspath(im.filepath)).convert('RGB').resize((n, n), Image.LANCZOS))
def put(dst, a, x, y, n, b=4): # shrink a little and stretch the rim outwards, so neighbours never bleed in
    q = np.asarray(Image.fromarray(a).resize((n - 2 * b, n - 2 * b), Image.LANCZOS)); dst[y:y + n, x:x + n] = np.pad(q, ((b, b), (b, b), (0, 0)), mode='edge')
TINT = None # (colour, strength): re-dye dark leather or stained wood; the pattern of light and dark stays
def dye(col):
    if not TINT: return col
    a = lin(col / 255.); l = (a @ [.2126, .7152, .0722])[..., None]; m = max(float(np.percentile(l, 70)), .002); t = lin(np.array([int(TINT[0][i:i + 2], 16) for i in (1, 3, 5)]) / 255.); return (np.clip(srgb(a * (1 - TINT[1]) + np.clip(l / m, 0, 2.2) ** .75 * t * TINT[1]), 0, 1) * 255).astype('u1')
def cell(mat, n, pack):
    k = mat.name.split('.')[0]
    if k in cells: return cells[k]
    B = next((x for x in mat.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'), None); c = img_of(B.inputs['Base Color']) if B else None; kind = 2 if 'glass' in k else 1 if 'bulb' in k else 0
    if c is None: n = 32; col = np.full((n, n, 3), 210 if kind else 90, np.uint8); nr = np.full((n, n, 3), (128, 128, 90), np.uint8)
    else:
        col = px(c, n * 2); arm = img_of(B.inputs['Roughness']); nm = img_of(B.inputs['Normal']); ar = px(arm, n * 2) if arm else None; nr = np.full(col.shape, (128, 128, 200), np.uint8)
        if ar is not None:
            if ar[..., 0].mean() > 60: col = (np.clip(srgb(lin(col / 255.) * ((ar[..., :1] / 255.) ** .7)), 0, 1) * 255).astype('u1') # an empty channel is not shade
            else: print('   no shade layer in', k)
            nr[..., 2] = ar[..., 1]
        if nm: nr[..., :2] = px(nm, n * 2)[..., :2]
    if c is not None: col = dye(col)
    x, y = pack.get(n); b = 4 if n > 64 else 2; put(sheet, col, x, y, n, b); put(nsheet, nr, x, y, n, b); cells[k] = (x + b, y + b, n - 2 * b, kind); return cells[k]
def convert(name, pack):
    global TINT; f, tris, n, o = P[name]; TINT = o.get('tint'); reset(); L = [q for q in load(Z + f) if q.type == 'MESH' and (not o.get('only') or q.name.split('.')[0] in o['only'])]
    if not L: raise SystemExit(name + ': nothing left of ' + str(o))
    total = sum(len(q.data.polygons) for q in L)
    if o.get('lid'):
        for q in L:
            if q.name == 'metal_trash_can_lid': b_ = next(x for x in L if x.name == 'metal_trash_can'); q.rotation_mode = 'XYZ'; q.rotation_euler = (0, 0, 0); q.location = (b_.location.x, b_.location.y, .86); bpy.context.view_layer.update()
    for q in L: q.data = q.data.copy(); q.data.transform(q.matrix_world); q.matrix_world = mathutils.Matrix()
    bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in L]; bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    ob = L[0]; bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004)
    if o.get('cut'): pass
    bm.to_mesh(ob.data); bm.free(); r = tris / max(1, sum(len(p.vertices) - 2 for p in ob.data.polygons))
    if ob.data.shape_keys: ob.shape_key_clear()
    if r < 1: md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = r; bpy.ops.object.modifier_apply(modifier='d')
    me = ob.data; me.shade_smooth() if hasattr(me, 'shade_smooth') else None; me.set_sharp_from_angle(angle=.7); me.calc_loop_triangles(); T = me.loop_triangles; cn = np.array([c.vector[:] for c in me.corner_normals]); co = np.array([v.co[:] for v in me.vertices]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2)
    ar = np.bincount([t.material_index for t in T], [t.area for t in T], len(me.materials)); big = ar.max() * .35 if o.get('share') else 0; mc = [cell(m, n if a_ >= big else n // 2, pack) for m, a_ in zip(me.materials, ar)]; lo, hi = co.min(0), co.max(0); base = np.array([(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) if not o.get('raw') else np.zeros(3); seen, X, Y, W, K, Ix = {}, [], [], [], [], []; wrap = 0
    for t in T:
        x, y, s, kd = mc[t.material_index]; u = uv[list(t.loops)]; sh = np.floor(u.mean(0)); u = u - sh; wrap += (u.min() < -.02 or u.max() > 1.02); u = np.clip(u, 0, 1)
        for q in range(3):
            v = t.vertices[q]; nn = cn[t.loops[q]]; nn = nn if np.linalg.norm(nn) > .5 else np.array(t.normal); key = (v, *np.round(nn, 2), *np.round(u[q], 3), kd)
            if key not in seen: p = co[v] - base; seen[key] = len(X); X.append((p[0], p[2], -p[1])); Y.append((nn[0], nn[2], -nn[1])); W.append(((x + u[q][0] * s) / SZ, (y + (1 - u[q][1]) * s) / SZ)); K.append(kd)
            Ix.append(seen[key])
    X = np.array(X, np.float32); a, b = X.min(0), X.max(0); enc = lambda z: base64.b64encode(z.tobytes()).decode(); print(f'{name:9s} {total:7d} -> {len(T):5d} tris {len(X):5d} verts, size {np.round(b - a, 2)}' + (f'  {wrap} triangles tiled' if wrap else ''), flush=True)
    return dict(n=len(X), lo=[round(float(v), 4) for v in a], hi=[round(float(v), 4) for v in b], pos=enc(np.round((X - a) / np.maximum(b - a, 1e-6) * 65535).astype('<u2')), nor=enc(np.round(np.array(Y) * 127).astype('i1')), uv=enc(np.round(np.clip(W, 0, 1) * np.float64(65535)).astype('<u2')), k=enc(np.array(K, 'u1')), idx=enc(np.array(Ix, '<u2')))
def made(name, pack): # furniture modelled by gear.py: one cell of its own
    import gear, pickle; n = gear.GEAR[name][1]; pk = OUT + 'gear/' + name + '.pkl'; x, y = pack.get(n)
    if os.path.exists(pk) and os.path.getmtime(pk) > os.path.getmtime(paths.HERE + 'gear.py'):
        c, nr, d, W = pickle.load(open(pk, 'rb')); sheet[y:y + n, x:x + n] = c; nsheet[y:y + n, x:x + n] = nr; d['uv'] = base64.b64encode(np.round(np.clip((np.array(W) * n + (x, y)) / SZ, 0, 1) * 65535).astype('<u2').tobytes()).decode(); print(name, 'kept', flush=True); return d
    ob, c, nr = gear.bake(name, n); b = 0; sheet[y:y + n, x:x + n] = c; nsheet[y:y + n, x:x + n] = nr; me = ob.data; me.calc_loop_triangles(); T = me.loop_triangles; cn = np.array([q.vector[:] for q in me.corner_normals]); co = np.array([v.co[:] for v in me.vertices]); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['B'].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2); kd_ = [1 if m.name.startswith('bulb') else 0 for m in me.materials]; seen, X, Y, W, K, Ix = {}, [], [], [], [], []
    for t in T:
        for q in range(3):
            v = t.vertices[q]; nn = cn[t.loops[q]]; nn = nn if np.linalg.norm(nn) > .5 else np.array(t.normal); u = uv[t.loops[q]]; kd = kd_[t.material_index]; key = (v, *np.round(nn, 2), *np.round(u, 3), kd)
            if key not in seen: p = co[v]; seen[key] = len(X); X.append((p[0], p[2], -p[1])); Y.append((nn[0], nn[2], -nn[1])); W.append(((x + u[0] * n) / SZ, (y + (1 - u[1]) * n) / SZ)); K.append(kd)
            Ix.append(seen[key])
    X = np.array(X, np.float32); a, b = X.min(0), X.max(0); enc = lambda z: base64.b64encode(z.tobytes()).decode(); print(f'{name:9s} made -> {len(T):5d} tris {len(X):5d} verts, size {np.round(b - a, 2)}', flush=True)
    d = dict(n=len(X), lo=[round(float(v), 4) for v in a], hi=[round(float(v), 4) for v in b], pos=enc(np.round((X - a) / np.maximum(b - a, 1e-6) * 65535).astype('<u2')), nor=enc(np.round(np.array(Y) * 127).astype('i1')), uv=enc(np.round(np.clip(W, 0, 1) * np.float64(65535)).astype('<u2')), k=enc(np.array(K, 'u1')), idx=enc(np.array(Ix, '<u2'))); os.makedirs(OUT + 'gear', exist_ok=True); pickle.dump((c, nr, d, (np.array(W) * SZ - (x, y)) / n), open(pk, 'wb')); return d
if __name__ == '__main__':
    from gear import GEAR; SKIP = set('boom gen camera seclight wet manhole mono barrel1 oldlamp crate1'.split()) # converted once, not used in the game yet: left out to keep the sheet small
    want = sys.argv[1:] or [k for k in [*P, *GEAR] if k not in SKIP]; pack = Pack(); D = {}; sz = lambda k: P[k][2] if k in P else GEAR[k][1]
    for k in sorted(want, key=lambda k: -sz(k)):
        try: D[k] = convert(k, pack) if k in P else made(k, pack)
        except SystemExit as e: print(k, e)
    json.dump(D, open(OUT + 'props.json', 'w')); Image.fromarray(sheet).save(OUT + 'props_c.png'); Image.fromarray(nsheet).save(OUT + 'props_n.png'); print('free cells', {k: len(v) for k, v in pack.f.items() if v}); print(len(D), 'props', sum(len(v['idx']) for v in D.values()) // 1024, 'KB of index')
