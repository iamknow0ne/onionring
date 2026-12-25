# the chained star: a shattered boulder, plates pulled apart over a molten core
import bpy,sys,os,math,random; sys.path.insert(0,os.path.abspath('Tools'))
import bl_props as P,bmesh,numpy as np
from mathutils import Vector,noise
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; r=random.Random(11)
CR=[]
pl=[(Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(),r.uniform(.78,.98)) for _ in range(34)]
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=8,radius=1)
for v in bm.verts:
    d=v.co.normalized(); R=1.12
    for n,k in pl:
        c=d.dot(n)
        if c>.05: R=min(R,k/c)
    q=d*R; w=q+noise.noise_vector(q*2.2)*.12; dv,_=noise.voronoi(w*2.1+Vector((3,5,7))); e=dv[1]-dv[0]; cr=max(0,1-e/.10)**1.5
    dv2,_=noise.voronoi(w*5.6+Vector((1,9,2))); e2=dv2[1]-dv2[0]; cr2=max(0,1-e2/.09)
    R*=1+.05*noise.fractal(q*3,.9,2.1,6)-.11*cr-.028*cr2+.018*noise.ridged_multi_fractal(q*7,.9,2.0,4,1,2); CR.append(min(1,cr*1.5+cr2*.55*(1 if noise.noise(q*2.3)>-.05 else .15))); v.co=Vector((d.x*R*28,d.y*R*26,d.z*R*31))
me=bpy.data.meshes.new('star'); bm.to_mesh(me); bm.free(); me.materials.append(bpy.data.materials.new('star')); o=bpy.data.objects.new('star',me); sc.collection.objects.link(o); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); ul=me.uv_layers.new(name='UVMap')
for p in me.polygons:
    a=max(range(3),key=lambda i:abs(p.normal[i]))
    for li in p.loop_indices: c=me.vertices[me.loops[li].vertex_index].co; ul.data[li].uv=(c[(a+1)%3],c[(a+2)%3])
CR=np.array(CR); P.colors(o,lambda v,me:np.stack([v[:,2]*0+.5,CR,v[:,2]*0+1,v[:,2]*0+1],1)); P.export([P.deci(o,220000),P.deci(o,16000)],'ruin_star'); print('@@ star')
