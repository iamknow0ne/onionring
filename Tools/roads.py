# benches the steep stretches of road into the mountainside so they can be walked, and moves whatever stands there with the ground
import numpy as np,json,cv2,os,shutil
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d,map_coordinates,binary_dilation
R='Assets/Gloam/Resources/W/'; O='Assets/Gloam/World/'; N=2049; S=1200.; D=S/(N-1); G=.70
src='Tools/dl/height0.bytes'; js='Tools/dl/world0.json'
for a,b in((src,R+'height.bytes'),(js,R+'world.json'),('Tools/dl/ctl0_0.png',R+'ctl0.png'),('Tools/dl/ctl1_0.png',R+'ctl1.png'),('Tools/dl/detail_0.png',R+'detail.png')):
    if not os.path.exists(a): shutil.copy(b,a)
H=np.fromfile(src,'<u2').reshape(N,N).astype('f8')/65535*240-30; H0=H.copy(); J=json.load(open(js)); X=np.linspace(-S/2,S/2,N)
at=lambda A,p:map_coordinates(A,[(p[:,1]+S/2)/D,(p[:,0]+S/2)/D],order=1,mode='nearest')
def res(r):
    r=np.array(r,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))]; k=np.r_[True,np.diff(s)>1e-6]; r,s=r[k],s[k]; t=np.arange(0,s[-1],1.); p=np.c_[np.interp(t,s,r[:,0]),np.interp(t,s,r[:,1])]; return gaussian_filter1d(p,3,axis=0,mode='nearest')
path=np.zeros((N,N)); tot=0; new=[]; BP=[]
for it in range(5):
    for ri,r in enumerate(J['roads']):
        p=res(r); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nr=np.c_[-t[:,1],t[:,0]]; h=gaussian_filter1d(at(H,p),2.5,mode='nearest'); lat=np.max([abs(at(H,p+nr*k)-at(H,p+nr*(k-1.5)))/1.5 for k in(-1.5,0,1.5,3)],0); gr=abs(np.gradient(gaussian_filter1d(h,2)))
        bad=binary_dilation((lat>.42)|(gr>G),iterations=14); 
        if it==0: new.append(p)
        if not bad.any(): continue
        BP.append(p[bad])
        i=np.arange(len(h)); L=h.copy(); U=h.copy()
        for a in range(1,len(h)): L[a]=min(L[a],L[a-1]+G); U[a]=max(U[a],U[a-1]-G)
        for a in range(len(h)-2,-1,-1): L[a]=min(L[a],L[a+1]+G); U[a]=max(U[a],U[a+1]-G)
        q=gaussian_filter1d((L+U)/2,3,mode='nearest'); tot+=bad.sum() if it==0 else 0; amt=gaussian_filter1d(bad.astype(float),5); amt=np.clip(amt*1.6,0,1)
        lo=((p.min(0)-14+S/2)/D).astype(int).clip(0,N-1); hi=((p.max(0)+14+S/2)/D).astype(int).clip(0,N-1); gx,gz=np.meshgrid(X[lo[0]:hi[0]+1],X[lo[1]:hi[1]+1]); d,k=cKDTree(p).query(np.c_[gx.ravel(),gz.ravel()],distance_upper_bound=12 if it<2 else 5,workers=-1); ok=np.isfinite(d); e=np.clip((d[ok]-(2.9 if it<2 else 2.2))/(7.5 if it<2 else 2.6),0,1); w=(1-e*e*(3-2*e))*amt[k[ok]]; sub=H[lo[1]:hi[1]+1,lo[0]:hi[0]+1].copy().ravel(); sub[ok]=sub[ok]*(1-w)+q[k[ok]]*w; H[lo[1]:hi[1]+1,lo[0]:hi[0]+1]=sub.reshape(gx.shape)
        pw=np.clip(1.6-d[ok]/1.7,0,1)*amt[k[ok]]; ps=path[lo[1]:hi[1]+1,lo[0]:hi[0]+1].copy().ravel(); ps[ok]=np.maximum(ps[ok],pw); path[lo[1]:hi[1]+1,lo[0]:hi[0]+1]=ps.reshape(gx.shape)
NB=np.vstack(BP); im=np.ones((N,N),'u1'); c=((NB+S/2)/D).round().astype(int).clip(0,N-1); im[c[:,1],c[:,0]]=0; ds=cv2.distanceTransform(im,cv2.DIST_L2,5)*D; w=np.clip((ds-2.2)/1.2,0,1)*np.clip((17-ds)/4,0,1); from scipy.ndimage import gaussian_filter as gf; H=H*(1-w)+gf(H,2.4)*w
dH=H-H0; print('benched',int(tot),'m; largest cut',dH.min().round(1),'fill',dH.max().round(1))
f=lambda x,z:float(at(dH,np.array([[x,z]]))[0]); pth=lambda x,z:float(at(path,np.array([[x,z]]))[0]); keep=[]; gone={}; BT=cKDTree(np.vstack(BP))
for q in J['place']:
    n,x,y,z=q[:4]; big=not n.startswith('ruin'); 
    rad=9 if 'cliff' in n else 6 if 'rock_face' in n else 0
    if pth(x,z)>.05 and big or rad and BT.query([x,z])[0]<rad*max(q[7],.6): gone[n]=gone.get(n,0)+1; continue
    q[2]=round(y+f(x,z),2); keep.append(q)
J['place']=keep; print('cleared',gone)
for k in('spawns',): 
    for q in J[k]: q[2]=round(q[2]+f(q[1],q[3]),2)
for k in('chests','wicks'):
    for q in J[k]: q[1]=round(q[1]+f(q[0],q[2]),2)
J['roads']=[p[::4].round(1).tolist() for p in new]
for o in(R,O): json.dump(J,open(o+'world.json','w')); ((H+30)/240*65535).clip(0,65535).astype('<u2').tofile(o+'height.bytes')
P=cv2.resize(path.astype('f4'),(2048,2048),interpolation=cv2.INTER_AREA)[...,None]
a=cv2.imread('Tools/dl/ctl0_0.png',-1).astype('f4'); b=cv2.imread('Tools/dl/ctl1_0.png',-1).astype('f4'); m=np.clip(P*1.1,0,.94); a*=1-m; b*=1-m; b[...,1]+=255*m[...,0]; dt=cv2.imread('Tools/dl/detail_0.png',-1).astype('f4'); dt*=1-np.clip(P*1.3,0,1)
for o in(R,O): cv2.imwrite(o+'ctl0.png',a.clip(0,255).astype('u1')); cv2.imwrite(o+'ctl1.png',b.clip(0,255).astype('u1')); cv2.imwrite(o+'detail.png',dt.clip(0,255).astype('u1'))
