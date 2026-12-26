# photoscanned firs: near mesh, thinned mesh, and a crossed-card far tree rendered from the real one
import bpy,sys,os,glob,json,math; sys.path.insert(0,os.path.abspath('Tools'))
import numpy as np, bl_props as P
from mathutils import Vector
d='Tools/dl/models/fir_tree_01'; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(d+'/fir_tree_01.blend'),load_ui=False)
for m in bpy.data.materials: P.matinfo(m,d)
json.dump(P.mats,open(P.MJ,'w'),indent=1)
names=sorted(o.name for o in bpy.data.objects if o.type=='MESH'); print('@@',names)
var=sorted({n[:-5] for n in names if n.startswith('fir_tree_01_') and n.endswith('_LOD1') and len(n)==len('fir_tree_01_a_LOD1')}); print('@@ variants',var)
def vc(v,me):
    H=v[:,2].max(); r=np.hypot(v[:,0]-0,v[:,1]-0); R=np.maximum(.35,(1-v[:,2]/H)*r.max()*1.05+.3); ph=np.modf(np.abs(np.sin(np.floor(v[:,0]*2.2)*12.9+np.floor(v[:,1]*2.2)*78.2+np.floor(v[:,2]*2)*37.7))*4375.5)[0]
    tw=np.zeros(len(v),'f4'); idx=[i for i,m in enumerate(me.materials) if m and 'twig' in m.name]
    mi=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('material_index',mi); ls=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('loop_start',ls); lt=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('loop_total',lt); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li)
    pl=np.repeat(mi,lt); tw[li[np.isin(pl,idx)]]=1
    return np.stack([ph,np.clip(r/R,0,1)*np.where(tw>0,1,.35),np.clip(v[:,2]/H,0,1)**1.7*.55+np.clip(r/R,0,1)*.05,np.where(tw>0,np.clip(.28+.8*(r/R)**1.3,0,1),np.clip(.62+.4*(r/R),0,1))],1)
def soften(o):
    me=o.data; n=np.empty(len(me.loops)*3,'f4'); me.corner_normals.foreach_get('vector',n); n=n.reshape(-1,3); v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li)
    q=v[li]; H=v[:,2].max(); s=q*np.array([1,1,0]); s/=np.maximum(np.linalg.norm(s,axis=1,keepdims=True),.05); s[:,2]=.45; k=.55*np.clip(np.hypot(q[:,0],q[:,1])/.5,0,1)[:,None]; sg=np.sign((n*s).sum(1,keepdims=True)); sg[sg==0]=1; m=n*sg*(1-k)+s*k; m/=np.maximum(np.linalg.norm(m,axis=1,keepdims=True),1e-4)
    me.normals_split_custom_set(m.tolist())
def stem(o):
    # the scan has one picture for the foot of the trunk and another above it; wrap the whole stem in a single bark instead
    me=o.data; nv=len(me.vertices); v=np.empty(nv*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); np_=len(me.polygons); mi=np.empty(np_,'i4'); me.polygons.foreach_get('material_index',mi); ls=np.empty(np_,'i4'); me.polygons.foreach_get('loop_start',ls); lt=np.empty(np_,'i4'); me.polygons.foreach_get('loop_total',lt); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li)
    foot={i for i,m in enumerate(me.materials) if m and 'trunk' in m.name}; bk={i for i,m in enumerate(me.materials) if m and ('trunk' in m.name or m.name.startswith('fir_tree_01_bark'))}; isb=np.isin(mi,list(bk)); isf=np.isin(mi,list(foot)); vb=np.zeros(nv,bool); vb[li[np.isin(np.repeat(np.arange(np_),lt),np.where(isb)[0])]]=1
    dz=.5; H=v[:,2].max(); C=[];R=[]; c=np.zeros(2); q=v[vb&(v[:,2]>1.2)&(v[:,2]<1.8)&(np.hypot(v[:,0],v[:,1])<.8)]; c=q[:,:2].mean(0); rr=float(np.median(np.hypot(*(q[:,:2]-c).T))); c1,r1=c.copy(),rr
    for z in np.arange(0,H+dz,dz):
        w=vb&(np.abs(v[:,2]-z)<dz*.75)&(np.hypot(v[:,0]-c[0],v[:,1]-c[1])<rr*(1.22 if z>1.5 else 3))
        if w.sum()>7 and z>1.2: q=v[w]; lo=(q[:,:2].min(0)+q[:,:2].max(0))/2; c=c*.4+lo*.6; rr=min(rr*1.03,rr*.4+.6*float(np.percentile(np.hypot(*(q[:,:2]-c).T),60)))
        C.append(c.copy() if z>1.2 else c1.copy()); R.append(rr if z>1.2 else r1)
    C=np.array(C);R=np.array(R); zi=np.clip(v[:,2]/dz,0,len(R)-1.001); k=zi.astype(int); f=(zi-k)[:,None]; ax=C[k]*(1-f)+C[k+1]*f; ra=R[k]*(1-f[:,0])+R[k+1]*f[:,0]; d=v[:,:2]-ax; on=vb&(np.hypot(d[:,0],d[:,1])<ra*1.35)
    pick=[p for p in np.where(isb)[0] if isf[p] or on[li[ls[p]:ls[p]+lt[p]]].all()]; m=bpy.data.materials.get('pine_trunk') or bpy.data.materials.new('pine_trunk')
    if 'pine_trunk' not in [x.name for x in me.materials if x]: me.materials.append(m)
    idx=[x.name if x else '' for x in me.materials].index('pine_trunk'); uv=me.uv_layers[0].data; u=(np.arctan2(d[:,1],d[:,0])/(2*np.pi)+.5); t=v[:,2]/1.05
    for p in pick:
        q=range(ls[p],ls[p]+lt[p]); a=u[li[list(q)]]
        if a.max()-a.min()>.5: a=np.where(a<.5,a+1,a)
        for j,x in zip(q,a): uv[j].uv=(float(x),float(t[li[j]]))
        me.polygons[p].material_index=idx
    print('@@ stem',o.name,len(pick),'faces, radius',R[::6].round(2)[:9])
def thin(o,keep,scale):
    # drop whole twig cards and enlarge the rest so the crown stays full
    import bmesh; c=o.copy(); c.data=o.data.copy(); bpy.context.scene.collection.objects.link(c); bm=bmesh.new(); bm.from_mesh(c.data); bm.faces.ensure_lookup_table(); tw={i for i,m in enumerate(c.data.materials) if m and ('twig' in m.name or 'dead' in m.name)}; seen=set(); rng=np.random.default_rng(3); dl=[]
    for f in bm.faces:
        if f.index in seen or f.material_index not in tw: continue
        st=[f]; seen.add(f.index); isl=[]
        while st:
            x=st.pop(); isl.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen and y.material_index in tw: seen.add(y.index); st.append(y)
        if rng.random()>keep: dl+=isl
        else:
            vs={v for x in isl for v in x.verts}; ce=min(vs,key=lambda v:v.co.x**2+v.co.y**2).co.copy()
            for v in vs: v.co=ce+(v.co-ce)*scale
    bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(c.data); bm.free(); return c
CARD=os.path.abspath('Assets/Gloam/Art/PropTex/cards'); os.makedirs(CARD,exist_ok=True)
sc=bpy.context.scene
for n in var:
    src={i:bpy.data.objects[f'{n}_LOD{i}'] for i in(1,2)}
    for o in src.values():
        if o.name not in bpy.context.view_layer.objects: sc.collection.objects.link(o)
        o.hide_set(False); o.hide_viewport=False
    a=P.ev(src[1]); b=P.ev(src[2]); mt=a.matrix_world
    c0=np.array([v.co[:] for v in b.data.vertices]); low=c0[c0[:,2]<c0[:,2].min()+.4]; off=Vector((-low[:,0].mean(),-low[:,1].mean(),-c0[:,2].min()-.05))
    from mathutils import Matrix
    for o in(a,b): o.data.transform(Matrix.Translation(off))
    stem(a); stem(b)
    c=thin(b,.42,1.42); c=P.deci(c,15000) if P.tris(c)>15000 else c
    e=thin(b,.12,2.2); e=P.deci(e,3800); sha=P.shade(b,.6,.075,big=2.0,wood=700)
    for o in(a,b,c,e): P.colors(o,vc); soften(o)
    H=max(v.co.z for v in b.data.vertices); W=max(max(abs(v.co.x),abs(v.co.y)) for v in b.data.vertices)*1.04
    # far cards: render albedo+alpha of the full tree from two sides
    for o in sc.objects: o.hide_render=True
    b.hide_render=False
    for m in b.data.materials:
        nt=m.node_tree; al=[x for x in nt.nodes if x.type=='TEX_IMAGE' and x.image and '_diff' in x.image.name+x.image.filepath and 'dry' not in x.image.filepath][:1]; am=[x for x in nt.nodes if x.type=='TEX_IMAGE' and x.image and '_alpha' in x.image.name+x.image.filepath][:1]
        em=nt.nodes.new('ShaderNodeEmission'); al and nt.links.new(al[0].outputs[0],em.inputs[0]); at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; mul=nt.nodes.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=.75
        out=[x for x in nt.nodes if x.type=='OUTPUT_MATERIAL'][0]; al and (nt.links.new(al[0].outputs[0],mul.inputs[6]),nt.links.new(at.outputs[1],mul.inputs[7]),nt.links.new(mul.outputs[2],em.inputs[0])); sh=em.outputs[0]
        if not al: em.inputs[0].default_value=(.050,.043,.038,1)
        if am: tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(am[0].outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(sh,mx.inputs[2]); sh=mx.outputs[0]
        nt.links.new(sh,out.inputs[0])
    sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=64; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('cc',bpy.data.cameras.new('cc')); sc.collection.objects.link(cam); cam.data.type='ORTHO'; cam.data.ortho_scale=H*1.02; cam.data.clip_end=200; sc.camera=cam; sc.render.resolution_y=1024; sc.render.resolution_x=int(1024*2*W/(H*1.02)); sc.render.resolution_percentage=100; cam.hide_render=False
    for i,ang in enumerate((0,math.pi/2)):
        cam.location=(math.sin(ang)*60,-math.cos(ang)*60,H*.51); cam.rotation_euler=(math.pi/2,0,ang); sc.render.filepath=f'{CARD}/_{n}_{i}.png'; bpy.ops.render.render(write_still=True)
    me=bpy.data.meshes.new('card'); V=[];F=[];UV=[];N=[]
    for i,ang in enumerate((0,math.pi/2)):
        ex=Vector((math.cos(ang),math.sin(ang),0)); s=len(V)
        for (x,z,u,w) in ((-W,0,0,0),(W,0,1,0),(W,H*1.02,1,1),(-W,H*1.02,0,1)): V.append(tuple(ex*x+Vector((0,0,z)))); UV.append(((u+i)*.5,w)); q=ex*x/W; N.append((q.x,q.y,.45))
        F.append((s,s+1,s+2,s+3))
    me.from_pydata(V,[],F); ul=me.uv_layers.new(name='UVMap'); 
    for l in me.loops: ul.data[l.index].uv=UV[l.vertex_index]
    cm=bpy.data.materials.new('fir_card_'+n[-1]); me.materials.append(cm); co=bpy.data.objects.new('card',me); sc.collection.objects.link(co)
    P.colors(co,lambda v,me:np.stack([v[:,2]*0+.5,v[:,2]*0,(v[:,2]/H)**1.7*.55,v[:,2]*0+1],1)); me.normals_split_custom_set_from_vertices([Vector(x).normalized()[:] for x in N])
    P.export([sha,b,c,e,co],'fir_'+n[-1])
print('@@ DONE')
