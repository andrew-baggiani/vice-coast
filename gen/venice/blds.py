# building outlines -> a few turned rectangles each
import cv2,numpy as np,json,math
from scipy import ndimage as ndi
from classes import names as CN
MPP=156543.03392*math.cos(math.radians(27.0994))/2**18/(1527/1920); OX,OZ=1720.,1553.
im=cv2.imread('map.png')[:,:,::-1].astype(np.int16)
from net import inside; H,W=im.shape[:2]
fill=np.abs(im-np.array([217,208,201])).max(2)<=6; ch=np.abs(im-np.array([195,181,171])).max(2)<=5
ch=cv2.morphologyEx(ch.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))>0; ch=(cv2.dilate(ch.astype(np.uint8),np.ones((5,5),np.uint8))>0)&(np.abs(im-np.array([195,181,171])).max(2)<=12) # places of worship are darker
dark=(im.max(2)<150)|((im.max(2)-im.min(2))>45)
# closing over lettering and icons: only inside something that is building all round
def closed(m,r):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r)); return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,k)>0
base=fill|ch
c3=ndi.binary_fill_holes(cv2.morphologyEx(base.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2),np.uint8))>0)
lab,n=ndi.label(base); sz=ndi.sum(base,lab,range(1,n+1)); print(n,'patches')
big=np.isin(lab,1+np.nonzero(sz>=25)[0])
# outline colour between touching buildings keeps them apart; lettering is bridged only where the bridge is not outline coloured
edge=(np.abs(im-np.array([194,181,170])).max(2)<=16)&~ch
cand=closed(big,17)&~big&~edge
gap=closed(big,17)&~big; gap&=~closed(~closed(big,17),1)
cl=np.load('cl.npy'); cd=np.load('cd.npy'); road=cv2.dilate(np.load('rd.npy').astype(np.uint8),np.ones((3,3),np.uint8))>0
ground=np.isin(cl,[CN.index(k) for k in ('land','water','shop','ind','park','grass','dune','pitch','sand','plain','school','lot','wood')])&(cd<420)
ink=((im.max(2)<150)|((im.max(2)-im.min(2))>62))&~ground&~road # letters and icons
text=(cv2.dilate(ink.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))>0)&gap&~ground&~road
m=big|(text&gap)
m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
lab,n=ndi.label(m); sl=ndi.find_objects(lab); print(n,'buildings')
def rects(mask,maxn=5):
    """mask at .5 px, axis aligned. Greedy largest rectangles until 95 % is covered"""
    out=[]; left=mask.copy(); tot=mask.sum(); 
    while len(out)<maxn and left.sum()>.045*tot:
        # largest rectangle inside the whole mask that covers most of what is left
        best=(0,None,0); hgt=np.zeros(mask.shape[1],int); hl=np.cumsum(np.cumsum(left.astype(np.int64),0),1); hl=np.pad(hl,((1,0),(1,0)))
        for y in range(mask.shape[0]):
            hgt=np.where(mask[y],hgt+1,0); st=[]
            for x in range(mask.shape[1]+1):
                h=hgt[x] if x<mask.shape[1] else 0; s=x
                while st and st[-1][1]>=h:
                    sx,sh=st.pop(); a=(x-sx)*sh
                    if a>best[0]*.9:
                        y0=y-sh+1; g=hl[y+1,x]-hl[y0,x]-hl[y+1,sx]+hl[y0,sx]; v=g+.06*a
                        if v>best[0]: best=(v,(sx,y0,x,y+1),g)
                    s=sx
                st.append((s,h))
        if not best[1] or out and best[2]<max(.06*tot,14): break
        x0,y0,x1,y1=best[1]
        if min(x1-x0,y1-y0)<3 : 
            if out: break
        out.append(best[1]); left[y0:y1,x0:x1]=0
    return out
B=[]
for i,s in enumerate(sl):
    q=np.pad(lab[s]==i+1,3); a=q.sum(); 
    if a<30: continue
    y0,x0=s[0].start-3,s[1].start-3; cx,cy=x0+q.shape[1]/2,y0+q.shape[0]/2
    if not inside([cx,cy])[0]: continue
    q8=cv2.dilate(q.astype(np.uint8),np.ones((3,3),np.uint8),iterations=1)&1 # the outline belongs to the building
    # main direction from the outline
    u=cv2.resize(q.astype(np.float32),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); u=cv2.GaussianBlur(u,(5,5),0); cs,_=cv2.findContours((u>.5).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=len)
    ap=cv2.approxPolyDP(c,2.2,True)[:,0,:].astype(float); d=np.roll(ap,-1,0)-ap; L=np.hypot(*d.T); th=np.arctan2(d[:,1],d[:,0]); z=(L**1.6*np.exp(4j*th)).sum(); ang=np.angle(z)/4; 
    # turn it upright at half a map pixel and cut it into rectangles
    R=np.array([[math.cos(ang),math.sin(ang)],[-math.sin(ang),math.cos(ang)]]); pts=c[:,0,:]/2.-np.array([q.shape[1],q.shape[0]])/2.; r=pts@R.T; lo,hi=r.min(0),r.max(0); S=int(math.ceil((hi-lo).max()*2))+6
    M=np.zeros((S,S),np.uint8); cv2.fillPoly(M,[np.round((r-lo)*2+3).astype(np.int32)],1); 
    # tiny houses need no parts
    rc=rects(M,1 if a*MPP**2<60 else 4 if a*MPP**2<700 else 9); 
    if not rc: continue
    P=[]
    for (ax,ay,bx,by) in rc:
        w=(bx-ax)/2+.9; h=(by-ay)/2+.9; mx=((ax+bx)/2-3)/2+lo[0]-.0; my=((ay+by)/2-3)/2+lo[1]; v=np.array([mx,my])@R; P.append([(v[0]+cx-OX)*MPP,(v[1]+cy-OZ)*MPP,w*MPP,h*MPP])
    cov=sum(p[2]*p[3] for p in P); B.append(dict(a=ang,p=P,area=a*MPP**2,ch=float(ch[s][lab[s]==i+1].mean()),x=(cx-OX)*MPP,z=(cy-OZ)*MPP))
print(len(B),'kept',sum(len(b['p']) for b in B),'parts'); json.dump(B,open('blds.json','w'))
ar=np.array([b['area'] for b in B]); print(np.percentile(ar,[5,25,50,75,95,99]))
o=cv2.imread('map.png'); o=(o*.5+127).astype(np.uint8); o=cv2.resize(o,None,fx=2,fy=2)
for b in B:
    for x,z,w,h in b['p']:
        cs,sn=math.cos(b['a']),math.sin(b['a']); q=[(x+(i*w/2)*cs-(j*h/2)*sn,z+(i*w/2)*sn+(j*h/2)*cs) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]; cv2.polylines(o,[np.array([((u/MPP+OX)*2,(v/MPP+OZ)*2) for u,v in q],np.int32)],True,(0,0,200),2)
cv2.imwrite('/tmp/v_b1.jpg',o[2600:3700,3300:5100],[1,88]); cv2.imwrite('/tmp/v_b2.jpg',o[1500:2600,900:2700],[1,88]); cv2.imwrite('/tmp/v_b3.jpg',o[11600:12500,3000:4600],[1,88])
