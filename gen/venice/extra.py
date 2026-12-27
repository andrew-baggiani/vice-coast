# pavements along the streets (dotted red on the map), traffic lights, single trees
import cv2,numpy as np,json,math,pickle
from net import MPP,OX,OZ
im=cv2.imread('map.png')[:,:,::-1].astype(np.int16); red=((im[...,0]-im[...,1])>26)&((im[...,0]-im[...,2])>18)&(im[...,0]>200)&(np.abs(im-np.array([252,214,164])).max(2)>14); red=cv2.dilate(red.astype(np.uint8),np.ones((2,2),np.uint8))>0
net=json.load(open('net.json')); N=np.array(net['nodes']); L=[]; px=lambda p:np.c_[p[:,0]/MPP+OX,p[:,1]/MPP+OZ]; tot=0
for e in net['edges']:
    p=np.vstack([N[e[0]],np.array(e[6]).reshape(-1,2),N[e[1]]]); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; f=0
    if e[3]>0 and d[-1]>14:
        t=np.arange(6,d[-1]-6,1.2); q=np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]; a=np.c_[np.interp(t+1,d,p[:,0]),np.interp(t+1,d,p[:,1])]-np.c_[np.interp(t-1,d,p[:,0]),np.interp(t-1,d,p[:,1])]; a/=np.maximum(np.hypot(*a.T),1e-6)[:,None]; nr=np.c_[-a[:,1],a[:,0]]
        for k,s in ((0,1),(1,-1)): # 0 = right hand side when going from a to b (x east, z south)
            b=0
            for o in np.arange(e[4]/2+.6,e[4]/2+7.5,.6):
                u=np.round(px(q+nr*s*o)).astype(int); u[:,0]=np.clip(u[:,0],0,im.shape[1]-1); u[:,1]=np.clip(u[:,1],0,im.shape[0]-1); b=max(b,red[u[:,1],u[:,0]].mean())
            if b>.22: f|=1<<k
        tot+=d[-1]*bin(f).count('1')
    L.append(f)
print('pavement',round(tot/1000,1),'km')
LIGHTS=[(1708,1541),(1708,1565),(1734,1541),(1734,1565),(2573,1398),(2572,1543),(2573,1570),(2573,1720),(2569,2184),(2566,2510),(2564,2866),(2564,2890),(2600,545),(2690,3382),(3715,4310),(3895,1562)]
S=[]
for x,y in LIGHTS:
    v=np.array([(x-OX)*MPP,(y-OZ)*MPP]); d=np.hypot(*(N-v).T); i=int(np.argmin(d)); print((x,y),i,round(float(d[i]),1),end=' '); 
    if d[i]<25: S.append(i)
json.dump(dict(walk=L,lights=sorted(set(S))),open('extra.json','w')); print()
