import cv2,numpy as np,glob,sys
f=sorted(glob.glob('Captures/run/*.jpg')); a=int(sys.argv[1]) if len(sys.argv)>1 else 0; f=f[a:a+8]
I=[cv2.resize(cv2.imread(x),(800,450)) for x in f]; I=I[:len(I)//2*2]
cv2.imwrite('Captures/rs.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]),[1,84])
