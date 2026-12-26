import bpy,sys,os,math,random; sys.path.insert(0,os.path.abspath('Tools'))
import bl_props as PP, bmesh
from mathutils import Vector,noise,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
KEEP=[]
def mat(n): return bpy.data.materials.get(n) or bpy.data.materials.new(n)
def obj(bm,mt,smooth=True,uv=None,bev=0):
    me=bpy.data.meshes.new('t'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.materials.append(mat(mt)); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); o=bpy.data.objects.new('t',me); sc.collection.objects.link(o)
    if bev:
        m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=.5; m.harden_normals=True; bpy.context.view_layer.objects.active=o; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    me=o.data; u=me.uv_layers.new(name='UVMap') if not me.uv_layers else me.uv_layers[0]
    for f in me.polygons:
        n=f.normal; ax=max(range(3),key=lambda i:abs(n[i]))
        for li in f.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co; u.data[li].uv=uv(c) if uv else ((c.y,c.z) if ax==0 else (c.x,c.z) if ax==1 else (c.x,c.y))
    return o
def lathe(prof,mt,n=16,wob=0,bev=0,sm=True):
    bm=bmesh.new(); R=[[bm.verts.new((r*math.cos(a)*(1+wob*noise.noise(Vector((a,z*7,1)))),r*math.sin(a)*(1+wob*noise.noise(Vector((a,z*7,5)))),z)) for a in [2*math.pi*k/n for k in range(n)]] for r,z in prof]
    for i in range(len(R)-1):
        for k in range(n): bm.faces.new((R[i][k],R[i][(k+1)%n],R[i+1][(k+1)%n],R[i+1][k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); return obj(bm,mt,sm,lambda c:(math.atan2(c.y,c.x)/6.283*.16,c.z),bev)
def wrap(z0,z1,r,mt,turns,th=.0032):   # leather cord wound on a shaft
    bm=bmesh.new(); N=turns*18; R=[]
    for i in range(N+1):
        t=i/N; a=t*turns*2*math.pi; c=Vector((math.cos(a)*r,math.sin(a)*r,z0+(z1-z0)*t)); d=Vector((math.cos(a),math.sin(a),0)); R.append([bm.verts.new(c+d*(th*math.cos(q))+Vector((0,0,(z1-z0)/turns*.52*math.sin(q)))) for q in [2*math.pi*k/6 for k in range(6)]])
    for i in range(N):
        for k in range(6): bm.faces.new((R[i][k],R[i][(k+1)%6],R[i+1][(k+1)%6],R[i+1][k]))
    return obj(bm,mt,True,lambda c:(math.atan2(c.y,c.x)*.05,c.z))
def blade(prof,mt,ridge,z0,fl=0):   # diamond section: prof = (half width, z)
    bm=bmesh.new(); R=[]
    for w,z in prof: k=ridge*(1 if w>.004 else .25)*(1-.55*(z/prof[-1][1])); R.append([bm.verts.new(p) for p in((0,w,z0+z),(k,w*.32,z0+z),(k*1.12,0,z0+z),(k,-w*.32,z0+z),(0,-w,z0+z),(-k,-w*.32,z0+z),(-k*1.12,0,z0+z),(-k,w*.32,z0+z))])
    for i in range(len(R)-1):
        for k in range(8): bm.faces.new((R[i][k],R[i][(k+1)%8],R[i+1][(k+1)%8],R[i+1][k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); return obj(bm,mt,False)
def box(c,s,mt,bev=.004,tw=0,taper=1,sub=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: f=taper if v.co.y>0 else 1; v.co=Vector((v.co.x*s[0]*f,v.co.y*s[1],v.co.z*s[2]*f))+Vector(c)
    return obj(bm,mt,True,None,bev)
def out(L,name):
    o=PP.join(L); o.name=o.data.name=name; PP.only([o]); bpy.ops.export_scene.fbx(filepath=os.path.abspath('Assets/Gloam/Art/Models/%s.fbx'%name),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='FACE',path_mode='STRIP'); print('@@',name,PP.tris(o),[m.name for m in o.data.materials]); KEEP.append((name,o.data)); bpy.data.objects.remove(o); bpy.context.view_layer.update()

# ---- eight more arms, made for this game. Z runs up the weapon, +Y is the side that cuts
def sweep(P,sec,mt,smooth=False,cap=True):   # P: list of (y,z); sec(t)->[(x,n)] closed ring; n points to the edge side of the path
    bm=bmesh.new(); N=len(P); R=[]
    for i,(y,z) in enumerate(P):
        a=Vector((0,)+P[max(0,i-1)]); b=Vector((0,)+P[min(N-1,i+1)]); t=(b-a).normalized(); n=Vector((0,t.z,-t.y)); c=Vector((0,y,z)); R.append([bm.verts.new(c+Vector((x,0,0))+n*q) for x,q in sec(i/(N-1))])
    K=len(R[0])
    for i in range(N-1):
        for k in range(K): bm.faces.new((R[i][k],R[i][(k+1)%K],R[i+1][(k+1)%K],R[i+1][k]))
    if cap: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    return obj(bm,mt,smooth)
def edge1(w,th,bev=.36,sp=.5):   # single edge: spine at -w*sp, edge at w*(1-sp)
    return lambda t:[(0,w(t)*(1-sp)),(th(t)*.5,w(t)*(1-sp-bev)),(th(t)*.5,-w(t)*(sp-.06)),(0,-w(t)*sp),(-th(t)*.5,-w(t)*(sp-.06)),(-th(t)*.5,w(t)*(1-sp-bev))]
def tube(P3,r,mt,n=8):   # a rod along any path
    bm=bmesh.new(); R=[]; N=len(P3); P3=[Vector(p) for p in P3]; u=None
    for i,p in enumerate(P3):
        t=(P3[min(N-1,i+1)]-P3[max(0,i-1)]).normalized(); u=(u-t*u.dot(t)).normalized() if u else t.orthogonal().normalized(); v=t.cross(u); q=r(i/(N-1)) if callable(r) else r; R.append([bm.verts.new(p+(u*math.cos(a)+v*math.sin(a))*q) for a in [2*math.pi*k/n for k in range(n)]])
    for i in range(N-1):
        for k in range(n): bm.faces.new((R[i][k],R[i][(k+1)%n],R[i+1][(k+1)%n],R[i+1][k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); return obj(bm,mt,True)
def cross_wrap(z0,z1,rx,ry,mt,turns,under):   # two cords wound against each other over ray skin
    L=[]
    bm=bmesh.new(); n=20; R=[[bm.verts.new((rx*math.cos(a),ry*math.sin(a),z)) for a in [2*math.pi*k/n for k in range(n)]] for z in(z0,z1)]
    for k in range(n): bm.faces.new((R[0][k],R[0][(k+1)%n],R[1][(k+1)%n],R[1][k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[1]); L.append(obj(bm,under,True))
    for s in(-1,1):
        P3=[]; N=turns*20
        for i in range(N+1): a=s*i/20*2*math.pi+(0 if s>0 else math.pi); k=1.05+.06*math.cos(a*2); P3.append((math.cos(a)*rx*k,math.sin(a)*ry*k,z0+(z1-z0)*i/N))
        L.append(tube(P3,.0042,mt,6))
    return L
def arc(cy,cz,r,a0,a1,n): return [(cy+r*math.cos(a0+(a1-a0)*i/(n-1)),cz+r*math.sin(a0+(a1-a0)*i/(n-1))) for i in range(n)]
def ring(c,ax,R,r,mt,n=20): 
    ax=Vector(ax).normalized(); u=ax.orthogonal().normalized(); v=ax.cross(u); return tube([Vector(c)+(u*math.cos(a)+v*math.sin(a))*R for a in [2*math.pi*k/n for k in range(n+1)]],r,mt,8)
WANT=[a for a in sys.argv[sys.argv.index('--')+1:] if a[0]!='-'] if '--' in sys.argv else []
def on(n): return not WANT or n in WANT
if on('moon'):   # Moonless Edge: a long curved blade, black cord over pale skin
    Z0=.30; P=[(-.085*((i/30)**1.7),Z0+.84*i/30) for i in range(31)]
    w=lambda t:(.033-.008*t)*(1 if t<.93 else max(.02,1-((t-.93)/.07)**1.6)); th=lambda t:.0074-.003*t
    L=[sweep(P,edge1(w,th,.30,.5),'steel')]
    for s in(-1,1): L.append(sweep([(y-.004,z) for y,z in P[2:25]],lambda t,s=s:[(s*(.0036-.0010*t),.0035),(s*(.0041-.0010*t),0),(s*(.0036-.0010*t),-.0035)],'dark'))
    L+=[box((0,-.001,Z0+.002),(.012,.036,.030),'gold',.0015)]
    bm=bmesh.new(); n=40; R=[]
    for x,k in((-.0035,1),(.0035,1)): R.append([bm.verts.new(((.036+.003*math.cos(4*a))*math.cos(a)*k,(.040+.003*math.cos(4*a))*math.sin(a)*k,Z0-.016+x)) for a in [2*math.pi*j/n for j in range(n)]])
    for k in range(n): bm.faces.new((R[0][k],R[0][(k+1)%n],R[1][(k+1)%n],R[1][k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[1]); L.append(obj(bm,'dark',True,None,.0012)); L.append(ring((0,0,Z0-.016),(0,0,1),.0385,.0032,'gold',36))
    L+=cross_wrap(.035,Z0-.022,.0125,.0175,'cord',9,'bone'); L+=[box((0,0,.022),(.030,.041,.030),'dark',.006),box((0,0,Z0-.025),(.028,.038,.010),'gold',.002)]
    for s in(-1,1): L.append(box((s*.0135,.002,.15),(.005,.008,.045),'gold',.002))
    L.append(tube([(.004,-.018,.02),(.02,-.03,-.01),(.012,-.035,-.06),(.022,-.03,-.11)],.0028,'red',6)); L.append(tube([(.004,-.018,.02),(-.012,-.032,-.02),(-.004,-.04,-.07),(-.012,-.033,-.10)],.0028,'red',6)); out(L,'moon')
if on('scythe'):   # Harvest of Wicks
    sn=[(.045*math.sin(i/24*math.pi*1.5)*(.4+.6*i/24),1.72*i/24) for i in range(25)]
    L=[tube([(0,y,z) for y,z in sn],lambda t:.0165+.0015*math.sin(t*40),'wood',12)]
    L+=[wrap(.36,.62,.0185,'leather',28)]; L[-1].data.transform(Matrix.Translation((0,.024,0))); L+=[wrap(.86,1.06,.0185,'leather',22)]; L[-1].data.transform(Matrix.Translation((0,.006,0)))
    top=sn[-1]; tz=top[1]; ty=top[0]
    L+=[lathe([(.022,tz-.14),(.024,tz-.13),(.022,tz-.02),(.028,tz),(.026,tz+.03),(.012,tz+.05),(.002,tz+.10)],'dark',10)]; L[-1].data.transform(Matrix.Translation((0,ty,0)))
    P=[]; n=30
    for i in range(n+1): t=i/n; P.append((ty+.01+.86*t,tz-.03+.11*math.sin(t*math.pi*.62)-.46*t**2.1))
    w=lambda t:.105*(1-t)**.62*(1+.10*math.exp(-((t-.12)/.1)**2))+.002; th=lambda t:.011*(1-.7*t)
    L.append(sweep(P,edge1(w,th,.42,.32),'steel')); L.append(sweep([(y,z+.028*(1-i/n)**.6) for i,(y,z) in enumerate(P[:-3])],lambda t:[(.0085*(1-.6*t),.006),(.0085*(1-.6*t),-.006),(-.0085*(1-.6*t),-.006),(-.0085*(1-.6*t),.006)],'dark'))
    for k in range(5): t=.10+k*.13; i=int(t*n); y,z=P[i]; L.append(sweep([(y-.02,z+.045*(1-t)),(y+.01,z+.085*(1-t)+.012),(y+.045,z+.10*(1-t)+.03)],lambda u:[(.004*(1-u)+.0005,.010*(1-u)+.0005),(-.004*(1-u)-.0005,.010*(1-u)+.0005),(0,-.010*(1-u)-.0005)],'dark'))
    for k in range(3): L.append(ring((0,ty+.004,tz-.12+k*.045),(0,0,1),.0245,.0038,'gold'))
    L.append(lathe([(.004,-.09),(.016,-.05),(.021,-.01),(.019,.05)],'dark',10)); random.seed(8)
    for k in range(4): a=k*1.7; L.append(tube([(.02*math.cos(a),ty+.02*math.sin(a),tz-.10),(.045*math.cos(a+.4),ty+.045*math.sin(a+.4),tz-.18),(.035*math.cos(a+.9),ty+.04*math.sin(a+.9),tz-.27-.04*k)],lambda t:.004*(1-t)+.0012,'red',5))
    out(L,'scythe')
if on('halberd'):   # Gatewarden
    L=[lathe([(.0165+.0012*math.sin(i*.41),i*.05) for i in range(39)],'wood',10,.06),lathe([(.005,-.11),(.012,-.07),(.021,-.02),(.021,.05),(.017,.06)],'steel',8,0,0,False),wrap(.66,.94,.0185,'leather',30)]
    for s in(-1,1): L.append(box((s*.0195,0,1.62),(.005,.020,.52),'dark',.0015)); [L.append(box((s*.0225,0,1.42+k*.11),(.005,.008,.008),'gold',.002)) for k in range(4)]
    hz=1.93; bm=bmesh.new(); # the axe: a crescent with a pierced heart
    outl=[(.020,-.075),(.075,-.085),(.135,-.165),(.175,-.215),(.232,-.10),(.246,0),(.232,.11),(.180,.215),(.130,.140),(.075,.070),(.020,.060)]
    def plate(outl,hz,th,edgef,mt):
        bm=bmesh.new(); c=Vector((0,sum(p[0] for p in outl)/len(outl),hz)); n=len(outl); rows=[]
        for x in(1,-1): rows.append([bm.verts.new((x*th*(.12 if edgef(y) else 1),y,hz+z)) for y,z in outl]); rows.append([bm.verts.new((x*th*1.25,c.y+(y-c.y)*.62,hz+z*.62)) for y,z in outl])
        a,ai,b,bi=rows
        for k in range(n): q=(k+1)%n; bm.faces.new((a[k],a[q],ai[q],ai[k])); bm.faces.new((b[q],b[k],bi[k],bi[q])); bm.faces.new((a[q],a[k],b[k],b[q]))
        bm.faces.new(ai); bm.faces.new(bi[::-1]); return obj(bm,mt,False)
    L.append(plate(outl,hz,.0085,lambda y:y>.17,'steel'))
    q=blade([(.030,0),(.026,.04),(.018,.10),(.009,.16),(.001,.21)],'steel',.011,0); q.data.transform(Matrix.Translation((0,-.012,hz-.01))@Matrix.Rotation(math.pi/2+.28,4,'X')); L.append(q)
    L+=[box((0,0,hz-.005),(.044,.050,.155),'dark',.006),lathe([(.024,hz+.07),(.028,hz+.08),(.026,hz+.10),(.016,hz+.12)],'gold',12)]
    L.append(blade([(.010,0),(.020,.04),(.026,.09),(.022,.18),(.013,.29),(.0008,.40)],'steel',.0095,hz+.10))
    for s in(-1,1): L.append(ring((s*.024,0,hz),(1,0,0),.020,.004,'gold',18))
    for k in range(6): a=k*1.05; L.append(tube([(.02*math.cos(a),.02*math.sin(a),1.36),(.042*math.cos(a+.3),.042*math.sin(a+.3),1.30),(.034*math.cos(a+.5),.034*math.sin(a+.5),1.19-.02*(k%3))],lambda t:.0055*(1-t)+.0014,'red',5))
    L.append(ring((0,0,1.36),(0,0,1),.021,.005,'gold')); out(L,'halberd')
if on('twin'):   # the Sisters: one of the pair
    P=[(.030*math.sin(i/20*math.pi*.9)-.055*(i/20)**2,.145+.47*i/20) for i in range(21)]; w=lambda t:(.040+.012*math.sin(t*math.pi))*(1 if t<.72 else max(.02,1-((t-.72)/.28)**1.7)); th=lambda t:.0088-.004*t
    L=[sweep(P,edge1(w,th,.34,.45),'steel')]
    for s in(-1,1): L.append(sweep([(y-.004,z) for y,z in P[1:14]],lambda t,s=s:[(s*(.0044-.001*t),.0045*(1-t)+.001),(s*(.0050-.001*t),0),(s*(.0044-.001*t),-.0045*(1-t)-.001)],'dark'))
    L+=cross_wrap(.012,.118,.0125,.0160,'cord',6,'red'); L+=[box((0,0,.132),(.026,.075,.014),'gold',.004),lathe([(.004,-.03),(.017,-.018),(.019,-.004),(.014,.012)],'gold',10)]
    L.append(tube([(0,.032,.132),(0,.056,.118),(0,.064,.07),(0,.052,.02),(0,.018,-.012)],.0052,'gold',8)); L.append(sweep([(-.034,.132),(-.055,.142),(-.066,.165)],lambda t:[(.005*(1-t)+.0006,.007*(1-t)+.0006),(-.005*(1-t)-.0006,.007*(1-t)+.0006),(0,-.007*(1-t)-.0006)],'gold')); L.append(ring((0,0,-.036),(1,0,0),.011,.003,'gold',16)); out(L,'twin')
if on('claw'):   # Wolf's Hands: worn over the fist, blades go where the fingers point
    L=[]
    for k in range(4):
        z=.052-.034*k; P=[]; n=16
        for i in range(n+1): t=i/n; P.append((.030+.30*t-.02*k*t*(1 if k in(0,3) else .4),z+(.010*(1.5-k))*t+.030*math.sin(t*math.pi)*.8-.035*t*t))
        w=lambda t:.021*(1-t)**.55+.001; th=lambda t:.0066*(1-.65*t); L.append(sweep([(a,b) for a,b in P],edge1(w,th,.40,.5),'steel')); L.append(box((.0,.026,z),(.016,.034,.017),'dark',.003)); L.append(box((.0,.036,z),(.018,.008,.020),'gold',.002))
    L+=[box((0,.012,.0),(.030,.018,.150),'dark',.006)]; 
    for s in(-1,1): L.append(tube([(0,.010,s*.072),(.004,-.028,s*.068),(.004,-.050,s*.030),(.0,-.052,0)],.0062,'leather',8))
    L.append(tube([(0,-.004,z) for z in(-.066,-.03,.03,.066)],.0115,'leather',12)); L.append(box((.026,-.045,0),(.006,.085,.085),'dark',.004)); L.append(box((.030,-.045,0),(.004,.050,.050),'gold',.006)); out(L,'claw')
if on('estoc'):   # Needle of Ysolde
    L=[]; bm=bmesh.new(); R=[]; n=26
    for i in range(n+1):
        t=i/n; z=.17+1.06*t; r=(.0155-.0105*t)*(1 if t<.96 else (1-t)/.04+.02); R.append([bm.verts.new((r*k*math.cos(a)*.72,r*k*math.sin(a),z)) for a,k in [(math.pi/4*j,1 if j%2==0 else .56) for j in range(8)]])
    for i in range(n):
        for k in range(8): bm.faces.new((R[i][k],R[i][(k+1)%8],R[i+1][(k+1)%8],R[i+1][k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); L.append(obj(bm,'steel',False))
    L+=[wrap(.018,.128,.0125,'gold',26,.0016),lathe([(.004,-.045),(.016,-.034),(.0205,-.016),(.0165,.004),(.011,.012)],'gold',12),box((0,0,.150),(.022,.028,.030),'dark',.004)]
    L.append(tube([(0,-.115,.140),(0,-.105,.150),(0,-.05,.146),(0,0,.142),(0,.05,.138),(0,.105,.134),(0,.115,.144)],lambda t:.0052+.003*abs(t-.5)*2,'gold',8))
    L.append(tube([(0,.040,.140),(0,.062,.105),(0,.060,.055),(0,.042,.008),(0,.014,-.014)],.0044,'gold',8))
    for s in(-1,1): L.append(tube([(s*.004,.040,.150),(s*.030,.034,.172),(s*.042,0,.182),(s*.030,-.034,.172),(s*.004,-.045,.150)],.0040,'gold',8)); L.append(tube([(s*.030,.034,.172),(s*.034,.040,.13),(s*.020,.050,.09),(0,.060,.065)],.0034,'gold',8)); L.append(ring((s*.004,.024,.196),(1,0,.2*s),.018,.0032,'gold',18))
    q=blade([(.0010,0),(.0030,.03),(.0030,.50),(.0006,.80)],'glow',.0016,.20); 
    for s in(-1,1): w_=q.data.copy(); o_=bpy.data.objects.new('t',w_); sc.collection.objects.link(o_); o_.data.transform(Matrix.Translation((s*.0052,0,0))); L.append(o_)
    bpy.data.objects.remove(q); out(L,'estoc')
if on('maul'):   # Cathedral: an iron-bound stone from the monastery's own wall
    L=[lathe([(.0185+.0015*math.sin(i*.5),i*.05) for i in range(27)],'wood',12,.08),wrap(.06,.30,.0205,'leather',24),wrap(.52,.80,.0205,'leather',28),lathe([(.012,-.06),(.027,-.045),(.031,-.018),(.027,.012),(.020,.03)],'dark',8,0,0,False)]
    hz=1.33; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=9,use_grid_fill=True)
    for v in bm.verts:
        c=v.co.copy(); r=1+.0*c.x; q=Vector((c.x*.195,c.y*.40,c.z*.215)); e=max(0,abs(c.x)-.36)*max(0,abs(c.z)-.36); q*=1-1.2*e; d=noise.noise_vector(Vector((q*13)))*.007+noise.noise_vector(Vector((q*34)))*.0035; v.co=q+d+Vector((0,.02,hz))
    L.append(obj(bm,'stone',True))
    for y in(-.115,.02,.155):
        L.append(box((0,y,hz),(.212,.030,.232),'dark',.006))
        for s in(-1,1): [L.append(box((s*.107,y,hz+zz),(.010,.014,.014),'gold',.003)) for zz in(-.08,0,.08)]
    for s in(-1,1): L.append(box((s*.022,.02,hz-.20),(.006,.036,.24),'dark',.002))
    L+=[box((0,.225,hz),(.150,.014,.165),'dark',.008)]
    for a in range(4):
        for b in range(4): bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=4,radius1=.017,radius2=.001,depth=.026,cap_ends=True); bmesh.ops.transform(bm,matrix=Matrix.Translation(((a-1.5)*.036,.243,hz+(b-1.5)*.040))@Matrix.Rotation(-math.pi/2,4,'X')@Matrix.Rotation(math.pi/4,4,'Z'),verts=bm.verts); L.append(obj(bm,'steel',False))
    L+=[lathe([(.026,hz+.10),(.034,hz+.115),(.030,hz+.135),(.014,hz+.15),(.002,hz+.20)],'gold',8,0,0,False)]; out(L,'maul')
if on('star'):   # Last Light: a dark frame round a splinter of the star
    Z0=.36; H=1.26; L=[]
    def frame(s): return [(s*(.052+.012*math.sin(t*math.pi*1.1)-.050*max(0,(t-.72)/.28)**1.5),Z0+H*t) for t in [i/28 for i in range(29)]]
    for s in(-1,1): L.append(sweep(frame(s),(lambda s:lambda t:[(0,s*.026*(1-.35*t)),(.0088*(1-.4*t),s*.004),(.0060,-s*.012*(1-.5*t)),(-.0060,-s*.012*(1-.5*t)),(-.0088*(1-.4*t),s*.004)] if s>0 else [(0,s*.026*(1-.35*t)),(-.0088*(1-.4*t),s*.004),(-.0060,-s*.012*(1-.5*t)),(.0060,-s*.012*(1-.5*t)),(.0088*(1-.4*t),s*.004)])(s),'dark'))
    random.seed(3); core=[(.018,0),(.042,.05),(.049,.30),(.052,.65),(.042,.95),(.020,1.18),(.0008,1.36)]; L.append(blade(core,'dark',.0100,Z0+.02))
    def surf(y,z):   # height of the flat of the blade at a point
        for (w0,z0_),(w1,z1_) in zip(core,core[1:]):
            if z0_<=z<=z1_: w_=w0+(w1-w0)*(z-z0_)/(z1_-z0_); break
        else: w_=.01
        a_=min(1,abs(y)/max(w_,1e-4)); k=.0100*(1-.55*z/1.36); return k*(1.12-.12*a_/.32) if a_<.32 else k*(1-(a_-.32)/.68),w_
    def crack(P2,r0,sd):
        bm=bmesh.new(); R=[]; n=len(P2)
        for i,(y,z) in enumerate(P2):
            (y0,z0_),(y1,z1_)=P2[max(0,i-1)],P2[min(n-1,i+1)]; d=Vector((y1-y0,z1_-z0_)); d=d.normalized() if d.length>1e-6 else Vector((0,1)); q=r0*(1-i/(n-1))**.6*random.uniform(.6,1.3)+.0003; h=surf(y,z)[0]+.0007; R.append([bm.verts.new((sd*(h if k else h),y-d.y*q*k,Z0+.02+z+d.x*q*k)) for k in(-1,1)]+[bm.verts.new((sd*(h-.004),y,Z0+.02+z))])
        for i in range(n-1):
            for k in range(3): bm.faces.new((R[i][k],R[i][(k+1)%3],R[i+1][(k+1)%3],R[i+1][k]))
        return obj(bm,'glow',False)
    for sd in(-1,1):
        y=0; main=[]; 
        for i in range(44): z=.01+1.27*i/43; w_=surf(0,z)[1]; y=max(-.45*w_,min(.45*w_,y+random.uniform(-.011,.011))); main.append((y,z))
        L.append(crack(main,.0048,sd))
        for b in range(17):
            y,z=main[2+int(b*2.3)]; dr=random.choice((-1,1)); br=[(y,z)]; 
            for i in range(random.randint(4,8)):
                y+=dr*random.uniform(.004,.011); z+=random.uniform(-.004,.020); w_=surf(0,min(1.3,z))[1]
                if abs(y)>.93*w_ or z>1.3: break
                br.append((y,z))
            if len(br)>2: L.append(crack(br,.0030,sd))
    for k in range(5):   # iron claws that hold the splinter in its frame
        t=.12+k*.17; w_=.054+.010*math.sin(t*3.4)-.050*max(0,(t-.72)/.28)**1.5
        for s in(-1,1):
            for x in(-1,1): q=blade([(.0045,0),(.0035,.012),(.0006,.030)],'dark',.0035,0); q.data.transform(Matrix.Translation((x*.0085,s*w_,Z0+H*t))@Matrix.Rotation(s*(math.pi/2+.25),4,'X')); L.append(q)
    L+=[box((0,0,Z0-.005),(.040,.080,.050),'dark',.008)]
    for s in(-1,1): L.append(sweep([(s*.02,Z0-.01),(s*.09,Z0+.0),(s*.15,Z0+.035),(s*.185,Z0+.095)],lambda t:[(.013*(1-t)+.001,.016*(1-t)+.001),(.013*(1-t)+.001,-.016*(1-t)-.001),(-.013*(1-t)-.001,-.016*(1-t)-.001),(-.013*(1-t)-.001,.016*(1-t)+.001)],'gold')); q=bmesh.new(); bmesh.ops.create_icosphere(q,subdivisions=1,radius=.013); bmesh.ops.transform(q,matrix=Matrix.Translation((s*.021,0,Z0-.005)),verts=q.verts); L.append(obj(q,'glow',False))
    L+=cross_wrap(.03,Z0-.035,.0155,.0175,'cord',9,'dark'); L+=[lathe([(.003,-.05),(.020,-.032),(.026,-.008),(.020,.016),(.016,.03)],'gold',8,0,0,False)]; out(L,'star')

if '-prev' in sys.argv:   # a look at them side by side
    C=dict(steel=(.45,.46,.48,1,.28),dark=(.05,.05,.055,1,.4),gold=(.62,.42,.16,1,.32),wood=(.13,.075,.04,0,.6),leather=(.09,.05,.03,0,.6),cord=(.02,.02,.022,0,.8),bone=(.6,.55,.45,0,.6),red=(.25,.02,.02,0,.8),stone=(.22,.21,.20,0,.9),glow=(1,.7,.35,0,.5))
    for m in bpy.data.materials:
        k=C.get(m.name); 
        if not k: continue
        m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*k[:3],1); p.inputs['Metallic'].default_value=k[3]; p.inputs['Roughness'].default_value=k[4]
        if m.name=='glow': p.inputs['Emission Color'].default_value=(1,.6,.25,1); p.inputs['Emission Strength'].default_value=4
    x=0
    for nm,me in KEEP:
        h=max(v.co.z for v in me.vertices)-min(v.co.z for v in me.vertices); k=2.0/max(h,1.2 if h<.7 else h) if h>1 else 1.9/max(h,.5)*(1 if h>.3 else .5)
        o=bpy.data.objects.new(nm,me); sc.collection.objects.link(o); o.scale=(k,)*3; o.rotation_euler=(0,0,math.pi/2+.35); o.location=(x,0,-min(v.co.z for v in me.vertices)*k); x+=1.15
    for loc,e,s in(((-3,-5,5),900,3),((12,-5,3),700,4),((4,4,5),500,4),((4,-6,1),200,5)):
        l=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA')); l.data.energy=e; l.data.size=s; sc.collection.objects.link(l); l.location=loc; l.rotation_euler=(Vector((4,0,1))-l.location).to_track_quat('-Z','Y').to_euler()
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.38,.42,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
    c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.type='ORTHO'; c.data.ortho_scale=x+.3; c.location=(x/2-.55,-8,1.0); c.rotation_euler=(math.pi/2,0,0)
    sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.render.resolution_x=2400; sc.render.resolution_y=560; sc.render.filepath=os.path.abspath('Captures/arms2.jpg'); sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
