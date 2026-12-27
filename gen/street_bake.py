"""Bake a shared street atlas from the imported kit triangles, including both sides of cloth.
Dependencies beyond the GLB tools: xatlas, embreex, fonttools[woff], Pillow, scipy.
"""

from pathlib import Path
from io import BytesIO
import base64, re
import numpy as np
import xatlas
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import distance_transform_edt
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont
from export_glb import arr
from sdf import b64

root = Path(__file__).resolve().parents[1]
tex = root / "site/tex"


def typeface():
    css = (root / "site/css/fonts.css").read_text()
    data = re.search("font-family:SignA[^}]*?base64,([^)]*)", css)[1]
    font = TTFont(BytesIO(base64.b64decode(data)))
    font.flavor = None
    out = BytesIO()
    font.save(out)
    return ImageFont.truetype(BytesIO(out.getvalue()), 110)


def lettering(text):
    font = typeface()
    l, t, r, b = font.getbbox(text)
    img = Image.new("L", (r - l, b - t))
    ImageDraw.Draw(img).text((-l, -t), text, 255, font=font)
    return np.asarray(img)


def artwork(name, xyz, color, normal):
    x, y, z = xyz.T

    def print_on(mask, rgb):
        color[mask] = rgb

    def label(text, u, v, rgb):
        img = lettering(text)
        h, w = img.shape
        mask = (u >= 0) & (v >= 0) & (u < 1) & (v < 1)
        mask[mask] = img[(v[mask] * h).astype(int), (u[mask] * w).astype(int)] > 127
        print_on(mask, rgb)

    navy = (25, 51, 61)
    ivory = (248, 231, 194)
    if name == "flag":
        # Follow the pole side of the sail, leaving the free edge unprinted.
        u = np.where(normal[:, 2] > 0, x, 0.72 - x)
        label("SURF", (y - 1.58) / 0.97, (u - 0.15) / 0.42, navy)
        label("CLUB", (y - 1.04) / 0.46, (u - 0.24) / 0.23, ivory)
        dx = x - 0.306
        dy = y - 2.88
        disc = dx**2 + dy**2 < 0.189**2
        print_on(disc & (dy > -0.02 + 0.036 * np.sin(16 * dx)), (196, 86, 43))
        print_on(
            disc
            & (dy < -0.04 + 0.036 * np.sin(16 * dx))
            & (np.mod(dy - 0.036 * np.sin(16 * dx), 0.052) < 0.033),
            navy,
        )
    if name == "boards":
        for cx, h in [(-0.59, 2.09), (0, 2.29), (0.59, 1.89)]:
            dx = x - cx
            u = abs(dx)
            mask = (
                (u < 0.223)
                & (normal[:, 2] > 0.12)
                & (abs(z - (0.21 - 0.225 * y + 0.26 * (y / h) ** 6)) < 0.06)
            )
            phase = y / h + 0.22 * u
            rgb = navy if cx == 0 else ivory
            print_on(
                mask
                & (
                    ((phase > 0.276) & (phase < 0.284))
                    | ((phase > 0.296) & (phase < 0.318))
                ),
                rgb,
            )
            a, b = dx, y - h * 0.59
            print_on(mask & (abs(abs(a) + abs(b) * 0.56 - 0.068) < 0.007), rgb)
            print_on(mask & (abs(a) + abs(b) * 0.56 < 0.044), rgb)
    if name == "cooler":
        label(
            "COLD",
            (0.044 + x) / 0.088,
            np.where(z > 0.17, (0.193 - y) / 0.026, -1),
            ivory,
        )
    if name == "scooter":
        label(
            "COAST",
            (y - 0.53) / 0.28,
            (0.015 - np.sign(x) * (z - (0.47 - (y - 0.11) * 0.123))) / 0.03,
            ivory,
        )
        for center in [-0.42, 0.47]:
            r = np.hypot(y - 0.11, z - center)
            print_on((abs(x) > 0.032) & (abs(r - 0.083) < 0.0025), (164, 141, 94))
    if name == "cabana":
        print_on(
            (y > 0.47)
            & (y < 0.76)
            & (abs(x) < 0.8)
            & (z > -0.86)
            & (z < -0.4)
            & (np.mod(y + x * 0.28, 0.052) < 0.012),
            ivory,
        )
        print_on((y > 1.986) & (y < 2.009) & (np.maximum(abs(x), abs(z)) > 1.17), navy)


def raster(v, t, uv):
    # Map texel centres back to the corresponding point on the original mesh.
    result = []
    for i, (a, b, c) in enumerate(uv[t]):
        lo = np.ceil(np.minimum(np.minimum(a, b), c)).astype(int)
        hi = np.floor(np.maximum(np.maximum(a, b), c)).astype(int)
        y, x = np.mgrid[lo[1] : hi[1] + 1, lo[0] : hi[0] + 1]
        matrix = np.array([b - a, c - a])
        if abs(np.linalg.det(matrix)) < 1e-7:
            continue
        q = np.stack((x, y), axis=-1) - a
        w = q @ np.linalg.inv(matrix)
        keep = (w.min(axis=-1) >= 0) & (w.sum(axis=-1) <= 1)
        result.append((x[keep], y[keep], np.full(keep.sum(), i), w[keep]))
    x, y, idx, w = [np.concatenate(a) for a in zip(*result)]
    a, b, c = v[t[idx]].transpose(1, 0, 2)
    points = a + (b - a) * w[:, 0, None] + (c - a) * w[:, 1, None]
    return x, y, idx, points.astype("f")


def occlusion(v, t, idx, xyz):
    scene = rtcore_scene.EmbreeScene()
    mesh = TriangleMesh(scene, v.astype("f"), t.astype("i"))
    a, b, c = v[t].transpose(1, 0, 2)
    n = np.cross(b - a, c - a)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    normal = n[idx]
    start = xyz + normal * 0.001
    shade = np.zeros(len(start), "f")
    count = 28
    for i in range(count):
        y = (i + 0.5) / count * 2 - 1
        a = i * 2.3999632
        r = (1 - y * y) ** 0.5
        d = np.array([r * np.cos(a), y, r * np.sin(a)], "f")
        weight = (n @ d)[idx]
        direction = np.where((weight > 0)[:, None], d, -d)
        dist = scene.run(start, direction, query="DISTANCE")
        shade += np.abs(weight) * np.exp(-dist / 0.32)
    return np.clip(1.0 - 1.31 * shade / count, 0.35, 1)


def bake(kits):
    atlas = xatlas.Atlas()
    meshes = []
    for name, k in kits.items():
        m = arr(k["m"])
        v, t = m["v"], m["t"]
        # Magnify small hardware relative to the square metres of canvas.
        atlas.add_mesh(
            v * ({"cooler": 2.6, "scooter": 2.9, "boards": 1.4}.get(name, 1)), t, m["n"]
        )
        meshes.append(m)
    options = xatlas.PackOptions()
    options.resolution = 1536
    options.padding = 4
    atlas.generate(pack_options=options)
    size = np.array([atlas.width, atlas.height])
    print("Atlas", size, flush=True)
    sheet = np.zeros((*size[::-1], 3), np.uint8)
    filled = np.zeros(sheet.shape[:2], bool)
    photos = [
        np.asarray(Image.open(tex / f"t{i}_512.webp").convert("RGB"), dtype="f")
        for i in [3, 5, 10]
    ]
    for j, (name, k) in enumerate(kits.items()):
        m = meshes[j]
        remap, t, uv = atlas[j]
        assert np.array_equal(remap[t], m["t"])
        # Chart boundaries may split a GLB vertex. Preserve quantised attributes exactly.
        packed = k["m"]
        for attr, dtype, width in [
            ("pos", "<u2", 3),
            ("nor", "i1", 3),
            ("part", "u1", 1),
            ("ao", "u1", 1),
        ]:
            buf = np.frombuffer(base64.b64decode(packed[attr]), dtype).reshape(
                -1, width
            )
            packed[attr] = b64(buf[remap])
        packed["n"] = len(remap)
        packed["idx"] = b64(t.astype("<u2"))
        k["uv"] = b64(np.round(uv * 65535).astype("<u2"))
        v = m["v"][remap]
        x, y, idx, xyz = raster(v, t, uv * size - 0.5)
        p = m["p"][m["t"][idx, 0]]
        color = np.array([list(bytes.fromhex(c[1:])) for c, _ in k["mats"]], dtype="f")[
            p
        ]
        kind = np.array([s for _, s in k["mats"]])[p]
        normal = m["n"][m["t"][idx, 0]]
        artwork(name, xyz, color, normal)
        u = np.where(abs(normal[:, 0]) > 0.7, xyz[:, 2], xyz[:, 0])
        w = np.where(abs(normal[:, 1]) > 0.7, xyz[:, 2], xyz[:, 1])

        def sample(i, x, y):
            return photos[i][
                (y * 512).astype(int) % 512, (x * 512).astype(int) % 512
            ].mean(1)

        paint = sample(0, u, w)
        timber = sample(1, w * 0.61, u * 0.61)
        stain = sample(2, u * 0.52, 1 - w * 0.52)
        grain = np.where(
            kind == 4, timber / timber.mean(), 1 + 0.48 * (paint / paint.mean() - 1)
        )
        ao = occlusion(v, t, idx, xyz)
        rgb = color * (grain * ao * (1 - 0.30 * stain / 255))[:, None]
        sheet[y, x] = np.clip(rgb, 1, 255)
        filled[y, x] = True
        print(name, len(x), "texels", flush=True)
    dist, nearest = distance_transform_edt(~filled, return_indices=True)
    edge = (dist > 0) & (dist <= 6)
    sheet[edge] = sheet[nearest[0][edge], nearest[1][edge]]
    Image.fromarray(sheet).save(tex / "street.webp", quality=90)
    small_atlas()


def small_atlas():
    with Image.open(tex / "street.webp") as img:
        img.thumbnail((960, 960), Image.Resampling.LANCZOS)
        img.save(tex / "street1.webp", quality=89)
