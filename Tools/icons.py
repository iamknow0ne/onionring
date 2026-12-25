# contact sheet of the generated pictures
import cv2,glob,numpy as np,os
L=[]
for f in sorted(glob.glob('Assets/Gloam/Resources/I/*.png')):
    a=cv2.imread(f,-1).astype(float); b=np.full((256,256,3),34.); k=a[...,3:]/255; im=(a[...,:3]*k+b*(1-k)).astype('u1').copy(); cv2.putText(im,os.path.basename(f)[:-4],(6,20),0,.6,(200,200,200),1); L.append(im)
while len(L)%6: L.append(np.zeros((256,256,3),'u1'))
cv2.imwrite('Captures/icons.jpg',np.vstack([np.hstack(L[i:i+6]) for i in range(0,len(L),6)]))
