"""Listens to the packed recordings the way they are heard in the game, with some room noise around them, and lists the ones that are no longer recognised.
usage: python3 verify.py      (run after pack.py; needs the same recogniser as check.py)"""
import json, os, numpy as np
from check import load, tags
from targets import T
SND = os.environ.get('SND', '/home/claude/snd'); here = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(here + '/report.json')); score = json.load(open(SND + '/score.json')); L = []; n_ = 0; g = np.random.default_rng(1)
for n, r in R.items():
    if r['kind'] == 'cut': continue
    for i, src in enumerate(r['from']):
        P = src.split('+'); W = {c for q in P for c in T.get(q.split('.')[0], [])}; f = f'{SND}/final/{n}.{i}.mp3'
        if not os.path.exists(f) or not W: continue
        a = load(f, 16000); a = a / np.abs(a).max() * .95; best = (0, {})
        for lead in (3000, 9000): # the model divides time into fixed steps, so try two positions
            t = tags(np.concatenate([g.normal(size=lead) * 1e-3, a, g.normal(size=14000) * 1e-3]).astype(np.float32)); m = min(1, sum(t.get(x, 0) for x in W)); best = max(best, (m, t), key=lambda q: q[0])
        n_ += 1; L.append((round(best[0], 2), max(score[q + '.mp3']['match'] for q in P), f'{n}.{i}', '+'.join(q.split('.')[2][:5] for q in P), ', '.join(f'{k} {v:.2f}' for k, v in sorted(best[1].items(), key=lambda q: -q[1])[:3])))
L.sort(); print(n_, 'recordings;', sum(q[0] >= .5 for q in L), 'clearly recognised,', sum(.2 <= q[0] < .5 for q in L), 'plausible,', sum(q[0] < .2 for q in L), 'not recognised'); [print(*q, sep=' | ') for q in L if q[0] < .2 or q[0] < q[1] * .4]
