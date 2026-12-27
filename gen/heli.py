"""The helicopter: smooth closed skin, cabin, skids and rotors. Windows, doors and livery are painted in site/js/heli.js.
Run: python3 gen/heli.py  ->  site/js/helimesh.js
Parts: 0 skin 2 black 3 metal 4 lamp 6 cabin 7 seats"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sdf import *
A = lambda p: np.concatenate([np.abs(p[:, :1]), p[:, 1:]], 1)
def egg(p, k=0):
    d = smin(ell(p, (0, 1.44, .62), (.94 - k, .90 - k, 1.78 - k)), ell(p, (0, 1.56, -.55), (.88 - k, .92 - k, 1.42 - k)), .4)
    return smax(d, (.64 + k) - p[:, 1], .20)
def skin(p):
    d = smin(egg(p), ell(p, (0, 2.30, -.80), (.44, .34, 1.30)), .22)                      # engine cowl
    d = smin(d, cap(p, (0, 1.80, -1.45), (0, 2.02, -6.05), .36, .115), .42)               # tail boom
    fin = np.array([(-5.35, 2.02), (-5.86, 3.12), (-6.34, 3.12), (-6.20, 2.02), (-6.36, 1.20), (-6.02, 1.20), (-5.80, 1.86)])
    d = smin(d, smax(poly(p[:, 2], p[:, 1], fin) + .02, np.abs(p[:, 0]) - .042, .04) - .012, .10)
    q = A(p); tail = np.minimum(rbox(p, (0, 2.0, -4.72), (.98, .026, .20), .025), rbox(q, (.98, 2.04, -4.76), (.022, .27, .25), .02))
    return smin(d, tail, .07)
def skids(p):
    q = A(p); d = np.minimum(cap(q, (1.02, .055, -1.45), (1.02, .055, 1.45), .048), cap(q, (1.02, .055, 1.45), (1.02, .30, 1.92), .048))
    for z in (-.78, .92): d = np.minimum(d, smin(cap(q, (.45, .80, z), (.92, .62, z), .042), cap(q, (.92, .62, z), (1.02, .08, z), .038), .05))
    return d
def mast(p): return np.minimum.reduce([smax(np.hypot(p[:, 0], p[:, 2] + .30) - .075, np.abs(p[:, 1] - 2.78) - .30, .01), ell(p, (0, 3.02, -.30), (.24, .085, .24)), smax(np.hypot(p[:, 0], p[:, 2] + .30) - .16, np.abs(p[:, 1] - 2.68) - .035, .01)])
def blade(p): # one of four, along +x from the hub, slightly drooped
    x = p[:, 0]; y = p[:, 1] - .02 + .010 * np.maximum(x - .3, 0) ** 1.3; w = np.interp(x, [.2, .5, .8, 4.55, 4.7], [.05, .06, .135, .125, .09])
    return np.maximum(smax(np.abs(p[:, 2]) - w, np.abs(y) - (.022 - .010 * (p[:, 2] / .14) ** 2), .008), np.maximum(.16 - x, x - 4.7))
def body():
    b = Bag(); occ = lambda p: np.minimum(skin(p), skids(p))
    b.add(mesh(skin, (-1.15, .5, -6.6), (1.15, 3.3, 2.6), .034, 9500, occ=occ, aor=.3, e=.006), 0)
    b.add(mesh(skids, (-1.25, -.05, -1.7), (1.25, .95, 2.1), .017, 2600, occ=occ, aor=.2, e=.004), 2)
    b.add(mesh(mast, (-.3, 2.4, -.65), (.3, 3.15, .05), .014, 1100, occ=lambda p: np.minimum(mast(p), skin(p)), aor=.12), 3)
    lamp = lambda p: ell(p, (0, .70, 1.62), (.15, .11, .17)); b.add(mesh(lamp, (-.2, .5, 1.4), (.2, .9, 1.85), .014, 380), 4)
    # cabin: floor and rear wall, instrument panel, four seats, all inside the skin
    ins = lambda p: egg(p, .07)
    room = lambda p: smax(np.minimum(np.minimum(.90 - p[:, 1] + 0 * p[:, 0], 9.) * -1 * -1, 9.), ins(p), .02)
    floor = lambda p: smax(p[:, 1] - .93, ins(p), .02); b.add(mesh(floor, (-1, .6, -2.1), (1, 1.0, 2.4), .03, 900), 6)
    wall = lambda p: smax(np.abs(p[:, 2] + 1.42) - .03, ins(p), .02); b.add(mesh(wall, (-1, .6, -1.5), (1, 2.6, -1.34), .024, 500), 6)
    dash = lambda p: smin(rbox(p, (0, 1.16, 1.42), (.56, .13, .10), .07), rbox(p, (0, 1.0, 1.36), (.13, .14, .14), .05), .08); b.add(mesh(dash, (-.7, .8, 1.15), (.7, 1.4, 1.65), .017, 900), 6)
    def seats(p):
        q = A(p); d = 9 * np.ones(len(p))
        for z in (.34, -.78): d = np.minimum(d, smin(rbox(q, (.42, 1.06, z), (.24, .09, .24), .07), rbox(q, (.42, 1.44, z - .29 - .10 * (0)), (.23, .36, .065), .06), .09))
        return smin(d, 9 * np.ones(len(p)), .01)
    b.add(mesh(seats, (-.75, .9, -1.25), (.75, 1.9, .7), .021, 2600, occ=lambda p: np.minimum(seats(p), floor(p)), aor=.14), 7)
    print('helicopter', b.c); return b
def rotor():
    b = Bag(); v, t, n, a = mesh(blade, (.1, -.2, -.2), (4.75, .12, .2), .016, 420, e=.003)
    for k in range(4):
        c, s = np.cos(k * np.pi / 2), np.sin(k * np.pi / 2); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); b.add((v @ R.T, t, n @ R.T, a), 2)
    print('rotor', b.c); return b
def tail():
    b = Bag()
    for k in range(3):
        c, s = np.cos(k * 2.0944), np.sin(k * 2.0944); f = lambda p: smax(np.maximum(np.abs(p[:, 0]) - .012, np.abs(p[:, 1] * c - p[:, 2] * s) - .052), np.maximum(.04 - (p[:, 1] * s + p[:, 2] * c), (p[:, 1] * s + p[:, 2] * c) - .78), .01); b.add(mesh(f, (-.03, -.85, -.85), (.03, .85, .85), .013, 130), 2)
    hub = lambda p: ell(p, (0, 0, 0), (.07, .085, .085)); b.add(mesh(hub, (-.09, -.1, -.1), (.09, .1, .1), .014, 160), 3); print('tail rotor', b.c); return b
if __name__ == '__main__':
    o = dict(m=pack(body()), r=pack(rotor()), t=pack(tail())); s = 'export default ' + json.dumps(o, separators=(',', ':'))
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../site/js/helimesh.js'), 'w').write(s); print(round(len(s) / 1e3), 'KB')
