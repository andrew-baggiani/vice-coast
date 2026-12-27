"""Scores every downloaded take: is it recognised as the right thing, loud enough, clean, and (for loops) steady? Prints a ranking and writes $SND/score.json"""
import os, sys, glob, json, re, numpy as np
from check import load, tags, onsets
from targets import T, LOOP
SND = os.environ.get('SND', '/home/claude/snd'); names = set(tags(np.zeros(16000, np.float32))); C = SND + '/score.json'; S = json.load(open(C)) if os.path.exists(C) else {}
db = lambda x: 20 * np.log10(x + 1e-9)
def frames(a, h): n = len(a) // h; return a[:n * h].reshape(n, h)
for f in sorted(glob.glob(SND + '/raw/*.mp3')):
    n, st, g = os.path.basename(f)[:-4].split('.')
    if n not in T: print('no target for', n); continue
    a = load(f); t = tags(load(f, 16000)); lab = [x for x in T[n] if x in names]; m = min(1, sum(t[x] * (1 if i < 5 else .7) for i, x in enumerate(lab))); top = sorted(t.items(), key=lambda q: -q[1])[:3]
    pk = np.abs(a).max(); e = db(np.sqrt((frames(a, 441) ** 2).mean(1))); act = e > e.max() - 30; q = {'n': n, 'set': st, 'match': round(float(m), 3), 'peak': round(float(db(pk)), 1), 'hits': len(onsets(a)), 'len': round(len(a) / 44100, 2), 'on': round(float(act.argmax() / 100), 2), 'off': round(float((len(act) - act[::-1].argmax()) / 100), 2), 'flat': int((np.abs(a) > .999 * pk).sum() if pk > .98 else 0), 'top': ', '.join(f'{k} {v:.2f}' for k, v in top)}
    if n in LOOP: # steady? spread of loudness and of brightness over quarter seconds
        z = frames(a, 11025); r = db(np.sqrt((z ** 2).mean(1))); sp = np.abs(np.fft.rfft(z * np.hanning(11025), axis=1)); cen = (sp * np.arange(sp.shape[1])).sum(1) / sp.sum(1); q['wob'] = round(float(r.std()), 2); q['bri'] = round(float(cen.std() / cen.mean()), 3); q['trend'] = round(float(r[len(r) // 2:].mean() - r[:len(r) // 2].mean()), 1)
    S[os.path.basename(f)] = q
json.dump(S, open(C, 'w')); by = {}
for k, q in S.items():
    if os.path.exists(SND + '/raw/' + k): by.setdefault(q['n'], []).append((k, q))
want = sys.argv[1:]
for n in T:
    if n not in by: print(f'{n:13s} NONE'); continue
    if want and n not in want: continue
    L = sorted(by[n], key=lambda q: -q[1]['match']); print(n + (' (loop)' if n in LOOP else ''))
    for k, q in L[:4]: print(f"   {k.split('.')[2][:6]} {q['set']:9s} match {q['match']:.2f} peak {q['peak']:5.1f} hits {q['hits']:2d} {q['on']:.2f}-{q['off']:.2f}" + (f" wob {q['wob']:.1f} bri {q['bri']:.2f} trend {q['trend']:+.1f}" if 'wob' in q else '') + f" | {q['top']}")
