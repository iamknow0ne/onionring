# third pass over the island (after world.py and roads.py): who grows where, bog pools, and bare needle-covered rings under the trees
import numpy as np,json,cv2,os,shutil,math
from scipy.spatial import cKDTree
from scipy import ndimage as nd
R='Assets/Gloam/Resources/W/'; O='Assets/Gloam/World/'; N=2049; S=1200.; D=S/(N-1); M=2048; K='Tools/dl/base/'; os.makedirs(K,exist_ok=True)
for f in('height.bytes','world.json','ctl0.png','ctl1.png','aux.png','detail.png'):
    if not os.path.exists(K+f): shutil.copy(R+f,K+f)
H=np.fromfile(K+'height.bytes','<u2').reshape(N,N).astype('f8')/65535*240-30; J=json.load(open(K+'world.json')); rd=lambda n:cv2.imread(K+n,-1).astype('f4')/255
c0,c1,ax=[rd(n)[...,[2,1,0,3]] for n in('ctl0.png','ctl1.png','aux.png')]; dt=rd('detail.png')[...,:3][...,::-1].copy() # r grass, g forest, b rock
r=np.random.default_rng(77); U=r.uniform; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
u=(np.arange(M)+.5)/M*S-S/2; X,Z=np.meshgrid(u,u)
def noise(sc,seed,octs=4):
    q=np.random.default_rng(seed); o=np.zeros((M,M),'f4'); a=1;t=0
    for k in range(octs): n=int(S/sc*2**k)+3; o+=cv2.resize(q.random((n,n)).astype('f4'),(M,M),interpolation=cv2.INTER_CUBIC)*a; t+=a; a*=.5
    o=o/t; return (o-o.mean())/o.std()
at=lambda A,x,z:float(A[min(M-1,max(0,int((z+S/2)/S*M))),min(M-1,max(0,int((x+S/2)/S*M)))])
hy=lambda x,z:float(nd.map_coordinates(H,[[(z+S/2)/D],[(x+S/2)/D]],order=1,mode='nearest')[0])
RT=cKDTree(np.vstack([np.array(q) for q in J['roads']])); POI=J['poi']; Hm=cv2.resize(H.astype('f4'),(M,M),interpolation=cv2.INTER_AREA); road=cv2.resize(RT.query(np.c_[X[::8,::8].ravel(),Z[::8,::8].ravel()])[0].reshape(M//8,-1).astype('f4'),(M,M))
flat=np.zeros((M,M),'f4')
for k,(x,h,z,rr) in POI.items(): flat=np.maximum(flat,1-ss(rr*1.0,rr*1.0+9,np.hypot(X-x,Z-z)))
mire=np.clip(ss(135,245,X)*ss(115,25,Z)*ss(-335,-240,Z)*ss(14,9.5,Hm)*ss(1.5,3,Hm)*(1-ax[...,3]),0,1); ash=c1[...,2]; bw=[('Bog',mire)]
# ---- the crater wall and the high scarp were thin folded curtains; weather them into mountains
import erode; xs=np.arange(N)*D-S/2; XX,ZZ=np.meshgrid(xs,xs); up=lambda A:cv2.resize(A.astype('f4'),(N,N)).astype('f8'); H0=H.copy(); rr0=np.hypot(XX-0,ZZ-10); g0=nd.gaussian_filter(H,9); sl0=np.hypot(*np.gradient(nd.gaussian_filter(H,5.5),D)); keepout=ss(7,24,up(road))*(1-up(flat))
crag=np.maximum(ss(88,104,rr0)*ss(182,160,rr0),nd.gaussian_filter(ss(.50,.85,sl0),6)*ss(9,18,g0)*1.25)*keepout; crag=np.clip(crag,0,1)*ss(3,10,H)
f1,f2,f3=[up(noise(q,t,3)) for q,t in((46,31),(19,32),(8,33))]; rid=lambda v:1-np.minimum(np.abs(v)*1.1,1.5)
soft=nd.gaussian_filter(H,5.0)*.75+nd.gaussian_filter(H,2.2)*.25; E=soft+(rid(f1)*4.2+rid(f2)*2.2+f3*.55)*ss(0,.6,crag)*(.35+.65*ss(.3,.9,sl0)); H=H*(1-crag)+E*crag
q=(H/100).copy(); q=erode.rain(q,crag.copy(),900000,5); H=H*(1-crag)+q*100*crag; H=erode.slump(H.copy(),crag,14,1.35*D); print('weathered',round(float((crag>.3).mean()*S*S/1e4),1),'ha, peak',H0[crag>.5].max(),H[crag>.5].max())
for k,lo,hi in(('monastery',-.12,.5),('tower2',-.1,.3),('castle',-.3,.5),('village',-.5,.8),('overlook',-.2,.4)): # the ground inside the walls lies level again
    x,h,z,rr=POI[k]; w=ss(rr*1.12,rr*.80,np.hypot(XX-x,ZZ-z)); dv=H-h; H=H*(1-w)+(h+np.where(dv>0,hi*np.tanh(dv/hi/1.5),-(-lo)*np.tanh(dv/lo/1.5)))*w
oc=1-np.clip((nd.gaussian_filter(H,11)-H)*.055,0,.45); m_=cv2.resize(crag.astype('f4'),(M,M)); ax[...,2]=ax[...,2]*(1-m_)+cv2.resize(oc.astype('f4'),(M,M))*m_
h_=lambda A,x,z:float(nd.map_coordinates(A,[[(z+S/2)/D],[(x+S/2)/D]],order=1,mode='nearest')[0])
df=lambda x,z:h_(H,x,z)-h_(H0,x,z); FX=('ruin_wall','ruin_win','ruin_bro','ruin_col','ruin_nave','ruin_floor','ruin_gate','ruin_tow','ruin_altar','gothic','ruin_stairs')
for t in J['place']: t[2]=round(t[2]+(0 if t[0].startswith(FX) and any(np.hypot(t[1]-POI[k][0],t[3]-POI[k][2])<POI[k][3]*1.05 for k in('monastery','tower2','castle','chapel')) else df(t[1],t[3])),2)
for l,i in((J['wicks'],0),(J['chests'],0),(J['spawns'],1)):
    for t in l: t[i+1]=round(t[i+1]+df(t[i],t[i+2]),2)
Hm=cv2.resize(H.astype('f4'),(M,M),interpolation=cv2.INTER_AREA)
# ---- bog pools: dish the ground out and remember the level
pn=noise(15,5,3); cand=[]; pools=[]; PM=np.zeros((M,M),'f4')
fld=mire*(1-flat)*ss(7,12,road)
for t in range(9000):
    x,z=U(120,520),U(-345,120); f=at(fld,x,z)
    if f<.55 or r.random()>f: continue
    rr=U(4.5,11.5)
    if any((x-a)**2+(z-b)**2<(rr+c+3.5)**2 for a,b,c,_ in pools) or RT.query([x,z])[0]<rr*1.25+4: continue
    j0,j1=[int(np.clip((z+s*rr*1.7+S/2)/D,1,N-2)) for s in(-1,1)]; i0,i1=[int(np.clip((x+s*rr*1.7+S/2)/D,1,N-2)) for s in(-1,1)]
    xx,zz=np.meshgrid(np.arange(i0,i1+1)*D-S/2,np.arange(j0,j1+1)*D-S/2); sub=H[j0:j1+1,i0:i1+1]; th=np.arctan2(zz-z,xx-x); ph=r.random(4)*6.28; q=np.hypot(xx-x,(zz-z))/rr*(1+.20*np.sin(2*th+ph[0])+.13*np.sin(3*th+ph[1])+.08*np.sin(5*th+ph[2])+.05*np.sin(9*th+ph[3]))
    rim=(q>.92)&(q<1.22); lv=np.percentile(sub[rim],12)-.05
    if np.percentile(sub[rim],97)-lv>1.5 or sub.min()<1.2: continue
    g=ss(1.45,1.0,q); s2=sub*(1-g*.55)+(g*.55)*np.minimum(sub,lv+.28+.12*np.sin(3*th+ph[1])); s2=np.where(q<1.02,np.minimum(s2,lv+.02-ss(1.02,.45,q)*.62-ss(1.02,.93,q)*.05),np.maximum(s2,lv+.03+ss(1.0,1.12,q)*.10)); H[j0:j1+1,i0:i1+1]=np.where(q<1.45,s2,sub)
    pools.append((x,z,rr,lv)); m=ss(1.5,.95,np.hypot(X-x,Z-z)/rr); PM=np.maximum(PM,m.astype('f4'))
print(len(pools),'pools')
Hm=cv2.resize(H.astype('f4'),(M,M),interpolation=cv2.INTER_AREA)
gz,gx=[nd.gaussian_filter(v,3) for v in np.gradient(H,D)]
inpool=lambda x,z,k=1.0:any((x-a)**2+(z-b)**2<(c*k)**2 for a,b,c,_ in pools)
# ---- trees: the spot stays, the kind follows the land
n1,n2,n3=noise(55,11),noise(34,12),noise(70,13); fd=dt[...,1]; edge=np.clip(nd.gaussian_filter(fd,14)*(1-nd.gaussian_filter(fd,14))*4,0,1); shore=ss(118,92,np.hypot(X-292,Z-196)); low=ss(62,30,Hm)
birch=np.clip(ss(.55,1.25,n2+edge*.6)*low*.9+shore*.55*ss(-.2,.6,n2),0,1)*(1-ash); spr=np.clip(.50+.42*np.tanh(n1*1.3)+.25*ss(50,95,Hm)+.15*edge,0,1); P2=[]; trees=[]; cnt={}
def add(n,x,z,yaw,s,sink,pit=0,roll=0): P2.append([n,round(x,2),round(hy(x,z)-sink,2),round(z,2),round(yaw%360,1),pit,roll,round(s,3)]); cnt[n]=cnt.get(n,0)+1
ch=lambda *a:a[int(r.integers(len(a)))]
for q in J['place']:
    n,x,y,z=q[:4]; tree=len(n)==5 and n.startswith('fir_')
    if n.startswith('rock_face'): continue
    if inpool(x,z,1.05) and not n.startswith('ruin'): continue
    if n=='namaqualand_cliff_02': # an open scan: its back must be buried in the slope, or it shows as torn scraps against the sky
        i,j=int((x+S/2)/D),int((z+S/2)/D); g=np.array([gx[j,i],gz[j,i]]); g/=np.hypot(*g)+1e-6; t=np.array([-g[1],g[0]]); lack=max(y+6.6*q[7]-hy(*(np.array([x,z])+t*k*q[7]+g*4.2*q[7])) for k in(-9,-5,0,5,9))
        if lack>4.6*q[7]: cnt['cliff out']=cnt.get('cliff out',0)+1; continue
        if lack>0: q[2]=round(y-lack,2); cnt['cliff sunk']=cnt.get('cliff sunk',0)+1
    if not tree and 'sapling' not in n:
        if inpool(x,z,1.6): q[2]=round(hy(x,z)-.15,2)
        if n.startswith('fern') and r.random()<.0: continue
        P2.append(q); continue
    d=RT.query([x,z])[0]; b=at(birch,x,z); s=q[7]; yaw=q[4]
    if tree:
        t=r.random(); old=at(n3,x,z)
        if t<b*.8: k=ch('fir_g','fir_g','fir_h'); s=U(.72,1.18); sink=.12
        elif r.random()<at(spr,x,z) and d>3.4: k='fir_d' if r.random()<.42 else 'fir_e' if r.random()<.62 else 'fir_f'; s=U(.55,1.18)*(1+.10*np.tanh(old))*(1-.28*float(ss(70,112,hy(x,z)))); s=max(s,.62) if k=='fir_f' else s; sink=.20
        else: k=n; sink=.12
        add(k,x,z,yaw,s,sink); trees.append((x,z,(2.4 if k in('fir_d','fir_f') else 1.6 if k=='fir_e' else 1.1 if k[-1] in 'gh' else 1.7)*s,k))
    else:
        if r.random()<.42 and d>2.4: k=ch('fir_d','fir_e','fir_e'); s=U(.13,.36); add(k,x,z,yaw,s,.10); trees.append((x,z,1.7*s,k))
        elif r.random()<.72: add(n,x,z,yaw,s,.03); trees.append((x,z,.35*s,n))
TT=cKDTree([(a,b) for a,b,_,_ in trees]); CL=cKDTree([(p[1],p[3]) for p in J['place'] if p[0].startswith('ruin') or p[0].startswith('wooden')]+[(q[1],q[3]) for q in J['spawns']]+[(q[0],q[2]) for q in J['chests']]+[(q[0],q[2]) for q in J['wicks']])
def scatter(den,n,rmin,fn,cl=4,rdm=3.0):
    pts=[]; cell={}
    for _ in range(n):
        x,z=U(-585,585),U(-585,585); f=at(den,x,z)
        if r.random()>=f or CL.query([x,z])[0]<cl or RT.query([x,z])[0]<rdm or inpool(x,z,1.0): continue
        c=(int(x//rmin),int(z//rmin)); 
        if any((a-x)**2+(b-z)**2<rmin*rmin for i in(-1,0,1) for j in(-1,0,1) for a,b in cell.get((c[0]+i,c[1]+j),())): continue
        cell.setdefault(c,[]).append((x,z)); fn(x,z); pts.append((x,z))
    return pts
dry=(1-flat)*(1-ax[...,3])*(Hm>2.2); wood=ss(.25,.6,fd)*dry
def lay(k,sc,sink):
    def f(x,z):
        yaw=U(0,360); a=math.radians(yaw); i=int((x+S/2)/D),int((z+S/2)/D); sl=gz[i[1],i[0]]*math.cos(a)+gx[i[1],i[0]]*math.sin(a); add(ch(*k),x,z,yaw,U(*sc),sink,round(-math.degrees(math.atan(sl)),1))
    return f
scatter(wood*.8,2600,9,lay(('dead_tree_trunk_02','dead_tree_trunk'),(1.0,2.1),.10),4,3.5); scatter(wood*.8,2200,10,lay(('tree_stump_01','tree_stump_02'),(.8,1.5),.06),4,3.2); scatter(wood*.9,3600,6,lay(('dry_branches_medium_01_a','dry_branches_medium_01_b','dry_branches_medium_01_c'),(1.1,2.2),.02),3,2.4)
# young spruce at the forest edge, birch groves in the open, drowned alders in the bog, burnt spars round the crater
def tr(k,sc,sink,rr): return lambda x,z:(add(ch(*k),x,z,U(0,360),U(*sc),sink),trees.append((x,z,rr,'t')))
far=lambda den:den
scatter(edge*dry*(1-ash)*(1-mire)*.55*(ss(-.3,.6,n1)),5200,4.2,tr(('fir_e','fir_d','fir_e'),(.16,.55),.12,.8),6,4.2)
scatter(ss(.95,1.5,n2)*low*dry*(1-fd)*(1-ash)*(1-mire)*.8,3600,4.6,tr(('fir_g','fir_h','fir_h'),(.6,1.1),.10,1.0),7,4)
scatter(mire*dry*(.45+.8*np.clip(PM,0,1)),9000,6.5,tr(('fir_i','fir_j','fir_j'),(.65,1.25),.15,.9),7,4.5)
rc=np.hypot(X,Z-10); scatter(ss(100,112,rc)*ss(200,150,rc)*dry*(1-c0[...,2])*.8,5200,7,tr(('fir_i','fir_j'),(.6,1.1),.12,.7),7,5)
MS=[f'rock_moss_set_01_rock0{i}' for i in range(1,7)]+[f'rock_moss_set_02_rock{i:02d}' for i in range(7,14)]
def cluster(x,z): # stones come in families
    for i in range(int(r.integers(2,6))): a,q=U(0,6.28),U(.3,2.6); add(ch(*MS),x+math.cos(a)*q,z+math.sin(a)*q,U(0,360),U(.22,.62)*(1 if i else 1.5),.07)
scatter((.10+.35*dt[...,2]+.22*ash+.1*mire)*dry*(Hm>3),1700,12,cluster,3.5,2.6)
# ---- rings under the trees: needles instead of snow, and less sky
sn=np.zeros((M,M),'f4'); nd_=np.zeros((M,M),'f4'); s=M/S
for x,z,rr,k in trees:
    con=k[-1] in 'abcdef' or k=='t'; R0=max(.5,rr*1.25); p=int(R0*2*s)+2; i,j=int((x+S/2)*s),int((z+S/2)*s)
    if i<p or j<p or i>=M-p or j>=M-p: continue
    yy,xx=np.mgrid[-p:p+1,-p:p+1]; g=np.exp(-((xx+.5-(x+S/2)*s%1)**2+(yy+.5-(z+S/2)*s%1)**2)/(R0*s)**2*1.1); w=(1 if con else .45)*min(1,rr/1.1); a=sn[j-p:j+p+1,i-p:i+p+1]; np.maximum(a,(g*w).astype('f4'),out=a); b=nd_[j-p:j+p+1,i-p:i+p+1]; np.maximum(b,(g**.6*w).astype('f4'),out=b)
ax[...,0]*=1-sn*.62; ax[...,2]*=1-sn*.30; keep=1-np.clip(c0[...,2]+c1[...,1]+c1[...,2],0,1); k=np.clip(nd_*1.1,0,1)*keep; 
for c in(c0,c1): c*=1-k[...,None]
c0[...,3]+=k
# birch leaves no needles; bog round the pools is peat, wet and free of snow
k=np.clip(PM*1.15,0,1)*(1-flat); 
for c in(c0,c1): c*=1-k[...,None]
c1[...,0]+=k; ax[...,0]*=1-.55*np.clip(PM*1.2,0,1); ax[...,1]=np.maximum(ax[...,1],PM*.95); dt[...,0]=np.maximum(dt[...,0]*(1-PM*.2),PM*.75*(1-flat)); dt[...,0]*=1-.75*np.clip(sn*1.4,0,1)
sh=ss(4.6,2.6,Hm)*(1-mire)*(1-ax[...,3]); m4=c1[...,0]*sh; c1[...,0]-=m4; c1[...,1]+=m4*.72; c0[...,2]+=m4*.28; g7=c1[...,3]*ss(3.6,2.4,Hm)*(1-mire); c1[...,3]-=g7; c1[...,1]+=g7
# ---- the shore: boulders where the swell works, and a chart of the surf for the sea
sea=nd.distance_transform_edt(Hm<-.15)*S/M-nd.distance_transform_edt(Hm>=-.15)*S/M; cst=0; SN=noise(28,91,3); SC=set()
for _ in range(60000):
    x,z=U(-560,560),U(-560,560); d=at(sea,x,z)
    if not(-3.5<d<6.5) or r.random()>(.95 if at(SN,x,z)>.35 else .10): continue
    c=(int(x//3.1),int(z//3.1))
    if c in SC or RT.query([x,z])[0]<5: continue
    SC.add(c); big=r.random()<.13; k=ch('boulder_01','namaqualand_boulder_04') if big else ch(*MS); s=U(1.1,2.3) if big else U(.6,1.9); gy_=hy(x,z)
    P2.append([k,round(x,2),round(max(gy_,-1.6-.5*s)-.28*s,2),round(z,2),round(U(0,360),1),round(U(-12,12),1),round(U(-12,12),1),round(s,3)]); cst+=1
print('shore stones',cst)
n4,n5=noise(9,95,4),noise(30,96,3); q=np.clip(sea,-3,40); f=ss(7.5+2.2*n4,0,q)**1.4*(.62+.30*n4)+.55*np.exp(-((q-9.5-2.4*n5)/1.5)**2)*ss(-.2,.7,n4)+.30*np.exp(-((q-16-3.5*n5)/1.7)**2)*ss(.2,1.0,n4); f=np.where(sea<0,.9,f)*(q<34); deep=ss(13,1,q)*.8
cv2.imwrite(R+'surf.png',(np.dstack([f*0,cv2.GaussianBlur(deep.astype('f4'),(0,0),2),cv2.GaussianBlur(f.astype('f4'),(0,0),.8)]).clip(0,1)*255).astype('u1')[::-1]); 
# loose stones and fallen wood don't cling to a rock face
_n=len(P2); P2=[q for q in P2 if not(q[2]>1.2 and q[0].startswith(('rock_moss','boulder','namaqualand_boulder','tree_stump','dead_tree','dry_br')) and math.hypot(gz[int((q[3]+S/2)/D),int((q[1]+S/2)/D)],gx[int((q[3]+S/2)/D),int((q[1]+S/2)/D)])>.80)]; print('slid off',_n-len(P2))
# walls of one run show the same face, so their courses meet; battlements look outward; capstones rest on two tall stones
MW=('ruin_wall','ruin_wall_b','ruin_window','ruin_broken_0','ruin_broken_1','ruin_broken_2','ruin_wall_high','ruin_broken_high'); cz=POI['castle']
for q in P2:
    if q[0] in MW:
        y=q[4]%180; y=y-180 if y>150 else y
        if q[0].endswith('high'): a=math.radians(y); out=(-math.sin(a),-math.cos(a)); y+=180 if out[0]*(q[1]-cz[0])+out[1]*(q[3]-cz[2])<0 else 0 # the parapet stands on local -z
        q[4]=round(y%360,1)
for l in [q for q in P2 if q[0]=='ruin_lintel']:
    for q in P2:
        if q[0]=='ruin_menhir_b' and math.hypot(q[1]-l[1],q[3]-l[3])<6.5: q[0]='ruin_menhir_a'
J['place']=P2; J['pools']=[[round(a,2),round(b,2),round(c,2),round(d,3)] for a,b,c,d in pools]
for o in(R,O):
    json.dump(J,open(o+'world.json','w')); ((H+30)/240*65535).clip(0,65535).astype('<u2').tofile(o+'height.bytes'); w=lambda n,a:cv2.imwrite(o+n,(a[...,[2,1,0,3]].clip(0,1)*255+.5).astype('u1'))
    w('ctl0.png',c0); w('ctl1.png',c1); w('aux.png',ax); w('detail.png',np.dstack([dt,mire]))
import collections; c=collections.Counter(p[0] for p in P2); print(len(J['place']),{k:v for k,v in c.items() if k.startswith('fir') or k.startswith('dead') or 'stump' in k or 'dry' in k}); print('trees',len(trees),{k:v for k,v in cnt.items() if 'cliff' in k})
