"""Bake a shared facade atlas from the imported kit triangles, including both sides of cloth.
Dependencies beyond the GLB tools: xatlas, embreex, Pillow, scipy.
"""

from pathlib import Path
import base64, json, subprocess, sys
import numpy as np
import xatlas
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import distance_transform_edt
from PIL import Image
from export_glb import arr
from sdf import b64

root = Path(__file__).resolve().parents[1]
tex = root / "site/tex"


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
            v * ({"condenser": 2.3, "ladder": 1.5, "downpipe": 1.6}.get(name, 1)), t, m["n"]
        )
        meshes.append(m)
    options = xatlas.PackOptions()
    options.resolution = 1408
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
        u = np.where(abs(normal[:, 0]) > 0.7, xyz[:, 2], xyz[:, 0])
        w = np.where(abs(normal[:, 1]) > 0.7, xyz[:, 2], xyz[:, 1])

        def sample(i, x, y):
            return photos[i][
                (y * 512).astype(int) % 512, (x * 512).astype(int) % 512
            ].mean(1)

        paint = sample(0, u, w)
        timber = sample(1, w * 0.61, u * 0.61)
        px, py, pz = xyz.T
        drips, splashes, rust = photos[2][
            ((1 - w * 0.53) * 512).astype(int) % 512,
            ((u * 0.43 + 0.27) * 512).astype(int) % 512,
        ].T / 255
        patina = np.clip((rust * 0.54 + drips * 0.26 + splashes * 0.20 - 0.21) * 1.5, 0, 0.86)
        if name == "downpipe":
            runoff = sum(np.exp(-abs(py - h) * 18) for h in [0.39, 0.64, 1.41, 2.29, 2.94])
            oxide = np.clip(patina * 1.35 + runoff * (rust + 0.2), 0, 0.92)
            color += (np.array([60, 117, 104]) - color) * oxide[:, None]
        elif name == "ladder":
            rung = (abs(px) < 0.262) & (pz > 0.19)
            color[rung & ((px % 0.016) < 0.004)] *= 0.72
            color[rung & (abs(px) < 0.18) & (normal[:, 1] > 0)] *= 1.23
        elif name == "condenser":
            flank = (abs(px) > 0.474) & (abs(pz - 0.26) < 0.114) & (abs(py - 0.64) < 0.22)
            color[flank & ((py % 0.022) < 0.011)] = [68, 76, 72]
            panel = (pz > 0.441) & (px > 0.225) & (px < 0.41) & (py > 0.387) & (py < 0.744)
            color[panel & ((py % 0.026) < 0.011)] = [82, 90, 88]
            sticker = (pz > 0.454) & (px > 0.24) & (px < 0.39) & (abs(py - 0.812) < 0.018)
            color[sticker & ((px * 42) % 1 < 0.48)] = [243, 223, 182]
            for sx in (0.215, 0.421):
                for sy in (0.355, 0.903):
                    radius = np.hypot(px - sx, py - sy)
                    screw = (pz > 0.443) & (radius < 0.009)
                    color[screw] = [59, 52, 46]
                    color[screw & (radius < 0.006) & (abs(px - sx - py + sy) > 0.002)] = [163, 166, 161]
            color[(pz > 0.431) & (abs(py - 0.339) < 0.003)] *= 0.53
            label = (px < -0.243) & (px > -0.413) & (abs(py - 0.888) < 0.035) & (pz > 0.431)
            color[label] = [226, 220, 193]
            color[label & (px < -0.356)] = [234, 162, 41]
            color[label & (px > -0.346) & (px < -0.253) & (py % 0.013 < 0.005)] = [62, 60, 55]
            color[label & (abs(px + 0.385) < 0.004) & (abs(py - 0.895) < 0.016)] = [54, 40, 30]
        elif name == "awning":
            valance = pz > 1.109
            color[valance & ((abs(py - 0.144) < 0.008) | (abs(py - 0.166) < 0.004))] = [51, 76, 72]
            color[(kind == 37) & (abs((px + 0.14) % 0.28 - 0.14) < 0.005)] *= 0.78
        elif name == "balcony":
            deck = (py > 0.729) & (py < 0.736) & (kind == 4)
            color[deck & ((pz % 0.128) < 0.006)] *= 0.4
        if name != "downpipe":
            amount = (kind == 3) * patina * 0.79
            color += (np.array([120, 67, 35]) - color) * amount[:, None]
        grain = np.where(
            kind == 4, timber / timber.mean(), 1 + 0.48 * (paint / paint.mean() - 1)
        )
        ao = occlusion(v, t, idx, xyz)
        rgb = color * (grain * ao * (1 - 0.19 * drips - 0.15 * splashes))[:, None]
        sheet[y, x] = np.clip(rgb, 1, 255)
        filled[y, x] = True
        print(name, len(x), "texels", flush=True)
    dist, nearest = distance_transform_edt(~filled, return_indices=True)
    edge = (dist > 0) & (dist <= 14)
    sheet[edge] = sheet[nearest[0][edge], nearest[1][edge]]
    Image.fromarray(sheet).save(tex / "facades.webp", quality=92)


if __name__ == "__main__":
    kits = {}
    for name in ["balcony", "condenser", "downpipe", "ladder", "awning", "portal"]:
        path = root / "blender/facades" / f"{name}.glb"
        kits.update(json.loads(subprocess.check_output([
            sys.executable, root / "gen/import_glb.py", path, "--kit", name, "--unplaced"
        ])))
        mesh = arr(kits[name]["m"])
        assert 0 < len(mesh["t"]) < 600
        assert np.max(np.abs(mesh["v"].min(axis=0)[1:])) < 0.001
    bake(kits)
    template = (root / "gen/facades.template.js").read_text()
    (root / "site/js/facades.js").write_text(template.replace(
        "const data = {};", "const data = " + json.dumps(kits, separators=(",", ":")) + ";"
    ))
