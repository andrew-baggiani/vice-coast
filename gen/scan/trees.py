"""Scanned tree -> game tree. usage: python3 trees.py <key> ...
near: trunk and limbs simplified from the scan with their bark baked, plus cards carrying sprays of the scan's own leaves, placed where its leaves are
far : pictures of the whole tree from 8 sides
out : $OUT/<key>.json (geometry), <key>_c.png colour, <key>_m.png cut-out, <key>_fc.png / _fm.png far pictures"""
import sys, json, time; sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__))); import paths
from common import *; from PIL import Image; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.cluster.vq import kmeans2; from scipy.ndimage import distance_transform_edt, gaussian_filter
import bmesh
OUT = paths.OUT; os.makedirs(OUT, exist_ok=True)
N2, N3, N5 = 'polyhaven-models-nature-2/', 'polyhaven-models-nature-3/', 'polyhaven-models-nature-5/'
SPEC = {  # file, clusters, card scale, limb triangles, spray radius (m), leaf materials
    'broad': dict(f=N3 + 'jacaranda_tree/1k/jacaranda_tree_1k.gltf', K=84, tris=1500, r=2.0, cards=2, limb=.045),
    'isle': dict(f=N2 + 'island_tree_01/1k/island_tree_01_1k.gltf', K=54, tris=1100, r=.62, cards=2, limb=.012),
    'gnarl': dict(f=N2 + 'island_tree_02/1k/island_tree_02_1k.gltf', K=50, tris=1000, r=.55, cards=2, limb=.012),
    'slim': dict(f=N5 + 'tree_small_02/1k/tree_small_02_1k.gltf', K=56, tris=800, r=.52, cards=2, limb=.010),
}
T = 512
def arrays(o):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); M = np.array(o.matrix_world, np.float32); V = V @ M[:3, :3].T + M[:3, 3]
    t = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); l = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', l); m = np.empty(n, np.int32); me.loop_triangles.foreach_get('material_index', m); U = []
    for y in me.uv_layers: uv = np.empty(len(me.loops) * 2, np.float32); y.uv.foreach_get('vector', uv); U.append(uv.reshape(-1, 2)[l].reshape(-1, 3, 2))
    global UVN, COL; UVN = [y.name for y in me.uv_layers]; COL = []
    for y in me.color_attributes:
        c = np.empty(len(y.data) * 4, np.float32); y.data.foreach_get('color', c); c = c.reshape(-1, 4); COL.append((y.name, c[t] if y.domain == 'POINT' else c[l])); print('tint layer', y.name, c.min(0), c.max(0))
    COL = [(n_, c.reshape(-1, 3, 4)) for n_, c in COL]; return V, t.reshape(-1, 3), np.stack(U, 2), m, list(me.materials)
def build(name, V, t, uv, mat, pick=None):
    u, inv = np.unique(t, return_inverse=True); me = bpy.data.meshes.new(name); me.vertices.add(len(u)); me.vertices.foreach_set('co', V[u].ravel()); k = len(t); me.loops.add(k * 3); me.loops.foreach_set('vertex_index', inv.ravel().astype(np.int32)); me.polygons.add(k); me.polygons.foreach_set('loop_start', np.arange(0, k * 3, 3, dtype=np.int32)); [me.uv_layers.new(name=n_).uv.foreach_set('vector', uv[:, :, k_].ravel()) for k_, n_ in enumerate(UVN)]; me.materials.append(mat)
    for n_, c in COL: y = me.color_attributes.new(n_, 'FLOAT_COLOR', 'CORNER'); y.data.foreach_set('color', (c[pick] if pick is not None else np.ones((k, 3, 4), np.float32)).astype(np.float32).ravel())
    me.update(); me.validate(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def comps(t, nv): g = coo_matrix((np.ones(len(t) * 2), (np.r_[t[:, 0], t[:, 1]], np.r_[t[:, 1], t[:, 2]])), (nv, nv)); return connected_components(g, directed=False)[1]
def bleed(c, a, thr=.35): # carry leaf colour out past the cut-out, so nothing dark creeps in when it is drawn small
    i = distance_transform_edt(a < thr, return_distances=False, return_indices=True); return c[i[0], i[1]]
def only(L):
    for o in bpy.context.scene.objects:
        if o.type == 'MESH': o.hide_render = o not in L
def make(key):
    S = SPEC[key]; t0 = time.time(); reset(); o = [q for q in load(Z + S['f']) if q.type == 'MESH'][0]; V, t, uv, m, mats = arrays(o); V[:, :2] -= V[V[:, 2] < V[:, 2].min() + .3][:, :2].mean(0); V[:, 2] -= V[:, 2].min(); o.data.vertices.foreach_get
    li = next(i for i, q in enumerate(mats) if 'leaves' in q.name); wood = [i for i in range(len(mats)) if i != li]; H = V[:, 2].max(); print(key, 'size', V.max(0) - V.min(0), 'loaded', round(time.time() - t0), flush=True)
    for i, q in enumerate(mats): # leaves painted on black: cut the black away
        if i != li: continue
        N = q.node_tree; B = next(x for x in N.nodes if x.type == 'BSDF_PRINCIPLED'); src_ = B.inputs['Base Color'].links[0].from_socket; sp_ = N.nodes.new('ShaderNodeSeparateColor'); mx = N.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; gt = N.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .012; N.links.new(src_, sp_.inputs[0]); N.links.new(sp_.outputs[0], mx.inputs[0]); N.links.new(sp_.outputs[1], mx.inputs[1]); N.links.new(mx.outputs[0], gt.inputs[0]); [N.links.remove(l) for l in list(B.inputs['Alpha'].links)]; N.links.new(gt.outputs[0], B.inputs['Alpha'])
    full = [build('m%d' % i, V, t[m == i], uv[m == i], mats[i], m == i) for i in range(len(mats))]; bpy.data.objects.remove(o)
    lt, lu = t[m == li], uv[m == li]; lidx = np.where(m == li)[0]; lab = comps(lt, len(V)); tl = lab[lt[:, 0]]; ids, inv, cnt = np.unique(tl, return_inverse=True, return_counts=True); tc = V[lt].mean(1); cen = np.stack([np.bincount(inv, tc[:, k]) for k in range(3)], 1) / cnt[:, None]; print('leaves', len(ids), round(time.time() - t0), flush=True)
    rs = np.random.default_rng(4); sub = cen[rs.choice(len(cen), min(len(cen), 40000), replace=False)]; kc, kl = kmeans2(sub, S['K'], seed=3, minit='++'); n = np.bincount(kl, minlength=S['K']); ok = n > n.mean() * .22; kc = kc[ok]; n = n[ok]; mid = np.array([np.average(kc[:, 0], weights=n), np.average(kc[:, 1], weights=n), np.average(kc[:, 2], weights=n)])
    # ---- six sprays: real leaves with the twigs that carry them
    r = S['r']; dn = np.array([(np.linalg.norm(sub - c, axis=1) < r).sum() for c in kc]); order = np.argsort(-dn); pickd = []
    for i in order:
        if all(np.linalg.norm(kc[i] - kc[j]) > r * 1.6 for j in pickd): pickd.append(i)
        if len(pickd) == 6: break
    atl = np.zeros((T * 2, T * 4, 3), np.float32); msk = np.zeros((T * 2, T * 4), np.float32)
    for q, i in enumerate(pickd):
        c = kc[i]; d = (c - mid) * [1, 1, .6]; d = d / np.linalg.norm(d) + [0, 0, .45]; d /= np.linalg.norm(d); keep = np.linalg.norm((cen - c) * [1, 1, 1.15], axis=1) < r * rs.uniform(.80, 1.0, len(cen)); sp = [build('s', V, lt[keep[inv]], lu[keep[inv]], mats[li], lidx[keep[inv]])]
        for w in wood:
            a = np.where(m == w)[0]; b = np.linalg.norm(V[t[a]].mean(1) - c, axis=1) < r * .8
            if b.sum() > 10: sp.append(build('w', V, t[a][b], uv[a][b], mats[w], a[b]))
        only(sp); R = cam(c, d, 2.1 * r, 2.1 * r, dist=r * 6); dc, al, nr, ao = passes(T, T, 32, r * .5, R); lit = .62 + .38 * np.clip(nr[..., 1] * .6 + nr[..., 2] * .5 + .3, 0, 1); col = dc * (.45 + .55 * ao ** .8)[..., None] * lit[..., None]; x, y = (q % 3) * T, (q // 3) * T
        atl[y:y + T, x:x + T] = bleed(col, al); msk[y:y + T, x:x + T] = al; [bpy.data.objects.remove(s) for s in sp]
    print('sprays', round(time.time() - t0), flush=True)
    # ---- far pictures
    W2 = np.abs(V[:, :2]).max() * 1.02; F = 256; fc = np.zeros((F, F * 8, 3), np.float32); fm = np.zeros((F, F * 8), np.float32); only(full); SS = 2; w = max(2 * W2, H * 1.02)
    for k in range(8):
        a = k * np.pi / 4; R = cam((0, 0, H * .5), (np.sin(a), -np.cos(a), .06), w, w, dist=80); dc, al, nr, ao = passes(F * SS, F * SS, 12, H * .12, R); lit = .60 + .40 * np.clip(nr[..., 1] * .7 + .35, 0, 1); col = bleed(dc * (.40 + .60 * ao ** .8)[..., None] * lit[..., None], al); ds = lambda x: x.reshape(F, SS, F, SS, -1).mean((1, 3)); fc[:, k * F:(k + 1) * F] = ds(col); fm[:, k * F:(k + 1) * F] = ds(al)[..., 0]
    print('far', round(time.time() - t0), flush=True)
    # ---- trunk and limbs: keep the thick wood, simplify, bake its bark
    parts = []
    for w_ in wood:
        a = np.where(m == w_)[0]; tt, uu = t[a], uv[a]; lb = comps(tt, len(V))[tt[:, 0]]; I, iv, ct = np.unique(lb, return_inverse=True, return_counts=True); lo = np.full((len(I), 3), 1e9); hi = -lo; P = V[tt].reshape(-1, 3); i3 = np.repeat(iv, 3); [np.minimum.at(lo[:, k], i3, P[:, k]) for k in range(3)]; [np.maximum.at(hi[:, k], i3, P[:, k]) for k in range(3)]; e = V[tt]; ar = np.bincount(iv, np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1) / 2); L = np.linalg.norm(hi - lo, axis=1); thick = ar / (np.pi * np.maximum(L, 1e-3)) / 2
        kp = thick > S['limb']; print('  wood', mats[w_].name, len(I), 'pieces, kept', int(kp.sum()), 'tris', int(ct[kp].sum()), flush=True); parts.append(build('limb', V, tt[kp[iv]], uu[kp[iv]], mats[w_], a[kp[iv]]))
    bpy.ops.object.select_all(action='DESELECT'); src = []
    for p in parts: p.select_set(True); src.append(p)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); hi_ = parts[0]; lo_ = hi_.copy(); lo_.data = hi_.data.copy(); bpy.context.scene.collection.objects.link(lo_); bpy.context.view_layer.objects.active = lo_
    bm = bmesh.new(); bm.from_mesh(lo_.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=S['limb'] * .25); bm.to_mesh(lo_.data); bm.free(); md = lo_.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, S['tris'] / max(1, len(lo_.data.polygons))); bpy.ops.object.select_all(action='DESELECT'); lo_.select_set(True); bpy.ops.object.modifier_apply(modifier='d')
    while lo_.data.uv_layers: lo_.data.uv_layers.remove(lo_.data.uv_layers[0])
    lo_.data.uv_layers.new(name='B'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=.004, area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new('b', T, T * 2, float_buffer=True); bm_ = bpy.data.materials.new('bake'); lo_.data.materials.clear(); lo_.data.materials.append(bm_); [setattr(p, 'material_index', 0) for p in lo_.data.polygons]; bm_.use_nodes = True; nd = bm_.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img; bm_.node_tree.nodes.active = nd
    only([hi_, lo_]); s = bpy.context.scene; s.cycles.samples = 4; s.render.bake.use_selected_to_active = True; s.render.bake.cage_extrusion = S['limb'] * 2.5; s.render.bake.max_ray_distance = S['limb'] * 6; s.render.bake.margin = 8; hi_.select_set(True); lo_.select_set(True); bpy.context.view_layer.objects.active = lo_; s.render.bake.use_pass_direct = s.render.bake.use_pass_indirect = False; s.render.bake.use_pass_color = True; bpy.ops.object.bake(type='DIFFUSE'); px = np.array(img.pixels[:], np.float32).reshape(T * 2, T, 4)[::-1]; atl[:, T * 3:] = bleed(px[..., :3], (px[..., :3].sum(-1) > 1e-4).astype(float), .5); msk[:, T * 3:] = 1; print('bark', round(time.time() - t0), flush=True)
    # ---- geometry, y up
    me = lo_.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); co = np.array([v.co[:] for v in me.vertices]); nn = np.array([v.normal[:] for v in me.vertices]); P, Nn, U, C, Sw, I = [], [], [], [], [], []; seen = {}
    for tr in me.loop_triangles:
        for l in tr.loops:
            v = me.loops[l].vertex_index; u = me.uv_layers[0].uv[l].vector; k_ = (v, round(u[0], 4), round(u[1], 4))
            if k_ not in seen: seen[k_] = len(P); P.append(co[v]); Nn.append(nn[v]); U.append((.75 + .25 * u[0], u[1])); g = min(1, co[v][2] / (H * .25)); C.append(.62 + .30 * g - .22 * max(0, (co[v][2] - H * .35) / H)); Sw.append(0)
            I.append(seen[k_])
    nl = len(P); rad = np.percentile(np.linalg.norm((kc - mid) * [1, 1, 1.2], axis=1), 88)
    for i, c in enumerate(kc):
        d = (c - mid) * [1, 1, 1.1]; far = np.linalg.norm(d) / rad; d /= np.linalg.norm(d) + 1e-6
        for j in range(S['cards']):
            nrm = d + rs.normal(0, .32, 3); nrm = nrm * [1, 1, .35] if j == 0 else nrm * .55 + [0, 0, 1.0]; nrm /= np.linalg.norm(nrm); up = np.array([0, 0, 1.]) if j == 0 else np.array([d[0], d[1], .05]); x = np.cross(up, nrm); x /= np.linalg.norm(x) + 1e-6; y = np.cross(nrm, x); a = rs.normal(0, .35); x, y = x * np.cos(a) + y * np.sin(a), y * np.cos(a) - x * np.sin(a); sz = r * 1.05 * rs.uniform(1.05, 1.4) * (S.get('cs', 1)); q = rs.integers(6); fl = rs.random() < .5; ctr = c + d * r * .12 + rs.normal(0, r * .1, 3); b = len(P)
            for (sx, sy) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = ctr + x * sx * sz + y * sy * sz - nrm * (.16 * sz if True else 0) * (sx * sx * .5); P.append(p); e = (p - mid) * [1, 1, 1.15]; e = e / (np.linalg.norm(e) + 1e-6) + [0, 0, .35]; Nn.append(e / np.linalg.norm(e)); uu = (sx * (-1 if fl else 1) * .5 + .5); U.append(((q % 3 + .004 + .992 * uu) * .25, 1 - (q // 3 + 1 - (.004 + .992 * (sy * .5 + .5))) * .5)); h = (p[2] - kc[:, 2].min()) / (np.ptp(kc[:, 2]) + 1e-6); C.append(float(np.clip(.50 + .34 * min(1, far) + .24 * np.clip(h, 0, 1), .4, 1.05))); Sw.append(1)
            I += [b, b + 1, b + 2, b, b + 2, b + 3]
    P = np.array(P); Nn = np.array(Nn); yup = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); P, Nn = yup(P), yup(Nn)
    json.dump(dict(p=np.round(P, 3).ravel().tolist(), n=np.round(Nn, 3).ravel().tolist(), u=np.round(np.array(U), 4).ravel().tolist(), c=np.round(C, 3).tolist(), s=Sw, i=[int(x) for x in I], h=float(H), w=float(w), wood=nl), open(OUT + key + '.json', 'w'))
    sv = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(OUT + key + n); sv(srgb(atl), '_c.png'); sv(msk, '_m.png'); sv(srgb(fc), '_fc.png'); sv(fm, '_fm.png'); print(key, 'done: tris', len(I) // 3, 'of which wood', nt, 'verts', len(P), 'seconds', round(time.time() - t0), flush=True)
for k in sys.argv[1:]: make(k)
