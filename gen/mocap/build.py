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
def walk(n, look=.7, pitch=-3., load=17, straight=7, arms=None, **k): c = tall(stride(Take(n, **{'palm': 35, **k}))); return gaze(floor(vault(floor(wild(c, arms) if arms else c), load, straight)), look, pitch) # the recordings put the hips a little too far ahead of the feet, and have everybody walk with bent knees
put('walk', walk('39_01', lean=-1, arms={'lowerarm': .55, 'upperarm': .85})); put('walk2', walk('07_01', lean=-1, load=18, straight=8, arms={'lowerarm': .6, 'upperarm': .8})); put('walk3', walk('137_29', lean=-8, load=16, straight=9)); put('walkF', walk('91_57', who='wren', lean=5, load=15, straight=6)); put('walkC', walk('91_23', who='wren', lean=-6, load=14, straight=8)); put('walkU', walk('82_12', who='wren', arms={'lowerarm': .6, 'upperarm': .72}))
put('brisk', walk('07_12', lean=-2, load=20, straight=8, arms={'lowerarm': .8, 'upperarm': .9})); s35, s16 = sole('35_01'), sole('16_15')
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
put('getupF', act('140_01', .95, 5.0, fps=18, face=1., yaw=0), loop=0) # from lying on the front
# ---- killing time: a hand over the eyes to see who is coming, a good stretch, a hand on the hip, weight from one leg to the other
put('peer', act('40_10', 18.35, 21.9, fps=16, look=.8, face=.2), loop=0); put('stretch', act('113_23', .35, 7.3, fps=14, who='wren', look=.8), loop=0); put('wait', loop('40_10', 4.4, lo=38.6, hi=44., blend=.7)); put('shift', loop('139_02', 5.6, lo=.3, hi=7.7, blend=.9)); put('wait2', loop('40_11', 5., lo=28.8, hi=35.8, blend=.7))
# ---- a bang close by: down with the head, hands to the ears, and slowly up again
for k in ('dodge', 'dodgeL'): D.pop(k, None)
put('duck', act('77_09', 1.9, 4.2, fps=22, look=.5), loop=0);
# ---- two people who meet: both sides of a handshake and of a high five in passing. Only the upper body is used; the hands are led together by meet.js
put('shakeA', bend(act('18_01', .1, 2.2, fps=20, look=.8), {'spine_01': (4, 0, 0)}), loop=0); put('shakeB', bend(act('19_01', .1, 2.2, fps=20, look=.8), {'spine_01': (8, 0, 0), 'neck_01': (-4, 0, 0)}), loop=0); put('fiveA', act('20_11', .5, 1.7, fps=24, look=.8), loop=0); put('fiveB', act('21_11', .45, 1.65, fps=24, look=.8), loop=0)
# ---- the beach: dancing, yoga, throwing. A dance is the stretch whose end fits its beginning best, melted together; it stays on its spot and ends facing the way it began
def groove(n, a, b, d, blend=.5, hz=7, fps=15, look=None, pitch=-2., mir=0, face=0, first=0, **o): # first: it faces the way it starts, not the way it faces on average
    t = Take(n, a=a, b=b, travel=0, hz=hz, **o); Q = cont(m2q(t.L)); W = q2m(Q[:, 0]); yw = np.unwrap(np.arctan2(W[:, 0, 2], W[:, 2, 2])); N = t.n; bl = int(blend / t.dt); lo = int(d / t.dt); N0 = Q.copy(); N0[:, 0] = m2q(aa([0, 1, 0], -yw) @ W); best = None; S = [0, bl // 2, bl]
    for i in range(0, N - lo - bl, 5):
        for j in range(i + lo, N - bl, 5):
            c = sum((1 - np.abs((N0[i + k] * N0[j + k]).sum(-1))).sum() * 8 + abs(t.p[i + k, 1] - t.p[j + k, 1]) * 5 for k in S) + abs((yw[j] - yw[i] + np.pi) % (2 * np.pi) - np.pi) * .35 - (j - i) * t.dt * .02
            if best is None or c < best[0]: best = (c, i, j)
    c, i, j = best; m = j - i; D = (yw[j] - yw[i] + np.pi) % (2 * np.pi) - np.pi; x = np.arange(m + bl); q = Q[i:j + bl].copy(); y0 = yw[i:j].mean() if abs(yw[j] - yw[i] - D) < 1 and not first else yw[i]; R = aa([0, 1, 0], np.radians(face) - y0 - D * (x - (m / 2 if abs(yw[j] - yw[i] - D) < 1 and not first else 0)) / m); q[:, 0] = m2q(R @ q2m(q[:, 0])); p = t.p[i:j + bl].copy(); dr = p[m] - p[0]; dr[1] = 0; p -= dr * (x / m)[:, None]; Y = aa([0, 1, 0], np.radians(face) - y0); p[:, [0, 2]] -= p[:m, [0, 2]].mean(0); p = p @ Y.T
    q = cont(q); u = np.linspace(0, 1, bl); u = u * u * (3 - 2 * u); h = q[:m].copy(); r = p[:m].copy(); h[:bl] = slerp(q[m:], q[:bl], np.repeat(u[:, None], NC, 1)); r[:bl] = p[m:] * (1 - u[:, None]) + p[:bl] * u[:, None]; h = cont(h); k = int(round(m * t.dt * fps)); fl = np.sign((h[0] * h[-1]).sum(-1))[None, :, None]; h, r = resample(np.concatenate([h, h[:1] * fl]), np.concatenate([r, r[:1]]), np.arange(k) / k * m); h, r = mirror(h, r) if mir else (h, r)
    print(f'{n} {a + i * t.dt:.2f}-{a + j * t.dt:.2f}s, fit {c:.2f}, turned {np.degrees(yw[j] - yw[i]):+.0f}', end='  '); r_ = dict(q=cont(h), p=r, d=m * t.dt, v=0., J=t.J); return r_ if look is None else gaze(r_, look, pitch)
put('dance2', groove('15_05', 109.7, 116.2, 3.2)); put('dance3', groove('15_05', 117., 121.4, 1.6)); put('dance4', groove('60_08', 4.1, 10.2, 4.4, fps=16)); put('dance5', groove('61_01', 4.9, 8.8, 2.6, fps=16, who='wren')); put('dance6', groove('111_05', 4.5, 7.7, 2.2, who='wren'))
put('yoga', groove('144_30', 3.6, 25.4, 18., blend=.9, hz=4, fps=9, who='wren', hand=.7, first=1)); put('jacks', groove('13_29', 1., 8., 1., fps=16, air=.5))
def seated(n, d, lo, hi, hip, blend=.6, fps=10, **o): # sitting on the ground: the hips come down to where they belong, the feet stay
    c = still(Take(n, travel=0, hz=5, **o), d, blend=blend, hz=5, fps=fps, lo=lo, hi=hi); return lower(c, c['p'][:, 1].mean() - hip)
def frozen(n, at, d=2., **o): t = Take(n, a=at - .5, b=at + .5, travel=0, hz=6, **o); i = t.n // 2; q = m2q(t.L[i:i + 1]); W = q2m(q[:, 0]); q[:, 0] = m2q(aa([0, 1, 0], -np.arctan2(-W[0, 0, 1] if 0 else W[0, 0, 1], W[0, 2, 1])) @ W); p = t.p[i:i + 1] * [0, 1, 0]; return dict(q=np.repeat(q, 2, 0), p=np.repeat(p, 2, 0), d=d, v=0., J=t.J) # one moment of a take, held; the spine points the way it faces
put('sand1', seated('82_05', 4.6, 2., 7.6, .125)); put('sand2', seated('82_05', 3.9, 13.4, 18.5, .125)); put('prone', bend(bend(frozen('144_30', 12.45, who='wren', hand=.7), {'neck_01': (-24, 0, 0)}), {'head': (-26, 0, 0)}))
put('set', act('124_03', 3.4, 5.1, fps=24), loop=0); put('pitch', act('33_01', 3.62, 5.2, fps=24), loop=0); put('disc', act('79_92', 1.0, 2.25, fps=24), loop=0); put('catch', act('33_01', 1.0, 2.05, fps=20), loop=0)
# ---- you: a dive over the shoulder, a stride through the air, a jump from standing, stopping short. Height above the floor belongs to the game, so the lowest foot stays on it
put('roll', act('127_23', .3, 1.95, fps=24, yaw=-19, air=.35), loop=0); put('leap', act('127_21', .48, 1.14, fps=24, yaw=11), loop=0); put('hop', act('16_03', 1.36, 2.35, fps=24), loop=0); put('halt', act('127_17', .42, 1.3, fps=24, look=.7), loop=0)
# ---- the hand-made clips that stay, lined up with the captured ones
old = {k: v for k, v in D.items() if k in ('jogB', 'jogL', 'jogR')}
if not C.get('jogs'):
    for k, v in old.items(): n = v[0]; q = v[4]; t = (np.arange(n) + .882 * n) % n; i = np.floor(t).astype(int); f = (t - i)[:, None]; A = q[i].astype(float); B = q[(i + 1) % n].astype(float); s = np.sign((A[:, :NC * 4].reshape(n, NC, 4) * B[:, :NC * 4].reshape(n, NC, 4)).sum(-1)); s[s == 0] = 1; B[:, :NC * 4] = (B[:, :NC * 4].reshape(n, NC, 4) * s[..., None]).reshape(n, -1); v[4] = np.round(A * (1 - f) + B * f).astype(int)
for k in ('jogLL', 'jogLR', 'sprintX'): D.pop(k, None)
H = dict(C['hands']); H['easy'] = pose(((13, 30, 17), (18, 37, 21), (22, 41, 23), (24, 40, 23)), (-4, 0, 7, 11), ((-5, 25, 0), (4, 13, 0), (8, 9, 0))); H['loose'] = pose(((16, 34, 20), (20, 40, 24), (23, 42, 25), (24, 40, 24)), (-4, 0, 7, 11), ((-4, 26, 0), (6, 14, 0), (10, 10, 0))); H['open'] = pose(((3, 7, 5), (4, 9, 6), (6, 11, 7), (8, 12, 8)), (-7, 0, 7, 14), ((-10, 10, 0), (-4, 2, 0), (2, 0, 0))); H['relax'] = H['easy']; H['run'] = pose(((34, 52, 30), (38, 56, 34), (41, 56, 34), (42, 52, 32)), (-4, 0, 7, 11), ((2, 28, 0), (12, 18, 0), (16, 14, 0)))
blob = []
for k, (n, d, loop, sp, q) in D.items():
    s = q.copy(); Q = s[:, :NC * 4].reshape(n, NC, 4); f = np.sign((Q[:-1] * Q[1:]).sum(-1)); f[f == 0] = 1; Q[1:] *= np.cumprod(f, 0)[..., None].astype(int)
    for c in range(K): x = np.diff(s[:, c], prepend=0) & 65535; blob += [(x & 255).astype(np.uint8).tobytes(), (x >> 8).astype(np.uint8).tobytes()]
z = zlib.compress(b''.join(blob), 9); o = {**{k: v for k, v in C.items() if k != 'z'}, 'clips': {k: v[:4] for k, v in D.items()}, 'hands': H, 'real': META, 'jogs': 1}
open(OUT, 'w').write("// Movement. Clips listed in 'real' are motion captured from real people (CMU Graphics Lab, mocap.cs.cmu.edu), put on the game's skeleton by gen/mocap/build.py; the rest is Quaternius' Universal Animation Library 1 and 2, CC0, built by gen/humans/clips.py\nexport default " + json.dumps(o, separators=(',', ':'))[:-1] + ',"z":"' + base64.b64encode(z).decode() + '"}\n'); print(len(z), 'bytes,', sum(v[0] for v in D.values()), 'frames,', len(D), 'clips')
