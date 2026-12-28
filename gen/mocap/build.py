"""Real people's movement for the game: python3 build.py   (needs the CMU recordings, see README.md)
Reads site/js/clips.js, swaps in the captured clips and writes it back. Running it again gives the same file."""
import sys, json, zlib, base64
from loops import *; from hands import pose
OUT = f'{SITE}/clips.js'; K = NC * 4 + 3
def unpack():
    z = zlib.decompress(base64.b64decode(C['z'])); o = 0; D = {}
    for k, (n, d, loop, sp) in C['clips'].items():
        q = np.zeros((n, K), int)
        for c in range(K): a = np.frombuffer(z, np.uint8, n, o).astype(int) | (np.frombuffer(z, np.uint8, n, o + n).astype(int) << 8); v = np.cumsum(a) & 65535; q[:, c] = np.where(v > 32767, v - 65536, v); o += 2 * n
        D[k] = [n, d, loop, sp, q]
    return D
D = unpack(); META = C.get('real', [])
def put(k, c, loop=1, n=None):
    q, p = c['q'], c['p']; m = len(q)
    if n and n != m: Q, R = (np.concatenate([q, q[:1]]), np.concatenate([p, p[:1]])) if loop else (q, p); q, p = resample(cont(Q), R, np.arange(n) / n * m if loop else np.linspace(0, m - 1, n)); m = n
    J = c['J']; D[k] = [m, round(float(c['d']), 4), loop, round(float(c['v']), 3), np.hstack([np.round(cont(q) * 32767).astype(int).reshape(m, -1), np.round((p - [0, J[0][1], 0]) / J[0][1] * 16000).astype(int)])]
    if k not in META: META.append(k)
    W, P = fk(J, q2m(q), p); hd = W[:, BI['head']]; ch = W[:, BI['spine_03']]; print(f'{k:8s} {m:3d} frames {c["d"]:5.2f}s  speed {c["v"]:4.2f}  stride {c["v"] * c["d"]:4.2f}  hips {p[:, 1].mean():.3f}  lean {np.degrees(np.arctan2(ch[:, 2, 1], ch[:, 1, 1])).mean():+5.1f}  gaze {np.degrees(np.arcsin(hd[:, 1, 2])).mean():+5.1f}  lowest foot {min((P[:, BI[b], 1] - J[BI[b]][1]).min() for b in ("foot_l", "foot_r", "ball_l", "ball_r")):+.3f}')
# ---- walking and running, slowest first. Every stride starts with the left foot furthest forward
def walk(n, look=.7, pitch=-3., **k): return gaze(floor(tall(stride(Take(n, **{'palm': 35, **k})))), look, pitch) # the recordings put the hips a little too far ahead of the feet
put('walk', walk('39_01')); put('walk2', walk('07_01')); put('walk3', walk('137_29', lean=-2)); put('walkF', walk('91_57', who='wren')); put('walkC', walk('91_23', who='wren')); put('walkU', walk('82_12', who='wren'))
put('brisk', walk('07_12')); s35, s16 = sole('35_01'), sole('16_15')
put('jog', gaze(floor(tall(stride(Take('35_22', sole=s35, air=.6)), -.03, .99, .02), 45), .7)); r = gaze(tall(stride(Take('16_45', sole=s16, air=.6)), -.03, .99, .02), .7); put('run', floor(wild(r, {'thigh': 1.08, 'upperarm': 1.1}), 45))
put('sprint', gaze(floor(bend(wild(r, {'thigh': 1.32, 'calf': 1.12, 'upperarm': 1.55, 'lowerarm': 1.1, 'spine_03': 1.2}), {'pelvis': (4, 0, 0)}), 40), .7, 1.)) # nobody sprints in a small studio: the same runner, with everything a third bigger
# ---- standing
def stand(n, d, fps=10, look=.6, pitch=-2., back=-.06, **k): t = {x: k.pop(x) for x in list(k) if x in ('blend', 'hz')}; return gaze(plant(tall(still(Take(n, travel=0, hz=4, **k), d, fps=fps, **t), back, .994)), look, pitch)
put('idle', stand('82_08', 6.5, b=9.2, palm=30, back=-.08)); put('look', stand('77_02', 6, b=7.9, palm=30)); put('idleF', stand('113_21', 9.4, b=11.4, who='wren', palm=35, look=.45)); put('hips', stand('137_37', 6, a=24.6, b=32.2, who='wren')); put('clasp', stand('111_28', 9, a=4.7, b=16, who='wren'))
# ---- keeping low
c = floor(wild(lower(floor(stride(Take('136_09', lean=-14))), .17), {'thigh': 1.35, 'calf': 1.12})); put('crouchF', gaze(c, .7), n=32); put('crouch', gaze(lower(plant(still(Take('140_07', travel=0, hz=4), 5, fps=10)), .17), .8))
# ---- gestures
def act(n, a, b, who='cal', fps=24, hz=9, **k): t = Take(n, who=who, a=a, b=b, travel=0, hz=hz, **k); q = cont(m2q(t.L)); m = int(round((b - a) * fps)) + 1; q, p = resample(q, t.p - [t.p[0, 0], 0, t.p[0, 2]], np.linspace(0, t.n - 1, m)); return dict(q=q, p=p, d=(b - a), v=0., J=t.J)
put('wave', act('143_25', 2.95, 5.0, hand=.8), loop=0)
# ---- the hand-made clips that stay, lined up with the captured ones
old = {k: v for k, v in D.items() if k in ('jogB', 'jogL', 'jogR')}
if not C.get('jogs'):
    for k, v in old.items(): n = v[0]; q = v[4]; t = (np.arange(n) + .882 * n) % n; i = np.floor(t).astype(int); f = (t - i)[:, None]; A = q[i].astype(float); B = q[(i + 1) % n].astype(float); s = np.sign((A[:, :NC * 4].reshape(n, NC, 4) * B[:, :NC * 4].reshape(n, NC, 4)).sum(-1)); s[s == 0] = 1; B[:, :NC * 4] = (B[:, :NC * 4].reshape(n, NC, 4) * s[..., None]).reshape(n, -1); v[4] = np.round(A * (1 - f) + B * f).astype(int)
for k in ('jogLL', 'jogLR', 'sprintX'): D.pop(k, None)
H = dict(C['hands']); H['easy'] = pose(((6, 20, 12), (10, 26, 15), (13, 29, 17), (14, 28, 17)), (-4, 0, 7, 11), ((-6, 22, 0), (0, 10, 0), (4, 6, 0))); H['loose'] = pose(((16, 34, 20), (20, 40, 24), (23, 42, 25), (24, 40, 24)), (-4, 0, 7, 11), ((-4, 26, 0), (6, 14, 0), (10, 10, 0))); H['run'] = pose(((34, 52, 30), (38, 56, 34), (41, 56, 34), (42, 52, 32)), (-4, 0, 7, 11), ((2, 28, 0), (12, 18, 0), (16, 14, 0)))
blob = []
for k, (n, d, loop, sp, q) in D.items():
    s = q.copy(); Q = s[:, :NC * 4].reshape(n, NC, 4); f = np.sign((Q[:-1] * Q[1:]).sum(-1)); f[f == 0] = 1; Q[1:] *= np.cumprod(f, 0)[..., None].astype(int)
    for c in range(K): x = np.diff(s[:, c], prepend=0) & 65535; blob += [(x & 255).astype(np.uint8).tobytes(), (x >> 8).astype(np.uint8).tobytes()]
z = zlib.compress(b''.join(blob), 9); o = {**{k: v for k, v in C.items() if k != 'z'}, 'clips': {k: v[:4] for k, v in D.items()}, 'hands': H, 'real': META, 'jogs': 1}
open(OUT, 'w').write("// Movement. Clips listed in 'real' are motion captured from real people (CMU Graphics Lab, mocap.cs.cmu.edu), put on the game's skeleton by gen/mocap/build.py; the rest is Quaternius' Universal Animation Library 1 and 2, CC0, built by gen/humans/clips.py\nexport default " + json.dumps(o, separators=(',', ':'))[:-1] + ',"z":"' + base64.b64encode(z).decode() + '"}\n'); print(len(z), 'bytes,', sum(v[0] for v in D.values()), 'frames,', len(D), 'clips')
