"""where eyes, lips, nose and chin are: a picture of the head from the front, and the points the face finder sees on it"""
from retopo import *
from view import view, textured, flat
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
from PIL import Image
import subprocess, pathlib

import os; PY = os.environ.get('GUEST_PY', '/home/claude/ogcd/py312/bin/python')
OVAL = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
UPR, LOR = [33, 246, 161, 160, 159, 158, 157, 173, 133], [33, 7, 163, 144, 145, 153, 154, 155, 133]; UPL, LOL = [263, 466, 388, 387, 386, 385, 384, 398, 362], [263, 249, 390, 373, 374, 380, 381, 382, 362]
LIPS = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146, 78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]; BROW = [70, 63, 105, 66, 107, 55, 65, 52, 53, 46, 300, 293, 334, 296, 336, 285, 295, 282, 283, 276]; NOSE = [1, 2, 4, 5, 6, 195, 197, 168, 98, 327, 48, 278, 115, 344, 19, 94]; CHEEK = [50, 280, 205, 425, 117, 346, 187, 411, 207, 427, 216, 436, 101, 330, 118, 347]; TOP = [151, 9, 8, 108, 337, 69, 299]; CHIN = [152, 148, 377, 176, 400, 149, 378, 199, 200, 208, 428]
ALL = UPR + LOR[1:-1] + UPL + LOL[1:-1] + LIPS + BROW + NOSE + CHEEK + TOP + CHIN
def find(jobs): subprocess.run([PY, str(pathlib.Path(__file__).with_name('land.py'))] + [q for j in jobs for q in j], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL, check=True)
class Rays:
    def __init__(s, V, T): s.S = rs.EmbreeScene(); TriangleMesh(s.S, V[T].astype(np.float32)); s.V, s.T = V, T
    def front(s, xy): # -> the frontmost place over every x, y (nan where there is none), and the triangle
        xy = np.asarray(xy, float); o = np.stack([xy[:, 0], xy[:, 1], np.full(len(xy), 50.)], 1).astype(np.float32); d = np.tile(np.array([[0, 0, -1.]], np.float32), (len(xy), 1)); r = s.S.run(o, d, output=1); z = np.where(r['primID'] >= 0, 50 - r['tfar'], np.nan); return np.concatenate([xy, z[:, None]], 1), r['primID'], np.stack([1 - r['u'] - r['v'], r['u'], r['v']], 1)
def of_guest(g, n, fresh=False): # -> 478 x 3 in metres
    V, T, h = g['V'], g['T'], g['J']['head']; f, o = WK + n + '_face.png', WK + n + '_land.json'; hv = V[V[:, 1] > h[1] + .05]; x0 = np.median(hv[:, 0]); top = hv[:, 1].max(); box = (x0 - .16, x0 + .16, top - .30, top + .02)
    if fresh or not os.path.exists(o): im = view(V, T, textured(T, g['UV'], g['N'], np.asarray(g['im']['d']), .92), box=box, W=1024); Image.fromarray(im).save(f); find([(f, o)])
    L = json.load(open(o)); assert L, 'no face found: ' + n; L = np.array(L); s = (box[1] - box[0]) / 1024; xy = np.stack([box[0] + L[:, 0] * s, box[3] - L[:, 1] * s], 1); return Rays(V, T).front(xy)[0]
def of_base(P, J, key): # the same points on the bare base body, painted just enough to be seen; decimetres
    from fit import body_faces; import mh
    BT = body_faces(); e = (J['eye_l'] + J['eye_r']) / 2; o = WK + f'base_{key}.json'; box = (-1.5, 1.5, e[1] - 1.7, e[1] + 1.3)
    if not os.path.exists(o):
        C = np.tile([.80, .60, .50], (len(P), 1)); u, v = np.meshgrid(np.linspace(0, np.pi, 24), np.linspace(0, 2 * np.pi, 40)); s = np.stack([np.sin(u) * np.cos(v), np.sin(u) * np.sin(v), np.cos(u)], -1).reshape(-1, 3); ix = np.arange(len(s)).reshape(40, 24); q = [(ix[a, b], ix[(a + 1) % 40, b], ix[(a + 1) % 40, b + 1], ix[a, b + 1]) for a in range(40) for b in range(23)]; st = np.array([t for a, b, c, d in q for t in ((a, b, c), (a, c, d))]); A, B, D, k0 = [P], [BT], [C], len(P); br = (np.abs(np.abs(P[:, 0]) - .33) < .21) & (np.abs(P[:, 1] - e[1] - .19) < .035) & (P[:, 2] > e[2] - .2); C[br] = [.25, .17, .12]
        for k in 'lr': A.append(J['eye_' + k] + s * .165); B.append(st + k0); D.append(np.where((s[:, 2] > .90)[:, None], [.10, .08, .07], [.92, .92, .90])); k0 += len(s)
        T = np.concatenate(B); f = WK + f'base_{key}.png'; Image.fromarray(view(np.concatenate(A), T, flat(T, np.concatenate(D)), box=box, W=1000)).save(f); find([(f, o)])
    L = np.array(json.load(open(o))); s = 3. / 1000; return Rays(P, BT).front(np.stack([box[0] + L[:, 0] * s, box[3] - L[:, 1] * s], 1))[0]
