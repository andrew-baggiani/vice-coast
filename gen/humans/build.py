"""Builds every character: python3 build.py [names]. Writes site/js/folk/*.js, site/tex/p/*.webp and info.js"""
import sys, os, json, pickle, numpy as np, cv2, bake, cast
from multiprocessing import Pool
from PIL import Image
S = bake.SITE; TMP = '/tmp/folk'; os.makedirs(TMP, exist_ok=True); os.makedirs(S + '/js/folk', exist_ok=True); os.makedirs(S + '/tex/p', exist_ok=True)
def one(n):
    B, ms, sk, m = cast.CAST[n](); c = bake.finish(n, B, ms, sk, 1024, **m.get('bake', {})); z = bake.pack(c, f'{S}/js/folk/{n}.js'); np.savez_compressed(f'{TMP}/{n}.npz', A=(c['A'] * 255 + .5).clip(0, 255).astype(np.uint8), N=(c['Nm'] * 255 + .5).clip(0, 255).astype(np.uint8)); json.dump(dict(role=m.get('role', '') or ('' if n in cast.TOWN else 'cast'), sex='f' if n in ('coral', 'juno', 'pilar', 'dot') else m.get('sex', 'm'), dyes=m.get('dyes', [m['dye']])), open(f'{TMP}/{n}.json', 'w')); return n, [len(l) for l in c['L']], len(c['V']), z // 1024
if __name__ == '__main__':
    names = sys.argv[1].split(',') if len(sys.argv) > 1 and sys.argv[1] else list(cast.CAST)
    with Pool(2) as p:
        for r in p.imap_unordered(one, names): print(*r, flush=True)
    al = list(cast.CAST); town = cast.TOWN; info = {n: json.load(open(f'{TMP}/{n}.json')) for n in al}; open(S + '/js/folk/info.js', 'w').write('// role, sex and dye choices per character; built by gen/humans/build.py\nexport default ' + json.dumps(info, separators=(',', ':')) + '\n')
    save = lambda i, f, q: Image.fromarray(i).save(f, quality=q, method=5)
    for n in al:
        if n not in town: d = np.load(f'{TMP}/{n}.npz'); [save(d[k], f'{S}/tex/p/{n}_{e}_1024.webp', q) for k, e, q in (('A', 'a', 88), ('N', 'n', 88))]
    for s in (512, 1024):
        for h in range(0, len(town), 8):
            for k, e, q in (('A', 'a', 86), ('N', 'n', 86)):
                im = np.zeros((s * 2, s * 4, 3), np.uint8)
                for i, n in enumerate(town[h:h + 8]): d = np.load(f'{TMP}/{n}.npz')[k]; d = cv2.resize(d, (s, s), interpolation=cv2.INTER_AREA) if s < 1024 else d; im[(i // 4) * s:(i // 4 + 1) * s, (i % 4) * s:(i % 4 + 1) * s] = d
                save(im, f'{S}/tex/p/crowd{h // 8}_{e}_{s}.webp', q)
