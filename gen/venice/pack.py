# everything the game needs to know about the town, small: site/js/venice/data.js and site/tex/venice/land.webp
import json,math,numpy as np,base64,os,sys
from PIL import Image
from net import MPP,OX,OZ
SITE=os.environ.get('SITE',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','site','')); os.makedirs(SITE+'js/venice',exist_ok=True); os.makedirs(SITE+'tex/venice',exist_ok=True)
net=json.load(open('net.json')); ex=json.load(open('extra.json')); B=json.load(open('blds.json')); pools=json.load(open('pools.json')); S=np.load('S.npy'); G=np.load('G.npy'); cl=np.load('cl.npy')
from classes import names as CN
X0,Z0,ST=-1400.,-1060.,2.
KD={'lawn':1,'park':2,'sand':3,'dune':4,'lot':5,'pave':6,'field':7,'wood':8,'court':9,'runway':10,'golf':11,'dirt':12}; KN={v:k for k,v in KD.items()}
def kind(x,z): i=int((x-X0)/ST); j=int((z-Z0)/ST); return KN.get(int(G[j,i]),'lawn') if 0<=i<G.shape[1] and 0<=j<G.shape[0] else 'lawn'
def shore(x,z): i=int((x-X0)/ST); j=int((z-Z0)/ST); return float(S[j,i])
N=np.array(net['nodes']); seg=[]; 
for k,e in enumerate(net['edges']):
    p=np.vstack([N[e[0]],np.array(e[6]).reshape(-1,2),N[e[1]]])
    for a,b in zip(p[:-1],p[1:]): seg.append((*a,*b,k))
sg=np.array(seg); A=sg[:,:2]; D=sg[:,2:4]-A; L2=(D**2).sum(1)+1e-9; EK=sg[:,4].astype(int); CLS=np.array([e[3] for e in net['edges']]); WD=np.array([e[4] for e in net['edges']])
def street(q,streets=True):
    t=np.clip(((q-A)*D).sum(1)/L2,0,1); c=A+D*t[:,None]; d=np.hypot(*(c-q).T); 
    if streets: d=d+np.where(CLS[EK]==0,14,0)
    i=int(np.argmin(d)); return c[i],float(np.hypot(*(c[i]-q))),EK[i]
def tidy(P):
    """parts in the building's own frame: line up edges that nearly meet, drop parts that add nothing"""
    R=[[x-w/2,z-d/2,x+w/2,z+d/2] for x,z,w,d in P]
    for ax in (0,1):
        v=sorted((R[i][k],i,k) for i in range(len(R)) for k in (ax,ax+2)); g=[]
        for t in v:
            if g and t[0]-g[-1][0][0]<.95 and not any(i==t[1] for _,i,_ in g[-1]): g[-1].append(t)
            else: g.append([t])
        for c in g:
            m=sum(t[0]*((R[t[1]][2]-R[t[1]][0])*(R[t[1]][3]-R[t[1]][1])) for t in c)/sum(((R[t[1]][2]-R[t[1]][0])*(R[t[1]][3]-R[t[1]][1])) for t in c)
            for _,i,k in c: R[i][k]=m
    R=[r for r in R if r[2]-r[0]>1.2 and r[3]-r[1]>1.2]; R.sort(key=lambda r:-(r[2]-r[0])*(r[3]-r[1])); out=[]
    x0=min(r[0] for r in R); z0=min(r[1] for r in R); W=int((max(r[2] for r in R)-x0)*4)+2; H=int((max(r[3] for r in R)-z0)*4)+2; m=np.zeros((H,W),bool)
    for r in R:
        s=(slice(int((r[1]-z0)*4),max(int((r[3]-z0)*4),1)),slice(int((r[0]-x0)*4),max(int((r[2]-x0)*4),1))); new=(~m[s]).sum()/16.; ar=(r[2]-r[0])*(r[3]-r[1])
        if out and (new<6 or new<.22*ar and new<14): continue
        m[s]=True; out.append(r)
    return out
mob=[(2010,290,2480,700),(2950,2850,4200,3720),(2850,3800,3130,4260),(2600,180,3060,960)]
rows=[]; cnt={}
for b in B:
    c,s=math.cos(b['a']),math.sin(b['a']); cx,cz=b['x'],b['z']; P=[]
    for x,z,w,d in b['p']: u=x-cx; v=z-cz; P.append((u*c+v*s,-u*s+v*c,w,d)) # own frame: turned back by a
    R=tidy(P)
    if not R: continue
    ar=b['area']; px,py=cx/MPP+OX,cz/MPP+OZ; k=kind(cx,cz); x0=min(r[0] for r in R); x1=max(r[2] for r in R); z0=min(r[1] for r in R); z1=max(r[3] for r in R); ww,dd=x1-x0,z1-z0
    near=cl[max(int(py)-40,0):int(py)+41:4,max(int(px)-40,0):int(px)+41:4]; ind=(near==CN.index('ind')).mean()>.18
    if b['ch']>.5: t='church'
    elif any(a<px<c_ and b_<py<d_ for a,b_,c_,d_ in mob) and ar<175 and max(ww,dd)>1.25*min(ww,dd): t='mobile'
    elif ar<38: t='shed'
    elif k=='field' and cz>2150: t='hangar'
    elif k=='field' or k=='court': t='school'
    elif ind: t='works'
    elif k in('pave','lot','dirt') : t='box' if ar>1500 else 'shop'
    elif k in('dune','sand') and ar>60: t='pav'
    else: t='flats' if ar>430 or ar>330 and max(ww,dd)>2.3*min(ww,dd) else 'house'
    h=int((abs(cx)*7.3+abs(cz)*3.1)%97); st=1
    if t=='house': st=2 if h<20 else 1
    if t=='flats': st=2+(h%2 if shore(cx,cz)<0 else 0)
    if t=='flats' and -1150<cx and cx<np.interp(cz,[-700,0,1000,2000],[-800,-790,-560,-260]) and ar>380: st=3+h%4 # the tall ones stand by the Gulf
    if t=='shop': st=1+(h%5<2)
    if t in('school','works','box','hangar','church'): st=1
    # which side looks at the street, and where along it the biggest front part is
    best=None
    for i,r in enumerate(R):
        for q,(mx,mz,nx,nz,wd) in enumerate((((r[0]+r[2])/2,r[3],0,1,r[2]-r[0]),(r[2],(r[1]+r[3])/2,1,0,r[3]-r[1]),((r[0]+r[2])/2,r[1],0,-1,r[2]-r[0]),(r[0],(r[1]+r[3])/2,-1,0,r[3]-r[1]))):
            if wd<2.4: continue
            # not inside another part
            tx,tz=mx+nx*.6,mz+nz*.6
            if any(j!=i and o[0]<tx<o[2] and o[1]<tz<o[3] for j,o in enumerate(R)): continue
            wx,wz=cx+mx*c-mz*s,cz+mx*s+mz*c; p,d,e=street(np.array([wx,wz])); vx,vz=p[0]-wx,p[1]-wz; n=(nx*c-nz*s,nx*s+nz*c); f=(vx*n[0]+vz*n[1])/max(d,1e-3); sc=f*10-d*.35+min(wd,14)*.12
            if best is None or sc>best[0]: best=(sc,i,q,d,e)
    if best is None: best=(0,0,0,20,0)
    cnt[t]=cnt.get(t,0)+1; rows.append((t,st,b['a'],cx,cz,best[1],best[2],min(best[3],99),R))
print(cnt,'parts',sum(len(r[8]) for r in rows)); T=['house','flats','shop','box','mobile','school','church','hangar','shed','works','pav']
o16=[]; o8=[]
for t,st,a,cx,cz,i,q,d,R in rows:
    a=(a+math.pi)%(2*math.pi)-math.pi; o8+= [T.index(t)|st<<4, len(R)|q<<4, i, int(d)]; o16+=[round(a*10000),round(cx*10),round((cz-1500)*10)]
    for r in R: o16+=[round(v*50) for v in r]
enc=lambda v,ty: base64.b64encode(np.array(v,ty).tobytes()).decode()
e16=[]; e8=[]
for k,e in enumerate(net['edges']):
    e16+=[e[0],e[1],e[2],len(e[6])//2]+[round(v*10) if j%2==0 else round((v-1500)*10) for j,v in enumerate(e[6])]; e8+=[e[3],round(e[4]*10),e[5],ex['walk'][k]]
js='// Venice, Florida: streets, buildings and pools. Made by gen/venice/pack.py from the street map. Map data © OpenStreetMap contributors, ODbL 1.0 (openstreetmap.org/copyright)\n'
js+='export default '+json.dumps(dict(names=net['names'],types=T,nodes=enc([round(v*10) if j==0 else round((v-1500)*10) for n in net['nodes'] for j,v in enumerate(n)],'<i2'),e16=enc(e16,'<i2'),e8=enc(e8,'u1'),lights=ex['lights'],b16=enc(o16,'<i2'),b8=enc(o8,'u1'),pools=pools),ensure_ascii=False,separators=(',',':'))+';\n'
open(SITE+'js/venice/data.js','w').write(js)
im=np.zeros((*S.shape,3),np.uint8); im[...,0]=G; im[...,1]=np.clip(np.round(S*4)+128,0,255); Image.fromarray(im).save(SITE+'tex/venice/land.webp',lossless=True,quality=100,method=6,exact=True)
print(os.path.getsize(SITE+'js/venice/data.js')//1024,'KB data',os.path.getsize(SITE+'tex/venice/land.webp')//1024,'KB land',S.shape)
