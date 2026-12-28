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
# ---- gestures and street scenes
def loop(n, d, lo=0, hi=None, fps=12, blend=.6, hz=6, look=.7, pitch=-1., back=-.05, k=.994, **o): return gaze(plant(tall(still(Take(n, travel=0, hz=hz, **o), d, lo=lo, hi=hi, blend=blend, hz=hz, fps=fps), back, k)), look, pitch)
def act(n, a, b, fps=20, hz=8, face=.25, mir=0, stay=1, yaw=0, look=None, pitch=-2., **o): # one gesture, turned to the way it starts; stay: without the steps it took
    t = Take(n, a=a, b=b, travel=0, hz=hz, **o); q = cont(m2q(t.L)); W = q2m(q[:, 0]); f = W[:max(2, int(face * t.n)), :, 2].mean(0); Y = aa([0, 1, 0], np.radians(yaw) - np.arctan2(f[0], f[2])); q[:, 0] = m2q(Y @ W); p = (t.p - [t.p[0, 0], 0, t.p[0, 2]]) @ Y.T
    if stay: p[:, [0, 2]] = 0
    d = (t.n - 1) * t.dt; m = int(round(d * fps)) + 1; q, p = resample(cont(q), p, np.linspace(0, t.n - 1, m)); q, p = mirror(q, p) if mir else (q, p); r = dict(q=cont(q), p=p, d=d, v=0., J=t.J); return r if look is None else gaze(r, look, pitch)
put('wave', act('113_27', .3, 2.2, fps=24, who='wren', hand=.6), loop=0)
put('talkA', loop('19_08', 5.6, lo=9.2, hi=16.95)); put('talkB', loop('19_08', 5.6, lo=1.2, hi=9.2)); put('listen', loop('18_08', 6.2, lo=.8, hi=8.6)); put('argue', loop('80_48', 3.9, lo=3.2, hi=8.3, blend=.45))
put('dare', act('18_10', .95, 2.95, look=.7), loop=0); put('fuss', act('19_10', .35, 2.3, look=.7), loop=0); put('shoo', act('18_10', 4.55, 5.35, mir=1), loop=0); put('shrug', act('141_21', .5, 1.45, rate=.6, look=.8, pitch=-4), loop=0); put('calm', act('19_08', 15.25, 16.9, palm=75, rate=.85, look=.8), loop=0)
put('scared', loop('79_73', 3.2, lo=2., hi=5.6, blend=.35)); put('cower', loop('77_09', 1.3, lo=5.15, hi=7., blend=.3, back=0, k=1)); put('laugh', act('80_44', .7, 4.45, fps=16), loop=0); put('laugh2', act('79_70', .75, 5.3, fps=16), loop=0)
put('bump', act('22_12', .08, 1.45, fps=24, look=.7, pitch=-10), loop=0); put('guard', loop('14_01', .95, lo=35.8, hi=37.15, blend=.2, fps=20, back=0, k=1)); put('knock', act('90_18', .42, 1.75, fps=24, stay=0, face=.05), loop=0); put('getup', act('140_08', 1.3, 5.5, fps=18, face=1., yaw=12), loop=0) # the game moves the body the .7 m forward that getting up takes
# ---- you: a dive over the shoulder, a stride through the air, a jump from standing, stopping short. Height above the floor belongs to the game, so the lowest foot stays on it
put('roll', act('127_23', .3, 1.95, fps=24, yaw=-19, air=.35), loop=0); put('leap', act('127_21', .48, 1.14, fps=24, yaw=11), loop=0); put('hop', act('16_03', 1.36, 2.35, fps=24), loop=0); put('halt', act('127_17', .42, 1.3, fps=24, look=.7), loop=0)
# ---- the hand-made clips that stay, lined up with the captured ones
old = {k: v for k, v in D.items() if k in ('jogB', 'jogL', 'jogR')}
if not C.get('jogs'):
    for k, v in old.items(): n = v[0]; q = v[4]; t = (np.arange(n) + .882 * n) % n; i = np.floor(t).astype(int); f = (t - i)[:, None]; A = q[i].astype(float); B = q[(i + 1) % n].astype(float); s = np.sign((A[:, :NC * 4].reshape(n, NC, 4) * B[:, :NC * 4].reshape(n, NC, 4)).sum(-1)); s[s == 0] = 1; B[:, :NC * 4] = (B[:, :NC * 4].reshape(n, NC, 4) * s[..., None]).reshape(n, -1); v[4] = np.round(A * (1 - f) + B * f).astype(int)
for k in ('jogLL', 'jogLR', 'sprintX'): D.pop(k, None)
H = dict(C['hands']); H['easy'] = pose(((6, 20, 12), (10, 26, 15), (13, 29, 17), (14, 28, 17)), (-4, 0, 7, 11), ((-6, 22, 0), (0, 10, 0), (4, 6, 0))); H['loose'] = pose(((16, 34, 20), (20, 40, 24), (23, 42, 25), (24, 40, 24)), (-4, 0, 7, 11), ((-4, 26, 0), (6, 14, 0), (10, 10, 0))); H['open'] = pose(((3, 7, 5), (4, 9, 6), (6, 11, 7), (8, 12, 8)), (-7, 0, 7, 14), ((-10, 10, 0), (-4, 2, 0), (2, 0, 0))); H['relax'] = H['easy']; H['run'] = pose(((34, 52, 30), (38, 56, 34), (41, 56, 34), (42, 52, 32)), (-4, 0, 7, 11), ((2, 28, 0), (12, 18, 0), (16, 14, 0)))
blob = []
for k, (n, d, loop, sp, q) in D.items():
    s = q.copy(); Q = s[:, :NC * 4].reshape(n, NC, 4); f = np.sign((Q[:-1] * Q[1:]).sum(-1)); f[f == 0] = 1; Q[1:] *= np.cumprod(f, 0)[..., None].astype(int)
    for c in range(K): x = np.diff(s[:, c], prepend=0) & 65535; blob += [(x & 255).astype(np.uint8).tobytes(), (x >> 8).astype(np.uint8).tobytes()]
z = zlib.compress(b''.join(blob), 9); o = {**{k: v for k, v in C.items() if k != 'z'}, 'clips': {k: v[:4] for k, v in D.items()}, 'hands': H, 'real': META, 'jogs': 1}
open(OUT, 'w').write("// Movement. Clips listed in 'real' are motion captured from real people (CMU Graphics Lab, mocap.cs.cmu.edu), put on the game's skeleton by gen/mocap/build.py; the rest is Quaternius' Universal Animation Library 1 and 2, CC0, built by gen/humans/clips.py\nexport default " + json.dumps(o, separators=(',', ':'))[:-1] + ',"z":"' + base64.b64encode(z).decode() + '"}\n'); print(len(z), 'bytes,', sum(v[0] for v in D.values()), 'frames,', len(D), 'clips')
