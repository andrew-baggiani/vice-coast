"""builds only the named cast members and adds them to info.js without touching anybody else: python3 some.py dot,vale"""
import sys, json, re, numpy as np; from multiprocessing import Pool; from PIL import Image; import bake, cast; from build import one, TMP
S = bake.SITE
if __name__ == '__main__':
    names = sys.argv[1].split(',')
    with Pool(2) as p:
        for r in p.imap_unordered(one, names): print(*r, flush=True)
    f = S + '/js/folk/info.js'; info = json.loads(re.search(r'export default (\{.*\})', open(f).read(), re.S).group(1))
    for n in names:
        info[n] = json.load(open(f'{TMP}/{n}.json')); d = np.load(f'{TMP}/{n}.npz')
        for k, e in (('A', 'a'), ('N', 'n')): Image.fromarray(d[k]).save(f'{S}/tex/p/{n}_{e}_1024.webp', quality=88, method=5)
    open(f, 'w').write('// role, sex and dye choices per character; built by gen/humans/build.py\nexport default ' + json.dumps(info, separators=(',', ':')) + '\n')
