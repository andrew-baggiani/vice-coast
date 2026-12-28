"""Everyone in town. Each entry returns the body, what they wear, and the dyes the game may use."""
import numpy as np, mh, paint, hair, wardrobe as W
from pieces import Body
def curls(B, n=360, L=(1.05, .42), kind=('spring', 'curl', 'spring', 'curl'), fringe=.8, seed=2, g=2.0, width=.40, out=.55, fade=.35): # arcs of ringlets piled over the crown, short at the sides
    S = hair.Scalp(B); e = S.eye
    def ln(p, r): t = mh.sst(e + fade, e + fade + .55, p[1]); return (L[1] + (L[0] - L[1]) * t) * r.uniform(.75, 1.2)
    def dr(p, n_, r): f = mh.sst(S.c[2] + .35, S.c[2] + .95, p[2]); q = r.normal(size=3); q -= n_ * (q @ n_); return n_ * out + hair.norm(q) * .75 + np.array([0, .30, .30 * f * fringe])
    m = hair.cards(S, S.roots('scalp', n, seed, mind=.085), ln, lambda p, r: width * (.65 + .35 * mh.sst(e + fade, e + fade + .5, p[1])), dr, g, 5, seed, .02, lambda r: r.integers(0, 4), 4, .5, hair.bone('head'), .8, .95, True); m.part[:] = W.PART['hair']; m.alb = hair.atlas(kind, seed); m.tint = True; m.nor = None; return m
def springs(B, n=330, L=(.74, .27), R=(.080, .05), rad=(.056, .038), turns=1.75, seed=2, fringe=.85, sides=4, segs=10, fade=.30): # modelled curls: little coils that arc away from the crown
    S = hair.Scalp(B); e = S.eye; P, N, I = S.roots('scalp', n, seed, mind=.088); r = np.random.default_rng(seed); out = []; hb = hair.bone('head'); y, x = np.mgrid[0:128, 0:128].astype(np.float32); tx = np.clip(.62 + .26 * np.sin(x / 128 * 6.2832 * 9 + np.sin(y / 128 * 12.566) * 1.2) + .22 * (paint.noise(128, 128, 3, 4) - .5), .05, 1)
    for p, n_ in zip(P, N):
        t0 = mh.sst(e + fade, e + fade + .55, p[1]); f = mh.sst(S.c[2] + .35, S.c[2] + .95, p[2]) * mh.sst(e + .3, e + .8, p[1]); l = (L[1] + (L[0] - L[1]) * t0) * r.uniform(.75, 1.2); Rh = R[1] + (R[0] - R[1]) * t0; ra = (rad[1] + (rad[0] - rad[1]) * t0) * r.uniform(.85, 1.15); q = r.normal(size=3); q -= n_ * (q @ n_); d = hair.norm(n_ * .75 + hair.norm(q) * .55 + np.array([0, .25, .45 * f * fringe])); c = p - n_ * .05; path = []; a = None; ph = r.random() * 6.28; tn = turns * r.uniform(.85, 1.15) * (1 if r.random() < .5 else -1)
        for i in range(segs + 1):
            t = i / segs
            if a is None: a = hair.norm(np.cross(d, [.31, .2, .93]))
            a = hair.norm(a - d * (a @ d)); b = np.cross(d, a); h = ph + tn * t * 6.2832; path.append(c + (a * np.cos(h) + b * np.sin(h)) * Rh * min(1, .35 + t * 2.4) * (1 - .25 * t)); c = c + d * l / segs; d = hair.norm(d + np.array([0, -1., .25 * f]) * 1.35 / segs * (.4 + 1.3 * t))
        tt = np.linspace(0, 1, segs + 1); m = hair.tube(np.array(path), ra * np.minimum(1, .5 + tt * 3) * np.where(tt > .8, np.sqrt(np.maximum(1 - ((tt - .8) / .2) ** 2, .02)), 1), sides, hb, (1, 1)); k = m.V - S.c; k = np.linalg.norm(k, axis=1); m.ao = np.clip(.42 + .58 * (k - np.linalg.norm(p - S.c)) / max(l * .55, .05), .42, 1); out.append(m)
    ao = np.concatenate([m.ao for m in out]); m = W.merge(out); m.part[:] = W.PART['hair']; m.alb = np.repeat(tx[..., None], 3, 2).astype(np.float32); m.tint = True; m.nor = None; m.round = .30; m.centre = S.c; m.geo = ao; return m
def undercap(B, off=.10): m = hair.shell(B, lambda V: False, 0) if off == 0 else hair.Mesh(B.P, hair.T_, hair.U_, hair.SWB, None, 'hair', W.PART['hair']).sub(hair.region('scalp')[hair.T_].min(1) > .6); m.push(off); m.alb = np.repeat(np.repeat(np.float32([[[.28]]]), 3, 2), 64, 0).repeat(64, 1); m.tint = True; m.nor = None; m.round = .8; m.centre = hair.Scalp(B).c; return m
def hv(m): m.part[:] = W.PART['hair']; return m
def _mop(B, T, n, size, lump, seed, v=0, **k): # a rounded body of hair with patches of curls all over it
    m = hair.mop(B, T, 3, .35, .35, lump, seed); m.alb = hair.curlbase(); q = hair.tuck(m, n, size, seed, **k); q.alb = hair.curlset()
    if v: m.alb, q.alb = bright(hair.felt(), v * .8), bright(q.alb, v)
    m.nor, q.nor = (paint.height_normal(paint.blur(i[..., 0], .8), 9.) for i in (m.alb, q.alb)); return [hv(m), hv(q)]
def afro(B, n=430, L=.74, seed=4): return _mop(B, lambda d, p: L * (.78 + .22 * mh.sst(-.2, .5, d[:, 1])), n, .46, .05, seed)
def shag(B, n=460, seed=12, top=.30, side=.24, w=.34, v=.36): # grown-out surfer hair: long loose locks from the crown in every direction, over the ears and collar
    S = hair.Scalp(B); e = S.eye; K = np.array([.18, S.top - .05, S.c[2] - .15])
    def flow(p): d = p - K; d[1] = min(d[1], -.15 - 1.1 * mh.sst(e + .95, e + .30, p[1])); return -hair.norm(d) + np.array([.35 * np.sign(.18 - p[0]) * mh.sst(S.c[2] + .2, S.c[2] + .9, p[2]), 0, 0])
    m = hair.mop(B, lambda d, p: side + (top - side) * mh.sst(e + .3, e + .8, p[:, 1]), 3, .35, .40, .03, seed); z = B.J['eye_l'][2] - .82; return _fur(m, hair.tuck(m, n, w, seed, .42, .03, 2, .06, .26, .8, flow, 1.75, .06, lambda p: abs(p[0]) < .5 or np.hypot((p[1] - e + .10) / .46, (p[2] - z) / .32) > 1), seed, v) # nothing through the ears
def bun(B, at, r=.27, seed=13, v=.34): # a knot of hair
    D, F, G = hair.ball(2); V = np.asarray(at) + D * [r, r * .92, r * .86]; m = hair.Mesh(V, F, np.stack([D[F][..., 0] * .5 + .5, D[F][..., 1] * .5 + .5], -1), np.tile(hair.bone('head')(0), (len(V), 1)), np.zeros((len(V), len(hair.MORPHS), 3)), 'hair'); m.round = .55; m.centre = np.asarray(at); m.cover = np.ones(len(V)); m.keep = m.tint = True; c = np.asarray(at)
    return _fur(m, hair.tuck(m, 70, .24, seed, .2, .012, 2, .05, .5, .9, lambda p: np.cross(p - c, [.3, .25, 1.]), 1.7, .0), seed, v)
def bob(B, n=430, seed=8, side=.40, top=.34, drop=1.05): # shoulder-length curls: they hang free of the neck and frame the face
    S = hair.Scalp(B); e = S.eye; C = S.c
    def body(d):
        k = mh.sst(.2, -.7, d[:, 1]); R = np.stack([np.full(len(d), .82 + side) + .16 * k, np.where(d[:, 1] > 0, .78 + top, 1.75), np.where(d[:, 2] > 0, .98, .98 + side)], 1); r = (np.abs(d / R) ** 2.3).sum(1) ** (-1 / 2.3); az = np.degrees(np.arctan2(np.abs(d[:, 0]), d[:, 2])); y = C[1] + d[:, 1] * r; return r, mh.sst(50, 74, az) * mh.sst(.42, .22, d[:, 1]) * mh.sst(e - drop - .12, e - drop + .06, y)
    m = hair.mop(B, lambda d, p: .3, 3, .35, .35, .07, seed, body=body); m.alb = hair.curlbase(); q = hair.tuck(m, n, .50, seed, .45, .05, 2, .10, .35, .75); q.alb = hair.curlset(coil=(13, 22), n=80, th=6., seed=11); l = hair.tuck(m, 130, .34, seed + 3, .30, .07, 2, .10, -.10, .9, lambda p: np.array([0, 1., 0]), 1.9, .06, lambda p: p[1] < e + .25); l.alb = hair.ringset(); m.alb, q.alb, l.alb = bright(m.alb, .15), bright(q.alb, .27), bright(l.alb, .30)
    for z in (m, q, l): z.nor = paint.height_normal(paint.blur(z.alb[..., 0], .8), 8.)
    return [hv(m), hv(q), hv(l)]
def cropped(B, top=.30, side=.09, n=460, seed=5): S = hair.Scalp(B); return _mop(B, lambda d, p: side + (top - side) * mh.sst(S.eye + .35, S.eye + .85, p[:, 1]), n, .25, .02, seed, out=.02, bend=.25) # short, faded at the sides
def bright(a, v, g=.72): l = np.maximum(paint.lin(a[..., :3]), 1e-4) ** g; k = a[..., 3] > .5; a[..., :3] = paint.srgb(np.clip(l * v / l[k].mean(), 0, .95)); return a # one dye has to give one colour, whatever the picture
def _fur(m, q, seed, v=.30, k=7.): m.alb = bright(hair.felt(), v * .62); q.alb = bright(hair.lockset(seed=seed), v); m.nor, q.nor = (paint.height_normal(paint.blur(z.alb[..., 0], .8), k) for z in (m, q)); return [hv(m), hv(q)]
def beard(B, L=.35, n=240, mous=70, seed=5, w=.20): # a body of hair on the jaw with locks laid over it from the cheeks down; the moustache parts in the middle
    S = hair.Scalp(B); e = B.J['eye_l']; mo = e[1] - .66; out = []; dc = hair.norm(np.array([0, -.78, .62])); c = np.array([0, mo + .12, e[2] - .55])
    if n: m = hair.mop(B, lambda d, p: L * (.05 + .20 * mh.sst(mo + .34, mo - .22, p[:, 1]) + .66 * np.exp(-np.arccos(np.clip(d @ dc, -1, 1)) ** 2 / .42)), 3, .30, .45, .012, seed, 3, 'beard', c, 1.1); out += _fur(m, hair.tuck(m, n, w, seed, .30, .02, 2, .06, .15, .62, lambda p: np.array([p[0] * .5, 1., -.25]), 1.55 + L * .5, .08), seed)
    if mous: m = hair.mop(B, lambda d, p: np.full(len(p), .035 + L * .05), 4, .30, .40, .006, seed + 1, 2, 'mous', c, 1.); out += _fur(m, hair.tuck(m, mous, .15, seed + 1, .25, .012, 2, .05, .10, .8, lambda p: np.array([-np.sign(p[0]) * min(1, .35 + abs(p[0]) * 3), .85, 0]), 1.7, .10), seed + 7)
    return out
def short(B, top=.26, side=.06, style='side', n=430, seed=6, hat=False, w=.25): # a man's haircut: sides combed down and back, the top the way he likes it
    S = hair.Scalp(B); e = S.eye; up = lambda y: mh.sst(e + .42, e + .88, y); part = {'side': np.array([1., .05, .28]), 'front': np.array([.10, .12, -1.]), 'back': np.array([0, -.05, 1.])}[style]
    def flow(p): # towards the root
        k = up(p[1]); a = np.array([p[0] * .1, 1., .30 * mh.sst(S.c[2] - .6, S.c[2] + .5, p[2])]); b = part.copy()
        if style == 'side' and p[0] > .42: b = np.array([-.9, .3, .2])
        return a * (1 - k) + b * k
    edge = (lambda p: e + .36 + 0 * p[..., 2]) if hat == 'brim' else lambda p: e + .40 + (p[..., 2] - (S.c[2] + .6)) * .22 # where a hat begins: flat against the head there
    thin = (lambda p: .25 + .75 * mh.sst(.02, .34, edge(p) - p[:, 1])) if hat else (lambda p: 1.)
    m = hair.mop(B, lambda d, p: (side + (top - side) * up(p[:, 1]) * (.75 + .25 * mh.sst(S.c[2] - .5, S.c[2] + .5, p[:, 2]))) * thin(p), 3, .35, .40, .012 if not hat else .004, seed, 3 if not hat else 0, 'scalp', None, .8, (lambda p: p[:, 1] < edge(p) + .22) if hat else None)
    return _fur(m, hair.tuck(m, n, w, seed, .26, .015 if not hat else .004, 2, .06, .20, .7, flow, 1.6, .05 if not hat else .03, (lambda p: p[1] < edge(p) - .17) if hat else None), seed, .34)
def locs(B, n=70, L=2.3, r=.062, seed=6, tie=False): # rope-like locs with a little sway in their shape
    S = hair.Scalp(B); P, N, I = S.roots('scalp', n, seed, mind=.17); R = np.random.default_rng(seed); out = []; f = B.P[:13380]; hd = B.J['head']
    for p, n_ in zip(P, N):
        q = p - n_ * .03; d = hair.norm(n_ * .42 + np.array([np.sign(p[0] + 1e-3) * .45, .02, -.35]) + R.normal(size=3) * .12); path = [q.copy()]; l = L * R.uniform(.8, 1.1) * (.62 if p[2] > S.c[2] + .55 else 1); k = 12
        for i in range(k):
            q = q + d * l / k; c = q - S.c; m = np.linalg.norm(c * [1.0, .92, .92]); lim = 1.02
            if q[1] > S.eye - .9 and m < lim: q = S.c + c * lim / m
            if q[1] < B.J['neck_01'][1] + .25: a = q - [0, 0, B.J['neck_01'][2]]; rr = np.hypot(a[0], a[2]); w = .75; q = q + np.array([a[0], 0, a[2]]) / max(rr, .01) * max(0, w - rr) * .6
            path.append(q.copy()); d = hair.norm(d * .62 + np.array([0, -1., 0]) * .55 + R.normal(size=3) * .10)
        hb = hair.bone('head')(0); sb = hair.bone('spine_03')(0); y0 = B.J['neck_01'][1] + .9; out.append(hair.tube(np.array(path), r * R.uniform(.85, 1.15) * np.linspace(1.05, .75, k + 1), 5, lambda v: hb * (.45 + .55 * mh.sst(y0 - 1.2, y0, v[1])) + sb * (.55 - .55 * mh.sst(y0 - 1.2, y0, v[1])), (1, l * 3)))
    m = W.merge(out); m.part[:] = W.PART['hair']; y, x = np.mgrid[0:256, 0:128].astype(np.float32); a = .5 + .33 * np.sin((y / 256 * 6 + x / 128 * 2) * 6.2832) + .12 * (paint.noise(256, 128, 4, 2) - .5); m.UV[..., 1] = m.UV[..., 1] % 6 / 6 if False else m.UV[..., 1] / 8; m.alb = np.repeat(np.clip(a, .05, 1)[..., None], 3, 2).astype(np.float32); m.tint = True; m.nor = None; m.round = .3; m.centre = S.c; return m
CAST = {}
def who(f): CAST[f.__name__] = f; return f
# The look is realistic: heads, hands and feet keep almost natural sizes, and the shaping below is taken down to what a real face has.
SOFT = {'eyes/eye-scale': .12, 'eyes/eye-height2': .20, 'eyes/eye-height1': .20, 'nose/nose-scale-vert': .45, 'nose/nose-scale-depth': .40, 'nose/nose-point-up': .30, 'mouth/mouth-scale-horiz': .45, 'chin/chin-width': .45, 'cheek/cheek-volume': .5, 'head/head-invertedtriangular': .5}
def mk(body, toon=None, detail=None):
    if detail: detail = {k: v * SOFT.get(k, .75) for k, v in detail.items()}
    P = mh.body(**body, detail=detail); return Body(mh.toon(P, **{k: 1 + (v - 1) * .16 for k, v in toon.items()}) if toon else P)
def nat(h, k=.60, top=.80): # dyes as they look after a few summers and a hundred washes
    r = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); l = r @ [.30, .59, .11]; hi, lo = r.max(), r.min(); sat = (hi - lo) / max(hi, 1e-3); r = l + (r - l) * (1 - (1 - k) * min(1, sat * 1.5)); r = r * min(1, top / max(r.max(), 1e-3)) if r.max() > top else r; return '#%02x%02x%02x' % tuple(int(np.clip(v, 0, 1) * 255 + .5) for v in r)
_shirt_tex, _skin, _decal = W.shirt_tex, paint.skin, W.decal
def _real_shirt(m, print_=None, scale=150, cols=None, decal=None, color=None, **k): return _shirt_tex(m, print_, scale * (.74 if print_ in ('hibiscus', 'palm', 'flamingo') else 1), [nat(c, .55) for c in cols] if cols else cols, decal, color=nat(color) if color else color, **k)
W.shirt_tex = _real_shirt
def _real_skin(mix, tone, scalp=0., smooth=0., blush=0., **k): return _skin(mix, tone, scalp, smooth=smooth * .25, blush=blush * .55, **k)
paint.skin = _real_skin
W.decal = lambda kind, c1='#ffd23d', c2='#ff5a7a', c3='#17a69a', ink='#1c1430', *a, **k: _decal(kind, nat(c1), nat(c2), nat(c3), ink, *a, **k)
@who
def miko(): # the lead
    B = mk(dict(gender=1, age=.42, muscle=.62, weight=.40, height=.50, prop=.85, race=(.5, .1, .4)), dict(head=1.19, hands=1.09, feet=1.10), {'eyes/eye-scale': .95, 'eyes/eye-height2': .75, 'eyes/eye-height1': .35, 'nose/nose-scale-vert': -.45, 'nose/nose-scale-depth': -.25, 'nose/nose-point-up': .35, 'mouth/mouth-scale-horiz': .35, 'mouth/mouth-lowerlip-volume': .3, 'mouth/mouth-angles': .35, 'chin/chin-width': -.30, 'chin/chin-height': -.2, 'head/head-invertedtriangular': .25, 'cheek/cheek-volume': .25, 'eyebrows/eyebrows-trans': .25, 'neck/neck-scale-horiz': .0} if False else {'eyes/eye-scale': .95, 'eyes/eye-height2': .75, 'eyes/eye-height1': .35, 'nose/nose-scale-vert': -.45, 'nose/nose-scale-depth': -.25, 'nose/nose-point-up': .35, 'mouth/mouth-scale-horiz': .35, 'mouth/mouth-lowerlip-volume': .3, 'chin/chin-width': -.30, 'chin/chin-height': -.2, 'head/head-invertedtriangular': .25, 'cheek/cheek-volume': .25})
    t = W.tee(B); t.part[:] = W.PART['under']; t = W._keep2(t, (np.abs(t.V[:, 0]) < 1.15) & (t.V[:, 2] > -.2) | (t.V[:, 1] > B.J['neck_01'][1] - .55)); pants = W.jeans(B); sh = W.shirt(B, .86, .62, .07, print_='hibiscus', scale=128, cols=['#27384a', '#efe5cd', '#c98a3a', '#4f7a66', '#3d5a68'])
    ms = [t, pants, sh, W.shoes(B, 'sneaker', scale=1.05), W.chain(B, t, 1.15, .035), W.watch(B), undercap(B, .13), springs(B), W.eyes(B, '#7a4520'), *W.face_bits(B, 'eyebrow012')]
    sk = paint.skin({'young_african_male': .5, 'young_caucasian_male': .5}, '#b87a50', scalp=1, hair='#1c1210', smooth=.55, blush=.22, freckles=.35)
    return B, ms, sk, dict(dye={'top': '#ffffff', 'under': '#d9d6cf', 'bottom': '#3a4558', 'shoes': '#c9c4b8', 'sole': '#b9ab90', 'hair': '#3a241b', 'brow': '#1c1210', 'metal': '#f2b636', 'extra': '#1b1b20'}, bake=dict(budgets=(46000, 10000, 2400, 500)))

def _npc(gender, **k): d = dict(gender=gender, age=.46, muscle=.5, weight=.5, height=.5, prop=.8, race=(.2, .1, .7)); d.update(k); return d
MF = dict(head=1.06, hands=1.03, feet=1.03)
def _look(B, tone, mix, **k): return paint.skin(mix, tone, **k)
STD = dict(sole='#f1ede4', under='#e9e6df', extra='#1b1b20', metal='#e0b04a', glass='#14101c')
CLOTH = ('top', 'under', 'bottom', 'accent', 'shoes', 'sole', 'hat', 'extra')
def dye(**k): d = dict(STD); d.update(k); return {q: nat(v) if q in CLOTH else v for q, v in d.items()}
@who
def coral(): # getaway planner: pink streaks, cropped tee, high shorts
    B = mk(_npc(0, age=.44, muscle=.58, weight=.42, height=.52, prop=.9, race=(.25, .15, .6), cup=.45, firm=.7), dict(head=1.13, hands=1.03, feet=1.04), {'eyes/eye-scale': .75, 'eyes/eye-height2': .5, 'nose/nose-scale-vert': -.35, 'nose/nose-scale-depth': -.2, 'mouth/mouth-scale-horiz': .3, 'mouth/mouth-lowerlip-volume': .4, 'mouth/mouth-upperlip-volume': .4, 'cheek/cheek-bones': .3, 'chin/chin-width': -.3})
    t = W.tee(B, 1, .40, 2.0, decal=(W.decal('sunset', c3='#0f6d62'), (-1.0, 2.35, 1.0, 4.35), 1), color='#ff86a6'); p = W.hotpants(B); h = W.library_hair(B, 'long01'); y = np.linspace(1, 0, h.alb.shape[0])[:, None]
    sk = _look(B, '#c98d66', {'young_african_female': .28, 'young_caucasian_female2': .72}, scalp=.8, hair='#1d1210', smooth=.5, blush=.35, lips='#b5404f', lid='#7a4a52')
    return B, [t, p, W.shoes(B, 'sneaker'), h, W.hoops(B), W.eyes(B, '#5a7a3a'), *W.face_bits(B, 'eyebrow002', 'eyelashes02')], sk, dict(dye=dye(top='#ff6f91', bottom='#39527a', shoes='#fbf6ee', hair='#3a1f1a', brow='#1d1210'), bake=dict(budgets=(20000, 5500, 1500, 420)))
@who
def juno(): # mechanic and arena host: overalls and locs
    B = mk(_npc(0, age=.48, muscle=.72, weight=.55, height=.52, prop=.75, race=(1, 0, .15), cup=.45, firm=.6), dict(head=1.12, hands=1.06, feet=1.08), {'eyes/eye-scale': .6, 'eyes/eye-height2': .4, 'nose/nose-scale-vert': -.2, 'mouth/mouth-scale-horiz': .3, 'cheek/cheek-bones': .4})
    m = W.whole(B, 'male_worksuit01'); c = m.comps(); big = np.bincount(c).argsort()[::-1]; m.part = np.where(c == big[1], W.PART['under'], W.PART['top']); a = m.alb; m.alb = W.neutral(a, W.uvm(m), .8); m.tint = True
    sk = _look(B, '#7d5038', {'young_african_female': .85, 'young_caucasian_female': .15}, scalp=1, hair='#17100e', smooth=.45, blush=.15, lips='#8a3f45')
    return B, [m, W.shoes(B, 'boot'), undercap(B, .05), locs(B), W.hoops(B, .13), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow001')], sk, dict(dye=dye(top='#e0862c', under='#26282e', shoes='#5a3a24', hair='#241813', brow='#17100e'), bake=dict(budgets=(22000, 6000, 1600, 420)))
@who
def marlowe(): # polite menace in a cream dinner jacket
    B = mk(_npc(1, age=.68, muscle=.45, weight=.52, height=.62, prop=.7, race=(0, .1, .9)), dict(head=1.10, hands=1.05, feet=1.04), {'nose/nose-scale-vert': .3, 'nose/nose-hump': .4, 'chin/chin-height': .4, 'chin/chin-cleft': .5, 'cheek/cheek-bones': .5, 'head/head-rectangular': .5, 'eyes/eye-scale': .3})
    m = W.whole(B, 'toigo_suit_with_dinner_jacket'); sk = _look(B, '#dba987', {'middleage_caucasian_male': .7, 'old_caucasian_male': .3}, scalp=.9, hair='#b9b4ac', smooth=.3, blush=.15, mous=.0)
    return B, [m, W.shoes(B, 'loafer'), W.library_hair(B, 'short04'), beard(B, .22, 0, mous=90), W.eyes(B, '#5b7f96'), *W.face_bits(B, 'eyebrow009')], sk, dict(dye=dye(shoes='#1a1618', hair='#a8a39b', brow='#8d8880'), bake=dict(budgets=(22000, 6000, 1600, 420)))
@who
def halogen(): # DJ: teal hair, mirrored shades, loud jacket
    B = mk(_npc(1, age=.45, muscle=.45, weight=.36, height=.6, prop=.8, race=(.1, .8, .3)), dict(head=1.13, hands=1.05, feet=1.08), {'eyes/eye-scale': .5, 'head/head-oval': .4, 'mouth/mouth-scale-horiz': .2})
    t = W.tee(B, decal=(W.decal('bolt', '#ffe14a', '#5a35c0'), (-.95, 3.1, .95, 5.0), 1), color='#17151f'); t.part[:] = W.PART['under']; j = W.jeans(B); s = W.shirt(B, .9, .62, .10, print_='tiedye', scale=520, cols=['#ff4fa3', '#7b4fe0', '#21c7d9', '#ffd23d']); t = W._keep2(t, (np.abs(t.V[:, 0]) < 1.3) & (t.V[:, 2] > -.2) | (t.V[:, 1] > B.J['neck_01'][1] - .55))
    sk = _look(B, '#d9a580', {'young_asian_male': .8, 'young_caucasian_male': .2}, scalp=.8, hair='#0f5f6b', smooth=.5, blush=.2)
    return B, [t, j, s, W.shoes(B, 'sneaker'), *shag(B, 520, 14, .46, .10, .32, .42), W.shades(B), W.chain(B, t, 1.3, .04), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow007')], sk, dict(dye=dye(under='#17151f', bottom='#1b1b22', shoes='#f7f4ee', hair='#19c3cf', brow='#0f5f6b', glass='#ff4fa3', metal='#d9dde2'), bake=dict(budgets=(22000, 6000, 1600, 420)))
@who
def salt(): # Old Salt: captain's cap, big beard
    B = mk(_npc(1, age=.86, muscle=.5, weight=.72, height=.45, prop=.4, race=(0, 0, 1)), dict(head=1.14, hands=1.10, feet=1.08), {'nose/nose-scale-horiz': .5, 'nose/nose-volume': .5, 'eyes/eye-scale': .35, 'cheek/cheek-volume': .5, 'stomach/stomach-pregnant': .35})
    m = W.whole(B, 'male_casualsuit05', True); c = m.comps(); o = np.bincount(c).argsort()[::-1]; m.part = np.select([c == o[0], c == o[1]], [W.PART['top'], W.PART['bottom']], W.PART['under'])
    sk = _look(B, '#d08d6c', {'old_caucasian_male': 1}, scalp=.7, hair='#d8d4cc', smooth=.15, blush=.6, beard=.8, mous=.8)
    return B, [m, W.shoes(B, 'boot'), W.cap(B, 'captain'), W.under_hat(B, W.library_hair(B, 'short01')), beard(B, .80, 330, mous=110, w=.26), W.eyes(B, '#4b86c2'), *W.face_bits(B, 'eyebrow009')], sk, dict(dye=dye(top='#22365c', under='#e6e0d2', bottom='#6d6047', shoes='#4a3222', hair='#dedad2', brow='#cfcabf', hat='#f1ece0', accent='#1c2746'), bake=dict(budgets=(22000, 6000, 1600, 420)))
@who
def pilar(): # Tia Pilar runs the kitchen and the gossip
    B = mk(_npc(0, age=.80, muscle=.45, weight=.78, height=.32, prop=.35, race=(.25, .15, .6), cup=.75, firm=.3), dict(head=1.15, hands=1.06, feet=1.06), {'eyes/eye-scale': .55, 'cheek/cheek-volume': .6, 'nose/nose-scale-horiz': .3, 'mouth/mouth-scale-horiz': .3})
    m = W.whole(B, 'toigo_dress_with_tiered_skirt'); sk = _look(B, '#b57e58', {'old_african_female': .3, 'old_caucasian_female': .7}, scalp=.9, hair='#8f8a86', smooth=.25, blush=.4, lips='#a8323f')
    return B, [m, W.shoes(B, 'sandal'), W.library_hair(B, 'rehmanpolanski_hair_bun_brown'), W.hoops(B, .15), W.eyes(B, '#4a2c18'), *W.face_bits(B, 'eyebrow006')], sk, dict(dye=dye(shoes='#a8323f', sole='#c79a63', hair='#a6a19c', brow='#5b5552'), bake=dict(budgets=(22000, 6000, 1600, 420)))
@who
def sal(): # Stunt Sal: racing jacket, big moustache
    B = mk(_npc(1, age=.55, muscle=.75, weight=.55, height=.48, prop=.8, race=(.1, .1, .8)), dict(head=1.12, hands=1.07, feet=1.10), {'chin/chin-width': .5, 'chin/chin-cleft': .4, 'eyes/eye-scale': .4, 'nose/nose-scale-horiz': .2})
    m = W.whole(B, 'male_casualsuit05', True); c = m.comps(); o = np.bincount(c).argsort()[::-1]; m.part = np.select([c == o[0], c == o[1]], [W.PART['top'], W.PART['bottom']], W.PART['under'])
    sk = _look(B, '#d39c74', {'middleage_caucasian_male': .5, 'young_caucasian_male': .5}, scalp=.9, hair='#3a2415', smooth=.35, blush=.3, beard=.35, mous=.9)
    return B, [m, W.shoes(B, 'boot'), W.library_hair(B, 'culturalibre_hair_02'), beard(B, .34, 0, mous=170), W.shades(B, style=1), W.eyes(B, '#6a4a2a'), *W.face_bits(B, 'eyebrow009')], sk, dict(dye=dye(top='#d8322c', under='#f4f1ea', bottom='#eae6dc', shoes='#1d1b1e', hair='#5a361f', brow='#3a2415', glass='#d98a1c'), bake=dict(budgets=(22000, 6000, 1600, 420)))
@who
def bo(): # Lifeguard Bo
    B = mk(_npc(1, age=.44, muscle=.95, weight=.5, height=.68, prop=.95, race=(.05, .05, .9)), dict(head=1.08, hands=1.06, feet=1.06), {'chin/chin-width': .4, 'chin/chin-cleft': .3, 'eyes/eye-scale': .5, 'mouth/mouth-scale-horiz': .4})
    t = W.tee(B, 0, .16, decal=(W.decal('word', '#ffffff', '#ffffff', '#ffffff', '#8c1a1e', 'SURF/GUARD'), (-1.25, 3.0, 1.25, 5.5), 1), color='#d8322c'); p = W.jeans(B, 0, .82, .75)
    sk = _look(B, '#cf9468', {'young_caucasian_male': 1}, scalp=.9, hair='#c9994c', smooth=.4, blush=.35, freckles=.3)
    return B, [t, p, W.shoes(B, 'sandal'), W.library_hair(B, 'short02'), W.shades(B), W.eyes(B, '#4b86c2'), *W.face_bits(B, 'eyebrow004')], sk, dict(dye=dye(top='#d8322c', bottom='#d8322c', shoes='#1d1b1e', sole='#26262b', hair='#e8c374', brow='#8a6430'), bake=dict(budgets=(20000, 5500, 1500, 420)))
@who
def nacho(): # boss of Chrome Club, the chop shop
    B = mk(_npc(1, age=.55, muscle=.6, weight=.9, height=.55, prop=.4, race=(.35, .1, .55)), dict(head=1.08, hands=1.08, feet=1.05), {'stomach/stomach-pregnant': .5, 'chin/chin-width': .5, 'neck/neck-double': .5, 'cheek/cheek-volume': .5, 'eyes/eye-scale': .3})
    m = W.shirt(B, .80, 0, .03, print_='palm', scale=190, cols=['#1b1a24', '#e2b04a', '#7a5a22', '#f0d58a']); p = W.jeans(B, 0, None, .8); sk = _look(B, '#b27a52', {'middleage_african_male': .35, 'middleage_caucasian_male': .65}, scalp=.5, hair='#17110f', smooth=.3, blush=.3, beard=.9, mous=.9)
    return B, [m, p, W.shoes(B, 'loafer'), beard(B, .26, 260, mous=90), W.chain(B, m, 1.7, .055), W.watch(B), W.shades(B, style=1), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow003')], sk, dict(dye=dye(bottom='#e6dfd0', shoes='#e6dfd0', hair='#17110f', brow='#17110f', metal='#f2b636'), bake=dict(budgets=(22000, 6000, 1600, 420)))

# ---- Venice
def cloth(alb, x0, y0, x1, y1, col, k=.55): # a part of an outfit's picture in another colour, weave kept
    H, W_ = alb.shape[:2]; q = alb[int(y0 * H):int(y1 * H), int(x0 * W_):int(x1 * W_)]; l = q[..., :3].mean(2, keepdims=True); m = np.median(l); q[..., :3] = np.clip(np.array(paint.hexc(col)) * (1 + (l - m) / max(m, .12) * k), 0, .96)
@who
def dot(): # Dot Larkspur, eighty-one, keeps the shark tooth museum
    B = mk(_npc(0, age=.92, muscle=.42, weight=.46, height=.34, prop=.5, race=(0, .05, .95), cup=.5, firm=.3), dict(head=1.10, hands=1.04, feet=1.04), {'nose/nose-scale-vert': .25, 'cheek/cheek-bones': .4, 'eyes/eye-scale': .5, 'mouth/mouth-scale-horiz': .25, 'ears/ear-scale': .4})
    t = W.tee(B, 1, .50, decal=(W.decal('word', '#f4efe2', '#e8b04a', '#f4efe2', '#23313a', 'ASK ME/ABOUT/TEETH'), (-.98, 2.25, .98, 4.2), 1), color='#2f6f74'); p = W.jeans(B, 1, None, .9)
    sk = _look(B, '#dca98a', {'old_caucasian_female': 1}, scalp=.6, hair='#d8d4cc', smooth=.08, blush=.45, lips='#b5525a', freckles=.35)
    return B, [t, p, W.shoes(B, 'runner'), W.library_hair(B, 'toigo_curled_under_bob'), W.cap(B, 'visor', .17), W.hoops(B, .13), W.chain(B, t, 1.2, .034), W.watch(B), W.eyes(B, '#5b8fa8'), *W.face_bits(B, 'eyebrow006')], sk, dict(dye=dye(bottom='#cfc3a6', shoes='#e9e4d8', hair='#a9a49b', brow='#8f897f', hat='#d9643a', metal='#e8e2d2'), sex='f', bake=dict(budgets=(22000, 6000, 1600, 420)))
@who
def vale(): # Preston Vale, developer: a cream suit, a tan and a plan for your pier
    B = mk(_npc(1, age=.62, muscle=.55, weight=.50, height=.62, prop=.85, race=(0, .05, .95)), dict(head=1.08, hands=1.04, feet=1.04), {'chin/chin-height': .3, 'chin/chin-width': .35, 'chin/chin-cleft': .3, 'cheek/cheek-bones': .5, 'nose/nose-scale-vert': .15, 'eyes/eye-scale': .3, 'mouth/mouth-scale-horiz': .5})
    m = W.whole(B, 'toigo_male_double-breasted_suit'); a = m.alb[..., :3]; tie = a[int(.18 * a.shape[0]):int(.305 * a.shape[0]), int(.475 * a.shape[1]):int(.56 * a.shape[1])].copy(); cloth(a, 0, 0, 1, 1, '#d8c9a6', .7); cloth(a, .43, .06, .77, .20, '#efece4', .3); a[int(.18 * a.shape[0]):int(.305 * a.shape[0]), int(.475 * a.shape[1]):int(.56 * a.shape[1])] = np.clip(tie[..., [1, 0, 2]] * [.95, .62, .60], 0, 1); cloth(a, .81, .04, .96, .20, '#6a4a30', .8)
    sk = _look(B, '#cf8c62', {'middleage_caucasian_male': .75, 'old_caucasian_male': .25}, scalp=.9, hair='#a08a5e', smooth=.25, blush=.35)
    return B, [m, W.shoes(B, 'loafer'), W.library_hair(B, 'short04'), W.watch(B), W.eyes(B, '#4b86c2'), *W.face_bits(B, 'eyebrow009')], sk, dict(dye=dye(shoes='#8a5a36', hair='#9c8a66', brow='#6d5a3c', metal='#f2b636'), bake=dict(budgets=(22000, 6000, 1600, 420)))
@who
def dix(): # the Commodore of the yacht club
    B = mk(_npc(1, age=.84, muscle=.45, weight=.80, height=.50, prop=.4, race=(0, 0, 1)), dict(head=1.10, hands=1.06, feet=1.05), {'stomach/stomach-pregnant': .55, 'nose/nose-scale-horiz': .4, 'nose/nose-volume': .4, 'cheek/cheek-volume': .5, 'neck/neck-double': .5, 'eyes/eye-scale': .3})
    m = W.whole(B, 'toigo_suit_with_jacket_and_bowtie'); a = m.alb[..., :3]; bow = a[int(.23 * a.shape[0]):int(.44 * a.shape[0]), int(.80 * a.shape[1]):int(.97 * a.shape[1])].copy(); st = a[0:int(.23 * a.shape[0]), int(.73 * a.shape[1]):].copy(); cloth(a, 0, 0, 1, 1, '#1f2a4c', .6); cloth(a, .535, 0, .73, .507, '#e2dccb', .5); cloth(a, .30, .463, .48, .98, '#e2dccb', .5); a[0:int(.23 * a.shape[0]), int(.73 * a.shape[1]):] = st; a[int(.23 * a.shape[0]):int(.44 * a.shape[0]), int(.80 * a.shape[1]):int(.97 * a.shape[1])] = np.clip(bow[..., [2, 1, 0]] * [1.1, .55, .35], 0, 1); cloth(a, .83, .575, .92, .735, '#c9973a', .8)
    sk = _look(B, '#d9907a', {'old_caucasian_male': 1}, scalp=.7, hair='#e6e2da', smooth=.15, blush=.9, mous=.9)
    return B, [m, W.shoes(B, 'loafer'), W.cap(B, 'captain'), W.under_hat(B, W.library_hair(B, 'short01')), beard(B, .34, 0, mous=170), W.watch(B), W.eyes(B, '#5b7f96'), *W.face_bits(B, 'eyebrow009')], sk, dict(dye=dye(shoes='#e9e4d8', hair='#c9c4ba', brow='#b9b4aa', hat='#d9d5cb', accent='#141a30', metal='#f2b636'), bake=dict(budgets=(22000, 6000, 1600, 420)))

# ---- townspeople. dyes = list of alternatives the game picks from
NB = dict(bake=dict(budgets=(9500, 3300, 1100, 340)))
MA, MC, MS = ({f'young_{r}_male': 1} for r in ('african', 'caucasian', 'asian')); FA, FC, FS = ({f'young_{r}_female': 1} for r in ('african', 'caucasian', 'asian'))
HAIRS = ['#17110e', '#2b1a12', '#5a3218', '#8a5a2c', '#d9b36a', '#3a2015']
def town(B, ms, sk, *dyes, sex='m', role='', **k): return B, ms, sk, dict(dye=dye(**dyes[0]), dyes=[dye(**d) for d in dyes], sex=sex, role=role, **NB, **k)
@who
def tourist():
    B = mk(_npc(1, age=.62, weight=.82, muscle=.4, height=.5, prop=.4), dict(head=1.08), {'stomach/stomach-pregnant': .5}); s = W.shirt(B, .80, 0, .03, print_='flamingo', scale=150, cols=['#fdf3e0', '#ff7fa8', '#e8553d'])
    return town(B, [s, W.jeans(B, 0, .84, .85), W.shoes(B, 'sandal'), W.cap(B, 'plain'), *short(B, .12, .07, 'back', 260, hat=True), W.shades(B), W.eyes(B, '#5b7f96'), *W.face_bits(B, 'eyebrow009')], _look(B, '#e2a286', {'middleage_caucasian_male': 1}, scalp=.7, hair='#8a6a48', blush=.7), dict(bottom='#c9b58c', shoes='#5a4030', sole='#3a2c22', hair='#a98a5c', brow='#8a6a48', hat='#f4f1ea'), dict(bottom='#7f8f78', shoes='#22303c', sole='#22303c', hair='#6a5038', brow='#5a4030', hat='#2d5a7a'))
@who
def surfer():
    B = mk(_npc(1, age=.42, muscle=.75, weight=.4, height=.6, prop=.9), MF, {'mouth/mouth-scale-horiz': .3}); t = W.tee(B, 0, .14); p = W.jeans(B, 0, .80, print_='hibiscus', scale=190, cols=['#1f6f8f', '#fdf3e0', '#f0b23c', '#134a63', '#2b8fae'])
    return town(B, [t, p, W.shoes(B, 'sandal'), *shag(B), W.eyes(B, '#4b86c2'), *W.face_bits(B, 'eyebrow004')], _look(B, '#cb9068', MC, scalp=.6, hair='#c9994c', blush=.4, freckles=.3), dict(top='#f4f1ea', shoes='#1f6f8f', sole='#1b2a33', hair='#e3bd72', brow='#a07a40'), dict(top='#ffcf5a', shoes='#26262b', sole='#26262b', hair='#6a4526', brow='#4a3018'))
@who
def street():
    B = mk(_npc(1, age=.44, muscle=.6, weight=.42, height=.6, prop=.8, race=(1, 0, .05)), MF, {'mouth/mouth-scale-horiz': .2}); t = W.tee(B, decal=(W.decal('number', '#2a2a35', ink='#2a2a35', text='07'), (-.95, 2.7, .95, 4.9), 1))
    return town(B, [t, W.jeans(B), W.shoes(B, 'sneaker'), W.chain(B, t, 1.5, .04), *cropped(B), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow001')], _look(B, '#7a4c34', {'young_african_male': 1}, scalp=1, hair='#120d0b'), dict(top='#f7f4ee', bottom='#3a3f4a', shoes='#d8322c', hair='#1a1310', brow='#120d0b'), dict(top='#ffd23d', bottom='#26304a', shoes='#f7f4ee', hair='#1a1310', brow='#120d0b'), dict(top='#8fd6c4', bottom='#c9b58c', shoes='#26262b', hair='#1a1310', brow='#120d0b'))
@who
def suit():
    B = mk(_npc(1, age=.6, muscle=.5, weight=.5, height=.58, prop=.7, race=(.1, .5, .5)), MF); m = W.whole(B, 'male_elegantsuit01'); return town(B, [m, W.shoes(B, 'loafer'), *short(B, .30, .07, 'side'), W.watch(B), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow001')], _look(B, '#d9a582', {'middleage_asian_male': .6, 'middleage_caucasian_male': .4}, scalp=.9, hair='#1c1512', beard=.25), dict(shoes='#1c1512', hair='#1f1815', brow='#1c1512'), dict(shoes='#4a2e1e', hair='#7f7a74', brow='#5b5652'))
@who
def vaquero():
    B = mk(_npc(1, age=.54, muscle=.6, weight=.55, height=.45, prop=.6, race=(.2, .2, .6)), MF); s = W.shirt(B, None, 0, .02, print_='plaid', scale=170, cols=['#efe6d2', '#b23a2e', '#1f2a3a']); return town(B, [s, W.jeans(B), W.shoes(B, 'boot'), W.hatw(B), *short(B, .12, .06, 'back', 260, hat='brim'), beard(B, .3, 0, mous=150), W.eyes(B, '#4a2c18'), *W.face_bits(B, 'eyebrow003')], _look(B, '#b67f58', {'middleage_caucasian_male': .7, 'middleage_african_male': .3}, scalp=.8, hair='#1a1310', beard=.4, mous=.8), dict(bottom='#3b557a', shoes='#5a3a24', hair='#1a1310', brow='#1a1310', hat='#e9d3a0'), dict(bottom='#2c2f38', shoes='#1f1a18', hair='#3a2a20', brow='#2a1e18', hat='#4a3526'))
@who
def grandpa():
    B = mk(_npc(1, age=.92, muscle=.35, weight=.5, height=.42, prop=.4), dict(head=1.09), {'nose/nose-scale-vert': .3, 'ears/ear-scale': .6}); s = W.shirt(B, .82, 0, .02, print_='palm', scale=170, cols=['#e8f0ea', '#4f9a8a', '#2f6f7f', '#9fcdbb']); return town(B, [s, W.jeans(B, 0, None, .85), W.shoes(B, 'loafer'), W.hatw(B), *short(B, .12, .06, 'back', 260, hat='brim'), W.shades(B, style=1), W.eyes(B, '#5b7f96'), *W.face_bits(B, 'eyebrow009')], _look(B, '#dca688', {'old_caucasian_male': 1}, scalp=.5, hair='#cfcabf', smooth=.1, blush=.4), dict(bottom='#d8c9a4', shoes='#7a5a3a', hair='#e2ded6', brow='#bdb8ae', hat='#efe0b8', glass='#8fb0a8'))
@who
def runner():
    B = mk(_npc(1, age=.48, muscle=.6, weight=.35, height=.55, prop=.9, race=(.1, .85, .1)), MF); return town(B, [W.tee(B, 0, .15), W.jeans(B, 0, .62, 1.), W.shoes(B, 'runner'), *short(B, .26, .05, 'front', seed=9), W.watch(B), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow004')], _look(B, '#d2a07a', MS, scalp=.9, hair='#15100e', blush=.3), dict(top='#21c7a9', bottom='#1d2430', shoes='#ff7a3c', hair='#1a1513', brow='#15100e'), dict(top='#ff5a5f', bottom='#26262b', shoes='#d6ff4a', hair='#1a1513', brow='#15100e'))
@who
def worker():
    B = mk(_npc(1, age=.55, muscle=.7, weight=.6, height=.55, race=(.5, .1, .4)), MF); m = W.whole(B, 'male_worksuit01'); c = m.comps(); big = np.bincount(c).argsort()[::-1]; m.part = np.where(c == big[1], W.PART['under'], W.PART['top']); m.alb = W.neutral(m.alb, W.uvm(m), .8); m.tint = True
    return town(B, [m, W.shoes(B, 'boot'), W.cap(B, 'plain'), *short(B, .12, .06, 'back', 260, hat=True), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow003')], _look(B, '#9a6844', {'middleage_african_male': .6, 'middleage_caucasian_male': .4}, scalp=.9, hair='#17110e', beard=.6, mous=.6), dict(top='#3f6fae', under='#f1ede4', shoes='#6a4a2a', hair='#17110e', brow='#17110e', hat='#f2b632'), dict(top='#5a6048', under='#d8d2c4', shoes='#3a2a20', hair='#17110e', brow='#17110e', hat='#2f4a3a'))
@who
def sundress():
    B = mk(_npc(0, age=.46, weight=.5, race=(1, 0, .1), cup=.55, firm=.7), dict(head=1.07), {'eyes/eye-scale': .2}); m = W.whole(B, 'toigo_bodice_dress_with_lace_ruffle_skirt'); return town(B, [m, W.shoes(B, 'sandal'), *afro(B), W.hoops(B, .2), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow002', 'eyelashes02')], _look(B, '#8a5638', FA, scalp=1, hair='#17100e', blush=.2, lips='#a03a45'), dict(shoes='#c98a4a', sole='#8a5a34', hair='#2a1b15', brow='#17100e'), sex='f')
@who
def jogger():
    B = mk(_npc(0, age=.45, muscle=.65, weight=.38, height=.52, prop=.9, race=(0, .8, .3), cup=.4, firm=.8), dict(head=1.06), {'eyes/eye-scale': .2}); t = W.garment(B, 'female_sportsuit01', lambda V, n: V[:, 1].mean() > 1, ylo=2.6); W.shirt_tex(t); return town(B, [t, W.leggings(B), W.shoes(B, 'runner'), W.library_hair(B, 'ponytail01'), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow010', 'eyelashes02')], _look(B, '#dcae8a', FS, scalp=.8, hair='#15100e', blush=.3), dict(top='#ff5fa2', shoes='#f7f4ee', hair='#241813', brow='#15100e'), dict(top='#7be0d0', shoes='#ffd23d', hair='#8a4a24', brow='#5a3218'), sex='f')
@who
def office():
    B = mk(_npc(0, age=.55, height=.52, prop=.8, race=(.15, .1, .75), cup=.45), dict(head=1.06)); m = W.whole(B, 'female_elegantsuit01'); return town(B, [m, W.shoes(B, 'flat', False), W.library_hair(B, 'toigo_curled_under_bob'), W.eyes(B, '#4f8a5b'), *W.face_bits(B, 'eyebrow002', 'eyelashes02')], _look(B, '#e0b090', {'middleage_caucasian_female': .6, 'young_caucasian_female': .4}, scalp=.8, hair='#5a3218', blush=.3, lips='#b03a48'), dict(shoes='#1b1517', hair='#7a4526', brow='#5a3218'), dict(shoes='#8a1f2d', hair='#d9b36a', brow='#a07a40'), sex='f')
@who
def beach():
    B = mk(_npc(0, age=.44, weight=.42, height=.55, prop=.95, cup=.5, firm=.7), dict(head=1.06), {'eyes/eye-scale': .25}); t = W.tee(B, 1, .14, 2.3, print_='hstripe', scale=70, cols=['#fdf6e8', '#2f7fa8']); return town(B, [t, W.hotpants(B), W.shoes(B, 'sandal'), W.library_hair(B, 'long01'), W.shades(B), W.eyes(B, '#4b86c2'), *W.face_bits(B, 'eyebrow010', 'eyelashes02')], _look(B, '#dfa780', FC, scalp=.7, hair='#c9994c', blush=.4, freckles=.3, lips='#c85a5f'), dict(bottom='#dfe6ec', shoes='#e8553d', sole='#c79a63', hair='#e8c680', brow='#a07a40'), dict(bottom='#3f6088', shoes='#26262b', sole='#8a5a34', hair='#6a3a22', brow='#4a2a18'), sex='f')
@who
def night():
    B = mk(_npc(0, age=.46, weight=.42, height=.56, prop=.95, race=(.1, .5, .5), cup=.5, firm=.8), dict(head=1.06), {'eyes/eye-scale': .3}); m = W.whole(B, 'toigo_halter_dress_midi', True); return town(B, [m, W.shoes(B, 'flat', False), W.library_hair(B, 'toigo_blunt_bob_with_bangs'), W.hoops(B, .16), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow002', 'eyelashes03')], _look(B, '#dcab88', {'young_asian_female': .6, 'young_caucasian_female2': .4}, scalp=.9, hair='#120d0e', blush=.3, lips='#b0203a', lid='#4a3550'), dict(top='#c2203f', shoes='#1b1517', hair='#1a1416', brow='#120d0e'), dict(top='#1f8f86', shoes='#e0b04a', hair='#c23a6a', brow='#5a2a35'), dict(top='#2a2350', shoes='#d9dde2', hair='#e8dcc0', brow='#8a6a48'), sex='f')
@who
def abuela():
    B = mk(_npc(0, age=.88, weight=.62, height=.35, prop=.4, race=(.1, .5, .5), cup=.6, firm=.3), dict(head=1.09)); m = W.whole(B, 'aethelraed_flapper_dress'); return town(B, [m, W.shoes(B, 'loafer', False), *_mop(B, lambda d, p: .16 + .16 * mh.sst(-.2, .4, d[:, 1]), 420, .34, .05, 21, v=.40), W.shades(B, style=1), W.eyes(B, '#4a2c18'), *W.face_bits(B, 'eyebrow006')], _look(B, '#d3a27e', {'old_asian_female': .7, 'old_caucasian_female': .3}, scalp=.7, hair='#bdb8b0', blush=.4, lips='#a8484f'), dict(shoes='#4a3a34', hair='#cfcac2', brow='#8d8880', glass='#b8a8c0'), sex='f')
@who
def student():
    B = mk(_npc(0, age=.42, weight=.5, height=.48, race=(.6, .1, .4), cup=.45), dict(head=1.08), {'eyes/eye-scale': .3}); t = W.tee(B, 1, decal=(W.decal('wave', '#ff7a3c', '#ffd23d', '#21a7c0', text='LOW TIDE'), (-.95, 2.1, .95, 4.0), 1)); return town(B, [t, W.jeans(B, 1), W.shoes(B, 'sneaker'), *bob(B), W.eyes(B, '#5a3a1c'), *W.face_bits(B, 'eyebrow002')], _look(B, '#b07a54', {'young_african_female': .5, 'young_caucasian_female': .5}, scalp=1, hair='#2a1a14', blush=.3, freckles=.3), dict(top='#f7f4ee', bottom='#4a6a94', shoes='#f2b632', hair='#4a2c1c', brow='#2a1a14'), dict(top='#cfe6e0', bottom='#2c2f38', shoes='#f7f4ee', hair='#241813', brow='#1a120e'), sex='f')
def _police(B, sk, hr, br, ey, lash=None, sex='m'):
    m = W.whole(B, 'male_casualsuit01', True); y = m.V[m.F].mean(1)[:, 1]; a = m.alb; m.part = np.where(y > B.J['pelvis'][1] + .82, W.PART['top'], np.where(y > B.J['pelvis'][1] + .50, W.PART['extra'], W.PART['bottom'])); q = W.shirt_tex(m, decal=(W.decal('badge'), (.55, 4.1, 1.35, 5.0), 1), color='#31466e'); g = paint.lin(a); q.alb = np.clip(paint.srgb(paint.lin(q.alb) * np.clip(g * 2, .35, 1.6)), 0, 1).astype(np.float32) if False else q.alb; q.nor = m.nor
    return town(B, [q, W.shoes(B, 'boot'), W.cap(B, 'captain'), *hr, W.watch(B), W.eyes(B, ey), *W.face_bits(B, br, lash or 'eyelashes01')], sk, dict(top='#2d4a7c', bottom='#1b2436', extra='#17171b', shoes='#17171b', hair='#241813', brow='#1c1512', hat='#1b2a4a', accent='#0f1626', metal='#e8c25a'), sex=sex, role='cop')
@who
def cop1(): B = mk(_npc(1, age=.55, muscle=.75, weight=.62, height=.6, prop=.7), MF, {'chin/chin-width': .4}); return _police(B, _look(B, '#d8a07e', {'middleage_caucasian_male': 1}, scalp=.9, hair='#3a2415', beard=.3, mous=.8), short(B, .12, .06, 'back', 260, hat=True), 'eyebrow003', '#5b7f96')
@who
def cop2(): B = mk(_npc(0, age=.5, muscle=.7, weight=.5, height=.6, prop=.8, race=(.7, 0, .3), cup=.4, firm=.8), MF); return _police(B, _look(B, '#8f5d3e', FA, scalp=1, hair='#17100e'), [*short(B, .12, .05, 'back', 260, hat=True), *bun(B, [0, B.J['eye_l'][1] - .36, hair.Scalp(B).c[2] - .98], .25)], 'eyebrow001', '#3b2314', 'eyelashes02', 'f')
@who
def pelican(): # the Pelican Boys
    B = mk(_npc(1, age=.48, muscle=.85, weight=.55, height=.58, prop=.7, race=(.3, .1, .6)), MF, {'chin/chin-width': .4, 'eyebrows/eyebrows-angle': -.6}); s = W.shirt(B, .78, 0, .03, print_='pelican', scale=170, cols=['#ff8f2e', '#fff3dc', '#7a3a10']); return town(B, [s, W.jeans(B, 0, .84, print_='camo', scale=260, cols=['#6b6f4c', '#3f4430', '#a39a6a', '#2a2d22']), W.shoes(B, 'boot'), W.cap(B, 'plain'), *short(B, .12, .06, 'back', 260, hat=True), beard(B, .24, 200, mous=80), W.shades(B), W.eyes(B, '#4a2c18'), *W.face_bits(B, 'eyebrow003')], _look(B, '#b98260', {'young_caucasian_male': .7, 'young_african_male': .3}, scalp=.9, hair='#1c1310', beard=.8, mous=.8), dict(shoes='#2a2320', hair='#241813', brow='#1c1310', hat='#7a3a10'), dict(shoes='#2a2320', hair='#8a4a24', brow='#6a3a1c', hat='#fff3dc'), role='gang')
@who
def bigman():
    B = mk(_npc(1, age=.52, muscle=.55, weight=.95, height=.56, prop=.4, race=(.3, .3, .4)), dict(head=1.04), {'stomach/stomach-pregnant': .5, 'neck/neck-double': .5}); t = W.tee(B, decal=(W.decal('word', '#ff5a3c', '#ffd23d', '#21a7c0', text='HOT/SAUCE'), (-1.3, 2.4, 1.3, 5.0), 1), color='#f3ecdf'); return town(B, [t, W.jeans(B, 0, .88, .6), W.shoes(B, 'sneaker'), W.library_hair(B, 'short04'), beard(B, .45, 280, mous=90), W.eyes(B, '#4a2c18'), *W.face_bits(B, 'eyebrow001')], _look(B, '#c08d66', {'young_caucasian_male': .5, 'young_asian_male': .5}, scalp=.9, hair='#2a1a14', beard=.8, mous=.8, blush=.3), dict(top='#26262b', bottom='#7c6a4c', shoes='#f1ede4', hair='#2a1a14', brow='#2a1a14'), dict(top='#e9e4da', bottom='#2f3f5a', shoes='#26262b', hair='#5a3218', brow='#4a2a18'))
@who
def holiday():
    B = mk(_npc(0, age=.62, weight=.68, height=.45, prop=.5, cup=.65, firm=.4), dict(head=1.08)); s = W.shirt(B, .80, 0, .02, print_='hibiscus', scale=170, cols=['#2f9fa8', '#fff6e2', '#ff7a5c', '#1b5f66', '#7ad0c8']); return town(B, [s, W.jeans(B, 1, .86, .8), W.shoes(B, 'sandal'), W.hatw(B), W.under_hat(B, W.library_hair(B, 'toigo_blunt_bob'), True), W.shades(B), W.eyes(B, '#4f8a5b'), *W.face_bits(B, 'eyebrow010')], _look(B, '#e4ab8c', {'middleage_caucasian_female': 1}, scalp=.7, hair='#a06a3a', blush=.6, lips='#c85a5f'), dict(bottom='#f1ede4', shoes='#c98a4a', sole='#8a5a34', hair='#c98a4a', brow='#8a5a34', hat='#f1dfae'), sex='f')
@who
def bouncer():
    B = mk(_npc(1, age=.52, muscle=.9, weight=.7, height=.62, prop=.7, race=(.8, .1, .1)), dict(head=1.0), {'chin/chin-width': .5}); m = W.whole(B, 'toigo_male_double-breasted_suit'); return town(B, [m, W.shoes(B, 'loafer'), W.shades(B), W.eyes(B, '#3b2314'), *W.face_bits(B, 'eyebrow003')], _look(B, '#6f4630', {'middleage_african_male': 1}, scalp=.35, hair='#120d0b', beard=.7, mous=.7), dict(shoes='#17171b', hair='#17171b', brow='#120d0b'), role='guard')
@who
def clerk():
    B = mk(_npc(1, age=.44, muscle=.4, weight=.45, height=.5, race=(.1, .5, .5)), dict(head=1.09), {'eyes/eye-scale': .35}); t = W.tee(B, decal=(W.decal('word', '#ffffff', '#ffd23d', '#ffffff', '#0d4a38', 'GULP/GO'), (.25, 3.7, 1.45, 4.9), 1), color='#1f9d74'); return town(B, [t, W.jeans(B, 0, None, .7), W.shoes(B, 'sneaker'), W.cap(B, 'plain'), *short(B, .12, .07, 'back', 260, hat=True), W.eyes(B, '#4a2c18'), *W.face_bits(B, 'eyebrow004')], _look(B, '#d6a57e', {'young_asian_male': .5, 'young_caucasian_male': .5}, scalp=.8, hair='#2a1a14', blush=.3), dict(bottom='#3a3a40', shoes='#f1ede4', hair='#3a2415', brow='#2a1a14', hat='#1f9d74'), role='clerk')
TOWN = [n for n in CAST if n in ('tourist', 'surfer', 'street', 'suit', 'vaquero', 'grandpa', 'runner', 'worker', 'sundress', 'jogger', 'office', 'beach', 'night', 'abuela', 'student', 'cop1', 'cop2', 'pelican', 'bigman', 'holiday', 'bouncer', 'clerk')]
