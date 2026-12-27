"""Bring a GLB from Blender into the game.
  Scenery : python3 import_glb.py lifeguard.glb --kit lifeguard --at 360,50 --at 360,130,1.57 [--no-collide]
            Material names pick the game shader: m0_white, m4_wood, m6_neon ... (ids in HANDOFF.md). Base colour comes from the material.
  Loose   : python3 import_glb.py flag.glb --kit flag --unplaced  (JSON on stdout, no map edits)
  Hero    : python3 import_glb.py hero.glb --hero          (meshes "body" and "head", same bone names and rest pose)
  Townie  : python3 import_glb.py npc_3.glb --npc 3        (0-7)
  Vehicle : python3 import_glb.py car_marlin.glb --car marlin   (meshes "body" and optional "lod")
Units are metres, +Y up and +Z forward in the GLB (Blender: facing -Y, export with +Y up)."""
import sys,argparse,json,re,os,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pygltflib import GLTF2
from sdf import pack,b64
from export_glb import load,J
CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'};NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def read(path):
    g=GLTF2().load(path);bl=g.binary_blob()
    def acc(i):
        a=g.accessors[i];v=g.bufferViews[a.bufferView];n=NC[a.type];dt=np.dtype(CT[a.componentType]);o=(v.byteOffset or 0)+(a.byteOffset or 0);st=v.byteStride or dt.itemsize*n
        if st==dt.itemsize*n:x=np.frombuffer(bl,dt,a.count*n,o).reshape(a.count,n)
        else:x=np.stack([np.frombuffer(bl,dt,n,o+k*st) for k in range(a.count)])
        return x.astype(float)/{'u1':255,'<u2':65535}[CT[a.componentType]] if a.normalized else x
    par={c:i for i,n in enumerate(g.nodes) for c in(n.children or [])}
    def world(i):
        n=g.nodes[i]
        if n.matrix:m=np.array(n.matrix).reshape(4,4).T
        else:
            x,y,z,w=n.rotation or [0,0,0,1];R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]);m=np.eye(4);m[:3,:3]=R*np.array(n.scale or [1,1,1]);m[:3,3]=n.translation or [0,0,0]
        return world(par[i])@m if i in par else m
    out=[]
    for i,n in enumerate(g.nodes):
        if n.mesh is None:continue
        M=np.eye(4) if n.skin is not None else world(i);jn=[g.nodes[k].name for k in g.skins[n.skin].joints] if n.skin is not None else None
        for p in g.meshes[n.mesh].primitives:
            v=acc(p.attributes.POSITION).astype(float);v=v@M[:3,:3].T+M[:3,3];t=acc(p.indices).reshape(-1,3).astype(int) if p.indices is not None else np.arange(len(v)).reshape(-1,3)
            if p.attributes.NORMAL is not None:N=acc(p.attributes.NORMAL)@np.linalg.inv(M[:3,:3])
            else:
                N=np.zeros_like(v);f=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);[np.add.at(N,t[:,k],f) for k in range(3)]
            N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);m=g.materials[p.material] if p.material is not None else None
            c=(m.pbrMetallicRoughness.baseColorFactor if m and m.pbrMetallicRoughness and m.pbrMetallicRoughness.baseColorFactor else [.6,.6,.6,1])[:3]
            sk=(acc(p.attributes.JOINTS_0).astype(int),acc(p.attributes.WEIGHTS_0).astype(float),jn) if p.attributes.JOINTS_0 is not None else None
            out.append(dict(node=n.name,mesh=g.meshes[n.mesh].name,v=v,t=t,n=N,mat=m.name if m else 'm0',col='#'+''.join('%02x'%round(min(max(x,0),1)**(1/2.2)*255) for x in c),skin=sk))
    return out
def ao(v,n): # cheap occlusion: darker toward the base and on undersides
    h=np.clip(v[:,1]/.6,0,1);return np.clip(.62+.38*h,0,1)*np.where(n[:,1]<-.5,.7,1)
def join(ps,part,bones=None):
    o=0;V=[];T=[];N=[];P=[];SI=[];SW=[]
    for p in ps:
        V.append(p['v']);T.append(p['t']+o);N.append(p['n']);P.append(np.full(len(p['v']),part(p)));o+=len(p['v'])
        if bones:
            if not p['skin']:raise SystemExit(f"mesh {p['node']} has no skin; parent it to the armature with weights")
            j,w,jn=p['skin'];bad=[b for b in jn if b not in bones]
            if bad:print('ignored extra bones:',bad)
            mp=np.array([bones.index(b) if b in bones else 0 for b in jn]);w=w/np.maximum(w.sum(1,keepdims=True),1e-9);q=np.floor(w*255+.5);q[np.arange(len(q)),w.argmax(1)]+=255-q.sum(1);SI.append(mp[j]);SW.append(q)
    V=np.concatenate(V);N=np.concatenate(N);return pack((V,np.concatenate(T),N,ao(V,N) if not bones else np.ones(len(V))*.95,np.concatenate(P)),(np.concatenate(SI),np.concatenate(SW)) if bones else None),len(V),sum(map(len,T))
def save(f,o):open(J+f,'w').write('export default '+json.dumps(o,separators=(',',':')))
pid=lambda p:int(re.match(r'p(\d+)',p['mat']).group(1)) if re.match(r'p(\d+)',p['mat']) else sys.exit(f"material '{p['mat']}' must be named pNN_label")
def pick(ps,n):return [p for p in ps if n in ((p['node'] or '')+' '+(p['mesh'] or '')).lower()]
def budget(n,t,mx):
    print(f'{n} vertices, {t} triangles');
    if t>mx:print(f'WARNING over the {mx} triangle budget; phones will feel it')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('glb');a.add_argument('--kit');a.add_argument('--at',action='append',default=[]);a.add_argument('--no-collide',action='store_true');a.add_argument('--hero',action='store_true');a.add_argument('--npc',type=int);a.add_argument('--car')
    a.add_argument('--unplaced',action='store_true',help='write one unplaced --kit as JSON on stdout, leaving kit.js alone')
    q=a.parse_args()
    if q.unplaced and (not q.kit or q.at or q.car or q.hero or q.npc is not None):
        a.error('--unplaced needs --kit without --at or other targets')
    ps=read(q.glb)
    if q.kit:
        mats=[];ix={}
        def part(p):
            k=(p['col'],p['mat'])
            if k not in ix:m=re.match(r'm(\d+)',p['mat']);ix[k]=len(mats);mats.append([p['col'],int(m.group(1)) if m else 0])
            return ix[k]
        m,n,t=join(ps,part)
        if q.unplaced:
            print(json.dumps({q.kit:dict(m=m,mats=mats,place=[],solid=not q.no_collide)},separators=(',',':')))
            sys.exit(0)
        budget(n,t,20000);txt=open(J+'kit.js').read();K=json.loads(txt.split('export default ',1)[1].strip().rstrip(';') or '{}');at=[[float(x) for x in s.split(',')] for s in q.at] or K.get(q.kit,{}).get('place') or sys.exit('give at least one --at x,z[,yaw[,scale]]');K[q.kit]=dict(m=m,mats=mats,place=at,solid=not q.no_collide)
        open(J+'kit.js','w').write('// Generated by gen/import_glb.py. Blender-made scenery kits: { name: { m, mats, place, solid } }\nexport default '+json.dumps(K,separators=(',',':'))+';\n')
    elif q.hero or q.npc is not None:
        P=load('people.js');T=P['hero'] if q.hero else P['npc'][q.npc]
        for k in('body','head'):
            s=pick(ps,k)
            if not s:print('no mesh named',k,'- kept the current one');continue
            T[k],n,t=join(s,pid,P['bones']);budget(n,t,45000 if q.hero else 9000)
        save('people.js',P)
    elif q.car:
        A=load('autos.js');C=A[q.car];L=[id(p) for p in pick(ps,'lod')];s=[p for p in ps if id(p) not in L];C['m'],n,t=join(s,pid);budget(n,t,32000);l=pick(ps,'lod')
        if l:C['lod'],n,t=join(l,pid);budget(n,t,9000)
        save('autos.js',A)
