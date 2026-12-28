import sys; from paths import *
import numpy as np, mh
from pieces import SHAPES,MORPHS
from fit import body_faces
from scipy.interpolate import RBFInterpolator
def ray_z(V,T,x,y,front=True): # front surface over a point of the face
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    S=rs.EmbreeScene(); TriangleMesh(S,V[T].astype(np.float32)); o=np.array([[x,y,50.]],np.float32); d=np.array([[0,0,-1.]],np.float32); return 50-float(S.run(o,d,query='DISTANCE')[0])
def base_marks(P,J):
    BT=body_faces(); L={}; ez=J['eye_l'][1]; ids=np.unique(BT); q=P[ids]; mid=ids[(np.abs(q[:,0])<.06)&(q[:,1]<ez)&(q[:,1]>ez-1.4)&(q[:,2]>J['head'][2])]; L['nose']=P[mid[np.argmax(P[mid,2])]]
    m=P[mh.group('joint-mouth')].mean(0); lip=P[mid]; k=np.abs(lip[:,1]-m[1])<.05; 
    sm=np.linalg.norm(SHAPES[:,2],axis=1); near=(np.abs(P[:,1]-m[1])<.25)&(P[:,2]>J['head'][2]); s2=np.linalg.norm(SHAPES[:,8],axis=1)
    for s,x in (('l',1),('r',-1)):
        c=ids[(P[ids,0]*x>.12)&(P[ids,0]*x<.45)&(np.abs(P[ids,1]-m[1])<.10)&(P[ids,2]>J['eye_l'][2]-.35)]; w=sm[c]**4; L['corner_'+s]=(P[c]*w[:,None]).sum(0)/w.sum()
    L['mouth']=np.array([0,(L['corner_l'][1]+L['corner_r'][1])/2,ray_z(P,BT,0.001,(L['corner_l'][1]+L['corner_r'][1])/2)]); low=mid[(P[mid,1]<L['mouth'][1]-.15)]; 
    ys=np.linspace(L['mouth'][1]-.2,ez-1.35,60); zs=np.array([ray_z(P,BT,.001,y) for y in ys]); k=np.where(zs<J['eye_l'][2]-.42)[0]; L['chin']=np.array([0,ys[k[0]] if len(k) else ys[-1],J['eye_l'][2]-.42])
    for s,x in (('l',1),('r',-1)):
        e=ids[(np.abs(P[ids,1]-ez+.05)<.5)&(P[ids,2]<J['eye_l'][2]-.5)&(P[ids,2]>J['eye_l'][2]-1.6)]; a=e[np.argmax(P[e,0]*x)]; L['ear_'+s]=P[a]; c=J['eye_'+s]; L['eye_'+s]=np.array([c[0],c[1],ray_z(P,np.array(BT),c[0]+.001,c[1])])
    b=np.linalg.norm(SHAPES[:,5],axis=1)
    return L
def similarity(A,B,w):
    w=w/w.sum(); a=(A*w[:,None]).sum(0); b=(B*w[:,None]).sum(0); X=A-a; Y=B-b; U,S,Vt=np.linalg.svd((Y*w[:,None]).T@X); D=np.diag([1,1,np.sign(np.linalg.det(U@Vt))]); R=U@D@Vt; k=(S*np.diag(D)).sum()/((X**2).sum(1)*w).sum(); return k,R,b-k*R@a
