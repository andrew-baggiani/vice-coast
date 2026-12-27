"""Build the six loose street kits. Run with python3 gen/street_furniture.py."""

import json, sys, subprocess
from math import pi, sin, cos
from collections import defaultdict
import numpy as np
from scenery import V, N, T, P, colors, box, face, rod, pack, glb, GLTF2, root

steel = "39ca4a5"
iron = "334393c"
brass = "3b18a51"
rubber = "01b1d20"
teak = "497663e"
ink = "372c4550"
linen = "37e8dfc7"
clay = "37ad5136"
sea = "0377778"
cream = "0ece2c8"
sides = (-1, 1)
kits = {}


def seam(a, b, c):
    for i in range(len(a)):
        face([a[i - 1], a[i], b[i], b[i - 1]], c)


def cloth(p, c):
    face(p, c)
    # Keep the same diagonal on the reverse side of non-planar fabric.
    face([p[0], *p[:0:-1]], c)


def rounded(y, w, d, r, x=0, z=0, n=2):
    return [
        (x + sx * (w / 2 - r) + r * sin(a), y, z + sz * (d / 2 - r) + r * cos(a))
        for j, (sx, sz) in enumerate([(1, 1), (1, -1), (-1, -1), (-1, 1)])
        for a in [(j + i / n) * pi / 2 for i in range(n + 1)]
    ]


def shell(rows, x=0, z=0, n=2):
    prev = None
    for y, w, d, r, c in rows:
        cur = rounded(y, w, d, r, x, z, n)
        if prev is None:
            face(cur[::-1], c)
        else:
            seam(prev, cur, c)
        prev = cur
    face(prev, c)


def cooler():
    # Blow-moulded walls, rolled lip and recessed gasket.
    shell(
        [
            (0, 0.49, 0.28, 0.04, iron),
            (0.018, 0.51, 0.30, 0.05, iron),
            (0.035, 0.53, 0.32, 0.052, sea),
            (0.272, 0.56, 0.34, 0.052, sea),
            (0.286, 0.56, 0.34, 0.052, "0548986"),
            (0.29, 0.55, 0.33, 0.05, iron),
            (0.302, 0.58, 0.36, 0.05, cream),
            (0.36, 0.58, 0.36, 0.05, cream),
            (0.376, 0.55, 0.33, 0.045, cream),
        ],
        n=1,
    )
    for s in sides:
        x = s * 0.17
        box(x, 0.282, 0.183, 0.04, 0.088, 0.014, iron)
        box(x, 0.306, 0.192, 0.045, 0.022, 0.015, steel)
        rod((x - 0.021, 0.25, 0.196), (x + 0.021, 0.25, 0.196), 0.009, brass, 6)
        x = s * 0.291
        rod((x * 0.92, 0.23, 0), (x, 0.23, 0), 0.036, steel, 8)
        rod((x, 0.23, 0), (x, 0.54, 0), 0.009, steel, 5)
    rod((-0.293, 0.54, 0), (0.293, 0.54, 0), 0.009, steel, 6)
    rod((-0.102, 0.54, 0), (0.102, 0.54, 0), 0.021, teak, 8)
    box(0, 0.18, 0.169, 0.108, 0.041, 0.008, brass)


def scooter():
    for z in [-0.42, 0.47]:

        def wheel_ring(x, r, n):
            return [
                (x, 0.11 + r * cos(2 * pi * i / n), z + r * sin(2 * pi * i / n))
                for i in range(n)
            ]

        seam(wheel_ring(-0.033, 0.11, 12), wheel_ring(0.033, 0.11, 12), rubber)
        for s in sides:
            for offset, r, n, c in [
                (0.033, 0.11, 12, rubber),
                (0.034, 0.067, 8, steel),
                (0.035, 0.046, 7, iron),
            ]:
                face(wheel_ring(s * offset, r, n)[::s], c)
            rod(
                (s * 0.043, 0.11, z),
                (s * 0.021, 0.135 if z < 0 else 0.24, z + (0.13 if z < 0 else -0.014)),
                0.018,
                iron,
                4,
            )
    shell(
        [
            (0.087, 0.143, 0.68, 0.04, iron),
            (0.137, 0.16, 0.68, 0.045, sea),
            (0.155, 0.145, 0.665, 0.04, rubber),
        ],
        n=1,
    )
    rod((0, 0.228, 0.455), (0, 1.13, 0.344), 0.027, sea, 6)
    rod((0, 0.12, 0.285), (0, 0.288, 0.45), 0.04, iron, 5)
    rod((0, 0.28, 0.448), (0, 0.348, 0.44), 0.035, steel, 5)
    rod((-0.245, 1.105, 0.347), (0.245, 1.105, 0.347), 0.014, steel, 5)
    for s in sides:
        rod((s * 0.14, 1.105, 0.347), (s * 0.247, 1.105, 0.347), 0.022, rubber, 5)
    box(0, 1.11, 0.345, 0.077, 0.049, 0.11, iron, -0.3)
    rod((0, 1.09, 0.38), (0, 1.09, 0.415), 0.022, cream, 5)
    rod((0.06, 0.111, -0.21), (0.165, 0.006, -0.26), 0.008, iron, 4)
    for i in range(5):

        def f(j, x):
            a = (j - 2.5) * 0.45
            return (x, 0.11 + 0.127 * cos(a), -0.42 + 0.127 * sin(a))

        cloth([f(i, -0.04), f(i + 1, -0.04), f(i + 1, 0.04), f(i, 0.04)], iron)
    box(0, 0.19, -0.518, 0.06, 0.03, 0.018, "090291c", -0.65)


def flag():
    rod((0, 0, 0), (0, 0.057, 0), 0.228, iron, 16)
    rod((0, 0.056, 0), (0, 0.18, 0), 0.055, steel, 8)
    rod((0, 0.16, 0), (0, 3.6, 0), 0.018, iron, 6)

    # Curved leech, sailcloth billows farther from the spar.
    def f(i, j):
        u = i / 6
        t = [0, 0.13, 0.23, 0.265, 0.36, 0.4, 0.53, 0.7, 0.82, 0.92, 0.98, 1][j]
        w = 0.745 * (1 - 0.993 * t**6) ** 0.5
        return (
            u * w,
            0.54 + 3.06 * t + u * (1 - t) * (0.29 + 0.10 * sin(5 * u + t * 7)),
            u * (0.083 * sin(t * 8 + u * 4) + 0.044),
        )

    for j, c in enumerate(
        [ink, sea_cloth, linen, clay, linen, ochre, linen, linen, linen, linen, linen]
    ):
        for i in range(6):
            cloth(
                [f(i, j), f(i + 1, j), f(i + 1, j + 1), f(i, j + 1)],
                ink if not i else c,
            )
    rod((0, 0.17, 0), (0, 0.53, 0), 0.023, brass, 5)


sea_cloth = "373e7776"
ochre = "37c18541"


def parasol():
    rod((0, 0, 0), (0, 2.57, 0), 0.023, teak, 9)
    rod((0, 1.68, 0), (0, 1.8, 0), 0.046, brass, 7)
    rod((0, 2.49, 0), (0, 2.6, 0), 0.058, brass, 8)

    def f(i, r, y):
        a = i * pi / 12
        return (r * sin(a), y, r * cos(a))

    for i in range(0, 24, 2):
        c = sea_cloth if i % 4 else linen
        a, b, d = [f(i + k, 1.31, 1.93 + 0.053 * (k % 2)) for k in range(3)]
        mid = f(i + 1, 0.71, 2.37)
        apex = (0, 2.54, 0)
        for p in [[apex, a, mid], [a, b, mid], [b, d, mid], [mid, d, apex]]:
            cloth(p, c)
        for k in [i, i + 1]:
            cloth(
                [f(j, 1.31, 1.93 + 0.053 * (j % 2)) for j in [k, k + 1]]
                + [f(j, 1.32, 1.83 - 0.064 * (j % 2)) for j in [k + 1, k]],
                c,
            )
            cloth(
                [f(j, 1.32, 1.83 - 0.064 * (j % 2)) for j in [k, k + 1]]
                + [f(j, 1.32, 1.802 - 0.064 * (j % 2)) for j in [k + 1, k]],
                ochre,
            )
        cloth([(0, 1.73, 0), f(i, 0.55, 2.27), f(i, 0.57, 2.27)], teak)


def boards():
    for s in sides:
        box(0.95 * s, 0.49, 0, 0.083, 0.98, 0.088, teak)
        box(0.95 * s, 0.035, 0, 0.098, 0.07, 0.74, teak)
    for y in [0.28, 0.87]:
        box(0, y, -0.055, 2, 0.087, 0.09, teak)
    # Offset rail, raised stringer, domed decks and nose rocker.
    for k, (x, h, c, accent) in enumerate(
        [
            (-0.59, 2.09, sea, cream),
            (0, 2.29, cream, "0ae552f"),
            (0.59, 1.89, "0b98138", cream),
        ]
    ):

        def p(i, j):
            t, w = [
                (0, 0.28),
                (0.066, 0.63),
                (0.24, 0.88),
                (0.5, 1),
                (0.74, 0.94),
                (0.88, 0.73),
                (0.969, 0.46),
                (1, 0.16),
            ][i]
            u = [-1, -0.93, -0.045, 0.045, 0.93, 1, 0][j]
            thick = [0, 0.021, 0.036, 0.036, 0.021, 0, -0.03][j]
            return (
                x + 0.264 * w * u,
                h * t,
                0.21 - 0.225 * t * h + 0.26 * t**6 + thick,
            )

        for i in range(7):
            for j in range(7):
                l = (j + 1) % 7
                face(
                    [p(i, j), p(i, l), p(i + 1, l), p(i + 1, j)],
                    accent if j == 2 or (i == 4 + k % 2 and j in (1, 3)) else c,
                )
        for i in [0, 7]:
            pts = [p(i, j) for j in range(7)]
            face(pts if not i else pts[::-1], c)


def cabana():
    for s in sides:
        for z in sides:
            box(s, 1.08, z, 0.073, 2.16, 0.073, teak)

        # Pleated panels, pinched at the sash and pooling at the feet.
        def fold(j, i):
            y, x, w, z = [
                (0.016, 0.89, 0.37, 1.08),
                (0.83, 0.992, 0.145, 1.06),
                (1.26, 0.92, 0.32, 1.08),
                (2.13, 0.722, 0.69, 1.07),
            ][j]
            return (s * (x + w * (i / 4 - 0.5)), y, z + w * 0.124 * (i % 2))

        for i in range(4):
            for j in range(3):
                cloth(
                    [fold(j, i), fold(j, i + 1), fold(j + 1, i + 1), fold(j + 1, i)],
                    linen,
                )
        face(
            [
                (s * 0.90, 0.78, 1.12),
                (s * 1.08, 0.78, 1.12),
                (s * 1.08, 0.88, 1.12),
                (s * 0.90, 0.88, 1.12),
            ][::s],
            clay,
        )
        cloth(
            [
                (s * 1.05, 0.03, -1.04),
                (s * 1.05, 0.03, -0.28),
                (s * 1.05, 2.13, 0.31),
                (s * 1.05, 2.13, -1.04),
            ],
            linen,
        )
    cloth([(-1, 0.03, -1), (1, 0.03, -1), (1, 2.13, -1), (-1, 2.13, -1)], sea_cloth)
    for k in range(4):

        def p(i, y, r=1.2):
            x = r * (i / 3 - 1)
            return [(x, y, r), (r, y, -x), (-x, y, -r), (-r, y, x)][k]

        for i in range(6):
            c = linen if i % 2 else sea_cloth
            cloth([p(i, 2.14), p(i + 1, 2.14), (0, 2.94, 0)], c)
            cloth([p(i, 2.14), p(i + 1, 2.14), p(i + 1, 1.97), p(i, 1.97)], c)
    shell(
        [
            (0, 1.69, 0.89, 0.1, teak),
            (0.27, 1.76, 0.93, 0.1, teak),
            (0.43, 1.76, 0.93, 0.1, linen),
            (0.46, 1.69, 0.86, 0.1, linen),
        ],
        z=-0.39,
        n=1,
    )
    for x in [-0.49, 0.49]:
        # Gathered cushions with piped edges and a convex face.
        edge = [
            (x + dx, 0.61 + dy, -0.67 - 0.4 * dy)
            for dx, dy in [
                (-0.24, -0.13),
                (0, -0.169),
                (0.24, -0.13),
                (0.26, 0),
                (0.24, 0.13),
                (0, 0.169),
                (-0.24, 0.13),
                (-0.26, 0),
            ]
        ]
        for i in range(8):
            face([edge[i - 1], edge[i], (x, 0.63, -0.526)], clay)
            face([edge[i], edge[i - 1], (x, 0.58, -0.806)], clay)


def save(build):
    name = build.__name__
    build()
    print(name, len(T), np.round(np.ptp(V, axis=0), 3), flush=True)
    assert len(T) < 400 and abs(np.min(np.asarray(V)[:, 1])) < 0.001
    # Weld normals across gentle curves only, preserving hard edges and both cloth faces.
    groups = defaultdict(list)
    for i, v in enumerate(V):
        groups[tuple(np.round(v, 6))].append(i)
    normals = np.array(N)
    for ids in groups.values():
        a = normals[ids]
        b = (a @ a.T > 0.56) @ a
        normals[ids] = b / np.linalg.norm(b, axis=1, keepdims=True)
    assert np.isfinite(normals).all()
    path = root / "blender" / "street" / f"{name}.glb"
    path.parent.mkdir(exist_ok=True)
    data = pack((np.array(V), np.array(T), normals, np.ones(len(V)), np.array(P)))
    glb(path, [(name, data)], {i: ("surface", c[-6:]) for i, c in enumerate(colors)})
    model = GLTF2().load(str(path))
    for m in model.materials:
        c = colors[int(m.name.split("_")[0][1:])]
        m.name = "m" + c[:-6] + "_" + c[-6:]
    model.save_binary(str(path))
    kits.update(
        json.loads(
            subprocess.check_output(
                [
                    sys.executable,
                    root / "gen/import_glb.py",
                    path,
                    "--kit",
                    name,
                    "--unplaced",
                ]
            )
        )
    )
    for a in V, N, T, P, colors:
        a.clear()


if __name__ == "__main__":
    for build in [cabana, boards, cooler, scooter, flag, parasol]:
        save(build)
    from street_bake import bake

    bake(kits)
    (root / "site" / "js" / "streetKits.js").write_text(
        "export default " + json.dumps(kits, separators=(",", ":")) + ";\n"
    )
