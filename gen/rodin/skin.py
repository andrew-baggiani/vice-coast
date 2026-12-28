"""clean the painted skin: smudges out, one skin tone, freckles; edits are made on the unrolled head and written back"""
import sys; from paths import *
from tex import *
from rig import PI
import scipy.sparse as sp, scipy.sparse.linalg as sl
from scipy.ndimage import map_coordinates, gaussian_filter
R0=420. # pixels per radian and per dm
class Tex:
    def __init__(s,n):
        s.n=n; s.d=pickle.load(open(WK+f'{n}.pkl','rb')); z=np.load(WK+f'{n}_pos.npz'); s.P,s.K=z['P'],z['K']; s.D=np.asarray(Image.open(WK+f'{n}_d.png').convert('RGB')).astype(np.float32); s.on=s.K>=0; s.part=np.where(s.on,s.d['part'][np.maximum(s.K,0)],-1); L=s.L=s.d['LB']; s.ax=np.array([(L['ear_l'][0]+L['ear_r'][0])/2,0,L['ear_l'][2]])
        s.an=np.arctan2(s.P[...,0]-s.ax[0],s.P[...,2]-s.ax[2]); s.r=np.hypot(s.P[...,0]-s.ax[0],s.P[...,2]-s.ax[2])
    def unroll(s,y0,y1,a=2.4):
        m=s.on&(s.P[...,1]>y0-.05)&(s.P[...,1]<y1+.05)&(np.abs(s.P[...,0]-s.ax[0])<1.6); G=np.stack([s.an[m],s.P[m][:,1]],1); r=s.r[m]; c=s.D[m]; W,H=int(2*a*R0),int((y1-y0)*R0); X,Y=np.meshgrid(np.linspace(-a,a,W),np.linspace(y1,y0,H)); dd,i=cKDTree(G).query(np.stack([X.ravel(),Y.ravel()],1),k=6); ok=dd<.014; ri=np.where(ok,r[i],-9); top=ri.max(1,keepdims=True); w=np.where(ok&(ri>top-.05),1/(dd**2+4e-6),0); z=w.sum(1)==0; w[z,0]=1; w/=w.sum(1,keepdims=True); s.y0,s.y1,s.a=y0,y1,a; s.Rf=(r[i]*w).sum(1).reshape(H,W); return (c[i]*w[...,None]).sum(1).reshape(H,W,3)
    def px(s,deg,y): return np.array([(np.radians(deg)+s.a)*R0,(s.y1-y)*R0])
    def poly(s,pts,shape,soft=6): m=np.zeros(shape[:2],np.uint8); cv2.fillPoly(m,[np.array([s.px(*p) for p in pts]).round().astype(np.int32)],255); return m
    def back(s,U0,U1): # write the difference back to the texels
        d=(U1-U0).astype(np.float32); mk=np.abs(d).sum(2)>.5; m=s.on&(s.P[...,1]>s.y0)&(s.P[...,1]<s.y1)&(np.abs(s.an)<s.a)&(np.abs(s.P[...,0]-s.ax[0])<1.6); X=(s.an[m]+s.a)*R0; Y=(s.y1-s.P[m][:,1])*R0; c=[Y,X]; rr=map_coordinates(s.Rf,c,order=1,mode='nearest'); k=np.clip(1-(np.abs(s.r[m]-rr)-.05)/.05,0,1); 
        for q in range(3): v=s.D[...,q]; v[m]+=map_coordinates(d[...,q],c,order=1,mode='nearest')*k
def member(dst,mask,src=None,soft=0): # gradient-domain fill: edges from dst, detail from src (or none)
    m=mask>127; m[[0,-1]]=0; m[:,[0,-1]]=0; ix=np.full(m.shape,-1); n=m.sum(); ix[m]=np.arange(n); y,x=np.where(m); rows,cols,vals=[np.arange(n)],[np.arange(n)],[np.full(n,4.)]; b=np.zeros((n,3)); 
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        q=ix[y+dy,x+dx]; inn=q>=0; rows.append(np.where(inn)[0]); cols.append(q[inn]); vals.append(np.full(inn.sum(),-1.)); b[~inn]+=dst[y+dy,x+dx][~inn]
        if src is not None: b+=src[y,x]-src[y+dy,x+dx]
    A=sp.csc_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),(n,n)); f=sl.factorized(A); o=dst.copy(); o[m]=np.stack([f(b[:,k]) for k in range(3)],1); return o
def grain(U,box,shape,seed=0): # fine skin detail from a clean spot, tiled at random
    x0,y0,x1,y1=box; p=U[y0:y1,x0:x1]; h=p-gaussian_filter(p,(9,9,0)); r=np.random.default_rng(seed); o=np.zeros(shape,np.float32); w=np.zeros(shape[:2]+(1,),np.float32); H,W=h.shape[:2]; wy=np.hanning(H+2)[1:-1]; wx=np.hanning(W+2)[1:-1]; win=(wy[:,None]*wx[None])[...,None]**.5
    for Y in range(-H//2,shape[0],H//2):
        for X in range(-W//2,shape[1],W//2):
            q=h[::r.choice([1,-1]),::r.choice([1,-1])]; a0,b0=max(Y,0),max(X,0); a1,b1=min(Y+H,shape[0]),min(X+W,shape[1])
            if a1<=a0 or b1<=b0: continue
            o[a0:a1,b0:b1]+=q[a0-Y:a1-Y,b0-X:b1-X]*win[a0-Y:a1-Y,b0-X:b1-X]; w[a0:a1,b0:b1]+=win[a0-Y:a1-Y,b0-X:b1-X]**2
    return o/np.sqrt(w+1e-6)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def tone(s,face,neck,arm,hand,amt=.8): # bring all skin to one tone, keep the local detail
    m=s.on&(s.part==PI['skin']); p=s.P[m]; c=lin(s.D[m]/255.); r=np.random.default_rng(2); j=r.choice(len(p),min(90000,len(p)),False); q,qc=p[j],c[j]; lum=qc@[.21,.72,.07]; V=s.d['V']; vs=np.unique(np.round(V*8)/8,axis=0); t=cKDTree(q); d,i=t.query(vs,k=260,distance_upper_bound=.75); i0=np.minimum(i,len(q)-1); ok=d<1; w=np.where(ok,np.exp(-(d/.38)**2),0); L_=np.where(ok,lum[i0],np.nan); has=ok.sum(1)>20; med=np.full(len(vs),.3); med[has]=np.nanpercentile(L_[has],62,axis=1); w*=(np.abs(np.nan_to_num(L_)/med[:,None]-1)<.28); has&=w.sum(1)>1e-3; w/=w.sum(1,keepdims=True)+1e-9; lf=(qc[i0]*w[...,None]).sum(1); vs,lf=vs[has],lf[has]
    L=s.L; J=s.d['Jt']; T=lambda a:lin(np.array(a)/255.); y=vs[:,1]; chin=L['chin'][1]; fz=np.clip((y-(chin-.15))/.5,0,1)[:,None]; tg=T(neck)*(1-fz)+T(face)*fz
    for k in 'lr':
        A,B=J[f'upperarm_{k}'],J[f'hand_{k}']; u=np.clip(((vs-A)@(B-A))/((B-A)@(B-A)),-.3,1.6); side=(np.sign(A[0]-s.ax[0])*(vs[:,0]-s.ax[0])>abs(A[0]-s.ax[0])*.75)&(y<A[1]+.8); a=np.clip((u+.05)/.25,0,1)*side; h=np.clip((u-.82)/.25,0,1); tg=tg*(1-a[:,None])+(T(arm)*(1-h[:,None])+T(hand)*h[:,None])*a[:,None]
    g=np.clip((tg/lf)**amt,.45,1.5); g=np.log(g); d,i=cKDTree(vs).query(p,k=6); w=1/(d**2+.01); w/=w.sum(1,keepdims=True); G=np.exp((g[i]*w[...,None]).sum(1)); s.D[m]=255*srgb(np.clip(c*G,0,1)); print(s.n,'skin gain',np.exp(g).mean(0).round(2),np.exp(g).min(0).round(2),np.exp(g).max(0).round(2))
def spots(s,c,rad,col,k): # small round marks on the skin
    m=s.on&(s.part==PI['skin'])&(np.abs(s.P-np.array(c)).max(-1)<rad*4); d=np.linalg.norm(s.P[m]-np.array(c),axis=1); a=(np.exp(-(d/rad)**3)*k)[:,None]; s.D[m]=s.D[m]*(1-a)+s.D[m]*np.array(col)*a
def surf(s,x,y): m=s.on&(np.abs(s.P[...,0]-x)<.03)&(np.abs(s.P[...,1]-y)<.03)&(s.P[...,2]>s.L['ear_l'][2]+.1); q=s.P[m]; return q[q[:,2].argmax()] if len(q) else None
if __name__=='__main__':
    for n in sys.argv[1:] or ('cal','wren'):
        s=Tex(n); L=s.L
        if n=='wren':
            U=s.unroll(14.3,16.9); V=U.copy(); g=grain(U,[*s.px(28,15.35).astype(int),*s.px(46,15.08).astype(int)],U.shape)
            for pts in ([(47,15.36),(60,15.47),(70,15.44),(76.5,15.22),(83,15.10),(88,15.0),(84,14.86),(62,14.76),(46,14.86),(41,14.98),(42,15.2)],[(-46,15.36),(-60,15.47),(-72,15.42),(-79.5,15.20),(-84,15.12),(-90,15.02),(-82,14.88),(-62,14.76),(-46,14.86),(-41,14.98),(-42,15.2)],[(20,16.40),(33,16.36),(33,16.22),(20,16.24)],[(-20,16.40),(-34,16.38),(-34,16.24),(-20,16.26)]): V=member(V,s.poly(pts,U.shape),g)
        else:
            U=s.unroll(15.7,18.3); V=U.copy(); g=grain(U,[*s.px(-40,17.15).astype(int),*s.px(-24,16.95).astype(int)],U.shape)
            V=member(V,s.poly([(-81.5,16.82),(-101,16.80),(-102,16.5),(-90,16.46),(-81.5,16.52)],U.shape),g); V=member(V,s.poly([(83,16.80),(104,16.82),(104,16.46),(83,16.46)],U.shape),g); F=V[:,::-1]
            V=member(V,s.poly([(36,16.72),(38,16.36),(50,16.27),(70,16.22),(92,16.36),(96,16.74),(80,16.80),(73,16.93),(70,17.10),(60,17.16),(46,17.0)],U.shape),F)
            Y,X=np.mgrid[:U.shape[0],:U.shape[1]]; dg=np.abs(np.degrees(X/R0-s.a)); q=np.clip((dg-70)/15,0,1); q=(q*q*(3-2*q))[...,None]; F=V
            for k in (1,-1): F=member(F,s.poly([(k*69,16.80),(k*98,16.76),(k*98,16.30),(k*69,16.24)],U.shape),g)
            V=V*(1-q)+F*q
            tp=[(34,17.98),(50,17.98),(56,17.62),(56,17.40),(44,17.36),(35,17.55)]; V=member(V,s.poly(tp,U.shape),V[:,::-1])
        s.back(U,V); Image.fromarray(np.vstack([U,V]).clip(0,255).astype(np.uint8)).resize((1500,int(1500*2*U.shape[0]/U.shape[1]))).save(f'{WK}{n}_fix.png'); 
        if n=='cal': tone(s,(194,143,120),(180,130,105),(187,136,110),(190,138,114))
        else: tone(s,(197,144,115),(179,127,97),(188,136,106),(190,138,110))
        if n=='wren':
            r=np.random.default_rng(7); nx=L['nose'][0]
            for k in range(620):
                x=nx+r.choice([-1,0,1],p=[.4,.2,.4])*.33+r.normal(0,.15); y=L['nose'][1]+.16+r.normal(0,.15)-.12*((x-nx)/.4)**2
                if abs(x-nx)>.78: continue
                q=surf(s,x,y)
                if q is not None: spots(s,q,r.uniform(.004,.0105),(.80,.67,.56),r.uniform(.12,.55))
            q=surf(s,.70,15.23); spots(s,q,.0165,(.36,.26,.23),.92)
        h=s.on&(s.part==PI['hair'])
        if n=='cal':
            k=np.clip((150-s.D[h].mean(1))/50,0,1)[:,None]; s.D[h]*=1-k*np.array([.0,.12,.14]) # the olive cast out of the hair
            b=s.on&(s.part==PI['skin'])&(s.P[...,1]>L['chin'][1]-.35)&(s.P[...,1]<L['nose'][1]); k=np.clip((150-s.D[b].mean(1))/50,0,1)[:,None]; s.D[b]*=1+k*np.array([.05,-.05,-.08])
        if n=='cal': # the pale tips of the front curls become hair
            q=s.on&(s.P[...,1]>17.72)&(((s.part==PI['hair'])&(s.P[...,0]<-.40))|((s.part==PI['skin'])&(s.P[...,0]<-.55)&(s.r>1.02))); l=s.D[q].mean(1); k=np.clip((l-92)/40,0,1)[:,None]; s.D[q]=s.D[q]*(1-k)+np.array([104,76,54])*(.75+.25*l[:,None]/130)*k
        from scipy.ndimage import distance_transform_edt
        d_,ix=distance_transform_edt(~s.on,return_indices=True); g=(d_>0)&(d_<14); s.D[g]=s.D[ix[0][g],ix[1][g]] # fresh padding round every island
        Image.fromarray(s.D.clip(0,255).astype(np.uint8)).save(WK+f'{n}_d1.png')
