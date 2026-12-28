import sys; from paths import *
import numpy as np
from sect import centre
def limb(V,T,q,x,d,r): c,e=centre(V,T,(x*q[0],q[1],q[2] if len(q)>2 else -.02),(x*d[0],d[1],d[2] if len(d)>2 else 0),r); return c
def tips(V,T,F): # finger joints: x and y read off the picture, z from the middle of the finger there
    o={}
    for f,p in F.items():
        p=np.array(p,float)
        for s,x in (('l',1),('r',-1)):
            for i in range(len(p)):
                a=p[max(i-1,0)]; b=p[min(i+1,len(p)-1)]; d=b-a; q=p[i]*(x,1); D=np.array([d[0]*x,d[1],0]); near=V[np.hypot(V[:,0]-q[0],V[:,1]-q[1])<.02]; z0=np.median(near[:,2]) if len(near) else .05; r=.022 if i==0 else .013
                c=None
                if i<len(p)-1:
                    for zz in (z0,z0+.01,z0-.01,z0+.02,z0-.02): 
                        c,_=centre(V,T,(q[0],q[1],zz),D,r,1)
                        if c is not None: break
                o[f'{f}_0{i+1}_{s}']=np.array([q[0],q[1],c[2] if c is not None and i else z0]) if c is None or i==0 else np.array([.5*(c[0]+q[0]),.5*(c[1]+q[1]),c[2]])
    return o
def cal():
    z=np.load(WK+'cal.npz'); V,T=z['V'],z['T']; t={}
    for s,x in (('l',1),('r',-1)):
        ox=.003 if x>0 else -.003
        t['upperarm_'+s]=np.array([x*.205+.002,1.500,-.030]); t['lowerarm_'+s]=limb(V,T,(.333,1.250),x,(.126,-.24),.085); t['hand_'+s]=limb(V,T,(.462,1.015),x,(.12,-.22),.07); t['thigh_'+s]=np.array([x*.092,.965,.0]); k=limb(V,T,(.137,.53,-.05),x,(0,1),.13); t['calf_'+s]=k+(0,0,.012); a=limb(V,T,(.155,.13,-.07),x,(0,1),.13); t['foot_'+s]=np.array([a[0],.092,-.085]); t['ball_'+s]=np.array([a[0]+x*.036,.028,.062])
    t['neck_01']=np.array([.007,1.585,-.040]); t['head']=np.array([.010,1.690,-.012]); t['eye_l']=np.array([.0424,1.781,.080]); t['eye_r']=np.array([-.0223,1.781,.080])
    t.update(tips(V,T,dict(thumb=[(.477,1.0),(.503,.972),(.522,.955),(.5375,.9405)],index=[(.509,.925),(.528,.893),(.538,.872),(.5445,.851)],middle=[(.494,.925),(.508,.880),(.517,.853),(.5235,.827)],ring=[(.477,.922),(.483,.875),(.4865,.850),(.489,.827)],pinky=[(.4585,.918),(.4565,.880),(.4555,.862),(.4545,.845)]))); return t
def wren():
    z=np.load(WK+'wren.npz'); V,T=z['V'],z['T']; t={}
    for s,x in (('l',1),('r',-1)):
        ox=.007 if x>0 else 0
        t['upperarm_'+s]=np.array([x*.178+.004,1.462,-.040]); t['lowerarm_'+s]=limb(V,T,(.303,1.205),x,(.125,-.24),.085); t['hand_'+s]=limb(V,T,(.434,.998),x,(.12,-.2),.07); t['thigh_'+s]=np.array([x*.094,1.0,.0]); k=limb(V,T,(.146,.53,-.035),x,(0,1),.14); t['calf_'+s]=k+(0,0,.012); a=limb(V,T,(.17,.13,-.05),x,(0,1),.13); t['foot_'+s]=np.array([x*.166,.092,-.062]); t['ball_'+s]=np.array([x*.178,.028,.082])
    t['neck_01']=np.array([.016,1.535,-.045]); t['head']=np.array([.0245,1.640,-.015]); t['eye_l']=np.array([.070,1.713,.078]); t['eye_r']=np.array([-.0141,1.713,.078])
    t.update(tips(V,T,dict(thumb=[(.452,.985),(.487,.957),(.515,.940),(.538,.922)],index=[(.508,.905),(.523,.870),(.5325,.850),(.540,.831)],middle=[(.492,.903),(.505,.858),(.5125,.833),(.519,.808)],ring=[(.471,.898),(.481,.852),(.4865,.829),(.4905,.808)],pinky=[(.449,.892),(.4565,.855),(.4595,.837),(.460,.820)]))); return t
WHO=dict(cal=(18.5,dict(gender=1,age=.5,muscle=.68,weight=.5,height=.5,prop=.8),cal),wren=(17.4,dict(gender=0,age=.5,muscle=.62,weight=.50,height=.5,prop=.8,cup=.5,firm=.6),wren))
