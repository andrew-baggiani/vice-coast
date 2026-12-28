import sys; from paths import *
from fit import *; from who import WHO; from face import *; from view import *; from PIL import Image; import cv2
MARK=dict(cal=dict(mouth=(.0127,1.7075),corner_l=(.044,1.7075),corner_r=(-.0195,1.7065),chin=(.0127,1.674),eye_l=(.0424,1.781),eye_r=(-.0223,1.781),nose=(.0127,1.743),ear=(1.722,1.775,.015),brow_l=(.044,1.7945),brow_r=(-.026,1.7945)),
 wren=dict(mouth=(.0265,1.637),corner_l=(.0566,1.6385),corner_r=(-.003,1.6385),chin=(.0265,1.607),eye_l=(.070,1.7135),eye_r=(-.0141,1.7135),nose=(.0265,1.677),ear=(1.660,1.718,.0),brow_l=(.071,1.7345),brow_r=(-.0155,1.7345)))
BASE=dict(cal=dict(mouth=(0,7.505),corner_l=(.235,7.505),corner_r=(-.235,7.505),chin=(0,7.2),eye_l=(.30,8.20),eye_r=(-.30,8.20),nose=(0,7.80),ear_l=(.85,8.02,.52),ear_r=(-.85,8.02,.52),brow_l=(.31,8.335),brow_r=(-.31,8.335)),
 wren=dict(mouth=(0,6.24),corner_l=(.215,6.24),corner_r=(-.215,6.24),chin=(0,5.97),eye_l=(.30,6.85),eye_r=(-.30,6.85),nose=(0,6.56),ear_l=(.80,6.64,.42),ear_r=(-.80,6.64,.42),brow_l=(.31,6.985),brow_r=(-.31,6.985)))
def marks(F):
    k=F.k; L={}
    for a,q in MARK[F.n].items():
        if a!='ear': L[a]=np.array([q[0]*k,q[1]*k,ray_z(F.V,F.T,q[0]*k+1e-3,q[1]*k)])
    a,b,z=MARK[F.n]['ear']; cx=L['nose'][0]
    for s,x in (('l',1),('r',-1)): e=F.V[(F.V[:,1]>a*k)&(F.V[:,1]<b*k)&(np.abs(F.V[:,2]-z*k)<.35)]; L['ear_'+s]=np.array([e[:,0].max() if x>0 else e[:,0].min(),(a+b)/2*k,z*k])
    return L
def bmarks(F):
    BT=body_faces(); return {a:np.array(q) if len(q)>2 else np.array([q[0],q[1],ray_z(F.P,BT,q[0]+1e-3,q[1])]) for a,q in BASE[F.n].items()}
WT=dict(eye_l=3,eye_r=3,mouth=3,nose=2,chin=2,corner_l=2,corner_r=2,ear_l=1,ear_r=1,brow_l=1.5,brow_r=1.5)
if __name__=='__main__':
    for n in sys.argv[1:] or WHO:
        H,M,f=WHO[n]; F=Fit(n,H,M,f()); F.hs0=np.linalg.norm(F.tg['eye_l']-F.tg['eye_r'])/np.linalg.norm(F.J['eye_l']-F.J['eye_r']); A=bmarks(F); B=marks(F); K=list(A); w=np.array([WT[k_] for k_ in K],float); a=np.array([A[q] for q in K]); b=np.array([B[q] for q in K]); s,R,t=similarity(a,b,w); r=b-(s*a@R.T+t); print(n,'scale',round(s,3),'R',np.degrees(np.arctan2(R[2,1],R[2,2])).round(1)); print({q:(A[q].round(2).tolist(),B[q].round(2).tolist(),v.round(2).tolist()) for q,v in zip(K,r)})
        hb=mh.sst(F.J['neck_01'][1]+.2,F.J['head'][1],F.P[:,1])>0; P2=s*F.P@R.T+t; BT=body_faces(); BT=BT[(F.P[BT][:,:,1]>F.J['head'][1]-.9).all(1)]; rb=RBFInterpolator(s*a@R.T+t,r,kernel='thin_plate_spline',smoothing=1e-3); P3=P2+rb(P2)
        D=np.asarray(Image.open(WK+n+'_d.png')); bx=(B['mouth'][0]-1.6,B['mouth'][0]+1.6,B['eye_l'][1]-1.9,B['eye_l'][1]+1.6); im=view(F.V,F.T,textured(F.T,F.UV,F.N,D),box=bx,W=640); sc=640/3.2
        out=[]
        for Q in (P2,P3):
            j=im.copy(); vis=view(Q,BT,flat(BT,np.full((len(Q),3),.75)),box=bx,W=640); e=set()
            for tr in BT:
                if np.cross(Q[tr[1]]-Q[tr[0]],Q[tr[2]]-Q[tr[0]])[2]<=0 or Q[tr,2].mean()<B['eye_l'][2]-1.0: continue
                p=np.stack([(Q[tr,0]-bx[0])*sc,(bx[3]-Q[tr,1])*sc],1).round().astype(int); cv2.polylines(j,[p],True,(90,255,90),1,cv2.LINE_AA)
            out+=[j,vis]
        out=[im]+out[2:]
        s_=view(F.V,F.T,textured(F.T,F.UV,F.N,D),box=(-bx[3]*0-2.2,1.8,bx[2],bx[3]),yaw=np.pi/2,W=640); s2=view(P3,BT,flat(BT,np.tile([.95,.4,.3],(len(P3),1))),box=(-2.2,1.8,bx[2],bx[3]),yaw=np.pi/2,W=640); s3=cv2.resize(cv2.addWeighted(s_,.5,s2,.5,0),(640*im.shape[0]//s_.shape[0]*1,im.shape[0])) if s_.shape[0]!=im.shape[0] else cv2.addWeighted(s_,.5,s2,.5,0)
        Image.fromarray(np.concatenate(out+[s3],1)).save(WK+n+'_mark.png')
