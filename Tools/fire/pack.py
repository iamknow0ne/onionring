# pack.py <scene>: raw frames -> one sheet of light/heat/smoke, one of motion
import numpy as np,sys,cv2
from view import fr
S={'camp':dict(k=.040,crop=(24,128,184,444),cell=(256,504),loop=1,base=.52,dt=1.1,tn=1.62),'wide':dict(k=.060,crop=(0,56,480,256),cell=(512,216),loop=1,base=.34,dt=1.1,tn=1.45),'ball3':dict(k=.12,crop=(28,18,260,250),cell=(256,256),loop=0,base=0,dt=1.0,tn=1.38)}
def ramp(t): # what soot looks like as it cools
    x=[0,.22,.40,.58,.76,.92,1.1]; c=np.array([[.02,0,0],[.30,.018,.002],[.85,.10,.008],[1.35,.33,.03],[1.75,.72,.12],[2.1,1.25,.42],[2.4,1.9,1.1]]); return np.stack([np.interp(t,x,c[:,i]) for i in range(3)],-1)
def load(d,i,q):
    a=fr(d,i); x0,y0,x1,y1=q['crop']; a=a[y0:y1,x0:x1]; h=a.shape[0]
    if q['base']: y=(h-1-np.arange(h))/h; g=np.clip(y/q['base'],0,1); g=g*g*(3-2*g); a=a.copy(); a[...,1]*=(.66+.34*g)[:,None]; a[...,:2]*=(.05+.95*g)[:,None,None]
    return a
def main(d,prev=False):
    q=S[d]; n=64; cw,ch=q['cell']; A=[]
    import os; tot=len([f for f in os.listdir(d) if f.endswith('.raw')])
    for i in (range(0,64,8) if prev else range(n)):
        a=load(d,i,q)
        if q['loop'] and i<16 and tot>=80: b=load(d,64+i,q); w=i/16; w=w*w*(3-2*w); a=a*w+b*(1-w)
        L,TL,D,V1,V2,W=[a[...,c] for c in range(6)]; I=1-np.exp(-L*q['k']); T=np.clip(TL/np.maximum(L,1e-4)/q['tn'],0,1.1)/1.1; sm=1-np.exp(-D*.05); sc=q['dt']; x0,y0,x1,y1=q['crop']; NX=x1-x0; NY=y1-y0; vx=np.where(W>1e-3,V1/np.maximum(W,1e-3),0)*sc*2/NX; vy=np.where(W>1e-3,V2/np.maximum(W,1e-3),0)*sc*2/NY
        A.append([cv2.resize(z.astype('f4'),(cw,ch),interpolation=cv2.INTER_CUBIC if cw>=a.shape[1] else cv2.INTER_AREA) for z in (np.sqrt(np.clip(I,0,1)),T,sm)]+[cv2.GaussianBlur(cv2.resize(z.astype('f4'),(cw//2,ch//2),interpolation=cv2.INTER_AREA),(0,0),2) for z in (vx,vy)])
    if prev:
        im=[]
        for z in A: I=np.clip(z[0],0,1)[...,None]**2; c=ramp(z[1]*1.1)*I*2.2; s=np.clip(z[2],0,1)[...,None]; bg=.035*(1-s*.7); c=bg*(1-I*.5)+c; im.append(np.clip(1-np.exp(-c*1.3),0,1)**.4545)
        cv2.imwrite('p.png',(np.hstack(im)[...,::-1]*255).astype('u1')); return
    sh=np.zeros((ch*8,cw*8,3),'u1'); mv=np.full((ch*4,cw*4,3),128,'u1'); mx=max(float(np.abs(np.stack([z[3],z[4]])).max()) for z in A); mx=min(mx,.12)
    for i,z in enumerate(A):
        r,c=divmod(i,8); f=[np.clip(v,0,1).copy() for v in z[:3]]; 
        for v in (f[0],f[2]): v[:2]=0; v[:,:2]=0; v[:,-2:]=0
        sh[r*ch:(r+1)*ch,c*cw:(c+1)*cw]=np.stack([f[2],f[1],f[0]],-1)*255+.5
        h2,w2=ch//2,cw//2; mv[r*h2:(r+1)*h2,c*w2:(c+1)*w2,2]=np.clip(z[3]/mx*127+128,0,255); mv[r*h2:(r+1)*h2,c*w2:(c+1)*w2,1]=np.clip(z[4]/mx*127+128,0,255)
    cv2.imwrite(f'fire_{d}.png',sh); cv2.imwrite(f'fire_{d}_mv.png',mv); print(d,sh.shape,'mv scale',mx)
if __name__=='__main__': main(sys.argv[1],len(sys.argv)>2)
