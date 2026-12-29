# The same sign as flat coloured triangles, for the ones that stand on the beach (site/js/signart.js). usage: python3 sign_mesh.py <print.svg folder>
import re, sys, math, json, base64, cv2, numpy as np, mapbox_earcut as earcut
D = sys.argv[1].rstrip('/') + '/'; W, H = 3200, 1560; s = open(D + 'print.svg').read(); hx, hy, hw = map(float, open(D + 'hole.txt').read().split())
paths = re.findall(r'<path fill="(#\w+)" d="([^"]+)"', s)
def contours(d, n=4, eps=3.2):
    out = []; cur = []; p = (0, 0); T = re.findall(r'[MLHVQCZz]|-?\d+(?:\.\d+)?', d); i = 0; c = ''
    def num():
        nonlocal i; v = float(T[i]); i += 1; return v
    while i < len(T):
        if re.match(r'[A-Za-z]', T[i]): c = T[i]; i += 1
        if c in 'Zz': out.append(cur); cur = []; continue
        if c == 'M':
            if cur: out.append(cur)
            p = (num(), num()); cur = [p]; c = 'L'
        elif c == 'L': p = (num(), num()); cur.append(p)
        elif c == 'H': p = (num(), p[1]); cur.append(p)
        elif c == 'V': p = (p[0], num()); cur.append(p)
        elif c == 'Q': a = (num(), num()); b = (num(), num()); cur += [((1-t)**2*p[0]+2*t*(1-t)*a[0]+t*t*b[0], (1-t)**2*p[1]+2*t*(1-t)*a[1]+t*t*b[1]) for t in (k/n for k in range(1, n+1))]; p = b
        elif c == 'C': a = (num(), num()); b = (num(), num()); e = (num(), num()); cur += [((1-t)**3*p[0]+3*t*(1-t)**2*a[0]+3*t*t*(1-t)*b[0]+t**3*e[0], (1-t)**3*p[1]+3*t*(1-t)**2*a[1]+3*t*t*(1-t)*b[1]+t**3*e[1]) for t in (k/n for k in range(1, n+1))]; p = e
    if cur: out.append(cur)
    res = []
    for q in out: # as few points as the outline needs
        a = cv2.approxPolyDP(np.array(q, np.float32).reshape(-1, 1, 2), eps, True).reshape(-1, 2).astype(float)
        if len(a) > 2: res.append(a)
    return res
area = lambda a: .5 * float(np.sum(a[:, 0] * np.roll(a[:, 1], -1) - np.roll(a[:, 0], -1) * a[:, 1]))
def inside(p, a): x, y = p; r = False; n = len(a); j = n - 1; return bool(sum(((a[i][1] > y) != (a[i-1][1] > y)) and (x < (a[i-1][0]-a[i][0])*(y-a[i][1])/(a[i-1][1]-a[i][1]+1e-9)+a[i][0]) for i in range(n)) % 2)
def fill(d, n, eps):
    C = contours(d, n, eps); big = max(C, key=lambda a: abs(area(a))); sg = np.sign(area(big)); O = [a for a in C if np.sign(area(a)) == sg]; HH = [a for a in C if np.sign(area(a)) != sg]; V, I = [], []
    for o in O:
        hs = [h for h in HH if inside(h[0], o)]; pts = np.concatenate([o] + hs); ends = np.cumsum([len(o)] + [len(h) for h in hs]).astype(np.uint32); t = earcut.triangulate_float64(pts, ends).reshape(-1, 3); b = sum(len(v) for v in V); V.append(pts); I.append(t + b)
    return np.concatenate(V), np.concatenate(I)
L = []
def add(c, V, I, z):   # wound so that the front looks at +z once y points up
    V = np.array(V, float); I = np.array(I); a, b, c_ = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; cr = (b[:, 0]-a[:, 0])*(c_[:, 1]-a[:, 1])-(b[:, 1]-a[:, 1])*(c_[:, 0]-a[:, 0]); I = np.where((cr > 0)[:, None], I[:, ::-1], I); L.append((c, V, I, z))
rc = 62; cor = lambda cx, cy, a0: [(cx + rc * math.cos(a0 + k * math.pi / 8), cy + rc * math.sin(a0 + k * math.pi / 8)) for k in range(5)]
plate = np.array(cor(W - rc, H - rc, 0) + cor(rc, H - rc, math.pi / 2) + cor(rc, rc, math.pi) + cor(W - rc, rc, 1.5 * math.pi)); add('#e9e3d6', plate, earcut.triangulate_float64(plate, np.array([len(plate)], np.uint32)).reshape(-1, 3), 0)
add('#c23a1c', [(0, 70), (W, 70), (W, 402), (0, 402)], [(0, 1, 2), (0, 2, 3)], 1)
for k, (c, d) in enumerate(paths): V, I = fill(d, 5, [3, 5, 4, 3][k]); add({'#f3efe6': '#e9e3d6', '#d63a17': '#c23a1c'}.get(c, '#1b1d20'), V, I, 2)
r = hw * .245; torn = lambda a: r * 1.16 * (1 + .42 * abs(math.sin(a * 4.5 + 1.1)) ** 3 + .20 * math.sin(a * 3 + 2) + .10 * math.sin(a * 11)); A = [k / 54 * math.tau - math.pi for k in range(54)]
star = [(hx, hy)] + [(hx + math.cos(a) * torn(a), hy + math.sin(a) * torn(a)) for a in A]; add('#8d9296', star, [(0, k + 1, (k + 1) % 54 + 1) for k in range(54)], 3)
disc = [(hx, hy)] + [(hx + math.cos(a) * r * .98, hy + math.sin(a) * r * .98) for a in A[::3]]; add('#0b0c0e', disc, [(0, k + 1, (k + 1) % 18 + 1) for k in range(18)], 4)
out = [{'c': c, 'z': z, 'p': base64.b64encode(np.round(V).astype('<i2').tobytes()).decode(), 'i': base64.b64encode(I.astype('<u2').tobytes()).decode()} for c, V, I, z in L]; n = sum(len(I) for _, _, I, _ in L)
open(D + '../../home/claude/vice/site/js/signart.js' if 0 else sys.argv[2], 'w').write('// the beach sign as triangles, made by gen/ui/sign_mesh.py: colour, layer, points (x right, y down, 3200 x 1560) and corners\nexport default ' + json.dumps(out, separators=(',', ':')) + ';\n'); print(n, 'triangles', sum(len(V) for _, V, _, _ in L), 'points')
