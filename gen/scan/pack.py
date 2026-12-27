"""Writes the converted trees and props into the game: site/js/scan/*.js and site/tex/scan/*.webp"""
import paths
import json, sys, os, base64, numpy as np; from PIL import Image
OUT = paths.OUT; S = paths.SITE; os.makedirs(S + 'js/scan', exist_ok=True); os.makedirs(S + 'tex/scan', exist_ok=True); enc = lambda z: base64.b64encode(z.tobytes()).decode()
def tree(k):
    d = json.load(open(OUT + k + '.json')); P = np.array(d['p'], np.float32).reshape(-1, 3); N = np.array(d['n']).reshape(-1, 3); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; a, b = P.min(0), P.max(0)
    return dict(n=len(P), lo=[round(float(v), 4) for v in a], hi=[round(float(v), 4) for v in b], pos=enc(np.round((P - a) / (b - a) * 65535).astype('<u2')), nor=enc(np.round(N * 127).astype('i1')), uv=enc(np.round(np.clip(np.array(d['u']), 0, 1) * 65535).astype('<u2')), c=enc(np.round(np.clip(np.array(d['c']) / 1.2, 0, 1) * 255).astype('u1')), s=enc(np.array(d['s'], 'u1')), idx=enc(np.array(d['i'], '<u2')), h=round(d['h'], 3), w=round(d['w'], 3), wood=d['wood'], **({'tex': d['tex']} if d.get('tex') and d['tex'] != k else {}))
def web(src, dst, q=82, size=None, mode='RGB'):
    im = Image.open(OUT + src).convert(mode)
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(S + 'tex/scan/' + dst, quality=q, method=6); print(dst, os.path.getsize(S + 'tex/scan/' + dst) // 1024, 'KB')
if __name__ == '__main__':
    T = {}
    for k in ('broad', 'gnarl', 'isle', 'slim', 'palm', 'royal', 'sabal'):
        if not os.path.exists(OUT + k + '.json'): continue
        T[k] = tree(k)
        if os.path.exists(OUT + k + '_c.png'): web(k + '_c.png', k + '_c.webp'); web(k + '_c.png', k + '_c512.webp', 80, (1024, 512)); web(k + '_m.png', k + '_m.webp', 70, None, 'L'); web(k + '_m.png', k + '_m512.webp', 72, (1024, 512), 'L')
        web(k + '_fc.png', k + '_fc.webp', 84); web(k + '_fm.png', k + '_fm.webp', 80, None, 'L')
    open(S + 'js/scan/trees.js', 'w').write('// Trees built from Poly Haven scans (CC0) by gen/scan/trees.py, and palms modelled by gen/scan/palms.py\nexport default ' + json.dumps(T, separators=(',', ':')) + ';\n'); print('trees.js', os.path.getsize(S + 'js/scan/trees.js') // 1024, 'KB')
    if os.path.exists(OUT + 'props.json'):
        open(S + 'js/scan/props.js', 'w').write('// Street furniture from Poly Haven scans (CC0), packed by gen/scan/props.py\nexport default ' + json.dumps(json.load(open(OUT + 'props.json')), separators=(',', ':')) + ';\n'); print('props.js', os.path.getsize(S + 'js/scan/props.js') // 1024, 'KB'); web('props_c.png', 'props_c.webp', 84); web('props_c.png', 'props_c1.webp', 82, (1024, 1024)); web('props_n.png', 'props_n.webp', 88); web('props_n.png', 'props_n1.webp', 86, (1024, 1024))
    if os.path.exists(OUT + 'furn.json'):
        open(S + 'js/scan/furn.js', 'w').write('// Furniture and stock for the rooms, from Poly Haven scans (CC0), packed by gen/scan/furn.py. Loaded once the game is running\nexport default ' + json.dumps(json.load(open(OUT + 'furn.json')), separators=(',', ':')) + ';\n'); print('furn.js', os.path.getsize(S + 'js/scan/furn.js') // 1024, 'KB'); web('furn_c.png', 'furn_c.webp', 84); web('furn_c.png', 'furn_c1.webp', 82, (1024, 1024)); web('furn_n.png', 'furn_n.webp', 86); web('furn_n.png', 'furn_n1.webp', 86, (1024, 1024))
