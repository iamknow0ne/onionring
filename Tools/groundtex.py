# ground layers built needle by needle, blade by blade, stone by stone: colour, height, normal, occlusion and gloss all come from the same strokes (tileable, 2048)
import numpy as np, cv2, math, sys
from numba import njit
N=2048; L='Assets/Gloam/Art/Layers/'
def noise(f,seed,octs=4,g=.55):
    q=np.random.default_rng(seed); o=np.zeros((N,N),'f4'); a=1;t=0
    for k in range(octs):
        n=f<<k; m=np.pad(q.random((n,n)).astype('f4'),2,'wrap'); s=cv2.resize(m,(N*(n+4)//n,)*2,interpolation=cv2.INTER_CUBIC); d=2*N//n; o+=s[d:d+N,d:d+N]*a; t+=a; a*=g
        if s.shape[0]<d+N: raise SystemExit('size')
    return o/t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
@njit(cache=True)
def strands(C,H,P,seed):
    # P rows: x,y,angle,length,width,curl,z,r,g,b,shade
    np.random.seed(seed); N=H.shape[0]
    for k in range(P.shape[0]):
        x,y,a,l,w,cu,z=P[k,0],P[k,1],P[k,2],P[k,3],P[k,4],P[k,5],P[k,6]; n=int(l); 
        for i in range(n):
            x+=math.cos(a); y+=math.sin(a); a+=cu/l; t=i/l; ww=w*min(1.,(1-t)*3+.25); r=int(ww/2+1.5); zz=z+math.sin(t*3.14)*w*.35; ca=-math.sin(a); sa=math.cos(a)
            for s in range(-r*2,r*2+1):
                d=s*.5
                if abs(d)>ww/2+.5: continue
                px=int(x+ca*d)%N; py=int(y+sa*d)%N; q=d/(ww/2+.5); h=zz+math.sqrt(max(0,1-q*q))*ww*.5
                if h>H[py,px]:
                    H[py,px]=h; sh=P[k,10]*(.62+.38*math.sqrt(max(0,1-q*q)))*(1-.25*t)
                    C[py,px,0]=P[k,7]*sh; C[py,px,1]=P[k,8]*sh; C[py,px,2]=P[k,9]*sh
@njit(cache=True)
def stones(C,H,P,seed):
    # P: x,y,r,flat,ang,asp,z,r,g,b,rough
    np.random.seed(seed); N=H.shape[0]
    for k in range(P.shape[0]):
        r=P[k,2]; R=int(r*1.5+2); ca=math.cos(P[k,4]); sa=math.sin(P[k,4]); p1=np.random.random()*6.28; p2=np.random.random()*6.28; p3=np.random.random()*6.28; f1=np.random.random()*2-1; f2=np.random.random()*2-1
        for j in range(-R,R+1):
            for i in range(-R,R+1):
                u=(i*ca+j*sa)/r; v=(-i*sa+j*ca)/(r*P[k,5]); th=math.atan2(v,u); q=math.sqrt(u*u+v*v)*(1+.13*math.sin(2*th+p1)+.10*math.sin(3*th+p2)+.07*math.sin(5*th+p3))
                if q>=1: continue
                h=P[k,6]+min(P[k,3],math.sqrt(1-q*q))*r*(.9+.18*(f1*u+f2*v)); px=(int(P[k,0])+i)%N; py=(int(P[k,1])+j)%N
                if h>H[py,px]:
                    H[py,px]=h; g=1+P[k,10]*(np.random.random()-.5); e=.72+.28*(1-q)**.5; C[py,px,0]=P[k,7]*g*e; C[py,px,1]=P[k,8]*g*e; C[py,px,2]=P[k,9]*g*e
def tab(r,n,ang,l,w,cu,z,pal,sh=(.75,1.2)):
    pal=np.array(pal,'f8'); i=r.integers(len(pal),size=n); a=r.random(n)*2*np.pi if ang is None else ang; c=pal[i]*(1+r.normal(0,.10,(n,1)))*(1+r.normal(0,.03,(n,3))); return np.column_stack([r.random(n)*N,r.random(n)*N,a,r.uniform(*l,n),r.uniform(*w,n),r.normal(0,cu,n),r.uniform(*z,n),c,r.uniform(*sh,n)])
def ground(a,b,c,d): return np.dstack([np.array(a)[None,None]*(1-c[...,None])+np.array(b)[None,None]*c[...,None]])*d[...,None]
def bl(a,s): 
    p=int(s*3+2); return cv2.GaussianBlur(np.pad(a,((p,p),(p,p)),'wrap'),(0,0),s)[p:-p,p:-p]
def out(i,C,H,sm,k,nm):
    H=H.astype('f4'); Hs=bl(H,.6); gx=(np.roll(Hs,-1,1)-np.roll(Hs,1,1))*k; gy=(np.roll(Hs,-1,0)-np.roll(Hs,1,0))*k; l=np.sqrt(gx*gx+gy*gy+1); no=(np.dstack([1/l,gy/l,-gx/l])*127+128).clip(0,255).astype('u1')
    ao=np.clip(1-np.clip(bl(H,3)-H,0,99)*.055,.3,1)*np.clip(1-np.clip(bl(H,14)-H,0,99)*.035,.35,1); lo,hi=np.percentile(H,[1,99.2]); h=np.clip((H-lo)/(hi-lo),0,1); C=np.clip(C*(.55+.45*ao[...,None]),0,1)**.62
    cv2.imwrite(f'{L}L{i}_albedo.png',(C[...,::-1]*255).astype('u1'),[16,1]); cv2.imwrite(f'{L}L{i}_normal.png',no,[16,1]); cv2.imwrite(f'{L}L{i}_mask.png',np.dstack([h*255,ao*255,h*0,np.clip(sm,0,1)*255]).clip(0,255).astype('u1'),[16,1]); print(nm,(C.mean((0,1))*255).round(),flush=True)
def needles(): # 3 m across, under conifers
    r=np.random.default_rng(1); m=noise(5,1); f=noise(40,2); H=(m*26+f*9).astype('f8'); C=ground((.10,.075,.055),(.16,.12,.085),f,.8+.5*noise(180,3,2)).astype('f8'); base=H.copy(); rust=[(.36,.21,.11),(.30,.18,.10),(.24,.16,.105),(.40,.27,.15),(.20,.145,.10),(.33,.27,.20)]
    for q in range(3): P=tab(r,300000,None,(10,19),(1.0,1.9),.35,(0,4+q*2),rust); P[:,6]+=base[P[:,1].astype(int),P[:,0].astype(int)]-2; strands(C,H,P,q)
    P=tab(r,520,None,(60,330),(3,7),.9,(4,10),[(.21,.165,.13),(.28,.23,.19),(.16,.12,.10),(.34,.31,.27)]); P[:,6]+=base[P[:,1].astype(int),P[:,0].astype(int)]; strands(C,H,P,9)
    P=tab(r,1500,None,(18,70),(2,3.2),.6,(4,8),[(.25,.20,.16),(.19,.15,.12)]); P[:,6]+=base[P[:,1].astype(int),P[:,0].astype(int)]; strands(C,H,P,10)
    for i in range(46): # spruce cones: overlapping scales down a spindle
        x,y,a=r.random()*N,r.random()*N,r.random()*6.28; Ln=r.uniform(48,78); z=base[int(y),int(x)]+7; col=np.array([.30,.19,.11])*r.uniform(.7,1.15); S=[]
        for t in np.arange(0,1,.055):
            w=math.sin(min(1,t*1.15+.12)*3.0)*11+3
            for j in np.linspace(-1,1,5): S.append([x+math.cos(a)*Ln*t-math.sin(a)*w*j*.8,y+math.sin(a)*Ln*t+math.cos(a)*w*j*.8,5.4,.8,a,.75,z+9*math.sqrt(max(0,1-j*j*.8))-t*3,*(col*r.uniform(.8,1.25)),.15])
        stones(C,H,np.array(S,'f8')%np.array([N,N]+[1e9]*9),i)
    mo=ss(.56,.68,noise(7,11,5)); n=230000; P=tab(r,n,None,(4,9),(1.4,2.4),.5,(3,9),[(.17,.215,.075),(.215,.26,.095),(.125,.165,.06),(.26,.28,.12)]); g=mo[P[:,1].astype(int),P[:,0].astype(int)]; P=P[g>r.random(n)]; P[:,6]+=base[P[:,1].astype(int),P[:,0].astype(int)]+mo[P[:,1].astype(int),P[:,0].astype(int)]*9; strands(C,H,P,77)
    out(3,C*1.05,H,.16+.08*f,.55,'needle floor')
def peat(): # 3.3 m across: black peat, sphagnum cushions, drowned sedge
    r=np.random.default_rng(2); m=noise(4,21,5); f=noise(60,22,4); H=(m*70+f*10).astype('f8'); C=ground((.052,.038,.028),(.115,.082,.056),np.clip(m*.6+f*.5,0,1),.75+.5*f).astype('f8'); base=H.copy(); mo=ss(.50,.60,noise(6,23,5)+(m-.5)*.35)
    n=520000; P=tab(r,n,None,(3,7),(2,4),.5,(0,7),[(.20,.20,.075),(.255,.235,.09),(.155,.165,.06),(.30,.16,.085),(.27,.10,.07),(.34,.31,.17)]); g=mo[P[:,1].astype(int),P[:,0].astype(int)]; rd=noise(9,24)[P[:,1].astype(int),P[:,0].astype(int)]; P=P[g>r.random(n)]; rd=rd[g>0][:len(P)] if False else None; P[:,6]+=base[P[:,1].astype(int),P[:,0].astype(int)]+mo[P[:,1].astype(int),P[:,0].astype(int)]*16; strands(C,H,P,1)
    fl=noise(3,25,2)*9; P=tab(r,5200,None,(60,230),(2,4.2),.8,(4,20),[(.36,.29,.17),(.28,.22,.13),(.22,.17,.11),(.44,.37,.24),(.17,.13,.09)]); P[:,2]=fl[P[:,1].astype(int),P[:,0].astype(int)]+r.normal(0,.5,len(P)); P[:,6]+=base[P[:,1].astype(int),P[:,0].astype(int)]; strands(C,H,P,3)
    low=ss(.47,.33,m)*(1-mo*.7); out(4,C*(1-.35*low[...,None]),H,.30+.55*low+.1*f,.42,'peat')
def ash(): # 4.2 m across: settled ash, cinder and scoria
    r=np.random.default_rng(3); m=noise(4,31,5); f=noise(90,32,4); rip=np.sin((np.mgrid[0:N,0:N][1]*2*np.pi/N*22)+noise(5,33)*14)*.5+.5; H=(m*46+f*5+rip*3.4*ss(.5,.7,m)).astype('f8'); C=ground((.080,.078,.080),(.205,.198,.195),np.clip(m*.9+f*.35-.1,0,1),.85+.3*noise(500,34,2)).astype('f8'); base=H.copy()
    for lo,hi,n in((1.2,2.6,240000),(2.4,6,42000),(5,13,3600),(12,30,260)):
        rad=lo*(hi/lo)**(r.random(n)**1.6); p=np.array([(.085,.080,.082),(.13,.12,.12),(.19,.18,.175),(.20,.095,.065),(.055,.05,.052),(.26,.13,.085)])[r.choice(6,n,p=[.32,.24,.12,.10,.18,.04])]*(1+r.normal(0,.14,(n,1))); x,y=r.random(n)*N,r.random(n)*N; keep=noise(8,35+int(hi))[y.astype(int),x.astype(int)]+(.5-m[y.astype(int),x.astype(int)])*.7>r.random(n)*.55+.28; P=np.column_stack([x,y,rad,r.uniform(.5,1,n),r.random(n)*6.28,r.uniform(.55,1,n),base[y.astype(int),x.astype(int)]-rad*.35,p,r.uniform(.2,.75,n)])[keep]; stones(C,H,P,int(hi))
    d=ss(6,1.0,H-base)*ss(.45,.65,m); C=C*(1-d[...,None]*.55)+np.array([.235,.228,.225])*(d*.55*(.9+.2*f))[...,None]; out(6,C,H,.10+.12*(1-m),.5,'ash')
def straw(): # 3.3 m across: last year's grass, laid over by snow
    r=np.random.default_rng(4); m=noise(6,41,4); f=noise(50,42,4); H=(m*34+f*8).astype('f8'); C=ground((.075,.060,.043),(.135,.105,.070),f,.8+.4*f).astype('f8'); base=H.copy(); fl=noise(5,43,2)*13; pal=[(.42,.34,.205),(.355,.285,.17),(.50,.42,.275),(.29,.225,.135),(.235,.215,.115),(.31,.30,.155),(.215,.165,.11)]
    for q,(n,lm) in enumerate(((52000,(60,150)),(34000,(90,230)),(15000,(110,260)))): P=tab(r,n,None,lm,(1.6,3.4),.75,(0,9+q*7),pal,(.55+.12*q,.95+.13*q)); ix=(P[:,1].astype(int),P[:,0].astype(int)); P[:,2]=fl[ix]+r.normal(0,.55,len(P)); P=P[(noise(9,44+q)[ix]>.36+.03*q)]; P[:,6]+=base[P[:,1].astype(int),P[:,0].astype(int)]; strands(C,H,P,q)
    mo=ss(.57,.68,noise(8,48,5)); n=200000; P=tab(r,n,None,(4,9),(1.6,2.8),.5,(4,10),[(.185,.205,.08),(.23,.245,.10),(.14,.16,.065)]); P=P[mo[P[:,1].astype(int),P[:,0].astype(int)]*.8>r.random(n)]; P[:,6]+=base[P[:,1].astype(int),P[:,0].astype(int)]+6; strands(C,H,P,7); out(7,C,H,.17+.06*f,.5,'winter grass')
if __name__=='__main__': [g() for g in(needles,peat,ash,straw)]
I=[]
for i in(3,4,6,7) if __name__=='__main__' else ():
    a=cv2.imread(f'{L}L{i}_albedo.png'); n=cv2.imread(f'{L}L{i}_normal.png').astype('f4')/127.5-1; lit=np.clip(n[...,0]*.7+n[...,2]*-.5+n[...,1]*.5,0,1.4)[...,None]; q=(a*lit*1.5).clip(0,255).astype('u1'); I.append(np.vstack([cv2.resize(q,(800,800),interpolation=cv2.INTER_AREA),q[:640,:640][:,:].repeat(1,0) if False else cv2.resize(q[:700,:700],(800,800))]))
I and cv2.imwrite('Captures/gtx.jpg',np.hstack(I),[1,86])
