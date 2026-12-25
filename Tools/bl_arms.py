import bpy,sys,os,math,random; sys.path.insert(0,os.path.abspath('Tools'))
import bl_props as P, bmesh
from mathutils import Vector,noise,Matrix
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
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
    o=P.join(L); o.name=o.data.name=name; P.only([o]); bpy.ops.export_scene.fbx(filepath=os.path.abspath('Assets/Gloam/Art/Models/%s.fbx'%name),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='FACE',path_mode='STRIP'); print('@@',name,P.tris(o),[m.name for m in o.data.materials]); bpy.data.objects.remove(o)
# ---- the pike: ash shaft, socketed leaf blade with a frozen core, two lugs
L=[lathe([(.0145+.0018*math.sin(i*.33)+.001*math.sin(i*1.7),i*.05) for i in range(35)],'wood',14,.10)]
L+=[lathe([(.006,-.075),(.013,-.045),(.019,-.01),(.0195,.03),(.0165,.036)],'steel',14)]
L+=[wrap(.62,.92,.0165,'leather',34),lathe([(.0185,.612),(.0195,.618),(.0195,.628),(.0165,.632)],'steel',14),lathe([(.0165,.912),(.0195,.916),(.0195,.926),(.0165,.93)],'steel',14)]
L+=[lathe([(.0205,1.55),(.0225,1.556),(.0225,1.575),(.0195,1.585),(.0185,1.66),(.0165,1.72),(.0205,1.725),(.0205,1.738),(.014,1.75),(.011,1.80)],'steel',16)]
for s in(-1,1): L.append(box((0,s*.0185,1.46),(.012,.004,.20),'steel',.0015)); L.append(blade([(.007,0),(.010,.02),(.007,.05),(.0015,.085)],'steel',.005,1.685)); q=L[-1]; q.data.transform(Matrix.Translation((0,s*.012,1.695))@Matrix.Rotation(-s*1.18,4,'X')@Matrix.Translation((0,0,-1.685)))
L+=[blade([(.010,0),(.018,.03),(.034,.075),(.043,.125),(.044,.17),(.038,.24),(.028,.32),(.016,.40),(.006,.455),(.0008,.485)],'steel',.0085,1.765)]
for s in(-1,1): q=blade([(.002,0),(.0055,.03),(.006,.12),(.0045,.22),(.0008,.30)],'glow',.0022,1.80); q.data.transform(Matrix.Translation((s*.0072,0,0))); L.append(q)
random.seed(4)
for i in range(9):   # rime crystals round the socket
    a=random.random()*6.28; z=1.60+random.random()*.17; h=.018+random.random()*.035; bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=5,radius1=h*.22,radius2=.0006,depth=h,cap_ends=True); d=Vector((math.cos(a),math.sin(a),.9)).normalized(); M=Matrix.Translation(Vector((math.cos(a)*.017,math.sin(a)*.017,z))+d*h*.4)@Vector((0,0,1)).rotation_difference(d).to_matrix().to_4x4(); bmesh.ops.transform(bm,matrix=M,verts=bm.verts); L.append(obj(bm,'glow',False))
out(L,'spear')
# ---- the hammer: faceted iron head, cracked and lit from inside, back spike, langets
L=[lathe([(.0165+.002*math.sin(i*.5),i*.05) for i in range(20)],'wood',14,.08),wrap(.05,.33,.0185,'leather',30),lathe([(.012,-.05),(.024,-.035),(.027,-.012),(.024,.012),(.0185,.03)],'steel',16),lathe([(.0205,.335),(.0225,.34),(.0225,.355),(.019,.36)],'steel',16)]
for s in(-1,1): L.append(box((s*.019,0,.72),(.005,.017,.26),'steel',.0015)); [L.append(box((s*.0225,0,.62+k*.08),(.006,.007,.007),'steel',.002)) for k in range(3)]
def octa(y0,y1,r0,r1,mt,bev=.006):
    bm=bmesh.new(); R=[]
    for y,r in((y0,r0),(y1,r1)): R.append([bm.verts.new((r*math.cos(a),y,.90+r*math.sin(a))) for a in [math.pi/8+k*math.pi/4 for k in range(8)]])
    for k in range(8): bm.faces.new((R[0][k],R[0][(k+1)%8],R[1][(k+1)%8],R[1][k]))
    bm.faces.new(R[0]); bm.faces.new(R[1][::-1]); return obj(bm,mt,True,None,bev)
L+=[box((0,0,.90),(.066,.085,.105),'steel',.008),octa(.04,.062,.046,.040,'steel'),octa(.060,.074,.043,.043,'glow',.001),octa(.072,.125,.050,.056,'steel'),octa(.122,.150,.062,.058,'steel',.008)]
for k in range(4):
    a=math.pi/4+k*math.pi/2; bm=bmesh.new(); bmesh.ops.create_cone(bm,segments=4,radius1=.012,radius2=.001,depth=.022,cap_ends=True); bmesh.ops.transform(bm,matrix=Matrix.Translation((.026*math.cos(a),.158,.90+.026*math.sin(a)))@Matrix.Rotation(-math.pi/2,4,'X'),verts=bm.verts); L.append(obj(bm,'steel',False))
q=blade([(.030,0),(.030,.03),(.022,.08),(.012,.13),(.001,.175)],'steel',.022,0); q.data.transform(Matrix.Translation((0,-.036,.90))@Matrix.Rotation(math.pi/2+.10,4,'X')); L.append(q)
L+=[lathe([(.020,.945),(.024,.952),(.022,.965),(.010,.99),(.001,1.03)],'steel',8,0,0,False)]
for s in(-1,1): q=blade([(.001,0),(.004,.02),(.003,.05),(.0045,.07),(.001,.10)],'glow',.0025,0); q.data.transform(Matrix.Translation((s*.0335,0,.852))); L.append(q)
out(L,'hammer')
