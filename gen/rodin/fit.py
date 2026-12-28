"""Puts the game's skeleton into a finished figure (one skin, arms out, palms forward), takes skin weights and face shapes from the CC0 base body,
and brings the figure into the rest pose every motion clip expects. All lengths in decimetres, like the base body."""
import sys; from paths import *
import numpy as np, mh
from pieces import BONES,BI,SWB,SHAPES,MORPHS
from sect import centre,section
from scipy.spatial import cKDTree
FING=[f for f in ('thumb','index','middle','ring','pinky')]
PAR={'pelvis':None,'spine_01':'pelvis','spine_02':'spine_01','spine_03':'spine_02','neck_01':'spine_03','head':'neck_01','eye_l':'head','eye_r':'head'}
for s in 'lr': PAR.update({f'clavicle_{s}':'spine_03',f'upperarm_{s}':f'clavicle_{s}',f'lowerarm_{s}':f'upperarm_{s}',f'hand_{s}':f'lowerarm_{s}',f'thigh_{s}':'pelvis',f'calf_{s}':f'thigh_{s}',f'foot_{s}':f'calf_{s}',f'ball_{s}':f'foot_{s}'}); PAR.update({f'{f}_0{i}_{s}':(f'{f}_0{i-1}_{s}' if i>1 else f'hand_{s}') for f in FING for i in (1,2,3)})
un=lambda v:v/np.linalg.norm(v)
def rot(ax,a): ax=un(np.asarray(ax,float)); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def minrot(a,b): a,b=un(a),un(b); c=np.cross(a,b); s=np.linalg.norm(c); return np.eye(3) if s<1e-9 else rot(c,np.arctan2(s,a@b))
def frame(p,q): z=un(p); y=un(q-(q@z)*z); return np.stack([np.cross(y,z),y,z],1) # columns; p primary, q secondary
def base(gender,**k): P=mh.body(gender=gender,**k); return P,mh.joints(P)
def body_faces(): # triangles of the visible skin only
    b=set(mh.group('body').tolist()); T=[]
    for f in mh.BF:
        if all(int(i) in b for i in f): a,c,d,e=map(int,f); T.append((a,c,d)); (e!=d and e!=a) and T.append((a,d,e))
    return np.array(T)
class Fit:
    def __init__(s,n,H,M,tg):
        z=np.load(WK+f'{n}.npz'); s.n=n; s.k=H/z['V'][:,1].max(); s.V=z['V']*s.k; s.N=z['N']; s.UV=z['UV']; s.T=z['T']; s.P,s.J=base(**M); s.tg={k:np.asarray(v,float)*s.k for k,v in tg.items()}
    def targets(s):
        """complete the list of joints: spine, collar bones and head by similarity with the base body"""
        t,J=s.tg,s.J; hb=(J['thigh_l']+J['thigh_r'])/2; ht=(t['thigh_l']+t['thigh_r'])/2; nb,nt=J['neck_01'],t['neck_01']; k=np.linalg.norm(nt-ht)/np.linalg.norm(nb-hb); R=minrot(nb-hb,nt-ht); s.torso=(k,R)
        for b in ('pelvis','spine_01','spine_02','spine_03','clavicle_l','clavicle_r'): t.setdefault(b,ht+k*R@(J[b]-hb))
        s.Jt=t; return t
    def rotations(s):
        J,t=s.J,s.Jt; R={}; k,Rt=s.torso
        for b in ('pelvis','spine_01','spine_02','spine_03'): R[b]=Rt
        R['neck_01']=minrot(J['head']-J['neck_01'],t['head']-t['neck_01']); eb=(J['eye_l']+J['eye_r'])/2-J['head']; et=(t['eye_l']+t['eye_r'])/2-t['head']; R['head']=frame(et,t['eye_l']-t['eye_r'])@frame(eb,J['eye_l']-J['eye_r']).T; R['eye_l']=R['eye_r']=R['head']; s.twist={}
        for q in 'lr':
            c,u,l,h=(f'{b}_{q}' for b in ('clavicle','upperarm','lowerarm','hand')); R[c]=minrot(J[u]-J[c],t[u]-t[c]); R[u]=minrot(R[c]@(J[l]-J[u]),t[l]-t[u])@R[c]; R[l]=minrot(R[u]@(J[h]-J[l]),t[h]-t[l])@R[u]
            m,i,p=(f'{f}_01_{q}' for f in ('middle','index','pinky')); Rh=frame(t[m]-t[h],t[i]-t[p])@frame(J[m]-J[h],J[i]-J[p]).T
            # how far the hand is turned about the forearm compared with the rest pose
            ax=un(t[h]-t[l]); D=Rh@R[l].T; w=np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]]); c_=np.trace(D); s.twist[q]=2*np.arctan2(w@ax/ (2*np.sqrt(max(1+c_,1e-6))),np.sqrt(max(1+c_,1e-6))/2); R[h]=Rh
            for f in FING:
                for i in (1,2,3):
                    a,b=f'{f}_0{i}_{q}',f'{f}_0{i+1}_{q}'; pr=R[PAR[a]]
                    R[a]=minrot(pr@(J[b]-J[a]),t[b]-t[a])@pr if i<3 else pr
            a,b,f_,o=(f'{x}_{q}' for x in ('thigh','calf','foot','ball')); R[a]=minrot(J[b]-J[a],t[b]-t[a]); R[b]=minrot(R[a]@(J[f_]-J[b]),t[f_]-t[b])@R[a]; up=np.array([0,1.,0]); R[f_]=frame(t[o]-t[f_],up)@frame(J[o]-J[f_],up).T; R[o]=R[f_]
        s.R=R; return R
    def rest(s):
        """joints of the figure in the rest pose: directions of the base body, lengths of the figure, both sides the same"""
        Jr={'pelvis':s.Jt['pelvis'].copy()}; L={}
        for b in BONES[1:]:
            p=PAR[b]; L[b]=s.R[p].T@(s.Jt[b]-s.Jt[p])
        for b in BONES[1:]:
            v=L[b]
            if b[-2:] in ('_l','_r'): o=b[:-1]+('r' if b[-1]=='l' else 'l'); w=L[o]*np.array([-1,1,1]); v=(v+w)/2
            elif b!='pelvis': v=v*np.array([0,1,1])
            Jr[b]=Jr[PAR[b]]+v if PAR[b] in Jr else None
        x=Jr['pelvis'][0]; s.Jr={b:v-np.array([x,0,0]) for b,v in Jr.items()}; return s.Jr
    def warp(s):
        """the base body in the figure's pose and size"""
        J,t=s.J,s.Jt; W=SWB; P=s.P; out=np.zeros_like(P); k0=s.torso[0]; hs=np.linalg.norm(t['eye_l']-t['eye_r'])/np.linalg.norm(J['eye_l']-J['eye_r']); s.hs=hs
        CH={'upperarm':'lowerarm','lowerarm':'hand','hand':'middle_01','thigh':'calf','calf':'foot','foot':'ball'}
        for i,b in enumerate(BONES):
            w=W[:,i:i+1]
            if not w.any(): continue
            q=b[-1]; r=b[:-2]; S=np.eye(3)*k0
            if b in ('head','eye_l','eye_r','neck_01'): S=np.eye(3)*hs if b!='neck_01' else np.eye(3)*(hs+k0)/2
            elif r in CH: c=f'{CH[r]}_{q}'; d=un(J[c]-J[b]); l=np.linalg.norm(t[c]-t[b])/np.linalg.norm(J[c]-J[b]); S=k0*np.eye(3)+(l-k0)*np.outer(d,d); 
            elif r=='ball': S=np.eye(3)*np.linalg.norm(t[b]-t[f'foot_{q}'])/np.linalg.norm(J[b]-J[f'foot_{q}'])
            elif r[:-3] in FING:
                n=int(r[-1]); c=f'{r[:-1]}{n+1}_{q}'; hk=np.linalg.norm(t[f'middle_01_{q}']-t[f'hand_{q}'])/np.linalg.norm(J[f'middle_01_{q}']-J[f'hand_{q}'])
                if n<3: d=un(J[c]-J[b]); l=np.linalg.norm(t[c]-t[b])/np.linalg.norm(J[c]-J[b])
                else: a=f'{r[:-1]}2_{q}'; d=un(J[b]-J[a]); l=np.linalg.norm(t[r[:-1]+'4_'+q]-t[b])/(np.linalg.norm(J[b]-J[a])*.95)
                S=hk*np.eye(3)+(l-hk)*np.outer(d,d)
            out+=w*((P-J[b])@(s.R[b]@S).T+t[b])
        s.B=out; return out
