import json, struct, numpy as np, io
from PIL import Image
def load(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); o=20+n; m=struct.unpack('<I',b[o:o+4])[0]; B=b[o+8:o+8+m]
    CT={5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
    def acc(i):
        a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; of=v.get('byteOffset',0)+a.get('byteOffset',0); c=NC[a['type']]; t=np.dtype(CT[a['componentType']]); s=v.get('byteStride',0) or t.itemsize*c
        if s==t.itemsize*c: return np.frombuffer(B,t,a['count']*c,of).reshape(-1,c)
        return np.stack([np.frombuffer(B,t,c,of+k*s) for k in range(a['count'])])
    def img(i): v=j['bufferViews'][j['images'][i]['bufferView']]; o=v.get('byteOffset',0); return Image.open(io.BytesIO(B[o:o+v['byteLength']]))
    return j,acc,img
