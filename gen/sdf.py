import numpy as np, base64, json
from skimage.measure import marching_cubes
import fast_simplification as fs
V=lambda *a:np.array(a,float)
def ln(p):return np.sqrt((p*p).sum(-1))
def ell(p,c,r):
    r=V(*r);q=p-V(*c);k0=ln(q/r);k1=ln(q/(r*r));return k0*(k0-1)/np.maximum(k1,1e-6)
def sph(p,c,r):return ln(p-V(*c))-r
def cap(p,a,b,ra,rb=None):
    rb=ra if rb is None else rb;a=V(*a);b=V(*b);ba=b-a
    h=np.clip(((p-a)@ba)/(ba@ba),0,1);return ln(p-a-h[:,None]*ba)-(ra+(rb-ra)*h)
def rbox(p,c,b,r):
    q=np.abs(p-V(*c))-V(*b)+r;return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def torus(p,c,R,r,ax=1,sq=None):
    q=p-V(*c)
    if sq is not None:q=q/V(*sq)
    o=[i for i in range(3) if i!=ax];return np.hypot(np.hypot(q[:,o[0]],q[:,o[1]])-R,q[:,ax])-r
def smin(a,b,k):
    h=np.maximum(k-np.abs(a-b),0)/k;return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k):return -smin(-a,-b,k)
def _poly(px,py,pts):
    pts=np.array(pts,float);n=len(pts);d=np.full(px.shape,1e9);s=np.ones(px.shape)
    for i in range(n):
        a=pts[i];b=pts[i-1];e=b-a;wx=px-a[0];wy=py-a[1]
        t=np.clip((wx*e[0]+wy*e[1])/(e@e+1e-12),0,1);bx=wx-e[0]*t;by=wy-e[1]*t
        d=np.minimum(d,bx*bx+by*by)
        c1=py>=a[1];c2=py<b[1];c3=e[0]*wy>e[1]*wx
        f=(c1&c2&c3)|(~c1&~c2&~c3);s=np.where(f,-s,s)
    return s*np.sqrt(d)
try: # the same thing compiled, about forty times quicker
    import numba
    @numba.njit(parallel=True,fastmath=True,cache=True)
    def _fast(px,py,P,sign):
        n=len(P);o=np.empty(len(px))
        for k in numba.prange(len(px)):
            x=px[k];y=py[k];d=1e18;s=1.
            for i in range(n):
                if i==0 and not sign:continue
                ax=P[i,0];ay=P[i,1];bx=P[i-1,0];by=P[i-1,1];ex=bx-ax;ey=by-ay;wx=x-ax;wy=y-ay;t=(wx*ex+wy*ey)/(ex*ex+ey*ey+1e-12);t=0. if t<0. else 1. if t>1. else t;qx=wx-ex*t;qy=wy-ey*t;q=qx*qx+qy*qy
                if q<d:d=q
                c1=y>=ay;c2=y<by;c3=ex*wy>ey*wx
                if (c1 and c2 and c3) or (not c1 and not c2 and not c3):s=-s
            o[k]=(s if sign else 1.)*np.sqrt(d)
        return o
    def poly(px,py,pts):px,py=np.broadcast_arrays(px,py);return _fast(np.ascontiguousarray(px,float).ravel(),np.ascontiguousarray(py,float).ravel(),np.array(pts,float),True).reshape(px.shape)
    def pline(px,py,pts):px,py=np.broadcast_arrays(px,py);return _fast(np.ascontiguousarray(px,float).ravel(),np.ascontiguousarray(py,float).ravel(),np.array(pts,float),False).reshape(px.shape) # distance to an open line
except ImportError:
    poly=_poly
    def pline(px,py,pts):
        P=np.array(pts,float);d=np.full(np.shape(px),1e9)
        for a,b in zip(P[:-1],P[1:]):
            e=b-a;t=np.clip(((px-a[0])*e[0]+(py-a[1])*e[1])/(e@e+1e-12),0,1);d=np.minimum(d,np.hypot(px-a[0]-e[0]*t,py-a[1]-e[1]*t))
        return d
def catmull(pts,n=6,closed=True):
    P=np.array(pts,float);N=len(P);o=[]
    for i in range(N if closed else N-1):
        g=lambda k:P[k%N] if closed else P[min(max(k,0),N-1)]
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.linspace(0,1,n,endpoint=False):
            o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o)
def ev(f,p,ch=400000):
    return np.concatenate([f(p[i:i+ch]) for i in range(0,len(p),ch)])
def grad(f,p,e=.002):
    g=np.stack([ev(f,p+V(*(e*(i==k) for i in range(3))))-ev(f,p-V(*(e*(i==k) for i in range(3)))) for k in range(3)],-1)
    return g/np.maximum(ln(g)[:,None],1e-9)
def mesh(f,lo,hi,res,tris,keep=None,occ=None,aor=.12,e=.002):
    lo=V(*lo);hi=V(*hi);n=np.ceil((hi-lo)/res).astype(int)+1
    ax=[lo[i]+np.arange(n[i])*res for i in range(3)]
    G=np.stack(np.meshgrid(*ax,indexing='ij'),-1).reshape(-1,3)
    d=ev(f,G).reshape(n)
    v,t,_,_=marching_cubes(d,0,spacing=(res,)*3);v=v+lo
    t=t[:,::-1]
    if keep is not None:
        k=keep(v[t].mean(1));t=t[k];u,t2=np.unique(t,return_inverse=True);v=v[u];t=t2.reshape(-1,3)
    if len(t)>tris:
        v,t=fs.simplify(v.astype(np.float32),t.astype(np.int32),target_count=int(tris),agg=5)
    v=v.astype(float);N=grad(f,v,e)
    # fix winding
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);s=(fn*N[t].mean(1)).sum(-1)
    if s.sum()<0:t=t[:,::-1]
    ao=np.ones(len(v))
    if occ is not None:
        a=np.zeros(len(v))
        for i in range(1,6):
            h=aor*i/5;a+=np.clip((h-ev(occ,v+N*h))/h,0,1.2)*(.5**(i*.5))
        ao=np.clip(1-a*.62,.18,1)
    return v,t,N,ao
class Bag:
    def __init__(s):s.v=[];s.t=[];s.n=[];s.a=[];s.p=[];s.c=0
    def add(s,m,part):
        v,t,N,ao=m;s.v.append(v);s.t.append(t+s.c);s.n.append(N);s.a.append(ao);s.p.append(np.full(len(v),part));s.c+=len(v)
    def out(s):return [np.concatenate(x) for x in (s.v,s.t,s.n,s.a,s.p)]
def b64(a):return base64.b64encode(a.tobytes()).decode()
def pack(bag,skin=None):
    v,t,n,a,p=bag.out() if isinstance(bag,Bag) else bag
    lo=v.min(0);hi=v.max(0);q=np.round((v-lo)/(hi-lo)*65535).astype('<u2')
    o=dict(lo=lo.round(5).tolist(),hi=hi.round(5).tolist(),n=len(v),pos=b64(q),nor=b64(np.round(n*127).astype('i1')),ao=b64(np.round(a*255).astype('u1')),part=b64(p.astype('u1')),idx=b64(t.astype('<u2' if len(v)<65536 else '<u4')))
    if skin is not None:o['si']=b64(skin[0].astype('u1'));o['sw']=b64(skin[1].astype('u1'))
    return o
