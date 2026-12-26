# winter undergrowth sheet: dead grass, hay, reeds with plumes, heather, sedge; every blade a stroke
import sys,os; sys.path.insert(0,'Tools')
import numpy as np, cv2, math
import groundtex as G
O='Assets/Gloam/Art/PropTex/'; N=2048; r=np.random.default_rng(12); H=np.full((N,N),-1e6); C=np.zeros((N,N,3)); S=[]
def st(x,y,a,l,w,cu,z,c,sh): S.append([x,y,a,l,w,cu,z,*(np.array(c)*(1+r.normal(0,.07))),sh])
UP=-math.pi/2; hay=[(.50,.42,.29),(.44,.37,.25),(.60,.52,.38),(.37,.30,.20),(.33,.29,.185),(.42,.385,.25)]; U=r.uniform
def tuft(cx,by,n,hh,sp,w,cu,pal,base=60):
    for i in range(n): f=r.normal(0,1); f=max(-2.2,min(2.2,f)); a=UP+f*sp; l=hh*U(.55,1)*(1-.10*abs(f)); st(cx+f*base*.45+U(-12,12),by,a,l,U(*w),cu*f*U(.5,1.2)+U(-.12,.12),U(0,30),pal[int(r.integers(len(pal)))],U(.65,1.15))
def seed(cx,by,n,hh,sp): # flowering stalks
    for i in range(n):
        f=r.normal(0,sp); a=UP+f; l=hh*U(.8,1); cu=f*1.2+U(-.1,.1); c=(.47,.38,.24); st(cx+U(-30,30),by,a,l,3.4,cu,31,c,1); x,y,b=cx,by,a
        x=S[-1][0]
        for k in range(int(l)): x+=math.cos(b);y+=math.sin(b);b+=cu/l; (k>l*.72 and k%7==0) and [st(x,y,b+s*U(.25,.7),U(16,40)*(1.3-k/l)*2,U(2.4,4),s*.4,32+U(0,3),(.50,.40,.27),U(.8,1.15)) for s in(-1,1)]
def cell(x0,x1,y0,y1): # each plant is drawn alone, so nothing leaks into its neighbour
    global S; h=np.full((N,N),-1e6); c=np.zeros((N,N,3)); G.strands(c,h,np.array(S,'f8'),1); H[y0+3:y1-3,x0+3:x1-3]=h[y0+3:y1-3,x0+3:x1-3]; C[y0:y1,x0:x1]=c[y0:y1,x0:x1]; S=[]
def twig(x,y,a,l,w,lv): # heather: wiry stems, rows of dry bells
    cu=r.normal(0,.35); st(x,y,a,l,w,cu,10-lv,(.215,.155,.115),1); b=a; sd=1
    for k in range(int(l)):
        x+=math.cos(b);y+=math.sin(b);b+=cu/l; t=k/l
        if lv<2 and k%(38 if lv==0 else 30)==12 and t>.16: sd=-sd; twig(x,y,b+sd*U(.3,.65),l*(1.05-t)*U(.45,.65),w*.6,lv+1)
        if lv>=1 and k%6==0 and t>.12: s=1 if r.random()<.5 else -1; st(x,y,b+s*U(.5,1.1),U(9,16),U(5,8),s*.6,14+U(0,4),[(.33,.19,.18),(.27,.15,.12),(.40,.27,.24),(.20,.21,.11),(.17,.185,.095)][int(r.integers(5))],U(.75,1.25))
tuft(512,1022,150,900,.20,(2.6,5.2),.6,hay,80); seed(512,1022,7,980,.10); cells=[]; cell(0,1024,0,1024)
tuft(1536,1022,190,660,.33,(2.6,5.2),1.1,hay+[(.24,.22,.10)],120); cell(1024,2048,0,1024)
for cx in(256,768): # reeds
    for i in range(6 if cx==256 else 7):
        x0=cx+U(-120,120); l=U(640,990); f=U(-.07,.07); cu=f*1.4; c=(.50,.43,.29); st(x0,2046,UP+f,l,U(4.5,6.2),cu,20,c,U(.8,1.1)); x,y,b=x0,2046.,UP+f; sd=1
        for k in range(int(l)):
            x+=math.cos(b);y+=math.sin(b);b+=cu/l; t=k/l
            if k%150==60 and t<.72: sd=-sd; st(x,y,b+sd*U(.35,.8),U(110,230),U(4,7),sd*U(.4,1.6),21+U(0,4),(.45,.36,.215),U(.75,1.1))
            if t>.78 and k%4==0: q=(t-.78)/.22; [st(x,y,b+s*U(.15,.55),U(16,52)*math.sin(min(1,q*1.05+.12)*3.0)+10,U(1.8,3.2),s*.4+.6,24+U(0,6),(.37,.30,.235),U(.75,1.25)) for s in(-1,1)]
    cell(cx-256,cx+256,1024,2048)
for f in(-.22,.0,.22): twig(1280+f*60,2046,UP+f*.7,U(640,860),8,0)
cell(1024,1536,1024,2048)
tuft(1792,2046,150,840,.11,(2.4,4.6),1.6,[(.38,.35,.21),(.46,.39,.255),(.32,.31,.17),(.53,.46,.32),(.285,.28,.15)],70)
cell(1536,2048,1024,2048); A=(H>-1e5).astype('f4')
A=cv2.GaussianBlur(A,(0,0),.6); hh=np.where(H>-1e5,H,0).astype('f4'); no=cv2.GaussianBlur(hh,(0,0),.8); gx=(np.roll(no,-1,1)-np.roll(no,1,1))*.35; gy=(np.roll(no,-1,0)-np.roll(no,1,0))*.35; gx=np.clip(gx,-1.2,1.2)*(A>.6); gy=np.clip(gy,-1.2,1.2)*(A>.6); l=np.sqrt(gx*gx+gy*gy+1)
rgb=np.clip(C,0,1)**.68; hgt=1-(np.mgrid[0:N,0:N][0]%1024)/1024; rgb=np.clip(rgb*(.56+.62*np.clip(hgt*1.5,0,1))[...,None],0,1); m=(A>.5).astype('f4')[...,None]; 
fill=rgb*m; w=m.copy()
for s in(3,9,30,90): b=cv2.GaussianBlur(fill,(0,0),s); q=cv2.GaussianBlur(w,(0,0),s); q=q if q.ndim==3 else q[...,None]; rgb=np.where((w>.5)|(q<.004),rgb,b/np.maximum(q,1e-4)); w2=((w>.5)|(q>=.004)).astype('f4'); fill=rgb*w2; w=w2
yy=np.mgrid[0:N,0:N][0]; t=1-(yy%1024)/1024; occ=np.clip(.35+t*2.2,0,1)
cv2.imwrite(O+'winter_reed_albedo.png',np.dstack([(rgb[...,::-1]*255),A*255]).clip(0,255).astype('u1'),[16,1]); cv2.imwrite(O+'winter_reed_normal.png',(np.dstack([1/l,gy/l,-gx/l])*127+128).clip(0,255).astype('u1'),[16,1]); cv2.imwrite(O+'winter_reed_mask.png',np.dstack([hh*4,occ*255,hh*0,hh*0+60]).clip(0,255).astype('u1'),[16,1])
v=(rgb[...,::-1]*A[...,None]*255+np.array([225,215,205])*(1-A[...,None])).astype('u1'); cv2.imwrite('Captures/under.jpg',cv2.resize(v,(1400,1400),interpolation=cv2.INTER_AREA),[1,88]); print('undergrowth sheet')
