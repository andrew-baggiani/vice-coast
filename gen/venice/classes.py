# colour of every map pixel -> kind of surface
import cv2, numpy as np
from scipy import ndimage as ndi
K={'land':(224,223,223),'water':(170,211,223),'bld':(217,208,201),'bldedge':(197,183,172),'church':(181,166,154),'road':(255,255,255),'main':(252,214,164),'sec':(247,250,191),'shop':(242,218,217),'ind':(235,219,232),'park':(200,250,204),'grass':(205,235,176),'dune':(222,252,225),'pitch':(136,224,190),'sand':(246,234,186),'plain':(242,239,233),'school':(255,255,229),'lot':(238,238,238),'edge':(187,187,187),'text':(20,20,20),'trail':(250,128,114),'wood':(173,209,158),'tree':(168,206,162)}
names=list(K)
def classify(im):
    a=im.reshape(-1,3).astype(np.int32); best=np.full(len(a),1<<30); cl=np.zeros(len(a),np.uint8)
    for i,n in enumerate(names):
        d=((a-np.array(K[n]))**2*np.array([2,4,3])).sum(1); m=d<best; best[m]=d[m]; cl[m]=i
    return cl.reshape(im.shape[:2]), best.reshape(im.shape[:2])
if __name__=='__main__':
    im=cv2.imread('map.png')[:,:,::-1]; cl,d=classify(im); np.save('cl.npy',cl); np.save('cd.npy',np.minimum(d,65535).astype(np.uint16))
    for i,n in enumerate(names): print(n,(cl==i).sum())
