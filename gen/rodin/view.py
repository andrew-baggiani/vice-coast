import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
def view(V,T,shade,box=(-.65,.65,-.05,1.95),yaw=0.,W=500,pitch=0.,bg=.35,back=False):
    """orthographic picture: shade(tri ids, barycentrics, normals) -> colours"""
    x0,x1,y0,y1=box; H=int(W*(y1-y0)/(x1-x0)); c,s=np.cos(yaw),np.sin(yaw); R=np.array([[c,0,s],[0,1,0],[-s,0,c]]); cp,sp=np.cos(pitch),np.sin(pitch); R=R@np.array([[1,0,0],[0,cp,-sp],[0,sp,cp]])
    S=rs.EmbreeScene(); TriangleMesh(S,V[T].astype(np.float32)); X,Y=np.meshgrid(x0+(np.arange(W)+.5)/W*(x1-x0),y1-(np.arange(H)+.5)/H*(y1-y0)); o=np.stack([X.ravel(),Y.ravel(),np.full(W*H,5.)],1)@R.T; d=np.tile(np.array([0,0,-1.])@R.T,(W*H,1)); r=S.run(o.astype(np.float32),d.astype(np.float32),output=1); im=np.full((W*H,3),bg); k=r['primID']>=0; t=r['primID'][k]; u,v=r['u'][k],r['v'][k]; b=np.stack([1-u-v,u,v],1); fn=np.cross(V[T[t,1]]-V[T[t,0]],V[T[t,2]]-V[T[t,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-12; im[k]=shade(t,b,fn,d[0]); return (np.clip(im,0,1).reshape(H,W,3)*255).astype(np.uint8)
def textured(T,UV,N,tex,amb=.55):
    H,W=tex.shape[:2]
    def f(t,b,fn,d):
        uv=(UV[T[t]]*b[...,None]).sum(1); c=tex[np.clip((uv[:,1]%1*H).astype(int),0,H-1),np.clip((uv[:,0]%1*W).astype(int),0,W-1)]/255.; n=(N[T[t]]*b[...,None]).sum(1); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; L=np.array([.35,.6,.72]); L=L/np.linalg.norm(L); return c*(amb+(1-amb)*1.5*np.clip(n@L,0,1))[:,None]
    return f
def flat(T,C,N=None):
    def f(t,b,fn,d):
        c=(C[T[t]]*b[...,None]).sum(1); L=np.abs(fn@-d)[:,None]; return c*(.45+.55*L)
    return f
