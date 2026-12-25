import bpy,sys,math,os,re
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('Tools/dl/armor.blend')); sc=bpy.context.scene
bpy.ops.wm.obj_import(filepath=os.path.abspath('Tools/dl/rest/man.obj'),forward_axis='Y',up_axis='Z')
O={o.name:o for o in bpy.data.objects}; K={}
for n in O: K.setdefault(re.sub(r'_[lr]$','',n.split('__')[0]),[]).append(n)
arm='gorget mailshirt cuirass cuirband fauld0 fauld1 fauld2 tasset belt pauldron0 pauldron1 pauldron2 pauldron3 pauldrim rerebrace couter vambrace cuff glove gaunt cuisse poleyn poleynfan greave sabaton'.split()
SETS=[(arm+['barbute','barbutetrim','facedark','surcoat'],['Man_Pants_Mesh','Man_Pullover_Mesh','Man_Shoes_Mesh']),(arm+['sallet','sallettail','visor','visorbrow','visorhole','tabard','tabardlow','cloak'],['Man_Pants_Mesh','Man_Pullover_Mesh']),(arm+['greathelm','greatlow','greathole','greatband','greatnasal','crown','mantle','mantlebase','cloak'],['Man_Pants_Mesh','Man_Pullover_Mesh']),(['hood','cowl','hoodface','tunic','sleeve','robe','beltcloth','glove'],['Man_Shoes_Mesh','Man_Pants_Mesh']),(['hood','cowl','wrap','tunic','sleeve','surcoat','beltcloth','bracer','glove','legwrap','pauldron1'],['Man_Shoes_Mesh','Man_Pants_Mesh','Man_Head_Mesh','Man_Eyes_Mesh']),(['ragtop','ragskirt','legwrap','wrap'],['Man_Body_Mesh','Man_Eyes_Mesh'])]
C=dict(plate=(.35,.35,.37,1,.35),trim=(.55,.38,.15,1,.35),mail=(.2,.2,.21,.9,.5),cloth=(.12,.11,.10,0,.9),rag=(.16,.13,.10,0,.95),leather=(.10,.06,.035,0,.6),robe=(.07,.07,.09,0,.9),hood=(.09,.085,.08,0,.95),cloak=(.20,.02,.02,0,.9),tabard=(.25,.03,.03,0,.9),fur=(.13,.10,.08,0,1),black=(.002,.002,.002,0,1))
for n,(r,g,b,m,s) in C.items():
    q=bpy.data.materials.get(n); 
    if q: q.use_nodes=True; p=q.node_tree.nodes.get('Principled BSDF') or q.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); p.inputs['Base Color'].default_value=(r,g,b,1); p.inputs['Metallic'].default_value=m; p.inputs['Roughness'].default_value=s; o=[x for x in q.node_tree.nodes if x.type=='OUTPUT_MATERIAL']; o=o[0] if o else q.node_tree.nodes.new('ShaderNodeOutputMaterial'); q.node_tree.links.new(p.outputs[0],o.inputs[0])
sk=bpy.data.materials.new('skin'); sk.use_nodes=True; sk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.35,.22,.16,1); dk=bpy.data.materials.new('dk'); dk.use_nodes=True; dk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.05,.05,.05,1)
for o in list(O.values()): o.hide_render=True
for back in(0,1):
    for i,(a,b) in enumerate(SETS):
        for n in [x for k in a for x in K.get(k,[])]+b:
            c=O[n].copy(); sc.collection.objects.link(c); c.hide_render=False; c.location=(i*1.35-3.4,0,-back*2.15); c.rotation_euler=(0,0,math.pi*back+.35*(1-back))
            if n in b: c.data=c.data.copy(); c.data.materials.clear(); c.data.materials.append(sk if 'Body' in n or 'Head' in n else dk)
for loc,e,s in(((-4,-6,5),900,3),((5,-4,2),350,3),((0,5,4),500,4)):
    l=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA')); l.data.energy=e; l.data.size=s; sc.collection.objects.link(l); l.location=loc; l.rotation_euler=(-l.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.38,.42,1); w.node_tree.nodes['Background'].inputs[1].default_value=.6
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.location=(0,-20,-.1); cam.rotation_euler=(math.pi/2,0,0); cam.data.type='ORTHO'; cam.data.ortho_scale=8.4
sc.render.engine='CYCLES'; sc.cycles.samples=40; sc.cycles.device='GPU'; bpy.context.preferences.addons['cycles'].preferences.compute_device_type='METAL'; [setattr(d,'use',True) for d in bpy.context.preferences.addons['cycles'].preferences.get_devices() or []]; sc.render.resolution_x=1900; sc.render.resolution_y=1000; sc.render.image_settings.file_format='JPEG'; sc.render.filepath=os.path.abspath('Captures/armor.jpg'); sc.view_settings.exposure=.5; bpy.ops.render.render(write_still=True)
