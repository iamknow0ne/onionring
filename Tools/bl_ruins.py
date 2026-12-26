import bpy,sys,os,math,random; sys.path.insert(0,os.path.abspath('Tools'))
import numpy as np, bl_props as P
from mathutils import Vector,Matrix,Euler,noise
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
M={}
def mat(n):
    if n not in M: M[n]=bpy.data.materials.new(n)
    return M[n]
class Mesh:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.ao=[];s.co=[];s.m=[];s.n=0;s.mats=[]
    def add(s,v,f,uv,ao,m,tone=.5,cov=0):
        if m not in s.mats: s.mats.append(m)
        k=s.mats.index(m); s.v.append(v); s.f+= [tuple(i+s.n for i in q) for q in f]; s.uv.append(uv); s.ao.append(ao); s.co.append(np.stack([ao*0+tone,ao*0+cov],1)); s.m+=[k]*len(f); s.n+=len(v)
    def obj(s,name,smooth=True):
        me=bpy.data.meshes.new(name); V=np.concatenate(s.v); me.from_pydata(V.tolist(),[],s.f); 
        for q in s.mats: me.materials.append(mat(q))
        me.polygons.foreach_set('material_index',s.m); me.polygons.foreach_set('use_smooth',[smooth]*len(s.f)); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li)
        ul=me.uv_layers.new(name='UVMap'); U=np.concatenate(s.uv); ul.data.foreach_set('uv',U[li].astype('f4').ravel()); A=np.concatenate(s.ao); K=np.concatenate(s.co); c=np.stack([K[:,0],K[:,1],A*0,A],1); a=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); a.data.foreach_set('color_srgb',c[li].astype('f4').ravel()); me.validate(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
def boxgrid(seg):
    # each face owns its verts so UVs stay clean; positions shared so normals are averaged later
    V=[];F=[];UV=[]
    for ax in range(3):
        for sg in(-1,1):
            u,w=(ax+1)%3,(ax+2)%3; su,sw=seg[u],seg[w]; b=len(V)
            for i in su:
                for j in sw: p=[0,0,0]; p[ax]=sg; p[u]=i; p[w]=j; V.append(p); UV.append((ax,sg))
            nw=len(sw)
            for i in range(len(su)-1):
                for j in range(nw-1):
                    q=(b+i*nw+j,b+(i+1)*nw+j,b+(i+1)*nw+j+1,b+i*nw+j+1); F.append(q if sg>0 else q[::-1])
    return np.array(V,'f8'),F,UV
_c={}
def block(M_,c,s,rot=None,mt='stone',lod=0,rough=.02,bev=.05,seed=None,taper=0,o=None):
    # o: warp = how far the corners stray, m = bed of mortar behind the joints, cov = another stone lies on top
    o=o or {}; wp=o.get('warp',0); s=np.array(s,'f8'); rnd=random.Random(int(seed) if seed is not None else hash((round(c[0],3),round(c[1],3),round(c[2],3)))); h=s/2; tone=rnd.random()
    if lod and wp: h=h+.008
    if lod==0:
        if wp: bev=bev*rnd.uniform(.55,1.5); rough=rough*rnd.uniform(.8,1.9)
        key=[]
        for k in range(3): b=min(bev/h[k],.45); n=max(1,min(4,int(s[k]/(.36 if wp else .5)))); key.append(tuple([-1,-1+b]+[-1+b+(2-2*b)*i/n for i in range(1,n)]+[1-b,1]))
    else: key=[(-1,1)]*3
    V,F,ax=boxgrid(key); W=V*h
    e=(np.abs(V)>.999).sum(1); ao=np.where(e>=2,.55,1.0) if lod==0 else np.full(len(V),.88)
    if lod==0: # round the arrises
        inn=np.sign(W)*np.maximum(np.abs(W)-0,0); r=min(bev,h.min()*.6); core=np.clip(W,-(h-r),h-r); d=W-core; l=np.linalg.norm(d,axis=1,keepdims=True); W=core+np.where(l>1e-6,d/np.maximum(l,1e-6)*np.minimum(l,r),0)
        off=np.array([rnd.random()*99 for _ in range(3)])
        if rough>0:
            q=W*1.0; dv=np.array([noise.noise_vector(Vector((p+off)*1.9)) for p in q])*rough*1.6+np.array([noise.noise_vector(Vector((p+off)*6)) for p in q])*rough*.55; W=W+dv
    if taper: W[:,:2]*=(1-taper*(W[:,2:3]/h[2]+1)/2)
    if wp: # no two corners are cut true
        t=np.clip(V/1.0,-1,1)*.5+.5; C=np.array([[rnd.uniform(-wp,wp),rnd.uniform(-wp,wp)*.6,rnd.uniform(-wp,wp)*.8] for _ in range(8)]); D=0
        for q in range(8): b=((q>>0)&1,(q>>1)&1,(q>>2)&1); ww=np.prod([t[:,k] if b[k] else 1-t[:,k] for k in range(3)],axis=0); D=D+ww[:,None]*C[q]
        W=W+D
    L=int(np.argmax(s)); ou,ov=rnd.random()*7,rnd.random()*7; UV=np.empty((len(V),2))
    for a in range(3):
        k=np.array([x[0]==a for x in ax]); oo=[x for x in range(3) if x!=a]; uu=L if L!=a else oo[0]; vv=[x for x in oo if x!=uu][0]; UV[k,0]=W[k,uu]+ou+a*.37; UV[k,1]=W[k,vv]+ov+a*.71
    if mt in('wood','bark'): UV=UV[:,::-1].copy()
    if rot is not None: W=W@np.array(rot.to_matrix() if hasattr(rot,'to_matrix') else rot).T
    M_.add(W+np.array(c),F,UV,ao,mt,tone,o.get('cov',0))
    if lod==0 and o.get('m'): # lime mortar, washed back from the face
        V2,F2,ax2=boxgrid([(-1,1)]*3); q=V2*(np.array([s[0]-2*o['mx'] if 'mx' in o else s[0]+.012,s[1]-2*o['m'],s[2]+.012])/2)-np.array([0,0,.006]); q=q@np.array(rot.to_matrix() if hasattr(rot,'to_matrix') else rot).T if rot is not None else q
        M_.add(q+np.array(c),F2,q[:,[0,2]]+ou,np.full(len(q),.86),'mortar',.5,1)
def weld(o):
    # average normals across split verts
    me=o.data; n=len(me.vertices); v=np.empty(n*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); pn=np.empty(len(me.polygons)*3,'f4'); me.polygons.foreach_get('normal',pn); pn=pn.reshape(-1,3); ar=np.empty(len(me.polygons),'f4'); me.polygons.foreach_get('area',ar); lt=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('loop_total',lt)
    _,g=np.unique(np.round(v,4),axis=0,return_inverse=True); g=g.ravel(); gl=g[li]; N=np.zeros((g.max()+1,3)); np.add.at(N,gl,np.repeat(pn*ar[:,None],lt,axis=0)); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); me.normals_split_custom_set(N[gl].tolist())
CH=[.42,.30,.36,.25,.40,.33,.45,.27,.38,.31,.43,.28,.35,.24,.40,.32]
TOOTH=[.17,-.14,.09,-.19,.20,-.07,.13,-.17,.05,-.12,.19,-.05,.15,-.18,.07,-.10] # the ends of a wall are toothed, and every wall by the same pattern, so neighbours lock together
def courses(H):
    z=0;i=0
    while z<H-.05: h=CH[i%16]; yield i,z,min(h,H-z) if H-z-h>.16 else H-z; z+=h if H-z-h>.16 else 99; i+=1
def rubble(B,r,x,y,z,k=1,sz=(.14,.32)):
    for _ in range(k): a=r.uniform(*sz); B.append(((x+r.uniform(-.14,.14),y+r.uniform(-.09,.09),z+r.uniform(-.07,.05)),(a*r.uniform(1,1.5),a*r.uniform(.8,1.1),a*r.uniform(.6,.9)),Euler((r.uniform(-.35,.35),r.uniform(-.35,.35),r.uniform(0,3))),None,{'warp':.014}))
def wall(L,H,T=.85,top=None,hole=None,seed=1,cren=False,missing=0,worn=.35):
    """two faces of coursed rubble with a core between them: uneven courses, stones of every length, some split in two, joints that never line up"""
    B=[]; r=random.Random(seed); prev={-1:[],1:[]}; G={} ; cs=list(courses(H)); q0=r.random()*50
    if top is None and not cren and worn: top=lambda x:H+.10-worn*max(0,noise.noise(Vector((x*.9,q0,0)))*1.9+.25)
    for i,z,h in cs:
        for side in(-1,1):
            x=TOOTH[i%16] if hole is None or True else 0; end=L+TOOTH[i%16]; J=[]
            while x<end-.02:
                for _ in range(6):
                    w=r.choice((r.uniform(.30,.55),r.uniform(.45,.85),r.uniform(.7,1.15)))*(1.0 if h>.29 else 1.12)
                    if end-x-w<.30: w=end-x if end-x<1.25 else (end-x)/2
                    if all(abs(x+w-j)>.09 for j in prev[side]) : break
                cx=x+w/2; J.append(x+w); parts=[(cx,z+h/2,w,h)]
                if h>.34 and w>.4 and r.random()<.20: k=r.uniform(.42,.58); parts=[(cx,z+h*k/2,w,h*k),(cx,z+h*(1+k)/2,w,h*(1-k))]; 
                elif h>.38 and w>.7 and r.random()<.35: k=r.uniform(.4,.6); m=r.uniform(.35,.65); parts=[(x+w*m/2,z+h/2,w*m,h),(x+w*(1+m)/2,z+h*k/2,w*(1-m),h*k),(x+w*(1+m)/2,z+h*(1+k)/2,w*(1-m),h*(1-k))]
                for(px,pz,pw,ph) in parts:
                    if top and pz>top(px)+r.uniform(-.16,.10): continue
                    if hole and hole(px,pz,pw,ph): continue
                    if missing and .3<pz and r.random()<missing: rubble(B,r,px-L/2,side*T*.20,pz,3,(.12,.2)); continue
                    lo=1 if top and pz>top(px)-.42 else 0; jy=r.uniform(-.020,.026)*(1.6 if lo else 1)
                    B.append(((px-L/2,side*(T/4+jy),pz),(pw-.014,T/2+.02,ph-.014),Euler((r.uniform(-.016,.016)*(1+3*lo),r.uniform(-.014,.014)*(1+3*lo),r.uniform(-.018,.018)*(1+4*lo))),None,{'warp':.021,'m':.050,'cov':1,'z':pz+ph/2,'side':side}))
                x+=w
            prev[side]=J
    st=[b for b in B if len(b)>4 and 'side' in b[4]] # which of them lie open to the sky
    for b in st:
        if not any(c is not b and c[4]['side']==b[4]['side'] and 0<c[0][2]-b[0][2]<.62 and abs(c[0][0]-b[0][0])<(c[1][0]+b[1][0])*.42 for c in st): b[4]['cov']=0
    if top:
        for k in range(int(L/.24)):
            x=(k+.5)*.24; z=min(top(x),H); 
            if hole and hole(x,z-.1,.1,.1): continue
            rubble(B,r,x-L/2,0,z-.16,1 if r.random()<.7 else 2)
    if cren:
        for k in range(int(L/1.3)+1):
            x=-L/2+.35+k*1.3; u=r.random()
            if x<L/2-.2:
                for q in range(2 if u<.55 else 1 if u<.85 else 0): B.append(((x+r.uniform(-.03,.03),T/2-.17+r.uniform(-.02,.02),H+.2+q*.38),(.66+r.uniform(-.05,.04),.36,.37),Euler((r.uniform(-.03,.03),r.uniform(-.04,.04),r.uniform(-.05,.05))),None,{'warp':.028,'cov':1 if q==0 and u<.55 else 0}))
        for k in range(int(L/.8)):
            if r.random()<.9: B.append(((-L/2+.4+k*.8,-.12,H-.0),(.78,T+.32,.13),Euler((r.uniform(-.012,.012),r.uniform(-.012,.012),r.uniform(-.03,.03))),None,{'warp':.02}))
    return B
def ringarch(B,cx,z0,R,depth,n,th=.42,pointed=0,y=0,a0=0,a1=math.pi,skip=lambda a:False):
    for side in((-1,1) if pointed else (0,)):
        cc=cx+(-side*pointed if pointed else 0); 
        if pointed: # two arcs meeting at a point
            RR=R+pointed; am=math.acos(pointed/RR); rng=[(am*(i+.5)/n) for i in range(n)]; seg=am/n
        else: RR=R; rng=[a0+(a1-a0)*(i+.5)/n for i in range(n)]; seg=(a1-a0)/n
        for a in rng:
            if skip((a,side)): continue
            t=a if (side>=0) else math.pi-a; r=RR+th/2; p=(cc+math.cos(t)*r,y,z0+math.sin(t)*r); ro=Euler((random.uniform(-.02,.02),-t+random.uniform(-.012,.012),random.uniform(-.015,.015))); B.append(((p[0],p[1]+random.uniform(-.02,.02),p[2]),(th*random.uniform(.95,1.06),depth,seg*r*.985),ro,None,{'warp':.018,'m':.052,'mx':.05,'cov':1 if math.sin(t)<.8 else 0}))
# ---- walls out of photographed masonry: the picture's own relief is the shape, and a broken edge ends at whole stones
class Tex:
    def __init__(s,n,amp,mat): d=np.load(f'Tools/dl/stone_{n}.npz'); s.h=d['h']; s.lab=d['lab']; s.ids=d['ids']; s.ce=d['ce']; s.amp=amp; s.mat=mat; s.N=s.h.shape[0]; s.P=(s.lab.shape[0]-s.N)//2; s.mid=np.full(s.lab.max()+1,-1e9); s.mid[s.ids]=s.ce[:,0]
    def relief(s,u,v):
        N=s.N; x=(u%1)*N-.5; y=((1-v)%1)*N-.5; x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0; g=lambda a,b:s.h[a%N,b%N]
        return np.clip((g(y0,x0)*(1-fx)+g(y0,x0+1)*fx)*(1-fy)+(g(y0+1,x0)*(1-fx)+g(y0+1,x0+1)*fx)*fy,-1.3,.62)*s.amp
    def edge(s,u,top,TM=4.): # where the wall ends in this column, if whole stones above 'top' are gone (metres)
        N=s.N; c=int(u%1*N)%N; k0=int((top+1.2)/TM*N); 
        for k in range(k0,max(0,k0-int(2.4/TM*N)),-3):
            row=(-k-1)%N; tile=(k)//N; l=s.lab[row+s.P,c+s.P]
            if s.mid[l]<-1e8: continue
            z=(tile*N+(N-s.mid[l]))/N*TM
            if abs(z-(k+.5)/N*TM)>1.2: continue
            if z<top: return (k+1.5)/N*TM
        return max(.2,top-.6)
TX={}
def tex(k):
    if k not in TX: TX[k]=Tex(*{'A':('medieval_blocks_05',.050,'wallA'),'B':('rough_block_wall',.078,'wallB')}[k])
    return TX[k]
def sheet(M_,P3,UV,F,ao,mt,flip=False,tone=.5,cov=0): M_.add(P3,[f[::-1] for f in F] if flip else F,UV,ao,mt,tone,cov)
def gridf(nx,nz,ok=None): return [(i*nz+j,(i+1)*nz+j,(i+1)*nz+j+1,i*nz+j+1) for i in range(nx-1) for j in range(nz-1) if ok is None or ok[i,j]]
def rwall(M_,k,x0,x1,T,H,top=None,hole=None,step=.06,y=0,z0=0,uo=0,place=None,caps=True,coarse=False,bulge=.02,ring=False):
    """two photographed faces, their ends and a rough core on top. place turns (along, out, up) into space, so the same wall can run in a ring"""
    t=tex(k); L=x1-x0; nx=max(2,int(round(L/step))+1); nz=max(2,int(round((H-z0)/step))+1); X=np.linspace(x0,x1,nx); place=place or (lambda a,b,c:np.stack([a,b,c],-1)); E={}
    for sd in(-1,1):
        u=X/4+(.5 if sd>0 else 0)+uo; tp=np.array([min(H,t.edge(uu,top(xx))) if top else H for uu,xx in zip(u,X)]); Z=np.minimum(np.linspace(z0,H,nz)[None],tp[:,None]); XX=np.repeat(X[:,None],nz,1); U=np.repeat(u[:,None],nz,1); d=t.relief(U,Z/4)*(0 if coarse else 1)
        d=d+bulge*np.array([[noise.noise(Vector((a*.6,b*.6,sd*9+uo))) for b in np.linspace(z0,H,nz)] for a in X])*(0 if coarse else 1)*(np.clip(np.minimum(X-x0,x1-X)/.8,0,1)[:,None] if caps else 1); Y=y+sd*(T/2+d)
        ok=(Z[1:,1:]+Z[:-1,1:]-Z[1:,:-1]-Z[:-1,:-1])>1e-4
        if hole is not None: cx=(XX[1:,1:]+XX[:-1,1:])/2; cz=(Z[1:,1:]+Z[1:,:-1])/2; ok&=~np.vectorize(hole)(cx,cz)
        sheet(M_,place(XX.ravel(),Y.ravel(),Z.ravel()),np.stack([U.ravel(),Z.ravel()/4],1),gridf(nx,nz,ok),np.clip(.62+Z.ravel()*.55,0,1),t.mat,flip=(sd>0)!=ring); E[sd]=(tp,Y,Z)
    # the core, open to the weather
    m=2 if coarse else 6; q=np.linspace(0,1,m+1); a,b=E[-1],E[1]; ya=a[1][:,-1];yb=b[1][:,-1]; XX=np.repeat(X[:,None],m+1,1); Y=ya[:,None]*(1-q)+yb[:,None]*q; Z=a[0][:,None]*(1-q)+b[0][:,None]*q; w=np.sin(q*np.pi)[None]
    if top is not None: Z=Z+(0 if coarse else 1)*w*(np.array([[noise.noise(Vector((p*3.3,r*3.3,uo*7+x0)))*.16 for r in Y[i]] for i,p in enumerate(X)])-.05)
    ok=None
    if hole is not None: ok=~np.vectorize(hole)((XX[1:,1:]+XX[:-1,1:])/2,np.minimum(Z[1:,1:],Z[:-1,1:])-.05)
    sheet(M_,place(XX.ravel(),Y.ravel(),Z.ravel()),np.stack([XX.ravel()*.5,Y.ravel()*.5],1),gridf(nx,m+1,ok),np.full(XX.size,.9),'core' if top is not None else 'stone',flip=ring)
    if caps:
        for e in(0,-1):
            ya=E[-1][1][e];yb=E[1][1][e];za=E[-1][2][e];zb=E[1][2][e]; Y=ya[:,None]*(1-q)+yb[:,None]*q; Z=za[:,None]*(1-q)+zb[:,None]*q; dd=(t.relief(Y/4+.13+uo,Z/4)-t.amp)*np.sqrt(np.sin(q*np.pi)).clip(0,1)[None]*(0 if coarse else 1); XX=np.full(Y.shape,X[e])+(dd if e else -dd)
            sheet(M_,place(XX.ravel(),Y.ravel(),Z.ravel()),np.stack([Y.ravel()/4+.13+uo,Z.ravel()/4],1),gridf(nz,m+1),np.clip(.62+Z.ravel()*.55,0,1),t.mat,flip=e!=0)
def chunk(M_,k,x0,x1,T,z0,z1,r,step=.13):
    # a lump of wall: two photographed faces, broken sides
    j=lambda a:r.uniform(-a,a); f0,f1=r.random()*9,r.random()*9; e0,e1=j(.10),j(.10); L=x1-x0
    def pl(a,b,c):
        t=(c-z0)/(z1-z0); u=(a-x0)/L; n=np.array([noise.noise(Vector((q*2.3+f0,w*2.3,h*2.3))) for q,w,h in zip(a,b,c)]); n2=np.array([noise.noise(Vector((q*2.6+f1,w*2.6,h*2.6))) for q,w,h in zip(a,b,c)])
        side=np.clip(np.abs(u-.5)*2-.55,0,1)/.45; cap=np.clip(np.abs(t-.5)*2-.5,0,1)/.5
        return np.stack([a+(e0*(1-u)+e1*u)*(t-.5)*2*side+n*.15*side,b,c+n2*.20*cap],-1)
    rwall(M_,k,x0,x1,T,z1,None,None,step=step,z0=z0,place=pl,bulge=.0)
    nx=5; X=np.linspace(x0,x1,nx); Y=np.linspace(-T/2,T/2,4); XX,YY=[q.ravel() for q in np.meshgrid(X,Y,indexing='ij')]; sheet(M_,pl(XX,YY,np.full(XX.size,z0+1e-3)),np.stack([XX*.5,YY*.5],1),gridf(nx,4),np.full(XX.size,.7),'core',flip=True)
def chunks(name,k,L,T,top,hole=None,rows=3,cols=3,seed=1):
    r=random.Random(seed); obs=[]; H=max(top(x) for x in np.linspace(-L/2,L/2,9)); zs=[0]+[H*(i+r.uniform(-.13,.13))/rows for i in range(1,rows)]+[H]; n=0; mats_=[]
    for i in range(rows):
        xs=[-L/2]+sorted(-L/2+L*(j+(.5 if i%2 else 0)+r.uniform(-.14,.14))/cols for j in range(1 if not i%2 else 0,cols))+[L/2]
        for a,b in zip(xs[:-1],xs[1:]):
            c=(a+b)/2; tz=min(zs[i+1],top(c)); 
            if b-a<.25 or tz-zs[i]<.22 or hole and hole(c,(tz+zs[i])/2): continue
            M_=Mesh(); chunk(M_,k,a,b,T,zs[i],tz,r); o=M_.obj(f'{name}_p{n}'); weld(o); mid=np.concatenate(M_.v); m=(mid.min(0)+mid.max(0))/2; o.data.transform(Matrix.Translation(-Vector(m))); o.location=m; obs.append(o); n+=1
    for q in range(8+rows*2): # and single stones shaken loose
        M_=Mesh(); x=r.uniform(-L/2,L/2); z=r.uniform(.2,max(.4,top(x)*.95)); 
        if hole and hole(x,z): continue
        block(M_,(0,0,0),(r.uniform(.22,.62),r.uniform(.2,.4),r.uniform(.16,.32)),None,'stone',0,.03,.06,seed=q+seed*31,o={'warp':.045}); o=M_.obj(f'{name}_p{n}'); weld(o); o.location=(x,r.choice((-1,1))*T*.4,z); obs.append(o); n+=1
    P.only(obs); bpy.ops.export_scene.fbx(filepath=f'{P.OUT}/debris_{name}.fbx',use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',colors_type='SRGB',path_mode='STRIP')
def rbuild(name,relief,extra,deb,keep=.55,pieces=9,rough=.02,bev=.05):
    """relief(M,coarse): the photographed part; extra: single dressed stones; deb: loose masonry it falls into"""
    g=lambda b,k:b[k] if len(b)>k else None; A=Mesh(); relief(A,False); a=A.obj(name); n=P.tris(a); a=P.deci(a,int(n*keep)); E=Mesh(); C=Mesh(); relief(C,True)
    for i,b in enumerate(extra): block(E,b[0],b[1],b[2],g(b,3) or 'stone',0,rough,bev,i,o=g(b,4)); block(C,b[0],b[1],b[2],g(b,3) or 'stone',1,seed=i,o=g(b,4))
    if extra: a=P.join([a,E.obj(name+'e')])
    weld(a); P.export([a,C.obj(name+'c',False)],'ruin_'+name)
    if callable(deb): deb()
    else: debris(name,deb,'stone',rough,bev,pieces)
def debris(name,B,mt,rough,bev,pieces):
    g=lambda b,k:b[k] if len(b)>k else None
    c=np.array([b[0] for b in B]); k=min(pieces,len(B)); rs=np.random.default_rng(4); ce=c[rs.choice(len(c),k,replace=False)]
    for _ in range(6): d=((c[:,None]-ce[None])**2).sum(2); l=d.argmin(1); ce=np.array([c[l==j].mean(0) if (l==j).any() else ce[j] for j in range(k)])
    obs=[]
    for j in range(k):
        if not (l==j).any(): continue
        Q=Mesh(); [block(Q,B[i][0],B[i][1],B[i][2],g(B[i],3) or mt,0,rough,bev,i,o=g(B[i],4)) for i in np.where(l==j)[0]]; o=Q.obj(f'{name}_p{j}'); weld(o); mid=np.concatenate(Q.v); m=(mid.min(0)+mid.max(0))/2; o.data.transform(Matrix.Translation(-Vector(m))); o.location=m; obs.append(o)
    P.only(obs); bpy.ops.export_scene.fbx(filepath=f'{P.OUT}/debris_{name}.fbx',use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',colors_type='SRGB',path_mode='STRIP')
def build(name,B,mt='stone',rough=.02,bev=.05,pieces=9,core=None,l1=True):
    A=Mesh(); C=Mesh(); 
    def g(b,k): return b[k] if len(b)>k else None
    for i,b in enumerate(B): block(A,b[0],b[1],b[2],g(b,3) or mt,0,rough,bev,i,o=g(b,4)); block(C,b[0],b[1],b[2],g(b,3) or mt,1,seed=i,o=g(b,4))
    for q in core or []: block(A,q[0],q[1],None,'mortar',1); block(C,q[0],q[1],None,'mortar',1)
    a=A.obj(name); weld(a); L=[a]
    if l1: L.append(C.obj(name+'c',False))
    P.export(L,'ruin_'+name)
    if pieces and len(B)>=3: debris(name,B,mt,rough,bev,pieces)
if __name__=='__main__':
    random.seed(3)
    R=random.Random(9); nz=lambda x,s,a,b:a+(b-a)*(noise.noise(Vector((x*.55,s*3.1,0)))*.9+.5)
    L=4.0
    nn=lambda x,q,f=1.3:noise.noise(Vector((x*f,q,0)))
    def cap(f,L,z=None,k=.24,T=.85,n=1): # loose stones left on a broken top
        B=[]; r=random.Random(int(f(0)*97)+n)
        for i in range(int(L/k)):
            x=(i+.5)*k-L/2
            if r.random()<.62: rubble(B,r,x,r.uniform(-T*.2,T*.2),f(x)-.16,1,(.13,.30))
        return B
    def low(name,top,seed,hole=None,extra=[],H=3.75,pieces=9): rbuild(name,lambda M,c:rwall(M,'A',-L/2-.04,L/2+.04,.80,H,top,hole,step=.42 if c else .058,coarse=c),cap(top,L,n=seed)+extra,lambda:chunks(name,'A',L,.80,top,hole,3,3,seed))
    low('wall',lambda x:3.25+nn(x,2.2)*.42,1); low('wall_b',lambda x:3.05+nn(x,8.1)*.75-.5*max(0,1-abs(x-.6)/.9),2)
    for i,(a,b) in enumerate(((3.4,.7),(2.6,.5),(1.1,3.2))): low(f'broken_{i}',lambda x,a=a,b=b,i=i:max(.3,a+(b-a)*(x+L/2)/L+nn(x,i*7+.5)*.9),10+i)
    def win(x,z): x=abs(x); return x<.66 and 1.15<z<2.35 or (x*x+(z-2.32)**2)**.5<.70 and z>=2.3
    B=[]; ringarch(B,0,2.3,.62,.95,7,.3); B.append(((0,0,1.08),(1.6,1.05,.18),None,None,{'warp':.012})); [B.append(((sx*.77,0,1.45+k*.42),(.3,.95,.41),None,None,{'warp':.014,'cov':1})) for sx in(-1,1) for k in range(3)]; low('window',lambda x:4.2+nn(x,4.4)*.55-.35*abs(x),31,win,B,4.6)
    def cren(M,c,X0,X1,H,T,seed,skip=.16):
        r=random.Random(seed); n=int((X1-X0)/1.3); w=(X1-X0)/n
        for k in range(n):
            u=r.random(); hh=H+(.80 if u<.62 else .42 if u<1-skip else 0); a=X0+(k+.5)*w; q=r.uniform(.32,.37)
            if hh>H: rwall(M,'B',a-q,a+q,.40,hh+.25,lambda x,hh=hh,k=k:hh+nn(x,k*3+seed,3)*.13,None,step=.35 if c else .06,y=T/2-.22,z0=H-.02,uo=.31*k,coarse=c,bulge=.008)
    def ledge(H,T,x0,x1,seed): r=random.Random(seed); n=int((x1-x0)/.8); return [((x0+(k+.5)*(x1-x0)/n,-.10,H+.02),((x1-x0)/n-.012,T+.30,.13),Euler((r.uniform(-.012,.012),r.uniform(-.012,.012),r.uniform(-.02,.02))),None,{'warp':.018}) for k in range(n) if r.random()<.93]
    Hh=6.4; TH=1.25
    rbuild('wall_high',lambda M,c:(rwall(M,'B',-L/2-.04,L/2+.04,TH,Hh,None,None,step=.5 if c else .066,coarse=c),cren(M,c,-L/2,L/2,Hh,TH,3)),ledge(Hh,TH,-L/2,L/2,3),lambda:chunks('wall_high','B',L,TH,lambda x:Hh,None,5,3,3))
    bh=lambda x:6.2-1.1*(x+L/2)+nn(x,5,1.1)*1.7; rbuild('broken_high',lambda M,c:rwall(M,'B',-L/2-.04,L/2+.04,TH,Hh+.6,bh,None,step=.5 if c else .066,coarse=c),cap(bh,L,T=1.2,n=5)+cap(bh,L,T=1.2,n=6),lambda:chunks('broken_high','B',L,TH,bh,None,5,3,21))
    def door(x,z): x=abs(x); return x<1.42 and z<2.75 or z>=2.7 and (x*x+(z-2.7)**2)**.5<1.46
    B=ledge(Hh,TH,-3,3,8); ringarch(B,0,2.7,1.35,1.5,13,.42); [B.append(((sx*(1.58+(.10 if k%2 else 0)),0,.24+k*.45),(.46+(.2 if k%2 else 0),1.5,.44),None,None,{'warp':.018,'cov':1})) for sx in(-1,1) for k in range(6)]
    rbuild('gate',lambda M,c:(rwall(M,'B',-3,3,TH,Hh,None,door,step=.5 if c else .066,coarse=c),cren(M,c,-3,3,Hh,TH,9)),B,lambda:chunks('gate','B',6,TH,lambda x:Hh,door,5,5,33))
    def tower(name,H,Rr,seed,top,pieces):
        T_=.95; n6=6; cir=n6*4.; r=random.Random(seed); sl=[(i*cir/5+1.1+r.uniform(-.8,.8),2.6+3.1*j+r.uniform(-.3,.3)) for j in range(int(H/3.1)) for i in range(5) if (i+j)%2==0]; D0=cir*.75 # the way in faces -y
        def hole(x,z): w=(x-D0+cir/2)%cir-cir/2; return abs(w)<.98 and z<2.35 or any(abs((x-a+cir/2)%cir-cir/2)<.12 and b<z<b+1.15 for a,b in sl)
        def pl(a,b,c): t=a/cir*2*math.pi; R_=Rr+b; return np.stack([np.cos(t)*R_,np.sin(t)*R_,c],-1)
        f=lambda x:top(x/cir*2*math.pi); B=[]
        for k in range(6):
            for sx in(-1,1): a=(D0+sx*(1.10+(.09 if k%2 else 0)))/cir*2*math.pi; B.append(((math.cos(a)*Rr,math.sin(a)*Rr,.2+k*.40),(1.12,.32+(.18 if k%2 else 0),.39),Euler((0,0,a)),None,{'warp':.016,'cov':1}))
        a=D0/cir*2*math.pi; B.append(((math.cos(a)*Rr,math.sin(a)*Rr,2.56),(1.16,2.5,.40),Euler((0,0,a)),None,{'warp':.02}))
        for x,z in sl:
            if z+1.2>f(x): continue
            a=x/cir*2*math.pi; ux,uy=-math.sin(a),math.cos(a); cx,cy=math.cos(a)*Rr,math.sin(a)*Rr; [B.append(((cx+ux*sx*.20,cy+uy*sx*.20,z+.575),(1.0,.20,1.2),Euler((0,0,a)),None,{'warp':.01,'cov':1})) for sx in(-1,1)]; [B.append(((cx,cy,z+q),(1.01,.62,.20),Euler((0,0,a)),None,{'warp':.012})) for q in(-.06,1.22)]
        for i in range(int(cir/.34)):
            x=(i+.5)*.34; a=x/cir*2*math.pi; q=[]; rubble(q,r,0,0,f(x)-.14,1,(.15,.34)); b=q[0]; o=r.uniform(-.25,.25); r.random()<.7 and B.append(((math.cos(a)*(Rr+o),math.sin(a)*(Rr+o),b[0][2]),)+b[1:])
        dB=[]; [dB.append(((math.cos(a:=(k+(i%2)*.5)*2*math.pi/n)*Rr,math.sin(a)*Rr,z+h/2),(.95,2*math.pi*Rr/n,h-.014),Euler((0,0,a)),None,{'warp':.022})) for i,z,h in courses(H) for n in[int(2*math.pi*Rr/.8)] for k in range(n) if z<top((k+(i%2)*.5)*2*math.pi/n) and not hole((k+(i%2)*.5)/n*cir,z+.1)]
        rbuild(name,lambda M,c:rwall(M,'B',0,cir,T_,H+1.2,f,hole,step=.6 if c else .085,place=pl,caps=False,coarse=c,ring=True),B,dB,keep=.5,pieces=pieces)
    tower('tower',13,3.6,41,lambda a:11.8+1.9*math.sin(a+.7)+1.1*math.sin(a*3),30); tower('tower_stub',6,3.6,43,lambda a:3.6+2.1*math.sin(a+2)+.9*math.sin(a*4),16)
    def col(H,brk=None):
        B=[((0,0,.16),(1.35,1.35,.32),None),((0,0,.42),(1.12,1.12,.24),None)]; z=.55; i=0
        while z<H: h=.62+.1*(i%3); tw=R.uniform(-.05,.05); ox,oy=R.uniform(-.018,.018),R.uniform(-.018,.018); [B.append(((ox,oy,z+h/2),(.84,.84,h-.012),Euler((0,0,q+tw)),None,{'warp':.012,'cov':1})) for q in(0,math.pi/4)]; z+=h; i+=1
        if not brk: B+=[((0,0,z+.12),(1.1,1.1,.24),None),((0,0,z+.36),(1.4,1.4,.26),None)]
        return B
    build('column',col(5)); build('column_b',col(2.4,1),pieces=4)
    def nave(half=False):
        B=[]; Hh=5.2
        for sx in(-1,1):
            if half and sx>0: 
                for k in range(3): B.append(((sx*3.55,0,.25+k*.5),(1.1,1.15,.49),None))
                continue
            z=0
            for k in range(11):
                a,b_=(1.1,1.15) if k%2 else (.99,1.06); f=R.uniform(.38,.62); q=[((sx*3.55+a*(f-1)/2,0,z+.24),(a*f-.012,b_,.46)),((sx*3.55+a*f/2,0,z+.24),(a*(1-f)-.012,b_,.46))] if k%2 else [((sx*3.55,b_*(f-1)/2,z+.24),(a,b_*f-.012,.46)),((sx*3.55,b_*f/2,z+.24),(a,b_*(1-f)-.012,.46))]
                [B.append((c,z_,Euler((R.uniform(-.01,.01),R.uniform(-.01,.01),R.uniform(-.018,.018))),None,{'warp':.013,'m':.05,'mx':.05,'cov':1})) for c,z_ in q]; z+=.475
            B.append(((sx*3.55,0,z+.1),(1.35,1.4,.2),None))
        ringarch(B,0,5.42,3.0,1.0,8,.55,pointed=1.5,skip=(lambda q:q[1]>0 or q[0]>.95) if half else (lambda q:False)); return B
    build('nave',nave(),pieces=16); build('nave_half',nave(True),pieces=9)
    B=[];r=random.Random(5);y=-2
    while y<1.95:
        h=r.uniform(.55,.85); h=2-y if 2-y-h<.3 else h; x=-2
        while x<1.95:
            w=r.uniform(.6,1.15); w=2-x if 2-x-w<.35 else w; B.append(((x+w/2,y+h/2,.02+r.uniform(-.03,.02)),(w-.03,h-.03,.16),Euler((r.uniform(-.02,.02),r.uniform(-.02,.02),0)),'slab')); x+=w
        y+=h
    build('floor',B,rough=.012,bev=.03,pieces=0); build('floor_b',[b for b in B if r.random()>.35],rough=.012,bev=.03,pieces=0)
    build('stairs',[((-1.5+k,-j*.36,.09+(8-j)*.18-.18),(1-.02,.40,.2),Euler((0,0,0))) for j in range(8) for k in range(4)]+[((sx*2.2,-j*.72-.1,(8-j*2)*.18*.5+.1),(.4,.74,(8-j*2)*.18+.35),None) for sx in(-1,1) for j in range(4)],pieces=0,core=[((0,-1.3,.25),(3.9,2.4,.4))])
    def blob(name,s,n,am,fr,mt,bev=.12,cut=None):
        import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1); off=Vector((hash(name)%97,hash(name)%31,3))
        for v in bm.verts:
            d=v.co.normalized(); m=max(abs(d.x),abs(d.y),abs(d.z)); k=d/((abs(d.x)**7+abs(d.y)**7+abs(d.z)**7)**(1/7)); q=Vector((k.x*s[0]/2,k.y*s[1]/2,k.z*s[2]/2)); a=noise.fractal(q*fr+off,.9,2.1,5)*am-abs(noise.noise(q*fr*1.7+off))*am*.6; q+=d*a; tp=1-.22*(k.z*.5+.5); q.x*=tp; q.y*=tp; v.co=q
        me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mat(mt)); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); ul=me.uv_layers.new(name='UVMap'); 
        for p in me.polygons:
            a=max(range(3),key=lambda i:abs(p.normal[i])); 
            for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; ul.data[li].uv=(c[(a+1)%3],c[(a+2)%3])
        P.colors(o,lambda v,me:np.stack([v[:,2]*0+.5,v[:,2]*0,v[:,2]*0,v[:,2]*0+1],1)); return o
    for i,(s,nm) in enumerate((((1.5,.8,4.6),'menhir_a'),((1.9,.9,3.6),'menhir_b'),((4.4,1.2,.95),'lintel'))): o=blob(nm,s,5,.16,.9,'rock'); P.base(o); P.export([o,P.deci(o,1500)],'ruin_'+nm)
    o=blob('rubblestone',(.6,.5,.4),3,.06,2.5,'rock'); P.export([o,P.deci(o,120)],'ruin_rubblestone')
    for v in range(2):
        r=random.Random(60+v); build(f'rubble_{v}',[((r.gauss(0,.8),r.gauss(0,.7),max(.08,.55*math.exp(-(q%9)*.3)*r.random()+.05)),(r.uniform(.3,.8),r.uniform(.25,.5),r.uniform(.2,.38)),Euler((r.uniform(-.6,.6),r.uniform(-.6,.6),r.uniform(0,3))),None,{'warp':.055}) for q in range(26)],pieces=0,rough=.03,bev=.06)
    # graves
    build('grave_a',[((0,0,.62),(.72,.16,1.24),Euler((.05,.03,0)))]+[((0,-.02,.05),(.95,.4,.16),None)],bev=.06,pieces=2); B=[((0,0,.75),(.24,.18,1.5),None),((0,0,1.12),(.82,.17,.24),None),((0,0,.1),(.7,.5,.2),None)]; ringarch(B,0,1.12,.27,.12,12,.08,a0=0,a1=2*math.pi); build('grave_b',B,bev=.03,rough=.01,pieces=3)
    # wicklight shrine
    B=[]
    for rr,z,n in((2.0,.11,16),(1.45,.33,12),(.92,.55,8)):
        for k in range(n): a=2*math.pi*k/n; B.append(((math.cos(a)*(rr-.32),math.sin(a)*(rr-.32),z),(.66,2*math.pi*rr/n*1.0,.22),Euler((0,0,a))))
    B+=[((0,0,.3),(1.3,1.3,.6),None),((0,0,.95),(.42,.42,.6),None),((0,0,1.32),(.85,.85,.2),Euler((0,0,.785)))]
    for k in range(5): a=2*math.pi*k/5+.3; B.append(((math.cos(a)*1.72,math.sin(a)*1.72,.95),(.05,.05,1.9),Euler((.05*math.sin(a),-.05*math.cos(a),0)),'iron')); B.append(((math.cos(a)*1.75,math.sin(a)*1.75,1.93),(.2,.2,.04),None,'iron')); B.append(((math.cos(a)*1.75,math.sin(a)*1.75,2.06),(.085,.085,.24),None,'wax'))
    build('shrine',B,pieces=0,rough=.012,bev=.03)
    build('altar',[((0,0,.12),(2.8,1.5,.24),None),((-.8,0,.62),(.5,.8,.8),None),((.8,0,.62),(.5,.8,.8),None),((0,0,1.12),(2.5,1.15,.22),None)],pieces=4)
    if os.environ.get('STONE'): print('@@ DONE'); sys.exit()
    # timber
    r=random.Random(3); B=[((-2+.17+k*.31,r.uniform(-.04,.04),1.3+r.uniform(-.2,.2)),(.26,.24,2.8),Euler((r.uniform(-.05,.05),r.uniform(-.04,.04),r.random()*3)),'bark') for k in range(13)]+[((0,.18,.8),(4.1,.1,.14),None,'wood'),((0,.18,1.9),(4.1,.1,.14),None,'wood')]; build('palisade',B,rough=.012,bev=.09,pieces=8)
    B=[((0,0,.045),(.07,.07,.09),None,'iron')]
    for k in range(3): a=k*2.094; B.append(((math.cos(a)*.26,math.sin(a)*.26,.5),(.05,.05,1.08),Euler((.24*math.sin(a)*-1,.24*math.cos(a),0)),'iron'))
    for z,rr in((.9,.3),(1.08,.4),(1.26,.46)):
        for k in range(14): a=2*math.pi*k/14; B.append(((math.cos(a)*rr,math.sin(a)*rr,z),(.03,2*math.pi*rr/14*1.08,.05),Euler((0,0,a)),'iron'))
    for k in range(10): a=2*math.pi*k/10; B.append(((math.cos(a)*.38,math.sin(a)*.38,1.08),(.035,.05,.42),Euler((-.42*math.sin(a),.42*math.cos(a),0)),'iron'))
    r=random.Random(8); B+=[((r.uniform(-.22,.22),r.uniform(-.22,.22),1.05+r.random()*.12),(.42,.09,.09),Euler((r.uniform(-.4,.4),r.uniform(-.4,.4),r.random()*3)),'char') for _ in range(9)]; build('brazier',B,rough=.004,bev=.012,pieces=0)
    build('post',[((0,0,2.3),(.14,.14,4.6),None,'wood'),((0,.0,4.1),(1.5,.09,.09),None,'wood'),((0,0,4.65),(.1,.1,.3),None,'iron')],rough=.006,bev=.03,pieces=0)
    build('gallows',[((-1.1,0,2),(.22,.22,4),None,'wood'),((0,0,3.85),(2.9,.2,.22),None,'wood'),((-.6,0,3.3),(1.25,.14,.14),Euler((0,-.8,0)),'wood'),((-1.1,0,.1),(1.4,.24,.2),None,'wood'),((-1.1,0,.1),(.24,1.4,.2),None,'wood')],rough=.01,bev=.04,pieces=0)
    B=[((x*.24-.84,0,1.0),(.23,2.6,.05),None,'wood') for x in range(8)]+[((sx*.96,0,1.25),(.05,2.6,.45),None,'wood') for sx in(-1,1)]+[((sx*.4,-2.2,.95),(.09,2.2,.1),None,'wood') for sx in(-1,1)]+[((0,0,.62),(2.4,.12,.12),None,'wood')]
    for sx in(-1,1):
        for k in range(14): a=2*math.pi*k/14; B.append(((sx*1.13,math.cos(a)*.58,.62+math.sin(a)*.58),(.09,.27,.1),Euler((a+math.pi/2,0,0)),'wood'))
        for k in range(7): a=math.pi*k/7; B.append(((sx*1.13,0,.62),(.05,1.1,.06),Euler((a,0,0)),'wood'))
    build('cart',B,rough=.006,bev=.02,pieces=8)
    # hide tent, draped by cloth simulation over its poles
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60,y_subdivisions=48,size=1); t=bpy.context.object; t.scale=(4.6,5.6,1); bpy.ops.object.transform_apply(scale=True)
    for v in t.data.vertices: v.co.z=2.45-abs(v.co.y)*.75+noise.noise(v.co*1.4)*.05
    vg=t.vertex_groups.new(name='p'); vg.add([v.index for v in t.data.vertices if abs(v.co.y)<.06 and (abs(v.co.x)>2.1 or abs(v.co.x)<.06) or abs(v.co.y)>2.74 and int(round((v.co.x+2.3)/4.6*60))%15==0],1,'ADD'); cl=t.modifiers.new('c','CLOTH'); cl.settings.vertex_group_mass='p'; cl.settings.mass=.5; cl.settings.tension_stiffness=25; cl.settings.bending_stiffness=2; cl.settings.shrink_min=-.05; sc.frame_end=45
    for f in range(1,46): sc.frame_set(f)
    e=P.ev(t); me=e.data; so=e.modifiers.new('s','SOLIDIFY'); so.thickness=.03; P.only([e]); bpy.ops.object.modifier_apply(modifier='s'); me=e.data; me.materials.clear(); me.materials.append(mat('hide')); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); [setattr(u,'uv',(u.uv[0]*4.6,u.uv[1]*5.6)) for u in me.uv_layers[0].data]; zmin=min(v.co.z for v in me.vertices); me.transform(Matrix.Translation((0,0,-zmin-.04)))
    top=max(v.co.z for v in me.vertices); T=Mesh(); [block(T,(x,0,top/2+.02),(.1,.1,top),None,'wood',0,.01,.03) for x in(-2.2,0,2.2)]; block(T,(0,0,top-.02),(4.9,.08,.08),None,'wood',0,.01,.03); w=T.obj('tp'); weld(w); P.colors(e,lambda v,me:np.stack([v[:,2]*0+.5,v[:,2]*0,v[:,2]*0,np.clip(.55+v[:,2]*.25,0,1)],1)); j=P.join([e,w]); P.export([j,P.deci(j,2200)],'ruin_tent')
    # banner cloth (wind in shader): bend grows downward
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=14,y_subdivisions=36,size=1); b=bpy.context.object
    for v in b.data.vertices: x,y=v.co.x,v.co.y+.5; tear=(.10*noise.noise(Vector((x*9,1,0)))+.12*abs(noise.noise(Vector((x*23,4,0)))))*(1 if y<.08 else 0); v.co=(x*1.1,noise.noise(Vector((x*3,y*3,0)))*.06,-(1-y)*2.7+tear*2)
    b.data.materials.append(mat('banner')); b.data.polygons.foreach_set('use_smooth',[True]*len(b.data.polygons)); P.colors(b,lambda v,me:np.stack([v[:,0]*0+.4,np.clip(-v[:,2]/2.7,0,1)*3,np.clip(-v[:,2]/2.7,0,1)*.35,v[:,0]*0+1],1)); P.export([b,P.deci(b,120)],'ruin_banner')
    # the chained star and one chain link
    o=blob('star',(60,60,60),7,9,.045,'star'); P.export([o,P.deci(o,20000)],'ruin_star')
    bpy.ops.mesh.primitive_torus_add(major_radius=1.0,minor_radius=.26,major_segments=36,minor_segments=12); k=bpy.context.object
    for v in k.data.vertices: v.co.x+=math.copysign(.75,v.co.x) if abs(v.co.x)>.02 else 0; v.co+=noise.noise_vector(v.co*2)*.03
    k.data.materials.append(mat('iron')); k.data.polygons.foreach_set('use_smooth',[True]*len(k.data.polygons)); P.colors(k,lambda v,me:np.ones((len(v),4))); P.export([k,P.deci(k,200)],'ruin_link')
    print('@@ DONE')
