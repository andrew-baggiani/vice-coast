import numpy as np, json, sys
from types import SimpleNamespace as NS
from sdf import *
# parts: 0 paint 1 glass 2 black trim 3 chrome 4 head lamp 5 tail lamp 6 interior 7 seat 8 grille 9 stripe/second colour 10 plate 11 amber 12 rubber 13 rim 14 disc 15 reverse 16 wood
def lerpz(z,pts):
    pts=sorted(pts);return np.interp(z,[a for a,_ in pts],[b for _,b in pts])
def smoothz(z,pts):
    c=catmull(sorted(pts),8,False);c=c[np.argsort(c[:,0])];return np.interp(z,c[:,0],c[:,1])
def shape(o): # the solids a body is made of, shared by the mesher below and by carart.py
    W=o['W'];wb=o['axles'];wr=o['wr'];prof=catmull(o['body'],7) if o.get('sm',1) else np.array(o['body']);gh=o.get('roof');gp=catmull(gh,6) if gh else None;extra=o.get('extra');zc=o.get('cab') # cab: inside of the cabin (z0,z1,floor)
    A=lambda p:np.concatenate([np.abs(p[:,:1]),p[:,1:]],1)
    def halfw(p):
        y,z=p[:,1],p[:,2];w=smoothz(z,o['plan']);yb=o.get('yb',.62)
        w=w-o.get('tuck',.30)*np.maximum(yb-y,0)**2*1.2-o.get('shoulder',.55)*np.maximum(y-yb,0)**2
        for zw in wb:w=w+o.get('haunch',.035)*np.exp(-((z-zw)/.42)**2)*np.exp(-((y-wr*1.5)/.30)**2)
        w=w-o.get('crease',.010)*np.exp(-((y-o.get('cy',.56))/.045)**2)
        return w
    def solid(p):
        q=A(p);d=poly(p[:,2],p[:,1],prof);d=smax(d,(q[:,0]-halfw(p))*.92,o.get('k',.09));return d
    def full(p):d=solid(p);return extra(p,A(p),d) if extra else d
    if gp is not None: # outline of the roof with its underside opened up, so the shell has no floor
        up=gp[:,1]>o['belt']-.02;k=next(i for i in range(len(gp)) if up[i] and not up[i-1]);U=np.roll(gp,-k,0)[np.roll(up,-k)];gx=np.concatenate([U,[[U[-1,0],U[-1,1]-.6],[U[0,0],U[0,1]-.6]]])
    def ghs(p,inner=0):
        q=A(p);d=poly(p[:,2],p[:,1],gx if inner else gp);y=p[:,1]-o['belt'];w=smoothz(p[:,2],o['gplan'])-o.get('tumble',.34)*np.maximum(y,0)-.12*np.maximum(y,0)**2
        return smax(d,(q[:,0]-w)*.94,o.get('gk',.07))
    def cavity(p):
        if not zc:return np.full(len(p),9.)
        return smax(rbox(p,(0,(zc[2]+o['belt']+.3)/2,(zc[0]+zc[1])/2),(W/2-.13,(o['belt']+.3-zc[2])/2,(zc[1]-zc[0])/2),.08),-9*np.ones(len(p)),.01)
    def win(p,pad=0): # below zero where there is a window: side view polygon with pillars, front and rear screens
        q=A(p);y,z=p[:,1],p[:,2];ins=poly(z,y,gp)
        w=smoothz(z,o['gplan'])-o.get('tumble',.34)*np.maximum(y-o['belt'],0)-.12*np.maximum(y-o['belt'],0)**2
        side=smax(ins+.052-pad,-(q[:,0]-(w-.10)),.02);side=smax(side,o['belt']+.030-pad-y,.02)
        for zp,wd in o.get('pillars',[]):side=smax(side,-(np.abs(z-zp-(y-o['belt'])*o.get('prake',0))-wd+pad),.02)
        lim=o.get('sidez',(-9,9));side=np.maximum(side,np.maximum(lim[0]-z,z-lim[1]))
        sc=smax(q[:,0]-(w-.075)-pad,o['belt']+.03-pad-y,.05);sc=smax(sc,y-(o['rooftop']-.055)-pad,.03)
        f=np.maximum(sc,o['zf']-z);r=np.maximum(sc,z-o['zr']) if o.get('zr') is not None else np.full(len(p),9.)
        return np.minimum(np.minimum(side,f),r)
    cut=lambda p,d:np.maximum(np.maximum(d,o['open'](p)) if o.get('open') else d,o['belt']-.05-p[:,1])
    hull=lambda p:np.minimum(full(p),cut(p,ghs(p))) if gp is not None else full(p) # what you see from outside
    body=lambda p:smax(full(p),-cavity(p),.02) # no openings for windows or wheels: the shader cuts those along exact outlines
    def house(p):return cut(p,np.maximum(ghs(p),-(ghs(p,1)+.045))) # roof and pillars, 45 mm thick, a part of their own so only they get windows
    return NS(A=A,solid=solid,full=full,ghs=ghs,win=win,cavity=cavity,hull=hull,body=body,house=house,prof=prof,gp=gp)
def march(f,p,dr,n=70,far=6.):
    """Walk the points p along dr until they touch f. Returns the points and which of them hit."""
    t=np.zeros(len(p));on=np.ones(len(p),bool)
    for _ in range(n):
        k=np.flatnonzero(on)
        if not len(k):break
        d=f(p[k]+dr*t[k,None]);t[k]+=np.clip(d,-.05,.6)*.85;on[k]=(np.abs(d)>4e-4)&(t[k]<far)
    return p+dr*np.minimum(t,far)[:,None],t<far
def liner(o,sh,hq): # wheel arches from the inside: a dark half pipe with a back wall. Its edge hides just behind the cut in the skin
    wr,tr=o['wr'],o['track'];n=26 if hq>=1 else 12;r=wr+.061;xi=tr-.17;V_,T_,N_,O_=[],[],[],[];c=0;W=o['W']
    for zw in o['axles']:
        a=np.linspace(-.9,np.pi+.9,n*2);y=wr+r*np.sin(a);z=zw+r*np.cos(a);P,ok=march(sh.full,np.stack([np.full(len(a),W/2+.3),y,z],1),np.array([-1.,0,0]),far=W/2-.2);ok&=(P[:,0]>xi+.03)&(y>.12);a,y,z,x=a[ok],y[ok],z[ok],P[ok,0]-.005;m=len(a)
        nr=np.stack([np.zeros(m),-np.sin(a),-np.cos(a)],1);v=np.concatenate([np.stack([x,y,z],1),np.stack([np.full(m,xi),y,z],1),np.stack([np.full(m,xi),y,z],1),[[xi,wr,zw]]]);nn=np.concatenate([nr,nr,np.tile([1.,0,0],(m+1,1))]);ao=np.concatenate([np.full(m,.6),np.full(m,.22),np.full(m+1,.16)])
        t=np.array([q for i in range(m-1) for q in((i,i+1,m+i),(i+1,m+i+1,m+i))]+[(2*m+i,2*m+i+1,3*m) for i in range(m-1)])
        for s in(1,-1):
            u=v.copy();w=nn.copy();u[:,0]*=s;w[:,0]*=s;f=np.cross(u[t[:,1]]-u[t[:,0]],u[t[:,2]]-u[t[:,0]]);b=(f*w[t[:,0]]).sum(1)<0;tt=np.where(b[:,None],t[:,::-1],t);V_.append(u);T_.append(tt+c);N_.append(w);O_.append(ao);c+=len(u)
    return np.concatenate(V_),np.concatenate(T_),np.concatenate(N_),np.concatenate(O_)
def car(o,hq=1):
    bag=Bag();W=o['W'];sh=shape(o);A=sh.A;res=o.get('res',.018);L0=min(sh.prof[:,0])-.1;L1=max(sh.prof[:,0])+.1;H=max(sh.prof[:,1].max(),sh.gp[:,1].max() if sh.gp is not None else 0)+.12
    lo=(-W/2-.12,.05,L0);hi=(W/2+.12,H,L1);T=(9000 if hq>=1 else 2700)
    seen=lambda p:np.minimum(sh.body(p),np.maximum(sh.house(p),-sh.win(p)-.02)) if sh.gp is not None else sh.body(p) # light gets in through the windows
    bag.add(mesh(sh.body,lo,hi,res,T,occ=seen,aor=.22,e=.004),0)
    if sh.gp is not None:
        bag.add(mesh(sh.house,(lo[0],o['belt']-.12,lo[2]),hi,res,3000 if hq>=1 else 1000,occ=seen,aor=.22,e=.004),17)
        keep=lambda c:(sh.win(c,.06)<0)&((o['open'](c)<.02) if o.get('open') else True)
        bag.add(mesh(lambda p:sh.ghs(p)+.012,(lo[0],o['belt']-.08,lo[2]),hi,.026,1500 if hq>=1 else 420,keep=keep,e=.004),1)
    bag.add(liner(o,sh,hq),2)
    # chrome and trim that stands proud of the body; lamps, grilles, seams and badges are painted on by carart.py
    X=W/2+.08;sk=o.get('skin') or sh.solid
    for part,vol,(z0,z1),(y0,y1),off in o['apps']:
        if part!=3 or hq<1:continue
        f=lambda p:smax(np.abs(sk(p)-off*.3)-off*.7-.004,vol(p,A(p)),.004);bag.add(mesh(f,(-X,y0,z0),(X,y1,z1),o.get('ares',.012),900,e=.003),part)
    for part,f,b0,b1,r,t in o.get('solids',[]):
        bag.add(mesh(lambda p:f(p,A(p)),b0,b1,r,max(t*(1 if hq>=1 else .3),100),occ=lambda p:np.minimum(f(p,A(p)),sh.body(p)),aor=.10,e=.003),part or 18) # 18: painted, but not covered by the detail sheet
    print(o['name'],hq,bag.c,sum(len(t) for t in bag.t),flush=True);return bag
def seat(x,z,y,part=7,s=1):
    def f(p,q):
        r=np.stack([(q[:,0]-x),p[:,1]-y,p[:,2]-z],-1);d=rbox(r,(0,.08,.03),(.24,.08,.25),.07);c=np.cos(.22);sn=np.sin(.22);b=np.stack([r[:,0],r[:,1]*c+(-r[:,2]-.20)*-sn*-1*1,(r[:,2]+.20)*c+r[:,1]*sn],-1)
        d=smin(d,rbox(b,(0,.38,0),(.23,.34,.07),.06),.05);d=smin(d,rbox(b,(0,.78,.01),(.12,.08,.05),.045),.02);return d+.006*np.cos(np.clip(r[:,0]*40,-9,9))*(np.abs(r[:,0])<.16)
    return (part,f,(-x-.3,y-.05,z-.6),(x+.3,y+1.0,z+.4),.022,1500)
def dash(z,y,w):return (6,lambda p,q:smin(rbox(p,(0,y,z),(w,.13,.16),.07),rbox(q,(.36,y+.10,z-.06),(.19,.06,.10),.05),.04),(-w-.1,y-.2,z-.3),(w+.1,y+.25,z+.25),.026,900)
def mirrors(z,y,x,part=0):return (part,lambda p,q:smin(ell(q,(x+.10,y+.045,z),(.105,.060,.055)),cap(q,(x-.05,y-.03,z+.03),(x+.04,y+.02,z),.018),.03),(-x-.25,y-.08,z-.1),(x+.25,y+.14,z+.12),.013,700)
def box2(cx,cy,hx,hy,r=.02):return lambda p,q:np.hypot(np.maximum(np.abs(q[:,0]-cx)-hx+r,0),np.maximum(np.abs(p[:,1]-cy)-hy+r,0))-r+np.minimum(np.maximum(np.abs(q[:,0]-cx)-hx+r,np.abs(p[:,1]-cy)-hy+r),0)
def tub(y,z0,z1,w,top):h=(top-y+.05)/2;return (6,lambda p,q:smax(rbox(p,(0,y-.05+h,(z0+z1)/2),(w,h,(z1-z0)/2),.06),-rbox(p,(0,y+.02+h,(z0+z1)/2),(w-.03,h+.03,(z1-z0)/2-.03),.05),.02),(-w-.05,y-.1,z0-.05),(w+.05,top+.05,z1+.05),.026,1100) # cabin lining, up to the window sills
S={}
S['marlin']=dict(name='marlin',W=1.98,axles=(1.32,-1.34),wr=.345,track=.86,belt=.90,rooftop=1.24,yb=.60,tuck=.5,shoulder=.75,haunch=.055,crease=.022,cy=.50,k=.10,
 body=[(2.24,.42),(2.20,.55),(1.95,.66),(1.40,.80),(.85,.89),(.55,.915),(0,.90),(-.75,.92),(-1.2,.965),(-1.75,.97),(-2.14,.93),(-2.24,.80),(-2.20,.55),(-2.08,.30),(-1.6,.20),(0,.18),(1.6,.18),(2.1,.22),(2.25,.30)],
 plan=[(2.26,.66),(2.0,.86),(1.4,.93),(.4,.905),(-.4,.915),(-1.3,.975),(-1.9,.93),(-2.26,.80)],
 roof=[(1.02,.86),(.30,1.235),(.10,1.255),(-.1,1.22),(-.4,.86)],gplan=[(1.1,.72),(.6,.80),(0,.80),(-.5,.78)],tumble=.28,zf=.22,sidez=(8,9),open=lambda p:np.maximum(.20-p[:,2],0-(p[:,1]-.8))+.0,
 cab=(-1.02,.62,.42),
 apps=[(4,lambda p,q:poly(q[:,0],p[:,1],[(.42,.545),(.84,.62),(.90,.70),(.80,.70),(.44,.60)]),(1.5,2.3),(.45,.78),.010),(8,lambda p,q:box2(0,.36,.52,.075,.05)(p,q),(1.9,2.35),(.24,.48),.012),(8,lambda p,q:poly(q[:,0],p[:,1],[(.58,.27),(.84,.31),(.80,.46),(.64,.40)]),(1.7,2.35),(.2,.5),.012),
  (5,lambda p,q:box2(0,.80,.84,.022,.02)(p,q),(-2.4,-1.8),(.74,.86),.014),(2,lambda p,q:box2(0,.40,.60,.12,.04)(p,q),(-2.4,-1.9),(.25,.55),.012),(10,lambda p,q:box2(0,.60,.17,.055,.01)(p,q),(-2.4,-2.0),(.5,.7),.012),(2,lambda p,q:poly(p[:,2],p[:,1],[(-.62,.50),(-.92,.74),(-.98,.72),(-.90,.46)]),(-1.1,-.5),(.4,.8),.008),(3,lambda p,q:np.maximum(np.abs(p[:,1]-.70)-.012,np.abs(p[:,2]+.42)-.085),(-.6,-.3),(.65,.75),.012),(11,lambda p,q:box2(.86,.60,.05,.018,.01)(p,q),(1.2,2.2),(.55,.65),.012)],
 solids=[seat(.38,-.42,.40),dash(.52,.80,.74),mirrors(.55,.93,.86),tub(.36,-1.0,.62,.80,.93),
  (3,lambda p,q:np.minimum(smax(np.hypot(q[:,0]-.42,p[:,1]-.33)-.058,np.abs(p[:,2]+2.17)-.07,.01),9),(-.5,.25,-2.3),(.5,.42,-2.05),.012,500),
  (0,lambda p,q:smin(ell(q,(.38,.97,-1.18),(.20,.13,.34)),ell(p,(0,.90,-1.2),(.6,.08,.3)),.05),(-.7,.8,-1.6),(.7,1.15,-.8),.02,900),
  (2,lambda p,q:np.minimum(rbox(p,(0,1.10,-2.02),(.80,.016,.13),.014),cap(q,(.5,.92,-1.95),(.5,1.10,-2.0),.022)),(-.85,.85,-2.2),(.85,1.15,-1.85),.013,900)],
 lines=[([(.56,.86),(.58,.6),(.50,.32)],.012),([(-.60,.88),(-.62,.6),(-.50,.32)],.012),([(.50,.31),(0,.30),(-.50,.31)],.010)])
def scoop(p,q,d):return smin(d,rbox(p,(0,.985,1.05),(.24,.05,.38),.05),.04)
S['brawler']=dict(name='brawler',W=1.96,axles=(1.42,-1.38),wr=.355,track=.85,belt=.95,rooftop=1.36,yb=.68,tuck=.35,shoulder=.5,haunch=.045,crease=.018,cy=.62,k=.07,extra=scoop,skin=None,
 body=[(2.36,.48),(2.40,.72),(2.33,.88),(1.6,.945),(.8,.965),(0,.955),(-.7,.965),(-1.2,1.02),(-1.9,1.03),(-2.34,1.02),(-2.38,.85),(-2.32,.50),(-2.1,.32),(0,.24),(2.1,.28)],
 plan=[(2.42,.84),(2.1,.91),(1.4,.935),(.2,.905),(-.6,.91),(-1.35,.955),(-2.0,.92),(-2.40,.86)],
 roof=[(.92,.90),(.22,1.32),(-.2,1.375),(-.75,1.345),(-1.75,1.0),(-1.7,.90),(-.4,.88)],gplan=[(1,.76),(.3,.78),(-.6,.78),(-1.8,.72)],tumble=.38,zf=.30,zr=-.98,pillars=[(-.42,.03)],prake=-.3,cab=(-1.2,.72,.45),
 apps=[(8,lambda p,q:box2(0,.70,.80,.095,.05)(p,q),(2.1,2.5),(.55,.85),.008),(4,lambda p,q:np.hypot(q[:,0]-.68,p[:,1]-.70)-.078,(2.1,2.5),(.58,.82),.022),(4,lambda p,q:np.hypot(q[:,0]-.48,p[:,1]-.70)-.062,(2.1,2.5),(.58,.82),.022),(5,lambda p,q:np.maximum(box2(.55,.80,.28,.058,.02)(p,q),.012-np.abs((q[:,0]-.27)%.186-.093)),(-2.5,-2.1),(.70,.9),.014),
  (10,lambda p,q:box2(0,.62,.17,.055,.01)(p,q),(-2.5,-2.2),(.5,.7),.014),(9,lambda p,q:np.abs(q[:,0]-.17)-.10,(-2.45,2.45),(.5,1.2),.006),(3,lambda p,q:np.maximum(np.abs(p[:,1]-.79)-.012,np.abs(p[:,2]+.36)-.08),(-.5,-.2),(.7,.85),.016),(11,lambda p,q:np.maximum(np.abs(p[:,1]-.70)-.022,np.abs(p[:,2]-2.12)-.06),(2,2.25),(.6,.8),.012)],
 solids=[(3,lambda p,q:smax(np.abs(rbox(p,(0,.50,0),(.93,.055,2.44),.05)+0)-.02,2.18-np.abs(p[:,2]),.02),(-1,.4,-2.5),(1,.6,2.5),.022,1800),seat(.37,-.35,.42),dash(.58,.86,.72),mirrors(.62,.98,.86,3),tub(.4,-1.18,.70,.80,.97),(3,lambda p,q:smax(np.hypot(q[:,0]-.6,p[:,1]-.32)-.045,np.abs(p[:,2]+2.33)-.09,.01),(-.7,.25,-2.45),(.7,.4,-2.2),.012,400),
  (0,lambda p,q:smin(rbox(p,(0,1.10,-2.18),(.84,.02,.12),.018),smax(rbox(p,(0,1.06,-2.18),(.84,.05,.08),.02),.74-q[:,0],.01),.02),(-.9,.98,-2.35),(.9,1.16,-2.0),.014,700)],
 lines=[([(.70,.93),(.72,.6),(.66,.32)],.013),([(-.66,.93),(-.70,.6),(-.60,.32)],.013),([(.66,.31),(0,.30),(-.60,.31)],.010)])
S['calypso']=dict(name='calypso',W=1.86,axles=(1.40,-1.38),wr=.335,track=.81,belt=.95,rooftop=1.44,yb=.62,tuck=.35,shoulder=.45,haunch=.022,crease=.014,cy=.70,k=.10,
 body=[(2.32,.45),(2.33,.62),(2.18,.77),(1.6,.89),(1.0,.965),(0,.97),(-1.0,.985),(-1.9,1.03),(-2.28,1.02),(-2.36,.88),(-2.30,.5),(-2.1,.28),(0,.21),(2.1,.22)],
 plan=[(2.36,.72),(2.05,.86),(1.4,.90),(0,.90),(-1.4,.90),(-2.0,.88),(-2.38,.77)],
 roof=[(1.25,.90),(.42,1.385),(-.1,1.455),(-.75,1.425),(-1.72,1.03),(-1.7,.9),(-.2,.88)],gplan=[(1.3,.74),(.4,.77),(-.6,.77),(-1.8,.70)],tumble=.32,zf=.52,zr=-1.12,pillars=[(-.30,.030)],cab=(-1.35,.90,.42),
 apps=[(4,lambda p,q:poly(q[:,0],p[:,1],[(.44,.64),(.76,.66),(.88,.76),(.80,.77),(.46,.71)]),(1.6,2.45),(.6,.82),.010),(8,lambda p,q:poly(q[:,0],p[:,1],[(-.1,.50),(.42,.52),(.36,.70),(-.1,.72)]),(2.0,2.45),(.45,.75),.010),(8,lambda p,q:box2(0,.34,.62,.06,.03)(p,q),(2.0,2.45),(.25,.42),.012),
  (5,lambda p,q:poly(q[:,0],p[:,1],[(.36,.88),(.86,.84),(.86,.94),(.40,.95)]),(-2.45,-1.8),(.78,1.0),.010),(15,lambda p,q:box2(.44,.80,.07,.02,.01)(p,q),(-2.45,-2.1),(.75,.85),.010),(10,lambda p,q:box2(0,.78,.17,.055,.01)(p,q),(-2.45,-2.1),(.7,.86),.014),(3,lambda p,q:np.minimum(np.maximum(np.abs(p[:,1]-.80)-.012,np.abs(p[:,2]+.12)-.08),np.maximum(np.abs(p[:,1]-.81)-.012,np.abs(p[:,2]+1.08)-.08)),(-1.3,.1),(.75,.86),.016),(2,lambda p,q:np.abs(p[:,1]-.27)-.05,(-1.0,1.0),(.2,.34),.010),(11,lambda p,q:np.maximum(np.abs(p[:,1]-.70)-.016,np.abs(p[:,2]-2.0)-.05),(1.9,2.1),(.65,.75),.010)],
 solids=[seat(.36,-.02,.40),seat(.36,-.98,.42),dash(.80,.84,.72),mirrors(.78,.99,.84),tub(.38,-1.32,.88,.78,.97)],
 lines=[([(.86,.93),(.92,.6),(.84,.32)],.012),([(-.32,.95),(-.34,.6),(-.33,.30)],.012),([(-1.32,.95),(-1.20,.72),(-.98,.45),(-.96,.31)],.012),([(.84,.31),(0,.30),(-.96,.31)],.010)])
def bed(p,q,d):return smax(d,-rbox(p,(0,1.05,-1.69),(.76,.40,.82),.05),.02)
S['gator']=dict(name='gator',W=2.04,axles=(1.62,-1.62),wr=.42,track=.87,belt=1.18,rooftop=1.80,yb=.80,tuck=.2,shoulder=.25,haunch=.055,crease=.012,cy=.92,k=.07,extra=bed,
 body=[(2.62,.55),(2.66,.95),(2.55,1.10),(1.9,1.17),(1.1,1.20),(0,1.20),(-.8,1.20),(-1.5,1.21),(-2.62,1.21),(-2.66,1.0),(-2.64,.55),(-2.3,.42),(0,.40),(2.3,.42)],
 plan=[(2.68,.88),(2.4,.96),(1.6,.97),(0,.95),(-1.6,.97),(-2.68,.94)],
 roof=[(1.28,1.12),(.62,1.72),(.2,1.81),(-.5,1.80),(-.76,1.70),(-.84,1.12)],gplan=[(1.4,.82),(.4,.84),(-1,.84)],tumble=.24,zf=.70,zr=-.72,pillars=[(-.12,.035)],cab=(-.74,1.0,.62),
 apps=[(8,lambda p,q:box2(0,.90,.60,.15,.04)(p,q),(2.3,2.8),(.7,1.1),.010),(4,lambda p,q:box2(.78,.93,.12,.11,.03)(p,q),(2.2,2.8),(.75,1.1),.016),(5,lambda p,q:box2(.88,.96,.07,.15,.02)(p,q),(-2.8,-2.4),(.75,1.15),.014),(10,lambda p,q:box2(0,.72,.17,.055,.01)(p,q),(-2.8,-2.4),(.6,.8),.016),(3,lambda p,q:np.minimum(np.maximum(np.abs(p[:,1]-1.0)-.014,np.abs(p[:,2]-.02)-.09),np.maximum(np.abs(p[:,1]-1.0)-.014,np.abs(p[:,2]+.62)-.08)),(-.8,.2),(.95,1.05),.018),(2,lambda p,q:np.minimum(np.abs(np.hypot(p[:,2]-1.62,p[:,1]-.42)-.52)-.045,np.abs(np.hypot(p[:,2]+1.62,p[:,1]-.42)-.52)-.045),(-2.25,2.25),(.40,1.0),.022),(9,lambda p,q:np.abs(p[:,1]-.60)-.05,(-2.7,2.7),(.45,.75),.016)],
 solids=[(3,lambda p,q:smax(rbox(p,(0,.58,0),(.99,.10,2.76),.06),2.50-np.abs(p[:,2]),.02),(-1.1,.45,-2.85),(1.1,.7,2.85),.028,1300),seat(.40,.05,.62),dash(.92,1.08,.78),mirrors(.92,1.24,.92,2),tub(.60,-.72,.98,.84,1.20),(2,lambda p,q:np.minimum(cap(q,(.72,1.18,-.98),(.66,1.86,-.94),.035),cap(p,(-.66,1.86,-.94),(.66,1.86,-.94),.035)),(-.8,1.15,-1.1),(.8,1.95,-.85),.018,900),(4,lambda p,q:np.minimum(ell(q,(.22,1.93,-.93),(.085,.07,.05)),ell(q,(.50,1.92,-.93),(.085,.07,.05))),(-.65,1.8,-1),(.65,2.05,-.85),.014,600)],
 lines=[([(1.04,1.17),(1.08,.8),(1.0,.46)],.014),([(-.12,1.17),(-.12,.8),(-.12,.45)],.014),([(-.82,1.17),(-.82,.8),(-.82,.45)],.016)])
S['manatee']=dict(name='manatee',W=2.0,axles=(1.46,-1.46),wr=.40,track=.86,belt=1.12,rooftop=1.80,yb=.75,tuck=.22,shoulder=.28,haunch=.035,crease=.012,cy=.84,k=.09,
 body=[(2.38,.50),(2.42,.86),(2.25,1.02),(1.6,1.10),(1.0,1.14),(0,1.14),(-1.6,1.15),(-2.34,1.14),(-2.40,.9),(-2.36,.5),(-2.1,.36),(0,.32),(2.1,.34)],
 plan=[(2.44,.82),(2.1,.93),(1.4,.96),(0,.94),(-1.4,.955),(-2.42,.88)],
 roof=[(1.38,1.05),(.66,1.70),(.1,1.81),(-1.2,1.80),(-2.02,1.70),(-2.34,1.12),(-2.3,1.02)],gplan=[(1.5,.80),(.4,.83),(-1.4,.82),(-2.4,.76)],tumble=.24,zf=.72,zr=-2.05,pillars=[(-.12,.03),(-1.12,.035)],cab=(-2.1,1.0,.50),
 apps=[(8,lambda p,q:box2(0,.80,.46,.12,.05)(p,q),(2.1,2.6),(.6,1.),.010),(4,lambda p,q:poly(q[:,0],p[:,1],[(.52,.82),(.90,.85),(.92,.93),(.52,.91)]),(1.8,2.6),(.75,1.),.012),(5,lambda p,q:np.minimum(box2(.86,1.0,.09,.12,.03)(p,q),box2(0,1.0,.8,.015,.01)(p,q)),(-2.55,-2.0),(.85,1.15),.012),(10,lambda p,q:box2(0,.80,.17,.055,.01)(p,q),(-2.55,-2.1),(.7,.9),.014),(3,lambda p,q:np.minimum(np.maximum(np.abs(p[:,1]-.97)-.013,np.abs(p[:,2]-.04)-.08),np.maximum(np.abs(p[:,1]-.97)-.013,np.abs(p[:,2]+.98)-.08)),(-1.2,.2),(.9,1.),.016),(2,lambda p,q:np.abs(p[:,1]-.40)-.09,(-2.4,2.45),(.3,.5),.010)],
 solids=[seat(.38,.10,.52),seat(.38,-.95,.54),dash(.92,1.0,.76),mirrors(.92,1.18,.90),tub(.48,-2.0,.98,.84,1.14),(3,lambda p,q:cap(q,(.66,1.845,.3),(.64,1.835,-1.8),.022),(-.75,1.75,-1.95),(.75,1.95,.45),.016,700)],
 lines=[([(1.0,1.10),(1.06,.75),(.96,.42)],.013),([(-.12,1.12),(-.12,.75),(-.12,.40)],.013),([(-1.18,1.12),(-1.06,.8),(-.94,.5),(-.93,.40)],.013)])
def wheel(R,w,style,hq):
    b=Bag();rr=R*.70 if style!=3 else R*.60
    tire=lambda p:smax(smax(np.hypot(p[:,1],p[:,2])-R+.006*(np.cos(np.arctan2(p[:,1],p[:,2])*44)>.55)*(np.abs(p[:,0])>w*.22),np.abs(p[:,0])-w/2,.05),rr-np.hypot(p[:,1],p[:,2]),.01)
    b.add(mesh(tire,(-w/2-.03,-R-.03,-R-.03),(w/2+.03,R+.03,R+.03),.012,2600*hq),12)
    n={1:5,2:10,3:6}[style]
    def rim(p):
        r=np.hypot(p[:,1],p[:,2]);a=np.arctan2(p[:,1],p[:,2]);s=(a%(2*np.pi/n))-np.pi/n;d=smax(np.abs(r-rr+.012)-.016,np.abs(p[:,0])-w/2+.006,.006)
        face=w/2-.028-.05*np.clip(1-r/rr,0,1)*0-.02*np.cos(np.clip(r/rr,0,1)*3)
        sp=smax(np.abs(np.sin(s)*r)-({1:.036,2:.014,3:.045}[style]*(1.25-.5*r/rr)),np.abs(p[:,0]-face)-.018,.012);sp=smax(sp,r-rr,.01)
        hub=smax(r-.062,np.abs(p[:,0]-face)-.026,.012);return np.minimum(d,smin(sp,hub,.02))
    b.add(mesh(rim,(-w/2-.02,-rr-.02,-rr-.02),(w/2+.02,rr+.02,rr+.02),.009,4200*hq,occ=rim,aor=.05),13)
    disc=lambda p:smax(np.hypot(p[:,1],p[:,2])-rr*.80,np.abs(p[:,0]+.0)-.012,.004);b.add(mesh(disc,(-.03,-rr,-rr),(.03,rr,rr),.012,300*hq),14)
    cal=lambda p:smax(smax(np.abs(np.hypot(p[:,1],p[:,2])-rr*.66)-.045,np.abs(p[:,0])-.035,.01),.05-p[:,2]+np.abs(p[:,1])*.6,.01);
    print('wheel',style,b.c);return b
def moto():
    b=Bag();P=[]
    def add(part,f,lo,hi,r,t):b.add(mesh(f,lo,hi,r,t,occ=lambda p:np.minimum(f(p),tank(p)),aor=.08,e=.003),part)
    A=lambda p:np.concatenate([np.abs(p[:,:1]),p[:,1:]],1)
    tank=lambda p:smin(smin(ell(p,(0,.86,.16),(.145,.135,.30)),ell(p,(0,.80,.36),(.12,.12,.16)),.08),ell(p,(0,.80,-.72),(.10,.075,.24)),.03)
    add(0,tank,(-.2,.6,-1.05),(.2,1.05,.6),.012,3500)
    add(7,lambda p:smin(rbox(p,(0,.835,-.30),(.125,.045,.26),.05),ell(p,(0,.88,-.56),(.10,.045,.12)),.05),(-.2,.7,-.75),(.2,1.0,.05),.013,1400)
    add(2,lambda p:np.minimum.reduce([rbox(p,(0,.50,.05),(.14,.17,.22),.06)+.006*np.sin(p[:,1]*110),smin(cap(p,(0,.86,.52),(0,.42,.32),.035),cap(p,(0,.80,.40),(0,.62,-.42),.035),.04),cap(A(p),(.11,.44,-.15),(.12,.345,-.68),.028),cap(A(p),(.05,.62,-.42),(.05,.72,-.85),.022)]),(-.22,.25,-1.0),(.22,.95,.65),.014,4200)
    add(3,lambda p:np.minimum.reduce([cap(A(p),(.095,.92,.52),(.095,.345,.72),.024),cap(A(p),(.06,1.02,.46),(.34,1.05,.36),.014),cap(p,(.16,.33,.15),(.17,.40,-.85),.042),cap(p,(.10,.55,.26),(.16,.33,.15),.030)]),(-.42,.25,-.95),(.42,1.12,.8),.013,3200)
    add(12,lambda p:cap(A(p),(.27,1.045,.385),(.39,1.055,.345),.021),(-.45,1.0,.3),(.45,1.1,.45),.011,500)
    add(4,lambda p:smax(sph(p,(0,.90,.60),.095),.63-p[:,2],.01),(-.12,.78,.55),(.12,1.02,.72),.011,500);add(2,lambda p:smax(sph(p,(0,.90,.58),.105),p[:,2]-.635,.01),(-.15,.75,.44),(.15,1.05,.68),.013,600)
    add(5,lambda p:rbox(p,(0,.80,-.95),(.06,.028,.03),.015),(-.1,.74,-1.0),(.1,.86,-.88),.010,200)
    add(0,lambda p:smax(np.abs(np.hypot(p[:,1]-.345,p[:,2]-.72)-.385)-.010,np.maximum(np.abs(p[:,0])-.075,.50-p[:,1]),.01),(-.1,.45,.3),(.1,.8,1.15),.011,900)
    print('moto',b.c);return b
def boat():
    b=Bag();A=lambda p:np.concatenate([np.abs(p[:,:1]),p[:,1:]],1)
    def hull(p):
        q=A(p);z=p[:,2];w=np.interp(z,[-3.2,-1,1,2.4,3.4,4.0],[1.16,1.24,1.2,.92,.45,.03]);sheer=.92+.05*np.clip(z,0,9)**1.3;keel=np.interp(z,[-3.2,1.5,3.2,4.0],[-.35,-.35,-.05,.65]);y=p[:,1]
        t=np.clip((y-keel)/(sheer-keel),0,1);ww=w*(t**.45);d=smax(smax((q[:,0]-ww)*.8,y-sheer,.06),keel-y,.05);d=smax(d,-3.15-z,.06)
        c=rbox(p,(0,1.0,-1.15),(.92,.62,1.75),.12);return smax(d,-c,.05)
    ok=lambda p:hull(p)
    b.add(mesh(hull,(-1.4,-.5,-3.4),(1.4,1.5,4.2),.034,9000,occ=ok,aor=.3,e=.006),0)
    ap=lambda f,part,lo,hi,r,t:b.add(mesh(f,lo,hi,r,t,occ=lambda p:np.minimum(f(p),hull(p)),aor=.15,e=.004),part)
    ap(lambda p:smax(np.abs(hull(p)+.012)-.028,np.abs(p[:,1]-.50-.05*np.clip(p[:,2],0,9)**1.3*.7)-.075,.004),9,(-1.4,.2,-3.4),(1.4,1.3,4.2),.028,3500)
    ap(lambda p:smax(rbox(p,(0,.36,-1.15),(.94,.03,1.75),.02),-9*np.ones(len(p)),.01),16,(-1,.3,-3),(1,.45,.7),.03,500)
    ap(lambda p:np.minimum.reduce([rbox(A(p),(.45,.62,-.9),(.27,.16,.26),.08),smax(rbox(p,(0,.62,-2.35),(.85,.18,.30),.08),-9*np.ones(len(p)),.01),rbox(A(p),(.45,.98,-1.18),(.27,.26,.06),.05),rbox(p,(0,.96,-2.66),(.85,.22,.06),.05)]),7,(-1,.35,-3),(1,1.35,-.5),.026,3000)
    ap(lambda p:rbox(p,(0,.80,.12),(.86,.30,.22),.10),6,(-1,.4,-.2),(1,1.2,.45),.03,1200)
    def ws(p):
        q=A(p);return smax(smax(np.abs(p[:,2]-.62+.55*(p[:,1]-1.0)+.35*q[:,0]**2)-.030,np.abs(p[:,1]-1.24)-.22,.01),q[:,0]-1.0+.3*(p[:,1]-1.0),.01)
    ap(ws,1,(-1.1,.95,-.2),(1.1,1.55,.9),.024,1100)
    ap(lambda p:np.minimum(np.minimum(cap(A(p),(.95,1.02,.9),(.30,1.42,3.1),.018),cap(A(p),(.62,.95,2.0),(.62,1.24,2.0),.014)),rbox(p,(0,.55,-3.42),(.26,.38,.24),.10)),3,(-1.2,.1,-3.75),(1.2,1.55,3.4),.024,3000)
    ap(lambda p:ell(A(p),(.55,.80,2.95),(.05,.035,.09)),4,(-.7,.7,2.8),(.7,.9,3.1),.012,300)
    print('boat',b.c);return b
if __name__=='__main__':
    out={}
    for k,o in S.items():
        if o.get('extra') and not o.get('skin'):o.pop('skin',None)
        b=car(o);out[k]=dict(m=pack(b),axles=o['axles'],wr=o['wr'],track=o['track'],W=o['W'],cab=[*o['cab'],o['W']/2-.12],L=[float(b.out()[0][:,2].min()),float(b.out()[0][:,2].max())],H=float(b.out()[0][:,1].max()))
        o2=dict(o);o2['res']=.03;out[k]['lod']=pack(car(o2,.27))
    out['wheels']=[pack(wheel(1.0*.35,.25,s,1)) for s in(1,2,3)];out['wheelLod']=pack(wheel(.35,.25,1,.16))
    out['moto']=dict(m=pack(moto()));out['boat']=dict(m=pack(boat()))
    s=json.dumps(out,separators=(',',':'));open(sys.argv[1] if len(sys.argv)>1 else '../site/js/autos.js','w').write('export default '+s);print(len(s)/1e6,'MB')
