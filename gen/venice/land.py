# what the ground is made of, 2 m per point, and how far away the shore is
import cv2,numpy as np,math,json
from scipy import ndimage as ndi
from classes import names as CN
MPP=156543.03392*math.cos(math.radians(27.0994))/2**18/(1527/1920); OX,OZ=1720.,1553.
X0,Z0,NX,NZ,ST=-1400.,-1060.,1800,2400,2.
im=cv2.imread('map.png')[:,:,::-1].astype(np.int16); have=cv2.imread('have.png',0)>0; I={n:i for i,n in enumerate(CN)}
a=lambda *c:np.array(c); near=lambda c,t:np.abs(im-a(*c)).max(2)<=t
water=near((170,211,223),7); sand=near((246,234,186),14); dune=near((222,252,225),5); golf=near((222,246,192),5); runway=near((187,186,204),7); apron=near((218,218,224),4)&~near((220,220,220),3)
H,W=water.shape; k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); cl_=lambda m,n:cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,k(n))>0; op=lambda m,n:cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,k(n))>0
# ---- sea, bay and waterway: every place without a picture west of the island is sea
w=water|(~have&(np.arange(W)[None]<np.interp(np.arange(H),[0,4500,7108],[60,1300,1950])[:,None])); 
w=cl_(w,15); w=op(w,5); 
# the waterway runs on under the bridges
P=lambda *q:np.array(q,np.int32)
u=w.astype(np.uint8); cv2.fillPoly(u,[P((3000,1500),(3095,1500),(3115,1640),(3028,1640))],1); cv2.fillPoly(u,[P((2540,905),(2660,940),(2650,1085),(2560,1040),(2545,1000))],1); cv2.fillPoly(u,[P((4608,4985),(4695,4985),(4697,5175),(4612,5175))],1); w=u>0
# gaps in the map picture along the waterway in the south
cv2.fillPoly(u,[P((4612,5150),(4697,5150),(4697,5300),(4612,5300))],1); cv2.fillPoly(u,[P((4585,6600),(4690,6600),(4640,7108),(4500,7108))],1); w=u>0
lab,n=ndi.label(w); sz=ndi.sum(w,lab,range(1,n+1)); big=np.isin(lab,1+np.nonzero(sz>2600)[0]); pool=w&~big
lab,n=ndi.label(pool); ob=ndi.find_objects(lab); sz=ndi.sum(pool,lab,range(1,n+1)); pools=[]
from net import inside
for i,s in enumerate(ob):
    if not 25<sz[i]<2600: continue
    m=(lab[s]==i+1).astype(np.uint8); c=max(cv2.findContours(np.pad(m,2),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len); (cx,cy),(pw,ph),an=cv2.minAreaRect(c); cx+=s[1].start-2; cy+=s[0].start-2
    if inside([cx,cy])[0] and min(pw,ph)*MPP>2.2 and max(pw,ph)<5*min(pw,ph): pools.append([round((cx-OX)*MPP,1),round((cy-OZ)*MPP,1),round((pw+1)*MPP,1),round((ph+1)*MPP,1),round(math.radians(an),2)])
print(len(pools),'pools'); json.dump(pools,open('pools.json','w'))
# islets smaller than a boat are lettering
lab,n=ndi.label(~big); sz=ndi.sum(~big,lab,range(1,n+1)); big|=np.isin(lab,1+np.nonzero(sz<900)[0])
# ---- kinds of ground
cl=np.load('cl.npy'); G=np.zeros((H,W),np.uint8)
KD={'lawn':1,'park':2,'sand':3,'dune':4,'lot':5,'pave':6,'field':7,'wood':8,'court':9,'runway':10,'golf':11,'dirt':12}
def put(m,name,close=0): G[(cl_(m,close) if close else m)]=KD[name]
put(cl==I['land'],'lawn'); put((cl==I['shop']),'pave'); put(cl==I['ind'],'pave'); put(near((242,239,233),4),'dirt'); put(cl==I['school'],'field'); put(cl==I['grass'],'park'); put(cl==I['park'],'park'); put(golf,'golf',9); put(dune,'dune',5); put(cl==I['pitch'],'court'); xl=np.interp(np.arange(H),[0,1000,2000,3000,4000,4500,5200,5800,6400,7108],[0,130,520,850,1130,1290,1500,1700,1900,2150])[:,None]; put(sand&(np.arange(W)[None]<xl),'sand',9); put(sand&cl_(golf,15)&(np.arange(H)[:,None]>5000)&(np.arange(W)[None]>1800),'sand'); put(cl==I['wood'],'wood',9); put(near((168,209,160),12)|near((196,214,170),6)|near((173,209,158),8),'wood',11); put(near((238,238,238),4),'lot'); put(runway,'runway',5); put(apron,'runway')
unk=(G==0); i=ndi.distance_transform_edt(unk,return_distances=False,return_indices=True); G=G[i[0],i[1]] # roads, houses and letters take the kind of their surroundings
# the airport's own ground is grass between the runways
air=near((233,231,226),4); G[cl_(air,9)&(np.arange(H)[:,None]>5000)&(G!=KD['runway'])]=KD['field']
G[(G==KD['dirt'])&(np.arange(H)[:,None]>5000)]=KD['field']
# ---- to the game's grid
yy,xx=np.meshgrid((Z0+(np.arange(NZ)+.5)*ST)/MPP+OZ,(X0+(np.arange(NX)+.5)*ST)/MPP+OX,indexing='ij'); xi=np.round(xx).astype(int); yi=np.round(yy).astype(int); ok=(xi>=0)&(xi<W)&(yi>=0)&(yi<H); xi=np.clip(xi,0,W-1); yi=np.clip(yi,0,H-1)
f=cv2.GaussianBlur(big.astype(np.float32),(0,0),1.6); sd=ndi.distance_transform_edt(f<.5)-ndi.distance_transform_edt(f>=.5); sd=(sd-np.sign(sd)*.5)*MPP
S=sd[yi,xi]; g=G[yi,xi]; west=xx<np.interp(yy,[0,4500,7108],[60,1300,1950]); S=np.where(~ok&west,-60,np.where(~ok,60,S)); g=np.where(~ok,KD['lawn'],g)
# majority of 3 x 3 against specks
cnt=np.stack([cv2.blur((g==v).astype(np.float32),(5,5))+.6*cv2.blur((g==v).astype(np.float32),(3,3)) for v in range(14)],0); g=cnt.argmax(0).astype(np.uint8)
np.save('S.npy',S.astype(np.float32)); np.save('G.npy',g); print('land kinds',{n:int((g[S>0]==v).sum()*4/1e4) for n,v in KD.items()},'hectares')
pal=np.array([[90,150,170],[150,160,120],[120,160,90],[226,206,150],[170,180,120],[110,110,112],[180,172,160],[150,170,100],[70,100,60],[90,130,110],[90,90,100],[140,175,95],[190,180,160],[255,0,0]],np.uint8)
o=pal[g]; o[S<0]=(80,150,175); cv2.imwrite('/tmp/v_land.jpg',cv2.resize(o,None,fx=.7,fy=.7,interpolation=cv2.INTER_AREA)[:,:,::-1],[1,90])
