# riveted mail: 4-in-1 weave rendered as a height field, then normal/ao/mask
import numpy as np,cv2
N=1024;R=16;P=N/R; y,x=np.mgrid[0:N,0:N].astype('f4'); H=np.zeros((N,N),'f4'); A=np.zeros((N,N),'f4')
def ring(cx,cy,tilt,phase):
    global H,A
    dx=(x-cx+N/2)%N-N/2; dy=(y-cy+N/2)%N-N/2; r=np.sqrt(dx*dx+(dy*1.12)**2); R0=P*.60; w=P*.145; d=np.abs(r-R0)/w; tube=np.sqrt(np.clip(1-d*d,0,1)); h=np.where(d<1,.5+tube*.42+tilt*dy/P*.55,0); m=h>H; H=np.where(m,h,H); A=np.where(m,phase,A)
for j in range(R):
    for i in range(R): ring((i+.5)*P,(j+.5)*P,1 if j%2 else -1,(i*7+j*13)%5/5); ring((i+1.0)*P,(j+1.0)*P,-1 if j%2 else 1,(i*3+j*5)%7/7)
g=cv2.GaussianBlur(H,(0,0),1.0); gx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3)*2.2; gy=cv2.Sobel(g,cv2.CV_32F,0,1,ksize=3)*2.2; l=np.sqrt(gx*gx+gy*gy+1); O='Assets/Gloam/Art/Tex/mail/'; import os; os.makedirs(O,exist_ok=True)
cv2.imwrite(O+'mail_normal.png',(np.dstack([1/l,gy/l,-gx/l])*127.5+127.5).clip(0,255).astype('u1')); rg=np.random.default_rng(1); n=cv2.resize(rg.random((64,64)).astype('f4'),(N,N),interpolation=cv2.INTER_CUBIC); s=np.where(H>.02,.30+.25*H+.10*A+n*.10,.03); alb=np.dstack([s*.95,s*.97,s]); rust=np.clip((n-.62)*3,0,1)[...,None]*.5; alb=alb*(1-rust)+np.array([.05,.09,.20])*rust; cv2.imwrite(O+'mail_albedo.png',(alb.clip(0,1)*255).astype('u1'))
ao=np.clip(cv2.GaussianBlur(H,(0,0),3)*1.5,.15,1); cv2.imwrite(O+'mail_mask.png',np.dstack([H*255,ao*255,np.where(H>.02,235,60),np.where(H>.02,150-rust[...,0]*160,40)]).clip(0,255).astype('u1')); print('mail ok')
