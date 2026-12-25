# armour and clothing shaped on the rest pose of the hero body. Object names: piece__weights__material
import bpy,sys,os,math,json,random; sys.path.insert(0,os.path.abspath('Tools'))
import numpy as np, bmesh
from mathutils import Vector,Matrix,noise
from mathutils.bvhtree import BVHTree
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; OUT=os.path.abspath('Assets/Gloam/Art/Models/'); J=json.load(open('Tools/dl/rest/man.json')); P={k:Vector(v[:3]) for k,v in J.items()}
obj={}; cur=None
for l in open('Tools/dl/rest/man.obj'):
    if l[0]=='o': cur=l[2:].strip(); obj[cur]=([],[]); base=sum(len(v[0]) for v in obj.values())
    elif l[0]=='v': obj[cur][0].append(tuple(map(float,l.split()[1:])))
    elif l[0]=='f': obj[cur][1].append(tuple(int(x)-1-base for x in l.split()[1:]))
def bvh(names,flt=None):
    V=[];F=[]
    for n in names:
        v,f=obj[n]; b=len(V); V+=v; F+=[tuple(i+b for i in q) for q in f if not flt or all(flt(v[i]) for i in q)]
    return BVHTree.FromPolygons(V,F)
torso=bvh(['Man_Pullover_Mesh','Man_Pants_Mesh','Man_Body_Mesh'],lambda p:abs(p[0])<.185); legsL=bvh(['Man_Pants_Mesh','Man_Body_Mesh'],lambda p:p[0]>.004 and p[2]<.98); armL=bvh(['Man_Body_Mesh'],lambda p:p[0]>.17); headB=bvh(['Man_Head_Mesh','Man_Body_Mesh'],lambda p:p[2]>1.52 and abs(p[0])<.14)
for n in('Man_Eyes_Mesh','Man_Head_Mesh','Man_Shoes_Mesh','Man_Balaclava_Mesh'): v=np.array(obj[n][0]); print('@@',n,v.min(0).round(3),v.max(0).round(3))
MATS={}
def mat(n): MATS.setdefault(n,bpy.data.materials.get(n) or bpy.data.materials.new(n)); return MATS[n]
PC=[]
def finish(name,V,F,UV=None,thick=.004,sharp=38,mir=False,nz=.0,seed=0):
    V=np.asarray(V,'f8')
    if nz: V=V+np.array([noise.noise_vector(Vector(p*9+seed))*nz for p in V])
    for m in((1,-1) if mir else (1,)):
        W=V*np.array([m,1,1]); f=[q if m>0 else q[::-1] for q in F]; nm=name if m>0 else name.replace('Left','Right').replace('_l__','_r__'); me=bpy.data.meshes.new(nm); me.from_pydata(W.tolist(),[],f); ul=me.uv_layers.new(name='UVMap'); 
        U=UV if UV is not None else V[:,[0,2]]
        for l in me.loops: ul.data[l.index].uv=(U[l.vertex_index][0],U[l.vertex_index][1])
        me.materials.append(mat(name.split('__')[2])); o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); 
        for x in bpy.context.view_layer.objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active=o
        if thick: s=o.modifiers.new('s','SOLIDIFY'); s.thickness=thick; s.offset=-1; s.use_rim=True; bpy.ops.object.modifier_apply(modifier='s')
        bpy.ops.object.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(sharp)); PC.append(o)
def basis(A,B,front=Vector((0,-1,0))):
    k=(B-A).normalized(); s=front.cross(k); s=s.normalized() if s.length>1e-3 else Vector((1,0,0)); f=k.cross(s).normalized()*1; f=f if f.dot(front)>=0 else -f; return k,s,f
def shell(name,A,B,tree,n=48,m=24,off=lambda t,a:.02,a0=-math.pi,a1=math.pi,R=.45,sm=6,smz=3,rim=.004,thick=.004,mir=False,nz=.0008,keep=None,front=Vector((0,-1,0)),rad=None,ln=None,sharp=38,uvs=1.0,maxr=9):
    k,s,f=basis(A,B,front); full=abs(a1-a0-2*math.pi)<1e-3; G=np.zeros((m+1,n+(0 if full else 1))); N=G.shape[1]; An=[a0+(a1-a0)*j/n for j in range(N)]; L=(B-A).length
    for i in range(m+1):
        c=A+(B-A)*(i/m)
        for j,a in enumerate(An):
            d=f*math.cos(a)+s*math.sin(a)
            if rad: G[i,j]=rad(i/m,a); continue
            h=tree.ray_cast(c+d*R,-d,R); G[i,j]=(h[0]-c).length if h[0] else np.nan
    if not rad:
        g=np.nan_to_num(G,nan=np.nanmedian(G)); g=np.minimum(g,maxr)
        for _ in range(sm): g=np.maximum(g,(np.roll(g,1,1)+np.roll(g,-1,1))/2) if full else np.hstack([g[:,:1],np.maximum(g[:,1:-1],(g[:,2:]+g[:,:-2])/2),g[:,-1:]])
        for _ in range(smz): g=np.vstack([g[:1],(g[:-2]+2*g[1:-1]+g[2:])/4,g[-1:]])
        if full:
            for _ in range(3): g=(np.roll(g,1,1)+2*g+np.roll(g,-1,1))/4
        G=g
    V=[];UV=[];ok={}
    for i in range(m+1):
        t0=i/m
        for j,a in enumerate(An):
            t=t0*(ln(a) if ln else 1); c=A+(B-A)*t; r=G[i,j]+off(t,a)+(rim if i==0 or i==m else rim*.7 if i in(1,m-1) else 0); V.append(tuple(c+(f*math.cos(a)+s*math.sin(a))*r)); UV.append((a*.16*uvs,t*L*uvs)); ok[(i,j)]=keep is None or keep(t0,a)
    F=[]
    for i in range(m):
        for j in range(n):
            q=(j+1)%N
            if ok[(i,j)] and ok[(i,q)] and ok[(i+1,j)] and ok[(i+1,q)]: F.append((i*N+j,i*N+q,(i+1)*N+q,(i+1)*N+j))
    # wind faces outwards
    p=[Vector(V[x]) for x in F[0]]; nn=(p[1]-p[0]).cross(p[2]-p[0]); c=A+(B-A)*.5
    if nn.dot(p[0]-(A+k*((p[0]-A).dot(k))))<0: F=[q[::-1] for q in F]
    finish(name,V,F,UV,thick,sharp,mir,nz,len(name))
def cap(name,C,ax,r,th0,n=28,m=9,sx=1,sy=1,sz=1,ridge=0,thick=.004,mir=False,up=Vector((0,0,1)),flare=0,sharp=38,nz=.0008):
    ax=ax.normalized(); u=ax.cross(up).normalized(); w=u.cross(ax).normalized(); V=[tuple(C+ax*r*sz)];UV=[(0,0)];F=[]
    for i in range(1,m+1):
        t=th0*i/m; rr=r*(1+flare*max(0,(i/m-.7)/.3)**2)
        for j in range(n): a=2*math.pi*j/n; q=C+ax*math.cos(t)*rr*sz+(u*math.cos(a)*sx+w*math.sin(a)*sy)*math.sin(t)*rr; q=q+ax*ridge*math.exp(-(math.cos(a)*math.sin(t)/.12)**2); V.append(tuple(q)); UV.append((math.cos(a)*t*r,math.sin(a)*t*r))
    for j in range(n): F.append((0,1+j,1+(j+1)%n))
    for i in range(1,m):
        for j in range(n): F.append((1+(i-1)*n+j,1+i*n+j,1+i*n+(j+1)%n,1+(i-1)*n+(j+1)%n))
    p=[Vector(V[x]) for x in F[0]]; 
    if (p[1]-p[0]).cross(p[2]-p[0]).dot(ax)<0: F=[q[::-1] for q in F]
    finish(name,V,F,UV,thick,sharp,mir,nz,3)
def fit(name,src,flt,off,smooth=4,thick=0,mir=False,nz=0,tri=3000,uv=6):
    v,f=obj[src]; bm=bmesh.new(); vs=[bm.verts.new(p) for p in v]; bm.verts.ensure_lookup_table()
    for q in f:
        if all(flt(v[i]) for i in q):
            try: bm.faces.new([vs[i] for i in q])
            except ValueError: pass
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004); bmesh.ops.delete(bm,geom=[x for x in bm.verts if not x.link_faces],context='VERTS'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for _ in range(smooth): bmesh.ops.smooth_vert(bm,verts=[x for x in bm.verts if not x.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update(); sg=1
    c=sum((x.co for x in bm.verts),Vector())/len(bm.verts); s=sum((x.co-c).dot(x.normal) for x in bm.verts); sg=1 if s>0 else -1
    nn=[x.normal.copy() for x in bm.verts]
    for x,q in zip(bm.verts,nn): x.co+=q*sg*off
    bm.verts.index_update(); V=[tuple(x.co) for x in bm.verts]; F=[tuple(x.index for x in (q.verts if sg>0 else reversed(q.verts))) for q in bm.faces]; bm.free(); k=len(PC); finish(name,V,F,np.array(V)[:,[1,2]]*1.0+np.array(V)[:,[0]]*.7,thick,60,mir,nz)
    for o in PC[k:]:
        n=sum(len(p.vertices)-2 for p in o.data.polygons)
        if n>tri: m=o.modifiers.new('d','DECIMATE'); m.ratio=tri/n; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='d')
g=lambda x,c,w:math.exp(-((x-c)/w)**2); pi=math.pi; X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
# ---- torso
def cuo(t,a): fr=max(0,math.cos(a)); return .016+.030*fr*g(t,.62,.30)+.013*g(a,0,.10)*g(t,.55,.5)-.006*g(t,.05,.15)
shell('cuirass__skin__plate',Vector((0,.018,1.055)),Vector((0,.034,1.505)),torso,64,34,cuo,sm=14,smz=5,rim=.006)
shell('cuirband__skin__trim',Vector((0,.018,1.05)),Vector((0,.018,1.085)),torso,64,3,lambda t,a:cuo(0,a)+.006,sm=14,rim=.002)
shell('gorget__UpperChest*.6+Head*.0+Neck*.4__plate',Vector((0,.030,1.485)),Vector((0,.022,1.60)),headB,44,8,lambda t,a:.026+.055*(1-t)**2.2,sm=8,rim=.004,maxr=.10)
shell('mailshirt__skin__mail',Vector((0,.018,.93)),Vector((0,.034,1.51)),torso,56,26,lambda t,a:.009,sm=10,rim=0,thick=0,nz=.002)
for i in range(3): shell(f'fauld{i}__Hips*.55+Spine*.45__plate' if i==0 else f'fauld{i}__Hips__plate',Vector((0,.012,1.075-i*.052)),Vector((0,.012,1.005-i*.052)),torso,60,5,lambda t,a,i=i:.030+.012*i-.010*t,sm=18,rim=.004)
for sx in(1,): shell('tasset_l__LeftUpperLeg*.6+Hips*.4__plate',P['LeftUpperLeg']+Vector((0.012,0,-.015)),P['LeftUpperLeg']+Vector((.035,0,-.26)),legsL,18,12,lambda t,a:.045+.012*t+.010*g(a,.15,.25),a0=-.75,a1=1.25,sm=8,rim=.004,mir=True,keep=lambda t,a:abs((a-.25)/1.0)<1.02-.55*max(0,(t-.72)/.28)**2)
shell('belt__Hips*.5+Spine*.5__leather',Vector((0,.012,1.045)),Vector((0,.012,1.088)),torso,56,3,lambda t,a:.036,sm=16,rim=.002)
shell('beltcloth__Hips*.5+Spine*.5__leather',Vector((0,.012,1.035)),Vector((0,.012,1.095)),torso,56,3,lambda t,a:.018,sm=16,rim=.002)
# ---- cloth
def folds(t,a,k=11,am=.028,s=0): return am*t*(math.sin(a*k+s+2*math.sin(a*2+s))*.6+math.sin(a*(k*2+1)+1.3+s)*.25)
def ragged(s,d): return lambda a:1-d*(.5+.5*noise.noise(Vector((math.cos(a)*3.3,math.sin(a)*3.3,s))))-d*1.1*abs(noise.noise(Vector((a*5.3,s,1))))**1.3-d*.35*abs(noise.noise(Vector((a*17,s,4))))
def tear(t,a,s,d=.18): return t<1-d*(.5+.5*noise.noise(Vector((math.cos(a)*3.3,math.sin(a)*3.3,s))))-d*.6*abs(noise.noise(Vector((a*7,s,1))))
shell('surcoat__skirt__cloth',Vector((0,.012,1.07)),Vector((0,.02,.50)),torso,96,34,lambda t,a:.022+.115*t**1.1+folds(t,a),sm=20,smz=8,rim=0,thick=.0035,nz=.003,ln=ragged(2,.16),keep=lambda t,a:not(t>.25 and abs(a)<.05+.05*t),rad=lambda t,a:.165+.018*abs(math.sin(a)),sharp=70)
shell('ragskirt__skirt__rag',Vector((0,.012,1.06)),Vector((0,.02,.36)),torso,84,34,lambda t,a:.016+.10*t+folds(t,a,9,.034,3),rim=0,thick=.003,nz=.005,ln=ragged(5,.62),rad=lambda t,a:.158+.02*abs(math.sin(a)),sharp=70)
shell('robe__skirt__robe',Vector((0,.012,1.09)),Vector((0,.03,.03)),torso,96,44,lambda t,a:.018+.17*t**1.2+folds(t,a,10,.045,1),rim=0,thick=.0035,nz=.003,ln=ragged(8,.09),rad=lambda t,a:.158+.02*abs(math.sin(a)),sharp=70)
shell('tunic__skin__cloth',Vector((0,.018,.96)),Vector((0,.034,1.53)),torso,60,28,lambda t,a:.013+.004*math.sin(a*9+t*7)*(1-t),sm=8,rim=0,thick=0,nz=.004)
fit('sleeve_l__skin__cloth','Man_Body_Mesh',lambda p:.145<p[0]<.70 and p[2]>1.2,.012,8,mir=True,nz=.004,tri=2600); fit('ragtop__skin__rag','Man_Body_Mesh',lambda p:p[2]>.98 and p[2]<1.545 and abs(p[0])<.36 and noise.noise(Vector(p)*7)<.33,.012,6,nz=.005,tri=6000)
shell('tabard__skin__tabard',Vector((0,.018,1.06)),Vector((0,.034,1.49)),torso,28,26,lambda t,a:cuo(t,a)+.010,a0=-.62,a1=.62,sm=10,rim=0,thick=.002); shell('tabardlow__skirt__tabard',Vector((0,.012,1.08)),Vector((0,.0,.52)),torso,22,26,lambda t,a:.075+.05*t+folds(t,a,9,.012),a0=-.52,a1=.52,rim=0,thick=.002,rad=lambda t,a:.165,ln=ragged(4,.14),sharp=70)
# ---- arms
ua,la,ha=P['LeftUpperArm'],P['LeftLowerArm'],P['LeftHand']; ad=(la-ua).normalized(); fd=(ha-la).normalized()
for i in range(4): cap(f'pauldron{i}_l__LeftUpperArm*{.45+.14*i:.2f}+LeftShoulder*{.55-.14*i:.2f}__plate',ua+ad*(-.012+.042*i)+Z*(.004-.004*i),(Z*.92+ad*.55-Y*.0) if i==0 else (Z*.75+ad*.85),.122-.008*i,1.35 if i==0 else 1.28,30,10,sx=1.05,sz=.92,flare=.10,mir=True)
cap('pauldrim_l__LeftUpperArm*.45+LeftShoulder*.55__trim',ua+ad*-.012+Z*.004,Z*.92+ad*.55,.1255,.42,24,5,sx=1.05,sz=.92,mir=True)
shell('rerebrace_l__LeftUpperArm__plate',ua+ad*.10,ua+ad*.262,armL,30,8,lambda t,a:.011,sm=6,mir=True,front=Z)
cap('couter_l__LeftLowerArm*.5+LeftUpperArm*.5__plate',la+Y*.012,Y*1.0-Z*.12,.070,1.25,26,8,sx=1,sy=1,sz=.95,ridge=.012,mir=True,up=Z); shell('vambrace_l__LeftLowerArm__plate',la+fd*.045,ha-fd*.012,armL,30,14,lambda t,a:.011+.010*(1-t)**3+.006*g(a,0,.3),sm=6,mir=True,front=Z); shell('bracer_l__LeftLowerArm__leather',la+fd*.07,ha-fd*.02,armL,28,10,lambda t,a:.008,sm=5,mir=True,front=Z,rim=.002)
shell('cuff_l__LeftHand*.35+LeftLowerArm*.65__plate',ha-fd*.075,ha+fd*.02,armL,28,7,lambda t,a:.034-.022*t,sm=8,mir=True,front=Z); fit('glove_l__skin__leather','Man_Body_Mesh',lambda p:p[0]>.715,.0032,1,mir=True,tri=4200); fit('gaunt_l__skin__plate','Man_Body_Mesh',lambda p:.75<p[0]<.90 and p[2]>1.415 and p[1]>.045,.009,3,thick=.002,mir=True,tri=1500)
# ---- legs
ul,ll,ft=P['LeftUpperLeg'],P['LeftLowerLeg'],P['LeftFoot']; td=(ll-ul).normalized(); sd=(ft-ll).normalized()
shell('cuisse_l__LeftUpperLeg__plate',ul+td*.17,ll-td*.045,legsL,32,14,lambda t,a:.013+.008*g(a,0,.25),sm=8,mir=True); cap('poleyn_l__LeftLowerLeg*.5+LeftUpperLeg*.5__plate',ll+Y*.006,-Y+Z*.05,.083,1.22,26,8,sz=1.05,ridge=.014,mir=True); cap('poleynfan_l__LeftLowerLeg*.5+LeftUpperLeg*.5__plate',ll+X*.030+Y*.01,X*.9-Y*.5,.072,.95,22,6,sz=.95,mir=True)
shell('greave_l__LeftLowerLeg__plate',ll+sd*.055,ft+sd*-.01,legsL,32,18,lambda t,a:.012+.012*g(a,0,.22)+.006*g(t,.3,.3),sm=8,mir=True,maxr=.10); shell('legwrap_l__LeftLowerLeg__rag',ll+sd*.06,ft+sd*.0,legsL,28,22,lambda t,a:.009+.005*abs(math.sin(t*34+a)),sm=4,smz=1,mir=True,maxr=.10,rim=0,thick=.002,nz=.003)
fit('sabaton_l__skin__plate','Man_Shoes_Mesh',lambda p:p[0]>0 and p[2]>.012 and p[2]<.135 and p[1]<.10,.006,3,thick=.002,mir=True,tri=2200)
# ---- heads. eye line is measured from the mesh
ev=np.array(obj['Man_Eyes_Mesh'][0]); ez=float(ev[:,2].mean()); hv=np.array(obj['Man_Head_Mesh'][0]); top=float(hv[:,2].max()); hc=Vector((0,.012,ez-.01)); print('@@ eye',ez,'top',top)
def sup(rx,ry,rzu,rzd,p=2.0): # head-shaped radius in (elevation, azimuth) with separate up/down extents
    def f(v,a): d=Vector((math.sin(a)*math.cos(v),-math.cos(a)*math.cos(v),math.sin(v))); rz=rzu if d.z>0 else rzd; return 1/((abs(d.x)/rx)**p+(abs(d.y)/ry)**p+(abs(d.z)/rz)**p)**(1/p),d
    return f
def dome(name,fn,v0,v1,n=56,m=22,add=lambda v,a:0,keep=None,c=hc,thick=.004,rim=.003,sharp=38,nz=.0008,a0=-pi,a1=pi):
    V=[];UV=[];F=[];ok={}; full=abs(a1-a0-2*pi)<1e-3; N=n if full else n+1
    for i in range(m+1):
        v=v0+(v1-v0)*i/m
        for j in range(N): a=a0+(a1-a0)*j/n; r,d=fn(v,a); r+=add(v,a)+(rim if i<2 else 0); V.append(tuple(c+d*r)); UV.append((a*.13,v*.15)); ok[(i,j)]=keep is None or keep(v,a)
    for i in range(m):
        for j in range(n):
            q=(j+1)%N
            if ok[(i,j)] and ok[(i,q)] and ok[(i+1,j)] and ok[(i+1,q)]: F.append((i*N+j,i*N+q,(i+1)*N+q,(i+1)*N+j))
    finish(name,V,F,UV,thick,sharp,False,nz)
# sallet: skull with a tail, moving-visor look with an eye slit
S=sup(.108,.135,.150,.15,2.2); dome('sallet__Head__plate',S,.13,pi/2-.001,add=lambda v,a:.010*g(a,0,.06)+.010*g(abs(a),pi,.06)+.05*max(0,-math.cos(a))**2*max(0,1-(v-.13)/.45)**2)
dome('sallettail__Head__plate',S,-.42,.16,m=9,a0=1.35,a1=2*pi-1.35,n=40,add=lambda v,a:-.004+.040*max(0,-math.cos(a))*max(0,-v+.16)/.58+.01)
dome('visor__Head__plate',S,-.86,-.035,m=16,a0=-1.55,a1=1.55,n=44,add=lambda v,a:.014+.030*g(a,0,.35)*g(v,-.30,.30)+.012*g(a,0,.05)); dome('visorbrow__Head__plate',S,.035,.36,m=7,a0=-1.55,a1=1.55,n=44,add=lambda v,a:.014+.010*g(a,0,.07)); dome('visorhole__Head__black',S,-.10,.10,m=3,a0=-1.4,a1=1.4,n=30,add=lambda v,a:.002,thick=0,rim=0)
# great helm
T=sup(.112,.140,.148,.24,5.5); dome('greathelm__Head__plate',T,.075,pi/2-.001,m=18,add=lambda v,a:.006); dome('greatlow__Head__plate',T,-1.10,-.012,m=16,add=lambda v,a:.008+.014*g(a,0,.12)); dome('greathole__Head__black',T,-.06,.11,m=3,add=lambda v,a:-.004,thick=0,rim=0); dome('greatband__Head__trim',T,.07,.125,m=2,add=lambda v,a:.011,rim=0); dome('greatnasal__Head__trim',T,-1.0,.9,m=22,a0=-.085,a1=.085,n=4,add=lambda v,a:.020+.006*g(a,0,.05),rim=0)
# barbute-like helm with a T opening, for the player
B_=sup(.106,.133,.150,.26,2.4); dome('barbute__Head__plate',B_,-1.02,pi/2-.001,n=96,m=54,add=lambda v,a:.010+.012*g(a,0,.05)*(1 if v>.2 else 0)+.012*g(abs(a),pi,.06)+.012*max(0,-math.cos(a))*max(0,-v-.55),keep=lambda v,a:not((-.17<v<.12 and .06<abs(a)<.80-(max(0,.03-v))*1.6) or (v<=-.02 and abs(a)<.11+.10*max(0,-v-.35)))); dome('barbutetrim__Head__trim',B_,.13,.175,n=60,m=2,add=lambda v,a:.0145,rim=0); dome('facedark__Head__black',B_,-.95,.2,m=8,a0=-1.0,a1=1.0,n=24,add=lambda v,a:-.012,thick=0,rim=0)
pl=[]; 
def ring(name,r0,z,h,n,k,mt='trim',tilt=.012):
    V=[];F=[];q=96
    for i in range(q):
        a=2*pi*i/q; sp=max(0,1-abs(((a*k/(2*pi))%1)-.5)*3.0)**1.1; hh=h*(.32+.95*sp*(1.35 if (int(a*k/(2*pi))%2==0) else .8))
        for zz,rr in((0,0),(hh*.5,.004),(hh,tilt)): rx,ry=r0; V.append((math.sin(a)*(rx+rr),hc.y-math.cos(a)*(ry+rr),z+zz))
    for i in range(q):
        for j in range(2): b=(i+1)%q; F.append((i*3+j,b*3+j,b*3+j+1,i*3+j+1))
    finish(name,V,F,np.array([(v[0]*1.0,v[2]) for v in V]),.005,50)
ring('crown__Head__trim',(.122,.152),ez+.050,.16,k=9,n=0)
def hoodr(t,a): return .118+.035*max(0,-math.cos(a))+.0*t
# hood: cowl over the shoulders, open face, soft peak behind
HV=sup(.128,.158,.165,.30,2.1); dome('hood__Head*.75+Neck*.25__hood',HV,-1.02,pi/2-.001,n=72,m=40,add=lambda v,a:.004+.030*max(0,-math.cos(a))**2*max(0,1-abs(v-.75))+.010*math.sin(a*7+v*5)*max(0,-v)+.02*g(a,0,.6)*g(v,.6,.3),keep=lambda v,a:not(abs(a)<.62-.35*max(0,-v-.45)-.45*max(0,v-.30) and -.98<v<.62),thick=.004,rim=0,sharp=80,nz=.003); shell('cowl__UpperChest*.8+Neck*.2__hood',Vector((0,.034,1.37)),Vector((0,.022,1.60)),torso,64,14,lambda t,a:.075*(1-t)+.03+folds(1-t,a,8,.02),rad=lambda t,a:.105+(.080+.09*abs(math.sin(a)))*(1-t)**.8,rim=0,thick=.004,nz=.004,sharp=80)
dome('hoodface__Head__black',HV,-.9,.6,m=8,a0=-.8,a1=.8,n=20,add=lambda v,a:-.055,thick=0,rim=0); fit('wrap__skin__rag','Man_Cloth_Face_Mesh',lambda p:True,.004,1,tri=1600)
# fur mantle made of tufts
r=random.Random(2); V=[];F=[];U=[]
for i in range(1500):
    a=r.uniform(-pi,pi); t=r.random(); rx=.105+.125*t; ry=.10+.075*t; z=1.565-.115*t**1.6-.012*abs(math.sin(a)); c=Vector((math.sin(a)*rx*(1+.12*abs(math.sin(a))),.03-math.cos(a)*ry,z)); o=Vector((math.sin(a),-math.cos(a),.25)).normalized(); d=(o*.55-Z*.75+Vector((r.uniform(-.5,.5),r.uniform(-.5,.5),r.uniform(-.2,.2)))).normalized(); s=d.cross(o).normalized(); l=r.uniform(.045,.10); w=r.uniform(.007,.014); b=len(V); u=r.random()*3
    for k,(q,ww) in enumerate(((0,1),(.45,.85),(1,.05))): m=c+d*l*q-Z*.02*q*q; V+=[tuple(m-s*w*ww+o*.004),tuple(m+s*w*ww+o*.004)]; U+=[(u,q*.3),(u+.05,q*.3)]
    F+=[(b,b+1,b+3,b+2),(b+2,b+3,b+5,b+4)]
finish('mantle__UpperChest*.7+Neck*.3__fur',V,F,np.array(U),0,180); shell('mantlebase__UpperChest*.7+Neck*.3__fur',Vector((0,.034,1.44)),Vector((0,.024,1.585)),torso,48,8,lambda t,a:0,rad=lambda t,a:.095+(.10+.05*abs(math.sin(a)))*(1-t),rim=0,thick=.006,nz=.006)
# cloak: flat fall behind the shoulders, simulated in the engine
V=[];F=[];U=[]; n,m=30,40
for i in range(m+1):
    t=i/m
    for j in range(n+1):
        a=(j/n-.5)*2; t=i/m*(ragged(13,.13)(a*2.6)); w=.215+.20*t; x=a*w; back=.135+.055*(1-a*a)-(.10*abs(a)**2.4)*(1-t*.6)+.06*t+.17*min(1,max(0,(t-.12)/.4))**1.3; y=.02+back+.012*math.sin(a*13)*t; z=1.525-.018*a*a*(1-t)-t*1.33; V.append((x,y,z)); U.append((a*.45,t*1.35))
for i in range(m):
    for j in range(n):
        if True: b=i*(n+1)+j; F.append((b,b+1,b+n+2,b+n+1)[::-1])
finish('cloak__cloak__cloak',V,F,np.array(U),0,180)
def exp(l,name):
    for x in bpy.context.view_layer.objects: x.select_set(x in l)
    bpy.context.view_layer.objects.active=l[0]; bpy.ops.export_scene.fbx(filepath=f'{OUT}/{name}.fbx',use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='OFF',path_mode='STRIP')
exp(PC,'armor'); print('@@',len(PC),sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in PC),'tris'); [print('@@',o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in PC if '_r__' not in o.name]
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Tools/dl/armor.blend')); print('@@ DONE')
