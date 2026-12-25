# worn steel: smudged roughness, fine scratches, shallow hammering
import numpy as np,cv2,os
N=2048; r=np.random.default_rng(4)
def ns(s,o=5):
    out=np.zeros((N,N),'f4');a=1;t=0
    for i in range(o):
        k=max(2,int(N/s*2**i)); k=min(k,N); g=r.random((k,k)).astype('f4'); g=np.pad(g,((0,1),(0,1)),mode='wrap'); out+=cv2.resize(g,(N+N//k,N+N//k),interpolation=cv2.INTER_CUBIC)[:N,:N]*a; t+=a; a*=.55
    return out/t
sm=ns(500); fine=ns(60,4); ham=ns(90,2); S=np.zeros((N,N),'f4')
for i in range(2600):
    x,y=r.integers(0,N,2); a=r.normal(.6,.5)+(np.pi/2 if r.random()<.25 else 0); l=r.exponential(120)+15; cv2.line(S,(int(x),int(y)),(int(x+np.cos(a)*l),int(y+np.sin(a)*l)),float(r.random()**2),1,cv2.LINE_AA)
S=np.clip(S,0,1); pit=np.clip((fine-.66)*7,0,1)*np.clip((sm-.52)*5,0,1)*.55
h=ham*.55-S*.10-pit*.16; gx=cv2.Sobel(h,cv2.CV_32F,1,0)*3.0; gy=cv2.Sobel(h,cv2.CV_32F,0,1)*3.0; l=np.sqrt(gx*gx+gy*gy+1); O='Assets/Gloam/Art/Tex/steel/'; os.makedirs(O,exist_ok=True)
cv2.imwrite(O+'steel_normal.png',(np.dstack([1/l,gy/l,-gx/l])*127.5+127.5).clip(0,255).astype('u1'))
v=.60+.14*(sm-.5)+.06*(fine-.5)+S*.12-pit*.34; alb=np.dstack([v*1.0,v*.985,v*.97]); ru=(pit*.75)[...,None]; alb=alb*(1-ru)+np.array([.07,.13,.24])*ru; cv2.imwrite(O+'steel_albedo.png',(alb.clip(0,1)*255).astype('u1'))
sl=np.clip(.70-.42*np.clip((sm-.40)*2.6,0,1)-pit*.4+S*.05,.12,.82); cv2.imwrite(O+'steel_mask.png',(np.dstack([h/h.max(),1-pit*.4,1-pit*.75,sl]).clip(0,1)*255).astype('u1')); print('steel ok')
