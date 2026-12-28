"""real eyes for a model whose eyes are only painted on: cut the lids open, put eyeballs behind them, lashes, and lids that close"""
import sys; from paths import *
import numpy as np, cv2
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
from rig import PI, BI, BONES
import bpy; from mathutils.geometry import delaunay_2d_cdt
from mathutils import Vector
S=2048; un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9); sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# lid lines measured on a front view: (centre x, centre y, width, height in dm, pixels across), upper lid outer->inner, lower lid outer->inner; mid = the face's middle
EYE={'cal':dict(view=(.10,17.37,1.05,.46,900),up=[(62,250),(95,218),(140,200),(195,201),(250,219),(300,245),(326,262)],lo=[(62,250),(95,272),(150,290),(200,295),(250,290),(295,277),(326,262)],mid=.095,ri=.0635,iris=((88,99,105),(48,57,64),(92,80,60)),lash=.034,patch=(796,4,248,184),ball=(796,196,184),lashc=(796,388,200,36)),
 'wren':dict(view=(.255,15.72,1.15,.50,900),up=[(40,222),(75,184),(125,163),(178,166),(225,190),(262,226),(282,246)],lo=[(40,222),(75,250),(130,268),(185,272),(232,264),(264,254),(282,246)],mid=.255,ri=.0660,iris=((90,64,38),(44,30,20),(112,82,44)),lash=.058,patch=(1316,2,232,178),ball=(148,2,138),lashc=(292,4,190,36))}
def bil(I,x,y): x=np.asarray(x,np.float32).ravel(); y=np.asarray(y,np.float32).ravel(); I=I.astype(np.float32); return np.concatenate([cv2.remap(I,x[i:i+30000].reshape(1,-1),y[i:i+30000].reshape(1,-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0] for i in range(0,len(x),30000)])
class Front: # look up the surface from the front: which triangle lies at x, y
    def __init__(s,V,T,box): # box: x0,x1,y0,y1,zmin
        c=V[T].mean(1); n=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); m=(c[:,0]>box[0])&(c[:,0]<box[1])&(c[:,1]>box[2])&(c[:,1]<box[3])&(c[:,2]>box[4])&(n[:,2]>0); s.ix=np.where(m)[0]; s.zlo=box[4]; s.T=T[m]; s.V=V; q=V[s.T]; s.a=q[:,0,:2]; s.e1=q[:,1,:2]-s.a; s.e2=q[:,2,:2]-s.a; s.den=s.e1[:,0]*s.e2[:,1]-s.e2[:,0]*s.e1[:,1]; s.lo=q[...,:2].min(1)-.004; s.hi=q[...,:2].max(1)+.004; s.z=q[...,2].max(1)
    def at(s,P): # -> triangle corners (n,3), weights (n,3)
        P=np.asarray(P,float); tri=np.zeros((len(P),3),int); W=np.zeros((len(P),3))
        for a in range(0,len(P),4000):
            p=P[a:a+4000]; d=p[:,None]-s.a[None]; w1=(d[...,0]*s.e2[:,1]-s.e2[:,0]*d[...,1])/s.den; w2=(s.e1[:,0]*d[...,1]-d[...,0]*s.e1[:,1])/s.den; w0=1-w1-w2; mn=np.minimum(np.minimum(w0,w1),w2); score=np.where(mn>-.02,s.z[None],-1e3+mn*10); k=score.argmax(1); r=np.arange(len(p)); w=np.clip(np.stack([w0[r,k],w1[r,k],w2[r,k]],1),0,1); w/=w.sum(1,keepdims=True); tri[a:a+4000]=s.T[k]; W[a:a+4000]=w
        return tri,W
def lids(n):
    E=EYE[n]; vx,vy,vw,vh,px=E['view']; f=lambda q:np.array([[vx-vw/2+a/px*vw,vy+vh/2-b/px*vw] for a,b in q]); return f(E['up']),f(E['lo'])
def curve(q,x): return PchipInterpolator(q[:,0],q[:,1])(x)
def disc(T,wd,sel): # the chosen triangles as one piece without holes or pinched corners, so its rim is a single loop
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    F=wd[T]; m=wd.max()+1; near=np.zeros(m,bool); near[F[sel].reshape(-1)]=True
    for _ in range(3): near[F[near[F].any(1)].reshape(-1)]=True
    ix=np.where(near[F].all(1))[0]; f=F[ix]; s=sel[ix].copy(); n=len(ix); e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); k=e[:,0].astype(np.int64)*m+e[:,1]; o=np.argsort(k,kind='stable'); q=np.where(k[o][1:]==k[o][:-1])[0]; a,b=o[q]%n,o[q+1]%n
    def big(mask): c=cc(sp.csr_matrix(((mask[a]&mask[b]).astype(float),(a,b)),(n,n)),directed=False)[1]; ct=np.bincount(c[mask],minlength=c.max()+1); return mask&(c==ct.argmax())
    for _ in range(12):
        s=big(s); s=~big(~s); p=f[s]; ed=np.concatenate([p[:,[0,1]],p[:,[1,2]],p[:,[2,0]]]); have=set(map(tuple,ed.tolist())); st=[x for x,y in have if (y,x) not in have]; u,c=np.unique(st,return_counts=True); bad=u[c>1]
        if not len(bad): break
        s|=np.isin(f,bad).any(1)
    out=np.zeros(len(T),bool); out[ix[s]]=True; return out
def rim(Tp,wd,V=None): # the corners round the outside of the piece, in order; small holes the mesh had already do not count, and what lies inside the outer ring goes with the piece
    c={(wd[a],wd[b]):a for a,b in np.concatenate([Tp[:,[0,1]],Tp[:,[1,2]],Tp[:,[2,0]]])}; nxt={a:(b,i) for (a,b),i in c.items() if (b,a) not in c}; best=[]; left=set(nxt); all_=[]
    while left:
        st=a=next(iter(left)); loop=[]
        while a in left: left.discard(a); b,i=nxt[a]; loop.append(i); a=b
        all_.append(loop)
        if a==st and len(loop)>len(best): best=loop
    if V is not None and best: p=V[best][:,:2].astype(np.float32).reshape(-1,1,2); nxt=[i for l in all_ for i in l if l is best or cv2.pointPolygonTest(p,(float(V[i,0]),float(V[i,1])),False)<=0]
    assert len(best)>.75*len(nxt),(len(best),len(nxt)); return best
def simple(q): # a loop whose sides do not cross each other
    n=len(q); a,b=q,np.roll(q,-1,0); x=lambda p,r,s:(r[...,0]-p[...,0])*(s[...,1]-p[...,1])-(r[...,1]-p[...,1])*(s[...,0]-p[...,0]); i,j=np.triu_indices(n,2); k=~((i==0)&(j==n-1)); i,j=i[k],j[k]; return not ((x(a[i],b[i],a[j])*x(a[i],b[i],b[j])<=0)&(x(a[j],b[j],a[i])*x(a[j],b[j],b[i])<=0)).any()
def cut(T,wd,V,e,mask,ring,also=None): # the smallest change to the size of the hole that gives a clean rim round everything that has to go in
    for m_,k in [(mask,k) for k in (1.,.94,1.07,.88,1.14,1.22)]+([(also,k) for k in (1.,.94,1.07,.88,1.14,1.22)] if also is not None else [])+[(mask,.82),(mask,1.3)]:
        sel=disc(T,wd,m_&(e<k))
        if not sel.any(): continue
        try: loop=rim(T[sel],wd,V)
        except AssertionError: continue
        q=V[loop][:,:2]; p=q.astype(np.float32).reshape(-1,1,2)
        if simple(q) and min(cv2.pointPolygonTest(p,(float(a),float(b)),True) for a,b in ring)>.012: return sel,loop
    raise AssertionError('no clean hole')
def turn(V,UV,t,m): # relief lifted off the sheet (which may lie on its side) and written down again for a picture seen from the front
    e1,e2=V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]; a,b=UV[t[:,1]]-UV[t[:,0]],UV[t[:,2]]-UV[t[:,0]]; det=a[:,0]*b[:,1]-b[:,0]*a[:,1]; det=np.where(np.abs(det)<1e-14,1e-14,det)[:,None]; q=(m[:,:2]-127.5)/127.5; v=un((e1*b[:,1:]-e2*a[:,1:])/det)*q[:,:1]+un((e2*a[:,:1]-e1*b[:,:1])/det)*q[:,1:]; o=m.copy(); o[:,0]=127.5+127.5*v[:,0]; o[:,1]=127.5-127.5*v[:,1]; return o
class Wide(Exception): pass
def fits(E,q,cx,cy,dens,pw,ph): # the piece that was cut out has to lie within its own picture; if not, the picture has to show more (asked for by whoever set 'wide')
    need=max(np.abs(q[:,0]-cx).max()*dens/(pw/2-1.5),np.abs(q[:,1]-cy).max()*dens/(ph/2-1.5))
    if 'wide' in E and need>1: raise Wide(need)
def insert(n,R,V,N,UV,W,MD,T,P,D,Nm):
    """V.. all corners (posed), T triangles of the close-up level, P their parts; D colour sheet, Nm normal sheet (red, green, opacity)"""
    E=EYE[n]; up,lo=lids(n); mid=E['mid']; x0,x1=up[0,0],up[-1,0]; cx=(x0+x1)/2; cy=(curve(up,cx)+curve(lo,cx))/2; L=R.LB; F=Front(V,T,(cx-.6,2*mid-cx+.6,cy-.6,cy+.6,L['ear_l'][2]+.25)); ax_,ay_=.27,.172
    px,py,pw,ph=E['patch']; dens=pw/(.68*E.get('wide',1)); tex=lambda q:((px+pw/2+(q[:,0]-cx)*dens)/S,(py+ph/2-(q[:,1]-cy)*dens)/S)
    # ---- the skin round the right eye, sampled from the front into its own sharper patch
    X,Y=np.meshgrid(np.arange(pw)+.5,np.arange(ph)+.5); q=np.stack([cx+(X.ravel()-pw/2)/dens,cy-(Y.ravel()-ph/2)/dens],1); t,w=F.at(q); uv=(UV[t]*w[...,None]).sum(1); C=bil(D,uv[:,0]*S-.5,uv[:,1]*S-.5).reshape(ph,pw,3); C0=C.copy(); N0=turn(V,UV,t,bil(Nm,uv[:,0]*S-.5,uv[:,1]*S-.5)).reshape(ph,pw,3); qp=q; polys=[]
    # the same skin mirrored round the left eye on the body sheet, so both sides meet their patch
    Pm=R.pos; on=R.K>=0; m=on&(np.abs(Pm[...,0]-(2*mid-cx))<.55)&(np.abs(Pm[...,1]-cy)<.42)&(Pm[...,2]>L['ear_l'][2]+.3); pm=Pm[m]; qm=np.stack([2*mid-pm[:,0],pm[:,1]],1); e=np.hypot((qm[:,0]-cx)/ax_,(qm[:,1]-cy)/ay_); al=(1-(sst(1.45,1.95,e) if 'wide' in E else sst(1.32,1.75,e)))*sst(-.02,.05,mid-qm[:,0]); t,w=F.at(qm); uv=(UV[t]*w[...,None]).sum(1); c2=bil(D,uv[:,0]*S-.5,uv[:,1]*S-.5); D[m]=D[m]*(1-al[:,None])+c2*al[:,None]
    # ---- lids and lashes painted along the opening
    gx=q[:,0]; gy=q[:,1]; inx=np.clip(gx,x0,x1); yu,yl=curve(up,inx),curve(lo,inx); xd=np.linspace(x0,x1,400); du=cKDTree(np.stack([xd,curve(up,xd)],1)).query(q)[0]; dl=cKDTree(np.stack([xd,curve(lo,xd)],1)).query(q)[0]; inside=(gy<yu)&(gy>yl)&(gx>x0)&(gx<x1); dd_=np.where(inside,0,np.minimum(du,dl)); u=(inx-x0)/(x1-x0); fem=E.get('fem',n=='wren'); r=np.random.default_rng(3); C=C.reshape(-1,3)
    skin=np.median(C[(du>.045)&(du<.075)&(gy>yu)&(np.abs(gx-cx)<.09)],0); skl=np.median(C[(dl>.04)&(dl<.08)&(gy<yl)&(np.abs(gx-cx)<.09)],0); lw_=sst(-.02,.02,gy-(yu+yl)/2)[:,None]; skin=skl*(1-lw_)+(skin if fem else skl*np.array([.93,.90,.89]))*lw_; clean=1-sst(.016,.058,dd_); C=C*(1-clean[:,None]*.75)+skin*np.array([.95,.89,.87])*clean[:,None]*.75 # old painted lashes fade into plain lid skin
    if E.get('soft'): # heavy painted shade over the eye is lifted a little: on a closed lid it would be a black patch
        lu=C@[.3,.59,.11]; ls=float((skin if skin.ndim==1 else np.median(skin,0))@[.3,.59,.11]); want=ls*E['soft']*(1-.25*sst(.05,.13,dd_)); g_=np.where(lu<want,want/np.maximum(lu,8),1.)**.9; k_=(1-sst(.10,.17,dd_))*((gy>yl)|(dl<.05)); t_=((g_-1)*k_).clip(0,1)[:,None]; C=C*(1+(g_-1)*k_)[:,None]; C=C*(1-t_*.8)+(skin if skin.ndim==1 else np.median(skin,0))*(want/ls)[:,None]*t_*.8
    line=np.exp(-(du/(.0125 if fem else .009))**2)*(gy>(yu+yl)/2-.01)*(.55+.45*(1-u)); wing=np.exp(-(np.hypot((gx-x0+.018)/.030,(gy-yu[0]*0-up[0,1]-.004)/.008))**2)*(.55 if fem else 0); crease=np.exp(-((du-(.052 if fem else .040))/.012)**2)*(gy>yu)*sst(0,.18,u)*sst(1.02,.80,u)*.34; low=np.exp(-(dl/.009)**2)*(gy<(yu+yl)/2)*(.40 if fem else .26)
    k=np.clip(line*.92+wing,0,.94)[:,None]; C=C*(1-k)+np.array([26,18,15])*k; C*=1-np.array([.62,.72,.78])*crease[:,None]; C=C*(1-low[:,None])+np.array([92,52,44])*low[:,None]; ins=(gy<yu)&(gy>yl)&(gx>x0)&(gx<x1); C[ins]=np.where((gy[ins]-yl[ins]<yu[ins]-gy[ins])[:,None],np.array([176,112,100]),np.array([44,28,24]))
    C=C.reshape(ph,pw,3); C[ins.reshape(ph,pw)]=cv2.GaussianBlur(C,(0,0),1.0)[ins.reshape(ph,pw)]; D[py:py+ph,px:px+pw]=C; Nm[py:py+ph,px:px+pw]=(128,128,255)
    # ---- eyeball picture
    bx,by,bs=E['ball']; ri=E['ri']; RB=.190; ai=np.arcsin(ri/RB); a1=ai*1.22; a2=1.38; yy,xx=np.mgrid[:bs*2,:bs*2]; xx=(xx+.5-bs)/bs; yy=-(yy+.5-bs)/bs; rho=np.hypot(xx,yy); th=np.arctan2(yy,xx); an_=np.where(rho<.62,rho/.62*a1,a1+(rho-.62)/.38*(a2-a1)); rr=ri*an_/ai; ah=an_*np.abs(np.cos(th)); nz=lambda f,seed:np.interp((th+np.pi)/(2*np.pi)*f%f,np.arange(f+1),(lambda a:np.r_[a,a[0]])(np.random.default_rng(seed).random(f)))
    fib=.55*nz(90,1)+.3*nz(210,2)+.15*nz(37,3); a,b,c=[np.array(v,float) for v in E['iris']]; tt=np.clip(rr/ri,0,1.3); iris=a[None,None]*(.62+.62*fib)[...,None]; inner=np.exp(-((tt-.46)/.13)**2)*(.45+.5*nz(60,5)); iris=iris*(1-inner[...,None]*.7)+c*inner[...,None]*.7; limb=sst(.74,1.0,tt)[...,None]; iris=iris*(1-limb*.85)+b*.62*limb*.85; pup=1-sst(.36,.42,tt); iris=iris*(1-pup[...,None])+np.array([10,8,8])*pup[...,None]
    scl=np.array([186,175,167.])*(1-.12*sst(.35,1.1,an_))[...,None]; red=sst(.55,1.0,ah)[...,None]; scl=scl*(1-red*.35)+np.array([206,150,138])*red*.35; vein=np.zeros((bs*2,bs*2),np.float32)
    for k_ in range(26):
        sd=r.choice([-1,1]); x=sd*.97; y=r.uniform(-.5,.5); g=np.pi*(sd>0)+r.normal(0,.5)
        for _ in range(int(r.uniform(5,16))): x2=x+np.cos(g)*.022; y2=y+np.sin(g)*.022; cv2.line(vein,(int((x+1)*bs),int((1-y)*bs)),(int((x2+1)*bs),int((1-y2)*bs)),float(r.uniform(.12,.4)),1,cv2.LINE_AA); x,y=x2,y2; g+=r.normal(0,.5)
    scl=scl*(1-vein[...,None]*.6)+np.array([176,70,60])*vein[...,None]*.6; ed=(1-sst(.95,1.06,rr/ri))[...,None]; ball=scl*(1-ed)+iris*ed; D[by:by+bs,bx:bx+bs]=cv2.resize(ball.astype(np.float32),(bs,bs),interpolation=cv2.INTER_AREA); Nm[by:by+bs,bx:bx+bs]=(128,128,255)
    # ---- lash picture: colour dark, opacity in the normal sheet
    lx,ly,lw,lh=E['lashc']; big=np.zeros((lh*4,lw*4),np.uint8); cnt=74 if fem else 52
    for k_ in range(cnt):
        uu=(k_+.5+r.uniform(-.4,.4))/cnt; ln=(.55+.45*np.sin(np.pi*np.clip(.15+uu*.8,0,1)))*r.uniform(.72,1.0)*(1.12-.35*uu); lean=(.5-uu)*.9+r.normal(0,.10); pts=[]
        for z in np.linspace(0,1,9): pts.append((uu*lw*4+(-lean*z*z)*-28*(-1 if 0 else 1)*(-1),lh*4*(1-z*ln*.96)))
        for z in range(8): cv2.line(big,tuple(int(v*16) for v in pts[z]),tuple(int(v*16) for v in pts[z+1]),255,max(1,int(round((5.2 if fem else 4.4)*(1-z/8.5)))),cv2.LINE_AA,4)
    big[-10:]=255; D[ly:ly+lh,lx:lx+lw]=(24,17,15); al=cv2.resize(big,(lw,lh),interpolation=cv2.INTER_AREA); Nm[ly:ly+lh,lx:lx+lw]=(128,128,0); Nm[ly:ly+lh,lx:lx+lw,2]=np.clip(al.astype(int)*1.35,0,255)
    # ---- geometry, one eye at a time
    out=dict(V=[V],N=[N],UV=[UV],W=[W],MD=[MD.copy()],T=[],P=[]); base=len(V); keep=np.ones(len(T),bool); out['MD'][0][:,[0,10,11]]=0; key=np.round(V*400).astype(np.int64); _,wd=np.unique(key,axis=0,return_inverse=True); wd=wd.reshape(-1); tc=V[T].mean(1); info={}
    for q_,mir in (('r',0),('l',1)):
        fx=(lambda a:2*mid-a) if mir else (lambda a:a); ecx=fx(cx); e=np.hypot((tc[:,0]-ecx)/ax_,(tc[:,1]-cy)/ay_); fr=np.zeros(len(T),bool); fr[F.ix]=True; lp_=np.concatenate([np.stack([fx(x_),curve(c_,x_)],1) for x_ in [np.linspace(x0,x1,24)] for c_ in (up,lo)]); sel,loop=cut(T,wd,V,e,fr,lp_,tc[:,2]>F.zlo); keep&=~sel; Tp=T[sel]
        bd=V[loop]; nb=len(loop)
        M=22; tt=(1-np.cos(np.linspace(0,np.pi,M)))/2*.5+np.linspace(0,1,M)*.5; xs=x0+(x1-x0)*tt; uL=np.stack([xs,curve(up,xs)],1); lL=np.stack([xs,curve(lo,xs)],1); ring=np.concatenate([uL,lL[-2:0:-1]]); nr=len(ring); isup=np.r_[np.ones(M,bool),np.zeros(M-2,bool)]; tan=un(np.roll(ring,-1,0)-np.roll(ring,1,0)); nor=np.stack([-tan[:,1],tan[:,0]],1); nor*=np.sign((nor*(ring-[cx,cy])).sum(1))[:,None]; 
        for _ in range(3): nor=un(.5*nor+.25*np.roll(nor,1,0)+.25*np.roll(nor,-1,0))
        rings=[ring]+[ring+nor*d for d in (.011,.026,.046,.072)]; pts=np.concatenate(rings); B2=np.stack([fx(bd[:,0]),bd[:,1]],1); fits(E,B2,cx,cy,dens,pw,ph); poly=B2.astype(np.float32).reshape(-1,1,2); polys.append(poly); ins_=lambda p,g:np.array([cv2.pointPolygonTest(poly,(float(a),float(b)),True)>g for a,b in p]); ok=ins_(pts,.012); ok[:nr]=True; idr=np.where(ok)[0]
        gx_,gy_=np.meshgrid(np.arange(cx-.36,cx+.36,.036),np.arange(cy-.28,cy+.28,.036)); G=np.stack([gx_.ravel()+(np.arange(gx_.size)//gx_.shape[1]%2)*.018,gy_.ravel()],1); dmin=np.sqrt(((G[:,None]-pts[idr][None])**2).sum(-1)).min(1); inel=(G[:,0]>x0)&(G[:,0]<x1)&(G[:,1]<curve(up,np.clip(G[:,0],x0,x1)))&(G[:,1]>curve(lo,np.clip(G[:,0],x0,x1))); G=G[(dmin>.022)&~inel&ins_(G,.018)]; allp=np.concatenate([B2,pts[idr],G]); ne=nb+len(idr)
        cons=[(i,(i+1)%nb) for i in range(nb)]+[(nb+i,nb+(i+1)%nr) for i in range(nr)]; res=delaunay_2d_cdt([Vector(p) for p in allp],cons,[],0,1e-7); assert len(res[0])==len(allp),(len(res[0]),len(allp)); back=np.array([o[0] for o in res[3]]); tri=np.array([[back[a] for a in f] for f in res[2]]); cen=allp[tri].mean(1); lp=ring.astype(np.float32).reshape(-1,1,2); good=ins_(cen,-1e-5)&np.array([cv2.pointPolygonTest(lp,(float(a),float(b)),False)<0 for a,b in cen]); tri=tri[good]; area=(lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0])(allp[tri[:,1]]-allp[tri[:,0]],allp[tri[:,2]]-allp[tri[:,0]]); tri=tri[np.abs(area)>1e-9]; area=area[np.abs(area)>1e-9]; tri[area<0]=tri[area<0][:,[0,2,1]]
        Q=np.stack([fx(allp[:,0]),allp[:,1]],1); t,w=F.at(Q); Z=(V[t]*w[...,None]).sum(1)[:,2]; Z[:nb]=bd[:,2]; Wn=(W[t]*w[...,None]).sum(1); Wn[:nb]=W[loop]; Mn=(MD[t]*w[...,None,None]).sum(1); Mn[:nb]=MD[loop]; Nn=un((N[t]*w[...,None]).sum(1)); Nn[:nb]=N[loop]
        # the eyeball: fitted so the lids already lie on it
        zr=Z[nb:nb+nr]; best=None
        for bx_ in np.arange(-.02,.031,.01):
            h=np.sqrt(np.maximum(RB*RB-(ring[:,0]-cx-bx_)**2-(ring[:,1]-cy)**2,1e-6)); wt=np.where(np.abs(ring[:,0]-cx)<.10,1.,.45); c0=np.average(zr-.0135-h,weights=wt); er=np.average((zr-.0135-h-c0)**2,weights=wt)
            if best is None or er<best[0]: best=(er,bx_,c0)
        if '-v' in sys.argv: print('   x  ',(ring[:M:3,0]-cx).round(3)); print('   zup',(zr[:M:3]-zr[:M].max()).round(3)); print('   zlo',(zr[M::3]-zr[:M].max()).round(3), 'below',(F.at(np.stack([np.full(5,fx(cx)),cy-np.array([0,.05,.1,.15,.2])],1))[1]*V[F.at(np.stack([np.full(5,fx(cx)),cy-np.array([0,.05,.1,.15,.2])],1))[0]][...,2]).sum(1).round(3)-zr[:M].max(),'above',(F.at(np.stack([np.full(5,fx(cx)),cy+np.array([0,.05,.1,.15,.2])],1))[1]*V[F.at(np.stack([np.full(5,fx(cx)),cy+np.array([0,.05,.1,.15,.2])],1))[0]][...,2]).sum(1).round(3)-zr[:M].max())
        er,bx_,cz=best; rb=RB; bcx=cx+bx_; cz-=.004; zb=lambda p:cz+np.sqrt(np.maximum(rb*rb-((p-[bcx,cy])**2).sum(1),(rb*.30)**2)); dist=np.full(len(allp),1.); xi=np.clip(allp[:,0],x0,x1); sd_=np.abs(allp[:,0]-xi); Yu,Yl=curve(up,xi),curve(lo,xi); above=allp[:,1]>=(Yu+Yl)/2; dist=np.hypot(sd_,np.where(above,np.maximum(allp[:,1]-Yu,0),np.maximum(Yl-allp[:,1],0))); dist[nb:nb+nr]=0; k=1-sst(.0,.115,dist); lidz=zb(allp)+.0135; Z2=np.maximum(Z*(1-k)+lidz*k,np.where(dist<.05,lidz,-9)); over=lambda p:np.where(((p-[bcx,cy])**2).sum(1)<(rb*.95)**2,zb(p)+.0045-1.5*np.maximum(np.abs(p[:,1]-cy)-.68*rb,0),-9.); vf=np.stack([fx(V[:,0]),V[:,1]],1); m=(np.abs(vf-[bcx,cy]).max(1)<rb)&(V[:,2]>cz); V[m,2]=np.maximum(V[m,2],over(vf[m])); bd=V[loop]; Z[:nb]=bd[:,2]; Z2=np.maximum(Z2,over(allp)); Z2[:nb]=Z[:nb]; # deep-set eyes: the ball never looks through the skin above it
        pos=np.stack([Q[:,0],Q[:,1],Z2],1); tr=tri[:,[0,2,1]] if mir else tri
        fn=np.cross(pos[tr[:,1]]-pos[tr[:,0]],pos[tr[:,2]]-pos[tr[:,0]]); Nv=np.zeros_like(pos); [np.add.at(Nv,tr[:,c_],fn) for c_ in range(3)]; Nv=un(Nv); Nv[:nb]=Nn[:nb]
        # the lids close along the ball
        ulo,uup=curve(lo,xi),curve(up,xi); gap=uup-ulo; fall=1-sst(.0,.105,dist); fall=np.where(sd_>0,fall*(1-sst(0,.05,sd_)),fall); ins_l=(sd_<1e-6)|(dist<.1); Mb=np.zeros((len(allp),13,3)); nw=allp.copy()
        def move(dy): p2=allp.copy(); p2[:,1]+=dy; z2=zb(p2)+.0135; dz=np.maximum((z2-(zb(allp)+.0135))*k,np.where(np.abs(dy)>1e-5,over(p2)-Z2,-9.)); o=np.zeros((len(allp),3)); o[:,1]=dy; o[:,2]=dz; o[:nb]=0; return o
        upf=np.where(above,1.,0.); Mb[:,0]=move(-gap*.93*fall*upf+gap*.05*fall*(1-upf)); Mb[:,10]=move(-gap*.30*fall*upf+gap*.20*fall*(1-upf)); Mb[:,11]=move(gap*.16*fall*upf-gap*.06*fall*(1-upf))
        lock=sst(.02,.16,dist)[:,None]; 
        for m_ in (1,2,3,4,5,6,7,8,9,12): Mb[:,m_]=Mn[:,m_]*lock
        Mb[:nb]=Mn[:nb]; Mb[:nb,[0,10,11]]=0; uvx,uvy=tex(allp); o=sum(len(a) for a in out['V']); add=lambda **a:[out[k_].append(v_) for k_,v_ in a.items()]; hd=np.zeros((1,len(BONES))); hd[0,BI['head']]=1; Wn[nb:]=Wn[nb:]*0+hd
        add(V=pos,N=Nv,UV=np.stack([uvx,uvy],1),W=Wn,MD=Mb,T=tr+o,P=np.full(len(tr),PI['skin'])); O=o+nb
        # wet rim: from the lid edge back to the ball
        inn=ring-nor*.0045; ip=np.stack([fx(inn[:,0]),inn[:,1],zb(inn)-.004],1); o2=o+len(allp); a_=np.arange(nr); b_=(a_+1)%nr; rt=np.concatenate([np.stack([O+a_,o2+a_,o2+b_],1),np.stack([O+a_,o2+b_,O+b_],1)]); rt=rt if mir else rt[:,[0,2,1]]; tp=ring-nor*np.where(isup,.010,.014)[:,None]; ux,uy=tex(tp); Mr=Mb[nb:nb+nr].copy(); add(V=ip,N=un(np.stack([-(-1 if mir else 1)*nor[:,0]*.7,-nor[:,1]*.7,np.full(nr,.7)],1)),UV=np.stack([ux,uy],1),W=np.repeat(hd,nr,0),MD=Mr,T=rt,P=np.full(len(rt),PI['skin']))
        # eyeball: the front of a sphere
        nr_,ns=10,28; o3=o2+nr; vb=[[0,0,1.]]; 
        for i in range(1,nr_+1):
            f=i/nr_; an=a1+(1.36-a1)*(i-4)/(nr_-4) if i>4 else [0,ai*.42,ai*.75,ai*1.0,a1][i]
            for j in range(ns): g=2*np.pi*j/ns; vb.append([np.sin(an)*np.cos(g),np.sin(an)*np.sin(g),np.cos(an)])
        vb=np.array(vb); vb[:,2]-=np.maximum(np.abs(vb[:,1])-.68,0)*1.5; C3=np.array([fx(bcx),cy,cz]); bt_=(-1 if not mir else 1)*np.arcsin(np.clip(bx_/rb,-1,1)); el=-.045; an_v=np.arccos(np.clip(vb[:,2],-1,1)); rh=np.where(an_v<a1,an_v/a1*.62,.62+(an_v-a1)/(a2-a1)*.38); dv=vb[:,:2]/(np.linalg.norm(vb[:,:2],axis=1,keepdims=True)+1e-9)*rh[:,None]; bt=[[0,1+j,1+(j+1)%ns] for j in range(ns)]+[t3 for i in range(nr_-1) for j in range(ns) for t3 in ([1+i*ns+j,1+(i+1)*ns+j,1+(i+1)*ns+(j+1)%ns],[1+i*ns+j,1+(i+1)*ns+(j+1)%ns,1+i*ns+(j+1)%ns])]; We=np.zeros((len(vb),len(BONES))); We[:,BI[f'eye_{q_}']]=1; bu=np.stack([(bx+bs/2+(-1 if mir else 1)*dv[:,0]*(bs/2-1))/S,(by+bs/2-dv[:,1]*(bs/2-1))/S],1); cb,sb=np.cos(bt_),np.sin(bt_); ce,se=np.cos(el),np.sin(el); vb=vb@np.array([[1,0,0],[0,ce,-se],[0,se,ce]]).T@np.array([[1,0,0],[0,1,0],[0,0,1.]]); vb=vb*np.array([1,1,1.]); vb=np.stack([vb[:,0]*cb+vb[:,2]*sb,vb[:,1],-vb[:,0]*sb+vb[:,2]*cb],1); add(V=C3+vb*rb,N=vb,UV=bu,W=We,MD=np.zeros((len(vb),13,3)),T=np.array(bt)+o3,P=np.full(len(bt),PI['eye']))
        # upper lashes: a strip that stands off the lid edge
        o4=o3+len(vb); uu=np.linspace(0,1,M); ln=E['lash']; root=pos[nb:nb+M]; dirn=np.stack([(-1 if mir else 1)*(nor[:M,0]*.55-(1-uu)*.28),nor[:M,1]*.30+.12,np.full(M,.85)],1); dirn=un(dirn); half_=root+dirn*ln*.55; tip=root+dirn*ln*.80+np.array([0,1,.15])*ln*.42; vl=np.concatenate([root-dirn*.002,half_,tip]); ul=np.concatenate([np.stack([(lx+1+uu*(lw-2))/S,np.full(M,(ly+lh-1-h_*(lh-2))/S)],1) for h_ in (0,.55,1)]); lt=[]
        for h_ in range(2):
            for j in range(M-1): a_,b_,c_,d_=h_*M+j,h_*M+j+1,(h_+1)*M+j+1,(h_+1)*M+j; lt+=[[a_,b_,c_],[a_,c_,d_]]
        lt=np.array(lt); lt=lt[:,[0,2,1]] if mir else lt; Ml=np.tile(Mb[nb:nb+M],(3,1,1)); 
        for m_,amt in ((0,1.),(10,.3)): Ml[M:2*M,m_]+=np.array([0,-.55,-.10])*ln*amt; Ml[2*M:,m_]+=np.array([0,-1.15,-.15])*ln*amt
        add(V=vl,N=np.tile(un(np.array([[0,.6,.8]])),(3*M,1)),UV=ul,W=np.repeat(hd,3*M,0),MD=Ml,T=lt+o4,P=np.full(len(lt),PI['brow'])); info[q_]=(C3,rb); print('  eye',q_,'ball r',round(rb,3),'fit',round(np.sqrt(er),4),'patch',len(tr),'boundary',nb)
    R.lidshade=lambda X:(lambda x:np.clip(sst(-.012,.045,curve(up,np.clip(x,x0,x1))-X[:,1])*.62+.38,0,1))(np.where(X[:,0]>mid,2*mid-X[:,0],X[:,0]))
    if 'wide' in E: # towards its edge the picture turns back into the skin it was taken from, relief too, so nobody sees where it begins
        dr=np.array([min(cv2.pointPolygonTest(p_,(float(a),float(b)),True) for p_ in polys) for a,b in qp]).reshape(ph,pw,1); kr=sst(.0,.055,dr); D[py:py+ph,px:px+pw]=C0*(1-kr)+D[py:py+ph,px:px+pw]*kr; kn=np.maximum(1-kr,sst(.05,.12,dd_).reshape(ph,pw,1)); Nm[py:py+ph,px:px+pw,:2]=(np.array([128,128.])*(1-kn)+N0[...,:2]*kn).round().clip(0,255)
    # the eye joints sit in the middle of the balls
    for q_,(C3,rb) in info.items(): b_=f'eye_{q_}'; R.Jt[b_]=C3; R.R[b_]=R.R['head']; R.Jr[b_]=R.Jr['head']+R.R['head'].T@(C3-R.Jt['head'])
    return [np.concatenate(out[k_]) for k_ in ('V','N','UV','W','MD')]+[np.concatenate([T[keep]]+out['T']),np.concatenate([P[keep]]+out['P'])]
