"""Shared helpers: load a scanned model in Blender, render flat passes (colour, normal, shade, cut-out) with an orthographic camera, write webp."""
import paths
import bpy, sys, os, math, numpy as np, mathutils, tempfile, OpenEXR
Z = paths.LIB + 'z/'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False; s.render.film_transparent = True; s.view_settings.view_transform = 'Standard'
    s.world = bpy.data.worlds.new('w'); return s
def load(path):
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); return [o for o in bpy.data.objects if o not in a]
def cam(center, direction, w, h, up=(0, 0, 1), dist=60):
    s = bpy.context.scene; c = bpy.data.cameras.get('c') or bpy.data.cameras.new('c'); o = bpy.data.objects.get('c') or bpy.data.objects.new('c', c)
    if not o.users_collection: s.collection.objects.link(o)
    d = mathutils.Vector(direction).normalized(); z = d; x = mathutils.Vector(up).cross(z).normalized(); y = z.cross(x); M = mathutils.Matrix((x, y, z)).transposed().to_4x4(); M.translation = mathutils.Vector(center) + d * dist; o.matrix_world = M; c.type = 'ORTHO'; c.ortho_scale = max(w, h); c.clip_end = dist * 3; s.camera = o; return np.array([x, y, z])
def passes(W, H, spp=24, ao=1.5, R=None):
    """returns colour (linear), alpha, camera-space normal, ambient shade"""
    s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100; s.cycles.samples = spp; s.cycles.use_adaptive_sampling = False; v = s.view_layers[0]; v.use_pass_diffuse_color = v.use_pass_normal = v.use_pass_ambient_occlusion = True; v.use_pass_z = True; s.world.light_settings.distance = ao; s.cycles.max_bounces = 0; s.cycles.transparent_max_bounces = 48
    f = tempfile.mktemp(suffix='.exr'); im = s.render.image_settings
    try: im.media_type = 'MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; s.render.filepath = f; bpy.ops.render.render(write_still=True); e = OpenEXR.File(f); C = {}; [C.update({(p.name() if callable(p.name) else str(p.name)) + '|' + k: c for k, c in p.channels.items()}) for p in e.parts]; os.remove(f)
    def g(k, suf):
        L = {n: c.pixels.astype(np.float32) for n, c in C.items() if k in n}
        for v in L.values():
            if v.ndim == 3: return v
        return np.stack([next(v for n, v in L.items() if n.endswith('.' + q)) for q in suf], -1)
    A = g('Combined', 'RGBA'); dc = g('Diffuse Color', 'RGB'); nr = g('Normal', 'XYZ'); ao_ = g('Ambient Occlusion', 'RGB')[..., 0]
    if R is not None: nr = nr @ R.T
    return dc[..., :3], A[..., 3], nr[..., :3], ao_
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 0, None) ** (1 / 2.4) - .055)
lin = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
