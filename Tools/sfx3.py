# the horse: hooves on three grounds, a neigh, a snort, a whistle
import re; S0=open('Tools/sfx.py').read().split('\n'); k=next(i for i,l in enumerate(S0) if re.match(r"(sv|many)\(",l)); exec('\n'.join(S0[:k]))
if 'U' not in globals(): U=lambda a,b:r.uniform(a,b)
def hoof(g):
    if g=='stone': return mix(.34,(modes(.12,[U(620,760),U(1250,1500),U(2300,2800),U(3900,4600)],[42,55,75,95])*.9,0),(hp(nz(.02),1500)*env(.02,.0004,260)*1.6,0),(lp(nz(.10),260)*env(.10,.001,46)*2.2,0),(modes(.08,[U(900,1100),U(1900,2300)],[60,80])*.35,U(.022,.034)))
    if g=='snow': return mix(.36,(lp(nz(.20),190)*env(.20,.004,26)*3.4,0),(bp(nz(.20),1300,5200)*env(.20,.012,20)*.85,.006),(bp(nz(.12),2200,7000)*env(.12,.03,24)*.4,.05))
    return mix(.36,(lp(nz(.20),150)*env(.20,.002,24)*4.2,0),(modes(.12,[U(82,98),U(150,175)],[30,42])*1.1,0),(bp(nz(.10),500,2600)*env(.10,.002,46)*.8,0),(bp(nz(.16),1800,5200)*env(.16,.03,22)*.18,.03))
for g in('stone','snow','dirt'):
    for i in range(5): sv('hoof_%s~%d'%(g,i),hoof(g))
def voice(d,pts,br,rate,dep,form):
    t=T(d); f=np.interp(t,[p[0] for p in pts],[p[1] for p in pts]); f=f*(1+dep*np.sin(2*np.pi*rate*t+.6*np.sin(t*7))); ph=2*np.pi*np.cumsum(f)/SR; s=sum(np.sin(ph*k+.2*k)/k**.62 for k in range(1,16)); s=s*(1+.55*np.sin(2*np.pi*rate*t))+nz(d)*br
    return sum(bp(s,a*.80,a*1.25)*g for a,g in form)
def neigh(k):
    d=1.7*k; e=np.interp(T(d),[0,.05*d,.30*d,.72*d,d],[0,1,.95,.55,0]); return rev(mix(d+.5,(voice(d,[(0,520),(.10*d,1080),(.35*d,980),(.7*d,640),(d,330)],.55,U(8.5,10.5),.085,[(820,1),(1650,.8),(2900,.45)])*e,0),(bp(nz(.5),300,1700)*env(.5,.02,7)*np.abs(np.sin(2*np.pi*23*T(.5)))*.9,d*.86)),1.1,.16,6000)
sv('neigh~0',neigh(1.0)); sv('neigh~1',neigh(.82))
def snort(): t=T(.62); return mix(.7,(bp(nz(.62),240,2600)*env(.62,.03,5.2)*(.45+.55*np.abs(np.sin(2*np.pi*(26-10*t)*t))),0),(lp(nz(.4),320)*env(.4,.02,8)*1.4,0))
sv('snort~0',snort()); sv('snort~1',snort())
def wh(d,a,b,c): t=T(d); f=np.interp(t,[0,.3*d,.75*d,d],[a,b,b,c]); return (np.sin(2*np.pi*np.cumsum(f)/SR)+bp(nz(d),1500,4200)*.16)*np.interp(t,[0,.05,d-.06,d],[0,1,.85,0])
sv('whistle',rev(mix(1.0,(wh(.24,1350,2050,2100),0),(wh(.46,1700,2500,1500),.27)),1.6,.26,7000))
print('horse sounds made')
