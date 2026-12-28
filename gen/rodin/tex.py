"""texture clean-up in 3D: every texel knows where on the body it sits"""
import sys; from paths import *
import numpy as np, cv2, pickle
from PIL import Image
from scipy.spatial import cKDTree
def posmap(d,S=2048):
    V,T,UV=d['V'],d['T'],d['UV']; P=np.zeros((S,S,3),np.float32); K=np.full((S,S),-1,np.int32); u=UV[T]*S-.5
    for t in range(len(T)):
        a,b,c=u[t]; x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int); x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,S-1),min(y1,S-1); den=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(den)<1e-9 or x1<x0 or y1<y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); w1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/den; w2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/den; w0=1-w1-w2; m=(w0>-.02)&(w1>-.02)&(w2>-.02)
        if m.any(): q=V[T[t]]; P[Y[m],X[m]]=w0[m][:,None]*q[0]+w1[m][:,None]*q[1]+w2[m][:,None]*q[2]; K[Y[m],X[m]]=t
    return P,K
if __name__=='__main__':
    for n in ('cal','wren'):
        d=pickle.load(open(WK+f'{n}.pkl','rb')); P,K=posmap(d); np.savez_compressed(WK+f'{n}_pos.npz',P=P,K=K); D=np.asarray(Image.open(WK+f'{n}_d.png').convert('RGB')); L=d['LB']; k=d['k']; print(n,'k',k,{a:np.round(np.array(b),2).tolist() for a,b in L.items()}, 'filled',(K>=0).mean())
        # the head unrolled: angle across, height up
        hd=(K>=0)&(P[...,1]>L['chin'][1]-1.4); p=P[hd]; c=D[hd]; ax=np.array([L['nose'][0],0,(L['ear_l'][2]+L['ear_r'][2])/2 if 'ear_r' in L else L['ear_l'][2]]); an=np.arctan2(p[:,0]-ax[0],p[:,2]-ax[2]); W,H=1500,640; y1=p[:,1].max(); y0=p[:,1].min(); im=np.zeros((H,W,3),np.uint8); r=np.hypot(p[:,0]-ax[0],p[:,2]-ax[2]); o=np.argsort(r); X=((an+np.pi)/(2*np.pi)*(W-1)).astype(int)[o]; Y=((y1-p[:,1])/(y1-y0)*(H-1)).astype(int)[o]; im[Y,X]=c[o]; m=(im.sum(2)==0).astype(np.uint8); im=cv2.inpaint(im,m,3,cv2.INPAINT_TELEA) if m.mean()<.5 else im
        for q in range(0,12): cv2.putText(im,f'{-180+q*30}',(int(q/12*W)+2,H-4),0,.4,(255,255,0),1); cv2.line(im,(int(q/12*W),H-16),(int(q/12*W),H),(255,255,0),1)
        for q in range(0,8): yy=y1-(y1-y0)*q/8; cv2.putText(im,f'{yy:.2f}',(2,int(q/8*H)+12),0,.4,(255,255,0),1)
        Image.fromarray(im).save(f'{WK}{n}_unroll.png')
