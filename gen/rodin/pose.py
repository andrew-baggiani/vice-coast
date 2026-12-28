import sys; from paths import *
from rig import *; from view import *
def fk(Jr,Q): # Q: local turns per bone -> matrices about the rest joints
    O={};P={}
    for b in BONES:
        p=PAR[b]; q=Q.get(b,np.eye(3)); O[b]=q if p is None else O[p]@q; P[b]=Jr[b].copy() if p is None else P[p]+O[p]@(Jr[b]-Jr[p])
    return O,P
def skin(X,W,Jr,Q):
    O,P=fk(Jr,Q); o=np.zeros_like(X)
    for i,b in enumerate(BONES): o+=W[:,i:i+1]*((X-Jr[b])@O[b].T+P[b])
    return o
X_,Y_,Z_=[np.eye(3)[i] for i in range(3)]
POSES={'rest':{},'arms down':dict(upperarm_l=rot(Z_,-.55),upperarm_r=rot(Z_,.55),lowerarm_l=rot(un(np.array([1,.8,0])),.55),lowerarm_r=rot(un(np.array([1,-.8,0])),.55)),
 'run':dict(upperarm_l=rot(X_,.9)@rot(Z_,-.6),lowerarm_l=rot(un(np.array([1,.6,0])),-.9),upperarm_r=rot(X_,-.7)@rot(Z_,.6),lowerarm_r=rot(un(np.array([1,-.6,0])),-.9),thigh_l=rot(X_,-1.0),calf_l=rot(X_,1.0),thigh_r=rot(X_,.45),calf_r=rot(X_,.9),spine_02=rot(Y_,.2)),
 'sit':dict(thigh_l=rot(X_,-1.45),thigh_r=rot(X_,-1.45),calf_l=rot(X_,1.4),calf_r=rot(X_,1.4),upperarm_l=rot(X_,-.6),upperarm_r=rot(X_,-.6)),
 'arms up':dict(upperarm_l=rot(Z_,1.9),upperarm_r=rot(Z_,-1.9),head=rot(Y_,.7))}
if __name__=='__main__':
    for n in sys.argv[1:] or WHO:
        H,M,f=WHO[n]; R=Rig(n,H,M,f()); R.fitall(); R.parts(); W=R.weights(); Wv=W[R.weld]; X=R.unpose(R.V,Wv); D=np.asarray(Image.open(WK+f'{n}_d.png')); a=[]
        for p,Q in POSES.items():
            Y=skin(X,Wv,R.Jr,Q); N=np.zeros_like(Y); fn=np.cross(Y[R.T[:,1]]-Y[R.T[:,0]],Y[R.T[:,2]]-Y[R.T[:,0]]); Nm=np.zeros((R.weld.max()+1,3)); [np.add.at(Nm,R.weld[R.T[:,k]],fn) for k in range(3)]; N=Nm[R.weld]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
            for yaw in (.35,2.6): a.append(view(Y,R.T,textured(R.T,R.UV,N,D),box=(-9,9,-1,21) if p!='arms up' else (-9,9,1,23),yaw=yaw,W=360))
        Image.fromarray(np.concatenate([np.concatenate(a[::2],1),np.concatenate(a[1::2],1)],0)).save(W+n+'_pose.png')
