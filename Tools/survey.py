import bpy,sys,os,glob
for d in sorted(glob.glob('Tools/dl/models/*')):
    f=glob.glob(d+'/*.blend')
    if not f: print('NOBLEND',d); continue
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f[0]),load_ui=False)
    dg=bpy.context.evaluated_depsgraph_get(); r=[]
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        me=o.data; r.append(f"{o.name}[{len(me.polygons)}p {tuple(round(x,2) for x in o.dimensions)} m={','.join(m.name if m else '-' for m in me.materials)} mods={len(o.modifiers)}]")
    print('@@',os.path.basename(d),len(r),' '.join(r[:7])[:620])
    print('   tex',' '.join(sorted(os.path.basename(x) for x in glob.glob(d+'/textures/*')))[:420])
