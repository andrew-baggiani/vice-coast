"""Rebuild the six original scenery kits with python3 gen/scenery.py.
Dimensions are metres, +Y up. Each colour is prefixed by its surface id.
"""

import sys, subprocess
from pathlib import Path
from math import pi, cos, sin
import numpy as np
from pygltflib import GLTF2
from export_glb import glb
from sdf import pack

root = Path(__file__).resolve().parent.parent
white = "0fff2d6"
dark = "0223041"
metal = "3a5bac2"
glass = "10173949"
lamp = "7ffe298"
red = "0fc493c"
orange = "0ffa626"
teal = "009afa6"
wood = "4af7044"
plank = "4dba972"
rubber = "0182029"
gold = "0ffbd1f"
V = []
N = []
T = []
P = []
colors = []


def face(points, color):
    if color not in colors:
        colors.append(color)
    a, b, c = map(np.array, points[:3])
    n = np.cross(b - a, c - a)
    n = n / np.linalg.norm(n)
    i = len(V)
    V.extend(points)
    N.extend([n] * len(points))
    P.extend([colors.index(color)] * len(points))
    T.extend((i, i + k, i + k + 1) for k in range(1, len(points) - 1))


def prism(a, b, color):
    face(a[::-1], color)
    face(b, color)
    for j in range(len(a)):
        face([a[j - 1], a[j], b[j], b[j - 1]], color)


def box(x, y, z, w, h, d, color, tilt=0):
    def end(u):
        return [
            (
                x + u,
                y + v * cos(tilt) - t * sin(tilt),
                z + t * cos(tilt) + v * sin(tilt),
            )
            for v, t in [
                (-h / 2, -d / 2),
                (h / 2, -d / 2),
                (h / 2, d / 2),
                (-h / 2, d / 2),
            ]
        ]

    prism(end(-w / 2), end(w / 2), color)


def rod(a, b, r, color, count=8):
    axis = np.subtract(b, a)
    axis = axis / np.linalg.norm(axis)
    u = np.cross(axis, [1, 0, 0] if abs(axis[0]) < 0.9 else [0, 1, 0])
    u = u / np.linalg.norm(u)
    v = np.cross(axis, u)
    ring = [r * (cos(t) * u + sin(t) * v) for t in np.arange(count) * 2 * pi / count]
    prism([a + p for p in ring], [b + p for p in ring], color)


def wheel(x, y, z, r, hub):
    s = np.sign(x)
    for offset, width, size, color in [
        (0, 0.32, 1, rubber),
        (0.17, 0.08, 0.61, hub),
        (0.22, 0.07, 0.28, dark),
    ]:
        rod(
            (x + s * (offset - width / 2), y, z),
            (x + s * (offset + width / 2), y, z),
            r * size,
            color,
            16,
        )

    for i in range(6):
        a = i * pi / 3
        u, v = y + r * 0.42 * cos(a), z + r * 0.42 * sin(a)
        rod((x + s * 0.2, u, v), (x + s * 0.23, u, v), r * 0.058, metal, 5)


def buoy(x, y, z, r):
    def p(i):
        return (x + r * cos(i * pi / 8), y + r * sin(i * pi / 8), z)

    for i in range(16):
        rod(p(i), p(i + 1), r * 0.24, white if i % 4 == 0 else red, 6)


def save(name, x, z, yaw=0):
    path = root / "blender" / (name + ".glb")
    data = pack((np.array(V), np.array(T), np.array(N), np.ones(len(V)), np.array(P)))
    glb(path, [(name, data)], {i: ("surface", c[-6:]) for i, c in enumerate(colors)})
    model = GLTF2().load(str(path))
    for m in model.materials:
        c = colors[int(m.name.split("_")[0][1:])]
        m.name = "m" + c[:-6] + "_" + c[-6:]
    model.save_binary(str(path))
    subprocess.run(
        [
            sys.executable,
            str(root / "gen/import_glb.py"),
            str(path),
            "--kit",
            name,
            f"--at={x},{z},{yaw}",
        ],
        check=True,
    )
    for a in (V, N, T, P, colors):
        a.clear()


def tower():
    for s in [-1, 1]:
        for t in [-1, 1]:
            box(1.42 * s, 1, 1.38 * t, 0.22, 2.8, 0.22, white)
            rod((s * 1.42, 0.2, t * 1.38), (-s * 1.42, 2.2, t * 1.38), 0.085, teal, 6)
    box(0, 2.3, 0, 4.6, 0.24, 4.5, plank)
    box(0, 2.98, -0.48, 3.3, 1.14, 2.58, teal)
    for j in range(4):
        box(0, 2.6 + 0.21 * j, -0.48, 3.33, 0.034, 2.61, "007858d")
    box(0, 4.12, -0.48, 3.25, 1.17, 2.55, glass)
    for s in [-1, 1]:
        for t in [-1, 1]:
            box(1.62 * s, 4.08, -0.48 + 1.29 * t, 0.12, 1.23, 0.12, white)
        box(0.55 * s, 4.08, 0.81, 0.08, 1.24, 0.09, white)
        for z in [-2, 0, 2]:
            box(2.17 * s, 2.92, z, 0.08, 1, 0.08, white)
        for y in (2.91, 3.4):
            box(2.17 * s, y, 0, 0.09, 0.09, 4.12, white)
            box(1.48 * s, y, 2, 1.43, 0.09, 0.09, white)
        for i in range(2):
            rod((0.76 * s, 2.4 + i, 2), (0.76 * s, 0.08 + i, 5.2), 0.065, white)
        box(0.76 * s, 2.9, 2, 0.08, 1, 0.08, white)
        box(0.76 * s, 0.49, 5.2, 0.08, 1.2, 0.08, white)
    for i in range(10):
        box(0, 2.26 - 0.23 * i, 2.29 + 0.32 * i, 1.49, 0.13, 0.35, plank)
    box(0, 4.79, -0.35, 4.52, 0.2, 3.72, red, -0.07)
    box(0, 4.67, -0.35, 4.56, 0.065, 3.77, white, -0.07)
    box(0, 3.99, 0.823, 0.68, 0.58, 0.05, white)
    for s in (-1, 1):
        box(1.70 * s, 3.06, -0.48, 0.05, 0.48, 2.35, white)
        for t in (-1, 1):
            rod((1.42 * s, 0.78, 1.38 * t), (1.42 * s, 2.22, -0.18 * t), 0.069, wood, 6)
    buoy(1.48, 2.96, 2.09, 0.35)
    rod((-1, 4.8, -0.6), (-1, 6.5, -0.6), 0.04, metal)
    # Folded signal flag and two rescue cans on the seaward rail.
    for i, offset in enumerate([0, 0.11, 0.055, -0.025]):
        box(-0.85 + i * 0.3, 6.18 - 0.035 * i, -0.6 + offset, 0.31, 0.55, 0.13, gold)
    for x in (-1.67, -1.27):
        box(x, 2.94, 2.09, 0.29, 0.88, 0.18, red)
        box(x, 2.96, 2.19, 0.3, 0.11, 0.03, white)
        box(x, 3.4, 2.08, 0.11, 0.16, 0.12, dark)
    for side in (-1, 1):
        box(1.63 * side, 4.09, -0.48, 0.1, 1.19, 0.085, white)
        box(1.68 * side, 3.52, -0.48, 0.19, 0.08, 2.76, white)
    for w, h in [(1, 0.22), (0.22, 0.8)]:
        box(0, 2.99, 0.844, w, h, 0.06, white)


def yacht():
    # Longitudinal stations taper the bow and raise the sheer.
    stations = [
        (-7, 1.95, 0),
        (-5, 2.32, 0),
        (1, 2.36, 0.08),
        (4, 1.96, 0.18),
        (6, 1.17, 0.35),
        (7.6, 0.06, 0.52),
    ]
    for (z, w, h), (Z, W, H) in zip(stations, stations[1:]):
        for a, b, c in [
            (-0.78, 0.32, "012344d"),
            (0.32, 0.42, teal),
            (0.42, 1.24, white),
            (1.24, 1.32, plank),
        ]:

            def section(t, r, l):
                return [
                    (s * r * (0.85 + 0.11 * y), y + l, t)
                    for s, y in [(-1, a), (1, a), (1, b), (-1, b)]
                ]

            prism(section(z, w, h), section(Z, W, H), c)
        for s in (-1, 1):
            rod((s * w, 1.32 + h, z), (s * w, 2 + h, z), 0.035, metal)
            rod((s * w, 2 + h, z), (s * W, 2 + H, Z), 0.045, metal)
    for s in (-1, 1):
        for i in range(6):
            rod((2.03 * s, 0.8, i - 4), (2.25 * s, 0.8, i - 4), 0.135, glass, 12)
        for z in [-3, -1, 1]:
            rod((1.81 * s, 2.1, z), (1.81 * s, 3.25, z - 0.48), 0.055, white)
        box(1.59 * s, 1.9, -5.4, 0.53, 0.85, 2.3, white)
    box(0, 1.78, -0.44, 3.9, 0.9, 8, white)
    box(0, 2.72, -0.7, 3.6, 1.06, 6.4, glass)
    box(0, 2.7, 2.72, 3.56, 1.27, 0.18, glass, -0.56)
    box(0, 3.32, -1.3, 4.22, 0.19, 7.68, white)
    box(0, 3.68, -0.56, 3, 0.58, 3.4, white)
    box(0, 4.15, 0.92, 3, 0.55, 0.12, glass, -0.44)
    for s in [-1, 1]:
        rod((s * 1.3, 3.42, -2), (s * 1.3, 5.3, -2.7), 0.093, metal)
    box(0, 5.34, -1.3, 3.45, 0.15, 3.95, white)
    rod((0, 5.4, -2), (0, 6.9, -2), 0.05, metal)
    rod((0, 5.55, -2), (0, 5.82, -2), 0.51, white, 14)
    box(0, 6.94, -2, 0.14, 0.14, 0.14, lamp)
    box(0, 1.02, -7.42, 3.76, 0.14, 0.92, plank)
    buoy(1.6, 1.74, -6.65, 0.36)
    # Foredeck cushions, radar bar, running lights and hanging fenders.
    for side in (-1, 1):
        box(0.62 * side, 1.68, 4.67, 1.14, 0.24, 2.03, white, -0.07)
        box(0.62 * side, 1.86, 3.88, 1.1, 0.18, 0.37, teal)
        box(2.08 * side, 3.46, 1.14, 0.15, 0.12, 0.36, red if side > 0 else teal)
        for z in (-4.2, -1.6):
            x = side * 2.43
            rod((x, 0.56, z), (x, 1.35, z), 0.14, white)
            rod((x, 1.35, z), (side * 2.34, 2.02, z), 0.022, dark, 5)
            rod((x, 0.69, z), (x, 0.8, z), 0.145, teal)
    for s in (-1, 1):
        rod((s * 1.76, 2.17, 3.05), (s * 1.76, 3.27, 2.38), 0.064, white)
        rod((s * 1.45, 3.96, 1.06), (s * 1.45, 5.3, 0.51), 0.057, metal)
        rod((s * 1.49, 4.36, 0.82), (s * 1.49, 4.36, -1.72), 0.041, metal)
        box(s * 1.45, 4.15, -0.45, 0.07, 0.43, 2.52, glass)
        for z in (-6.25, -4.35):
            rod((s * 1.57, 2.33, z), (s * 1.57, 2.63, z), 0.034, metal)
        rod((s * 1.57, 2.63, -6.25), (s * 1.57, 2.63, -4.35), 0.034, metal)
    rod((0, 2.17, 3.05), (0, 3.27, 2.38), 0.033, metal)
    box(0, 6.01, -2, 2.05, 0.13, 0.21, white)


def truck():
    box(0, 0.58, 0, 2.25, 0.33, 6.35, dark)
    box(0, 1.81, -0.84, 2.39, 2.48, 4.66, teal)
    box(0, 3.09, -0.84, 2.5, 0.15, 4.8, white)
    box(0, 3.29, -1.85, 1.15, 0.34, 1.26, metal)
    box(0, 1.18, 2.28, 2.31, 1.21, 1.64, white)
    box(0, 2.19, 2.1, 2.22, 0.98, 1.25, glass)
    box(0, 2.7, 2.1, 2.37, 0.17, 1.45, white)
    box(0, 0.62, 3.18, 2.45, 0.24, 0.26, metal)
    for i in range(4):
        box(0, 0.9 + i * 0.11, 3.12, 1.16, 0.07, 0.08, dark)
    for s in (-1, 1):
        for z in (-2.18, 2.18):
            wheel(s * 1.13, 0.48, z, 0.48, white)
        box(s * 1.09, 2.17, 2.69, 0.1, 1, 0.09, white)
        box(s * 0.86, 1.16, 3.13, 0.36, 0.23, 0.09, lamp)
        box(s * 1.2, 1.14, -0.84, 0.04, 0.17, 4.6, gold)
        box(s * 1.2, 1.31, -0.84, 0.04, 0.1, 4.6, white)
        box(s * 1.23, 2.28, 2.43, 0.23, 0.34, 0.15, dark)
    box(1.21, 2.09, -0.88, 0.07, 1.26, 3.7, dark)
    box(1.45, 1.49, -0.88, 0.61, 0.1, 3.86, plank)
    for i in range(13):
        color = red if i % 2 else white
        box(1.72, 2.83, -2.8 + 0.32 * i, 1.1, 0.1, 0.32, color)
        box(2.22, 2.69, -2.8 + 0.32 * i, 0.1, 0.28, 0.32, color)
    for i in range(3):
        rod(
            (1.54, 1.54, i * 0.17), (1.54, 1.78, i * 0.17), 0.066, [red, gold, white][i]
        )
    box(1.26, 2.11, -2.14, 0.04, 0.98, 0.92, dark)
    box(1.278, 1.96, -0.34, 0.08, 0.044, 2.47, metal)
    for i in range(6):
        box(1.29, 2.05, -0.99 + 0.29 * i, 0.116, 0.14, 0.255, metal)
        box(1.29, 2.119, -0.99 + 0.29 * i, 0.132, 0.025, 0.268, dark)
    for s in (-1, 1):
        for z in (-2.18, 2.18):
            for j in range(8):
                a = (j + 0.5) * pi / 8
                box(
                    s * 1.23,
                    0.48 + 0.55 * sin(a),
                    z + 0.55 * cos(a),
                    0.22,
                    0.22,
                    0.058,
                    dark,
                    -a,
                )
        rod((s * 1.10, 2.08, 2.45), (s * 1.26, 2.18, 2.45), 0.034, metal)
    for z in (-2.73, 0.93):
        rod((1.28, 1.91, z), (2.12, 2.79, z), 0.018, metal)
    # Service-window frame, sliding panes and under-awning lighting.
    for z in (-2.72, -1.6, 0.93):
        box(1.26, 2.14, z, 0.09, 1.21, 0.07, metal)
    box(1.26, 2.66, -0.34, 0.06, 0.12, 2.5, teal)
    for z in (-1.22, -0.36, 0.52):
        box(1.61, 2.74, z, 0.16, 0.09, 0.48, lamp)
    for side in (-1, 1):
        box(side * 1.08, 1.15, -3.19, 0.14, 0.46, 0.1, red)
        box(side * 1.21, 1.75, 2.05, 0.06, 0.07, 0.27, metal)
    # Roof taco with twin shells and a scalloped lettuce edge.
    for s in (-1, 1):
        arc = [
            (0.28 * s, 3.17 + 0.76 * sin(i * pi / 12), -0.34 + 0.98 * cos(i * pi / 12))
            for i in range(13)
        ]
        prism(arc, [(x + 0.085, y, z) for x, y, z in arc], gold)
    for i in range(9):
        rod(
            (-0.2, 3.23 + 0.65 * sin(i * pi / 8), -0.34 + 0.91 * cos(i * pi / 8)),
            (0.25, 3.23 + 0.65 * sin(i * pi / 8), -0.34 + 0.91 * cos(i * pi / 8)),
            0.17,
            "06cbb46" if i % 2 else red,
        )


def shack():
    for s in [-1, 1]:
        for z in [-2.4, 0, 2.4]:
            box(3.14 * s, 0, z, 0.26, 2.4, 0.26, wood)
        box(3 * s, 2.56, -0.6, 0.14, 2.85, 4.6, teal)
        box(3.2 * s, 2.55, 2.94, 0.16, 2.91, 0.16, white)
        box(3.2 * s, 3.9, 2.61, 0.16, 0.17, 1.82, white)
        box(3.2 * s, 1.86, 2.62, 0.13, 0.14, 1.84, white)
        box(1.76 * s, 4.33, -0.56, 3.6, 0.2, 5.9, "12bb5235")
    box(0, 1.03, 0, 7.7, 0.25, 7, plank)
    box(0, 2.58, -0.6, 6, 2.86, 4.54, wood)
    for i in range(21):
        box(
            -2.86 + i * 0.286, 2.58, 1.7, 0.263, 2.8, 0.09, teal if i % 3 else "0089792"
        )
    box(-1.43, 2.27, 1.78, 1.3, 2.25, 0.12, white)
    box(-1.43, 2.22, 1.86, 1.1, 2.14, 0.08, red)
    box(1.25, 2.69, 1.79, 2.25, 1.3, 0.12, white)
    for x in [0.75, 1.75]:
        box(x, 2.69, 1.87, 0.91, 1.06, 0.08, lamp)
    box(1.25, 2.69, 1.94, 2.06, 0.075, 0.08, white)
    box(0, 3.92, 2.63, 7.17, 0.15, 1.87, "12a44032", 0.13)
    box(0, 4.15, -0.56, 6.4, 0.32, 4.7, white)
    for i in range(5):
        box(-1.43, 0.96 - 0.21 * i, 3.65 + 0.34 * i, 1.66, 0.18, 0.37, wood)
    for i in range(3):
        box(
            2.1,
            0.0 + 1.49 + 0.67 * (i // 2),
            2.32 + 0.65 * (i % 2),
            0.67,
            0.66,
            0.62,
            wood,
        )
    box(0, 3.76, 3.59, 3.91, 0.61, 0.112, wood)
    for x in (-1.55, 1.55):
        rod((x, 3.97, 3.49), (x, 4.27, 3.36), 0.035, metal)
    for i in range(3):
        for h in (-0.255, 0.255):
            box(
                2.10,
                1.49 + 0.67 * (i // 2) + h,
                2.32 + 0.65 * (i % 2),
                0.716,
                0.073,
                0.665,
                plank,
            )
    # Support the steps over the water, and dress the porch with a bait lamp.
    for x in (-2.11, -0.75):
        box(x, -1.2, 4.94, 0.16, 2.7, 0.16, wood)
        rod((x, 0.08, 5.08), (x, 1.1, 3.45), 0.09, wood, 4)
    box(-1.04, 2.21, 1.93, 0.11, 0.11, 0.09, metal)
    rod((-0.39, 3.35, 2.29), (-0.39, 3.94, 2.29), 0.035, dark)
    rod((-0.39, 3.06, 2.29), (-0.39, 3.37, 2.29), 0.13, lamp)
    box(-0.39, 3.39, 2.29, 0.43, 0.08, 0.43, dark)
    for x in (0.02, 2.48):
        for j in range(6):
            box(x, 2.2 + j * 0.19, 1.84, 0.37, 0.15, 0.1, white, 0.27)
    buoy(3.16, 2.36, 3.08, 0.46)
    rod((-2.4, 1.2, 2.94), (-3.02, 5.9, 3.8), 0.04, dark)


def cab(x, y, z):
    box(x, y, z, 1.23, 1.46, 1.5, glass)
    box(x, y + 0.79, z, 1.41, 0.15, 1.68, orange)
    for s in [-1, 1]:
        for t in [-1, 1]:
            box(x + s * 0.6, y, z + t * 0.73, 0.092, 1.54, 0.092, dark)
        box(x + s * 0.44, y + 0.76, z + 0.86, 0.21, 0.15, 0.11, lamp)
        box(x + s * 0.625, y - 0.31, z, 0.056, 0.066, 1.46, dark)
        box(x + s * 0.625, y, z - 0.31, 0.054, 1.44, 0.047, dark)
        rod(
            (x + s * 0.6, y + 0.56, z + 0.64),
            (x + s * 0.9, y + 0.56, z + 0.64),
            0.026,
            metal,
        )
        box(x + s * 0.9, y + 0.44, z + 0.64, 0.16, 0.29, 0.07, dark)
    rod(
        (x - 0.45, y - 0.67, z + 0.765), (x + 0.12, y + 0.12, z + 0.765), 0.017, dark, 5
    )
    rod((x - 0.1, y - 0.2, z + 0.785), (x + 0.29, y + 0.44, z + 0.785), 0.026, dark, 5)
    rod((x, y + 0.88, z), (x, y + 1.1, z), 0.14, red)


def engine(x, y, z):
    rod((x, y, z), (x, y + 0.78, z), 0.076, dark)
    rod((x, y + 0.74, z), (x, y + 0.93, z - 0.15), 0.075, dark)
    rod((x, y + 0.07, z), (x, y + 0.5, z), 0.113, metal)
    for i in range(7):
        box(0, y + 0.005, z + 0.11 * i - 0.33, 1.14, 0.045, 0.052, rubber)


def excavator():
    engine(0.93, 2.395, -1.27)
    for s in [-1, 1]:
        box(1.18 * s, 0.52, 0, 0.67, 0.96, 4.3, rubber)
        for i in range(5):
            rod(
                (s * 1.47, 0.5, i * 0.8 - 1.6),
                (s * 1.58, 0.5, i * 0.8 - 1.6),
                0.34,
                dark,
                12,
            )
        for i in range(16):
            box(1.18 * s, 1, i * 0.27 - 2, 0.71, 0.09, 0.16, dark)
    rod((0, 0.64, 0), (0, 1.24, 0), 1.14, dark, 16)
    box(0, 1.51, -0.27, 2.96, 0.65, 3.58, orange)
    box(0, 2, -1.23, 2.9, 0.79, 1.61, gold)
    for s in (-1, 1):
        for i in range(15):
            box(1.514 * s, 0.52, 0.27 * i - 1.89, 0.036, 0.91, 0.066, dark)
    cab(-0.77, 2.52, 0.51)
    for i in range(6):
        box(0.77, 1.96 + i * 0.087, -2.05, 1.08, 0.046, 0.065, dark)
    for s in [-1, 1]:
        x = 0.38 + s * 0.22
        for a, b in [
            ((1.83, 0.63), (4.71, 1.96)),
            ((4.71, 1.96), (5.23, 3.68)),
            ((5.23, 3.68), (1.12, 4.42)),
        ]:
            rod((x, *a), (x, *b), 0.218, orange, 6)
        rod((x, 1.73, 1.45), (x, 3.69, 2.06), 0.1, dark)
        rod((x, 3.69, 2.06), (x, 4.89, 2.42), 0.065, metal)
    for y, z in [(1.83, 0.63), (4.71, 1.96), (5.23, 3.68), (1.12, 4.42)]:
        rod((-0.19, y, z), (0.94, y, z), 0.165, dark)
    box(0.38, 0.87, 4.65, 1.44, 1.28, 0.28, dark, -0.33)
    box(0.38, 0.29, 4.21, 1.44, 0.18, 1.18, dark)
    for i in range(5):
        box(-0.21 + 0.3 * i, 0.24, 3.5, 0.16, 0.13, 0.45, metal)


def roller():
    engine(-0.87, 1.995, -1.97)
    box(0, 1.1, -0.72, 2.4, 0.94, 3.76, orange)
    box(0, 1.73, -1.91, 2.27, 0.53, 1.2, gold)
    cab(0, 2.28, -0.71)
    rod((-1.34, 0.87, 1.7), (1.34, 0.87, 1.7), 0.87, metal, 24)
    for s in [-1, 1]:
        wheel(s * 1.12, 0.72, -1.78, 0.72, gold)
        box(1.42 * s, 0.87, 1.25, 0.18, 0.32, 2.6, gold)
        rod((1.29 * s, 0.87, 1.7), (1.59 * s, 0.87, 1.7), 0.33, dark, 12)
    box(0, 0.92, 2.69, 3, 0.23, 0.14, orange)
    for i in range(8):
        box(i * 0.35 - 1.22, 0.92, 2.77, 0.15, 0.22, 0.04, dark)


if __name__ == "__main__":
    tower()
    save("lifeguard", 358, 73, pi / 2)
    yacht()
    save("yacht", 369, 329)
    truck()
    save("foodtruck", 349, 74, pi)
    shack()
    save("fishshack", -504, 56)
    excavator()
    save("excavator", -14, -479, pi / 2)
    roller()
    save("roller", 10, -479, -pi / 2)
