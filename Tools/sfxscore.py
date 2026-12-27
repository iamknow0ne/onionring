# sfxscore.py: the long sounds. Weather and fire as loops, and the score played on a sampled orchestra (Versilian Studios Chamber Orchestra 2, CC0), one recorded note at a time
import re,sys; from snd import *
G=json.load(open(D+'/groups.json')); C=json.load(open(D+'/cc0.json'))
def wst(n,x,lu,cap=.8): # stereo or mono, brought to a steady loudness
    m=x.mean(1) if x.ndim>1 else x; y=sh(hp(m,60,1),1700,4); l=10*np.log10((y**2).mean()+1e-12)-.7; x=x*10**((lu-l)/20); p=np.abs(x).max(); x=x if p<cap else np.tanh(x/cap)*cap if p<cap*2.5 else x*cap/p; wf.write(f'{OUT}/{n}.wav',SR,(x*32767).astype('i2')); print(f'{n:12s} {len(x)/SR:.1f}s  {lu}  peak {min(p,cap):.2f}',flush=True)
def chain(S,xf=1.2): # one after the other, melted together
    k=int(xf*SR); o=S[0].copy()
    for x in S[1:]: t=np.linspace(0,1,k); o[-k:]=o[-k:]*np.cos(t*1.571)+x[:k]*np.sin(t*1.571); o=np.concatenate([o,x[k:]])
    return o
def weather():
    lev=lambda x:x/np.sqrt((x**2).mean()+1e-12)*.1
    a=hp(L(82270),70); wst('wind_loop',loop(lev(sh(a,3000,-7)),24,3),-22); t=[lev(hp(L(79253,.3,7.6),90)),lev(hp(sp(L(420312,.4,12),.9),90)),lev(hp(sp(L(79253,.3,7.6),.84),90))]; wst('trees_loop',loop(chain(t,1.6),21,2),-25); wst('reeds_loop',loop(lev(L(411846,.2,9.9)),8,1.6),-34)
    h=[lev(bp(sp(x,r),120,2600)) for x,r in ((L(422864,.4,5),.82),(L(422865,.3,4.2),.7),(L(393003,.3,5.2),.6),(L(422864,.4,5),1.02),(L(422865,.3,4.2),.88))]; wst('howl_loop',loop(chain(h,1.4),20,2.5),-24)
    wst('rain_loop',loop(lay((lev(L(262005,.5,22)),0),(lev(L(159173,1.6,14.5)),-5,.5),(lev(L(413854,.3,14)),-5,7)),18,2.5),-21); wst('sleet_loop',loop(lev(L(413854,.3,14.2)),11.5,2),-27)
    cr=lambda i,a,b:dn(L(i,a,b),10); wst('fire_loop',loop(lay((cr(378639,.4,16),0),(lev(L(363092,1,20)),-14),(lp(L(387924,1,19),500),-15)),14,1.5),-29); wst('torch_loop',loop(lay((cr(418274,.4,17.5),-2),(hp(L(150359,8,26),200),-15),(cr(376837,.3,9),-6,3)),15.5,1.5),-33)
    wst('blaze_loop',loop(lay((L('yell-YELLMapleFire20160814T08ms',6,58),0),(L(387924,1,19),-6),(L(400900,.5,25),-7,17),(L(387924,1,19),-7,33)),40,4),-25); wst('stormfire_loop',loop(lay((sp(L('yell-YELLMapleFire20160814T08ms',6,58),.62),0),(sp(L('yell-DragonsMouth',30,72),.8),-3),(L('yell-YELLMapleFire20160814T04ms3',14,55),-6)),44,5),-25)
    wst('cave_loop',loop(L('yell-DragonsMouth',16,74),48,6),-27)
NN={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
def f0(x,lo,hi): # what the note really is
    n=min(len(x),int(1.2*SR)); a=int(.25*SR) if len(x)>SR else 0; y=x[a:a+n]*np.hanning(min(n,len(x)-a)); S=np.abs(np.fft.rfft(y,1<<18)); f=np.fft.rfftfreq(1<<18,1/SR); g=np.arange(max(lo,22),hi,.15); s=np.zeros(len(g))
    for k in range(1,9): s+=np.interp(g*k,f,S)/k**.6
    return g[np.argmax(s)]
def bank(g,k,low):
    B=[]
    for i in G[g]:
        t=C[i]['title']; m=re.search(k+r'.*?_([A-G]#?)(\d)',t)
        if not m: continue
        x=L(i); o=np.argmax(np.abs(x)>.03*np.abs(x).max()); x=x[max(0,o-200):]; e=440*2**((NN[m[1]]+12*(int(m[2])+1)-69)/12); c=[(f0(x,e*2**(q-.09),e*2**(q+.09)),q) for q in (0,1)]
        B.append((m[1]+m[2],e,x))
    return B
def tune(B,shift): # name -> true pitch: the octave the library calls 2 is not everyone's 2
    R=[]
    for n,e,x in B: e*=2**shift; R.append((69+12*np.log2(f0(x,e*.94,e*1.06)/440),x/np.sqrt((x[:SR]**2).mean()+1e-9)*.1))
    return R
# the library counts octaves one low, except on the harp (checked against the spectra)
def inst(g,k): B=bank(g,k,0); q=0 if 'harp' in g else 1; R=tune(B,q); print(f'  {g} {k}: {len(R)} notes, octave {q:+d}, '+' '.join(f'{B[i][0]}={R[i][0]:.1f}' for i in range(min(6,len(R))))); return R
def play(I,m,d,at=.25,rl=.35,var=0): # one note held as long as needed
    J=sorted(I,key=lambda q:abs(q[0]-m)+(.4*((hash((len(q[1]),var)))%5))); r=2**((m-J[0][0])/12); x=sp(J[0][1],r) if abs(m-J[0][0])<.02 else rs(J[0][1],r); n=int(d*SR); s=int(.02*SR); u=x[s:int(len(x)*.8)]
    if len(u)<n: k=int(min(.8,len(u)/SR*.35)*SR); y=u
    while len(u)<n: u=chain([u,y],k/SR)
    u=u[:n].copy(); a=max(1,int(d*at*SR)) if at<1 else 1; b=max(1,int(d*rl*SR)); u[:a]*=np.sin(np.linspace(0,1.57,a))**1.3; u[-b:]*=np.cos(np.linspace(0,1.57,b))**1.2; return u
def rs(x,r): n=int(len(x)/r); return np.interp(np.arange(n)*r,np.arange(len(x)),x)
def hall(x,d=2.8,w=.35,dark=3200):
    o=np.zeros_like(x); r=np.random.default_rng(3)
    for c in (0,1):
        n=int(d*SR); t=np.arange(n)/SR; h=r.standard_normal(n)*np.exp(-t*6.9/d); h=lp(hp(h,140),dark); h[:int(.018*SR)]*=.2
        for j in range(9): h[int(r.uniform(.012,.09)*SR)]+=r.uniform(-1,1)*18
        h/=np.sqrt((h**2).sum()); y=ss.fftconvolve(x[:,c],h); L_=len(x); y[:len(y)-L_]+=y[L_:]; o[:,c]=x[:,c]*(1-w)+y[:L_]*w*1.5
    return o
class Score:
    def __init__(s,sec): s.n=int(sec*SR); s.o=np.zeros((s.n,2))
    def put(s,x,t,g,p=.5): # what runs past the end comes round to the beginning
        i=np.arange(len(x)); j=(int(t*SR)+i)%s.n; w=x*g; np.add.at(s.o,(j,0),w*np.cos(p*1.571)); np.add.at(s.o,(j,1),w*np.sin(p*1.571))
def score():
    ce=inst('orc_cello','susvib'); ct=inst('orc_cello','trem'); cs=inst('orc_cello','spic'); va=inst('orc_viola','susvib'); vt=inst('orc_viola','trem'); vl=inst('orc_violin','Trem'); vs=inst('orc_violin','Spic'); br=inst('orc_bone','Sustain'); tu=inst('orc_tuba','sus'); ho=inst('orc_horn_','sus'); 
    hp_=inst('orc_harp','KSHarp'); T=[(C[i]['title'],L(i)) for i in G['orc_timp']]; hit=[nrm(x)*.5 for t,x in T if 'Hit_v4' in t]; sof=[nrm(x)*.4 for t,x in T if 'Hit_v1' in t or 'Hit_v3' in t]; rol=[nrm(x)*.4 for t,x in T if 'Roll_v5' in t or 'Roll_v4' in t]; go=L(375544); gf=L(375533); thr=dn(bp(L(220058,1,11.4),60,2400),14); om=L(26244) if os.path.exists(f'{D}/wav/26244.wav') else thr
    ch=[(0,3,7,12),(-4,3,8,12),(-2,2,5,10),(-5,2,7,11)]; r=np.random.default_rng(5); M=lambda s,o=0:38+s+12*o
    # the sanctuary: low cellos breathing, violas above, one line that never quite resolves
    S=Score(64)
    for i,c in enumerate(ch):
        t=i*16
        for j,s in enumerate(c): S.put(play(ce,M(s,0 if j==0 else 1),18.5,.35,.4,i+j),t-1.2+.5*j,(1.0 if j==0 else .55),.28+.13*j); S.put(play(va,M(s,1),17,.45,.45,i*j),t+1.2*j,.34,.72-.1*j)
        S.put(play(tu,M(c[0],-0),14,.4,.45),t+.6,.30,.5)
        for k,s in enumerate((c[0],c[2],c[3],c[1])): S.put(play(hp_,M(s,2),4,.002,.6,k),t+2+k*(3.4 if k<3 else 3.7),.30,.35+.1*k)
    for k,(a,s) in enumerate([(2,14),(5,15),(8,12),(18,15),(21,14),(24,8),(34,10),(37,9),(40,5),(50,7),(54,11),(58,12)]): S.put(play(va,M(s,2),5.8,.3,.45,k),a,.62,.44)
    S.put(sp(go,.7)[:int(14*SR)],0,.35); wst('m_hub',hall(S.o,3.6,.42,2800),-25)
    def war(bars,bpm,big):
        b=60/bpm; S=Score(bars*4*b); 
        for q in range(bars):
            t=q*4*b; c=ch[(q//2)%4]; P_=[(0,1.),(.75,.4),(1.5,.55),(2,.85),(2.75,.35),(3.25,.5),(3.5,.42)] if not big else [(0,1.2),(.5,.4),(1,.5),(1.5,.85),(2,1.1),(2.5,.4),(2.75,.36),(3,.85),(3.5,.6),(3.75,.55)]
            for k,(a,g) in enumerate(P_): X=hit if g>.7 else sof; S.put(rs(X[int(r.integers(len(X)))],2**((-3 if g>.7 else 1+k%3)/12)),t+a*b+r.uniform(-.008,.008),g*(.8 if big else .62),.42+.16*(k%2))
            for k in range(8 if not big else 16):
                st=4*b/(8 if not big else 16); s=c[0] if k%4<3 else c[1]; g=.62 if k%4==0 else .4; S.put(play(cs,M(s,1),min(.5,st*1.6),.002,.5,k+q),t+k*st+r.uniform(-.006,.006),g*(1.0 if big else .85),.32); (k%2==0 or big) and S.put(play(vs,M(c[(k//2)%3],2),min(.45,st*1.5),.002,.5,k*3+q),t+k*st,g*.36,.68)
            if q%2==0:
                S.put(play(ct,M(c[0],0),8*b*1.05,.12,.25,q),t,.75,.35); [S.put(play(ct if j<1 else vt,M(s,1),8*b*1.05,.3,.3,q+j),t,.36,.4+.15*j) for j,s in enumerate(c[1:3])]
                if big: [S.put(play(br,M(s,o),8*b*.9,.10,.3,q+j),t,g,p) for j,(s,o,g,p) in enumerate(((c[0],0,.62,.45),(c[2],0,.45,.6),(c[0],1,.4,.55),(c[1],1,.34,.35)))]; S.put(play(tu,M(c[0],0)-12,8*b*.95,.08,.3),t,.55,.5); [S.put(play(vl,M(s,3),8*b,.35,.3,q+j),t,.24,.65) for j,s in enumerate(c[2:])]
                elif q%4==2: S.put(play(ho,M(c[2],1),6*b,.25,.45),t+b,.4,.62); S.put(play(ho,M(c[3],1),4*b,.25,.45),t+4*b,.36,.62)
            if q%8==7: R=rol[q%len(rol)]; S.put(R[:int(2.4*b*SR)]*np.linspace(.15,1,len(R[:int(2.4*b*SR)]))**1.5,t+1.7*b,.9 if big else .6)
            if q%8==0: S.put(gf[:int(9*SR)],t,.55 if big else .28); 
            if big and q%8==4: S.put(rs(thr,2**(0/12)),t,.55,.5)
        return S.o
    wst('m_fight',hall(war(20,100,False),2.2,.26,3600),-22.5); wst('m_boss',hall(war(28,112,True),2.6,.28,3600),-20.5)
if __name__=='__main__':
    for k in (sys.argv[1:] or ['weather','score']): globals()[k]()
    json.dump(sorted(set(json.load(open(D+'/used.json')) if os.path.exists(D+'/used.json') else [])|set(USED)),open(D+'/used.json','w'))
