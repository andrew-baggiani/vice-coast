"""rigit.py cal wren: finished figure -> the game's character format"""
import sys; from paths import *
from fit import *; from who import WHO; from face import ray_z,similarity; from marks import marks,bmarks,WT; import cv2
from PIL import Image; from scipy.interpolate import RBFInterpolator; from scipy.spatial import cKDTree; import scipy.sparse as sp
BT=body_faces(); PARTS=['skin','eye','mouth','brow','hair','top','bottom','accent','shoes','metal','hat','glass','extra','under','sole']; PI={p:i for i,p in enumerate(PARTS)}; sst=mh.sst
class Rig(Fit):
    def head(s):
        """the base head laid over the figure's face: eyes on eyes, lips on lips"""
        s.hs0=np.linalg.norm(s.tg['eye_l']-s.tg['eye_r'])/np.linalg.norm(s.J['eye_l']-s.J['eye_r']); A,B=bmarks(s),marks(s); K=list(A); a=np.array([A[q] for q in K]); b=np.array([B[q] for q in K]); w=np.array([WT[q] for q in K],float); k,R,t=similarity(a,b,w); s.hk,s.hR,s.ht=k,R,t; r=b-(k*a@R.T+t); s.rbf=RBFInterpolator(k*a@R.T+t,r,kernel='thin_plate_spline',smoothing=1e-3); s.LB=B
        for b in ('head','eye_l','eye_r'): s.tg[b]=k*R@s.J[b]+t
    def fitall(s):
        s.head(); s.targets(); s.rotations(); s.R['head']=s.R['eye_l']=s.R['eye_r']=s.hR; s.rest(); B=s.warp()
        # the head of the warped body is the laid over one, blended in down the neck
        Q=s.hk*s.P@s.hR.T+s.ht; far=np.linalg.norm(s.P-s.J['head'],axis=1)<4; Q[far]+=s.rbf(Q[far]); w=SWB[:,BI['head']]+SWB[:,BI['eye_l']]+SWB[:,BI['eye_r']]; w=np.clip(w,0,1)[:,None]; s.B=B*(1-w)+Q*w; return s.B
    # ---- what each triangle is made of
    def parts(s):
        T=s.T; D=s.D=np.asarray(Image.open(WK+f'{s.n}_d.png')).astype(np.float32)/255; H,W=D.shape[:2]; d=cv2.GaussianBlur(D,(0,0),2.5); uv=s.UV[T].mean(1); inner=(s.UV[T]*.7+uv[:,None]*.3).reshape(-1,2); q=np.concatenate([uv,inner]); c=d[np.clip((q[:,1]*H).astype(int),0,H-1),np.clip((q[:,0]*W).astype(int),0,W-1)]; n=len(T); c=np.stack([c[:n],c[n::3][:n],c[n+1::3][:n],c[n+2::3][:n]],1).mean(1); p=s.V[T].mean(1)/s.k; x,y,z=np.abs(p[:,0]),p[:,1],p[:,2]; r,g,b=c.T; l=c@[.3,.59,.11]; P=np.full(n,PI['skin']); arm=x>np.where(y<.95,.262,.255)
        if s.n=='cal':
            blue=b>r+.035; P[(y<1.0)&~arm]=PI['bottom']; P[(y<.16)&(l>.40)]=PI['shoes']; P[y<.098]=PI['shoes']; top=(y>.90)&(y<1.70)&(blue|(x<.21)&(y<1.45)&(y>.975)&~(r>b+.10))&~((x>.385)&(y<1.25)); P[top]=PI['top']; P[(y>1.40)&(y<1.53)&(x<.075)&(z>.05)&(l>.62)&(r-b<.12)]=PI['under']
            hair=(y>1.665)&(l<.40)&~((z>.055)&(y<1.835)&(x<.075)); hair|=(y>1.868); hair|=(z<-.02)&(y>1.68)&(l<.42); P[hair]=PI['hair']
        else:
            P[(y<1.13)&~arm]=PI['bottom']; P[(y<1.143)&(y>1.075)&(x<.2)&(l<.22)]=PI['accent']; P[(y>1.075)&(y<1.142)&(np.abs(p[:,0])<.045)&(z>.1)&(l>.35)]=PI['metal']; P[(y<.127)&(y>.03)]=PI['shoes']; P[(y<.155)&(y>.03)&(l>.55)&(r-b<.2)]=PI['shoes']; P[(y<.15)&(y>.085)&(r>b+.17)&(r>g+.09)&(l<.62)]=PI['skin']; P[y<.03]=PI['sole']; red=(r>g+.14)&(r-g>1.05*(g-b)+.04)&(l<.52); P[(y>1.08)&(y<1.57)&red&(x<.225)&(P!=PI['accent'])&(P!=PI['metal'])]=PI['top']
            hair=(y>1.60)&(l<.30)&~((z>.045)&(y<1.79)&(np.abs(p[:,0]-.0265)<.075))&~((y<1.668)&(z>-.035)); hair|=(y>1.84); hair|=(z<-.03)&(y>1.63)&(l<.33); P[hair]=PI['hair']
        # majority of the neighbours, so no lone triangles
        key=np.round(s.V*2000).astype(np.int64); _,w=np.unique(key,axis=0,return_inverse=True); w=w.reshape(-1); s.weld=w; m=len(np.unique(w)); inc=sp.csr_matrix((np.ones(n*3),(np.repeat(np.arange(n),3),w[T].reshape(-1))),(n,m)); A=(inc@inc.T); A=(A>1).astype(np.float32)
        for _ in range(3): V=np.stack([A@(P==k).astype(np.float32) for k in range(len(PARTS))],1); V[np.arange(n),P]+=1.2; P=V.argmax(1)
        s.part=P; s.col=c; return P
    # ---- how strongly each bone pulls each corner
    def weights(s):
        B=s.B; key,first,w=np.unique(np.round(s.V*200).astype(np.int64),axis=0,return_index=True,return_inverse=True); w=w.reshape(-1); s.weld=w; m=len(first); V=s.V[first]; N=np.zeros((m,3)); np.add.at(N,w,s.N); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; k=s.k
        r=np.random.default_rng(5); ar=np.linalg.norm(np.cross(B[BT[:,1]]-B[BT[:,0]],B[BT[:,2]]-B[BT[:,0]]),axis=1); n=260000; t=r.choice(len(BT),n,p=ar/ar.sum()); u=r.random((n,2)); fl=u.sum(1)>1; u[fl]=1-u[fl]; b=np.stack([1-u.sum(1),u[:,0],u[:,1]],1); S=(B[BT[t]]*b[...,None]).sum(1); fn=np.cross(B[BT[t,1]]-B[BT[t,0]],B[BT[t,2]]-B[BT[t,0]]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9; Ws=(SWB[BT[t]]*b[...,None]).sum(1); Ms=(SHAPES[BT[t]]*b[...,None,None]).sum(1)
        s.smp=(S,fn,Ms); tr=cKDTree(S); d,i=tr.query(V,k=48); fac=(fn[i]*N[:,None]).sum(-1); cost=d+np.where(fac<.1,.9,0)*(1-np.clip(fac,-1,.1)); o=np.argsort(cost,1)[:,:10]; j=np.take_along_axis(i,o,1); c=np.take_along_axis(cost,o,1); q=np.exp(-(c-c[:,:1])/ .12); q/=q.sum(1,keepdims=True); W=(Ws[j]*q[...,None]).sum(1); s.MDw=(Ms[j]*q[...,None,None]).sum(1); s.dist=d[:,0]
        s.first=first; s.mV=V; s.mN=N; m2=sp.csr_matrix; T=w[s.T]; e=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); G=m2((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(m,m)); G=(G>0).astype(float); s.G=G; s.mT=T
        Pm=np.zeros((m,len(PARTS)))
        for k_ in range(3): np.add.at(Pm,(T[:,k_],s.part),1)
        pm=Pm.argmax(1); s.pm=pm; arm=[i for i,b in enumerate(BONES) if '_0' in b and b[:5]!='spine' and b[:4]!='neck' or b[:-2] in ('hand','lowerarm','upperarm','clavicle')]; low=np.isin(pm,[PI[a] for a in ('bottom','shoes','sole','accent','metal')]); W[np.ix_(np.where(low)[0],arm)]=0; bad=low&(W.sum(1)<.05); W[bad]=0; W[bad,BI['pelvis']]=1; W/=W.sum(1,keepdims=True)
        # fingers: by the nearest finger, bending at its joints
        for q_ in 'lr':
            h=s.Jt[f'hand_{q_}']; mid=s.Jt[f'middle_01_{q_}']; near=np.where(np.linalg.norm(V-(h+mid)/2,axis=1)<2.4)[0]; ax=un(mid-h); near=near[((V[near]-h)@ax>-.15)&(pm[near]==PI['skin'])]; best=np.full(len(near),9.); who=np.zeros(len(near),int); tt=np.zeros(len(near))
            for f,F_ in enumerate(FING):
                J=[s.Jt[f'{F_}_0{i}_{q_}'] for i in (1,2,3,4)]; J[3]=J[3]+un(J[3]-J[2])*.06
                for a in range(3):
                    A,E=J[a],J[a+1]; u_=np.clip(((V[near]-A)@(E-A))/((E-A)@(E-A)),0,1); dd=np.linalg.norm(V[near]-(A+u_[:,None]*(E-A)),axis=1); c_=dd<best; best[c_]=dd[c_]; who[c_]=f; tt[c_]=a+u_[c_]
            Wf=np.zeros((len(near),len(BONES))); hb=BI[f'hand_{q_}']
            for a in range(len(near)):
                F_=FING[who[a]]; x=tt[a]; J1=s.Jt[f'{F_}_01_{q_}']; dr=un(s.Jt[f'{F_}_02_{q_}']-J1); al=(V[near[a]]-J1)@dr # along the first bone, negative in the palm
                w1=sst(-.10,.16,al) if F_!='thumb' else sst(-.05,.30,al); b1=sst(.80,1.20,x); b2=sst(1.80,2.20,x); v=np.array([1-b1,b1*(1-b2),b1*b2])*w1; Wf[a,hb]=1-w1
                for i in range(3): Wf[a,BI[f'{F_}_0{i+1}_{q_}']]=v[i]
            fw=sst(-.10,.35,(V[near]-h)@ax)[:,None]; keep=W[near].copy(); fi=[BI[f'{F_}_0{i}_{q_}'] for F_ in FING for i in (1,2,3)]; keep[:,hb]+=keep[:,fi].sum(1); keep[:,fi]=0; W[near]=keep*(1-fw)+Wf*fw
        # part of each welded corner: what most of its triangles are
        anyc=lambda *p:Pm[:,[PI[a] for a in p]].sum(1)>0; cloth=anyc('top','under'); hair=anyc('hair'); y=V[:,1]/k
        def move(sel,frm,to,f): a=W[sel][:,[BI[b] for b in frm]].sum(1)*f; W[np.ix_(np.where(sel)[0],[BI[b] for b in frm])]*=(1-f); 
        def shift(sel,frm,to,f):
            ii=np.where(sel)[0]
            for b in frm: a=W[ii,BI[b]]*f; W[ii,BI[b]]-=a; W[ii,BI[to]]+=a
        only=pm==PI['top']; shift(only,['neck_01'],'spine_03',.72); shift(only,['head'],'spine_03',1.); shift(only&(y<1.2),['thigh_l','thigh_r'],'pelvis',.62)
        W[hair&(y>s.LB['mouth'][1]/k-.012)]=0; W[hair&(y>s.LB['mouth'][1]/k-.012),BI['head']]=1
        fingers=[i for i,b in enumerate(BONES) if '_0' in b and b[:5]!='spine' and b[:4]!='neck']; hand=W[:,fingers].sum(1)>.02; D=sp.diags(1/np.maximum(np.asarray(G.sum(1)).ravel(),1))
        for _ in range(4): W2=.5*W+.5*(D@G@W); W=np.where(hand[:,None],W,W2)
        W[hair&(y>s.LB['mouth'][1]/k+.02)]=0; W[hair&(y>s.LB['mouth'][1]/k+.02),BI['head']]=1
        for b in ('eye_l','eye_r'): W[:,BI['head']]+=W[:,BI[b]]; W[:,BI[b]]=0
        W[W<.012]=0; W/=W.sum(1,keepdims=True); s.W=W
        # face shapes, turned and scaled with the head, only on skin
        MD=np.einsum('ij,vmj->vmi',s.hR,s.MDw)*s.hk; hs=(W[:,BI['head']]+W[:,BI['neck_01']]); MD*=(np.where(pm==PI['skin'],1,0)*np.clip(hs*1.2,0,1)*np.exp(-np.maximum(s.dist-.12,0)*6))[:,None,None]
        for _ in range(2): MD=.6*MD+.4*(D@G@MD.reshape(m,-1)).reshape(MD.shape)
        s.MD=MD; return W
    # ---- out of the picture's pose into the rest pose
    def unpose(s,V,W,vec=None):
        V=V.copy(); vec=None if vec is None else vec.copy()
        Jt={b:v.copy() for b,v in s.Jt.items()}; R=dict(s.R)
        for q in 'lr': # the forearm takes the turn of the hand bit by bit
            l,h=Jt[f'lowerarm_{q}'],Jt[f'hand_{q}']; ax=un(h-l); L=np.linalg.norm(h-l); a=-s.twist[q]; ids=[BI[b] for b in BONES if b[-1]==q and ('_0' in b or b[:-2] in ('hand','lowerarm'))]; wa=np.clip(W[:,ids].sum(1)*1.6,0,1); t=(V-l)@ax/L; ang=a*np.clip((t-.06)/.92,0,1)*np.where(t>.05,1,0)*np.where(wa>.02,1,0); c,sn=np.cos(ang)[:,None],np.sin(ang)[:,None]; X=V-l; V=l+X*c+np.cross(np.tile(ax,(len(V),1)),X)*sn+ax*(X@ax)[:,None]*(1-c)
            if vec is not None: vec=vec*c[:,None]+np.cross(ax,vec)*sn[:,None]+ax*(vec@ax)[...,None]*(1-c[:,None]) if vec.ndim==3 else vec*c+np.cross(ax,vec)*sn+ax*(vec@ax)[:,None]*(1-c)
            Q=rot(ax,a)
            for b in BONES:
                if b[-1]==q and ('_0' in b or b[:-2]=='hand'): Jt[b]=l+Q@(Jt[b]-l); R[b]=Q@R[b]
        A=np.zeros((len(V),3,3)); b=np.zeros((len(V),3))
        for i,n in enumerate(BONES): A+=W[:,i,None,None]*R[n]; b+=W[:,i:i+1]*(Jt[n]-R[n]@s.Jr[n])
        I=np.linalg.inv(A); X=np.einsum('vij,vj->vi',I,V-b)
        if vec is None: return X
        return X,(np.einsum('vij,vmj->vmi',I,vec) if vec.ndim==3 else np.einsum('vij,vj->vi',np.transpose(A,(0,2,1)),vec))
if __name__=='__main__':
    from view import *
    for n in sys.argv[1:] or WHO:
        H,M,f=WHO[n]; R=Rig(n,H,M,f()); R.fitall(); P=R.parts(); print(n,{p:int((P==i).sum()) for i,p in enumerate(PARTS) if (P==i).any()}); pal=np.array([[.95,.70,.55],[1,1,1],[1,0,0],[0,0,0],[.45,.25,.1],[.2,.45,.95],[.35,.7,.35],[.9,.8,.1],[1,.4,.8],[1,1,0],[0,1,1],[1,1,1],[0,0,0],[1,1,1],[.4,.1,.6]]); g=lambda t,b,fn,d: pal[P[t]]*(.45+.55*np.abs(fn@-d))[:,None]; a=[view(R.V,R.T,g,box=(-6,6,-.3,19),yaw=y,W=430) for y in (0,np.pi/2,np.pi)]+[view(R.V,R.T,g,box=(-2.4+R.LB['mouth'][0],2.4+R.LB['mouth'][0],14,19),yaw=y,W=600) for y in (0,.9)]
        h=a[0].shape[0]; Image.fromarray(np.concatenate([x[:h] if x.shape[0]>=h else np.pad(x,((0,h-x.shape[0]),(0,0),(0,0))) for x in a],1)).save(WK+n+'_parts.png'); import pickle; pickle.dump(dict(V=R.V,T=R.T,UV=R.UV,k=R.k,part=R.part,LB=R.LB,Jt=R.Jt),open(WK+f'{n}.pkl','wb'))
