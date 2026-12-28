import sys; from paths import *
from tex import *
def front(n,D,cx,cy,w,h,S=900,zmin=.3):
    z=np.load(WK+f'{n}_pos.npz'); P,K=z['P'],z['K']; hd=(K>=0)&(np.abs(P[...,0]-cx)<w/2+.05)&(np.abs(P[...,1]-cy)<h/2+.05)&(P[...,2]>zmin); p=P[hd]; c=D[hd]; t=cKDTree(p[:,:2]); H=int(S*h/w); X,Y=np.meshgrid(cx-w/2+(np.arange(S)+.5)/S*w,cy+h/2-(np.arange(H)+.5)/H*h); dd,i=t.query(np.stack([X.ravel(),Y.ravel()],1),k=4); wt=1/(dd**2+1e-6)*(p[i,2]>p[i,2].max(1,keepdims=True)-.12); wt/=wt.sum(1,keepdims=True); im=(c[i]*wt[...,None]).sum(1).reshape(H,S,3).clip(0,255).astype(np.uint8); print(n,'texels per dm about',round(np.sqrt(hd.sum()/(w*h)),1)); return im
if __name__=='__main__':
    n,f=sys.argv[1:3]; a=[float(v) for v in sys.argv[3:7]]; Image.fromarray(front(n,np.asarray(Image.open(f).convert('RGB')),*a)).save(f'{WK}{n}_front.png')
