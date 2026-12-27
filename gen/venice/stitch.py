# joins the pictures of the street map into one, in web-mercator pixels at zoom 18 (scaled .795). Pixel 0,0 stays the corner of picture A1
import cv2, math, numpy as np
S=1527/1920; Z=256*2**18; W,H=1920,992
def merc(lon,lat): return ((lon+180)/360*Z, (1-math.log(math.tan(math.radians(lat))+1/math.cos(math.radians(lat)))/math.pi)/2*Z)
C={}
for c,lo in {'A':-82.45650,'B':-82.44727,'C':-82.43805}.items():
  for r,la in {'1':27.10700,'2':27.10318,'3':27.09936,'4':27.09554,'5':27.09172}.items(): C[c+r]=(lo,la,18)
for k,(c,r) in {k:(k[0],int(k[1:])) for k in 'a6 b6 c6 d6 a7 b7 c7 d7 b8 c8 d8 b9 b10 b11'.split()}.items(): C[k]=({'a':-82.45923,'b':-82.45,'c':-82.44077,'d':-82.43154}[c],{6:27.0879,7:27.08408,8:27.08026,9:27.07644,10:27.07262,11:27.0688}[r],18)
C['z17']=(-82.43700,27.07350,17)
o=merc(*C['A1'][:2]); ox=o[0]-W/2; oy=o[1]-(H-55)/2
pos={}
for k,(lo,la,z) in C.items():
  f=2 if z==17 else 1; x,y=merc(lo,la); pos[k]=((x-W/2*f-ox)*S,(y-(H-55)/2*f-oy)*S)
OW,OH=5230,7108
if __name__=='__main__':
  hd=round(55*S); out=np.zeros((OH,OW,3),np.uint8); have=np.zeros((OH,OW),np.uint8)
  order=['B3','A3','C3','B2','A2','C2','B4','A4','C4','B1','A1','C1','B5','A5','C5','b6','a6','c6','d6','b7','a7','c7','d7','b8','c8','d8','b9','b10','b11','z17']
  for k in order:
    im=cv2.imread(f'shots/{k}.jpg')[hd:]; f=2 if k=='z17' else 1
    m=np.full(im.shape[:2],255,np.uint8); m[:42,:282]=0; m[:290,1490:]=0; m[-42:,:82]=0; m[-18:,1175:]=0; m[-1:]=0; m[:,-1:]=0
    if f==2: im=cv2.resize(im,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); m=cv2.resize(m,None,fx=2,fy=2,interpolation=cv2.INTER_NEAREST)
    x,y=pos[k]; bx,by=round(x),round(y); best=None
    def part(X,Y):
      x0,y0=max(0,X),max(0,Y); x1,y1=min(OW,X+im.shape[1]),min(OH,Y+im.shape[0]); return (slice(y0,y1),slice(x0,x1)),(slice(y0-Y,y1-Y),slice(x0-X,x1-X))
    if have.any():
      for dy in range(-3,4):
        for dx in range(-3,4):
          a,b=part(bx+dx,by+dy); h=(have[a]>0)&(m[b]>0)
          if h.sum()<500: continue
          e=np.abs(out[a][h][::7].astype(np.int16)-im[b][h][::7].astype(np.int16)).mean(); best=min(best,(e,dx,dy)) if best else (e,dx,dy)
    dx,dy=(best[1],best[2]) if best else (0,0); a,b=part(bx+dx,by+dy); print(k,best and (round(float(best[0]),2),dx,dy),end='  ')
    w=(m[b]>0)&(have[a]==0); t=out[a]; t[w]=im[b][w]; hh=have[a]; hh[w]=255
  cv2.imwrite('map.png',out); cv2.imwrite('have.png',have); print(out.shape)
