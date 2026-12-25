import bpy,sys,mathutils,math
a=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.wm.obj_import(filepath=a[0],forward_axis='Y',up_axis='Z')
C=dict(coat=(.10,.075,.06),hoof=(.03,.028,.025),plate=(.55,.56,.6),trim=(.7,.5,.2),saddle=(.16,.07,.03),flap=(.13,.055,.025),strap=(.07,.035,.02),cloth=(.25,.02,.018),hem=(.7,.45,.15),feather=(.2,.18,.16),rein=(.05,.03,.02),steel=(.5,.5,.55),eye=(.01,.01,.01),mane=(.015,.013,.012),tail=(.015,.013,.012)); sc=bpy.context.scene
for o in bpy.data.objects:
    if o.type!='MESH': continue
    m=bpy.data.materials.new(o.name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; c=[v for k,v in C.items() if o.name.startswith(k)]; b.inputs['Base Color'].default_value=(*((c or [(.4,.4,.4)])[0]),1); b.inputs['Roughness'].default_value=.35 if 'plate' in o.name else .55; b.inputs['Metallic'].default_value=1 if 'plate' in o.name or 'trim' in o.name else 0; o.data.materials.clear(); o.data.materials.append(m); m.use_backface_culling=False
    for p in o.data.polygons: p.use_smooth=True
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.7,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9
sun=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); sun.data.energy=4; sun.rotation_euler=(.6,.35,.6); sc.collection.objects.link(sun); cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam
e=[x.identifier for x in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items]; sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in e else 'BLENDER_EEVEE_NEXT'; sc.render.image_settings.file_format='JPEG'; sc.render.resolution_x=760; sc.render.resolution_y=640
V=[((.15,6,1.15),(.15,0,1.15),2.95),((4.6,3.9,1.7),(.2,0,1.15),2.8),((5,0,1.3),(0,0,1.2),2.6),((-4,3.6,2.0),(0,0,1.1),2.8),((1.6,3,1.9),(1.12,0,1.84),.85),((3,1.6,1.9),(1.05,0,1.84),.95)]
for i,(p,t,s) in enumerate(V):
    cam.data.type='ORTHO'; cam.data.ortho_scale=s; cam.location=p; cam.rotation_euler=(mathutils.Vector(t)-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/tmp/hz{i}.jpg'; bpy.ops.render.render(write_still=True)
