import cv2, numpy as np, json, math
from scipy import ndimage as ndi
from skimage.morphology import skeletonize
from collections import defaultdict
from classes import names
r=np.load('rd.npy'); im=cv2.imread('map.png')[:,:,::-1]; I={n:i for i,n in enumerate(names)}; cl=np.load('cl.npy')
have=cv2.imread('have.png',0)>0
main=cv2.dilate(((cl==I['main'])).astype(np.uint8),np.ones((3,3)))>0; sec=np.zeros(cl.shape,bool)
r=r&have; dt=ndi.distance_transform_edt(r); sk=skeletonize(r)
H,W=sk.shape; N8=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
ys,xs=np.nonzero(sk); P=set(zip(ys.tolist(),xs.tolist()))
def nb(p): return [(p[0]+a,p[1]+b) for a,b in N8 if (p[0]+a,p[1]+b) in P]
deg={p:len(nb(p)) for p in P}
# junction pixels in clusters
J=np.zeros((H,W),np.uint8)
for p,d in deg.items():
    if d!=2: J[p]=1
lab,n=ndi.label(J,structure=np.ones((3,3))); cent=ndi.center_of_mass(J,lab,range(1,n+1)); nodes=[(c[1],c[0]) for c in cent]
edges=[]; seen=set()
for p in list(P):
    if not J[p]: continue
    for q in nb(p):
        if J[q]: continue
        if (p,q) in seen: continue
        path=[p,q]; a,b=p,q
        while not J[b]:
            nx=[t for t in nb(b) if t!=a and t not in path[-3:]]
            jj=[t for t in nx if J[t] and lab[t]!=lab[p] or (J[t] and len(path)>4)]
            if jj: a,b=b,jj[0]; path.append(b); break
            nx=[t for t in nx if not J[t]]
            if not nx: break
            a,b=b,nx[0]; path.append(b)
        if J[path[-1]]: seen.add((path[-1],path[-2]))
        seen.add((p,q)); edges.append((lab[p]-1, lab[path[-1]]-1 if J[path[-1]] else None, path))
E=[]
for a,b,path in edges:
    if b is None: continue
    pts=np.array([(x,y) for y,x in path],float); d=np.array([dt[y,x] for y,x in path]); L=np.hypot(*np.diff(pts,axis=0).T).sum() if len(pts)>1 else 0
    m=np.mean([main[y,x] for y,x in path]); s=np.mean([sec[y,x] for y,x in path]); k=len(d)//5
    E.append(dict(a=int(a),b=int(b),p=pts,w=float(np.median(d[k:len(d)-k] if len(d)>10 else d))*2,L=float(L),m=float(m),s=float(s)))
print(len(nodes),'nodes',len(E),'edges')
# prune short spurs, contract tiny edges
def degree():
    D=defaultdict(int)
    for e in E: D[e['a']]+=1; D[e['b']]+=1
    return D
for it in range(6):
    D=degree(); k=len(E); E=[e for e in E if not ((D[e['a']]==1 or D[e['b']]==1) and e['L']<(16 if it<3 else 22)) and not (e['a']==e['b'] and e['L']<30)]
    if len(E)==k and it>3: break
par=list(range(len(nodes)))
def f(x):
    while par[x]!=x: par[x]=par[par[x]]; x=par[x]
    return x
for e in E:
    if e['L']<9: par[f(e['a'])]=f(e['b'])
grp=defaultdict(list)
used={e['a'] for e in E}|{e['b'] for e in E}
for i in used: grp[f(i)].append(nodes[i])
nodes2={k:tuple(np.mean(v,axis=0)) for k,v in grp.items()}
E=[dict(e,a=f(e['a']),b=f(e['b'])) for e in E if not (e['L']<9)]
# join edges through nodes of degree two
ch=True
while ch:
    ch=False; at=defaultdict(list)
    for i,e in enumerate(E): at[e['a']].append(i); at[e['b']].append(i)
    for n_,L in at.items():
        if len(L)==2 and L[0]!=L[1]:
            e,g=E[L[0]],E[L[1]]
            if e['a']==e['b'] or g['a']==g['b']: continue
            p=e['p'] if e['b']==n_ else e['p'][::-1]; q=g['p'] if g['a']==n_ else g['p'][::-1]; a=e['a'] if e['b']==n_ else e['b']; b=g['b'] if g['a']==n_ else g['a']
            T=e['L']+g['L']; mx=lambda k:(e[k]*e['L']+g[k]*g['L'])/T
            E[L[0]]=dict(a=a,b=b,p=np.vstack([p,q]),w=mx('w'),L=T,m=mx('m'),s=mx('s')); E.pop(L[1]); ch=True; break
print(len(nodes2),'nodes',len(E),'edges'); import pickle; pickle.dump((nodes2,E),open('g1.pkl','wb'))
ws=np.array([e['w'] for e in E if e['L']>40]); print(np.histogram(ws,bins=[0,3,4,5,6,7,8,9,10,11,12,14,16,20,30,60]))
o=(im.astype(np.float32)*.5+127).astype(np.uint8)
for i,e in enumerate(E):
    c=(255,120,0) if e['m']>.5 else (200,180,0) if e['s']>.5 else (220,0,0) if e['w']>7 else (0,90,255); cv2.polylines(o,[np.round(e['p']).astype(np.int32)],False,c,2)
for k,(x,y) in nodes2.items(): cv2.circle(o,(int(x),int(y)),4,(0,140,0),-1)
cv2.imwrite('g1.png',o[:,:,::-1])
