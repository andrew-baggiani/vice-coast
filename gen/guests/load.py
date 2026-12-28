"""a character file from the library -> plain arrays: metres, y up, facing +z, arms out, with the pull of every bone on every corner"""
import importlib.util, sys, pathlib; _s = importlib.util.spec_from_file_location('gpaths', pathlib.Path(__file__).with_name('paths.py')); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); WK, REPO = _m.WK, _m.REPO
import numpy as np, json
from glb import load
MIX = {'Hips': 'pelvis', 'Spine': 'spine_01', 'Spine1': 'spine_02', 'Spine2': 'spine_03', 'Neck': 'neck_01', 'Head': 'head'}
for S, s in (('Left', 'l'), ('Right', 'r')):
    MIX.update({S + 'Shoulder': 'clavicle_' + s, S + 'Arm': 'upperarm_' + s, S + 'ForeArm': 'lowerarm_' + s, S + 'Hand': 'hand_' + s, S + 'UpLeg': 'thigh_' + s, S + 'Leg': 'calf_' + s, S + 'Foot': 'foot_' + s, S + 'ToeBase': 'ball_' + s})
    for F, f in (('Thumb', 'thumb'), ('Index', 'index'), ('Middle', 'middle'), ('Ring', 'ring'), ('Pinky', 'pinky')): MIX.update({f'{S}Hand{F}{i}': f'{f}_0{i}_{s}' for i in (1, 2, 3)})
def quat(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
def guest(path):
    j, acc, img = load(path); N = j['nodes']; M = [None] * len(N); par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}
    def world(i):
        if M[i] is None:
            n = N[i]; m = np.eye(4)
            if 'matrix' in n: m = np.array(n['matrix'], float).reshape(4, 4).T
            else: m[:3, :3] = quat(n.get('rotation', [0, 0, 0, 1])) * np.array(n.get('scale', [1, 1, 1.])); m[:3, 3] = n.get('translation', [0, 0, 0])
            M[i] = world(par[i]) @ m if i in par else m
        return M[i]
    sk = j['skins'][0]; IB = acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float); A = np.stack([world(i) @ b for i, b in zip(sk['joints'], IB)]); p = j['meshes'][0]['primitives'][0]; a = p['attributes']; V0, N0 = acc(a['POSITION']).astype(float), acc(a['NORMAL']).astype(float); ji = acc(a['JOINTS_0']).astype(int); w = acc(a['WEIGHTS_0']).astype(float); w /= w.sum(1, keepdims=True)
    B = np.einsum('ij,ijkl->ikl', w, A[ji]); V = np.einsum('ikl,il->ik', B[:, :3, :3], V0) + B[:, :3, 3]; Nn = np.einsum('ikl,il->ik', B[:, :3, :3], N0); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-12; uv = acc(a['TEXCOORD_0']).astype(float); uv = uv / 65535 if j['accessors'][a['TEXCOORD_0']]['componentType'] == 5123 else uv
    name = lambda i: N[i]['name'].split(':')[-1]; J = {MIX[name(i)]: world(i)[:3, 3].copy() for i in sk['joints'] if name(i) in MIX}; ids = [MIX.get(name(i)) for i in sk['joints']]; T = acc(p['indices']).reshape(-1, 3).astype(int); m = j['materials'][p.get('material', 0)]; pb = m['pbrMetallicRoughness']; src = lambda t: j['textures'][t['index']]['source']; im = dict(d=img(src(pb['baseColorTexture'])).convert('RGB')); 
    if 'normalTexture' in m: im['n'] = img(src(m['normalTexture'])).convert('RGB')
    if 'metallicRoughnessTexture' in pb: im['m'] = img(src(pb['metallicRoughnessTexture'])).convert('RGB')
    return dict(V=V, N=Nn, UV=uv, T=T, ji=ji, jw=w, ids=ids, J=J, im=im)
if __name__ == '__main__':
    from view import view, textured
    from PIL import Image
    for f in sys.argv[1:]:
        g = guest(f); V, T = g['V'], g['T']; print(pathlib.Path(f).stem, 'corners', len(V), 'triangles', len(T), 'size', V.min(0).round(3), V.max(0).round(3), {k: v.size for k, v in g['im'].items()}); print({k: v.round(3).tolist() for k, v in g['J'].items() if k[-2:] != '_r' and '_0' not in k[3:-2] or k in ('spine_01', 'neck_01')}); D = np.asarray(g['im']['d']); h = g['J']['head']
        a = [view(V, T, textured(T, g['UV'], g['N'], D, .75), box=(-1, 1, -.02, 1.9), yaw=y, W=520) for y in (0, np.pi / 2, np.pi)] + [view(V, T, textured(T, g['UV'], g['N'], D, .85), box=(h[0] - .17, h[0] + .17, h[1] - .06, h[1] + .264), yaw=y, W=518) for y in (0, .8)]; H = min(x.shape[0] for x in a); Image.fromarray(np.concatenate([x[:H] for x in a], 1)).save(WK + pathlib.Path(f).stem + '_see.png')
