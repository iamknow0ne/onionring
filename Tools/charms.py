# charms drawn as small lit reliefs: a height field per shape, shaded from the upper left
import numpy as np, os
N=256*3; y,x=np.mgrid[0:N,0:N]; u=(x+.5)/N*2-1; v=1-(y+.5)/N*2; rng=np.random.default_rng(4)
def noise(k,o=4):
    import numpy.fft as F
    f=np.fft.fftfreq(N)[:,None]**2+np.fft.fftfreq(N)[None]**2; w=1/(f*N*N+k*k)**1.1; z=np.real(F.ifft2(F.fft2(rng.standard_normal((N,N)))*w)); return (z-z.mean())/z.std()
n1=noise(6); n2=noise(26); L=np.hypot
circ=lambda cx,cy,r:L(u-cx,v-cy)-r
def seg(ax,ay,bx,by,r):
    dx,dy=bx-ax,by-ay; h=np.clip(((u-ax)*dx+(v-ay)*dy)/(dx*dx+dy*dy),0,1); return L(u-ax-dx*h,v-ay-dy*h)-r
box=lambda cx,cy,hx,hy,r=0:L(np.maximum(abs(u-cx)-hx+r,0),np.maximum(abs(v-cy)-hy+r,0))+np.minimum(np.maximum(abs(u-cx)-hx+r,abs(v-cy)-hy+r),0)-r
def height(d,b): return np.sqrt(np.clip(1-(1-np.clip(-d/b,0,1))**2,0,1))*b
def draw(name,layers,cord=True):
    A=np.zeros((N,N)); C=np.zeros((N,N,3))
    if cord:
        c=np.minimum(seg(-.10,.62,-.42,1.1,.022),seg(.10,.62,.42,1.1,.022)); layers=[(np.minimum(c,abs(circ(0,.62,.11))-.028),.03,(.34,.24,.16),.2,0)]+layers
    for d,b,col,met,glow in layers:
        h=height(d,b)+.004*n2*(met>.5)+.010*n1; gy,gx=np.gradient(h,2/N); gx=gx; gy=-gy; nz=1/np.sqrt(1+gx*gx+gy*gy); nx,ny=-gx*nz,-gy*nz
        l=np.array([-.5,.65,.58]); l/=np.linalg.norm(l); df=np.clip(nx*l[0]+ny*l[1]+nz*l[2],0,1); hv=l+np.array([0,0,1]); hv/=np.linalg.norm(hv); sp=np.clip(nx*hv[0]+ny*hv[1]+nz*hv[2],0,1)**(18 if met<.5 else 34)
        rim=np.clip(1-nz,0,1)**2*np.clip(.4+nx*.6-ny*.2,0,1); base=np.array(col)[None,None]*(1+.16*n1[...,None]+.10*n2[...,None])
        q=base*(.16+.95*df[...,None])*(1 if met<.5 else .72)+(np.array(col)*.6+.4 if met>.5 else np.ones(3)*.35)[None,None]*(sp*(1.1 if met>.5 else .35))[...,None]+rim[...,None]*np.array([.35,.45,.6])*.5
        if glow: q=q*(1-glow)+np.array(col)*glow*(.55+1.1*np.clip(-d/(b*2),0,1)[...,None])
        a=np.clip(-d*N/2,0,1); C=C*(1-a[...,None])+np.clip(q,0,1.6)*a[...,None]; A=np.maximum(A,a)
        sh=None
    S=C.reshape(256,3,256,3,3).mean((1,3)); a=A.reshape(256,3,256,3).mean((1,3)); S=np.where(a[...,None]>0,S/np.maximum(a[...,None],1e-3),0); S=np.clip(S/(1+.25*S)*1.18,0,1)**(1/2.2)
    from PIL import Image; os.makedirs('Assets/Gloam/Resources/I',exist_ok=True); Image.fromarray((np.dstack([S,a])*255).astype('u1'),'RGBA').save('Assets/Gloam/Resources/I/q_%s.png'%name)
gold=(.62,.42,.14); iron=(.30,.31,.34); bone=(.62,.55,.42); silver=(.55,.58,.62)
flame=np.maximum(L(u*1.25,(v+.20))-.34,-9); tip=L(u*(1.25+np.clip(v+.1,0,1)*2.4)-.10*np.sin(v*5),(v+.05)*.62)-.33; fl=np.minimum(flame,tip)
draw('banked',[(circ(0,-.1,.62),.10,iron,1,0),(circ(0,-.1,.50),.04,(.05,.03,.03),0,0),(fl,.22,(1,.36,.06),0,.75),(L(u*1.7,v+.28)-.20,.16,(1,.80,.35),0,.9)])
knot=[(abs(L(u*1.0-cx,(v-cy))-.27)-.062,.06,(.42,.05,.09),0,0) for cx,cy in((-.21,.08),(.21,.08),(0,-.28))]; draw('widow',knot+[(circ(0,-.04,.10),.09,(.55,.08,.13),0,.15)])
hole=-box(0,-.05,.13,.13,.02); draw('coin',[(np.maximum(circ(0,-.05,.58),hole),.05,gold,1,0),(np.maximum(abs(circ(0,-.05,.50))-.028,hole),.03,(.75,.52,.2),1,0)]+[(seg(np.cos(a)*.24,-.05+np.sin(a)*.24,np.cos(a)*.40,-.05+np.sin(a)*.40,.022),.025,(.75,.52,.2),1,0) for a in np.arange(8)*np.pi/4+.39])
w=.20+.30*np.clip((.35-v)/.75,0,1)**1.6; bell=np.maximum(np.maximum(abs(u)-w,v-.36),-.48-v)*.9; draw('bell',[(circ(0,-.56,.10),.09,iron,1,0),(np.minimum(bell,L(u/1.0,(v-.34)*1.2)-.21),.20,(.46,.36,.20),1,0),(box(0,-.44,.53,.045,.04),.045,(.55,.43,.24),1,0),(box(0,.02,.30,.02,.02),.02,(.6,.47,.26),1,0)])
X,Y=u/.52,(v+.10)/.52; f=(X*X+Y*Y-1)**3-X*X*Y**3; gy_,gx_=np.gradient(f,2/N); heart=np.clip(f/np.maximum(np.hypot(gx_,gy_),.35),-1,1)
draw('salt',[(heart,.16,(.74,.74,.76),0,.12)])
draw('falcon',[(abs(L(u,(v+.12)*1.25)-.46)-.10,.10,silver,1,0),(seg(-.20,.18,0,.30,.06),.05,gold,1,0),(seg(.20,.18,0,.30,.06),.05,gold,1,0),(L(u,v-.26)-.12,.11,(.10,.50,.24),0,.35)])
draw('ox',[(np.maximum(box(0,-.08,.56,.46,.12),-box(0,-.08,.36,.27,.08)),.10,(.52,.34,.17),1,0),(seg(-.46,-.08,.36,-.08,.055),.055,iron,1,0)]+[(circ(sx*.46,-.08+sy*.36,.05),.05,gold,1,0) for sx in(-1,1) for sy in(-1,1)],cord=False)
cand=L(u*2.6,(v-.40)*1.0)-.20; draw('candle',[(L(u,(v+.60)*2.6)-.42,.08,gold,1,0),(box(0,-.22,.115,.40,.03),.11,(.72,.62,.44),0,.1),(seg(0,.16,0,.26,.014),.014,(.05,.04,.04),0,0),(np.minimum(cand,L(u*2.2,v-.30)-.15),.12,(1,.62,.18),0,.9)],cord=False)
draw('thread',[(box(0,.38,.34,.07,.04),.06,(.40,.26,.15),0,0),(box(0,-.52,.34,.07,.04),.06,(.40,.26,.15),0,0)]+[(seg(-.24,.27-i*.092+.02,.24,.27-i*.092-.02,.05),.05,(.24+.05*(i%2),.22+.05*(i%2),.62),0,.22) for i in range(9)]+[(seg(.24,-.42,.50,-.70,.016),.016,(.35,.33,.8),0,.3)],cord=False)
rot=lambda a:(u*np.cos(a)+v*np.sin(a),-u*np.sin(a)+v*np.cos(a)); U_,V_=rot(.6)
draw('reed',[(np.maximum(abs(V_)-.115,abs(U_)-.72),.115,(.44,.52,.24),0,0)]+[(np.maximum(abs(V_)-.125,abs(U_-k)-.022),.03,(.30,.34,.16),0,0) for k in(-.45,.05,.55)]+[(L(U_-k,V_-.03)-.042,.02,(.03,.03,.02),0,0) for k in(-.30,-.18,.20,.32)],cord=False)
draw('farrier',[(np.maximum(abs(L(u*1.12,v+.02)-.44)-.115,-(v+.38)-abs(u)*0),.09,iron,1,0)]+[(L(np.abs(u)-a,v-b)-.028,.02,(.04,.04,.045),0,0) for a,b in((.38,-.05),(.34,.18),(.17,.34),(.36,-.25))]+[(np.maximum(abs(u)-.05*(1-np.clip((-.25-v)/.55,0,1))-.004,np.maximum(v-.02,-.82-v)),.045,silver,1,0),(box(0,.03,.10,.05,.02),.05,silver,1,0)],cord=False)
P=[(-.40,.28),(.05,.55),(.42,.16),(.24,-.40),(-.10,-.66),(-.46,-.16)]; d=-9*np.ones_like(u)
for i in range(6):
    (ax,ay),(bx,by)=P[i],P[(i+1)%6]; ex,ey=bx-ax,by-ay; l=np.hypot(ex,ey); d=np.maximum(d,((u-ax)*(-ey)+(v-ay)*ex)/l*1)
band=.5+.5*np.sin((u*1.4+v)*6); draw('mirror',[(d,.05,(.50,.60,.68),1,0),(d+.07,.02,(.70,.84,.95),1,.25),(np.maximum(d+.07,abs(u*.8+v*.6-.05)-.07),.02,(.92,.97,1),1,.55)])
draw('moss',[(abs(L(u,(v+.06)+.03*np.sin(9*np.arctan2(v+.06,u)))-.46)-.085-.02*np.sin(26*np.arctan2(v+.06,u)+20*L(u,v+.06)),.09,(.18,.34,.09),0,0)]+[(circ(.46*np.cos(a),-.06+.46*np.sin(a),.09+.03*((i*7)%3)),.08,(.26,.46,.12),0,0) for i,a in enumerate(np.arange(9)*.698)],cord=False)
print('charms drawn')
