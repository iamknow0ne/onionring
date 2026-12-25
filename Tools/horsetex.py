# coat, hair and maps for the horse, painted in the same side projection as its texture coordinates
import numpy as np,cv2,os,pickle
from scipy import ndimage as nd
O='Assets/Gloam/Art/Char/'; q=np.load('Tools/dl/horse/sdf.npz'); D,X,Y,Z=q['body'],q['X'],q['Y'],q['Z']; N=2048; r=np.random.default_rng(2)
gx=np.linspace(-1.20,1.62,N); gz=np.linspace(2.40,-.02,N); x,z=np.meshgrid(gx,gz)
def noise(s,seed=0,ax=1.,az=1.): g=np.random.default_rng(seed).standard_normal((N,N)).astype('f4'); o=cv2.GaussianBlur(g,(0,0),sigmaX=s*ax,sigmaY=s*az,borderType=cv2.BORDER_REFLECT); return o/o.std()
ins=D<0; half=np.where(ins.any(1),Y[np.clip(len(Y)-1-ins[:,::-1].argmax(1),0,len(Y)-1)],0).astype('f4'); W=cv2.resize(half.T[::-1],(N,N),interpolation=cv2.INTER_CUBIC); W=cv2.GaussianBlur(W,(0,0),4)
# relief of the surface: high ground a touch lighter, creases darker
rel=np.clip((W-cv2.GaussianBlur(W,(0,0),38))*18,-1,1); fine=np.clip((W-cv2.GaussianBlur(W,(0,0),9))*60,-1,1)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
base=np.array([.105,.066,.046]); warm=np.array([.185,.105,.062]); black=np.array([.014,.012,.012]); pale=np.array([.30,.23,.19])
dap=noise(26,3); dap=ss(.2,1.5,dap)*ss(1.0,1.25,z)*ss(1.75,1.5,z); col=base[None,None]*(1+.30*rel[...,None]+.22*fine[...,None])*(1+.06*noise(60,5)[...,None]); col=col*(1-.45*dap[...,None])+warm*.45*dap[...,None]
leg=ss(.98,.60,z)*1.0; ear=ss(2.08,2.16,z); d=np.hypot(x-1.37,(z-1.60)); muz=ss(.17,.05,d); dark=np.clip(np.maximum(leg,ear*.7)+.85*muz,0,1); col=col*(1-dark[...,None]*.93)+black*dark[...,None]*.93; ring=ss(.045,.02,np.abs(d-.165))*.22; col=col*(1-ring[...,None])+pale*ring[...,None]
eye=np.hypot(x-1.13,z-1.90); col*= (1-.75*ss(.045,.018,eye))[...,None]
# hair: short strokes lying down and back
s1=noise(.9,11,1.1,5.5); s2=noise(.7,12,4.5,1.2); ang=ss(1.55,1.75,z)[...]; hair=s1*(1-ang)+(.6*s1+.6*s2)*ang; col*=np.clip(1+.16*hair,.5,1.6)[...,None]; vein=noise(7,21,1.,1.)*0
srgb=lambda v:np.where(v<.0031308,v*12.92,1.055*np.clip(v,1e-6,1)**(1/2.4)-.055)
cv2.imwrite(O+'horse_albedo.png',(np.clip(srgb(col),0,1)[...,::-1]*255).astype('u1'))
hh=(hair*.35+noise(3.2,31)*.25).astype('f4'); dx=cv2.Sobel(hh,cv2.CV_32F,1,0,ksize=3)*.12; dy=cv2.Sobel(hh,cv2.CV_32F,0,1,ksize=3)*.12; nz=1/np.sqrt(dx*dx+dy*dy+1); cv2.imwrite(O+'horse_normal.png',(np.clip(np.stack([nz,dy*nz,-dx*nz],-1)*.5+.5,0,1)*255).astype('u1'))
sm=np.clip(.44+.05*hair+.10*rel-.10*leg,0,1); ao=np.clip(.86+.30*np.minimum(rel,0)+.2*np.minimum(fine,0),0,1); cv2.imwrite(O+'horse_mask.png',(np.clip(np.stack([np.full((N,N),.5),ao,np.zeros((N,N)),sm],-1),0,1)*255).astype('u1'))
# hair strips: four locks side by side, root at the top
H=1024; a=np.zeros((H,H),'f4'); c=np.zeros((H,H),'f4'); yy=np.arange(H)
for t in range(4):
    for k in range(150):
        x0=(t+r.uniform(.06,.94))*H/4; xe=(t+.5+(x0/(H/4)-t-.5)*r.uniform(.15,1.0))*H/4; L=r.uniform(.72,1.0)*H; w=r.uniform(1.2,3.4); br=r.uniform(.45,1.35); ph=r.uniform(0,6); xs=x0+(xe-x0)*(yy/H)**1.5+5*np.sin(yy/H*r.uniform(3,8)+ph)*(yy/H); pts=np.stack([xs,yy],1)[yy<L].astype('i4')
        seg=max(2,len(pts)//10)
        for j in range(0,len(pts)-seg,seg): cv2.line(a,tuple(int(v) for v in pts[j]),tuple(int(v) for v in pts[j+seg]),1.,max(1,int(w*(1-.7*j/len(pts))+.5)),cv2.LINE_AA); cv2.line(c,tuple(int(v) for v in pts[j]),tuple(int(v) for v in pts[j+seg]),br,max(1,int(w*(1-.7*j/len(pts))+.5)),cv2.LINE_AA)
a=np.clip(a,0,1); cf=np.where(a>.2,c,cv2.GaussianBlur(c,(0,0),6)/np.maximum(cv2.GaussianBlur(a,(0,0),6),.05)); rgb=np.array([.030,.026,.024])[None,None]*np.clip(cf,.3,1.6)[...,None]; o=np.dstack([np.clip(srgb(rgb),0,1)[...,::-1],a]); cv2.imwrite(O+'horsehair_albedo.png',(o*255).astype('u1'))
g=cv2.GaussianBlur(cf.astype('f4'),(0,0),1.2); dx=cv2.Sobel(g,cv2.CV_32F,1,0,ksize=3)*.5; nz=1/np.sqrt(dx*dx+1); cv2.imwrite(O+'horsehair_normal.png',(np.clip(np.stack([nz,nz*0,-dx*nz],-1)*.5+.5,0,1)*255).astype('u1')); cv2.imwrite(O+'horsehair_mask.png',np.dstack([np.full((H,H),128,'u1'),np.full((H,H),225,'u1'),np.zeros((H,H),'u1'),np.full((H,H),135,'u1')]))
# after this, smoothness was halved for the coat and cut to .38 for the hair (see ride test): coat .20, hair .20
