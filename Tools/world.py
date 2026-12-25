import numpy as np, json, cv2, math, os, heapq
from scipy import ndimage as nd
from numba import njit
rng=np.random.default_rng(11); N=2049; S=1200.0; HM=240.0; OUT='Assets/Gloam/World'; os.makedirs(OUT,exist_ok=True)
ax=np.linspace(-S/2,S/2,N); X,Z=np.meshgrid(ax,ax) # row=z, col=x
def perlin(sc,seed,octs=6,g=.5,lac=2.03,ridge=False,wx=0,wz=0):
    r=np.random.default_rng(seed); out=0; a=1; tot=0; f=1/sc; pw=1
    for o in range(octs):
        T=512; ang=r.random((T,T))*2*np.pi; gx,gz=np.cos(ang).astype('f4'),np.sin(ang).astype('f4'); px=(X+wx)*f+r.random()*99+200; pz=(Z+wz)*f+r.random()*99+200; i=np.floor(px).astype('i4'); j=np.floor(pz).astype('i4'); fx=(px-i).astype('f4'); fz=(pz-j).astype('f4'); u=fx**3*(fx*(fx*6-15)+10); v=fz**3*(fz*(fz*6-15)+10)
        def d(a_,b_): I=(i+a_)%T; J=(j+b_)%T; return gx[J,I]*(fx-a_)+gz[J,I]*(fz-b_)
        n=((d(0,0)*(1-u)+d(1,0)*u)*(1-v)+(d(0,1)*(1-u)+d(1,1)*u)*v)*1.5
        if ridge: n=(1-np.abs(n)*2)**2*pw; pw=np.clip(n*1.6,0,1)
        out=out+n*a; tot+=a; a*=g; f*=lac
    return out/tot
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
w1=perlin(260,1,4)*70; w2=perlin(260,2,4)*70
R=np.hypot(X,Z*1.02); th=np.arctan2(Z,X); coast=505+perlin(230,3,5)*95; land=ss(0,130,coast-R)
base=14+perlin(210,4,6,wx=w1,wz=w2)*17+perlin(60,5,5)*4.5
ridg=perlin(330,6,8,.52,ridge=True,wx=w1*1.3,wz=w2*1.3)
mt=ss(120,330,Z+perlin(180,7,3)*70)*ss(560,380,R)
west=ss(-90,-300,X+perlin(150,8,3)*50)*(1-mt)
H=base+mt*(30+ridg*178)+west*(9+perlin(120,9,6,ridge=True)*32)
mire=ss(140,250,X+perlin(120,10,3)*40)*ss(110,20,Z+perlin(90,11,3)*40)*ss(-330,-230,Z+perlin(90,12,3)*30); H=H*(1-mire)+mire*(6.2+perlin(38,13,5)*3.6)
# caldera
CX,CZ=0,10; rc=np.hypot(X-CX,(Z-CZ))+perlin(70,14,5)*17; rim=np.exp(-((rc-122)/27)**2); H=H*(1-ss(165,95,rc))+ss(165,95,rc)*33+rim*(30+perlin(36,15,6,ridge=True)*26); H=np.where(rc<100,H*(1-ss(100,80,rc))+ss(100,80,rc)*(33+perlin(26,16,4)*1.1),H)
H=H*land-(1-land)*22+ss(0,.35,land)*ss(.6,.3,land)*(4+perlin(50,17,5,ridge=True)*12)
P=dict(landing=(0,-432,24,None),castle=(-262,-70,76,None),monastery=(70,318,58,None),stones=(170,-292,32,None),lake=(292,196,92,None),barrow=(352,-92,44,None),glade=(-318,214,46,None),caldera=(0,10,72,33.0),
 camp1=(-96,-318,17,None),camp2=(110,-160,16,None),camp3=(-158,96,16,None),camp4=(206,40,16,None),camp5=(-60,246,16,None),camp6=(-352,40,16,None),camp7=(262,-226,15,None),tower1=(-214,-268,13,None),tower2=(196,300,13,None),chapel=(-20,-226,26,None),village=(-398,-122,34,None),overlook=(-150,372,15,None))
@njit(cache=True)
def erode(h,n,seed):
    np.random.seed(seed); N=h.shape[0]; bx=np.zeros(0)
    for k in range(n):
        x=np.random.random()*(N-3)+1; y=np.random.random()*(N-3)+1; dx=0.;dy=0.;sp=1.;wa=1.;se=0.
        for l in range(70):
            i=int(x);j=int(y);u=x-i;v=y-j; a=h[j,i];b=h[j,i+1];c=h[j+1,i];d=h[j+1,i+1]; gx=(b-a)*(1-v)+(d-c)*v; gy=(c-a)*(1-u)+(d-b)*u; ho=a*(1-u)*(1-v)+b*u*(1-v)+c*(1-u)*v+d*u*v
            dx=dx*.07-gx*.93; dy=dy*.07-gy*.93; q=math.sqrt(dx*dx+dy*dy)
            if q<1e-5: break
            dx/=q;dy/=q;x+=dx;y+=dy
            if x<2 or y<2 or x>=N-3 or y>=N-3: break
            i2=int(x);j2=int(y);u2=x-i2;v2=y-j2; hn=h[j2,i2]*(1-u2)*(1-v2)+h[j2,i2+1]*u2*(1-v2)+h[j2+1,i2]*(1-u2)*v2+h[j2+1,i2+1]*u2*v2; dh=hn-ho; cap=max(-dh,.012)*sp*wa*4.5
            if dh>0 or se>cap:
                am=min(dh,se) if dh>0 else (se-cap)*.28; se-=am; h[j,i]+=am*(1-u)*(1-v);h[j,i+1]+=am*u*(1-v);h[j+1,i]+=am*(1-u)*v;h[j+1,i+1]+=am*u*v
            else:
                am=min((cap-se)*.3,-dh)
                for jj in range(-2,3):
                    for ii in range(-2,3):
                        w=max(0.,2.3-math.sqrt(ii*ii+jj*jj)); 
                        if w>0: h[j+jj,i+ii]-=am*w/15.0
                se+=am
            sp=math.sqrt(max(sp*sp-dh*4,.01)); wa*=.985
            if hn<-6: break
    return h
H=H.astype('f8'); H=erode(H,900000,5); H=nd.gaussian_filter(H,.7); print('eroded',H.min(),H.max())
def at(M,x,z): return nd.map_coordinates(M,[[(z+S/2)/S*(N-1)],[(x+S/2)/S*(N-1)]],order=1)[0]
FL=np.zeros_like(H); POI={}
for k,(x,z,r,h) in P.items():
    d=np.hypot(X-x,Z-z)+perlin(30,40+len(k),3)*4; m=d<r
    if h is None: h=float(np.percentile(H[m],38 if k in('lake','barrow') else 52)); h=max(h,5.0)
    k2=ss(r*1.75+10,r*.92,d); inner=H*.0+h+ (H-nd.gaussian_filter(H,9))*.35; H=H*(1-k2)+inner*k2; FL=np.maximum(FL,ss(r*1.1,r*.8,d)); POI[k]=[x,h,z,r]
lk=POI['lake']; d=np.hypot((X-lk[0]),(Z-lk[2])*1.12)+perlin(40,60,4)*13; LAKE=ss(88,74,d); H=H-LAKE*3.2; lakeY=lk[1]-.55
# roads by least cost over slope
Q=8; g=H[::Q,::Q]; n=g.shape[0]; cs=S/(n-1)
def path(a,b):
    A=(int(round((a[1]+S/2)/cs)),int(round((a[0]+S/2)/cs)));B=(int(round((b[1]+S/2)/cs)),int(round((b[0]+S/2)/cs))); D={A:0};pr={};h=[(0,A)]
    while h:
        c,u=heapq.heappop(h)
        if u==B: break
        if c>D[u]+1e-6: continue
        for dj in range(-2,3):
            for di in range(-2,3):
                if max(abs(di),abs(dj))==0 or (abs(di)==2 and dj==0) or (abs(dj)==2 and di==0) or (abs(di)==2 and abs(dj)==2): continue
                v=(u[0]+dj,u[1]+di)
                if not(0<=v[0]<n and 0<=v[1]<n): continue
                l=math.hypot(di,dj)*cs; s=abs(g[v]-g[u])/l; w=l*(1+(s*7)**2*1.5)+(400 if g[v]<2.0 else 0)-(l*.45 if used[v] else 0); q=c+w
                if q<D.get(v,1e18): D[v]=q; pr[v]=u; heapq.heappush(h,(q,v))
    r=[B]
    while r[-1]!=A: r.append(pr[r[-1]])
    for q in r: used[q]=True
    return [((c[1])*cs-S/2,(c[0])*cs-S/2) for c in r[::-1]]
used=np.zeros((n,n),bool); E=[('landing','chapel'),('chapel','camp2'),('chapel','tower1'),('tower1','castle'),('landing','camp1'),('camp1','tower1'),('landing','stones'),('stones','camp7'),('camp7','barrow'),('barrow','camp4'),('camp2','camp4'),('camp4','lake'),('lake','tower2'),('tower2','monastery'),('monastery','camp5'),('camp5','camp3'),('camp3','castle'),('castle','village'),('village','camp6'),('camp6','glade'),('glade','camp3'),('camp5','overlook'),('camp3','caldera'),('camp2','caldera'),('camp5','caldera')]
RD=np.full((N,N),1e3,'f4'); roads=[]
for a,b in E:
    p=np.array(path((P[a][0],P[a][1]),(P[b][0],P[b][1]))); 
    for _ in range(4): p=np.vstack([p[:1],(p[:-2]+p[1:-1]*2+p[2:])/4,p[-1:]])
    q=[];
    for i in range(len(p)-1): m=max(2,int(np.hypot(*(p[i+1]-p[i]))/.5)); q.append(p[i]+(p[i+1]-p[i])*np.linspace(0,1,m,endpoint=False)[:,None])
    q=np.vstack(q); roads.append(q[::8].round(1).tolist()); im=np.ones((N,N),'u1'); c=((q+S/2)/S*(N-1)); im[np.clip(c[:,1].round().astype(int),0,N-1),np.clip(c[:,0].round().astype(int),0,N-1)]=0; dt=cv2.distanceTransform(im,cv2.DIST_L2,5)*S/(N-1); RD=np.minimum(RD,dt)
wob=perlin(14,70,3)*.9; rd=RD+wob; near=ss(9,2.2,RD); sm=nd.gaussian_filter(H,9); H=H*(1-near)+sm*near; H-=ss(2.6,1.0,rd)*.16*(1-FL)
H=np.where(LAKE>.0,H,H); D=S/(N-1); gz,gx=np.gradient(H,D); sl=np.hypot(gx,gz); ny=1/np.sqrt(1+sl*sl); cav=np.clip((nd.gaussian_filter(H,6)-H)/2.2,-1,1); cav2=np.clip((nd.gaussian_filter(H,22)-H)/9,-1,1)
AO=np.clip(.80-cav*.28-cav2*.25,.25,1)
nz1=perlin(34,71,5); nz2=perlin(9,72,4); cald=ss(150,96,rc)
path_=ss(2.1,1.0,rd)*(1-LAKE); rock=ss(.62,.95,sl+nz2*.14+nz1*.08); ash=np.clip(cald+ss(210,120,rc)*(nz1>.05)*.6,0,1)
fd=np.clip(west*1.15+ss(.0,.35,nz1+.12)*.75*(1-mire)*(1-cald)+mt*.35*ss(125,85,H),0,1)*ss(3,9,H)*ss(118,92,H+nz1*22)*ss(.95,.6,sl)*(1-ash)*(1-mire*.8)
W=np.zeros((8,N,N),'f4'); W[7]=1; W[3]=fd*1.3*ss(.15,.5,fd+nz2*.2); W[7]*=1-np.clip(W[3],0,1); 
def over(i,m):
    m=np.clip(m,0,1).astype('f4')
    W[:]*=1-m; W[i]+=m
W/=W.sum(0); over(4,mire*ss(.1,-.15,nz1-.12)); over(4,ss(3.4,1.5,H)*.7); over(6,ash); over(5,path_*.92); over(5,FL*ss(-.1,.25,nz2+nz1)*.55*(1-ash)); over(2,rock); over(2,ss(.5,-.6,H)*.6)
flow=ss(.05,.6,cav)*ss(.1,.4,sl); snow=np.clip(.62+ss(20,70,H)*.45+mt*.25-ss(-60,-330,Z)*.20-mire*.32+nz1*.45+cav*.35-fd*.16,0,1.0)*(1-ash)*(1-path_*.6)*ss(.6,2.6,H); wet=np.clip(mire*(.55+cav*.6-nz1*.5)+ss(3,.6,H)*.9,0,1)
grass=np.clip(ss(-.12,.3,nz1+nz2*.5)*.8+.25+mire*.5,0,1)*(1-path_)*(1-rock)*(1-ash)*ss(3,5,H)*(1-LAKE)*ss(120,80,H)*(1-FL*.55)*(1-ss(.75,1.0,snow)*.75)
def rs(a): return cv2.resize(a.astype('f4'),(2048,2048),interpolation=cv2.INTER_AREA)
sv=lambda n,c:cv2.imwrite(f'{OUT}/{n}.png',(np.dstack([rs(c[2]),rs(c[1]),rs(c[0]),rs(c[3])]).clip(0,1)*255+.5).astype('u1'))
sv('ctl0',W[0:4]); sv('ctl1',W[4:8]); sv('aux',[snow,wet,AO,LAKE]); cv2.imwrite(f'{OUT}/detail.png',(np.dstack([rs(rock),rs(fd),rs(grass)]).clip(0,1)*255).astype('u1'))
((H+30)/HM*65535).clip(0,65535).astype('<u2').tofile(f'{OUT}/height.bytes')
# ---------- placement
PL=[]; hy=lambda x,z:float(at(H,x,z))
def put(n,x,z,yaw=0,dy=0,s=1,pitch=0,roll=0,y=None): PL.append([n,round(x,2),round((hy(x,z) if y is None else y)+dy,2),round(z,2),round(yaw%360,1),round(pitch,1),round(roll,1),round(s,3)])
occ=[] # x,z,r keep-clear
class At:
    def __init__(s,k,yaw=0): s.x,s.y,s.z,s.r=POI[k]; s.a=math.radians(yaw); s.yaw=yaw
    def w(s,x,z): c,q=math.cos(s.a),math.sin(s.a); return s.x+x*c+z*q,s.z-x*q+z*c
    def p(s,n,x,z,yaw=0,dy=0,sc=1,flat=False,**k): a=s.w(x,z); put(n,a[0],a[1],yaw+s.yaw,dy,sc,y=(s.y if flat else None),**k); return a
r=np.random.default_rng(21); ch=lambda *a:a[int(r.integers(len(a)))]
def wallrun(A,x0,z0,x1,z1,kinds,dy=-.25,skip=()):
    L=math.hypot(x1-x0,z1-z0); n=max(1,round(L/4)); yaw=math.degrees(math.atan2(-(z1-z0),x1-x0))
    for i in range(n):
        if i in skip: continue
        t=(i+.5)/n; k=kinds[int(r.integers(len(kinds)))]
        if k: A.p(k,x0+(x1-x0)*t,z0+(z1-z0)*t,yaw+(180 if r.random()<.5 else 0),dy,L/n/4 if abs(L/n/4-1)<.12 else 1,flat=True)
def props(A,n,rad,kinds,inner=2):
    for _ in range(n): a=r.random()*6.283; q=inner+(rad-inner)*math.sqrt(r.random()); A.p(ch(*kinds),math.cos(a)*q,math.sin(a)*q,r.random()*360)
WICK=[]; SP=[]; CHEST=[]
def wick(A,x,z): a=A.p('ruin_shrine',x,z,r.random()*360,-.05); WICK.append([a[0],hy(*a),a[1]])
def spawn(A,x,z,k): a=A.w(x,z); SP.append([k,round(a[0],1),round(hy(*a),2),round(a[1],1)])
def chest(A,x,z,yaw,t=0): a=A.w(x,z); CHEST.append([round(a[0],2),round(hy(*a),2),round(a[1],2),(yaw+A.yaw)%360,t])
BR=['ruin_broken_0','ruin_broken_1','ruin_broken_2']
A=At('landing'); wick(A,0,6); [A.p(ch('ruin_grave_a','ruin_grave_b'),x,z,r.uniform(-14,14),-.08) for x,z in((-9,-4),(-6.5,-6),(-11,-7),(-8,-10),(8,-8),(10,-5),(12,-9),(6,-11))]; A.p('ruin_nave_half',0,16,0,-.2); wallrun(A,-14,14,-6,16,BR); wallrun(A,6,16,14,14,BR); props(A,5,16,['ruin_rubble_0','ruin_rubble_1'],9); A.p('ruin_post',4.5,3,20); A.p('ruin_brazier',-4.5,14,0); A.p('ruin_brazier',4.5,14,0)
A=At('castle',18); g='ruin_wall_high'; bh='ruin_broken_high'; c=46
wallrun(A,-c+4,-c,-3,-c,[g,g,bh]); wallrun(A,3,-c,c-4,-c,[g,g,bh]); A.p('ruin_gate',0,-c,0,-.2,flat=True); wallrun(A,-c,-c+4,-c,c-4,[g,g,g,bh]); wallrun(A,c,-c+4,c,c-4,[g,bh,g,bh]); wallrun(A,-c+4,c,c-4,c,[g,g,bh],skip=(14,))
for x,z,k in((-c,-c,'ruin_tower'),(c,-c,'ruin_tower_stub'),(-c,c,'ruin_tower'),(c,c,'ruin_tower')): A.p(k,x,z,math.degrees(math.atan2(-x,-z))+180,-.3,flat=True)
wallrun(A,-22,8,-4,8,['ruin_wall','ruin_window','ruin_broken_0']); wallrun(A,4,8,22,8,['ruin_window','ruin_wall','ruin_broken_2']); wallrun(A,-22,8,-22,38,['ruin_window','ruin_wall','ruin_wall_b']); wallrun(A,22,8,22,38,['ruin_window','ruin_broken_1','ruin_wall']); wallrun(A,-22,38,22,38,['ruin_wall','ruin_window'])
for i in range(5):
    z=11+i*6; A.p('ruin_nave' if i not in(2,) else 'ruin_nave_half',0,z,0,-.1,1.15,flat=True)
    for x in(-15,15): A.p('ruin_column' if r.random()<.6 else 'ruin_column_b',x,z,0,-.1,flat=True)
for x in range(-20,21,4):
    for z in range(10,38,4): A.p('ruin_floor' if r.random()<.62 else 'ruin_floor_b',x,z,90*int(r.integers(4)),.0,flat=True)
A.p('ruin_altar',0,34,0,.05,1.3,flat=True); [A.p('gothic_statue',x,33,180+y,.05,1.5,flat=True) for x,y in((-6,10),(6,-10))]; [A.p('ruin_brazier',x,z,0,.03,1.2,flat=True) for x in(-5,5) for z in(10,22,31)]
wallrun(A,-40,-30,-24,-30,BR+['ruin_wall']); wallrun(A,-24,-30,-24,-16,BR+['ruin_window']); wallrun(A,26,-34,26,-14,BR+['ruin_wall']); wallrun(A,26,-14,38,-14,BR); A.p('ruin_cart',-10,-22,30); A.p('ruin_gallows',12,-28,20); A.p('ruin_stairs',0,5.2,0,-.2,flat=True); props(A,16,42,['ruin_rubble_0','ruin_rubble_1','wooden_barrels_01_barrel01','wooden_crate_02','wine_barrel_01','wooden_barrels_01_barrel02','ruin_rubblestone'],10); [A.p('ruin_post',x,z,0,-.1) for x,z in((-6,-40),(6,-40),(-12,2),(12,2))]; wick(A,-32,-6)
for x,z,k in((-30,-24,'knight'),(-8,-20,'pilgrim'),(8,-18,'pilgrim'),(30,-24,'archer'),(18,-4,'knight'),(-14,18,'pilgrim'),(14,20,'pilgrim'),(-34,20,'brute'),(34,16,'archer'),(-3,-36,'knight'),(4,-34,'pilgrim')): spawn(A,x,z,k)
chest(A,-34,-34,90,1); chest(A,34,-20,0,1); chest(A,-46,-41,0,2)
A=At('monastery',-24); wallrun(A,-34,-26,-3,-26,['ruin_wall','ruin_window','ruin_broken_0']); wallrun(A,3,-26,34,-26,['ruin_wall','ruin_window','ruin_broken_2']); A.p('ruin_gate',0,-26,0,-.2,flat=True); wallrun(A,-34,-26,-34,26,['ruin_window','ruin_wall','ruin_wall_b','ruin_broken_1']); wallrun(A,34,-26,34,26,['ruin_window','ruin_wall','ruin_broken_0']); wallrun(A,-34,26,34,26,['ruin_wall','ruin_window','ruin_wall_b'])
for i in range(7): A.p('ruin_nave' if i%3!=1 else 'ruin_nave_half',0,-18+i*6.2,0,-.1,flat=True); [A.p('ruin_column' if r.random()<.75 else 'ruin_column_b',x,-18+i*6.2,0,-.1,flat=True) for x in(-20,20,-28,28)]
for x in range(-8,9,4):
    for z in range(-22,24,4): A.p('ruin_floor' if r.random()<.7 else 'ruin_floor_b',x,z,90*int(r.integers(4)),0,flat=True)
A.p('ruin_altar',0,20,0,.05,1.4,flat=True); A.p('ruin_tower',-38,30,120,-.3,flat=True); [A.p('gothic_statue',x,z,y,0,1.4) for x,z,y in((-5,21,170),(5,21,190),(-6,-30,20),(6,-30,-20))]; [A.p('ruin_brazier',x,z,0,.03,1.2,flat=True) for x in(-4.6,4.6) for z in(-15,-2,10)]; wick(A,24,-14); props(A,14,30,['ruin_rubble_0','ruin_rubble_1','ruin_grave_a','ruin_grave_b','brass_candleholder_03'],9)
for x,z,k in((-22,-8,'caster'),(22,8,'caster'),(0,-12,'knight'),(-3,4,'pilgrim'),(3,6,'pilgrim'),(-26,14,'knight'),(27,18,'archer'),(12,-19,'pilgrim')): spawn(A,x,z,k)
chest(A,-30,20,90,2); chest(A,30,22,-90,1)
A=At('stones')
for i in range(12):
    a=i*math.pi/6; x,z=math.cos(a)*17,math.sin(a)*17; 
    if i!=4: A.p(ch('ruin_menhir_a','ruin_menhir_b'),x,z,-math.degrees(a)+90,-.4,1.1,roll=r.uniform(-6,6) if i!=7 else 24)
for i in(0,2,8): a=(i+.5)*math.pi/6; A.p('ruin_lintel',math.cos(a)*17,math.sin(a)*17,-math.degrees(a)+90,4.45,2.05)
A.p('ruin_altar',0,0,20); wick(A,8,-24); chest(A,3,4,200,1); [spawn(A,x,z,k) for x,z,k in((-6,4,'caster'),(6,6,'pilgrim'),(-4,-7,'pilgrim'),(9,-3,'pilgrim'))]
A=At('barrow',-70); [A.p(ch('ruin_menhir_a','ruin_menhir_b'),sx*(5+i*.4),-12+i*7,90,-.4,.9,roll=r.uniform(-8,8)) for sx in(-1,1) for i in range(6)]; [A.p(ch('ruin_grave_a','ruin_grave_b'),r.uniform(-30,30),r.uniform(-30,30),r.uniform(-30,30),-.1) for _ in range(44)]; A.p('ruin_nave',0,31,0,-.3,1.2); wallrun(A,-16,33,-5,33,BR+['ruin_wall']); wallrun(A,5,33,16,33,BR+['ruin_wall']); wick(A,-22,-30); chest(A,0,35,180,2); [spawn(A,x,z,k) for x,z,k in((-14,-20,'pilgrim'),(12,-22,'pilgrim'),(-20,-14,'pilgrim'),(18,-26,'brute'),(24,-10,'pilgrim'))]
A=At('glade'); wick(A,-34,-26); chest(A,30,24,220,1); [A.p(ch('dead_tree_trunk_02','tree_stump_01','tree_stump_02'),math.cos(a)*36,math.sin(a)*36,r.random()*360,0,1.2) for a in np.arange(0,6.28,.5)]; [A.p('ruin_menhir_b',math.cos(a)*30,math.sin(a)*30,-math.degrees(a)+90,-.4,1.0,roll=r.uniform(-9,9)) for a in(.4,1.9,3.3,4.9)]
A=At('lake'); [A.p('ruin_nave_half',x,z,y,-1.6,1.3) for x,z,y in((-52,34,40),(46,-46,130))]; wick(A,-78,-52); a=A.w(66,58); chest(A,-80,-60,40,1)
A=At('chapel',10); wallrun(A,-8,-14,-8,12,['ruin_window','ruin_wall','ruin_broken_1']); wallrun(A,8,-14,8,12,['ruin_window','ruin_wall','ruin_broken_0']); wallrun(A,-8,12,8,12,['ruin_wall_b','ruin_window']); [A.p('ruin_nave' if i!=1 else 'ruin_nave_half',0,-10+i*7,0,-.1,.95,flat=True) for i in range(3)]; [A.p(ch('ruin_floor','ruin_floor_b'),x,z,0,0,flat=True) for x in(-4,0,4) for z in range(-12,11,4)]; A.p('ruin_altar',0,9,0,.05,flat=True); wick(A,14,-6); [A.p(ch('ruin_grave_a','ruin_grave_b'),r.uniform(-22,-11),r.uniform(-14,14),r.uniform(-20,20),-.08) for _ in range(16)]; [spawn(A,x,z,k) for x,z,k in((0,2,'pilgrim'),(-3,-6,'pilgrim'),(3,-16,'knight'),(-14,4,'pilgrim'))]; chest(A,5,9,180,0)
A=At('village',35)
for bx,bz,yw in((-16,-10,0),(12,-14,20),(-12,14,-15),(16,12,40)):
    B=At('village',35+yw); o=A.w(bx,bz); B.x,B.z=o; w,q=5,4; wallrun(B,-w,-q,-1.4,-q,BR+['ruin_wall']); wallrun(B,1.4,-q,w,-q,BR); wallrun(B,-w,-q,-w,q,['ruin_window','ruin_broken_0']); wallrun(B,w,-q,w,q,BR+['ruin_wall']); wallrun(B,-w,q,w,q,['ruin_wall','ruin_broken_2','ruin_window']); props(B,4,3.4,['wooden_barrels_01_barrel01','wooden_crate_01','wooden_crate_02','wooden_bucket_01','ceramic_vase_03'],1)
A.p('ruin_gallows',0,0,0); A.p('ruin_cart',5,-3,60); A.p('ruin_brazier',-4,3); wick(A,0,-26); chest(A,-14,16,90,1); [spawn(A,x,z,k) for x,z,k in((0,6,'pilgrim'),(-8,-3,'pilgrim'),(9,2,'pilgrim'),(3,-9,'archer'),(-3,16,'brute'))]
for i,k in enumerate(['camp1','camp2','camp3','camp4','camp5','camp6','camp7']):
    A=At(k,r.random()*360); A.p('stone_fire_pit',0,0,0); A.p('ruin_tent',-6.5,2,80); A.p('ruin_tent',3,7,-15); i%2 and A.p('ruin_tent',7,-3,-80); [A.p('ruin_palisade',math.cos(a)*13,math.sin(a)*13,-math.degrees(a)+90,-.35) for a in np.arange(.3,6.0,.36) if r.random()<.72]; A.p('ruin_post',4,-6,30); A.p('ruin_brazier',-3,-6); props(A,9,9,['wooden_crate_01','wooden_crate_02','wooden_barrels_01_barrel01','wooden_barrels_01_barrel02','wine_barrel_01','wooden_bucket_01','ceramic_vase_03','wooden_barrels_01_barrel01'],4.5); [A.p('dead_tree_trunk',math.cos(a)*2.6,math.sin(a)*2.6,-math.degrees(a)+90) for a in(.5,2.6)]; chest(A,-6.5,4.8,90,0 if i%3 else 1)
    ks=[['pilgrim','pilgrim','pilgrim','archer'],['knight','pilgrim','archer','pilgrim'],['knight','knight','caster'],['brute','pilgrim','archer'],['caster','knight','pilgrim','pilgrim'],['pilgrim','brute','archer','archer'],['pilgrim','pilgrim','knight','caster']][i]; [spawn(A,math.cos(j*1.7)*4.6,math.sin(j*1.7)*4.6,q) for j,q in enumerate(ks)]
for k in('tower1','tower2'): A=At(k); A.p('ruin_tower',0,0,r.random()*360,-.4,flat=True); props(A,6,11,['ruin_rubble_0','ruin_rubble_1','ruin_rubblestone'],6); chest(A,0,1.6,0,1); [spawn(A,x,z,q) for x,z,q in((0,-7,'archer'),(6,-4,'knight'),(-6,3,'archer'))]; wick(A,11,3)
A=At('overlook'); A.p('ruin_nave_half',0,0,40,-.2,1.3); chest(A,0,3,180,2); [spawn(A,x,z,q) for x,z,q in((4,-4,'knight'),(-4,-5,'knight'))]
A=At('caldera'); PY=[]
for i in range(5):
    a=i*2*math.pi/5+.45; x,z=math.cos(a)*60,math.sin(a)*60; [A.p('ruin_menhir_a',x+math.cos(a+q)*2.2,z+math.sin(a+q)*2.2,-math.degrees(a+q)+90,-1,2.1,roll=6) for q in(0,2.1,4.2)]; o=A.w(x,z); PY.append([o[0],hy(*o)+8,o[1]])
[A.p('ruin_brazier',math.cos(a)*34,math.sin(a)*34,0,0,1.6) for a in np.arange(0,6.28,.785)]; [A.p(ch('ruin_floor','ruin_floor_b'),x,z,0,-.03) for x in range(-16,17,4) for z in range(-16,17,4) if math.hypot(x,z)<18]
C2=[W_ for W_ in WICK]
from scipy.spatial import cKDTree
clear=[(p[1],p[3]) for p in PL]; KT=cKDTree(clear); 
def poisson(den,rmin,tries,seed,cl=3.0):
    q=np.random.default_rng(seed); pts=q.random((tries,2))*S-S/2; d=nd.map_coordinates(den,[(pts[:,1]+S/2)/S*(N-1),(pts[:,0]+S/2)/S*(N-1)],order=1); pts=pts[q.random(tries)<d]; dd,_=KT.query(pts); pts=pts[dd>cl]; cell={}; out=[]
    for x,z in pts:
        c=(int(x//rmin),int(z//rmin)); ok=True
        for i in(-1,0,1):
            for j in(-1,0,1):
                for a in cell.get((c[0]+i,c[1]+j),()): ok&=(a[0]-x)**2+(a[1]-z)**2>rmin*rmin
        if ok: cell.setdefault(c,[]).append((x,z)); out.append((x,z))
    return out
sub=lambda n,x,z,yaw,s,sink,al=0:PL.append([n,round(x,2),round(hy(x,z)-sink,2),round(z,2),round(yaw,1),round(al*math.degrees(math.atan(at(gz,x,z)*math.cos(math.radians(yaw))+at(gx,x,z)*math.sin(math.radians(yaw))))*-1,1),0,round(s,3)])
td=fd*(1-FL)*(1-path_)*(1-LAKE)*ss(2.6,4.5,RD)*(1-rock); T=poisson(td,3.4,60000,31,4.0); nT=len(T)
for x,z in T: q=r.random(); sub('fir_a' if q<.4 else 'fir_b' if q<.75 else 'fir_c',x,z,r.random()*360,r.uniform(.72,1.35)*(1-.3*ss(70,110,hy(x,z))),.12)
for x,z in poisson(td*.7+ss(.1,.4,td)*(1-td)*.5,2.6,16000,32): sub(ch('fir_sapling_a','fir_sapling_b','fir_sapling_c'),x,z,r.random()*360,r.uniform(1,2.4),.03)
deadd=(mire*.35+ash*.25*ss(200,140,rc)+td*.05)*(1-FL)*(1-path_)*(1-rock)*(1-LAKE)*(H>2.5); [sub(ch('dead_tree_trunk_02','tree_stump_01','tree_stump_02','dead_tree_trunk'),x,z,r.random()*360,r.uniform(.8,1.5),.08) for x,z in poisson(deadd,11,9000,33)]
fac=lambda x,z:math.degrees(math.atan2(-at(gx,x,z),-at(gz,x,z)))
cl=ss(.75,1.15,nd.gaussian_filter(sl,8))*(H>1)*(1-FL)*ss(8,16,RD); [ (lambda big:sub('namaqualand_cliff_02' if big else ch('rock_face_01','rock_face_02'),x,z,fac(x,z)+180+r.uniform(-14,14),r.uniform(.9,1.7) if big else r.uniform(1.0,2.2),r.uniform(1.2,2.6)))(r.random()<.55) for x,z in poisson(cl,13,26000,34,9)]
cd=((H>-1.5)&(H<4)&(sl>.35)).astype('f4')*.8*(1-FL); [sub('coastal_cliff_01',x,z,fac(x,z)+180,r.uniform(.6,1.0),2.6) for x,z in poisson(cd,48,3000,35,30)]
bd=np.clip(.05+rock*.6+ss(.35,.8,sl)*.35+ash*.12,0,1)*(1-FL)*(1-path_)*ss(3,5,RD)*(1-LAKE)*(H>-1); MS=[f'rock_moss_set_01_rock0{i}' for i in range(1,7)]+[f'rock_moss_set_02_rock{i:02d}' for i in range(7,14)]
[sub(ch('boulder_01','namaqualand_boulder_04',*MS),x,z,r.random()*360,r.uniform(.6,1.9),.22) for x,z in poisson(bd,6.5,22000,36)]
[sub(ch('fern_02_b','fern_02_c'),x,z,r.random()*360,r.uniform(.8,1.5),0) for x,z in poisson(td*.35,3.2,9000,37,1.5)]
cnt={}
for p in PL: cnt[p[0]]=cnt.get(p[0],0)+1
json.dump(dict(size=S,hm=HM,h0=-30,poi=POI,lakeY=lakeY,place=PL,wicks=WICK,spawns=SP,chests=CHEST,pylons=PY,roads=roads),open(f'{OUT}/world.json','w')); print(len(PL),cnt); print({k:round(v[1],1) for k,v in POI.items()},'lakeY',lakeY)
# preview map
sh=np.clip((gx*-.6+gz*-.6)/np.sqrt(1+sl**2)*.5+.62,0,1); col=np.zeros((N,N,3)); C=[(235,235,240),(225,230,240),(110,108,105),(74,72,50),(70,56,42),(140,124,100),(48,42,42),(120,112,72)]
for i in range(8): col+=W[i][...,None]*np.array(C[i])
col=col*(1-snow[...,None]*.8)+np.array([232,238,246])*snow[...,None]*.8; col*=sh[...,None]; col[H<0]=(30,48,62); col[LAKE>.5]=(120,150,165); im=col.astype('u1').copy()
for p in PL:
    q=(int((p[1]+S/2)/S*(N-1)),int((p[3]+S/2)/S*(N-1))); c=(28,52,34) if p[0].startswith('fir_') else (200,60,40) if p[0].startswith('ruin') else (90,85,80); cv2.circle(im,q,3 if 'sapling' not in p[0] else 1,c,-1)
cv2.imwrite('Captures/map.png',cv2.resize(im[::-1,:,::-1],(1100,1100),interpolation=cv2.INTER_AREA))
