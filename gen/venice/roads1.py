import cv2, numpy as np
from scipy import ndimage as ndi
from skimage.morphology import skeletonize, remove_small_objects
from classes import names
cl=np.load('cl.npy'); cd=np.load('cd.npy'); I={n:i for i,n in enumerate(names)}
im=cv2.imread('map.png')[:,:,::-1].astype(np.int16)
white=(im.min(2)>=247)&(im.max(2)-im.min(2)<=6)
main=(cl==I['main'])&(cd<2600); sec=np.zeros(cl.shape,bool)
rd=white|main|sec
# lettering and arrows on the roads: dark or grey pixels completely surrounded by road
g=im.mean(2); dark=(g<215)&((im.max(2)-im.min(2))<60)
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
c=cv2.morphologyEx(rd.astype(np.uint8),cv2.MORPH_CLOSE,k(9))>0
fill=c&~rd&(dark|(cl==I['text'])|(cl==I['edge']))
r=rd|fill; r=cv2.morphologyEx(r.astype(np.uint8),cv2.MORPH_CLOSE,k(3))>0
r=cv2.morphologyEx(r.astype(np.uint8),cv2.MORPH_OPEN,k(3))>0
r=remove_small_objects(r,max_size=160)
np.save('rd.npy',r)
dt=ndi.distance_transform_edt(r); sk=skeletonize(r)
o=(im*.45+140).clip(0,255).astype(np.uint8); o[r]=(255,255,255); o[main&r]=(255,220,160); 
wide=sk&(dt>3.6); o[sk]=(60,120,255); o[wide]=(255,0,0)
cv2.imwrite('/tmp/v_r1.png',o[1100:1900,1000:2500][:,:,::-1]); cv2.imwrite('/tmp/v_r2.png',o[600:1400,150:1650][:,:,::-1]); print(np.percentile(dt[sk],[5,25,50,75,95]))
