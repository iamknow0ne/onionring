import bpy,sys,os,math,random; sys.path.insert(0,os.path.abspath('Tools'))
import bl_props as P
from mathutils import Vector,noise
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
import bmesh
def tube(pts,rad,n=10,mt='staffwood'):
    bm=bmesh.new(); R=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); u=d.cross(Vector((.3,1,.1))).normalized(); w=d.cross(u); R.append([bm.verts.new(p+(u*math.cos(a)+w*math.sin(a))*rad(i/(len(pts)-1))*(1+.18*noise.noise(p*9+Vector((a,0,0))))) for a in [2*math.pi*k/n for k in range(n)]])
    for i in range(len(R)-1):
        for k in range(n): bm.faces.new((R[i][k],R[i][(k+1)%n],R[i+1][(k+1)%n],R[i+1][k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[-1]); me=bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials.get(mt) or bpy.data.materials.new(mt)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); u=me.uv_layers.new(name='UVMap')
    for l in me.loops: c=me.vertices[l.vertex_index].co; u.data[l.index].uv=(math.atan2(c.y,c.x)*.15,c.z)
    o=bpy.data.objects.new('t',me); sc.collection.objects.link(o); return o
L=[tube([Vector((.012*math.sin(z*5),.012*math.cos(z*3.3),z)) for z in [i*.05 for i in range(33)]],lambda t:.017+.006*t+.004*math.sin(t*40)**2)]
for k in range(5):
    a=k*2*math.pi/5; q=[Vector((math.cos(a+t*1.1)*.10*math.sin(t*math.pi*.93)**.8,math.sin(a+t*1.1)*.10*math.sin(t*math.pi*.93)**.8,1.56+t*.30)) for t in [i/14 for i in range(15)]]; L.append(tube(q,lambda t:.011*(1-t*.75)+.002,7))
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.045,location=(0,0,1.70)); c=bpy.context.object; c.scale=(.8,.8,1.5); bpy.ops.object.transform_apply(scale=True,location=True); c.data.materials.append(bpy.data.materials.new('staffstar')); L.append(c)
o=P.join(L); o.name=o.data.name='staff'; P.only([o]); bpy.ops.export_scene.fbx(filepath=os.path.abspath('Assets/Gloam/Art/Models/staff.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',path_mode='STRIP'); print('@@ staff',P.tris(o))
