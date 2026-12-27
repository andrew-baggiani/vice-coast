# street picture -> clean road graph in metres. x east, z south, origin at West Venice Avenue and Harbor Drive
import pickle, json, math, numpy as np, cv2
from collections import defaultdict
from scipy.ndimage import gaussian_filter1d, distance_transform_edt
MPP=156543.03392*math.cos(math.radians(27.0994))/2**18/(1527/1920); OX,OZ=1720.,1553.
# the town ends a little way behind the east bank of the waterway
EAST=np.array([(175,2985),(980,3075),(1080,3260),(1200,3430),(1260,3960),(1560,3960),(1960,3960),(2300,3960),(2500,3960),(3000,4230),(3600,4600),(4100,4830),(4900,4960),(5100,5010),(5230,5010),(5300,4800),(7108,4790)],float)
def inside(p): p=np.atleast_2d(p); return (p[:,1]>175)&(p[:,1]<6900)&(p[:,0]<np.interp(p[:,1],EAST[:,0],EAST[:,1]))&(p[:,0]>-5)
nodes,E=pickle.load(open('g1.pkl','rb')); rd=np.load('rd.npy')
# ---- wide avenues are drawn by hand: a few points each, pulled to the middle of the painted band afterwards
M=[ # name, class, width in metres, one way (1 = in drawing order), points
 ('West Venice Avenue','ave',8.2,1,[(2572,1543),(2398,1546),(2063,1545),(1734,1541),(1707,1541),(1560,1539),(1500,1531),(1467,1524),(1136,1522),(1101,1521),(657,1518),(384,1511),(336,1507)]),
 ('West Venice Avenue','ave',8.2,1,[(334,1569),(657,1573),(1101,1575),(1136,1576),(1468,1576),(1499,1569),(1540,1565),(1706,1565),(1734,1565),(2063,1566),(2398,1569),(2573,1570)]),
 ('Tamiami Trail','main',17.5,0,[(2570,175),(2590,300),(2600,560),(2604,680),(2612,800),(2604,900),(2592,1020),(2571,1130),(2566,1260),(2573,1400),(2573,1556),(2572,1700),(2570,2000),(2567,2300),(2565,2600),(2563,2900),(2566,3000),(2580,3090),(2610,3180),(2640,3262),(2672,3337),(2752,3457),(2852,3567),(2952,3657),(3072,3757),(3192,3857),(3332,3973),(3432,4058),(3532,4143),(3632,4223),(3732,4318),(3852,4423),(3935,4494),(4050,4589),(4150,4684),(4250,4799),(4340,4899),(4440,4984),(4560,5054),(4660,5089),(4760,5119),(4850,5179),(4930,5232)]),
 ('Harbor Drive South','ave',7.2,1,[(1722,1066),(1713,1105),(1711,1290),(1708,1500),(1708,1878),(1707,2200),(1706,2500),(1702,2700),(1700,2900),(1699,3200),(1698,3500),(1698,3640),(1700,3720),(1706,3785)]),
 ('Harbor Drive North','ave',7.2,1,[(1707,3785),(1714,3720),(1717,3640),(1717,3500),(1719,3200),(1720,3100),(1723,2900),(1726,2700),(1728,2500),(1729,2200),(1731,1880),(1733,1700),(1734,1500),(1735,1290),(1734,1105),(1726,1066)]),
 ('North Seaboard Avenue','street',6.4,0,[(3335,1562),(3333,1535),(3300,1443),(3262,1370),(3235,1322),(3228,1282),(3220,1212),(3205,1180),(3178,1160),(3155,1120),(3140,1072),(3146,1052),(3160,1056),(3168,1090),(3190,1150),(3208,1184)]),
 ('Tampa Avenue East','street',7.,0,[(2573,1398),(2690,1396),(2850,1397),(2880,1400),(2904,1413),(2914,1436),(2915,1475),(2916,1562),(2916,1640),(2915,1719)]),
 ('Rio Terra','street',6.4,0,[(4232,4224),(4205,4185),(4096,4072),(3990,3978),(3925,3920),(3912,3895),(3920,3870),(3975,3815),(4040,3745),(4070,3727),(4095,3735),(4115,3765),(4137,3780),(4165,3765),(4195,3742),(4215,3740),(4235,3765),(4290,3850),(4365,3965),(4400,4030),(4430,4100),(4468,4222),(4478,4262)]),
 ('Rio Terra','street',6.4,0,[(4232,4224),(4300,4222),(4468,4224)]),
 ('Corte del Asolo','street',6.4,0,[(4003,4095),(4040,4055),(4100,3985),(4135,3950),(4170,3940),(4215,3955),(4255,4000),(4270,4018),(4300,4010),(4364,3962)]),
 ('Calle del Paradiso','street',6.4,0,[(4000,4525),(4030,4470),(4042,4420),(4080,4365),(4155,4280),(4205,4240),(4232,4224)]),
 ('Corte del Rosa','street',6.4,0,[(4150,4285),(4100,4240),(4062,4205),(4035,4190)]),
 ('Amora Avenue','street',7.,0,[(3738,4290),(3760,4260),(3790,4225),(3830,4200),(3900,4180),(3945,4155),(4003,4095)]),
 ('East Venice Avenue','main',15.5,0,[(2573,1556),(2660,1555),(2760,1560),(2990,1562),(3220,1562),(3400,1562),(3700,1562),(3955,1563)]),
]
P2=lambda L:np.array(L,float)
def dens(p,step=4.):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=max(2,int(round(d[-1]/step))+1); t=np.linspace(0,d[-1],n); return np.c_[np.interp(t,d,p[:,0]),np.interp(t,d,p[:,1])]
def smooth(p,s=14.,step=4.):
    q=dens(p,step)
    if len(q)<5: return q
    a=2*q[0]-q[1:min(len(q),40)][::-1]; b=2*q[-1]-q[-min(len(q),40):-1][::-1]; e=np.vstack([a,q,b]); g=gaussian_filter1d(e,s/step,axis=0,mode='nearest'); g=g[len(a):len(a)+len(q)]; g[0],g[-1]=q[0],q[-1]; return g
def rdp(p,eps):
    if len(p)<3: return p
    a,b=p[0],p[-1]; ab=b-a; L=np.hypot(*ab); d=np.abs(np.cross(np.r_[ab,0],np.c_[p-a,np.zeros(len(p))])[:,2])/L if L>1e-6 else np.hypot(*(p-a).T); i=int(np.argmax(d))
    return np.vstack([rdp(p[:i+1],eps)[:-1],rdp(p[i:],eps)]) if d[i]>eps else np.array([a,b])
def middle(p,r):
    q=dens(p,4.); t=np.gradient(q,axis=0); t/=np.hypot(*t.T)[:,None]; nrm=np.c_[-t[:,1],t[:,0]]; off=[]
    for a,n in zip(q,nrm):
        k=np.arange(-r-4,r+4.1,.5); X=np.clip(np.round(a+n*k[:,None]).astype(int),0,[rd.shape[1]-1,rd.shape[0]-1]); m=rd[X[:,1],X[:,0]]; 
        if not m.any(): off.append(np.nan); continue
        i=np.nonzero(m)[0]; c=i[np.argmin(np.abs(k[i]))]; a0=c; b0=c
        while a0>0 and m[a0-1]: a0-=1
        while b0<len(m)-1 and m[b0+1]: b0+=1
        wd=(b0-a0)*.5; off.append((k[a0]+k[b0])/2 if 4<wd<(19 if r<14 else 40) and a0>0 and b0<len(m)-1 else np.nan)
    off=np.array(off); ok=~np.isnan(off)
    if ok.sum()<4: return q
    off=np.interp(np.arange(len(q)),np.nonzero(ok)[0],off[ok]); off=np.array([np.median(off[max(0,i-9):i+10]) for i in range(len(off))]); off=gaussian_filter1d(off,8); return q+nrm*off[:,None]
hand=[dict(name=n,cls=c,w=w,one=o,p=smooth(middle(P2(L),13) if c in('ave','main') else P2(L),30 if c!='street' else 8)) for n,c,w,o,L in M]
allh=[dens(h['p'],2.) for h in hand]
def dist(q,L): # distance of points q to polyline points L
    return np.min(np.hypot(q[:,None,0]-L[None,:,0],q[:,None,1]-L[None,:,1]),axis=1)
# streets found by the program, without the ones that only repeat an avenue
KILL=[(2973,1541),(2148,1556),(2670,1378)]
A=[]
for e in E:
    p=e['p']
    if np.mean(inside(p))<.5: continue
    q=dens(p,5.) if len(p)>2 else p; near=[dist(q,L) for L in allh]; n=np.min(near,axis=0)
    band=np.min([near[i]/(16. if hand[i]['cls']=='main' else 9.) for i in range(len(hand))],axis=0)
    ends=[int(np.argmin([np.hypot(*(L-v).T).min() for L in allh])) for v in (p[0],p[-1])]; far_=[min(np.hypot(*(L-v).T).min() for L in allh) for v in (p[0],p[-1])]
    link=ends[0]!=ends[1] and max(far_)<14 and 12<np.hypot(*(p[0]-p[-1]))<75 and 'ave' in (hand[ends[0]]['cls'],hand[ends[1]]['cls']) and e['L']<1.25*np.hypot(*(p[0]-p[-1])) # a crossing between the two sides of an avenue
    if any(np.hypot(*(q-np.array(k)).T).min()<6 for k in KILL): continue
    if link and any(np.mean(near[i]<9)>.6 for i in range(len(hand)) if i not in ends): continue
    if not link and (np.mean(band<1)>.62 or e['m']>.5): continue
    if not link and ends[0]==ends[1] and max(far_)<13 and e['L']<75: continue
    A.append(dict(p=np.array(p,float),w=e['w'],L=e['L'],s=e['s']))
print(len(A),'streets kept')
# ---- clean every street: straighten the pixel noise, forget the dents next to junctions
def tidy(p,w):
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; T=d[-1]; cut=min(10.,T*.25); k=(d>=cut)&(d<=T-cut); q=p[k] if k.sum()>3 else p; g=smooth(q,13.); 
    def ext(a,b,L): v=a-b; n=np.hypot(*v); return a+v/max(n,1e-6)*L
    m=min(6,len(g)-1); return np.vstack([ext(g[0],g[m],cut),g,ext(g[-1],g[-1-m],cut)])
for a in A: a['p']=tidy(a['p'],a['w'])
# ---- shared ends: nodes
pts=[]; 
for i,a in enumerate(A): pts+= [(i,0,a['p'][0]),(i,-1,a['p'][-1])]
par=list(range(len(pts)))
def f(x):
    while par[x]!=x: x=par[x]
    return x
C=np.array([q[2] for q in pts])
for i in range(len(pts)):
    for j in np.nonzero(np.hypot(*(C[i+1:]-C[i]).T)<15.)[0]: 
        j=j+i+1
        if pts[i][0]==pts[j][0] and A[pts[i][0]]['L']<60: continue
        par[f(j)]=f(i)
G=defaultdict(list)
for i in range(len(pts)): G[f(i)].append(i)
V=[]; 
def snap(v): # junction with an avenue: on its middle line
    b=min(((np.hypot(*(L-v).T).min(),k) for k,L in enumerate(allh))); L=allh[b[1]]; return (L[np.argmin(np.hypot(*(L-v).T))],b[1]) if b[0]<(17. if hand[b[1]]['cls']=='main' else 13.) else (v,None)
for g in G.values():
    # least squares meeting point of the streets that end here
    X=np.zeros((2,2)); y=np.zeros(2); c=C[g].mean(0); dirs=[]
    for i in g:
        p=A[pts[i][0]]['p']; q=p if pts[i][1]==0 else p[::-1]; u=q[min(8,len(q)-1)]-q[min(3,len(q)-2)]; u=u/max(np.hypot(*u),1e-6); N=np.eye(2)-np.outer(u,u); wt=2. if A[pts[i][0]]['w']>7 else .6; X+=N*wt; y+=N@q[min(3,len(q)-2)]*wt; dirs.append(u)
    if len(g)>1 and np.linalg.eigvalsh(X)[0]>.25: 
        v=np.linalg.solve(X,y); v=v if np.hypot(*(v-c))<9 else c
    else: v=c
    v,k=snap(v); 
    for i in g:
        a=A[pts[i][0]]; e=pts[i][1]; a['p'][e]=v; a.setdefault('n',[None,None])[0 if e==0 else 1]=len(V)
    V.append((v,k))
# remove kinks right before a node: drop inner points closer than 9 px to it
for a in A:
    p=a['p']; d0=np.hypot(*(p-p[0]).T); d1=np.hypot(*(p-p[-1]).T); k=(d0>11)&(d1>11); k[0]=k[-1]=True; a['p']=p[k] if k.sum()>=2 else p[[0,-1]]
# where two hand drawn streets cross
def cross(a,b):
    o=[]
    for i in range(len(a)-1):
        d=np.hypot(*(b-a[i]).T); 
        for j in np.nonzero(d<6)[0]:
            if j+1>=len(b): continue
            r=a[i+1]-a[i]; q=b[j+1]-b[j]; den=r[0]*q[1]-r[1]*q[0]
            if abs(den)<1e-9: continue
            w=b[j]-a[i]; t=(w[0]*q[1]-w[1]*q[0])/den; u=(w[0]*r[1]-w[1]*r[0])/den
            if -.01<=t<=1.01 and -.01<=u<=1.01: o.append(a[i]+r*t)
    return o
for i in range(len(hand)):
    for j in range(i):
        for v in cross(allh[i],allh[j]):
            if not any(np.hypot(*(v-q[0]))<7 for q in V): V.append((v,i))
# ---- avenues are cut where streets meet them
out=[]
extra=[]
for k,h in enumerate(hand):
    L=allh[k]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]; cuts=[]
    for i,(v,q) in enumerate(V):
        d=np.hypot(*(L-v).T)
        if q==k or d.min()<4.: cuts.append((s[np.argmin(d)],i))
    # avenue ends that touch another avenue
    for j,g in enumerate(hand):
        if j==k: continue
        for e in (0,-1):
            v=allh[j][e]; d=np.hypot(*(L-v).T)
            if d.min()<16 and not (hand[k]['cls']=='ave' and g['cls']=='ave' and hand[k]['name'][:4]!='West'): V.append((L[np.argmin(d)],k)); cuts.append((s[np.argmin(d)],len(V)-1)); extra.append((j,e,len(V)-1))
    h['cuts']=cuts
for k,h in enumerate(hand):
    L=allh[k]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(L,axis=0).T))]; c=h['cuts']
    for e in (0,-1):
        x=[n for j,q,n in extra if j==k and q==e]
        if x: c.append((s[e],x[0]))
        else: V.append((L[e],k)); c.append((s[e],len(V)-1))
    c.sort(); m=[list(c[0])]
    al={}
    for t,i in c[1:]:
        if t-m[-1][0]<7: al[i]=m[-1][1]; continue
        m.append([t,i])
    h['al']=al
    for (t0,i0),(t1,i1) in zip(m[:-1],m[1:]):
        q=(s>t0)&(s<t1); out.append(dict(p=np.vstack([V[i0][0],L[q],V[i1][0]]),n=[i0,i1],name=h['name'],cls=h['cls'],w=h['w'],one=h['one'],hand=1))
al={}; [al.update(h['al']) for h in hand]
def root(i):
    while i in al and al[i]!=i: i=al[i]
    return i
for a in A: out.append(dict(p=a['p'],n=a['n'],name='',cls='street' if a['w']>7 else 'lane',w=9. if a['w']>11 else 7. if a['w']>7 else 5.2,one=0))
for e in out: e['n']=[root(i) for i in e['n']]; e['p'][0]=V[e['n'][0]][0]; e['p'][-1]=V[e['n'][1]][0]
pickle.dump((out,V),open('g2.pkl','wb')); print(len(out),'pieces')
