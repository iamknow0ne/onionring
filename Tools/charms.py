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

# ---- eleven more
drop=np.minimum(circ(0,-.20,.34),L(u*(1+np.clip(v+.2,0,1)*3.2),(v-.10)*.72)-.34)
draw('reedred',[(np.maximum(abs(V_)-.10,abs(U_)-.74),.10,(.40,.10,.08),0,0)]+[(np.maximum(abs(V_)-.11,abs(U_-k)-.022),.03,(.20,.05,.04),0,0) for k in(-.45,.05,.55)]+[(np.minimum(circ(.30,-.42,.15),L((u-.30)*(1+np.clip(v+.42,0,1)*5),(v+.26)*.8)-.15),.12,(.70,.03,.04),0,.35)],cord=False)
bend=u+.30*(v+.1)**2; draw('fang',[(np.maximum(abs(bend-.05)-.20*np.clip((v+.78)/.95,0,1)**.7,np.maximum(v-.30,-.78-v)),.16,bone,0,0),(box(.02,.36,.24,.11,.05),.08,silver,1,0),(circ(.02,.36,.07),.05,(.6,.05,.06),0,.3)])
bl=np.minimum(np.maximum(L(u,(v+.04)*.86)-.42,-(v+.34)),box(0,-.34,.50,.055,.03)); draw('hush',[(bl,.20,(.34,.40,.44),1,0),(circ(0,-.50,.09),.08,iron,1,0),(np.maximum(abs(v+.05+.10*u)-.11,L(u,v)-.56),.05,(.30,.26,.22),0,0),(seg(.36,-.06,.60,-.34,.05),.05,(.30,.26,.22),0,0)])
an=np.minimum(np.minimum(box(.02,.12,.50,.15,.03),np.maximum(L((u+.50)*.7,(v-.12)*1.6)-.26,u+.35)),np.minimum(np.maximum(abs(u)-.18-.5*np.clip(-.18-v,0,.3)**1.2,abs(v+.18)-.22),box(0,-.46,.42,.11,.03))); draw('anvil',[(an,.12,iron,1,0),(box(.10,.245,.32,.02,.01),.02,silver,1,0)],cord=False)
P=[(-.44,.30),(-.02,.58),(.44,.30),(.30,-.40),(-.12,-.62),(-.42,-.30)]; d=-9*np.ones_like(u)
for i in range(6):
    (ax,ay),(bx,by)=P[i],P[(i+1)%6]; ex,ey=bx-ax,by-ay; l=np.hypot(ex,ey); d=np.maximum(d,((u-ax)*(-ey)+(v-ay)*ex)/l)
crk=np.minimum(np.minimum(seg(-.30,.30,.02,.06,.022),seg(.02,.06,.24,.22,.018)),np.minimum(seg(.02,.06,-.08,-.38,.024),seg(-.04,-.14,.24,-.26,.016))); draw('kiln',[(d,.12,(.36,.17,.10),0,0),(np.maximum(crk,d+.03),.02,(1,.45,.08),0,.95)])
hx=np.maximum(np.maximum(abs(u),abs(u*.5+v*.866)),abs(u*.5-v*.866)); draw('rimeglass',[(hx-.52,.09,(.42,.62,.74),.4,.15),(hx-.40,.04,(.62,.84,.96),.3,.35)]+[(np.minimum(seg(0,0,.34*np.cos(a),.34*np.sin(a),.018),np.minimum(seg(.20*np.cos(a),.20*np.sin(a),.28*np.cos(a+.45),.28*np.sin(a+.45),.013),seg(.20*np.cos(a),.20*np.sin(a),.28*np.cos(a-.45),.28*np.sin(a-.45),.013))),.015,(.92,.98,1),0,.6) for a in np.arange(6)*np.pi/3])
draw('wire',[(abs(L(u,(v+.05)*(2.0))-.40+.0*i)-.05,.05,(.72,.36,.16),1,0) for i in range(1)]+[(abs(L(u,(v+.05-dy)*2.6)-.42)-.042,.045,(.78,.40,.18),1,0) for dy in(-.34,-.17,0,.17,.34)]+[(seg(.40,.32,.62,.60,.035),.035,(.80,.42,.18),1,0),(np.minimum(seg(.62,.60,.70,.42,.014),seg(.70,.42,.80,.52,.014)),.014,(.7,.85,1),0,.95)],cord=False)
draw('grip',[(np.minimum.reduce([box(-.30+.20*i,.02-.03*abs(i-1.3),.085,.30,.08) for i in range(4)]),.09,(.46,.40,.34),1,0),(box(0,-.34,.40,.16,.07),.10,(.40,.34,.28),1,0),(seg(.36,-.30,.56,.02,.09),.09,(.46,.40,.34),1,0)]+[(circ(-.30+.20*i,.12-.03*abs(i-1.3),.035),.03,gold,1,0) for i in range(4)],cord=False)
tw=np.sin(v*11); draw('cord',[(np.maximum(abs(u-.13*tw)-.085,abs(v)-.72),.085,(.52,.10,.16),0,0),(np.maximum(np.maximum(abs(u+.13*tw)-.085,abs(v)-.72),-.02-np.cos(v*11)),.085,(.16,.14,.17),0,0),(box(0,.60,.24,.06,.02),.05,gold,1,0),(box(0,-.60,.24,.06,.02),.05,gold,1,0)],cord=False)
hrt=np.minimum(np.minimum(L(u+.22,v-.14),L(u-.22,v-.14))-.28,np.maximum(abs(u)*.74+abs(v+.02)*.68-.33,v-.10)) ; ck=np.minimum(seg(.05,.32,-.08,.08,.014),np.minimum(seg(-.08,.08,.10,-.10,.014),seg(.10,-.10,-.02,-.36,.012))); draw('glass',[(hrt,.22,(.86,.46,.52),.2,.30),(np.maximum(ck,hrt+.02),.012,(1,.95,.95),0,.8)])
cr=L((u)*(1+.10*n1),(v+.08)*1.35)-.46; draw('crumb',[(cr,.24,(.56,.36,.16),0,0),(np.maximum(cr+.16,-(v+.06)),.05,(.80,.62,.36),0,0)]+[(circ(a,b,c),.05,(.62,.42,.20),0,0) for a,b,c in((-.56,-.52,.07),(.52,-.56,.055),(.22,-.66,.04))],cord=False)
print('charms drawn')
