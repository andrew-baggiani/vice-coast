"""Motion library: Quaternius Universal Animation Library 1 and 2 (CC0) retargeted to the game skeleton."""
import json, struct, numpy as np, zlib, base64, sys, mh, cast
from pieces import BONES, BI
SRC = mh.SRC; FPS = 24
CORE = BONES[:22]; FING = BONES[24:]
# game name: (library clip, loop, hand pose)
CLIPS = {k: v for k, v in [l.split('=') for l in '''idle=Idle_Loop
look=Idle_LookAround_Loop
arms=Idle_FoldArms_Loop
tired=Idle_Tired_Loop
talk=Idle_Talking_Loop
phone=Idle_TalkingPhone_Loop
rail=Idle_Rail_Loop
no=Idle_No_Loop
yes=Yes
walk=Walk_Loop
walkF=Walk_Formal_Loop
walk2=Walk_Fwd_Loop
walkB=Walk_Bwd_Loop
walkL=Walk_L_Loop
walkR=Walk_R_Loop
carry=Walk_Carry_Loop
jog=Jog_Fwd_Loop
jogLL=Jog_Fwd_LeanL_Loop
jogLR=Jog_Fwd_LeanR_Loop
jogB=Jog_Bwd_Loop
jogL=Jog_Left_Loop
jogR=Jog_Right_Loop
sprint=Sprint_Loop
sprintX=Sprint_Exit
crouch=Crouch_Idle_Loop
crouchF=Crouch_Fwd_Loop
turnL=Turn90_L
turnR=Turn90_R
jumpS=Jump_Start
jump=Jump_Loop
jumpE=Jump_Land
roll=Roll
vault=SafetyVault
up1=ClimbUp_1m
up2=ClimbUp_2m
slideS=Slide_Start
slide=Slide_Loop
slideE=Slide_Exit
flip=BackFlip
kip=KipUp
swimI=Swim_Idle_Loop
swim=Swim_Fwd_Loop
drive=Driving_Loop
sit=Sitting_Idle_Loop
sit2=Sitting_Idle03_Loop
sitT=Sitting_Talking_Loop
sitIn=Sitting_Enter
sitOut=Sitting_Exit
ground=GroundSit_Idle_Loop
pistol=Pistol_Idle_Loop
aim=Pistol_Aim_Neutral
aimU=Pistol_Aim_Up
aimD=Pistol_Aim_Down
shoot=Pistol_Shoot
reload=Pistol_Reload
jab=Punch_Jab
cross=Punch_Cross
hook=Melee_Hook
upper=Melee_Uppercut
kick=Kick
hitC=Hit_Chest
hitH=Hit_Head
hitS=Hit_Stomach
hitK=Hit_Knockback
dead=Death01
dead2=Death02
throw=OverhandThrow
dance=Dance_Loop
cheer=Celebration
cry=Crying
shock=Surprise
use=Interact
pick=PickUp_Table
kneel=PickUp_Kneeling
fix=Fixing_Kneeling
drink=Drink
eat=Consume
till=Counter_Idle_Loop
give=Counter_Give
show=Counter_Show
angry=Counter_Angry
cast=Fish_Cast
fish=Fish_Cast_Idle_Loop
reel=Fish_Reel
lay=IdleToLay
rise=LayToIdle
air=LiftAir_Fall_Air_Loop
land=LiftAir_Fall_Impact
push=Push_Loop'''.split('\n')]}
# true travel speeds, from the root-motion edition of the library
SPEED = dict(walk=1.01, walkF=1.01, walk2=1.05, walkB=1.09, walkL=.75, walkR=.67, carry=.74, jog=5.85, jogLL=5.87, jogLR=5.83, jogB=3.53, jogL=3.53, jogR=3.53, sprint=8.61, crouchF=1.44)
HANDS = dict(relax=('Idle_Loop', 0), fist=('Punch_Jab', .45), gun=('Pistol_Idle_Loop', 0), wheel=('Driving_Loop', 0), flat=('Push_Loop', 0), phone=('Idle_TalkingPhone_Loop', .5), open=('Surprise', .5), rail=('Idle_Rail_Loop', 0))
class Glb:
    def __init__(s, f):
        b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20 + n]); s.b = b[28 + n:]; N = s.j['nodes']; s.id = {x['name']: i for i, x in enumerate(N)}; s.par = np.full(len(N), -1)
        for i, x in enumerate(N):
            for c in x.get('children', []): s.par[c] = i
        s.T = np.array([x.get('translation', [0, 0, 0]) for x in N], float); s.R = np.array([x.get('rotation', [0, 0, 0, 1]) for x in N], float); s.order = []
        def go(i): s.order.append(i); [go(c) for c in N[i].get('children', [])]
        [go(i) for i in range(len(N)) if s.par[i] < 0]; s.an = {a['name']: a for a in s.j['animations']}
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; d = np.frombuffer(s.b, {5126: '<f4', 5122: '<i2', 5123: '<u2'}[a['componentType']], a['count'] * n, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, n); return d / 32767. if a['componentType'] == 5122 else d.astype(float)
    def pose(s, clip, times): # local rotations and translations at the given times
        R = np.repeat(s.R[None], len(times), 0); T = np.repeat(s.T[None], len(times), 0); end = 0
        if clip:
            a = s.an[clip]
            for c in a['channels']:
                q = a['samplers'][c['sampler']]; t = s.acc(q['input'])[:, 0]; v = s.acc(q['output']); end = max(end, t[-1]); n = c['target']['node']; p = c['target']['path']; i = np.clip(np.searchsorted(t, times, 'right') - 1, 0, len(t) - 2) if len(t) > 1 else np.zeros(len(times), int); f = np.clip((times - t[i]) / np.maximum(t[np.minimum(i + 1, len(t) - 1)] - t[i], 1e-9), 0, 1)[:, None]; A, B = v[i], v[np.minimum(i + 1, len(t) - 1)]
                if p == 'rotation': B = np.where((A * B).sum(1, keepdims=True) < 0, -B, B); r = A * (1 - f) + B * f; R[:, n] = r / np.linalg.norm(r, axis=1, keepdims=True)
                elif p == 'translation': T[:, n] = A * (1 - f) + B * f
        return R, T
    def world(s, R, T):
        G = np.zeros_like(R); P = np.zeros_like(T)
        for i in s.order:
            p = s.par[i]
            if p < 0: G[:, i], P[:, i] = R[:, i], T[:, i]
            else: G[:, i] = qm(G[:, p], R[:, i]); P[:, i] = P[:, p] + qr(G[:, p], T[:, i])
        return G, P
    def dur(s, clip): return max(s.j['accessors'][q['input']]['max'][0] for q in s.an[clip]['samplers'])
def qm(a, b): ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def qc(q): return q * np.array([-1, -1, -1, 1.])
def qr(q, v): u = q[..., :3]; w = q[..., 3:]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)
def arc(a, b): a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); q = np.r_[np.cross(a, b), 1 + a @ b]; return q / np.linalg.norm(q)
PAR = {}
for sd in 'lr': PAR.update({f'clavicle_{sd}': 'spine_03', f'upperarm_{sd}': f'clavicle_{sd}', f'lowerarm_{sd}': f'upperarm_{sd}', f'hand_{sd}': f'lowerarm_{sd}', f'thigh_{sd}': 'pelvis', f'calf_{sd}': f'thigh_{sd}', f'foot_{sd}': f'calf_{sd}', f'ball_{sd}': f'foot_{sd}', f'eye_{sd}': 'head'})
PAR.update({'spine_01': 'pelvis', 'spine_02': 'spine_01', 'spine_03': 'spine_02', 'neck_01': 'spine_03', 'head': 'neck_01'})
for sd in 'lr':
    for f in ('thumb', 'index', 'middle', 'ring', 'pinky'): PAR.update({f'{f}_01_{sd}': f'hand_{sd}', f'{f}_02_{sd}': f'{f}_01_{sd}', f'{f}_03_{sd}': f'{f}_02_{sd}'})
NEXT = {'clavicle': 'upperarm', 'upperarm': 'lowerarm', 'lowerarm': 'hand', 'hand': 'middle_01', 'thigh': 'calf', 'calf': 'foot', 'foot': 'ball'}
def child(b):
    if b[-2:] in ('_l', '_r') and b[:-2] in NEXT: return NEXT[b[:-2]] + b[-2:]
    if '_01_' in b: return b.replace('_01_', '_02_')
    if '_02_' in b: return b.replace('_02_', '_03_')
    return {'spine_01': 'spine_02', 'spine_02': 'spine_03', 'spine_03': 'neck_01', 'neck_01': 'head'}.get(b)
b2 = lambda b: 'Head' if b == 'head' else b
def main():
    L = [Glb(f'{SRC}/UAL1.glb'), Glb(f'{SRC}/UAL2.glb')]; B = cast.mk(dict(gender=1, age=.45, muscle=.5, weight=.5, height=.5, prop=.8, race=(.3, .2, .5))); gy = B.P[:13380, 1].min(); J = {k: (v - [0, gy, 0]) * .1 for k, v in B.J.items()}; out = {}; blob = []; rep = []
    ref = []
    for g in L:
        R0, T0 = g.pose(None, np.zeros(1)); G0, P0 = g.world(R0, T0); al = {}
        for b in BONES:
            if b.startswith('eye'): continue
            c = child(b); al[b] = arc(J[c] - J[b], P0[0, g.id[b2(c)]] - P0[0, g.id[b2(b)]]) if c else (al[PAR[b]] if ('_03_' in b or b.startswith('ball')) else np.array([0, 0, 0, 1.]))
        for b in ('spine_01', 'spine_02', 'spine_03', 'neck_01', 'pelvis', 'head'): al[b] = np.array([0, 0, 0, 1.]) # torso shapes differ on purpose: keep the body's own posture
        ref.append((G0, P0, al))
    def solve(g, k, clip, tm, bones):
        G0, P0, al = ref[k]; R, T = g.pose(clip, tm); G, P = g.world(R, T); W = {b: qm(qm(G[:, g.id[b2(b)]], qc(np.repeat(G0[:, g.id[b2(b)]], len(tm), 0))), np.repeat(al[b][None], len(tm), 0)) for b in BONES if not b.startswith('eye')}; return W, P, P0
    for name, src in CLIPS.items():
        k = 0 if src in L[0].an else 1; g = L[k]; assert src in g.an, src; d = g.dur(src); loop = src.endswith('_Loop'); n = max(2, int(round(d * FPS)) + (0 if loop else 1)); tm = np.arange(n) / (n if loop else n - 1) * d; W, P, P0 = solve(g, k, src, tm, BONES); hip = J['pelvis'][1] / P0[0, g.id['pelvis'], 1]
        loc = {b: W[b] if b == 'pelvis' else qm(qc(W[PAR[b]]), W[b]) for b in CORE}; pel = (P[:, g.id['pelvis']] - P0[0, g.id['pelvis']]) * hip + J['pelvis']
        # keep soles on the ground the way the source clip does
        pos = {'pelvis': pel}
        for b in CORE[1:]: p = PAR[b]; pos[b] = pos[p] + qr(W[p], np.repeat((J[b] - J[p])[None], n, 0))
        sole = np.min([pos[b][:, 1] - J[b][1] for b in ('foot_l', 'foot_r', 'ball_l', 'ball_r')], 0); srcs = np.min([(P[:, g.id[b]] - P0[0, g.id[b]])[:, 1] for b in ('foot_l', 'foot_r', 'ball_l', 'ball_r')], 0) * hip
        if name not in ('swim', 'swimI', 'air', 'sit', 'sit2', 'sitT', 'drive', 'ground', 'lay', 'rise', 'kip', 'sitIn', 'sitOut'): pel[:, 1] += np.clip(srcs - sole, -.12, .12)
        sp = 0.
        if loop and name.startswith(('walk', 'jog', 'sprint', 'crouchF', 'carry')): # natural travel speed from the planted foot
            v = []
            for sd in 'lr':
                for f in ('ball_', 'foot_'): q = P[:, g.id[f + sd]] * hip; h = q[:, 1]; dv = (np.roll(q, -1, 0) - np.roll(q, 1, 0)) / (2 * d / n); m = h < h.min() + .012; v.append(np.median(np.hypot(dv[m][:, 0], dv[m][:, 2])))
            v = [max(v[0], v[1]), max(v[2], v[3])]
            sp = float(np.mean(v))
        Q = np.stack([loc[b] for b in CORE], 1); s = np.sign((Q[:-1] * Q[1:]).sum(-1)); s[s == 0] = 1; Q[1:] *= np.cumprod(s, 0)[..., None]; q = np.round(Q * 32767).astype(np.int64).reshape(n, -1); p = np.round((pel - J['pelvis']) / J['pelvis'][1] * 16000).astype(np.int64); D = np.hstack([q, p]); o = []
        for c in range(D.shape[1]): dd = np.diff(D[:, c], prepend=0) & 65535; o += [(dd & 255).astype(np.uint8).tobytes(), (dd >> 8).astype(np.uint8).tobytes()]
        sp = SPEED.get(name, sp); out[name] = [n, round(d, 4), int(loop), round(sp, 3)]; blob.append(b''.join(o)); rep.append((name, n, round(sp, 2)))
    H = {}
    for h, (src, f) in HANDS.items():
        k = 0 if src in L[0].an else 1; g = L[k]; W, _, _ = solve(g, k, src, np.array([g.dur(src) * f]), BONES); H[h] = [round(float(x), 4) for b in FING for x in qm(qc(W[PAR[b]]), W[b])[0]]
    z = zlib.compress(b''.join(blob), 9); open(sys.argv[1] if len(sys.argv) > 1 else '../../site/js/clips.js', 'w').write('// Quaternius Universal Animation Library 1 and 2, CC0. Built by gen/humans/clips.py\nexport default ' + json.dumps(dict(bones=BONES, par=[-1] + [BI[PAR[b]] for b in BONES[1:]], core=len(CORE), clips=out, hands=H), separators=(',', ':'))[:-1] + ',"z":"' + base64.b64encode(z).decode() + '"}\n'); print(len(z), sum(r[1] for r in rep)); print([r for r in rep if r[2]])
main()
