"""Cartoon arsenal, sculpted as distance fields. Barrel points +Z, grip origin at 0,0,0. Writes site/js/guns.js"""
import json
from sdf import *
# parts: 0 body colour 1 dark grip 2 chrome 3 glow tank 4 trim 5 muzzle dark
def add(b,part,f,lo,hi,r,t,occ):b.add(mesh(f,lo,hi,r,t,occ=occ,aor=.04,e=.002),part)
def cyl(p,z0,z1,x,y,ra,rb=None):return cap(p,(x,y,z0),(x,y,z1),ra,rb)
def tube(p,z0,z1,x,y,r,bore):
    q=np.hypot(p[:,0]-x,p[:,1]-y);d=smax(q-r,np.maximum(z0-p[:,2],p[:,2]-z1),.008);return smax(d,-smax(q-bore,(z1-.06)-p[:,2],.002),.004)
def grip(p,z=0,h=.11):return smin(rbox(np.stack([p[:,0],p[:,1]+.045,p[:,2]-z+p[:,1]*.28],-1),(0,0,0),(.021,h/2,.029),.018),ell(p,(0,-.012,z),(.023,.022,.036)),.01)+.0012*np.sin(p[:,1]*330)
def guard(p,z):return smax(np.abs(np.hypot(p[:,1]+.018,p[:,2]-z)-.030)-.0045,np.abs(p[:,0])-.007,.004)
def pistol():
    b=Bag();body=lambda p:smin(smin(rbox(p,(0,.045,.055),(.026,.030,.105),.020),ell(p,(0,.052,-.03),(.027,.034,.045)),.02),cyl(p,.06,.13,0,.045,.024),.02)
    tank=lambda p:ell(p,(0,.094,.035),(.027,.027,.05));g=lambda p:np.minimum(body(p),grip(p));add(b,0,body,(-.05,-.01,-.09),(.05,.10,.19),.0045,2600,g);add(b,1,grip,(-.04,-.13,-.09),(.04,.02,.09),.0045,1100,g);add(b,3,tank,(-.04,.05,-.03),(.04,.14,.10),.0045,700,g)
    add(b,2,lambda p:smin(tube(p,.13,.215,0,.045,.026,.017),torus(p,(0,.045,.212),.027,.008,2),.008),(-.05,0,.11),(.05,.10,.24),.0038,1500,g);add(b,4,lambda p:np.minimum(guard(p,.052),smin(torus(p,(0,.094,.035),.027,.004,2),torus(p,(0,.045,.10),.029,.004,2),.001)),(-.05,-.07,-.01),(.05,.14,.12),.003,1300,g);return b
def smg():
    b=Bag();body=lambda p:smin(smin(rbox(p,(0,.05,.08),(.028,.038,.17),.022),cyl(p,.18,.27,0,.05,.028),.02),rbox(p,(0,.058,-.13),(.016,.024,.08),.014),.02)
    drum=lambda p:smax(np.hypot(p[:,1]+.055,p[:,2]-.135)-.062,np.abs(p[:,0])-.028,.012);g=lambda p:np.minimum.reduce([body(p),grip(p),drum(p)]);add(b,0,body,(-.05,-.01,-.24),(.05,.11,.32),.0055,3000,g);add(b,1,lambda p:np.minimum(grip(p),grip(p-V(0,.01,.215),0,.085)),(-.04,-.13,-.09),(.04,.02,.30),.005,1500,g);add(b,3,drum,(-.045,-.13,.06),(.045,.02,.21),.005,1200,g)
    add(b,2,lambda p:np.minimum(np.minimum(tube(p,.27,.37,-.014,.05,.017,.011),tube(p,.27,.37,.014,.05,.017,.011)),smax(np.abs(np.hypot(p[:,1]+.055,p[:,2]-.135)-.063)-.005,np.abs(p[:,0])-.031,.004)),(-.05,-.13,.05),(.05,.10,.39),.004,2300,g);add(b,4,lambda p:np.minimum(guard(p,.052),rbox(p,(0,.098,.06),(.008,.010,.09),.006)),(-.04,-.07,-.05),(.04,.12,.17),.004,900,g);return b
def shotgun():
    b=Bag();body=lambda p:smin(rbox(p,(0,.05,.06),(.030,.042,.12),.024),cap(p,(0,.045,-.04),(0,-.015,-.27),.028,.040),.03);pump=lambda p:rbox(p,(0,.022,.31),(.036,.030,.07),.024)+.0025*np.sin(p[:,2]*190)
    g=lambda p:np.minimum(body(p),pump(p));add(b,1,body,(-.06,-.08,-.34),(.06,.11,.21),.006,3000,g);add(b,0,pump,(-.05,-.03,.22),(.05,.07,.40),.005,1100,g)
    horn=lambda p:smax(np.abs(np.hypot(p[:,0],p[:,1]-.062)-(.026+.050*np.clip((p[:,2]-.44)/.13,0,1)**2))-.005,np.maximum(.16-p[:,2],p[:,2]-.57),.004);add(b,2,horn,(-.10,-.04,.14),(.10,.16,.59),.005,3800,g);add(b,3,lambda p:cyl(p,.0,.10,0,.108,.020),(-.03,.08,-.03),(.03,.14,.13),.0045,600,g);add(b,4,lambda p:np.minimum(guard(p,.045),torus(p,(0,.062,.2),.030,.006,2)),(-.05,-.07,0),(.05,.11,.22),.004,800,g);return b
def launcher():
    b=Bag();tubeo=lambda p:smax(np.abs(np.hypot(p[:,0],p[:,1]-.09)-(.066+.018*np.clip((p[:,2]-.42)/.1,0,1)))-.008,np.maximum(-.36-p[:,2],p[:,2]-.54),.006);g=lambda p:np.minimum(tubeo(p),grip(p))
    add(b,0,tubeo,(-.12,-.02,-.39),(.12,.20,.57),.0065,5200,g);add(b,1,lambda p:np.minimum(grip(p-V(0,.01,0)),grip(p-V(0,.012,.22),0,.09)),(-.04,-.13,-.09),(.04,.04,.31),.005,1500,g);add(b,3,lambda p:ell(p,(0,.09,.47),(.056,.056,.085)),(-.07,.02,.37),(.07,.16,.57),.006,900,g)
    add(b,4,lambda p:np.minimum.reduce([torus(p,(0,.09,z),.076 if z<.4 else .092,.009,2) for z in(-.34,-.1,.18,.53)]+[guard(p,.052),rbox(p,(-.085,.13,.10),(.014,.030,.045),.010)]),(-.13,-.07,-.38),(.13,.21,.57),.006,3200,g);return b
def magnet(): # horseshoe magnet on a pistol grip
    b=Bag();A=lambda p:np.concatenate([np.abs(p[:,:1]),p[:,1:]],1)
    def u(p):
        q=A(p);z=p[:,2]-.105;x=np.where(z>0,np.abs(q[:,0]-.078),np.abs(np.hypot(q[:,0],z)-.078));y=np.abs(p[:,1]-.055);return smax(smax(x-.027,y-.024,.016),np.maximum(p[:,2]-.300,-9),.006)
    body=lambda p:smax(u(p),p[:,2]-.232,.003);tips=lambda p:smax(u(p)-.0025,.229-p[:,2],.003);hub=lambda p:smin(rbox(p,(0,.045,.005),(.024,.030,.05),.018),ell(p,(0,.05,-.035),(.026,.030,.03)),.02);g=lambda p:np.minimum.reduce([u(p),grip(p),hub(p)])
    add(b,0,body,(-.12,.01,-.02),(.12,.10,.24),.0045,3200,g);add(b,2,tips,(-.12,.01,.22),(.12,.10,.32),.004,1300,g);add(b,1,lambda p:np.minimum(grip(p),hub(p)),(-.04,-.13,-.09),(.04,.10,.08),.0045,1700,g)
    add(b,3,lambda p:np.minimum(cap(p,(0,.055,.05),(0,.055,.10),.021),sph(p,(0,.055,.115),.030)),(-.05,0,.02),(.05,.11,.16),.0042,800,g);add(b,4,lambda p:np.minimum.reduce([guard(p,.05)]+[torus(p,(0,.055,z),.022,.0065,2) for z in(.058,.074,.090)]+[torus(p-V(s*.078,0,0),(0,.055,.205),.036,.006,2,(1,.9,1)) for s in(-1,1)]),(-.13,-.07,-.01),(.13,.11,.23),.003,2200,g);return b
def gum(): # bubble-gum launcher with a gumball tank on top
    b=Bag();body=lambda p:smin(smin(rbox(p,(0,.045,.05),(.028,.032,.10),.022),cyl(p,.08,.20,0,.05,.033),.02),smax(np.hypot(p[:,0],p[:,2]-.02)-.040,np.abs(p[:,1]-.095)-.022,.01),.016);tank=lambda p:sph(p,(0,.175,.02),.074);g=lambda p:np.minimum.reduce([body(p),grip(p),tank(p)])
    add(b,0,body,(-.06,0,-.08),(.06,.13,.26),.0048,2800,g);add(b,1,grip,(-.04,-.13,-.09),(.04,.02,.09),.0045,1100,g)
    add(b,3,lambda p:np.minimum(sph(p,(0,.175,.02),.068),np.min([ln(p-V(*c))-.020 for c in [(np.sin(a*2.4)*np.sqrt(1-(1-2*(a+.5)/26)**2)*.058,.175+(1-2*(a+.5)/26)*.058,.02+np.cos(a*2.4)*np.sqrt(1-(1-2*(a+.5)/26)**2)*.058) for a in range(26)]],0)),(-.10,.08,-.08),(.10,.27,.12),.0046,3400,g)
    add(b,2,lambda p:np.minimum(smax(np.abs(np.hypot(p[:,0],p[:,1]-.05)-(.030+.030*np.clip((p[:,2]-.20)/.09,0,1)**2))-.005,np.maximum(.18-p[:,2],p[:,2]-.30),.004),smax(np.hypot(p[:,0],p[:,2]-.02)-.030,np.abs(p[:,1]-.262)-.010,.006)),(-.08,-.03,-.04),(.08,.29,.32),.0042,2600,g);add(b,4,lambda p:np.minimum(guard(p,.052),torus(p,(0,.112,.02),.052,.007,1)),(-.07,-.07,-.05),(.07,.13,.09),.0038,1200,g);return b
if __name__=='__main__':
    o={k:pack(f()) for k,f in dict(inflator=pistol,chatterbox=smg,apology=shotgun,party=launcher,magnet=magnet,gum=gum).items()};s=json.dumps(o,separators=(',',':'));open('../site/js/guns.js','w').write('export default '+s);print({k:v['n'] for k,v in o.items()},len(s)//1024,'KB')
