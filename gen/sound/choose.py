"""Ranks every take of a sound by how well it is still recognised after trimming to the length the game uses (pick.py ranks the full takes; a take can be right as a whole and wrong in its first second).
usage: python3 choose.py [packed sound name ...]     writes $SND/short.json; * marks takes in use"""
import sys, os, glob, json, numpy as np
want = sys.argv[1:]; sys.argv = ['choose']
import pack
from check import load, tags
from targets import T
from scipy.signal import resample_poly
C = pack.SND + '/short.json'; S = json.load(open(C)) if os.path.exists(C) else {}; g = np.random.default_rng(1); names = set(tags(np.zeros(16000, np.float32)))
def heard(a, s): # best of two positions: the model divides time into fixed steps
    a = resample_poly(a, 160, 441); a = a / max(1e-6, np.abs(a).max()) * .95; best = (0, {})
    for lead in (3000, 9000):
        t = tags(np.concatenate([g.normal(size=lead) * 1e-3, a, g.normal(size=14000) * 1e-3]).astype(np.float32)); m = min(1, sum(t.get(x, 0) for x in T[s])); best = max(best, (m, t), key=lambda q: q[0])
    return best
for bank, D in pack.B.items():
    for n, (kind, picks, o) in D.items():
        if kind != 'one' or (want and n not in want): continue
        single = [p for p in picks if '+' not in p]; use = {os.path.basename(pack.find(p)) for p in single}; L = []
        for s in dict.fromkeys(q.split(':')[0] for p in picks for q in p.split('+')):
            if s not in T: continue
            for f in glob.glob(f'{pack.SND}/raw/{s}.*.mp3'):
                b = os.path.basename(f); k = f"{b}|{o['len']}|{o['hp']}"
                if k not in S:
                    a = pack.ends(pack.hp(load(f), o), o); m, t = heard(a, s); S[k] = [round(float(m), 2), round(len(a) / 44100, 2), ', '.join(f'{x} {v:.2f}' for x, v in sorted(t.items(), key=lambda q: -q[1])[:3])]
                L.append((S[k][0], b, S[k]))
        L.sort(key=lambda q: -q[0]); json.dump(S, open(C, 'w')); print(f'{n} ({len(L)} takes, {len(use)} used)')
        for i, (m, b, q) in enumerate(L):
            if i < 9 or b in use: print(f"  {'*' if b in use else ' '} {m:.2f} {b.split('.')[0]}:{b.split('.')[2][:5]} {b.split('.')[1]} {q[1]:.2f}s | {q[2]}", flush=True)
