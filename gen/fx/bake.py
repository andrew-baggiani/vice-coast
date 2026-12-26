"""Explosion flipbooks: runs the 3D solver (sim.c) and packs 8x8 sheets.  python3 bake.py
Red = heat (drives the fire colour), green = light reaching the smoke from above, blue = opacity."""
import subprocess, numpy as np, cv2, os
here=os.path.dirname(os.path.abspath(__file__)); out=here+'/../../site/tex/fx'; os.makedirs(out,exist_ok=True)
subprocess.run(['gcc','-O3','-march=native','-ffast-math','-fopenmp',here+'/sim.c','-o','/tmp/sim','-lm'],check=True)
def run(kind,seed,N,fr,S):
    subprocess.run(['/tmp/sim',*map(str,(kind,seed,N,fr,S)),'/tmp/fl.raw'],check=True); return np.fromfile('/tmp/fl.raw',np.uint8).reshape(-1,S,S,3)
def sheet(a,cols=8): return np.concatenate([np.concatenate(list(a[i:i+cols]),1) for i in range(0,len(a),cols)],0)
def save(n,im,q=84): cv2.imwrite(f'{out}/{n}.webp',im[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,q])
for n,seed in (('boom0',3),('boom1',11)):
    s=sheet(run(0,seed,128,64,256)); save(n+'_2048',s); save(n+'_1024',cv2.resize(s,(1024,1024),interpolation=cv2.INTER_AREA),86)
save('puff_1024',sheet(run(1,5,112,64,128)),86)
f=run(2,5,96,44,128).astype(np.float32); k=np.linspace(0,1,12)[:,None,None,None]; f[32:44]=f[32:44]*(1-k)+f[0:12]*k; save('flame_1024',sheet(np.concatenate([f[12:44]]).astype(np.uint8)),86)
for x in sorted(os.listdir(out)): print(x,os.path.getsize(out+'/'+x)//1024,'KB')
