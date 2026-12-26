import numpy as np, json, sys
from sdf import *
# parts: 0 skin 1 tee 2 overshirt 3 pants 4 shoe 5 sole 6 hair 7 metal 8 eyewhite 9 pupil 10 lip 11 mouth 12 teeth 13 strap/lace 14 iris 15 lens
B=['hips','spine','chest','neck','head','uarmL','farmL','handL','uarmR','farmR','handR','thighL','shinL','footL','thighR','shinR','footR','hemF','hemB']
PAR=[-1,0,1,2,3,2,5,6,2,8,9,0,11,12,0,14,15,2,2]
def joints(o):
    sh=o['sh'];hp=o['hp']
    J=dict(hips=(0,.93,0),spine=(0,1.03,0),chest=(0,1.17,0),neck=(0,1.405,-.005),head=(0,1.485,.0),
     uarmL=(sh,1.345,-.01),farmL=(sh+.165,1.15,-.012),handL=(sh+.31,.965,.01),
     thighL=(hp,.88,0),shinL=(hp+.012,.485,.008),footL=(hp+.018,.095,-.015),hemF=(0,1.12,.12),hemB=(0,1.12,-.1))
    for k in ['uarm','farm','hand','thigh','shin','foot']:x,y,z=J[k+'L'];J[k+'R']=(-x,y,z)
    return J
def person(o,hq):
    if o.get('slv',.72)<.05:o['slv']=.05
    J=joints(o);bag=Bag();sh=o['sh'];hp=o['hp'];w=o.get('w',1);bel=o.get('belly',0);fem=o.get('fem',0)
    A=lambda p:np.concatenate([np.abs(p[:,:1]),p[:,1:]],1) # mirror
    # ---- head
    def head(p):
        q=A(p)
        d=ell(p,(0,1.672,-.012),(.146,.158,.158))
        d=smin(d,ell(p,(0,1.575,.032),(.108-.012*fem,.098,.104)),.09)
        d=smin(d,ell(p,(0,1.505,.082),(.047-.008*fem,.034,.038)),.05) # chin
        d=smin(d,ell(q,(.074,1.590,.092),(.044,.040,.040)),.05) # cheek
        d=smin(d,ell(p,(0,1.553,.112),(.062,.036,.040)),.045) # muzzle
        d=smin(d,cap(q,(.022,1.722,.132),(.088,1.728,.096),.019-.005*fem,.014),.035) # brow ridge
        d=smax(d,-ell(q,(.061,1.664,.152),(.047,.043,.036)),.028) # sockets
        d=smin(d,cap(p,(0,1.690,.133),(0,1.622,.172),.014,.021),.03) # bridge
        d=smin(d,ell(p,(0,1.613,.176),(.031-.006*fem,.026-.004*fem,.030)),.018)
        d=smin(d,ell(q,(.026-.004*fem,1.608,.155),(.018,.017,.022)),.014)
        d=smax(d,-ell(q,(.013,1.594,.170),(.0075,.007,.011)),.006)
        e=ell(q,(.152,1.632,-.012),(.022,.050,.034));e=smax(e,-ell(q,(.176,1.636,-.004),(.018,.032,.020)),.012)
        d=smin(d,e,.018)
        nk=cap(p,(0,1.36,-.018),(0,1.52,-.012),.060*(1-.15*fem)*w**.5,.056*(1-.15*fem)*w**.5)
        return smin(d,nk,.04)
    # ---- torso
    def torso(p):
        q=A(p)
        d=ell(p,(0,1.235,-.004),((sh-.018)*1.0,.155,.112*w))
        d=smin(d,ell(q,(sh-.045,1.325,-.008),(.075,.062,.066)),.07)
        if fem:d=smin(d,ell(q,(.066,1.238,.082),(.058,.056,.052)),.045)
        d=smin(d,ell(p,(0,1.04,.004+.03*bel),(.135*w*(1-.12*fem)+.05*bel,.15,.100*w+.075*bel)),.09)
        d=smin(d,ell(p,(0,.925,-.004),(.150*w+.022*fem+.03*bel,.095,.108*w+.03*bel)),.07)
        return d
    def arm(p,r=1,x=0):
        q=A(p);e=J['farmL'];h=J['handL'];s=J['uarmL']
        d=cap(q,s,e,.049*r*w**.6,.038*r*w**.6);d=smin(d,ell(q,tuple(.45*np.array(s)+.55*np.array(e)),(.045*w**.6,.07,.046*w**.6)),.03)
        return smin(d,cap(q,e,h,.040*r*w**.5,.027*r),.02)
    def hands(p):
        q=A(p);h=np.array(J['handL']);u=np.array([.62,-.77,.12]);u/=np.linalg.norm(u);f=np.array([0,.12,1.]);f-=f@u*u;f/=np.linalg.norm(f);s=np.cross(u,f)
        d=cap(q,h,h+u*.03,.027,.032);c=h+u*.062
        L=np.stack([(q-c)@u,(q-c)@f,(q-c)@s],-1);d=smin(d,ell(L,(0,0,0),(.044,.040,.022)),.025)
        sg=-1 if s[0]>0 else 1
        P=lambda a,b,cc:h+u*a+f*b+s*cc*sg
        for i,(b,l) in enumerate([(.029,.9),(.010,1),(-.010,.95),(-.029,.78)]):
            a0=P(.095,b,0);a1=P(.095+.033*l,b*1.1,.006);a2=P(.095+.058*l,b*1.05,.022);a3=P(.095+.068*l,b,.042)
            g=np.minimum(np.minimum(cap(q,a0,a1,.0125,.012),cap(q,a1,a2,.012,.011)),cap(q,a2,a3,.011,.0095));d=smin(d,g,.009)
        t=np.minimum(cap(q,P(.045,.034,.004),P(.075,.058,.016),.015,.0135),cap(q,P(.075,.058,.016),P(.103,.062,.028),.0135,.011))
        return smin(d,t,.014)
    def fold(p,a,fx,fy,s):return a*np.sin(p[:,1]*fy+2.2*np.sin(p[:,0]*fx+s)+p[:,2]*18+s)
    tee_l=o.get('tee_len',.90)
    def tee(p):
        q=A(p);d=torso(p)-.012;s=np.array(J['uarmL']);e=np.array(J['farmL']);m=s+(e-s)*o.get('slv',.72)
        if True:ax=(m-s)/np.linalg.norm(m-s);d=smin(d,smax(cap(q,s,m+ax*.03,.060*w**.6,.064*w**.6),(q-m)@ax,.008),.045)
        d=d+fold(p,.0028,9,42,1)*np.clip((1.24-p[:,1])*6,0,1)
        d=smax(d,tee_l-p[:,1],.01)
        d=smax(d,-(ell(p,(0,1.425,.028),(.076,.060,.092))),.008) # neck hole
        return d
    legr=o.get('leg',1);cuff=o.get('cuff',.135)
    def pants(p):
        q=A(p);h,k,f=[np.array(J[a]) for a in('thighL','shinL','footL')]
        t=torso(p)-.004;d=smax(t,p[:,1]-.965,.012)
        g=cap(q,h+[0.004,.02,0],k,.086*legr*w**.5,.062*legr*w**.3);kk=k+(f-k)*np.clip((k[1]-cuff)/(k[1]-f[1]),0,1)
        if cuff<k[1]:g=smin(g,cap(q,k,kk,.062*legr*w**.3,.053*legr),.03)
        d=smin(d,g,.05)
        d=d+fold(p,.0042*legr,12,38,0)*np.clip((.85-p[:,1])*4,0,1)
        if cuff<k[1]:
            d=smin(d,torus(q,(kk[0],cuff+.012,kk[2]),.047*legr,.014),.012)
            d=d+.004*np.sin((p[:,1]-cuff)*95)*np.exp(-((p[:,1]-cuff-.07)/.05)**2)
        if o.get('cargo'):d=smin(d,rbox(q,(hp+.088,.60,.0),(.018,.072,.055),.014),.012);d=smin(d,rbox(q,(hp+.098,.66,.0),(.014,.018,.058),.008),.004)
        return smax(d,cuff-p[:,1],.006)
    def legs(p):
        q=A(p);h,k,f=[np.array(J[a]) for a in('thighL','shinL','footL')]
        d=smin(cap(q,h,k,.074*w**.4,.049),cap(q,k,f+[0,.0,0],.047,.033),.03);d=smin(d,ell(q,tuple(k+[0,-.10,-.022]),(.045,.09,.045)),.03);return d
    fx=J['footL'][0]+.006
    def upper(p):
        q=A(p);d=ell(q,(fx,.052,.075),(.050,.048,.105));d=smin(d,ell(q,(fx,.075,-.022),(.045,.062,.062)),.05)
        d=smin(d,cap(q,(fx,.085,.01),(fx,.055,.10),.036,.036),.03);d=smin(d,torus(q,(fx,.118,-.018),.034,.014),.02)
        d=smax(d,-cap(q,(fx,.11,-.018),(fx,.17,-.022),.028),.008);return smax(d,.018-p[:,1],.004)
    def sole(p):
        q=A(p);w2=.050+.010*np.clip((q[:,2]-.0)/.1,-1,1);X=(q[:,0]-fx)/w2*.052
        L=np.stack([X,q[:,1]-.021-.012*np.clip((q[:,2]-.11)/.07,0,1)**2-.006*np.clip((-q[:,2])/.06,0,1),q[:,2]-.055],-1)
        d2=np.where(np.abs(L[:,2])>.075,np.hypot(L[:,0],np.abs(L[:,2])-.075)-.052,np.abs(L[:,0])-.052)
        d=smax(d2-.004,np.abs(L[:,1])-.021,.012);return d+.0014*np.sin(q[:,2]*170)*(np.abs(L[:,1])<.016)
    def laces(p):
        q=A(p);d=np.full(len(p),9.)
        for i in range(4):
            z=.035+i*.024;y=.118-i*.0135;d=np.minimum(d,cap(q,(fx-.021,y-.004,z),(fx,y+.003,z+.003),.0042));d=np.minimum(d,cap(q,(fx,y+.003,z+.003),(fx+.021,y-.004,z),.0042))
        return d
    # overshirt
    def over(p):
        q=A(p);b=torso(p);s=np.array(J['uarmL']);e=np.array(J['farmL']);m=s+(e-s)*.86
        fl=np.clip((1.15-p[:,1])/.3,0,1);d=b-.026-.022*fl
        ax=(m-s)/np.linalg.norm(m-s);d=smin(d,smax(cap(q,s+[0,.004,0],m+ax*.03,.068,.080),(q-m)@ax,.008),.05)+fold(p,.004,8,30,2)*np.clip((1.28-p[:,1])*5,0,1)+.004*np.sin(np.arctan2(p[:,2],p[:,0])*9)*fl
        inn=smin(b-.014-.018*fl,cap(q,s,m+(m-s)*.3,.056,.069),.04)
        d=smax(d,-inn,.004);d=smax(d,.865+.012*np.cos(p[:,0]*12)-p[:,1],.006)
        op=.034+.060*np.clip((1.40-p[:,1])/.55,0,1)+.035*np.clip((p[:,1]-1.27)/.1,0,1)
        d=np.where(p[:,2]>-.02,smax(d,op-q[:,0],.008),d);d=smax(d,-ell(p,(0,1.44,.03),(.084,.062,.085)),.006)
        # camp collar lapels
        c=np.minimum(cap(q,(.080,1.418,-.02),(.098,1.388,.062),.019,.017),cap(q,(.098,1.388,.062),(.082,1.290,.122),.017,.020))
        c=np.minimum(c,cap(q,(0,1.432,-.082),(.080,1.418,-.02),.017,.019))
        c=smax(c,np.abs(b-.036)-.007,.005);d=smin(d,c,.006)
        return smax(d,-(rbox(q,(9,9,9),(.1,.1,.1),.01)),.001)
    rnd=np.random.RandomState(o.get('seed',5))
    def curls(n,lo,rr,fwd=0,seed=5,top=.0):
        r=np.random.RandomState(seed);C=[]
        i=0
        while len(C)<n and i<9000:
            i+=1;a=r.uniform(0,6.283);y=r.uniform(lo,1);x=np.sqrt(1-y*y);D=np.array([x*np.cos(a),y,x*np.sin(a)])
            if D[2]>.45 and y<.55:continue
            c=np.array([0,1.675,-.015])+D*np.array([.142,.160+top*max(y,0),.160])+np.array([0,0,fwd*max(y,0)])
            rad=r.uniform(*rr)
            if all(np.linalg.norm(c-q[0])>rad*.95 for q in C):C.append((c,rad))
        return C
    hd=lambda p:ell(p,(0,1.672,-.012),(.146,.158,.158))
    def hairline(p): # >0 outside of hair zone (face)
        return np.where(p[:,2]>0,(1.752-.35*np.clip(np.abs(p[:,0])-.085,0,1)*2.6)-p[:,1],1.62-p[:,1]-.0)
    def cap_shell(p,t,low=0):return smax(smax(hd(p)-t,hairline(p)-low,.02),-(hd(p)+.02),.004)
    HAIR={}
    def mk(C,t=.010,k=.016,tw=0):
        def f(p):
            d=cap_shell(p,t)
            for c,r in C:
                dd=sph(p,c,r);d=smin(d,dd,k)
            if tw:d=d+tw*np.sin(p[:,0]*95+3*np.sin(p[:,1]*60))*np.sin(p[:,1]*90+2*np.sin(p[:,2]*70))
            return d
        return f
    HAIR['hero']=mk(curls(95,.22,(.032,.052),.058,11,.075),.007,.011,.0042)
    HAIR['afro']=mk(curls(75,-.15,(.05,.062),-.01,3,.05),.03,.03,.004)
    HAIR['short']=lambda p:cap_shell(p,.017)+.0022*np.sin(p[:,0]*150+4*np.sin(p[:,2]*40))
    def longh(p):
        q=A(p);d=cap_shell(p,.024,.0);d=smin(d,cap(q,(.120,1.74,-.03),(.135,1.40,-.05),.044,.036),.05);d=smin(d,cap(q,(.05,1.72,-.13),(.065,1.33,-.105),.066,.050),.06)
        return d+.003*np.sin(np.arctan2(p[:,0],p[:,2]+.02)*34+4*p[:,1]*6)
    HAIR['long']=longh
    def bun(p):
        d=cap_shell(p,.014)+.0018*np.sin(p[:,0]*170);return smin(d,sph(p,(0,1.855,-.07),.062)+.004*np.sin(p[:,1]*120+np.arctan2(p[:,0],p[:,2]+.07)*4),.012)
    HAIR['bun']=bun
    def pony(p):
        d=cap_shell(p,.013)+.0018*np.sin(p[:,0]*170);d=smin(d,cap(p,(0,1.76,-.17),(0,1.64,-.245),.036,.042),.02);return smin(d,cap(p,(0,1.64,-.245),(0,1.46,-.21),.042,.016),.03)
    HAIR['pony']=pony
    def ballcap(p):
        d=smax(hd(p)-.022,1.725-p[:,1]-.08*np.clip(-p[:,2],0,1)*-1,.012);br=ell(p,(0,1.737,.165),(.112,.016,.115));br=smax(br,-(hd(p)-.0),.01);return smin(d,smax(br,.05-p[:,2],.01),.012)
    HAIR['cap']=ballcap
    def sunhat(p):
        d=smax(hd(p)-.026,1.74-p[:,1],.012);r=np.hypot(p[:,0],p[:,2]+.01);return smin(d,smax(np.abs(p[:,1]-1.742+.05*(r-.15)*2.2-.012*np.sin(np.arctan2(p[:,0],p[:,2])*3))-.006,r-.285,.008),.02)
    HAIR['hat']=sunhat
    HAIR['bald']=None
    hname=o.get('hair','short');R=.006 if hq else .011;q=1 if hq else .30
    allb=lambda p:np.minimum.reduce([head(p),torso(p)-.012,arm(p),pants(p),upper(p),sole(p)])
    occ=(lambda p:np.minimum(allb(p),over(p))) if o.get('over') else allb
    HF=HAIR[hname];ho=(lambda p:np.minimum(head(p),HF(p))) if HF else head
    lo=(-.62,0,-.35)
    rig=Bag() # head-rigid parts
    rig.add(mesh(head,(-.19,1.34,-.2),(.19,1.86,.23),.0045 if hq else .009,9000*q,occ=lambda p:np.minimum(ho(p),torso(p)),aor=.07),0)
    ey=lambda p:sph(A(p),(.0605,1.662,.108),.0405)
    if not hq:
        rig.add(mesh(ey,(-.12,1.6,.05),(.12,1.72,.17),.006,260,keep=lambda c:c[:,2]>.112),8)
        def dsk(r,off):return lambda p:smax(sph(A(p),(.0605,1.662,.108),.0405+off),np.hypot(np.abs(p[:,0])-.0585,p[:,1]-1.661)-r,.001)
        rig.add(mesh(dsk(.0195,.0015),(-.1,1.62,.1),(.1,1.70,.17),.004,150,keep=lambda c:c[:,2]>.13),14);rig.add(mesh(dsk(.0105,.003),(-.1,1.62,.1),(.1,1.70,.17),.003,110,keep=lambda c:c[:,2]>.13),9)
        lid=lambda p:smax(sph(A(p),(.0605,1.662,.108),.0445),1.6715+.06*(np.abs(np.abs(p[:,0])-.06))-p[:,1],.003)
        rig.add(mesh(lid,(-.12,1.65,.05),(.12,1.72,.17),.005,240),0)
    # projected face features
    def zface(x,y,off=0):
        P=np.stack([x,y,np.full_like(x,.30)],-1)
        for _ in range(60):P[:,2]-=head(P)*.8
        P[:,2]+=off;return P
    def brow(x):
        pts=[]
    def ribbon(xs,yc,hw,off,part,bagx):
        n=len(xs);rows=5;V_=[];
        for j in range(rows):
            t=j/(rows-1)*2-1;V_.append(zface(xs,yc+hw*t,off*(1-t*t)**.5-.001))
        v=np.concatenate(V_);T=[]
        for j in range(rows-1):
            for i in range(n-1):
                a=j*n+i;T+=[(a,a+1,a+n),(a+1,a+n+1,a+n)]
        T=np.array(T);N=np.zeros_like(v);fnn=np.cross(v[T[:,1]]-v[T[:,0]],v[T[:,2]]-v[T[:,0]])
        if fnn[:,2].sum()<0:T=T[:,::-1];fnn=-fnn
        for k in range(3):np.add.at(N,T[:,k],fnn)
        N/=np.maximum(ln(N)[:,None],1e-9);bagx.add((v,T,N,np.ones(len(v))),part);return v
    def brows(b,ang=0,up=0):
        for s in(1,-1):
            t=np.linspace(0,1,9);xs=.024+t*.075;yc=1.718+.020*np.sin(t*2.5)*1-.012*t+up+ang*(t-.5)*-.028
            hw=(.0105-.0025*fem*2)*np.sin(np.clip(t*2.6+.55,0,np.pi))**.6
            ribbon(xs*s,yc,hw,.009,6,b)
    def mouth(b,smile,opn,wd=.044):
        t=np.linspace(-1,1,15);xs=t*wd;base=1.545+smile*.020*(t*t)-smile*.006
        up=base+(.003+opn*.004)*(1-t*t);dn=base-(.002+opn*.030)*(1-np.abs(t)**2.4)
        ribbon(xs,(up+dn)/2,(up-dn)/2+.0004,.002,11,b)
        th=up-(up-dn)*.36;ribbon(xs*.93,(up+th)/2-.0005,(up-th)/2+.0002,.0042,12,b)
        ribbon(xs*1.05,up+.0035,.0046*(1-.75*t*t),.0062,10,b);ribbon(xs*1.0,dn-.0045,.0062*(1-.8*t*t),.0072,10,b)
    if not hq:brows(rig);mouth(rig,.8,.25)
    if HF:
        top=2.08;rig.add(mesh(HF,(-.31,1.30,-.32),(.31,top,.31),.0055 if hq else .011,(14000 if hq else 1500 if hname!='afro' else 1700),occ=ho,aor=.06,e=.003),6 if hname not in('hat','cap') else 13)
        if hname in('cap','hat'):rig.add(mesh(lambda p:smax(cap_shell(p,.010),p[:,1]-1.75,.01),(-.2,1.5,-.2),(.2,1.8,.2),.011,350,occ=ho,aor=.05),6)
    # body
    bod=Bag();rs=.0055 if hq else .011
    e=np.array(J['farmL']);s=np.array(J['uarmL']);sl=o.get('slv',.72)
    def skinarm(p):
        d=smin(arm(p),hands(p),.02);cut=s+(e-s)*max(sl-.25,-.4);return smax(d,-((A(p)-cut)@((e-s)/np.linalg.norm(e-s))),.004)
    bod.add(mesh(skinarm,(-.64,.76,-.12),(.64,1.42,.14),.0045 if hq else .0085,9000 if hq else 1900,occ=lambda p:np.minimum(skinarm(p),torso(p)),aor=.06),0)
    bod.add(mesh(tee,(-.42,.84,-.24),(.42,1.46,.26),rs,7000*q,occ=occ,aor=.12),1)
    bod.add(mesh(pants,(-.32,.05,-.22),(.32,1.0,.22),rs,9000*q,occ=occ,aor=.14),3)
    if cuff>.16:bod.add(mesh(lambda p:smax(legs(p),p[:,1]-cuff-.04,.01),(-.26,.05,-.16),(.26,.72,.16),.007 if hq else .012,1300 if not hq else 4000,occ=occ,aor=.12),0)
    else:bod.add(mesh(lambda p:smax(legs(p),p[:,1]-.2,.01),(-.26,.06,-.1),(.26,.24,.1),.008,300,occ=occ,aor=.1),1)
    bod.add(mesh(upper,(-.24,0,-.12),(.24,.16,.22),.004 if hq else .009,6000 if hq else 700,occ=occ,aor=.06),4)
    bod.add(mesh(sole,(-.24,-.02,-.12),(.24,.09,.23),.004 if hq else .010,5000 if hq else 500,occ=occ,aor=.05),5)
    if hq:
        bod.add(mesh(laces,(-.18,.05,.02),(.18,.13,.13),.0025,2400),13)
        bod.add(mesh(over,(-.45,.82,-.28),(.45,1.48,.28),.0055,17000,occ=lambda p:np.minimum(allb(p),np.maximum(over(p),-.004)),aor=.10),2)
        # chain
        t=np.linspace(0,2*np.pi,56,endpoint=False);pts=[]
        for a in t:
            x=.088*np.sin(a);y=1.395-.052*(1+np.cos(a))-.055*max(np.cos(a),0)**2+.05*max(-np.cos(a),0);zz=1 if np.cos(a)>0 else -1
            P=V(x,y,.25*np.cos(a))
            for _ in range(50):
                d=min(tee(P[None])[0],head(P[None])[0]) ;P[2]-=np.sign(np.cos(a))*(d-.007)*.7
            pts.append(P.copy())
        pts=np.array(pts)
        def chain(p):
            d=np.full(len(p),9.)
            for i in range(len(pts)):
                a,b=pts[i],pts[(i+1)%len(pts)]
                if np.linalg.norm(a-b)<.05:d=np.minimum(d,cap(p,a,b,.0052 if i%2 else .0040))
            lo_=pts[0];d=np.minimum(d,smax(np.hypot(p[:,0]-lo_[0],p[:,1]-lo_[1]+.018)-.020,np.abs(p[:,2]-lo_[2]-.002)-.004,.004));return d
        bod.add(mesh(chain,(-.13,1.24,-.16),(.13,1.48,.19),.0035,5200),7)
        h=np.array(J['handL']);ax=(h-e)/np.linalg.norm(h-e);c=h-ax*.028
        def watch(p):
            r=p-c;al=r@ax;rad=ln(r-al[:,None]*ax);d=smax(np.abs(rad-.034)-.0045,np.abs(al)-.011,.003);n=np.array([.77,.62,.1]);n-=n@ax*ax;n/=np.linalg.norm(n)
            cc=c+n*.036;r2=p-cc;h2=r2@n;return np.minimum(d,smax(ln(r2-h2[:,None]*n)-.021,np.abs(h2)-.007,.003))
        bod.add(mesh(watch,c-.06,c+.06,.003,2200),7)
    # skin weights
    v,t,n,a,pt=bod.out();ids={b:i for i,b in enumerate(B)};W=np.zeros((len(v),len(B)))
    def seg(a,b):
        a=np.array(a);b=np.array(b);ba=b-a;h=np.clip(((v-a)@ba)/(ba@ba),0,1);return ln(v-a-h[:,None]*ba)
    X=v[:,0];Y=v[:,1]
    for sd,sg in(('L',1),('R',-1)):
        S,E,H,T,K,F=[np.array(J[k+sd]) for k in('uarm','farm','hand','thigh','shin','foot')]
        ua=(E-S)/np.linalg.norm(E-S);sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
        side=X*sg>0;al=(v-S)@ua;L1=np.linalg.norm(E-S)
        armp=np.isin(pt,(0,1,2,7))&side&(Y>.72)
        near=ln(v-S-np.clip(al,0,9)[:,None]*ua)
        wa=sm(al+(sg*X-S[0]*sg)*.4,-.055,.075)*np.where(np.isin(pt,(1,2)),(1-sm(near,.10,.16)),1)*armp
        if True:
            wa=np.where((pt==7)&(np.abs(X)<.2),0,wa);wa=np.where((pt==0)&(Y<.75),0,wa)
        fa=(H-E)/np.linalg.norm(H-E);we=sm((v-E)@((ua+fa)/np.linalg.norm(ua+fa)),-.035,.035)*np.where(np.isin(pt,(2,)),0.15,1);wh=sm((v-H)@fa,-.02,.022)*(pt==0)
        W[:,ids['uarm'+sd]]=wa*(1-we);W[:,ids['farm'+sd]]=wa*we*(1-wh);W[:,ids['hand'+sd]]=wa*we*wh
        lg=np.isin(pt,(3,4,5,13,0,1))&(Y<1.0)&(~((pt==1)&(Y>.4)))&(~((pt==0)&(wa>.01)))
        lat=sm(X*sg,-.035,.035);wt=(1-sm(Y,.82,.955))*lat*lg
        wk=1-sm(Y,K[1]-.055,K[1]+.055);wf=(1-sm(Y,.085,.135))*np.isin(pt,(0,1,3))+np.isin(pt,(4,5,13))*1.;wf=np.minimum(wf,1)
        W[:,ids['thigh'+sd]]=wt*(1-wk);W[:,ids['shin'+sd]]=wt*wk*(1-wf);W[:,ids['foot'+sd]]=wt*wk*wf
    rem=1-W.sum(1);sm=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    c1=sm(Y,.96,1.06);c2=sm(Y,1.10,1.22)
    hem=(pt==2)*np.clip((1.12-Y)/.24,0,1)*.9;fr=sm(v[:,2],-.03,.05)
    W[:,17]=rem*hem*fr;W[:,18]=rem*hem*(1-fr);r2=rem*(1-hem)
    W[:,0]+=r2*(1-c1);W[:,1]+=r2*c1*(1-c2);nk=sm(Y,1.38,1.46)*np.isin(pt,(7,))*(v[:,2]<0);W[:,2]+=r2*c2*(1-nk);W[:,3]+=r2*c2*nk
    ix=np.argsort(-W,1)[:,:4];ww=np.take_along_axis(W,ix,1);ww/=ww.sum(1,keepdims=True);wq=np.floor(ww*255+.5);wq[:,0]+=255-wq.sum(1)
    out=dict(joints=[list(map(float,J[b])) for b in B],body=pack((v,t,n,a,pt),(ix,wq)))
    # head skin: neck blend rigid to head/neck
    hv,ht,hn,ha,hp_=rig.out();k=sm(hv[:,1],1.41,1.50);k=np.where(np.isin(hp_,(6,13)),1,k)
    ix=np.tile([3,4,2,0],(len(hv),1));c=1-sm(hv[:,1],1.36,1.42);c=np.where(np.isin(hp_,(6,13)),0,c);wq=np.stack([(1-k)*(1-c),k*(1-c),c,0*k],1);wq=np.round(wq*255);wq[:,1]+=255-wq.sum(1)
    hs=1.07;hv=(hv-V(0,1.47,0))*hs+V(0,1.47-.028,0)
    out['head']=pack((hv,ht,hn,ha,hp_),(ix,wq))
    if hq:
        F={}
        for nme,(sm_,op,an,upb) in dict(neutral=(.55,.02,.15,0),smile=(1.25,.42,-.1,.006),shout=(.1,1.15,-.5,.016),grit=(-.75,.35,1.3,-.007)).items():
            b=Bag();brows(b,an,upb);mouth(b,sm_,op,.044 if nme!='shout' else .034);r=b.out();F[nme]=r
        b0=F['neutral'];out['face']=pack(tuple(b0));out['faceM']={k:b64(np.round((F[k][0]-b0[0])*200000).astype('<i2')) for k in F if k!='neutral'};out['headX']=[1.47,1.07,-.028]
        def shades(p):
            q=A(p);L=smax(smax(rbox(np.stack([q[:,0]-.062,p[:,1]-1.668,0*X_(p)],-1),(0,0,0),(.052,.036,1),.024),np.abs(ell(p,(0,1.66,-.01),(.178,.5,.196)))-.005,.004),.03-p[:,2],.004)
            f=np.minimum(cap(p,(-.02,1.682,.184),(.02,1.682,.184),.0055),cap(q,(.112,1.682,.135),(.166,1.675,-.02),.0062));return L,f
        X_=lambda p:p[:,0]*0
        b=Bag();b.add(mesh(lambda p:shades(p)[0],(-.13,1.61,.02),(.13,1.73,.21),.004,2200),15);b.add(mesh(lambda p:shades(p)[1],(-.18,1.65,-.04),(.18,1.70,.21),.003,1200),13);out['shades']=pack(b)
    print(o['name'],len(v),len(t),'head',len(hv),len(ht),flush=True);return out
if __name__=='__main__':
    P=dict(hero=dict(name='hero',sh=.186,hp=.088,hair='hero',over=1,cargo=1,leg=1.08,cuff=.125))
    npc=[dict(name='man1',sh=.190,hp=.086,hair='short',leg=.98),dict(name='man2',sh=.198,hp=.09,w=1.25,belly=.9,hair='cap',cuff=.44,leg=1.12),
     dict(name='man3',sh=.186,hp=.086,hair='afro',leg=1.0,cuff=.50),dict(name='man4',sh=.2,hp=.088,w=1.1,hair='bald',slv=.0,cuff=.46,leg=1.05),
     dict(name='fem1',sh=.158,hp=.084,w=.86,fem=1,hair='long',slv=.35,cuff=.62,leg=.92),dict(name='fem2',sh=.158,hp=.084,w=.88,fem=1,hair='bun',slv=0,leg=.86),
     dict(name='fem3',sh=.162,hp=.086,w=.95,fem=1,hair='hat',slv=.0,cuff=.55,leg=1.05),dict(name='fem4',sh=.160,hp=.085,w=.9,fem=1,hair='pony',slv=.5,leg=.84)]
    out={'bones':B,'parents':PAR,'hero':person(P['hero'],True),'npc':[person(o,False) for o in npc]}
    s=json.dumps(out,separators=(',',':'));open('../site/js/people.js','w').write('export default '+s);print(len(s)/1e6,'MB')
