# sounds for the elements, thrown things and the hunter's own hands
import re; S0=open('Tools/sfx.py').read().split('\n'); k=next(i for i,l in enumerate(S0) if re.match(r"(sv|many)\(",l)); exec('\n'.join(S0[:k]))
if 'many' not in globals():
    def many(n,k,f):
        for i in range(k): sv(n+str(i),f(i))
if 'U' not in globals(): U=lambda a,b:r.uniform(a,b)
sv('steam',mix(2.2,(sweep(nz(2.2),5200,2400,1.2)*env(2.2,.02,1.7),0),(hp(nz(1.2),6000)*env(1.2,.01,3)*.6,0),(lp(nz(.5),500)*env(.5,.004,9)*.8,0)))
sv('ignite',mix(1.5,(sweep(nz(1.1),180,1100,1.0)*env(1.1,.16,3.2)*2.2,0),(lp(nz(1.2),220)*env(1.2,.08,4)*3,.05),(sum([np.pad(hp(nz(.02),1800)*env(.02,.0005,220)*U(.2,1),(int(U(.1,1.3)*SR),0))[:int(1.45*SR)] if False else mix(1.45,(hp(nz(.02),1800)*env(.02,.0005,220)*U(.2,.9),U(.1,1.35))) for _ in range(26)]),0)))
sv('freeze',rev(mix(1.6,(sum([mix(1.6,(modes(.35,[U(2200,7800),U(3000,9000)],[14,22])*U(.1,.5),U(0,.8))) for _ in range(44)]),0),(sweep(nz(1.1),900,5200,2)*env(1.1,.45,5)*.7,0),(modes(.5,[310,470,820],[9,12,15])*.7,.55)),1.0,.2,7000))
sv('shatter',rev(mix(1.5,(hp(nz(.16),1500)*env(.16,.0006,26)*2.4,0),(sum([mix(1.5,(modes(.3,[U(1500,6800),U(2600,9500),U(4000,12000)],[18,24,30])*U(.15,.8)*np.exp(-i*.035),abs(r.normal(0,.22)))) for i in range(52)]),0),(lp(nz(.3),260)*env(.3,.002,16)*2,0)),.8,.16,8000))
def zz(d): t=T(d); c=np.sign(np.sin(2*np.pi*100*t+np.cumsum(r.standard_normal(len(t)))*.02))*np.abs(r.standard_normal(len(t))); g=(np.interp(t,np.linspace(0,d,int(d*46)),r.random(int(d*46)))>.42)*1.; g=lp(g,300); return bp(c,900,9000)*g
many('zap',3,lambda i:mix(.55,(hp(nz(.03),1200)*env(.03,.0004,120)*3,0),(zz(.5)*env(.5,.002,6),0),(modes(.3,[U(110,130),U(220,250)],[10,13])*.4,0)))
many('thunder',2,lambda i:rev(mix(5,(hp(nz(.07),800)*env(.07,.0004,60)*4,0),(zz(.25)*env(.25,.001,9)*2,.02),(sweep(nz(2.6),1400,90,.9)*env(2.6,.004,2.4)*4,.03),(sum([mix(5,(lp(nz(1.8),U(70,190))*env(1.8,U(.05,.4),2.2)*U(2,6),U(.1,2.6))) for _ in range(9)]),0)),2.4,.3,1100))
many('splash',2,lambda i:mix(1.2,(sweep(nz(.9),2600,700,1)*env(.9,.012,5)*1.6,0),(lp(nz(.4),420)*env(.4,.006,12)*2,0),(sum([mix(1.2,(np.sin(glide(.05,[(0,U(500,900)),(1,U(1100,2100))]))*env(.05,.004,60)*U(.1,.5),U(.1,1.05))) for _ in range(34)]),0)))
many('jump',2,lambda i:mix(.35,(sweep(nz(.3),500,1800,1.4)*env(.3,.05,13),0),(lp(nz(.09),380)*env(.09,.002,44)*2,0)))
sv('draw',mix(.75,(sweep(nz(.55),2400,7200,3)*env(.55,.18,7)*1.3,0),(modes(.5,[2350,3720,5610],[7,9,12])*.35,.26),(lp(nz(.1),700)*env(.1,.002,40),0)))
sv('drawbow',mix(.9,(sum([mix(.9,(bp(nz(.03),500,2300)*env(.03,.002,110)*U(.2,.9)*(1+i*.05),i*.034+U(0,.012))) for i in range(24)]),0),(np.sin(glide(.85,[(0,92),(1,150)]))*env(.85,.5,3)*.18,0)))
sv('throw',mix(.4,(sweep(nz(.36),700,2300,1.8)*env(.36,.07,12),0),(bp(nz(.05),300,1400)*env(.05,.002,60)*.8,0)))
many('potbreak',2,lambda i:mix(.7,(bp(nz(.05),700,5000)*env(.05,.0006,70)*2.6,0),(sum([mix(.7,(modes(.12,[U(900,2600),U(2100,5200)],[36,50])*U(.2,.8),abs(r.normal(.02,.11)))) for _ in range(22)]),0),(lp(nz(.15),320)*env(.15,.002,30)*2,0)))
sv('drop',mix(.8,(modes(.6,[1480,2260,3890,5120],[8,10,14,18])*.8,0),(modes(.5,[1390,2410,3650],[10,12,16])*.4,.13),(lp(nz(.09),500)*env(.09,.002,45)*1.4,0)))
sv('buy',rev(mix(.9,*[(modes(.4,[U(3200,3900),U(5200,6400),U(7600,9000)],[13,17,22])*U(.4,.9),a) for a in(0,.05,.12,.2,.23)]),.6,.12,8000))
sv('charged',rev(mix(.8,(modes(.7,[1174,1760,2637],[5,6,8])*.7,0),(sweep(nz(.4),2600,6800,3)*env(.4,.02,9)*.5,0)),.7,.18,7000))
def hn(d,f): t=T(d); p=glide(d,[(0,f*.94),(.08,f),(.9,f),(1,f*.97)]); x=sum(np.sin(p*k+.3*np.sin(t*5.1)*k*.05)/k**.75*np.minimum(1,t/(.10+.05*k)) for k in range(1,12)); return lp(x,1500)*np.minimum(t/.25,1)*np.minimum((d-t)/.7,1)
sv('horn',rev(mix(5.2,(hn(2.1,98),0),(hn(3.0,146.8),1.8),(hn(3.0,98)*.6,1.8)),3,.4,1500))
