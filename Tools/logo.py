# logo.py <title.ttf> <out dir>: the name of the game, cut like a blade from pale steel, with the star's light caught in its lower edges
import sys,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import distance_transform_edt as edt,gaussian_filter as gf
F,O=sys.argv[1],sys.argv[2]; W,H=2400,900; rng=np.random.default_rng(4)
def noise(w,h,s,o=5):
    n=np.zeros((h,w),'f4'); a=1; t=0
    for k in range(o):
        q=rng.random((max(2,int(h/s)+2),max(2,int(w/s)+2))).astype('f4'); n+=a*cv2.resize(q,(w,h),interpolation=cv2.INTER_CUBIC); t+=a; a*=.55; s/=2.1
        if s<1.5: break
    return n/t
f=ImageFont.truetype(F,470); f.set_variation_by_axes([470]); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); t='Gloamreach'; b=d.textbbox((0,0),t,font=f); x0=(W-(b[2]-b[0]))//2-b[0]; y0=(H-(b[3]-b[1]))//2-b[1]-30; d.text((x0,y0),t,font=f,fill=255)
m=np.asarray(im).astype('f4')/255
# worn edges
n1=noise(W,H,26); n2=noise(W,H,7,3); dist=edt(m>.5)-edt(m<=.5); dist=dist+(n1-.5)*1.6+(n2-.5)*1.4; A=np.clip(dist/1.6+.5,0,1); A=gf(A,.6)
R=60.; h=np.clip(dist/R,0,1); h=gf(h,1.0)*R*.62; br=cv2.resize(rng.random((H//2,W//60)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC); nick=np.clip((noise(W,H,38,4)-.63)*9,0,1)*np.clip(1-dist/16,0,1); hs=h+(br-.5)*.07+(noise(W,H,90,4)-.5)*2.2-nick*1.6; hs=gf(hs,.6); ridge=np.clip(1-np.abs(np.gradient(h)[0])*4,0,1)*np.clip(1-np.abs(np.gradient(h)[1])*4,0,1)*(dist>6)
gy,gx=np.gradient(hs); N=np.stack([-gx,-gy,np.full_like(gx,.62)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
def lit(L,p=1): L=np.array(L,'f4'); L/=np.linalg.norm(L); return np.clip((N*L).sum(-1),0,1)**p
Y=np.linspace(0,1,H,dtype='f4')[:,None]*np.ones((1,W),'f4'); X=np.linspace(0,1,W,dtype='f4')[None]*np.ones((H,1),'f4')
alb=np.array([.80,.76,.69],'f4')[None,None]*(.78+.35*noise(W,H,120)[...,None])*(.92+.16*br[...,None])*(1.18-.62*np.clip((Y-.22)/.36,0,1))[...,None]
key=lit([-.40,-.85,.45])**1.35*1.22; rim=lit([.35,.9,.22],3); sp=lit([-.42,-.60,.68],34)
C=alb*(key[...,None]*np.array([1.18,1.12,1.02])+.17*np.array([.55,.72,1.0])+rim[...,None]*np.array([1.15,.46,.12])*(.10+1.25*np.clip((Y-.33)/.24,0,1)**1.4)[...,None])+sp[...,None]*np.array([1,.95,.85])*.8
# the light inside: fine fissures, hotter towards the foot of the letters
r=np.abs(noise(W,H,150,5)-.5); r2=np.abs(noise(W,H,60,4)-.5); foot=np.clip((Y-.36)/.30,0,1); cr=np.clip(1-r/(.0045+.010*foot),0,1)*.9+np.clip(1-r2/(.003+.007*foot),0,1)*.6; cr*=np.clip(dist/4,0,1)*(foot**2*.5); heat=gf(cr,5)*1.4+cr
E=np.stack([heat*1.35,heat*.50,heat*.11],-1); C=C*(1-.75*np.clip(cr,0,1)[...,None])+E
C*=(.62+.38*np.clip(dist/5,0,1))[...,None]; C+=ridge[...,None]*.05
# rule and star under the name
S=np.zeros((H,W),'f4'); cx,cy=W/2,y0+b[3]+78
xx,yy=np.meshgrid(np.arange(W)-cx,np.arange(H)-cy); L=760; tap=np.clip(1-np.abs(xx)/L,0,1); line=np.clip(1.6*tap**.6+.2-np.abs(yy),0,1)*(np.abs(xx)>74)*(tap>0); line2=np.clip(1.0*tap**.8-np.abs(np.abs(yy)-9),0,1)*(np.abs(xx)>150)*(tap>.25)*.55
def star(r,k,w,rot): 
    a=np.arctan2(yy,xx)+rot; q=np.hypot(xx,yy); s=np.abs(((a/(2*np.pi)*k)%1)-.5)*2; e=w*r+(r-w*r)*np.clip(s,0,1)**2.6; return np.clip(e-q,0,1.)
st=np.maximum(star(56,4,.16,0),star(30,4,.22,np.pi/4)); hole=np.clip(np.abs(np.hypot(xx,yy)-40)-1.4,0,1); ringm=np.clip(1.6-np.abs(np.hypot(xx,yy)-40),0,1)*.75
S=np.clip(np.maximum(np.maximum(line,line2),np.maximum(st,ringm)),0,1); gc=np.array([1.0,.74,.38])
Cs=np.ones((H,W,3))*gc*(.75+.35*noise(W,H,30)[...,None]); Cs+=st[...,None]*np.array([.35,.32,.28])
a=np.maximum(A,S); col=np.where((S>A)[...,None],Cs,C); col=np.clip(col,0,1.6); col=col/(1+np.clip(col-.8,0,9)*.55)
rgb=np.clip(col,0,1)**(1/1.55)
# colour carried past the edge so no dark fringe shows
k=a>.02; idx=edt(~k,return_distances=False,return_indices=True); rgb=rgb[idx[0],idx[1]]
sh=np.clip(gf(a,14)*.75,0,1); # soft shadow baked under it so it reads on snow
out=np.dstack([rgb*a[...,None]+0*(1-a[...,None]),1-(1-a)*(1-sh*.8)]); al=out[...,3:]; out[...,:3]=np.where(al>1e-3,out[...,:3]/np.maximum(al,1e-3),0)
png=(np.clip(out,0,1)*255+.5).astype('u1'); cv2.imwrite(O+'/logo.png',cv2.cvtColor(png,cv2.COLOR_RGBA2BGRA))
g=heat*A+st*.9; g=gf(g,10)*1.1+gf(g,38)*2.0; g=np.clip(g,0,1); G=np.dstack([np.full((H,W),1.),np.full((H,W),.52),np.full((H,W),.16),g]); cv2.imwrite(O+'/logo_glow.png',cv2.cvtColor((cv2.resize(G.astype('f4'),(W//2,H//2),interpolation=cv2.INTER_AREA)*255).astype('u1'),cv2.COLOR_RGBA2BGRA))
bg=np.zeros((H,W,3),'f4')+np.array([.05,.065,.09])+.10*Y[...,None]; v=bg*(1-out[...,3:])+out[...,:3]*out[...,3:]; v=v+g[...,None]*np.array([1,.52,.16])*.35; cv2.imwrite('prev.jpg',cv2.cvtColor((np.clip(v,0,1)*255).astype('u1'),cv2.COLOR_RGB2BGR)[80:860])
