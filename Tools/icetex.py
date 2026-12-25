# lake ice: black ice over deep water, white fracture planes, trapped bubbles, blown snow. Tiles.
import numpy as np,cv2,os
from scipy.spatial import cKDTree
N=2048; r=np.random.default_rng(5); O='Assets/Gloam/Art/Tex/lake_ice'; os.makedirs(O,exist_ok=True)
fx=np.fft.fftfreq(N)[:,None]; fy=np.fft.rfftfreq(N)[None]; F=np.sqrt(fx**2+fy**2); F[0,0]=1
def fbm(b,lo=2,hi=N,sx=1,sy=1):
    f=np.sqrt((fx*sx)**2+(fy*sy)**2); f[0,0]=1; s=np.fft.rfft2(r.standard_normal((N,N)))*f**(-b)*(f*N>=lo)*(f*N<=hi); x=np.fft.irfft2(s,s=(N,N)); return (x-x.mean())/x.std()
yy,xx=np.mgrid[0:N,0:N].astype('f4')
def cracks(n,warp,wl):   # distance to cell walls, in texels, plus which side
    p=r.random((n,2))*N; P=np.concatenate([p+[a*N,b*N] for a in(-1,0,1) for b in(-1,0,1)]); w1,w2=fbm(1.7,2,wl)*warp,fbm(1.7,2,wl)*warp; q=np.stack([yy+w1,xx+w2],-1).reshape(-1,2); d,i=cKDTree(P).query(q,k=2,workers=-1); A,B=P[i[:,0]],P[i[:,1]]; L=np.linalg.norm(A-B,axis=1)+1e-6; e=((d[:,1]**2-d[:,0]**2)/(2*L)).reshape(N,N); side=((i[:,0]%n)>(i[:,1]%n)).reshape(N,N); key=((np.minimum(i[:,0]%n,i[:,1]%n)*7919+np.maximum(i[:,0]%n,i[:,1]%n)*104729)%1000/1000.).reshape(N,N); return e,side,key
blur=lambda x,s:cv2.GaussianBlur(np.pad(x.astype('f4'),64,mode='wrap'),(0,0),s)[64:-64,64:-64]
cloud=fbm(1.5,2,60); fine=fbm(1.0,20,900); grit=fbm(.35,60,1000)
dark=np.array([.020,.050,.062]); mid=np.array([.075,.165,.185]); wht=np.array([.62,.72,.74]); snow=np.array([.84,.87,.90])
k=np.clip(.30+.20*cloud+.05*fine,0,1)[...,None]; col=dark*(1-k)+mid*k; hgt=.02*fine; rough=.045+.02*np.clip(grit,0,2); W=np.zeros((N,N))
for n,warp,wl,wd,sh,am,keep in((9,46,9,3.2,46,1,1.),(34,30,18,1.7,26,.8,.62),(150,15,40,1.0,12,.55,.45)):
    e,side,key=cracks(n,warp,wl); on=(key<keep)*(.45+.55*np.clip(fbm(1.4,3,30)*.6+.6,0,1)); line=np.exp(-(e/wd)**2)*on; sheet=np.exp(-e/sh)*side*on*np.clip(.45+.28*fbm(1.2,8,300),0,1)*.62; w=np.clip(line*am+sheet*am,0,1); W=np.maximum(W,w); hgt-=line*.55*am; rough+=line*.30
for n,s0 in((420,3.2),(1500,1.6)):   # bubbles gather in lenses
    m=np.zeros((N,N),'f4'); c=r.random((26,2))*N
    for _ in range(n):
        a=c[r.integers(26)]+r.normal(0,58,2); s=abs(r.normal(s0,s0*.6))+.8
        for oy in(-N,0,N):
            for ox in(-N,0,N): cv2.circle(m,(int((a[1]%N+ox)*8),int((a[0]%N+oy)*8)),int(s*8),float(r.uniform(.25,.75)),-1,cv2.LINE_AA,3)
    W=np.maximum(W,blur(m,.7)*.8)
col=col*(1-W[...,None])+wht*W[...,None]
d=fbm(1.75,2,400,1,2.6)+.12*fine; S=np.clip((d-.95)*2.6,0,1); S=S*S*(3-2*S); th=np.clip((d-.55)*1.5,0,1)*.22*np.clip(.5+.5*grit,0,1.4); T=np.clip(S+th,0,1); S=S*0; T=T*0   # blown snow now comes from the shader, so it never repeats
col=col*(1-T[...,None])+snow*(1+.035*grit[...,None])*T[...,None]; rough=rough*(1-T)+.82*T; hgt=hgt*(1-S)+(S*1.3+.10*fine*S+.05*grit*S)
srgb=lambda x:np.where(x<.0031308,x*12.92,1.055*np.clip(x,1e-6,1)**(1/2.4)-.055)
cv2.imwrite(O+'/lake_ice_albedo.png',(np.clip(srgb(np.clip(col,0,1)),0,1)[...,::-1]*255).astype('u1'))
h=blur(hgt,.9); gx=(np.roll(h,-1,1)-np.roll(h,1,1))*3.2; gy=(np.roll(h,-1,0)-np.roll(h,1,0))*3.2; nz=1/np.sqrt(gx*gx+gy*gy+1); nn=np.stack([-gx*nz,gy*nz,nz],-1)*.5+.5; cv2.imwrite(O+'/lake_ice_normal.png',(np.clip(nn[...,::-1],0,1)*255).astype('u1'))
cv2.imwrite(O+'/lake_ice_mask.png',(np.clip(np.stack([np.zeros((N,N)),np.ones((N,N)),np.zeros((N,N)),1-rough],-1),0,1)[...,[2,1,0,3]]*255).astype('u1')); cv2.imwrite('Captures/icetex.jpg',cv2.resize(cv2.imread(O+'/lake_ice_albedo.png'),(900,900)))
