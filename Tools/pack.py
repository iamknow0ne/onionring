# arm -> HDRP mask (R metal, G AO, B height, A smoothness); terrain layers at a uniform 2048
import os,glob,sys
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T='Assets/Gloam/Art/Tex'; L='Assets/Gloam/Art/Layers'; os.makedirs(L,exist_ok=True)
def f(i,k):
    g=[x for x in glob.glob(f'{T}/{i}/{i}_{k}.*') if not x.endswith('.meta')]; return g[0] if g else None
def load(p,n=2048,mode='RGB'):
    im=Image.open(p)
    if im.mode in('I;16','I','F'):
        a=np.asarray(im).astype('f4'); a=a/(65535 if a.max()>255 else 255); im=Image.fromarray((a*255).clip(0,255).astype('u1'))
    return np.asarray(im.convert(mode).resize((n,n),Image.LANCZOS)) if im.size!=(n,n) else np.asarray(im.convert(mode))
def mask(i):
    a=load(f(i,'arm')); h=f(i,'height'); hh=load(h,mode='L').astype('f4') if h else np.full(a.shape[:2],128,'f4')
    lo,hi=np.percentile(hh,[1,99]); hh=((hh-lo)/max(hi-lo,1)*255).clip(0,255).astype('u1')
    return np.dstack([a[...,2],a[...,0],hh,255-a[...,1]])
for i in sorted(os.listdir(T)):
    if i.endswith('.meta') or not os.path.isdir(f'{T}/{i}'): continue
    o=f'{T}/{i}/{i}_mask.png'
    if not os.path.exists(o) and f(i,'arm'): Image.fromarray(mask(i)).save(o,compress_level=1); print('mask',i,flush=True)
LAY=['snow_field_aerial','snow_02','dark_rock_02','forrest_ground_01','brown_mud_leaves_01','rocky_trail','burned_ground_01','aerial_grass_rock']
for n,i in enumerate(LAY):
    if n in(3,4,6,7) and os.path.exists(f'{L}/L{n}_albedo.png'): continue # drawn by groundtex.py
    Image.fromarray(load(f(i,'albedo'))).save(f'{L}/L{n}_albedo.png',compress_level=1); Image.fromarray(load(f(i,'normal'))).save(f'{L}/L{n}_normal.png',compress_level=1); Image.fromarray(mask(i)).save(f'{L}/L{n}_mask.png',compress_level=1); print('layer',n,i,flush=True)
print('DONE')
