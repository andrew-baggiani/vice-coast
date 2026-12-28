"""finish: rounder close-up mesh, face shapes, detail levels, textures, packing"""
import sys; from paths import *
from rig import *; import bake, eyes, mouth
def halves(T,V,N,al,flatE=None): # one round of Phong tessellation: corners stay, edges bow out along the normals
    e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); u,i=np.unique(e,axis=0,return_inverse=True); i=i.reshape(3,-1); a,b=u[:,0],u[:,1]; m=(V[a]+V[b])/2; pa=m-((m-V[a])*N[a]).sum(1,keepdims=True)*N[a]; pb=m-((m-V[b])*N[b]).sum(1,keepdims=True)*N[b]; k=np.full(len(u),al)
    if flatE is not None: k[flatE(u)]=0
    return u,m+(((pa+pb)/2)-m)*k[:,None],i
def build(n):
    H,M,f=WHO[n]; R=Rig(n,H,M,f()); R.fitall(); R.parts(); R.weights(); V,N,UV,T,w=R.V,R.N/np.linalg.norm(R.N,axis=1,keepdims=True),R.UV,R.T,R.weld; W=R.W[w]; MD=R.MD[w]; Pt=R.part
    # all corners of one place share one normal
    Nw=np.zeros((w.max()+1,3)); np.add.at(Nw,w,N); Nw/=np.linalg.norm(Nw,axis=1,keepdims=True)+1e-9; N=Nw[w]
    def grow(V,N,UV,W,MD,T,sel,al,edge=False):
        """split the chosen triangles in four"""
        sub=T[sel]; rest=T[~sel]; fl=None
        if edge: # edges shared with triangles that stay whole keep their straight line
            k=lambda a:np.sort(wd[a],1)[:,0].astype(np.int64)*(10**7)+np.sort(wd[a],1)[:,1]; er=np.concatenate([rest[:,[0,1]],rest[:,[1,2]],rest[:,[2,0]]]); keep=set(k(er).tolist()); fl=lambda u:np.array([q in keep for q in k(u).tolist()])
        u,m,i=halves(sub,V,N,al,fl); b=len(V); a,c=u[:,0],u[:,1]; nn=N[a]+N[c]; nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; V=np.vstack([V,m]); N=np.vstack([N,nn]); UV=np.vstack([UV,(UV[a]+UV[c])/2]); W=np.vstack([W,(W[a]+W[c])/2]); MD=np.concatenate([MD,(MD[a]+MD[c])/2]); e01,e12,e20=(b+i[q] for q in range(3)); t0,t1,t2=sub.T; new=np.concatenate([np.stack([t0,e01,e20],1),np.stack([e01,t1,e12],1),np.stack([e20,e12,t2],1),np.stack([e01,e12,e20],1)]); return V,N,UV,W,MD,new,rest
    V1,N1,UV1,W1,MD1,T1,_=grow(V,N,UV,W,MD,T,np.ones(len(T),bool),.70); P1=np.tile(Pt,4)
    key=np.round(V1*400).astype(np.int64); _,wd=np.unique(key,axis=0,return_inverse=True); wd=wd.reshape(-1)
    c=V1[T1].mean(1); L=R.LB; face=(P1==PI['skin'])&(np.abs(c[:,0]-L['nose'][0])<.80)&(c[:,1]>L['chin'][1]-.30)&(c[:,1]<L['brow_l'][1]+.30)&(c[:,2]>L['ear_l'][2]+.35)
    V2,N2,UV2,W2,MD2,T2,rest=grow(V1,N1,UV1,W1,MD1,T1,face,.70,True); T0=np.concatenate([T2,rest]); P0=np.concatenate([np.tile(P1[face],4),P1[~face]]); print(n,'close-up',len(T0),'face',int(face.sum())*4,'corners',len(V2))
    D=np.asarray(Image.open(WK+f'{n}_d1.png').convert('RGB')).astype(np.float32).copy(); Nm=np.asarray(Image.open(WK+f'{n}_n.png').convert('RGB')).copy(); Nm[...,1]=255-Nm[...,1]; Nm[...,2]=255; z=np.load(WK+f'{n}_pos.npz'); R.pos,R.K=z['P'],z['K']; on=R.K>=0; pt=np.where(on,R.part[np.maximum(R.K,0)],-1); sk=pt==PI['skin']; hc=R.V[R.T[R.part==PI['hair']]].mean(1); hc=hc[hc[:,1]>R.LB['mouth'][1]-.3]; hp=np.concatenate([R.V[R.T[R.part==PI['hair']]].reshape(-1,3),hc]); dh=np.full(on.sum(),9.); ps=R.pos[on]; hi=ps[:,1]>R.LB['chin'][1]-.6; dh[hi]=cKDTree(hp).query(ps[hi])[0]; kn=np.ones(on.sum(),np.float32); so=sk[on]; kn[so]=.62*np.clip((dh[so]-.05)/.16,.12,1); E=eyes.EYE[n]; up,lo=eyes.lids(n); ex=(up[0,0]+up[-1,0])/2; ey=(eyes.curve(up,ex)+eyes.curve(lo,ex))/2; xx=np.where(ps[:,0]>E['mid'],2*E['mid']-ps[:,0],ps[:,0]); el=np.hypot((xx-ex)/.27,(ps[:,1]-ey)/.172)+9*(ps[:,2]<R.LB['ear_l'][2]+.25); kn*=eyes.sst(1.25,1.7,el); q=Nm[on].astype(np.float32); q[:,:2]=128+(q[:,:2]-128)*kn[:,None]; Nm[on]=q.round().astype(np.uint8); V2,N2,UV2,W2,MD2,T0,P0=eyes.insert(n,R,V2,N2,UV2,W2,MD2,T0,P0,D,Nm); V2,N2,UV2,W2,MD2,T0,P0=mouth.insert(n,R,V2,N2,UV2,W2,MD2,T0,P0,D,Nm); R.D,R.N_=D,Nm; print('  with eyes and mouth',len(T0))
    # into the rest pose
    X,MDx=R.unpose(V2,W2,MD2); fn=lambda T,X:np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]])
    # normals of the rest pose: turned with the bones, then lengths fixed
    _,Nx=R.unpose(V2,W2,N2); Nx/=np.linalg.norm(Nx,axis=1,keepdims=True)+1e-9
    # a corner belongs to one material: split along the borders
    al=np.concatenate([T0,T]); pl=np.concatenate([P0,Pt]); k=al*16+pl[:,None]; uq,inv=np.unique(k.reshape(-1),return_inverse=True); src=uq//16; part=uq%16; inv=inv.reshape(-1,3); L0,L1=inv[:len(T0)],inv[len(T0):]; V,N,UV,W,MD=X[src],Nx[src],UV2[src],W2[src],MDx[src]
    gy=V[:,1].min(); O=bake.ao(V,N,L0,L0,rays=64); O=np.clip(O,.05,1); O=np.where(part==PI['eye'],O*R.lidshade(V2[src]),O); O=np.where(part==PI['mouth'],np.maximum(O,.80),O); dk=mouth.MOUTH[n]['dark']; O=np.where((part==PI['mouth'])&(np.abs(UV2[src][:,0]*2048-dk[0]-dk[2]/2)<dk[2]/2+1)&(np.abs(UV2[src][:,1]*2048-dk[1]-dk[3]/2)<dk[3]/2+1),.16,O); hd=W[:,BI['head']]>.6; O=np.where(hd&(part==PI['skin']),np.maximum(O,.35+.65*O),O)
    att=np.hstack([N*.6,UV*1.0]).astype(np.float32); wt=np.array([1,1,1,.8,.8],np.float32); pos=V.astype(np.float32); f1=L1.reshape(-1).astype(np.uint32)
    def simp(tn,err):
        ix=bake.simp(f1,pos,att,wt,tn*3,err)
        return ix if len(ix)<tn*3*1.35 else bake.sloppy(f1,pos,tn*3)
    L2=simp(2600,2.); L3=simp(560,9.); Ls=[bake.vcache(L0.reshape(-1).astype(np.uint32),len(V)),bake.vcache(f1,len(V)),bake.vcache(L2,len(V)),bake.vcache(L3,len(V))]
    u=np.unique(np.concatenate(Ls)); rm=np.full(len(V),-1); cat=np.concatenate(Ls); _,fi=np.unique(cat,return_index=True); used=cat[np.sort(fi)]; rm[used]=np.arange(len(used)); Ls=[rm[l].reshape(-1,3) for l in Ls]; V,N,UV,W,MD,part,O=(x[used] for x in (V,N,UV,W,MD,part,O)); top=np.argsort(-W,1)[:,:4]; q=np.take_along_axis(W,top,1); q/=q.sum(1,keepdims=True); w8=np.round(q*255).astype(int); w8[:,0]+=255-w8.sum(1); J=np.array([R.Jr[b] for b in BONES]); off=np.array([0,gy,0]); print('  levels',[len(l) for l in Ls],'corners',len(V),'height',round((V[:,1].max()-gy)*.1,3))
    part=np.where(part==PI['hair'],PI['accent'],part) # lit like cloth: the strands are painted, their direction is not known
    c=dict(name=n,V=(V-off)*.1,N=N,UV=UV,si=top,sw=w8,part=part,ao=O,L=Ls,J=(J-off)*.1,MD=MD*.1,tint=[]); return R,c
if __name__=='__main__':
    for n in [a for a in sys.argv[1:] if a[0]!='-'] or WHO:
        R,c=build(n); z=bake.pack(c,f'{REPO}/site/js/folk/{n}.js'); print('  packed',z//1024,'KB')
        D=Image.fromarray(R.D.clip(0,255).astype(np.uint8)); Nm=Image.fromarray(R.N_); D.save(WK+f'{n}_d2.png')
        for s in (1024,2048):
            for k,im,q in (('a',D,88),('n',Nm,88)): (im if im.size[0]==s else im.resize((s,s),Image.LANCZOS)).save(f'{REPO}/site/tex/p/{n}_{k}_{s}.webp',quality=q,method=6)
