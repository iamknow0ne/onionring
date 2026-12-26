# crows: calls and a flock going up
import re; S0=open('Tools/sfx.py').read().split('\n'); k=next(i for i,l in enumerate(S0) if re.match(r"(sv|many)\(",l)); exec('\n'.join(S0[:k]))
if 'U' not in globals(): U=lambda a,b:r.uniform(a,b)
def voice(d,pts,br,rate,dep,form):
    t=T(d); f=np.interp(t,[p[0] for p in pts],[p[1] for p in pts]); f=f*(1+dep*np.sin(2*np.pi*rate*t+.6*np.sin(t*7))); ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(ph*k+.2*k)/k**.62 for k in range(1,16)); s=s*(1+.55*np.sin(2*np.pi*rate*t))+nz(d)*br
    return sum(bp(s,a*.80,a*1.25)*g for a,g in form)
def caw(d,f0): e=np.interp(T(d),[0,.03,.12*d+.03,.7*d,d],[0,1,.9,.7,0]); return voice(d,[(0,f0*.82),(.18*d,f0*1.12),(.6*d,f0),(d,f0*.72)],1.5,U(62,78),.10,[(1150,1),(1750,1.1),(2700,.55),(3900,.25)])*e
def calls(n,f): 
    L=[]; t=0
    for i in range(n): d=U(.22,.34); L.append((caw(d,f*U(.96,1.04)),t)); t+=d+U(.10,.22)
    return rev(mix(t+.6,*L),1.6,.22,5200)
sv('caw~0',calls(3,470)); sv('caw~1',calls(2,430)); sv('caw~2',calls(1,510)); sv('caw~3',calls(4,455))
def wings():
    L=[]
    for b in range(9):
        t=U(0,.35); q=U(.085,.115); a=1.
        for k in range(16): L.append((bp(nz(.075),180,1500)*env(.075,.02,48)*a*U(.5,1),t)); t+=q; a*=.88
    return mix(2.6,*L)
def chop(): # an edge biting green timber: the crack, the dull trunk behind it, chips landing
    return rev(mix(.9,(hp(nz(.03),1800)*env(.03,.0004,190)*1.5,0),(bp(nz(.09),500,2600)*env(.09,.0006,60)*1.6,.001),(sum(np.sin(2*np.pi*f*T(.3)+U(0,6))*env(.3,.001,k)*g for f,k,g in((U(150,175),20,1.5),(U(310,350),30,.8),(U(520,610),42,.5),(U(930,1080),70,.3))),.001),(bp(nz(.22),1400,6500)*env(.22,.02,16)*.16*(r.random(int(.22*SR))>.93),.10)),.5,.10,4200)
[sv('chop~%d'%i,chop()) for i in range(4)]
sv('wings',wings()); print('crow sounds made')
