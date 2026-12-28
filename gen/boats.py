# Boats for the Venice waterway: a pontoon boat, a flats skiff, a jet ski and a flybridge cruiser -> site/js/venice/hulls.js
# x: +x is the driver's left, y up with the waterline at 0, z forward. Part numbers as in cars.py. Run: python3 boats.py
import sys,json,numpy as np
from sdf import *
A=lambda p:np.concatenate([np.abs(p[:,:1]),p[:,1:]],1)
R2=lambda p,c,b,r:(lambda q:np.hypot(np.maximum(q[0],0),np.maximum(q[1],0))+np.minimum(np.maximum(q[0],q[1]),0)-r)([np.abs(p[:,0]-c[0])-b[0]+r,np.abs(p[:,2]-c[1])-b[1]+r]) # distance to a rounded rectangle on the ground plan
lay=lambda p,y,h:np.abs(p[:,1]-y)-h
U=lambda *f:lambda p:np.minimum.reduce([g(p) for g in f])
def maker(hq):
    b=Bag();b.occ=[]
    def add(part,f,lo,hi,r,t,aor=.16):
        k=1 if hq else 1.9;b.add(mesh(f,lo,hi,r*k,int(t if hq else t*.22),occ=(lambda p:np.minimum.reduce([f(p)]+[g(p) for g in b.occ])) if hq else None,aor=aor,e=.004),part)
    return b,add
def outboard(z,y=.62,s=1): # cowl, leg and clamp of an outboard motor
    return U(lambda p:smin(rbox(p,(0,y+.18*s,z),(.17*s,.26*s,.25*s),.10*s),rbox(p,(0,y-.18*s,z+.02),(.10*s,.22*s,.15*s),.05*s),.05),lambda p:cap(p,(0,y-.25*s,z+.02),(0,-.42,z+.02),.075*s),lambda p:rbox(p,(0,-.10,z-.02),(.15*s,.015,.22*s),.01))
def wheelbase(x,y,z,w,h,d,r=.05):return lambda p:rbox(p,(x,y,z),(w,h,d),r)
def pontoon(hq=1):
    b,add=maker(hq);D=.42;edge=lambda p:R2(p,(0,-.1),(1.24,3.28),.16)
    tubes=lambda p:np.minimum(cap(A(p),(.90,-.05,-3.15),(.90,-.05,2.55),.31),ell(A(p),(.90,.02,2.75),(.29,.27,.92)));deck=lambda p:smax(edge(p),lay(p,D-.05,.05),.02);b.occ=[deck,tubes]
    add(3,tubes,(-1.3,-.4,-3.6),(1.3,.4,3.8),.045,2600);add(3,lambda p:smax(np.abs(edge(p)+.0)-.03,lay(p,D-.07,.075),.01),(-1.35,.2,-3.5),(1.35,.55,3.4),.03,2200);add(16,lambda p:smax(edge(p)+.03,lay(p,D-.02,.03),.01),(-1.3,.3,-3.5),(1.3,.5,3.4),.045,500)
    gate=lambda p:np.minimum(rbox(p,(0,.8,3.2),(.42,.6,.4),.02),rbox(p,(1.25,.8,-.35),(.4,.6,.36),.02)) # way in at the bow and at the side
    fence=lambda p:smax(smax(np.abs(edge(p)+.03)-.016,lay(p,D+.36,.27),.01),-gate(p),.01);add(0,fence,(-1.35,.4,-3.5),(1.35,1.2,3.4),.03,4200);add(9,lambda p:smax(smax(np.abs(edge(p)+.03)-.024,lay(p,D+.44,.06),.006),-gate(p),.01),(-1.35,.7,-3.5),(1.35,1.0,3.4),.026,2400)
    add(3,lambda p:smax(np.hypot(edge(p)+.03,p[:,1]-D-.67)-.024,-gate(p),.01),(-1.35,.95,-3.5),(1.35,1.2,3.4),.022,2600)
    couch=lambda x,z,w,d:(lambda p:np.minimum(rbox(A(p) if x else p,(x,D+.21,z),(w,.20,d),.07),1e3+0*p[:,0]));back=lambda x,z,w,d:(lambda p:rbox(A(p) if x else p,(x,D+.50,z),(w,.20,d),.06))
    add(7,U(couch(.84,1.95,.30,.95),back(1.09,1.95,.07,.95),lambda p:rbox(p,(0,D+.21,-2.72),(1.12,.20,.34),.07),lambda p:rbox(p,(0,D+.50,-3.05),(1.12,.22,.08),.06),lambda p:rbox(p,(-.84,D+.21,-1.55),(.30,.20,.85),.07),lambda p:rbox(p,(-1.09,D+.50,-1.55),(.07,.20,.85),.06)),(-1.25,.4,-3.2),(1.25,1.2,3),.03,5200)
    add(6,lambda p:np.minimum(rbox(p,(.62,D+.42,.62),(.36,.42,.24),.07),smax(rbox(p,(.62,D+.92,.62),(.32,.10,.18),.05),-p[:,1]+.5,.01)),(.2,.4,.3),(1.05,1.5,.95),.028,1300);add(1,lambda p:smax(np.abs(p[:,2]-.80+.35*(p[:,1]-1.45))-.012,R2(p*np.array([1,0,0])+np.stack([0*p[:,0],0*p[:,0],p[:,1]],1),(.62,1.55),(.31,.16),.05),.004),(.25,1.35,.6),(1.0,1.8,1.0),.02,300)
    add(7,lambda p:np.minimum(rbox(p,(.62,D+.44,-.30),(.25,.07,.24),.05),rbox(p,(.62,D+.78,-.53),(.24,.27,.06),.05)),(.3,.7,-.7),(.95,1.6,.05),.026,900);add(3,lambda p:cap(p,(.62,D,-.30),(.62,D+.4,-.30),.05),(.5,.4,-.45),(.75,.9,-.15),.03,150)
    top=2.42;add(9,lambda p:smax(R2(p,(0,-.95),(1.22,1.45),.12),np.abs(p[:,1]-(top-.10*(p[:,0]/1.22)**2-.05*((p[:,2]+.95)/1.45)**2))-.022,.01),(-1.35,2.1,-2.6),(1.35,2.55,.65),.034,1500)
    poles=[((1.20,D+.6,-2.0),(1.16,top-.13,-2.3)),((1.20,D+.6,-1.6),(1.16,top-.13,.42)),((1.20,D+.6,-1.8),(1.16,top-.11,-.95))];add(3,U(*[(lambda q:lambda p:cap(A(p),q[0],q[1],.018))(q) for q in poles]),(-1.3,.9,-2.5),(1.3,2.5,.6),.026 if hq else .02,1500)
    add(2,outboard(-3.62,.66,1.05),(-.3,-.6,-4.05),(.3,1.3,-3.2),.03,1300);print('pontoon',b.c);return b
def skiff(hq=1):
    b,add=maker(hq)
    def hull(p):
        q=A(p);z=p[:,2];w=np.interp(z,[-2.75,-.8,1.0,2.1,2.8,3.2],[.94,1.0,.96,.72,.34,.03]);sh=.50+.035*np.clip(z,0,9)**1.4;keel=np.interp(z,[-2.75,1.2,2.6,3.2],[-.20,-.20,.0,.42]);y=p[:,1];t=np.clip((y-keel)/(sh-keel),0,1);d=smax(smax((q[:,0]-w*t**np.interp(z,[.4,2.8],[.35,.8]))*.85,y-sh,.04),keel-y,.04);d=smax(d,-2.7-z,.05);return smax(d,-smax(smax(q[:,0]-(w-.13),.26-y,.03),np.maximum(-2.2-z,z-1.35),.05),.03)
    b.occ=[hull];add(0,hull,(-1.1,-.3,-2.9),(1.1,.8,3.3),.032,6500);add(9,lambda p:smax(np.abs(hull(p)+.012)-.026,np.abs(p[:,1]-.37-.03*np.clip(p[:,2],0,9)**1.4)-.045,.004),(-1.1,.2,-2.9),(1.1,.8,3.3),.026,2600)
    add(0,lambda p:np.minimum(rbox(p,(0,.70,-.12),(.30,.44,.24),.08),rbox(p,(0,1.10,-.05),(.26,.08,.12),.05)),(-.4,.2,-.5),(.4,1.3,.25),.026,1100);add(1,lambda p:smax(np.abs(p[:,2]-.10+.5*(p[:,1]-1.2))-.010,np.maximum(np.abs(p[:,0])-.27+.2*(p[:,1]-1.2),np.abs(p[:,1]-1.31)-.17),.004),(-.35,1.1,-.1),(.35,1.55,.3),.018,300)
    add(7,lambda p:np.minimum(rbox(p,(0,.70,-1.02),(.42,.08,.24),.05),rbox(p,(0,1.02,-1.28),(.40,.16,.05),.05)),(-.5,.55,-1.4),(.5,1.25,-.7),.026,900);add(0,lambda p:rbox(p,(0,.44,-1.02),(.40,.19,.22),.05),(-.5,.2,-1.3),(.5,.7,-.7),.03,400)
    leg=lambda a,c:(lambda p:cap(A(p),a,c,.022));add(3,U(leg((.42,.5,-2.62),(.30,1.62,-2.42)),leg((.42,.5,-1.92),(.30,1.62,-2.16)),leg((.36,1.05,-2.52),(.36,1.05,-2.04)),lambda p:cap(A(p),(.36,1.05,-2.28),(0,1.05,-2.28),.018)),(-.5,.4,-2.7),(.5,1.7,-1.8),.022,1100);add(0,lambda p:rbox(p,(0,1.66,-2.29),(.40,.025,.26),.02),(-.45,1.55,-2.6),(.45,1.75,-1.95),.028,300)
    add(3,lambda p:np.minimum(cap(A(p),(.55,.62,2.0),(.12,.72,2.75),.014),rbox(A(p),(.86,.55,-1.9),(.03,.04,.10),.02)),(-1,.4,-2.1),(1,.8,2.9),.02,500);add(4,lambda p:ell(p,(0,.66,2.96),(.05,.03,.05)),(-.1,.6,2.85),(.1,.72,3.05),.012,120)
    add(16,lambda p:cap(p,(.60,.62,-1.3),(.60,.66,1.3),.014),(.5,.5,-1.4),(.7,.75,1.4),.016,200);add(2,outboard(-3.0,.56,.95),(-.3,-.6,-3.4),(.3,1.1,-2.6),.03,1200);print('skiff',b.c);return b
def jetski(hq=1):
    b,add=maker(hq)
    def hull(p):
        q=A(p);z=p[:,2];w=np.interp(z,[-1.6,-.9,.1,.8,1.3,1.6,1.75],[.52,.58,.57,.44,.24,.09,.01]);keel=np.interp(z,[-1.6,.0,.7,1.25,1.75],[-.18,-.18,-.08,.12,.40]);y=p[:,1];sh=np.interp(z,[-1.6,.2,1.2,1.7],[.34,.34,.44,.50]);t=np.clip((y-keel)/(sh-keel),0,1);return smax(smax(smax((q[:,0]-w*t**np.interp(z,[-.2,1.3],[.4,1.15]))*.85,y-sh,.05),keel-y,.05),-1.55-z,.06)
    def top(p):
        z=p[:,2];q=A(p);h=np.interp(z,[-1.5,-.9,-.2,.15,.6,1.1,1.55],[.40,.70,.74,.84,.88,.68,.42]);w=np.interp(z,[-1.5,-.8,-.2,.3,.8,1.5],[.26,.17,.17,.30,.33,.10]);return smax(smax((q[:,0]-w-.10*np.clip((h-p[:,1])/.5,0,1))*.8,(p[:,1]-h)*.8,.10),np.maximum(np.maximum(-1.45-z,z-1.5),.24-p[:,1]),.08)
    body=lambda p:smin(smax(hull(p),-smax(np.abs(A(p)[:,0]-.40)-.10,np.maximum(.20-p[:,1],np.maximum(-1.3-p[:,2],p[:,2]-.35)),.03),.04),top(p),.05);b.occ=[body]
    add(0,body,(-.7,-.3,-1.7),(.7,1.0,1.8),.022,6500);add(9,lambda p:smax(np.abs(top(p)+.006)-.020,smax(np.abs(p[:,1]-.60+.12*(p[:,2]-.6))-.05,.1-p[:,2],.01),.006),(-.6,.4,0),(.6,.95,1.6),.018,1500)
    add(2,lambda p:smax(np.abs(hull(p)+.004)-.030,np.abs(p[:,1]-np.interp(p[:,2],[-1.6,.2,1.2,1.7],[.31,.31,.41,.47]))-.030,.01),(-.7,.2,-1.7),(.7,.6,1.8),.02,1500)
    add(7,lambda p:np.minimum(smax(np.abs(top(p)+.0)-.035,np.maximum(np.abs(p[:,2]+.48)-.60,.60-p[:,1]),.03),rbox(p,(0,.80,-.88),(.12,.05,.06),.04)),(-.4,.5,-1.2),(.4,1.0,.2),.018,1700)
    add(2,U(lambda p:cap(p,(0,.82,.50),(0,1.02,.40),.055),lambda p:rbox(p,(0,1.03,.40),(.09,.045,.08),.03)),(-.2,.75,.25),(.2,1.15,.6),.018,400);add(3,lambda p:cap(A(p),(.04,1.03,.40),(.34,1.05,.36),.014),(-.42,.95,.3),(.42,1.12,.5),.013,500);add(12,lambda p:cap(A(p),(.27,1.045,.385),(.39,1.055,.345),.021),(-.45,1.0,.3),(.45,1.1,.45),.011 if hq else .008,500)
    add(2,lambda p:ell(A(p),(.36,.92,.66),(.07,.045,.03)),(-.5,.85,.6),(.5,1.0,.75),.012,300);add(3,lambda p:np.maximum(np.hypot(p[:,0],p[:,1]-.02)-.09,np.abs(p[:,2]+1.6)-.08),(-.15,-.1,-1.75),(.15,.15,-1.45),.02,200);print('jetski',b.c);return b
def cruiser(hq=1):
    b,add=maker(hq);Wz=[-6.0,-2,1.5,4.2,5.9,6.7];Ww=[1.86,2.0,1.92,1.42,.66,.04];S=lambda z:1.35+.012*np.clip(z+1,0,9)**2.05
    def hull(p):
        q=A(p);z=p[:,2];w=np.interp(z,Wz,Ww);sh=S(z);keel=np.interp(z,[-6,2.5,5.2,6.7],[-.55,-.55,.0,1.25]);y=p[:,1];t=np.clip((y-keel)/(sh-keel),0,1);d=smax(smax((q[:,0]-w*t**np.interp(z,[0,6],[.42,.72]))*.82,y-sh,.06),keel-y,.06);d=smax(d,-5.9-z,.08);return smax(d,-rbox(p,(0,1.5,-4.55),(1.62,.85,1.15),.10),.05)
    def cabin(p):
        q=A(p);z=p[:,2];w=np.interp(z,[-3.4,.6,2.6,4.0],[1.52,1.50,1.15,.55])-.10*np.clip(p[:,1]-1.4,0,2);h=np.interp(z,[-3.4,1.2,2.4,4.1],[2.62,2.62,2.02,1.60]);return smax(smax((q[:,0]-w)*.95,(p[:,1]-h)*.85,.10),np.maximum(np.maximum(1.0-p[:,1],-3.4-z),z-4.2),.06)
    b.occ=[hull,cabin];add(0,hull,(-2.2,-.7,-6.2),(2.2,2.2,6.9),.058,9500,.2);add(9,lambda p:smax(smax(np.abs(hull(p)+.008)-.030,np.abs(p[:,1]-S(p[:,2])+.34)-.09,.006),p[:,2]-5.6,.01),(-2.2,.7,-6.2),(2.2,2.0,5.8),.036,4200,.2)
    win=lambda p,g=0:smax(np.abs(p[:,1]-2.10+.03*np.clip(p[:,2],0,9))-.24-g,np.minimum(np.abs(p[:,2]+2.2)-.95-g,np.minimum(np.abs(p[:,2]+.1)-.95-g,np.maximum(np.abs(A(p)[:,0])-1.25,np.maximum(1.2-p[:,2],p[:,2]-2.75)))),.03);add(0,cabin,(-1.8,.9,-3.6),(1.8,2.9,4.4),.05,5200,.14);add(2,lambda p:smax(np.abs(cabin(p))-.022,win(p),.006),(-1.8,1.5,-3.4),(1.8,2.6,3.0),.036,2600)
    fly=2.66;rim=lambda p:R2(p,(0,-1.9),(1.42,1.95),.30);add(0,lambda p:smax(rim(p),lay(p,fly-.03,.05),.02),(-1.6,2.5,-4.0),(1.6,2.8,.2),.045,1000,.12);add(0,lambda p:smax(smax(np.abs(rim(p)+.03)-.030,lay(p,fly+.24,.25),.02),-1.6-p[:,2],.05),(-1.6,2.6,-1.8),(1.6,3.3,.2),.034,1900,.10);add(3,lambda p:smax(np.minimum(np.hypot(rim(p)+.04,p[:,1]-fly-.62)-.02,smax(np.abs(rim(p)+.04)-.018,np.abs(np.mod(p[:,2]+p[:,0]*1.0,.9)-.45)-.018,.004)+np.where(p[:,1]>fly+.62,9,0)),p[:,2]+1.65,.01),(-1.6,2.65,-4.0),(1.6,3.4,-1.5),.028,2200)
    add(6,lambda p:np.minimum(rbox(p,(.5,fly+.32,-.42),(.52,.32,.24),.07),rbox(p,(.5,fly+.68,-.38),(.46,.08,.14),.05)),(-.1,2.6,-.8),(1.1,3.5,-.1),.034,900);add(7,U(lambda p:rbox(p,(.5,fly+.30,-1.42),(.44,.09,.26),.06),lambda p:rbox(p,(.5,fly+.62,-1.68),(.43,.25,.06),.05),lambda p:rbox(p,(-.75,fly+.24,-1.0),(.42,.20,.75),.07),lambda p:rbox(p,(0,1.05,-5.35),(1.45,.24,.30),.08),lambda p:rbox(p,(0,1.42,-5.62),(1.45,.24,.07),.06)),(-1.6,.7,-5.8),(1.6,3.6,-.2),.036,2600)
    top=4.62;add(9,lambda p:smax(R2(p,(0,-1.55),(1.35,1.35),.16),np.abs(p[:,1]-(top-.09*(p[:,0]/1.35)**2))-.030,.01),(-1.5,4.4,-3.0),(1.5,4.75,-.1),.045,1100);add(3,U(lambda p:cap(A(p),(1.32,fly+.1,-2.9),(1.25,top-.08,-2.5),.030),lambda p:cap(A(p),(1.32,fly+.3,-.5),(1.25,top-.08,-.7),.026),lambda p:cap(p,(0,top,-2.4),(0,top+.9,-2.55),.03),lambda p:ell(p,(0,top+.32,-2.2),(.30,.09,.30))),(-1.5,2.6,-3.1),(1.5,5.8,-.3),.034 if hq else .026,1500)
    add(3,lambda p:np.minimum(np.hypot(A(p)[:,0]-np.interp(p[:,2],Wz,Ww)+.12,p[:,1]-S(p[:,2])-.55)-.020+np.where((p[:,2]<.9)|(p[:,2]>6.35),9,0),smax(np.abs(A(p)[:,0]-np.interp(p[:,2],Wz,Ww)+.12)-.016,np.maximum(np.abs(np.mod(p[:,2],1.1)-.55)-.016,np.abs(p[:,1]-S(p[:,2])-.27)-.28),.004)+np.where((p[:,2]<.9)|(p[:,2]>6.35),9,0)),(-2.1,1.2,.8),(2.1,2.8,6.6),.028,2600);add(16,lambda p:np.minimum(rbox(p,(0,.62,-4.55),(1.60,.04,1.13),.02),rbox(p,(0,.22,-6.35),(1.55,.05,.42),.04)),(-1.75,.1,-6.9),(1.75,.75,-3.3),.05,500)
    add(4,lambda p:ell(A(p),(.42,1.32+.35,6.0),(.05,.05,.05)),(-.6,1.5,5.8),(.6,1.85,6.2),.02,200);print('cruiser',b.c);return b
if __name__=='__main__':
    pick=sys.argv[1:];out={}
    for n,f in dict(pontoon=pontoon,skiff=skiff,jetski=jetski,cruiser=cruiser).items():
        if pick and n not in pick:continue
        b=f(1);v=b.out()[0];out[n]=dict(m=pack(b),lod=pack(f(0)),L=[float(v[:,2].min()),float(v[:,2].max())],W=float(v[:,0].max()*2),H=float(v[:,1].max()));print(n,'triangles',sum(len(t) for t in b.t),'length',out[n]['L'],'height',round(out[n]['H'],2))
    s=json.dumps(out,separators=(',',':'));open('/tmp/hulls.js' if pick else '../site/js/venice/hulls.js','w').write('export default '+s);print(len(s)/1e6,'MB')
