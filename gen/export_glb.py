"""Export the game's models to GLB so they open in Blender (or any DCC).
  python3 export_glb.py                -> ../blender/hero.glb, npc_*.glb, car_*.glb, wheel_*.glb
Materials are named "pNN_label": NN is the part id the game uses for colour, roughness and shader type."""
import json,base64,struct,os,numpy as np
D=os.path.dirname(os.path.abspath(__file__));J=os.path.join(D,'../site/js/');OUT=os.path.join(D,'../blender/');os.makedirs(OUT,exist_ok=True)
load=lambda f:json.loads(open(J+f).read().split('export default ',1)[1].rstrip().rstrip(';'))
PEOPLE={0:('skin','a9683f'),1:('tee','f4f1ea'),2:('overshirt','e8553d'),3:('pants','2d3a55'),4:('shoe','17a69a'),5:('sole','f3f0ea'),6:('hair','1c1210'),7:('metal','f2b636'),8:('eyewhite','f7f3ee'),9:('pupil','080606'),10:('lip','a8564c'),11:('mouth','3a0f12'),12:('teeth','fbf8f0'),13:('trim','f6f2ea'),14:('iris','5a3418'),15:('lens','1a0d2a')}
AUTO={0:('paint','18b7b0'),1:('glass','0c1a1e'),2:('blacktrim','141518'),3:('chrome','e8eaec'),4:('headlamp','f4f6ff'),5:('taillamp','a80d10'),6:('interior','1b1a1c'),7:('seat','7a3d22'),8:('grille','0a0b0d'),9:('stripe','f6efe0'),10:('plate','f3e9d2'),11:('amber','ff8a1c'),12:('rubber','111214'),13:('rim','c9ced4'),14:('disc','8d8f92'),15:('reverse','ffffff'),16:('wood','8a5a30')}
def arr(o):
    d=lambda k,t:np.frombuffer(base64.b64decode(o[k]),t);n=o['n'];lo,hi=np.array(o['lo']),np.array(o['hi'])
    r=dict(v=(d('pos','<u2').reshape(n,3)/65535*(hi-lo)+lo).astype('<f4'),n=(d('nor','i1').reshape(n,3)/127).astype('<f4'),p=d('part','u1'),t=d('idx','<u2' if n<65536 else '<u4').reshape(-1,3).astype('<u4'))
    if 'si' in o:r['j']=d('si','u1').reshape(n,4);r['w']=d('sw','u1').reshape(n,4)
    return r
def glb(path,parts,names,bones=None):
    buf=b'';views=[];acc=[];mats=[];mid={};meshes=[];nodes=[]
    def add(a,typ,ct,target=None,mm=False):
        nonlocal buf
        while len(buf)%4:buf+=b'\0'
        views.append({'buffer':0,'byteOffset':len(buf),'byteLength':a.nbytes,**({'target':target} if target else {})});buf+=a.tobytes()
        x={'bufferView':len(views)-1,'componentType':ct,'count':len(a) if typ!='SCALAR' else a.size,'type':typ}
        if mm:x['min']=a.min(0).tolist();x['max']=a.max(0).tolist()
        acc.append(x);return len(acc)-1
    for nm,o in parts:
        a=arr(o);prims=[];n=a['n']/np.maximum(np.linalg.norm(a['n'],axis=1,keepdims=True),1e-6);tp=a['p'][a['t'][:,0]]
        for p in np.unique(tp):
            t=a['t'][tp==p];u,ix=np.unique(t,return_inverse=True)
            if int(p) not in mid:
                l,h=names.get(int(p),('part','888888'));mid[int(p)]=len(mats);c=[(int(h[i:i+2],16)/255)**2.2 for i in(0,2,4)];mats.append({'name':f'p{int(p):02d}_{l}','pbrMetallicRoughness':{'baseColorFactor':c+[1],'metallicFactor':1 if l in('metal','chrome','rim') else 0,'roughnessFactor':.5}})
            A={'POSITION':add(a['v'][u],'VEC3',5126,34962,True),'NORMAL':add(n[u].astype('<f4'),'VEC3',5126,34962)}
            if 'j' in a:w=a['w'][u]/255.;w=(w/w.sum(1,keepdims=True)).astype('<f4');A['JOINTS_0']=add(np.where(w>0,a['j'][u],0).astype('u1'),'VEC4',5121,34962);A['WEIGHTS_0']=add(w,'VEC4',5126,34962)
            prims.append({'attributes':A,'indices':add(ix.reshape(-1).astype('<u4'),'SCALAR',5125,34963),'material':mid[int(p)]})
        meshes.append({'name':nm,'primitives':prims})
    g={'asset':{'version':'2.0','generator':'vice-coast'},'materials':mats,'meshes':meshes};top=[]
    if bones:
        bn,par,jt=bones
        for i,b in enumerate(bn):
            p=par[i];nodes.append({'name':b,'translation':[jt[i][k]-(jt[p][k] if p>=0 else 0) for k in range(3)]})
        for i,p in enumerate(par):
            if p>=0:nodes[p].setdefault('children',[]).append(i)
        ib=np.zeros((len(bn),4,4),'<f4')
        for i in range(len(bn)):ib[i]=np.eye(4);ib[i][3,:3]=-np.array(jt[i])
        g['skins']=[{'joints':list(range(len(bn))),'inverseBindMatrices':add(ib.reshape(-1,16),'MAT4',5126),'skeleton':0}];top.append(0)
    for i,m in enumerate(meshes):nodes.append({'name':m['name'],'mesh':i,**({'skin':0} if bones and 'JOINTS_0' in m['primitives'][0]['attributes'] else {})});top.append(len(nodes)-1)
    g.update(nodes=nodes,scenes=[{'nodes':top}],scene=0,bufferViews=views,accessors=acc,buffers=[{'byteLength':len(buf)}])
    j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);buf+=b'\0'*(-len(buf)%4)
    open(path,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(j)+8+len(buf))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(buf),0x004E4942)+buf)
if __name__=='__main__':
    P=load('people.js');B=(P['bones'],P['parents'])
    h=P['hero'];glb(OUT+'hero.glb',[('body',h['body']),('head',h['head'])],PEOPLE,(*B,h['joints']))
    for i,k in enumerate(P['npc']):glb(OUT+f'npc_{i}.glb',[('body',k['body']),('head',k['head'])],PEOPLE,(*B,k['joints']))
    A=load('autos.js')
    for k in ['marlin','brawler','calypso','gator','manatee','moto','boat']:glb(OUT+f'car_{k}.glb',[('body',A[k]['m'])]+([('lod',A[k]['lod'])] if 'lod' in A[k] else []),AUTO)
    for i,w in enumerate(A['wheels']):glb(OUT+f'wheel_{i}.glb',[('body',w)],AUTO)
    print(sorted(os.listdir(OUT)))
