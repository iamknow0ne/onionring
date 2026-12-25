import bpy,sys,os,math,random; sys.path.insert(0,os.path.abspath('Tools'))
import numpy as np, bl_props as P
from mathutils import Vector,Matrix,Euler,noise
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
M={}
def mat(n):
    if n not in M: M[n]=bpy.data.materials.new(n)
    return M[n]
class Mesh:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.ao=[];s.m=[];s.n=0;s.mats=[]
    def add(s,v,f,uv,ao,m):
        if m not in s.mats: s.mats.append(m)
        k=s.mats.index(m); s.v.append(v); s.f+= [tuple(i+s.n for i in q) for q in f]; s.uv.append(uv); s.ao.append(ao); s.m+=[k]*len(f); s.n+=len(v)
    def obj(s,name,smooth=True):
        me=bpy.data.meshes.new(name); V=np.concatenate(s.v); me.from_pydata(V.tolist(),[],s.f); 
        for q in s.mats: me.materials.append(mat(q))
        me.polygons.foreach_set('material_index',s.m); me.polygons.foreach_set('use_smooth',[smooth]*len(s.f)); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li)
        ul=me.uv_layers.new(name='UVMap'); U=np.concatenate(s.uv); ul.data.foreach_set('uv',U[li].astype('f4').ravel()); A=np.concatenate(s.ao); c=np.stack([A*0+random.random(),A*0,A*0,A],1); a=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); a.data.foreach_set('color_srgb',c[li].astype('f4').ravel()); me.validate(); o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); return o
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
def block(M_,c,s,rot=None,mt='stone',lod=0,rough=.02,bev=.05,seed=None,taper=0,sq=None):
    s=np.array(s,'f8'); rnd=random.Random(int(seed) if seed is not None else hash((round(c[0],3),round(c[1],3),round(c[2],3)))); h=s/2
    if lod==0:
        key=[]
        for k in range(3): b=min(bev/h[k],.45); n=max(1,min(4,int(s[k]/.5))); key.append(tuple([-1,-1+b]+[-1+b+(2-2*b)*i/n for i in range(1,n)]+[1-b,1]))
    else: key=[(-1,1)]*3
    V,F,ax=boxgrid(key); W=V*h
    e=(np.abs(V)>.999).sum(1); ao=np.where(e>=2,.55,1.0) if lod==0 else np.full(len(V),.88)
    if lod==0: # round the arrises
        inn=np.sign(W)*np.maximum(np.abs(W)-0,0); r=min(bev,h.min()*.6); core=np.clip(W,-(h-r),h-r); d=W-core; l=np.linalg.norm(d,axis=1,keepdims=True); W=core+np.where(l>1e-6,d/np.maximum(l,1e-6)*np.minimum(l,r),0)
        off=np.array([rnd.random()*99 for _ in range(3)])
        if rough>0:
            q=W*1.0; dv=np.array([noise.noise_vector(Vector((p+off)*1.9)) for p in q])*rough*1.6+np.array([noise.noise_vector(Vector((p+off)*6)) for p in q])*rough*.55; W=W+dv
    if taper: W[:,:2]*=(1-taper*(W[:,2:3]/h[2]+1)/2)
    L=int(np.argmax(s)); ou,ov=rnd.random()*7,rnd.random()*7; UV=np.empty((len(V),2))
    for a in range(3):
        k=np.array([x[0]==a for x in ax]); o=[x for x in range(3) if x!=a]; uu=L if L!=a else o[0]; vv=[x for x in o if x!=uu][0]; UV[k,0]=W[k,uu]+ou+a*.37; UV[k,1]=W[k,vv]+ov+a*.71
    if mt in('wood','bark'): UV=UV[:,::-1].copy()
    if rot is not None: W=W@np.array(rot.to_matrix() if hasattr(rot,'to_matrix') else rot).T
    M_.add(W+np.array(c),F,UV,ao,mt)
def weld(o):
    # average normals across split verts
    me=o.data; n=len(me.vertices); v=np.empty(n*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); pn=np.empty(len(me.polygons)*3,'f4'); me.polygons.foreach_get('normal',pn); pn=pn.reshape(-1,3); ar=np.empty(len(me.polygons),'f4'); me.polygons.foreach_get('area',ar); lt=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('loop_total',lt)
    _,g=np.unique(np.round(v,4),axis=0,return_inverse=True); g=g.ravel(); gl=g[li]; N=np.zeros((g.max()+1,3)); np.add.at(N,gl,np.repeat(pn*ar[:,None],lt,axis=0)); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); me.normals_split_custom_set(N[gl].tolist())
CH=[.36,.32,.40,.34,.38,.31,.37,.35,.39,.33]
def courses(H):
    z=0;i=0
    while z<H-.05: h=CH[i%10]; yield i,z,min(h,H-z) if H-z-h>.12 else H-z; z+=h if H-z-h>.12 else 99; i+=1
def wall(L,H,T=.85,top=None,hole=None,seed=1,cren=False,missing=0):
    B=[]; r=random.Random(seed)
    for i,z,h in courses(H):
        for side in(-1,1):
            x=0; first=True; ln=(.5 if (i+(side>0))%2 else .85)
            while x<L-.02:
                w=ln if first else r.uniform(.5,1.02); first=False
                if L-x-w<.35: w=L-x
                cx=x+w/2; cz=z+h/2; keep=True
                if top and cz>top(cx)+r.uniform(-.22,.12): keep=False
                if hole and hole(cx,cz,w,h): keep=False
                if missing and r.random()<missing*(cz/H): keep=False
                if keep: B.append(((cx-L/2,side*(T/4+r.uniform(-.012,.018)),cz),(w-.022,T/2+.02,h-.02),None))
                x+=w
    if cren:
        for k in range(int(L/1.3)+1):
            x=-L/2+.35+k*1.3
            if x<L/2-.2:
                for q in range(2): B.append(((x,T/2-.17,H+.2+q*.38),(.66,.36,.37),None))
        for k in range(int(L/.8)): B.append(((-L/2+.4+k*.8,-.12,H-.0),(.78,T+.32,.13),None))
    return B
def ringarch(B,cx,z0,R,depth,n,th=.42,pointed=0,y=0,a0=0,a1=math.pi,skip=lambda a:False):
    for side in((-1,1) if pointed else (0,)):
        cc=cx+(-side*pointed if pointed else 0); 
        if pointed: # two arcs meeting at a point
            RR=R+pointed; am=math.acos(pointed/RR); rng=[(am*(i+.5)/n) for i in range(n)]; seg=am/n
        else: RR=R; rng=[a0+(a1-a0)*(i+.5)/n for i in range(n)]; seg=(a1-a0)/n
        for a in rng:
            if skip((a,side)): continue
            t=a if (side>=0) else math.pi-a; r=RR+th/2; p=(cc+math.cos(t)*r,y,z0+math.sin(t)*r); B.append((p,(th,depth,seg*r*.985),Euler((0,-t,0))))
def build(name,B,mt='stone',rough=.02,bev=.05,pieces=9,core=None,l1=True):
    A=Mesh(); C=Mesh(); 
    def g(b,k): return b[k] if len(b)>k else None
    for i,b in enumerate(B): block(A,b[0],b[1],b[2],g(b,3) or mt,0,rough,bev,i); block(C,b[0],b[1],b[2],g(b,3) or mt,1,seed=i)
    for q in core or []: block(A,q[0],q[1],None,'mortar',1); block(C,q[0],q[1],None,'mortar',1)
    a=A.obj(name); weld(a); L=[a]
    if l1: L.append(C.obj(name+'c',False))
    P.export(L,'ruin_'+name)
    if pieces and len(B)>=3: # debris: clusters of neighbouring stones, each recentred, plus their rest positions in the name order
        c=np.array([b[0] for b in B]); k=min(pieces,len(B)); rs=np.random.default_rng(4); ce=c[rs.choice(len(c),k,replace=False)]
        for _ in range(6): d=((c[:,None]-ce[None])**2).sum(2); l=d.argmin(1); ce=np.array([c[l==j].mean(0) if (l==j).any() else ce[j] for j in range(k)])
        obs=[]
        for j in range(k):
            if not (l==j).any(): continue
            Q=Mesh(); [block(Q,B[i][0],B[i][1],B[i][2],g(B[i],3) or mt,0,rough,bev,i) for i in np.where(l==j)[0]]; o=Q.obj(f'{name}_p{j}'); weld(o); mid=np.concatenate(Q.v); m=(mid.min(0)+mid.max(0))/2; o.data.transform(Matrix.Translation(-Vector(m))); o.location=m; obs.append(o)
        P.only(obs); bpy.ops.export_scene.fbx(filepath=f'{P.OUT}/debris_{name}.fbx',use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',colors_type='SRGB',path_mode='STRIP')
if __name__=='__main__':
    R=random.Random(9); nz=lambda x,s,a,b:a+(b-a)*(noise.noise(Vector((x*.55,s*3.1,0)))*.9+.5)
    L=4.0
    build('wall',wall(L,3.3,seed=1),core=[((0,0,1.6),(L-.1,.5,3.1))]); build('wall_b',wall(L,3.3,seed=2,missing=.03),core=[((0,0,1.5),(L-.1,.5,2.9))])
    build('wall_high',wall(L,6.4,T=1.3,seed=3,cren=True),core=[((0,0,3.1),(L-.1,.8,6.1))],pieces=14)
    for i,(a,b) in enumerate(((3.4,.7),(2.6,.5),(1.1,3.2))): build(f'broken_{i}',wall(L,3.3,seed=10+i,top=lambda x,a=a,b=b,i=i:a+(b-a)*x/L+noise.noise(Vector((x*1.3,i*7,0)))*.9),core=[((-L/4,0,min(a,3)*.33),(L*.45,.45,min(a,3)*.6)),((L/4,0,min(b,3)*.33),(L*.45,.45,max(.2,min(b,3)*.6)))])
    build('broken_high',wall(L,6.4,T=1.3,seed=21,top=lambda x:6.4-1.1*x+noise.noise(Vector((x*1.1,5,0)))*1.6),core=[((-.8,0,2.0),(2.2,.7,3.6)),((1.1,0,1.0),(1.6,.7,1.8))],pieces=14)
    def win(cx,cz,w,h): x=abs(cx-L/2); return x<.62+w*.28 and 1.15<cz<3.0 and (cz<2.3 or (x**2+(cz-2.3)**2)**.5<.75)
    B=wall(L,4.4,seed=31,hole=win); ringarch(B,0,2.3,.62,.95,7,.3); B.append(((0,0,1.08),(1.6,1.05,.18),None)); [B.append(((sx*.77,0,1.45+k*.42),(.3,.95,.41),None)) for sx in(-1,1) for k in range(3)]; build('window',B)
    def door(cx,cz,w,h): x=abs(cx-3); return x<1.35+w*.3 and (cz<2.7 or (x**2+(cz-2.7)**2)**.5<1.75)
    B=wall(6,6.4,T=1.3,seed=33,hole=door,cren=True); ringarch(B,0,2.7,1.35,1.5,11,.42); [B.append(((sx*1.58,0,.24+k*.45),(.46,1.5,.44),None)) for sx in(-1,1) for k in range(6)]; build('gate',B,pieces=16)
    def tower(H,Rr,seed,top=None):
        r=random.Random(seed); B=[]
        for i,z,h in courses(H):
            n=int(2*math.pi*Rr/.86); 
            for k in range(n):
                a=(k+(i%2)*.5+r.uniform(-.06,.06))*2*math.pi/n; x,y=math.cos(a)*Rr,math.sin(a)*Rr
                if y<0 and abs(x)<.85 and z<2.4: continue
                if (i%11 in(6,7,8)) and k%int(n/5)==0: continue
                if top and z>top(a)+r.uniform(-.3,.3): continue
                B.append(((x,y,z+h/2),(.95+r.uniform(-.03,.05),2*math.pi*Rr/n*1.015,h-.02),Euler((0,0,a))))
        return B
    build('tower',tower(13,3.6,41,lambda a:11.8+1.9*math.sin(a*1+.7)+1.1*math.sin(a*3)),pieces=30); build('tower_stub',tower(6,3.6,43,lambda a:3.6+2.1*math.sin(a+2)+.9*math.sin(a*4)),pieces=16)
    def col(H,brk=None):
        B=[((0,0,.16),(1.35,1.35,.32),None),((0,0,.42),(1.12,1.12,.24),None)]; z=.55; i=0
        while z<H: h=.62+.1*(i%3); [B.append(((0,0,z+h/2),(.84,.84,h-.012),Euler((0,0,q)))) for q in(0,math.pi/4)]; z+=h; i+=1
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
            for k in range(11): B.append(((sx*3.55+(.0),0,z+.24),(1.1 if k%2 else .98,1.15 if k%2 else 1.05,.47),None)); z+=.475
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
        r=random.Random(60+v); build(f'rubble_{v}',[((r.gauss(0,.8),r.gauss(0,.7),max(.08,.55*math.exp(-(q%9)*.3)*r.random()+.05)),(r.uniform(.3,.8),r.uniform(.25,.5),r.uniform(.2,.38)),Euler((r.uniform(-.6,.6),r.uniform(-.6,.6),r.uniform(0,3)))) for q in range(26)],pieces=0,rough=.03,bev=.06)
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
