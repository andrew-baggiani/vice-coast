import sys; from paths import *
import numpy as np
def section(V,T,p,d,rad=.2):
    """points where the plane through p with normal d cuts the mesh, near p"""
    p=np.asarray(p,float); d=np.asarray(d,float); d=d/np.linalg.norm(d); h=(V-p)@d; S=[]
    for a,b in ((0,1),(1,2),(2,0)):
        i,j=T[:,a],T[:,b]; k=(h[i]>0)!=(h[j]>0); t=h[i[k]]/(h[i[k]]-h[j[k]]); q=V[i[k]]+(V[j[k]]-V[i[k]])*t[:,None]; S.append(q)
    S=np.concatenate(S); return S[np.linalg.norm(S-p,axis=1)<rad]
def centre(V,T,p,d,rad=.2,it=6):
    p=np.asarray(p,float)
    for _ in range(it):
        S=section(V,T,p,d,rad)
        if len(S)<4: return None,None
        lo,hi=S.min(0),S.max(0); c=(lo+hi)/2; dd=np.asarray(d,float)/np.linalg.norm(d); c=c-((c-p)@dd)*dd; p=c
    return p,(hi-lo)
if __name__=='__main__':
    for n in ('cal','wren'):
        z=np.load(n+'.npz'); V,T=z['V'],z['T']; print(n)
        for y in (1.55,1.58,1.60,1.62,1.64,1.66,1.68,1.70):
            S=section(V,T,(0,y,0),(0,1,0),.13); print(' neck y',y,'x',S[:,0].min().round(3),S[:,0].max().round(3),'z',S[:,2].min().round(3),S[:,2].max().round(3))
        for y in (1.0,1.1,1.2,1.3,1.4,1.45,1.5):
            S=section(V,T,(0,y,0),(0,1,0),.22); print(' torso y',y,'x',S[:,0].min().round(3),S[:,0].max().round(3),'z',S[:,2].min().round(3),S[:,2].max().round(3))
        for x in (-1,1):
            A=dict(cal=[(.25,1.42),(.30,1.32),(.335,1.25),(.40,1.13),(.44,1.055),(.462,1.015)],wren=[(.21,1.40),(.26,1.30),(.305,1.205),(.36,1.115),(.41,1.035),(.432,1.0)])[n]
            for i,(a,b) in enumerate(A): q=A[min(i+1,len(A)-1)]; r=A[max(i-1,0)]; d=(x*(q[0]-r[0]),q[1]-r[1],0); c,e=centre(V,T,(x*a,b,-.02),d,.085); print(' arm',x,(a,b),c.round(3),e.round(3))
            for y in (.75,.65,.53,.45,.35,.25,.15,.12): c,e=centre(V,T,(x*.14,y,-.05),(0,1,0),.13); print(' leg',x,y,c.round(3),e.round(3))
