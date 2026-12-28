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

# ---- ten more charms
import shutil
bot=np.minimum(box(0,-.18,.34,.34,.10),box(0,.26,.13,.12,.03)); draw('ink',[(bot,.16,(.16,.18,.36),.3,0),(box(0,.40,.17,.045,.03),.05,(.60,.44,.2),1,0),(box(0,-.22,.24,.17,.05),.05,(.04,.05,.14),0,0),(np.minimum(seg(.10,.36,.52,.86,.022),np.maximum(L((u-.40)*1.0+(v-.72)*-.84,((u-.40)*.84+(v-.72))*.42)-.13,-9)),.03,(.78,.76,.72),0,0)],cord=False)
draw('lens',[(circ(-.06,.12,.44),.10,(.62,.44,.18),1,0),(circ(-.06,.12,.36),.10,(.50,.66,.82),.2,.25),(np.maximum(circ(-.06,.12,.33),L(u+.18,v-.26)-.17),.02,(.85,.94,1),0,.55),(seg(.27,-.21,.56,-.62,.07),.07,(.34,.20,.12),0,0),(seg(.27,-.21,.34,-.31,.085),.05,(.62,.44,.18),1,0)],cord=False)
draw('cinch',[(np.maximum(abs(v+.06+.10*np.sin(u*2.2))-.16,abs(u)-.80),.06,(.36,.21,.12),0,0),(np.maximum(box(0,-.06,.27,.31,.09),-box(0,-.06,.15,.19,.05)),.08,(.58,.56,.54),1,0),(seg(0,-.06,.24,-.06,.035),.035,(.68,.66,.62),1,0)]+[(circ(k,-.06-.10*np.sin(k*2.2),.028),.02,(.05,.04,.03),0,0) for k in(-.66,-.50,-.36,.40,.56,.70)],cord=False)
draw('knuckle',[(np.maximum.reduce([np.minimum.reduce([circ(-.42+.28*i,.10-.05*abs(i-1.5),.19) for i in range(4)]+[box(0,-.22,.54,.18,.10)]),-np.minimum.reduce([circ(-.42+.28*i,.10-.05*abs(i-1.5),.095) for i in range(4)])]),.10,iron,1,0)]+[(circ(-.42+.28*i,.30-.05*abs(i-1.5),.05),.05,silver,1,0) for i in range(4)],cord=False)
br=[(np.maximum(abs(u-.17*np.sin(v*8+ph))-.095,abs(v+.02)-.60),.09,c,0,0) for ph,c in((0,(.50,.09,.11)),(2.09,(.62,.14,.12)),(4.19,(.38,.06,.09)))]; draw('braid',br+[(box(0,.62,.20,.055,.02),.05,gold,1,0),(box(0,-.62,.16,.05,.02),.05,gold,1,0),(np.maximum(abs(u)-.16*np.clip((-.62-v)/.2,0,1)-.03,np.maximum(v+.64,-.90-v)),.05,(.50,.09,.11),0,0)],cord=False)
Uf,Vf=rot(1.05); vane=np.maximum(abs(Vf+.05*Uf*Uf)-.19*np.sqrt(np.clip(1-((Uf-.08)/.66)**2,0,1))-.004,abs(Uf-.08)-.66); slit=np.minimum.reduce([seg(0,0,.001,.001,0.0)]+[np.maximum(abs(Uf-k-.35*abs(Vf))-.010,abs(Vf)-.2) for k in(-.28,.02,.34)]); draw('feather',[(np.maximum(vane,-slit),.10,(.52,.55,.60),0,0),(np.maximum(abs(Vf+.05*Uf*Uf)-.018,abs(Uf+.04)-.78),.02,(.80,.80,.78),0,0)],cord=False)
sd=np.maximum(L(u*1.45,(v+.05)*(.92+.22*np.clip(v,-1,1)))-.46,-9); draw('seed',[(sd,.24,(.28,.44,.54),.2,.10)]+[(np.maximum(seg(0,-.05,.30*np.cos(a),-.05+.36*np.sin(a),.014),sd+.03),.014,(.86,.96,1),0,.75) for a in np.arange(6)*np.pi/3+.5]+[(np.maximum(circ(0,-.05,.07),-9),.06,(.92,.99,1),0,.9)])
P=[(-.52,-.02),(-.20,.52),(.30,.46),(.54,.02),(.26,-.50),(-.30,-.46)]; d=-9*np.ones_like(u)
for i in range(6):
    (ax,ay),(bx,by)=P[i],P[(i+1)%6]; ex,ey=bx-ax,by-ay; l=np.hypot(ex,ey); d=np.maximum(d,((u-ax)*(-ey)+(v-ay)*ex)/l)
draw('lode',[(d+.02*n1,.20,(.16,.15,.18),1,0)]+[(seg(np.cos(a)*r0,np.sin(a)*r0,np.cos(a)*r1,np.sin(a)*r1,.018),.018,(.66,.67,.72),1,0) for a,r0,r1 in((.3,.36,.70),(.75,.40,.76),(1.3,.36,.66),(2.0,.40,.74),(2.7,.38,.72),(3.6,.36,.66),(4.4,.36,.72),(5.4,.40,.76))],cord=False)
tb=u+.16*v*v; draw('tooth',[(np.maximum(abs(tb)-.27*np.clip((v+.62)/.95,0,1)**.55,np.maximum(v-.44,-(v+.14)-.35*u-.12*np.sin(u*22))),.20,(.66,.60,.48),0,0),(np.maximum(abs(tb)-.23,np.maximum(v-.44,-(v+.06)-.35*u-.12*np.sin(u*22))),.05,(.80,.75,.62),0,0),(np.maximum(abs(tb+.30)-.20*np.clip((v+.62)/.95,0,1)**.55,np.maximum(v+.24+.35*u,-.62-v)),.12,(.62,.55,.42),0,0)],cord=False)
wx=circ(0,-.04,.50+.035*np.sin(7*np.arctan2(v+.04,u)+1)+.02*np.sin(13*np.arctan2(v+.04,u))); draw('wax',[(wx,.14,(.52,.05,.07),0,0),(abs(circ(0,-.04,.35))-.022,.03,(.66,.09,.10),0,0)]+[(np.minimum(L((u*np.cos(a)+(v+.04)*np.sin(a))*3.2,(-u*np.sin(a)+(v+.04)*np.cos(a)))-.27,9),.03,(.70,.11,.11),0,0) for a in(0,np.pi/2)],cord=False)

# ---- fourteen words, cut into black iron and still hot
def sig(name,c,shapes,glow=.92):
    c=np.array(c); draw(name,[(circ(0,0,.90),.10,(.055,.056,.068),1,0),(abs(circ(0,0,.80))-.018,.016,tuple(c*.55),1,.35)]+[(circ(.80*np.cos(a),.80*np.sin(a),.045),.03,tuple(c*.7),1,.4) for a in np.arange(4)*np.pi/2+np.pi/4]+[(s-.028,.05,tuple(c*.42),0,.55) for s in shapes]+[(s,.05,tuple(np.clip(c*1.15+.12,0,1)),0,glow) for s in shapes],cord=False); shutil.move('Assets/Gloam/Resources/I/q_%s.png'%name,'Assets/Gloam/Resources/I/s_%s.png'%name)
mini=np.minimum; Fi=(1,.40,.08); Ic=(.45,.80,1); St=(.52,.58,1); Li=(1,.74,.32); Bl=(.95,.10,.12); Vo=(.66,.42,1); Ea=(.86,.66,.42)
def star4(x,y,r,p=.56): return ((np.clip(abs(u-x)/r,1e-6,9)**p+np.clip(abs(v-y)/r,1e-6,9)**p)-1)*r*.35
Ul,Vl=rot(np.pi/4); sig('lance',Fi,[np.maximum(abs(Vl)-.115*np.clip((.62-Ul)/.55,0,1)*np.clip((Ul+.75)/.9,0,1)**.4-.004,abs(Ul)-.62)]+[seg(-.50,-.14+k*.0,-.16+k*.1,-.02+k*.1,.026) for k in(0,)]+[seg(-.14,-.50,-.02,-.16,.026)])
sig('fan',Ic,[np.maximum(L((u*np.cos(a)+(v+.52)*np.sin(a))/1-0,0*u)*0+abs(-(u)*np.sin(a)+(v+.52)*np.cos(a))-.05*np.clip(1.02-abs((u*np.cos(a)+(v+.52)*np.sin(a))-.62)/.42,0,1),abs((u*np.cos(a)+(v+.52)*np.sin(a))-.62)-.40) for a in np.pi/2+np.array([-.70,-.35,0,.35,.70])])
sig('fork',St,[mini.reduce([seg(0,.62,-.10,.30,.036),seg(-.10,.30,.08,.20,.032),seg(.08,.20,-.06,-.06,.030)]),mini.reduce([seg(-.06,-.06,-.34,-.24,.026),seg(-.34,-.24,-.26,-.36,.022),seg(-.26,-.36,-.46,-.56,.016)]),mini.reduce([seg(-.06,-.06,.26,-.20,.026),seg(.26,-.20,.18,-.34,.022),seg(.18,-.34,.42,-.58,.016)]),seg(-.06,-.06,.0,-.62,.018)])
sig('dawn',Li,[np.maximum(circ(0,-.16,.27),-(v+.16)),box(0,-.24,.58,.024,.01),box(0,-.38,.38,.020,.01)]+[seg(np.cos(a)*.38,-.16+np.sin(a)*.38,np.cos(a)*.60,-.16+np.sin(a)*.60,.026) for a in np.linspace(.18,np.pi-.18,7)])
sig('shell',Li,[abs(np.maximum(L(u*1.12,(v-.10)*.9)-.46,-(v+.46)-9))-.030,np.maximum(abs(L(u*1.12,(v-.10)*.9)-.30)-.020,-9),star4(0,.10,.24)])
sig('wisps',Vo,[circ(.44*np.cos(a),.44*np.sin(a),.075+.012*i) for i,a in enumerate(np.arange(5)*2*np.pi/5+np.pi/2)]+[np.maximum(abs(circ(0,0,.44))-.012,-mini.reduce([circ(.44*np.cos(a),.44*np.sin(a),.17) for a in np.arange(5)*2*np.pi/5+np.pi/2])),circ(0,0,.09)])
sig('step',Vo,[np.maximum(abs(u+.40)-.05,abs(v)-.44),np.maximum(abs(u-.40)-.05,abs(v)-.44)]+[np.maximum(abs(u-k)-.030,abs(v)-h) for k,h in((-.24,.012),(-.12,.012),(0,.012),(.12,.012),(.24,.012))]+[mini(seg(.10,.17,.26,0,.022),seg(.26,0,.10,-.17,.022))])
sig('pyre',Fi,[mini(L(u*1.4,v+.10)-.18,L(u*(1.5+np.clip(v,0,1)*3.4)-.06*np.sin(v*8),(v-.02)*.66)-.18)]+[np.maximum(abs(circ(0,-.04,r))-.020,-9) for r in(.42,)]+[mini(circ(.60*np.cos(a),-.04+.60*np.sin(a),.045),9) for a in np.arange(8)*np.pi/4])
sig('winter',Ic,[mini(seg(0,0,.60*np.cos(a),.60*np.sin(a),.026),mini(mini(seg(.32*np.cos(a),.32*np.sin(a),.48*np.cos(a+.42),.48*np.sin(a+.42),.020),seg(.32*np.cos(a),.32*np.sin(a),.48*np.cos(a-.42),.48*np.sin(a-.42),.020)),mini(seg(.17*np.cos(a),.17*np.sin(a),.27*np.cos(a+.5),.27*np.sin(a+.5),.018),seg(.17*np.cos(a),.17*np.sin(a),.27*np.cos(a-.5),.27*np.sin(a-.5),.018)))) for a in np.arange(6)*np.pi/3+np.pi/6])
sig('teeth',Ea,[np.maximum(np.maximum(abs(u-x-.10*(v+.44)*np.sign(x))-w*np.clip((h-v)/(h+.44),0,1),-.44-v),v-h) for x,h,w in((-.46,.02,.10),(-.22,.34,.12),(.04,.58,.13),(.30,.26,.12),(.52,-.06,.09))]+[box(0,-.54,.62,.020,.01)])
thr=[]; 
for i in range(40):
    t0,t1=i/40,(i+1)/40; f=lambda t:(-.55+1.1*t,.34*np.sin(t*9.4)*(1-.35*t)); a,b=f(t0),f(t1); thr.append(seg(a[0],a[1],b[0],b[1],.026))
sig('thread',Bl,[mini.reduce(thr),mini(circ(.52,-.36,.11),L((u-.52)*(1+np.clip(v+.36,0,1)*5),(v+.22)*.8)-.11)])
fig=lambda x:mini(circ(x,.36,.13),np.maximum(abs(u-x)-.10-.14*np.clip((.20-v)/.7,0,1),np.maximum(v-.18,-.56-v))); sig('shadow',Vo,[fig(-.16),np.maximum(abs(fig(.20))-.018,-(fig(-.16)-.05))])
sp=[]
for k in range(3):
    q=[(lambda t:( (.12+.50*t)*np.cos(t*3.6+k*2.094),(.12+.50*t)*np.sin(t*3.6+k*2.094)))(i/16) for i in range(17)]; sp.append(mini.reduce([seg(*q[i],*q[i+1],.040*(1-i/20)) for i in range(16)]))
sig('well',Vo,sp+[circ(0,0,.085)])
sig('rain',Li,[mini(circ(x,y,r),np.maximum(abs((u-x)*.8-(v-y)*.6)-r*.8*np.clip(1-((u-x)*.6+(v-y)*.8)/(r*5.5),0,1),np.maximum(-((u-x)*.6+(v-y)*.8),((u-x)*.6+(v-y)*.8)-r*5.5))) for x,y,r in((-.30,-.34,.105),(.12,-.16,.085),(-.20,.14,.065),(.30,-.48,.060),(.36,.16,.055))])
