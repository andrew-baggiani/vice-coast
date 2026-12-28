import sys; from paths import *
from tex import *
def unroll(n,D,y0,y1,a0=-180,a1=180,W=1500,H=640):
    d=pickle.load(open(WK+f'{n}.pkl','rb')); z=np.load(WK+f'{n}_pos.npz'); P,K=z['P'],z['K']; L=d['LB']; hd=(K>=0)&(P[...,1]>y0-.05)&(P[...,1]<y1+.05)&(np.abs(P[...,0]-L['nose'][0])<1.6); p=P[hd]; c=D[hd]; ax=np.array([L['nose'][0],0,L['ear_l'][2]]); an=np.arctan2(p[:,0]-ax[0],p[:,2]-ax[2]); r=np.hypot(p[:,0]-ax[0],p[:,2]-ax[2]); R0=1.
    G=np.stack([an*R0,p[:,1]],1); t=cKDTree(G); X,Y=np.meshgrid(np.radians(np.linspace(a0,a1,W))*R0,np.linspace(y1,y0,H)); dd,i=t.query(np.stack([X.ravel(),Y.ravel()],1),k=6); far=r[i]-np.where(dd<.012,0,9); j=np.where((dd<.012).any(1),i[np.arange(len(i)),far.argmax(1)],i[:,0]); im=c[j].reshape(H,W,3).copy()
    for q in range(0,12): v=a0+(a1-a0)*q/12; cv2.putText(im,f'{v:.0f}',(int(q/12*W)+2,H-4),0,.4,(255,255,0),1); cv2.line(im,(int(q/12*W),H-14),(int(q/12*W),H),(255,255,0),1)
    for q in range(0,8): yy=y1-(y1-y0)*q/8; cv2.putText(im,f'{yy:.2f}',(2,int(q/8*H)+12),0,.4,(255,255,0),1)
    return im
if __name__=='__main__':
    n=sys.argv[1]; f=sys.argv[2]; a=[float(v) for v in sys.argv[3:]]; Image.fromarray(unroll(n,np.asarray(Image.open(f).convert('RGB')),*a)).save(f'{WK}{n}_unroll.png')
