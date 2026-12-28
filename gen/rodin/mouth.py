"""a mouth that opens for a model whose lips are one closed skin: cut along the lip line, rounded lip edges, the inside of the mouth, teeth and tongue"""
import sys; from paths import *
import numpy as np, cv2, mh, bake, paint, wardrobe as WR
from scipy.spatial import cKDTree
from rig import PI, BI, BONES
from eyes import Front, bil, sst, un, cut, fits, turn, delaunay_2d_cdt, Vector, S
from pieces import Body
# c = middle of the lip line, hw = half its width, hole = half axes of the piece of face that is remeshed (dm); sheets: x, y, width, height of free room in the 2048 picture
MOUTH={'cal':dict(c=(.098,16.612),hw=.318,hole=(.445,.200),patch=(796,430,248,130),teeth=(796,564,152,86),tongue=(952,564,78,86),dark=(1034,564,10,86),lips=(1.0,.93,.92)),
 'wren':dict(c=(.250,14.988),hw=.283,hole=(.420,.172),patch=(1556,2,236,116),teeth=(1796,2,152,114),tongue=(1952,2,72,114),dark=(2030,2,12,114),lips=(.90,.80,.80))}
def split(V,F,UV,MD): # one corner per place and texture spot
    q=np.round(UV.reshape(-1,2)*8192).astype(np.int64); key=F.reshape(-1).astype(np.int64)*(1<<30)+q[:,0]*16384+q[:,1]; _,fi,inv=np.unique(key,return_index=True,return_inverse=True); vi=F.reshape(-1)[fi]; return V[vi],UV.reshape(-1,2)[fi],MD[vi],inv.reshape(-1,3)
def normals(V,F): n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); N=np.zeros_like(V); [np.add.at(N,F[:,k],n) for k in range(3)]; return un(N)
def insert(n,R,V,N,UV,W,MD,T,P,D,Nm):
    E=MOUTH[n]; cx,cy=E['c']; hw=E['hw']; ax,ay=E['hole']; px,py,pw,ph=E['patch']; L=R.LB; dens=pw/((2*ax+.10)*E.get('wide',1)); F=Front(V,T,(cx-.75,cx+.75,cy-.55,cy+.5,L['ear_l'][2]+.3)); tex=lambda q:np.stack([(px+pw/2+(q[:,0]-cx)*dens)/S,(py+ph/2-(q[:,1]-cy)*dens)/S],1)
    # ---- the skin round the mouth, seen from the front, in a sharper picture of its own
    X,Y=np.meshgrid(np.arange(pw)+.5,np.arange(ph)+.5); q=np.stack([cx+(X.ravel()-pw/2)/dens,cy-(Y.ravel()-ph/2)/dens],1); t,w=F.at(q); uv=(UV[t]*w[...,None]).sum(1); C=bil(D,uv[:,0]*S-.5,uv[:,1]*S-.5).reshape(ph,pw,3); N0=turn(V,UV,t,bil(Nm,uv[:,0]*S-.5,uv[:,1]*S-.5)).reshape(ph,pw,3)
    # the lip line is the darkest row between the corners
    lum=cv2.GaussianBlur(C.mean(2),(0,0),1.6); xs=np.linspace(cx-hw,cx+hw,60); cols=np.clip(((xs-cx)*dens+pw/2).astype(int),0,pw-1); band=np.arange(int(ph/2-.052*dens),int(ph/2+.052*dens)); pen=((band-ph/2)/(.05*dens))**2*9; row=np.array([band[np.argmin(lum[band,c]+pen)] for c in cols]); ly=cy-(row+.5-ph/2)/dens; u=(xs-cx)/hw; k=np.polyfit(u,ly,4,w=np.where(np.abs(u)<.9,1.,.4)); line=lambda x:np.polyval(k,np.clip((np.asarray(x)-cx)/hw,-1,1)); print('  lips','line',line(np.array([cx-hw,cx-hw/2,cx,cx+hw/2,cx+hw])).round(3))
    lx=q[:,0]; yl=line(lx); d=q[:,1]-yl; inn=np.clip(1-np.abs((lx-cx)/hw)**3,0,1); red=(C.reshape(-1,3)[:,0]-C.reshape(-1,3)[:,1]); base=np.median(red); lip=np.clip((red-base-6)/22,0,1)*(1-sst(.095,.150,np.abs(d)))*inn**.5; c2=C.reshape(-1,3); c2*=1-lip[:,None]*(1-np.array(E['lips'])); 
    seam=np.exp(-(d/.010)**2)*np.where(np.abs(lx-cx)<hw,1,np.exp(-((np.abs(lx-cx)-hw)/.03)**2)); c2*=1-.45*seam[:,None]*np.array([.75,.95,1.]); C=c2.reshape(ph,pw,3); D[py:py+ph,px:px+pw]=C; Nm[py:py+ph,px:px+pw]=(128,128,255)
    if 'wide' in E: kn=np.maximum(sst(.05,.12,np.abs(d)),sst(0,.05,np.abs(lx-cx)-hw)).reshape(ph,pw,1); Nm[py:py+ph,px:px+pw,:2]=(np.array([128,128.])*(1-kn)+N0[...,:2]*kn).round().clip(0,255)
    # ---- cut the old piece out, keep its rim
    tc=V[T].mean(1); key=np.round(V*400).astype(np.int64); _,wd=np.unique(key,axis=0,return_inverse=True); wd=wd.reshape(-1); e=np.hypot((tc[:,0]-cx)/ax,(tc[:,1]-cy)/ay); sel,loop=cut(T,wd,V,e,tc[:,2]>L['ear_l'][2]+.3,np.stack([np.linspace(cx-hw,cx+hw,24),line(np.linspace(cx-hw,cx+hw,24))],1)); Tp=T[sel]; bd=V[loop]; nb=len(loop); B2=bd[:,:2]; fits(E,B2,cx,cy,dens,pw,ph); poly=B2.astype(np.float32).reshape(-1,1,2); inside=lambda p,g:np.array([cv2.pointPolygonTest(poly,(float(a),float(b)),True)>g for a,b in p])
    # ---- points: the lip line, rows that follow it, a loose grid
    M=29; g=np.linspace(-1,1,M); g=.55*g+.45*np.sin(g*np.pi/2); LX=cx+hw*g; lin=np.stack([LX,line(LX)],1); tp=np.sqrt(np.clip(1-g*g,0,1)); rows=[]
    for s_,off in ((1,(.016,.038,.068,.105)),(-1,(.018,.045,.080,.118))):
        for o_ in off: rows.append(np.stack([cx+(LX-cx)*(1+o_*.55),line(LX)+s_*(o_*(.30+.70*tp))],1)[1:-1])
    pts=np.concatenate(rows); pts=pts[inside(pts,.012)]; gx,gy=np.meshgrid(np.arange(cx-ax-.02,cx+ax+.02,.044),np.arange(cy-ay-.02,cy+ay+.02,.044)); G=np.stack([gx.ravel()+(np.arange(gx.size)//gx.shape[1]%2)*.022,gy.ravel()],1); G=G[inside(G,.016)]; G=G[cKDTree(np.concatenate([lin,pts])).query(G)[0]>.026]; allp=np.concatenate([B2,lin,pts,G]); i0=nb
    cons=[(i,(i+1)%nb) for i in range(nb)]+[(i0+i,i0+i+1) for i in range(M-1)]; res=delaunay_2d_cdt([Vector(p) for p in allp],cons,[],0,1e-7); back=np.array([o[0] for o in res[3]]); assert len(res[0])==len(allp); tri=np.array([[back[a] for a in f] for f in res[2]]); cen=allp[tri].mean(1); tri=tri[inside(cen,-1e-5)]; ar=(lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0])(allp[tri[:,1]]-allp[tri[:,0]],allp[tri[:,2]]-allp[tri[:,0]]); tri=tri[np.abs(ar)>1e-10]; ar=ar[np.abs(ar)>1e-10]; tri[ar<0]=tri[ar<0][:,[0,2,1]]; cen=allp[tri].mean(1); low=cen[:,1]<line(cen[:,0]); m0=len(allp)
    dup=np.arange(m0); dup[i0+1:i0+M-1]=m0+np.arange(M-2); tri=np.where(low[:,None],dup[tri],tri); allq=np.concatenate([allp,lin[1:-1]]); side=np.zeros(len(allq)); within=np.abs(allq[:,0]-cx)<hw; side[within]=np.sign(allq[within,1]-line(allq[within,0])); side[i0+1:i0+M-1]=1; side[m0:]=-1; side[[i0,i0+M-1]]=0
    t,w=F.at(allq); pos=np.stack([allq[:,0],allq[:,1],(V[t]*w[...,None]).sum(1)[:,2]],1); pos[:nb]=bd; Wn=(W[t]*w[...,None]).sum(1); Wn[:nb]=W[loop]; M0=(MD[t]*w[...,None,None]).sum(1); M0[:nb]=MD[loop]; Nn=un((N[t]*w[...,None]).sum(1)); Nn[:nb]=N[loop]
    dl=np.abs(allq[:,1]-line(allq[:,0]))+np.maximum(np.abs(allq[:,0]-cx)-hw,0)*2; full=np.exp(-((dl-.040)/.034)**2)*np.clip(1-((allq[:,0]-cx)/hw)**2,0,1)**.7; pos[nb:,2]+=(full*.012-np.exp(-(dl/.014)**2)*.020*np.clip(1.15-np.abs((allq[:,0]-cx)/hw)**4,0,1))[nb:]
    # ---- how each point moves with the face shapes: upper and lower lip take after the base body's own
    Sp,Sn,Ms=R.smp; near=(np.abs(Sp[:,0]-cx)<1.0)&(np.abs(Sp[:,1]-cy)<.8)&(Sp[:,2]>pos[:,2].min()-.25); Sp,Sn,Ms=Sp[near],Sn[near],np.einsum('ij,vmj->vmi',R.hR,Ms[near])*R.hk; jd=Ms[:,1,1]; core=(np.abs(Sp[:,0]-cx)<hw*.5)&(np.abs(Sp[:,1]-line(Sp[:,0]))<.09)&(Sn[:,2]>.2); jref=np.percentile(jd[core],8); lab=np.where((np.abs(Sp[:,0]-cx)<hw*.98)&(np.abs(Sp[:,1]-line(Sp[:,0]))<.20),np.where(jd<jref*.5,-1,1),0); tr=cKDTree(Sp); K=220; dd,ii=tr.query(pos,k=K); bad=(side[:,None]*lab[ii]<0); c_=dd+np.where(bad,9.,0)+np.where((Sn[ii]*Nn[:,None]).sum(-1)<.1,.12,0); o=np.argsort(c_,1)[:,:14]; j=np.take_along_axis(ii,o,1); cc=np.take_along_axis(c_,o,1); q_=np.exp(-(cc-cc[:,:1])/.035); q_/=q_.sum(1,keepdims=True); Mn=(Ms[j]*q_[...,None,None]).sum(1); rim=np.array([cv2.pointPolygonTest(poly,(float(a),float(b)),True) for a,b in allq]); kb=sst(.0,.075,rim)[:,None,None]; Mn=M0*(1-kb)+Mn*kb; Mn[:,[0,10,11]]=0; lift=np.where(side>0,1.,0)*np.exp(-(dl/.085)**2)*np.clip(1-((allq[:,0]-cx)/hw)**2,0,1)*kb[:,0,0]; Mn[:,1,1]+=.052*lift; Mn[:,1,2]+=.008*lift; Mn[:,2,1]+=.012*lift; print('  lips: base jaw drop',round(jref,3),'upper',round(np.median(jd[core&(jd>jref*.5)]),3))
    import scipy.sparse as sp
    e_=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]); m1=len(allq); G_=sp.csr_matrix((np.ones(len(e_)*2),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(m1,m1)); G_=(G_>0).astype(float); Dg=sp.diags(1/np.maximum(np.asarray(G_.sum(1)).ravel(),1)); fr=np.ones(m1,bool); fr[:nb]=False
    for _ in range(3): s2=(Dg@G_@Mn.reshape(m1,-1)).reshape(Mn.shape); Mn[fr]=.55*Mn[fr]+.45*s2[fr]
    z2=pos[:,2].copy()
    for _ in range(2): z3=Dg@G_@z2; z2[fr]=.6*z2[fr]+.4*z3[fr]
    pos[:,2]=np.where(dl<.02,pos[:,2],z2); Nv=normals(pos,tri); Nv[:nb]=Nn[:nb]; hd=np.zeros((1,len(BONES))); hd[0,BI['head']]=1; Wn[nb:]=hd
    out=dict(V=[V],N=[N],UV=[UV],W=[W],MD=[MD],T=[T[~sel]],P=[P[~sel]]); base=len(V); cur=[base]
    def add(v,nn,uv,md,tr,part,w=None): o_=cur[0]; out['V'].append(v); out['N'].append(nn); out['UV'].append(uv); out['MD'].append(md); out['W'].append(np.repeat(hd,len(v),0) if w is None else w); out['T'].append(np.asarray(tr)+o_); out['P'].append(np.full(len(tr),part)); cur[0]+=len(v); return o_
    add(pos,Nv,tex(allq),Mn,tri,PI['skin'],Wn)
    # ---- rounded lip edges that roll inwards, then the cheeks' inside: a pouch
    up=np.r_[i0+np.arange(M)]; lo=np.r_[i0,m0+np.arange(M-2),i0+M-1]; tq=np.clip(1-g**4,0,1); bx,by,bw,bh=E['dark']
    for ids,s_ in ((up,1),(lo,-1)):
        e0=pos[ids]; md=Mn[ids]; vs=[e0]; uvs=[tex(np.stack([LX,line(LX)+s_*.010],1))]
        for dz,dy,tv in ((-.022,.004,.018),(-.050,.022,.030),(-.100,.055,.040)): vs.append(e0+np.stack([-(LX-cx)*.02,s_*dy*tq,dz*tq-.002],1)); uvs.append(tex(np.stack([LX,line(LX)+s_*tv*tp],1)))
        v=np.concatenate(vs); tr_=[]
        for r_ in range(3):
            for i in range(M-1): a,b,c,d_=r_*M+i,r_*M+i+1,(r_+1)*M+i+1,(r_+1)*M+i; tr_+=[[a,d_,c],[a,c,b]] if s_>0 else [[a,b,c],[a,c,d_]]
        tr_=np.array(tr_); nn=normals(v,tr_); nn[:M]=un(Nv[ids]*.6+nn[:M]*.4); add(v,nn,np.concatenate(uvs),np.tile(md,(4,1,1)),tr_,PI['skin'])
    KA=11; vs=[]; mds=[]; au=[]
    for a_ in range(KA):
        f=a_/(KA-1); ph_=np.pi*f; e0=pos[up]*(1-f)+pos[lo]*f; vs.append(np.stack([cx+(LX-cx)*(.98+.10*np.sin(ph_)),e0[:,1]+np.cos(ph_)*(.055+.12*np.sin(ph_))*tq,e0[:,2]-(.100+.52*np.sin(ph_))*tq-.004],1)); mds.append(Mn[up]*(1-sst(.25,.75,f))+Mn[lo]*sst(.25,.75,f)); au.append(np.stack([np.full(M,(bx+bw/2)/S),np.full(M,(by+4+(bh-8)*np.sin(ph_))/S)],1))
    v=np.concatenate(vs); tr_=np.array([q for r_ in range(KA-1) for i in range(M-1) for q in ([r_*M+i,(r_+1)*M+i,(r_+1)*M+i+1],[r_*M+i,(r_+1)*M+i+1,r_*M+i+1])]); add(v,normals(v,tr_),np.concatenate(au),np.concatenate(mds),tr_,PI['mouth']); yy=np.linspace(0,1,bh)[:,None,None]; D[by:by+bh,bx:bx+bw]=np.array([96,38,36])*(1-yy)+np.array([26,9,10])*yy; Nm[by:by+bh,bx:bx+bw]=(128,128,255)
    # ---- teeth and tongue of the base body, laid in with its head
    Bo=Body(R.P); lipz=lambda p:(lambda a:(V[a[0]]*a[1][...,None]).sum(1)[:,2])(F.at(p)); parts=[]
    for file,mat,box,nt in ((WR.CATS['teeth']['teeth_base']['file'],WR.CATS['teeth']['teeth_base']['material'],E['teeth'],1300),(mh.CAT['tongue']['file'],mh.CAT['tongue']['material'],E['tongue'],260)):
        m=Bo.wear(file,'mouth',2,hide=False); q=R.hk*m.V@R.hR.T+R.ht; q=q+R.rbf(q); v,uv,md,f=split(q,m.F,m.UV,m.MD); md=np.einsum('ij,vmj->vmi',R.hR,md)*R.hk; ix=bake.simp(f.reshape(-1).astype(np.uint32),v.astype(np.float32),uv.astype(np.float32),np.array([.25,.25],np.float32),nt*3,.02); u_,inv=np.unique(ix,return_inverse=True); parts.append([v[u_],uv[u_],md[u_],inv.reshape(-1,3),mat,box])
    lowr=np.abs(parts[0][2][:,1,1])>np.abs(parts[0][2][:,1,1]).max()*.5; tv=parts[0][0]; ft=tv[:,2]>np.percentile(tv[:,2],60); edge=tv[ft&~lowr][:,1].min()-line(cx); drop=-.024-edge; print('  upper teeth end',round(float(edge),3),'above the lip line, moved',round(float(drop),3))
    for q_ in parts: q_[0]=q_[0]+np.array([0,drop,0])
    tg_=parts[1][0]; c_t=tg_.mean(0); parts[1][0]=(tg_-c_t)*np.array([.90,.62,.92])+c_t+np.array([0,-.052,-.075])
    tv=parts[0][0]; frn=tv[tv[:,2]>np.percentile(tv[:,2],70)]; gap=(lipz(frn[:,:2])-frn[:,2]).min(); push=max(0,.085-gap); print('  teeth',len(parts[0][3]),'tongue',len(parts[1][3]),'gap to the lips',round(gap,3),'moved back',round(push,3))
    for v,uv,md,f,mat,box in parts:
        v=v-np.array([0,0,push]); im=paint.rd(mat['diffuse'])[...,:3]; H_,W_=im.shape[:2]; u0,v0=uv.min(0); u1,v1=uv.max(0); x_,y_,w_,h_=box; crop=im[int((1-v1)*H_):max(int((1-v0)*H_),int((1-v1)*H_)+2),int(u0*W_):max(int(u1*W_),int(u0*W_)+2)]; pic=cv2.resize(crop.astype(np.float32),(w_,h_),interpolation=cv2.INTER_AREA)*255; pic=np.clip(pic*(np.array([1.12,1.06,.95]) if box is E['teeth'] else np.array([.62,.47,.48])),0,236); D[y_:y_+h_,x_:x_+w_]=pic; Nm[y_:y_+h_,x_:x_+w_]=(128,128,255); uv2=np.stack([(x_+.5+(uv[:,0]-u0)/(u1-u0)*(w_-1))/S,(y_+.5+(v1-uv[:,1])/(v1-v0)*(h_-1))/S],1); add(v,normals(v,f),uv2,md,f,PI['mouth'])
    print('  mouth: patch',len(tri),'all new',sum(len(a) for a in out['T'][1:])); R.lipline=(cx,hw,line); return [np.concatenate(out[k_]) for k_ in ('V','N','UV','W','MD','T','P')]
