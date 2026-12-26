# rain on rock: droplets run down a height map, cut gullies and leave fans at the foot
import numpy as np
from numba import njit
@njit(cache=True)
def rain(h,w,n,seed,R=3,life=70,inertia=.06,cap=5.,mincap=.004,ero=.32,dep=.22,evap=.018,grav=5.):
    np.random.seed(seed); N,M=h.shape; W=np.zeros((2*R+1,2*R+1)); s=0.
    for i in range(-R,R+1):
        for j in range(-R,R+1): d=max(0.,1-np.sqrt(i*i+j*j)/(R+.001)); W[i+R,j+R]=d; s+=d
    W/=s
    for _ in range(n):
        x=np.random.random()*(M-2*R-3)+R+1; y=np.random.random()*(N-2*R-3)+R+1
        if np.random.random()>w[int(y),int(x)]: continue
        dx=0.;dy=0.;v=1.;wa=1.;sed=0.
        for _k in range(life):
            i=int(y);j=int(x);fx=x-j;fy=y-i; a,b,c,d=h[i,j],h[i,j+1],h[i+1,j],h[i+1,j+1]; gx=(b-a)*(1-fy)+(d-c)*fy; gy=(c-a)*(1-fx)+(d-b)*fx; H0=a*(1-fx)*(1-fy)+b*fx*(1-fy)+c*(1-fx)*fy+d*fx*fy
            dx=dx*inertia-gx*(1-inertia); dy=dy*inertia-gy*(1-inertia); l=np.sqrt(dx*dx+dy*dy)
            if l<1e-9: break
            dx/=l;dy/=l; x+=dx;y+=dy
            if x<R+1 or y<R+1 or x>=M-R-2 or y>=N-R-2 or w[int(y),int(x)]<.02: break
            p=int(y);q=int(x);u=x-q;t=y-p; H1=h[p,q]*(1-u)*(1-t)+h[p,q+1]*u*(1-t)+h[p+1,q]*(1-u)*t+h[p+1,q+1]*u*t; dh=H1-H0; C=max(-dh*v*wa*cap,mincap)
            if sed>C or dh>0:
                e=min(dh,sed) if dh>0 else (sed-C)*dep; sed-=e; h[i,j]+=e*(1-fx)*(1-fy); h[i,j+1]+=e*fx*(1-fy); h[i+1,j]+=e*(1-fx)*fy; h[i+1,j+1]+=e*fx*fy
            else:
                e=min((C-sed)*ero,-dh); sed+=e
                for ii in range(-R,R+1):
                    for jj in range(-R,R+1): h[i+ii,j+jj]-=e*W[ii+R,jj+R]*w[i+ii,j+jj]
            v=np.sqrt(max(0.,v*v-dh*grav)); wa*=1-evap
    return h
@njit(cache=True)
def slump(h,w,it,mx): # what stands steeper than it can hold comes down
    N,M=h.shape
    for _ in range(it):
        for i in range(1,N-1):
            for j in range(1,M-1):
                if w[i,j]<.02: continue
                for a,b in((0,1),(1,0),(1,1),(1,-1)):
                    l=1.41421 if a and b else 1.; d=h[i,j]-h[i+a,j+b]; e=abs(d)-mx*l
                    if e>0: q=e*.22*(1 if d>0 else -1)*w[i,j]; h[i,j]-=q; h[i+a,j+b]+=q
    return h
