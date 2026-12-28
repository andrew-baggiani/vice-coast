"""first step: the two .glb files from Rodin -> plain arrays and pictures in the work folder"""
import sys; from paths import *
import numpy as np; from glb import load; from PIL import Image
for n in ('cal','wren'):
    j,acc,img=load(WK+f'{n}.glb'); p=j['meshes'][0]['primitives'][0]; a=p['attributes']; np.savez(WK+f'{n}.npz',V=acc(a['POSITION']).astype(float),N=acc(a['NORMAL']).astype(float),UV=acc(a['TEXCOORD_0']).astype(float),T=acc(p['indices']).reshape(-1,3).astype(int))
    for i,k in ((1,'d'),(0,'n'),(2,'mr')): img(i).convert('RGB').save(WK+f'{n}_{k}.png')
