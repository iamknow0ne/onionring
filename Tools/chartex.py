import cv2,numpy as np,os
T='Assets/ThirdParty/'; O='Assets/Gloam/Art/Char/'; os.makedirs(O,exist_ok=True)
from PIL import Image
def rd(p):
    if not p or not os.path.exists(T+p): print('no',p); return None
    a=np.asarray(Image.open(T+p)); 
    if a.dtype!=np.uint8: a=(a/257).astype('u1')
    return np.dstack([a]*3) if a.ndim==2 else a
A='Adventure_Character/Textures/Man_'; M='MonsterMutant 7/Texture/textures skin%d body v2/%d_'; F='Free medieval weapons/Textures/'
import glob
S={'man_body':(A+'Body_Albedo.tga',A+'Body_Normals.tga',A+'Body_Metallic.tga',A+'Body_Ao.tga'),'zombie':('Zombie/Textures/Zombie.tga','Zombie/Textures/Zombie_nm.png','Zombie/Textures/Zombie_metallic.tga','Zombie/Textures/Zombie_ao.png'),'rusty':('Danvil/Rusty Sword/Meshes/RustySwordDiffuse.png','Danvil/Rusty Sword/Meshes/RustySwordNormalMap.png','Danvil/Rusty Sword/Meshes/RustySwordSpecular.png',None)}
for i in(1,2,3): S[f'man_up{i}']=(A+f'Cloth_Up_Albedo_0{i}.tga',A+'Cloth_Up_Normals.tga',A+'Cloth_Up_Metallic.tga',A+'Cloth_Up_Ao.tga'); S[f'man_down{i}']=(A+f'Cloth_Down_Albedo_0{i}.tga',A+'Cloth_Down_Normals.tga',A+'Cloth_Down_Metallic.tga',A+'Cloth_Down_Ao.tga')
for i in(1,2,3,4): d=M%(i,i); S[f'mutant{i}']=(d+'Albedo.tga',d+'Normal.tga',d+'metalic+gloss.tga',d+'Occlusion.tga')
for k,b in(('sword_oh','Swords_low_Swords_OH_'),('sword_dh','Swords_DH_low_Sword_DH_'),('axe_os','OneSided_Axes_low_Axes_OS_'),('axe_ds','DoubleSided_Axes_low_Axes_DS_'),('arrow','Arrows_Arrows_'),('bow','Wooden Bow_1_Wooden Bow_1_')): S[k]=(F+b+'AlbedoTransparency.png',F+b+('Normal_001.png' if k=='sword_dh' else 'Normal.png'),F+b+'MetallicSmoothness.png',F+b+'AO.png')
for k,(a,n,m,o) in S.items():
    a=rd(a);n=rd(n);m=rd(m);o=rd(o)
    if a is None: continue
    s=min(a.shape[0],2048 if k.startswith('man') or k.startswith('mutant') else 2048); r=lambda x:cv2.resize(x,(s,s),interpolation=cv2.INTER_AREA)
    al=m is not None and m.shape[2]==4; print(k,a.shape,None if m is None else (m.shape,m[...,0].mean().round(),m[...,3].mean().round() if al else None),None if o is None else o.shape)
    cv2.imwrite(O+k+'_albedo.png',r(a[...,:3])[...,::-1],[16,1]); n is not None and cv2.imwrite(O+k+'_normal.png',r(n[...,:3])[...,::-1],[16,1])
    me=r(m)[...,0] if m is not None else np.zeros((s,s),'u1'); sm=r(m)[...,3] if al else np.full((s,s),90,'u1'); ao=r(o)[...,0] if o is not None else np.full((s,s),255,'u1'); h=cv2.cvtColor(r(a[...,:3]),cv2.COLOR_RGB2GRAY)
    if k=='rusty': me=np.full((s,s),170,'u1'); sm=(r(m)[...,0]*.7).astype('u1')
    cv2.imwrite(O+k+'_mask.png',np.dstack([h,ao,me,sm]),[16,1])
