# all sound is synthesised here: noise bands, struck modes, formants, slow strings
import numpy as np,os
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100; O='Assets/Gloam/Resources/A/'; os.makedirs(O,exist_ok=True); r=np.random.default_rng(7)
T=lambda d:np.arange(int(d*SR))/SR
def nz(d): return r.standard_normal(int(d*SR))
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[max(lo,15)/(SR/2),min(hi,21000)/(SR/2)],'band',output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f/(SR/2),'high',output='sos'),x)
def env(d,a,k,p=1): t=T(d); return np.minimum(t/a,1)**p*np.exp(-np.maximum(t-a,0)*k)
def sweep(x,f0,f1,q=3,n=24): # moving band-pass, done in overlapping blocks
    L=len(x); out=np.zeros(L); H=L//n+1
    for i in range(n+1):
        c=i*H; f=f0*(f1/f0)**(i/n); a,b=max(0,c-H),min(L,c+H)
        if b-a<64: continue
        s=bp(np.pad(x[a:b],(400,0),mode='reflect') if b-a>400 else x[a:b],f/(1+1/q),f*(1+1/q))[-(b-a):]; w=1-np.abs(np.arange(a,b)-c)/H; out[a:b]+=s*w
    return out
def modes(d,fs,ks,am=None): t=T(d); return sum((1 if am is None else am[i])*np.sin(2*np.pi*f*t+r.random()*6)*np.exp(-k*t) for i,(f,k) in enumerate(zip(fs,ks)))
def glide(d,fs): # fs list of (time frac, freq)
    t=np.linspace(0,1,int(d*SR)); f=np.interp(t,[a for a,_ in fs],[b for _,b in fs]); return np.cumsum(f)/SR*2*np.pi
def mix(d,*p):
    o=np.zeros(int(d*SR))
    for x,at in p: i=int(at*SR); n=min(len(x),len(o)-i); n>0 and o.__setitem__(slice(i,i+n),o[i:i+n]+x[:n])
    return o
def rev(x,d=1.2,w=.25,dark=3500): h=lp(r.standard_normal(int(d*SR))*np.exp(-T(d)*5/d),dark); h/=np.sqrt((h**2).sum()); y=np.concatenate([x,np.zeros(len(h))]); c=fftconvolve(x,h); c=np.pad(c,(0,max(0,len(y)-len(c))))[:len(y)]; return y*(1-w*.4)+c*w*3
def sv(n,x,g=.9,st=False):
    x=np.asarray(x); m=np.abs(x).max(); x=x/m*g; x=np.tanh(x*1.15)/np.tanh(1.15)*g; f=min(220,len(x)//8); 
    if not st: x[-f:]*=np.linspace(1,0,f)
    wavfile.write(O+n+'.wav',SR,(x*32767).astype('i2'))
def many(n,k,f):
    for i in range(k): sv(f'{n}~{i}',f(i))
U=lambda a,b:r.uniform(a,b)
def voice(d,f0,fm,rough=.3,br=.2): # pulse train through formants
    ph=glide(d,f0)+rough*np.cumsum(lp(nz(d),40)*60)/SR*2*np.pi; s=np.tanh(np.sin(ph)*3+np.sin(ph*.5)*rough*3)+br*nz(d); o=sum(bp(s,f*.82,f*1.2)*a for f,a in fm); return o+lp(s,300)*.3
many('swing',4,lambda i:sweep(nz(.34),U(500,700),U(1700,2600),2.2)*np.sin(np.pi*np.linspace(0,1,int(.34*SR)))**2.2)
many('swingH',3,lambda i:sweep(nz(.55),U(180,260),U(800,1100),1.8)*np.sin(np.pi*np.linspace(0,1,int(.55*SR)))**2+.5*lp(nz(.55),160)*np.sin(np.pi*np.linspace(0,1,int(.55*SR)))**3)
def flesh(i): d=.42; return mix(d,(bp(nz(.09),300,3800)*env(.09,.001,60),0),(lp(nz(.2),220)*env(.2,.002,28)*3.2,0),(np.sin(glide(.16,[(0,150),(1,48)]))*env(.16,.002,22)*1.4,0),*[(bp(nz(.05),U(500,900),U(2000,4200))*env(.05,.004,90)*U(.3,.8),U(.02,.2)) for _ in range(9)])
many('hit',5,flesh); METF=[523,1187,1623,2411,3170,4030,5233,6710]
def metal(d,b,k,s=1): f=[x*b*U(.97,1.03) for x in METF]; return modes(d,f,[k*(1+j*.35) for j in range(8)],[1/(1+j*.45) for j in range(8)])*s+hp(nz(d),3000)*env(d,.0006,160)*.9
many('clang',4,lambda i:rev(metal(.7,U(.85,1.25),9),.7,.16)); many('hitarmor',4,lambda i:mix(.5,(flesh(0)*1.0,0),(metal(.4,U(.6,.8),20)*.55,0)))
sv('parry',rev(mix(1.6,(metal(1.6,1.55,3.2),0),(metal(1.4,2.31,4)*.5,.012),(np.sin(glide(.3,[(0,120),(1,45)]))*env(.3,.002,14)*2,0)),1.6,.3,7000)); many('sever',3,lambda i:mix(.7,(flesh(0)*1.2,0),(bp(nz(.06),1200,6000)*env(.06,.001,70)*1.5,0),(lp(nz(.4),500)*env(.4,.03,9)*1.4*np.abs(np.sin(T(.4)*70)),.06),*[(bp(nz(.012),1500,5000)*U(.6,1.2),U(0,.09)) for _ in range(7)]))
many('grunt',4,lambda i:voice(.34,[(0,U(120,150)),(.3,U(150,175)),(1,U(85,100))],[(560,1),(1050,.6),(2500,.25)],.35,.3)*env(.34,.02,9)); many('die',4,lambda i:rev(voice(.95,[(0,U(170,210)),(.25,U(190,240)),(1,U(70,90))],[(640,1),(1150,.7),(2600,.3)],.7,.5)*env(.95,.03,3.4),.8,.14)); many('moan',4,lambda i:voice(1.6,[(0,U(75,95)),(.5,U(90,120)),(1,70)],[(420,1),(850,.6),(2300,.12)],.8,.5)*np.sin(np.pi*np.linspace(0,1,int(1.6*SR)))**1.5); many('growl',4,lambda i:voice(1.1,[(0,U(44,56)),(.5,U(56,70)),(1,40)],[(300,1),(720,.8),(1500,.35)],1.6,.7)*np.sin(np.pi*np.linspace(0,1,int(1.1*SR)))**1.2)
many('roar',3,lambda i:rev(sum(voice(2.3,[(0,U(60,80)*m),(.18,U(120,150)*m),(.6,U(95,115)*m),(1,45*m)],[(420,1),(900,.9),(1700,.5),(3000,.3)],1.7,.8) for m in(1,1.51,.5))*env(2.3,.09,1.7),2.2,.32))
def crunch(lo,hi,n,d): return mix(d,*[(bp(nz(.02),U(lo,hi*.6),U(hi*.6,hi))*env(.02,.001,170)*U(.2,1),abs(r.normal(.05,.035))) for _ in range(n)])
many('step_snow',6,lambda i:crunch(900,5200,26,.22)+lp(nz(.22),260)*env(.22,.008,36)*.8); many('step_dirt',6,lambda i:crunch(300,2600,12,.18)*.8+lp(nz(.18),190)*env(.18,.003,42)*1.7); many('step_stone',6,lambda i:mix(.2,(modes(.12,[U(700,900),U(1500,1900),U(2600,3300)],[70,90,120])*.35,0),(lp(nz(.12),320)*env(.12,.002,60)*1.6,0),(crunch(1500,6000,6,.14)*.5,.01)))
sv('roll',mix(.6,(lp(nz(.5),420)*np.sin(np.pi*np.linspace(0,1,int(.5*SR)))**1.4*1.6,0),(crunch(500,3000,30,.5),.05),(bp(nz(.4),1500,5000)*np.sin(np.pi*np.linspace(0,1,int(.4*SR)))**2*.35,.02)))
many('slam',3,lambda i:rev(mix(1.4,(np.sin(glide(.8,[(0,95),(.3,42),(1,26)]))*env(.8,.003,5)*3,0),(lp(nz(.9),900)*env(.9,.003,8)*1.3,0),*[(bp(nz(.05),U(300,900),U(1200,4000))*env(.05,.002,70)*U(.2,.7),U(.05,.8)**1.2) for _ in range(26)]),1.2,.2,1800))
many('crumble',3,lambda i:rev(mix(1.9,(lp(nz(1.4),420)*env(1.4,.02,2.6)*2,0),*[(mix(.12,(lp(nz(.12),U(300,900))*env(.12,.002,45)*2,0),(modes(.1,[U(400,1100),U(1300,2400)],[60,80])*.4,0))*U(.2,1),U(0,1.5)**1.15) for _ in range(46)]),.9,.15,2200)); many('woodbreak',3,lambda i:mix(.8,*[(mix(.12,(modes(.1,[U(260,520),U(700,1300),U(1700,2600)],[50,60,90]),0),(bp(nz(.03),900,6000)*env(.03,.0008,140)*1.3,0))*U(.3,1.1),U(0,.35)**1.3) for _ in range(15)])); sv('treefall',rev(mix(3.2,*[(bp(nz(.03),500,3500)*env(.03,.001,120)*U(.2,1),U(0,1.6)) for _ in range(40)],(sweep(nz(2),300,1500,1.4)*np.linspace(0,1,int(2*SR))**2,.5)),1,.15))
def boom(d=2.4): return rev(mix(d,(np.sin(glide(1.2,[(0,120),(.15,52),(1,24)]))*env(1.2,.002,3)*3.4,0),(lp(nz(1.6),1500)*env(1.6,.002,4.5)*2,0),(hp(nz(.12),2000)*env(.12,.0005,40),0),(lp(nz(d-.1),260)*env(d-.1,.15,2)*1.6,.05)),1.8,.25,1600)
many('boom',3,lambda i:boom()); sv('fizz',bp(nz(.3),1800,9000)*env(.3,.002,14)+np.sin(glide(.3,[(0,900),(1,200)]))*env(.3,.002,14)*.4)
many('cast',3,lambda i:rev(mix(.9,(sweep(nz(.5),700,3400,3)*env(.5,.04,7),0),(np.sin(glide(.5,[(0,240),(.3,520),(1,320)]))*env(.5,.02,8)*.6,0),(modes(.8,[U(1300,1500),2210,3480],[6,7,9])*.22,.03)),1,.25)); sv('cleave',rev(mix(1.2,(sweep(nz(.8),300,3200,1.8)*env(.8,.05,5)*1.5,0),(metal(.9,1.1,7)*.4,.05),(np.sin(glide(.6,[(0,180),(1,60)]))*env(.6,.01,6),.03)),1.2,.25)); sv('charge',sweep(nz(.8),200,2600,3)*np.linspace(0,1,int(.8*SR))**1.6+np.sin(glide(.8,[(0,90),(1,360)]))*np.linspace(0,1,int(.8*SR))**2*.6); sv('comet',sweep(nz(1.1),2400,260,1.5)*np.linspace(.1,1,int(1.1*SR))**1.5+lp(nz(1.1),160)*np.linspace(0,1,int(1.1*SR))**2*2.4)
sv('bolt',rev(mix(1.4,(hp(nz(.07),1500)*env(.07,.0004,50)*2.4,0),(lp(nz(1.2),900)*env(1.2,.004,4.5)*1.6,.01),*[(bp(nz(.03),900,7000)*env(.03,.0005,120)*U(.3,1),U(0,.28)) for _ in range(9)]),1.6,.3)); many('bow',2,lambda i:mix(.4,(modes(.3,[U(140,165),U(290,330),610],[16,22,34]),0),(sweep(nz(.2),2500,900,2)*env(.2,.004,16)*.9,.01)))
BELL=[1,2.0,2.4,3.0,4.05,5.4,6.8]
def bell(f,d,k=1.6): return modes(d,[f*b*(1+U(-.001,.001)) for b in BELL],[k*(1+i*.55) for i in range(7)],[.7,1,.65,.5,.35,.22,.14])
sv('bell',rev(bell(98,6,.7),2.6,.3)); sv('heal',rev(mix(1.6,*[(modes(1.2,[f,f*2,f*3.01],[3,5,8],[1,.3,.1])*.6,i*.07) for i,f in enumerate((392,493.9,587.3,784))],(sweep(nz(.9),600,4000,2)*env(.9,.2,4)*.22,0)),1.6,.35)); sv('perfect',rev(mix(1,(sweep(nz(.4),4000,500,2)*env(.4,.01,8),0),(np.sin(glide(.7,[(0,700),(1,180)]))*env(.7,.004,5)*.5,0)),1,.3)); sv('guardbreak',mix(.9,(metal(.8,.62,8),0),(lp(nz(.3),300)*env(.3,.002,18)*2.4,0),(woodb:=lp(nz(.5),1300)*env(.5,.01,9)*.6,.03))); sv('break',rev(mix(1.3,(metal(1,.8,6),0),(bell(311,1.2,5)*.7,0),(np.sin(glide(.4,[(0,160),(1,40)]))*env(.4,.002,10)*2.2,0),*[(bp(nz(.03),2500,9000)*env(.03,.0006,130)*U(.3,1),U(0,.4)) for _ in range(22)]),1.3,.25)); sv('exec',sweep(nz(.5),300,3000,2)*np.linspace(0,1,int(.5*SR))**2+0)
sv('lock',modes(.12,[1250,2500],[45,60])*.6); many('mote',4,lambda i:rev(modes(.35,[f:=[784,880,988,1175][i],f*2.01,f*3],[13,20,28],[1,.35,.12]),.5,.25)); sv('level',rev(mix(2,*[(bell(f,1.6,3)*.6,i*.09) for i,f in enumerate((293.7,370,440,587.3))]),1.8,.35)); sv('vow',rev(mix(2.4,(bell(146.8,2.2,2),0),(bell(220,2,2.4)*.6,.05)),2,.35)); sv('chest',mix(1.1,(bp(np.sign(np.sin(glide(.6,[(0,34),(.5,52),(1,30)])))*1.0+nz(.6)*.1,300,1600)*env(.6,.05,3),0),(modes(.3,[190,410,760],[18,25,34]),.55),(crunch(800,3000,10,.2),.5))); sv('rest',rev(mix(3,(bell(196,2.6,1.8)*.7,0),(sweep(nz(1.6),300,1800,1.6)*env(1.6,.5,2)*.4,0),*[(modes(1.6,[f,f*2],[2,4],[1,.2])*.35,.25+i*.13) for i,f in enumerate((392,493.9,587.3))]),2.2,.4)); many('icebreak',2,lambda i:rev(mix(.9,*[(modes(.25,[U(1800,3200),U(3500,5200),U(6000,8800)],[22,30,40])*U(.2,.8)+hp(nz(.25),4000)*env(.25,.0006,90)*.5,U(0,.3)**1.3) for _ in range(16)],(lp(nz(.3),300)*env(.3,.002,16)*1.6,0)),.8,.2,8000)); sv('blink',rev(sweep(nz(.5),4500,400,1.8)*env(.5,.02,7),1,.3,7000)); sv('click',modes(.07,[900,1900],[70,90]))
# ---- loops: rendered long, then cross-faded onto themselves so the seam is silent
def loop(x,f=2.0):
    n=int(f*SR); a=x[:n].copy(); y=x[:-n].copy(); w=np.linspace(0,1,n)
    if x.ndim==2: w=w[:,None]
    y[:n]=a*np.sqrt(w)+x[-n:]*np.sqrt(1-w); return y
d=26; g=lambda s:np.interp(T(d),np.linspace(0,d,int(d*s)),r.random(int(d*s))); wd=lp(nz(d),320)*(.4+g(.7))*1.6+bp(nz(d),380,900)*(g(.5)**2)*1.3+bp(nz(d),950,1300,3)*(g(.4)**4)*1.5; sv('wind_loop',loop(wd),.8,True)
sv('rain_loop',loop(hp(nz(16),1200)*.35+bp(nz(16),400,3000)*.25+mix(16,*[(bp(nz(.02),1200,7000)*env(.02,.0008,190)*U(.3,1.4),U(0,15.9)) for _ in range(2600)])*.5),.7,True); sv('fire_loop',loop(lp(nz(12),420)*(.6+.4*np.interp(T(12),np.linspace(0,12,60),r.random(60)))+mix(12,*[(bp(nz(.012),900,7000)*env(.012,.0006,260)*U(.4,3),U(0,11.9)) for _ in range(330)])*1.0),.8,True)
# ---- music: bowed clusters in D minor, struck drums, a low choir
def string(f,d,det=6,bright=1500):
    t=T(d); o=np.zeros((len(t),2))
    for v in range(det):
        ff=f*(1+U(-.004,.004)); vib=1+.003*np.sin(2*np.pi*U(4.4,5.6)*t+r.random()*6); ph=np.cumsum(ff*vib)/SR+r.random(); s=2*(ph%1)-1; p=.5+U(-.4,.4); o+=np.stack([s*(1-p),s*p],1)
    o=sosfilt(butter(2,min(bright,18000)/(SR/2),output='sos'),o,axis=0); return o/det
def choir(f,d): t=T(d); o=[]
def cho(f,d):
    out=np.zeros((int(d*SR),2))
    for v in range(5): ph=np.cumsum(f*(1+U(-.006,.006))*(1+.004*np.sin(2*np.pi*U(4.5,5.8)*T(d)+r.random()*6)))/SR*2*np.pi; s=np.tanh(np.sin(ph)*2)+.04*nz(d); q=bp(s,330,520)+bp(s,700,980)*.6+bp(s,2400,2900)*.1; p=U(.2,.8); out+=np.stack([q*(1-p),q*p],1)
    return out/5
def pad(L,notes): # (start,dur,func)
    o=np.zeros((int(L*SR),2))
    for a,du,fn,f,g in notes:
        x=fn(f,du); e=np.minimum(T(du)/(du*.35),1)*np.minimum((du-T(du))/(du*.4),1); i=int(a*SR); n=min(len(x),len(o)-i); o[i:i+n]+=(x*e[:len(x),None]*g)[:n]
    return o
def wet(x,d=3.5,w=.45): 
    out=np.zeros((len(x),2))
    for c in(0,1): h=lp(r.standard_normal(int(d*SR))*np.exp(-T(d)*6.9/d),2600); h/=np.sqrt((h**2).sum()); y=fftconvolve(x[:,c],h); y[:len(x)][:max(0,len(y)-len(x))]+=y[len(x):len(x)+max(0,len(y)-len(x))]; out[:,c]=x[:,c]*(1-w)+y[:len(x)]*w*.9
    return out
D=36.71*2; N=lambda s,o=0:D*2**(s/12+o); L=64; ch=[(0,3,7,12),(-4,3,8,12),(-2,2,5,10),(-5,2,7,11)]
hub=[(i*16-1 if i else 0,19,string,N(s,1),.5) for i,c in enumerate(ch) for s in c]+[(i*16,17,string,N(c[0],0),.7) for i,c in enumerate(ch)]; mel=[(2,14),(5,15),(8,12),(18,15),(21,14),(24,8),(34,10),(37,9),(40,5),(50,7),(54,11),(58,12)]; hub+=[(a,5.5,(lambda f,d:string(f,d,3,2600)),N(s,2),.55) for a,s in mel if a+5.5<L]; x=pad(L,hub); sv('m_hub',wet(x),.75,True)
def drum(f=52,d=.9,k=6): return np.sin(glide(d,[(0,f*2.6),(.08,f*1.1),(1,f*.8)]))*env(d,.002,k)*1.6+lp(nz(d),700)*env(d,.001,26)*.8
def kit(L,hits):
    o=np.zeros((int(L*SR),2))
    for t,f,g in hits:
        h=drum(f*U(.98,1.02)); i=int(t*SR); n=min(len(h),len(o)-i); p=U(.4,.6); o[i:i+n]+=np.stack([h*(1-p),h*p],1)[:n]*g
    return o
def fight(L,bpm,heavy):
    b=60/bpm; bars=int(L/(b*4)); L=bars*4*b; H=[]; S=[]
    for q in range(bars):
        t=q*4*b; pat=[(0,46,1.2),(.75,62,.5),(1.5,62,.6),(2,46,1),(2.75,70,.45),(3.25,62,.6),(3.5,70,.5)] if not heavy else [(0,40,1.5),(.5,62,.5),(1,62,.6),(1.5,46,1),(2,40,1.3),(2.5,70,.5),(2.75,70,.45),(3,46,1),(3.5,62,.7),(3.75,62,.6)]
        H+=[(t+a*b,f,g) for a,f,g in pat]; c=ch[(q//2)%4]
        for k in range(8): S.append((t+k*b/2,b/2*.95,(lambda f,d:string(f,d,3,2200 if heavy else 1500)*1.4),N(c[0] if k%4<3 else c[1],1),.55 if k%2==0 else .38))
        if q%2==0: S+=[(t,8*b,string,N(s,1 if not heavy else 2),.42) for s in c]+([(t,8*b,cho,N(s,2),1.0) for s in c[1:]] if heavy else []); S.append((t,8*b,string,N(c[0],0),.7))
    return pad(L,S)*1.0+kit(L,H)*.75
sv('m_fight',wet(fight(48,96,False),2.2,.3),.8,True); sv('m_boss',wet(fight(60,112,True),2.8,.34),.85,True); print(len(os.listdir(O)),'sounds')
