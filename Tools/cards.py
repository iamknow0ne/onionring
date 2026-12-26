import cv2,numpy as np,glob,sys
C='Assets/Gloam/Art/PropTex/cards/'
for n in (sys.argv[1] if len(sys.argv)>1 else 'abc'):
    I=[cv2.imread(f'{C}_fir_tree_01_{n}_{i}.png',cv2.IMREAD_UNCHANGED) for i in(0,1)]; w=1024; I=[cv2.resize(x,(w,2048),interpolation=cv2.INTER_AREA) for x in I]; a=np.hstack(I).astype('f4'); al=a[...,3:]/255; rgb=a[...,:3]
    m=(al[...,0]>.4); s=cv2.GaussianBlur(rgb*al,(0,0),14); q=cv2.GaussianBlur(al[...,0],(0,0),14)[...,None]; far=(rgb*al).sum((0,1))/al.sum(); bl=np.where(q>.02,s/np.maximum(q,.02),far); o=np.where(m[...,None],rgb,bl); al2=np.clip((al-.18)*1.7 if n<'g' else (al-.10)*1.15,0,1)
    cv2.imwrite(f'{C}fir_card_{n}_albedo.png',np.dstack([o,al2*255]).astype('u1')); g=cv2.GaussianBlur(cv2.cvtColor(o.astype('u1'),cv2.COLOR_BGR2GRAY).astype('f4'),(0,0),1.5); gx=cv2.Sobel(g,cv2.CV_32F,1,0)*.02; gy=cv2.Sobel(g,cv2.CV_32F,0,1)*.02; z=np.ones_like(gx); l=np.sqrt(gx*gx+gy*gy+1); cv2.imwrite(f'{C}fir_card_{n}_normal.png',(np.dstack([z/l,gy/l,-gx/l])*127+128).clip(0,255).astype('u1')); print(n,o.shape,al.mean())
