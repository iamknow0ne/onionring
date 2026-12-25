import cv2,numpy as np,glob,os,sys
f=sorted(glob.glob('Assets/Gloam/Resources/I/[chgl]_*.png')); f=[x for x in f if os.path.basename(x) not in('c_fire.png','c_ice.png','c_storm.png')]+sorted(glob.glob('Assets/Gloam/Resources/I/q_*.png'))
T=[]
for x in f:
    a=cv2.imread(x,-1).astype(float); b=np.full((256,256,3),(34,30,28),float); k=a[...,3:]/255; im=np.clip(b*(1-k)+a[...,:3]*k,0,255).astype('u1'); im=cv2.resize(im,(170,170)).copy(); cv2.putText(im,os.path.basename(x)[:-4],(4,164),0,.42,(200,200,200),1); T.append(im)
while len(T)%9: T.append(np.zeros((170,170,3),'u1'))
cv2.imwrite('Captures/%s.jpg'%sys.argv[1],np.vstack([np.hstack(T[i:i+9]) for i in range(0,len(T),9)]))
