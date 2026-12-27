# ba.py <old pairs sheet> <new views sheet> <out>: old pictures (left half of a pairs sheet) beside the new ones
import cv2,numpy as np,sys
o,n=cv2.imread(sys.argv[1]),cv2.imread(sys.argv[2]); h,w=472,840; R=[]
for i in range(4):
    a=o[i*h:(i+1)*h,:w]; r,c=divmod(i,2); b=n[r*h:(r+1)*h,c*w:(c+1)*w]; q=np.hstack([a,np.full((h,8,3),20,np.uint8),b])
    if i==0:
        for t,x in (("Before",24),("After",w+32)): cv2.putText(q,t,(x,48),cv2.FONT_HERSHEY_DUPLEX,1.1,(0,0,0),5,cv2.LINE_AA); cv2.putText(q,t,(x,48),cv2.FONT_HERSHEY_DUPLEX,1.1,(255,255,255),2,cv2.LINE_AA)
    R+=[q,np.full((8,q.shape[1],3),20,np.uint8)]
cv2.imwrite(sys.argv[3],np.vstack(R[:-1]),[1,90])
