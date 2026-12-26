import sys, json, base64, numpy as np, time, bake, cast, paint
from PIL import Image
from wardrobe import PART
b = lambda a, t: base64.b64encode(np.asarray(a, t).tobytes()).decode(); K = {v: k for k, v in PART.items()}
def run(names, out='/home/claude/lab/p', lod=0, S=1024, **k):
    O = []
    for n in names:
        t = time.time(); B, ms, sk, meta = cast.CAST[n](); kk = dict(k); kk.update(meta.get('bake', {})); c = bake.finish(n, B, ms, sk, S, **kk); Image.fromarray((c['A'] * 255).clip(0, 255).astype(np.uint8)).save(f'{out}_{n}_a.png'); Image.fromarray((c['Nm'] * 255).clip(0, 255).astype(np.uint8)).save(f'{out}_{n}_n.png'); dye = np.ones((len(c['V']), 3))
        for p in np.unique(c['part']):
            h = meta['dye'].get(K[p]); m = c['part'] == p
            if p in c['tint'] and h: dye[m] = paint.lin(paint.hexc(h)) * 2
        O.append(dict(n=n, a=f'/lab/p_{n}_a.png', nm=f'/lab/p_{n}_n.png', p=b(c['V'], '<f4'), nor=b(c['N'], '<f4'), uv=b(c['UV'], '<f4'), c=b(dye * c['ao'][:, None], '<f4'), i=b(c['L'][lod], '<u4'), jaw=b(c['MD'][:, [0, 1, 2]].transpose(1, 0, 2), '<f4'))); print(n, 'tris', [len(l) for l in c['L']], 'verts', len(c['V']), 'atlas x%.2f' % c['scale'], '%.1fs' % (time.time() - t)); bake.pack(c, f'/tmp/{n}.js') and print('packed', __import__('os').path.getsize(f'/tmp/{n}.js'))
    json.dump(O, open(out + '.json', 'w'))
if __name__ == '__main__': run(sys.argv[1].split(','), lod=int(sys.argv[2]) if len(sys.argv) > 2 else 0)
