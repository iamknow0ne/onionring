import bpy,sys,os,glob,re,json,math,random
import numpy as np
from mathutils import Vector,Matrix
OUT=os.path.abspath('Assets/Gloam/Art/Models'); os.makedirs(OUT,exist_ok=True); MJ=os.path.abspath('Tools/prop_mats.json')
MERGE={'treasure_chest':['treasure_chest'],'wine_barrel_01':['wine_barrel_01'],'kite_shield':['kite_shield'],'wooden_bucket_01':['wooden_bucket_01'],'wooden_crate_01':['wooden_crate_01'],'wooden_crate_02':['wooden_crate_02'],'wooden_lantern_01':['wooden_lantern_01'],'treasure_chest':['treasure_chest_bottom+treasure_chest_handle+treasure_chest_lock','treasure_chest_lid']}
SKIP={'moss_01','island_tree_02','fir_tree_01','grass_medium_01','rock_09','horse_statue_01'}
T0={'coastal_cliff_01':110000,'namaqualand_cliff_02':60000,'rock_face_01':20000,'rock_face_02':20000,'fir_sapling':16000}
mats=json.load(open(MJ)) if os.path.exists(MJ) else {}
def imgs(nt,r,seen=None):
    for n in nt.nodes:
        if n.type=='TEX_IMAGE' and n.image: r.append(os.path.basename(n.image.filepath) or n.image.name)
        if n.type=='GROUP' and n.node_tree: imgs(n.node_tree,r)
def matinfo(m,d):
    r=[]; m.use_nodes and imgs(m.node_tree,r); q={'dir':d}
    for k,s in (('albedo','_diff'),('normal','_nor_gl'),('rough','_rough'),('metal','_metal'),('alpha','_alpha'),('alpha','_opacity')):
        c=[x for x in r if s in x and 'dry' not in x]; 
        if c: q.setdefault(k,c[0])
    if 'albedo' in q: mats[m.name]=q
def fixuv(me):
    if len(me.uv_layers): return
    for a in list(me.attributes):
        if a.domain=='CORNER' and a.data_type=='FLOAT_VECTOR':
            b=np.empty(len(me.loops)*3,'f4'); a.data.foreach_get('vector',b); me.attributes.remove(a); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',b.reshape(-1,3)[:,:2].ravel()); return
def ev(o):
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world); fixuv(me); n=bpy.data.objects.new(o.name+'_e',me); bpy.context.scene.collection.objects.link(n); return n
def only(os_):
    for x in bpy.context.view_layer.objects: x.select_set(False)
    for x in os_: x.select_set(True)
    bpy.context.view_layer.objects.active=os_[0]
def join(l):
    if len(l)>1: only(l); bpy.ops.object.join()
    return l[0]
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def deci(o,t):
    c=o.copy(); c.data=o.data.copy(); bpy.context.scene.collection.objects.link(c); k=tris(c)
    if k>t: m=c.modifiers.new('d','DECIMATE'); m.ratio=t/k; m.use_collapse_triangulate=True; only([c]); bpy.ops.object.modifier_apply(modifier='d')
    return c
def colors(o,fn):
    me=o.data; n=len(me.vertices); v=np.empty(n*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li)
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    c=fn(v,me); a=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); buf=c[li] if len(c)==n else c; a.data.foreach_set('color_srgb',buf.astype('f4').ravel())
def export(lods,name):
    for i,o in enumerate(lods): o.name=f'{name}_L{i}'; o.data.name=o.name
    uv=lods[0].data.uv_layers
    for o in lods:
        while len(o.data.uv_layers)>1: o.data.uv_layers.remove(o.data.uv_layers[-1])
    only(lods); bpy.ops.export_scene.fbx(filepath=f'{OUT}/{name}.fbx',use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='OFF',colors_type='SRGB',use_custom_props=False,add_leaf_bones=False,path_mode='STRIP')
    print('@@',name,[tris(o) for o in lods],[round(x,2) for x in lods[0].dimensions],flush=True)
def base(o,center=True):
    me=o.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); lo,hi=v.min(0),v.max(0); me.transform(Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2])))
def shade(o,wide=.5,keep=1.,leaf=lambda n:'twig' in n,wood=900,big=1.):
    # what a tree shows the sun: every spray becomes one solid kite, so shadow maps need no see-through test
    me=o.data; n=len(me.polygons); mi=np.empty(n,'i4'); me.polygons.foreach_get('material_index',mi); lf={i for i,m in enumerate(me.materials) if m and leaf(m.name)}; V=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); par=list(range(len(V)))
    def F(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    wf=[]; used=set()
    for p in me.polygons:
        v=list(p.vertices)
        if mi[p.index] in lf:
            for q in v[1:]: par[F(q)]=F(v[0])
            used.update(v)
        else: wf.append(v)
    I={}; [I.setdefault(F(i),[]).append(i) for i in used]; vv=[];ff=[]; rng=np.random.default_rng(5)
    for k in I.values():
        if rng.random()>keep: continue
        q=V[k]; c=q.mean(0); u,s,w=np.linalg.svd(q-c,full_matrices=False); a=(q-c)@w[0]; b=(q-c)@w[1]; mid=c+w[0]*(a.max()+a.min())/2; h=np.ptp(b)/2*wide; j=len(vv); h*=big; e0,e1=(a.max()-a.min())/2*big,0; vv+=[mid-w[0]*e0,mid+w[1]*h,mid+w[0]*e0,mid-w[1]*h]; ff.append((j,j+1,j+2,j+3))
    W=bpy.data.meshes.new('w'); ix={}; g=[[ix.setdefault(i,len(ix)) for i in f] for f in wf]; W.from_pydata([V[i].tolist() for i in ix],[],g); wo=bpy.data.objects.new('w',W); bpy.context.scene.collection.objects.link(wo); wo=deci(wo,wood) if tris(wo)>wood else wo; b0=len(vv); vv+=[list(v.co) for v in wo.data.vertices]; ff+=[tuple(b0+i for i in p.vertices) for p in wo.data.polygons]
    M=bpy.data.meshes.new('shade'); M.from_pydata([list(map(float,v)) for v in vv],[],ff); M.materials.append(bpy.data.materials.get('fir_tree_01_bark') or bpy.data.materials.new('fir_tree_01_bark')); M.uv_layers.new(name='UVMap'); r=bpy.data.objects.new('shade',M); bpy.context.scene.collection.objects.link(r); colors(r,lambda v,me:np.ones((len(v),4),'f4')*np.array([.5,0,0,1])); return r
def solid(o,keep=.03):
    # scans of cliffs carry torn scraps that hang in the air: keep only the pieces that matter
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.002); bm.faces.ensure_lookup_table(); seen=set(); I=[]
    for f in bm.faces:
        if f.index in seen: continue
        st=[f]; seen.add(f.index); q=[]
        while st:
            x=st.pop(); q.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y.index not in seen: seen.add(y.index); st.append(y)
        I.append(q)
    A=[sum(f.calc_area() for f in q) for q in I]; t=sum(A); d=[f for q,a in zip(I,A) if a<t*keep for f in q]; print('@@ islands',len(I),'kept',sum(a>=t*keep for a in A),'dropped area',round(1-sum(a for a in A if a>=t*keep)/t,3),flush=True); bmesh.ops.delete(bm,geom=d,context='FACES'); bm.to_mesh(o.data); bm.free()
if __name__=='__main__':
    only_=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    for d in sorted(glob.glob('Tools/dl/models/*')):
        id_=os.path.basename(d)
        if id_ in SKIP or (only_ and id_ not in only_): continue
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(glob.glob(d+'/*.blend')[0]),load_ui=False)
        for m in bpy.data.materials: matinfo(m,d)
        g={}
        for o in [o for o in bpy.data.objects if o.type=='MESH']:
            o.hide_set(False) if o.name in bpy.context.view_layer.objects else bpy.context.scene.collection.objects.link(o)
            m=re.match(r'(.*?)_LOD(\d)$',o.name); k,l=(m.group(1),int(m.group(2))) if m else (o.name,0); g.setdefault(k,{})[l]=o
        if id_ in MERGE:
            ng={}
            for i,spec in enumerate(MERGE[id_]):
                pre=spec.split('+'); ng[pre[0]]=[v[min(v)] for k,v in g.items() if any(k.startswith(p) for p in pre)]
            if len(MERGE[id_])>1:
                ng[MERGE[id_][0].split('+')[0]]=[o for o in ng[MERGE[id_][0].split('+')[0]] if '_lid' not in o.name]
        else: ng={k:[v[min(v)]] for k,v in g.items()}
        for k,obs in ng.items():
            try:
                hi=join([ev(o) for o in obs]); base(hi) if id_!='treasure_chest' else None
                big=max(hi.dimensions); t=T0.get(id_, 14000 if big>1.2 else 6000); foliage=any('alpha' in mats.get(m.name,{}) for m in hi.data.materials if m)
                if foliage: H=max(hi.dimensions.z,.1); colors(hi,lambda v,me:np.stack([np.modf(np.abs(np.sin(np.floor(v[:,0]*6)*12.9+np.floor(v[:,1]*6)*78.2+np.floor(v[:,2]*5)*37.7))*4375.5)[0],np.clip(np.hypot(v[:,0],v[:,1])*3,0,1),np.clip(v[:,2]/H,0,1)**1.4*(.35 if id_=='fir_sapling' else .6),.45+.55*np.clip(v[:,2]/H+np.hypot(v[:,0],v[:,1])*1.5,0,1)],1))
                solid(hi) if 'cliff' in id_ else None; n=tris(hi); L=[deci(hi,t)]+[deci(hi,max(q,120)) for q in ((t//4,t//18) if n>1500 else (max(n//3,60),))]
                export(L,k)
            except Exception as e: print('@@ FAIL',k,e)
        json.dump(mats,open(MJ,'w'),indent=1)
    print('@@ DONE')
