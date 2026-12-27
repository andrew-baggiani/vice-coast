import pickle,json,math,numpy as np,cv2
from collections import defaultdict
from net import rdp,smooth,dens,MPP,OX,OZ
from names import SEED
out,V=pickle.load(open('g2.pkl','rb'))
# names: each seed names the closest piece, then the name runs on through junctions as long as the street goes nearly straight
D=[dens(e['p'],3.) for e in out]
at=defaultdict(list)
for i,e in enumerate(out):
    at[e['n'][0]].append((i,0)); at[e['n'][1]].append((i,1))
def dirn(i,e): # direction leaving node at this end
    p=D[i] if e==0 else D[i][::-1]; k=min(6,len(p)-1); v=p[k]-p[0]; return v/max(np.hypot(*v),1e-6)
seeds={}
for n,P in SEED:
    for p in P:
        b=min((np.hypot(*(D[i]-np.array(p,float)).T).min()+(0 if out[i]['cls']!='lane' else 6),i) for i in range(len(out)) if out[i]['cls'] not in('main','ave') and not out[i].get('hand'))
        if b[0]>16: print('no street near',n,p,round(b[0]),end='; '); continue
        if b[1] in seeds and seeds[b[1]]!=n: print('two names',seeds[b[1]],n,end='; ')
        seeds[b[1]]=n
print()
for i,n in seeds.items(): out[i]['name']=n
def spread(i,e):
    n=out[i]['name']; node=out[i]['n'][e]; d=-dirn(i,e); best=None
    for j,g in at[node]:
        if j==i: continue
        c=float(d@dirn(j,g)); 
        if best is None or c>best[0]: best=(c,j,g)
    if best and best[0]>.80 and not out[best[1]]['name'] and out[best[1]]['cls']=='street': out[best[1]]['name']=n; spread(best[1],1-best[2])
for i in list(seeds):
    for e in (0,1): spread(i,e)
# throw away loose ends and scraps of parking lots
def comp(L):
    par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x: x=par[x]
        return x
    for e in L: par[f(e['n'][0])]=f(e['n'][1])
    c=defaultdict(float)
    for e in L: c[f(e['n'][0])]+=length(e)
    b=max(c,key=c.get); return [e for e in L if f(e['n'][0])==b]
length=lambda e: float(np.hypot(*np.diff(e['p'],axis=0).T).sum())
L=[e for e in out if e['n'][0]!=e['n'][1] or length(e)>120]
for it in range(8):
    deg=defaultdict(int)
    for e in L: deg[e['n'][0]]+=1; deg[e['n'][1]]+=1
    k=len(L); L=[e for e in L if not(e['cls']=='lane' and not e['name'] and (deg[e['n'][0]]==1 or deg[e['n'][1]]==1) and length(e)<70)]
    L=[e for e in L if not(e['cls']=='street' and not e['name'] and (deg[e['n'][0]]==1 or deg[e['n'][1]]==1) and length(e)<28)]
    if len(L)==k: break
L=comp(L); print(len(L),'pieces in one network; without a name:',sum(1 for e in L if not e['name'] and e['cls']=='street'), round(sum(length(e) for e in L)*MPP/1000,1),'km')
pickle.dump((L,V),open('g3.pkl','wb'))
im=cv2.imread('map.png'); o=(im.astype(np.float32)*.45+140).astype(np.uint8); rng=np.random.default_rng(3); col={}
for e in L:
    c=col.setdefault(e['name'],tuple(int(v) for v in rng.integers(0,200,3))) if e['name'] else (60,60,60) if e['cls']=='lane' else (0,0,255)
    cv2.polylines(o,[np.round(e['p']*4).astype(np.int32)],False,c,4 if e['cls']!='lane' else 2,cv2.LINE_AA,2)
for i in {n for e in L for n in e['n']}: cv2.circle(o,(int(V[i][0][0]),int(V[i][0][1])),4,(0,120,0),-1)
seen=set()
for e in L:
    if e['name'] and e['name'] not in seen and length(e)>60: seen.add(e['name']); p=e['p'][len(e['p'])//2]; cv2.putText(o,e['name'],(int(p[0])+6,int(p[1])-6),0,.75,(0,0,0),2,cv2.LINE_AA)
cv2.imwrite('g3.png',o); cv2.imwrite('/tmp/v_g3.jpg',cv2.resize(o,None,fx=.36,fy=.36,interpolation=cv2.INTER_AREA),[1,88])

# ---- the game's copy, in metres
def fine(e): return rdp(e['p'],.45 if len(e['p'])>4 else .1)
used=sorted({n for e in L for n in e['n']}); ix={n:i for i,n in enumerate(used)}; m=lambda p:[round((float(p[0])-OX)*MPP,1),round((float(p[1])-OZ)*MPP,1)]
names=sorted({e['name'] for e in L if e['name']}); R=[]
for e in L:
    p=fine(e); R.append([ix[e['n'][0]],ix[e['n'][1]],names.index(e['name']) if e['name'] else -1,{'main':3,'ave':2,'street':1,'lane':0}[e['cls']],e['w'],int(e['one']),[c for q in p[1:-1] for c in m(q)]])
json.dump(dict(names=names,nodes=[m(V[n][0]) for n in used],edges=R),open('net.json','w'),separators=(',',':')); import os; print(len(used),'nodes',len(R),'edges',os.path.getsize('net.json')//1024,'KB', 'x',min(m(V[n][0])[0] for n in used),max(m(V[n][0])[0] for n in used),'z',min(m(V[n][0])[1] for n in used),max(m(V[n][0])[1] for n in used))
