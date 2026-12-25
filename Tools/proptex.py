import os; os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,json,numpy as np
M=json.load(open('Tools/prop_mats.json')); O='Assets/Gloam/Art/PropTex'; os.makedirs(O,exist_ok=True)
SM={'rock_07','stone_01','ceramic_vase_03','planter_pot_clay'}
def rd(d,n,g=False):
    p=f'{d}/textures/{n}'
    if not os.path.exists(p): return None
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if a is None: return None
    if a.dtype==np.float32 or a.dtype==np.float16: a=(np.clip(a,0,1)*255+.5).astype('u1')
    if a.dtype==np.uint16: a=(a/257).astype('u1')
    if a.ndim==2: a=np.dstack([a]*3)
    return a[...,:3] if not(a.shape[2]==4 and g=='a') else a
for m,q in M.items():
    f=f'{O}/{m}'; 
    if os.path.exists(f+'_albedo.png'): continue
    d=q['dir']; a=rd(d,q['albedo']); s=a.shape[:2]; al=q.get('alpha') and rd(d,q['alpha'])
    if al is not None and al is not False and not isinstance(al,str):
        al=al[...,0]; b=a.copy(); mk=(al>100).astype('u1') # bleed colour under the cut-out
        inv=cv2.inpaint(cv2.resize(a,(512,512)),cv2.resize(1-mk,(512,512),interpolation=cv2.INTER_NEAREST),3,cv2.INPAINT_TELEA); inv=cv2.resize(inv,s[::-1]); a=np.where(mk[...,None]>0,a,inv); a=np.dstack([a,cv2.resize(al,s[::-1])])
    cv2.imwrite(f+'_albedo.png',a,[cv2.IMWRITE_PNG_COMPRESSION,1])
    n=rd(d,q.get('normal','-')); n is not None and cv2.imwrite(f+'_normal.png',n,[cv2.IMWRITE_PNG_COMPRESSION,1])
    r=rd(d,q.get('rough','-')); r=r[...,0] if r is not None else np.full(s,190,'u1'); r=cv2.resize(r,s[::-1]); t=rd(d,q.get('metal','-')); t=cv2.resize(t[...,0],s[::-1]) if t is not None else np.zeros(s,'u1')
    h=cv2.GaussianBlur(cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2GRAY),(0,0),2); lo=cv2.GaussianBlur(h.astype('f4'),(0,0),24); cav=np.clip(1+(h-lo)/70,.45,1)
    cv2.imwrite(f+'_mask.png',np.dstack([h,(cav*255).astype('u1'),t,255-r])[:,:,[0,1,2,3]],[cv2.IMWRITE_PNG_COMPRESSION,1]); print(m,s,q.get('alpha'),flush=True)
print('DONE')
