import bpy,sys,os,json,random,math; sys.path.insert(0,os.path.abspath('Tools'))
import numpy as np, bl_props as P
from mathutils import Matrix,Euler
d='Tools/dl/models/grass_medium_01'; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(d+'/grass_medium_01.blend'),load_ui=False)
for m in bpy.data.materials: P.matinfo(m,d)
json.dump(P.mats,open(P.MJ,'w'),indent=1); ob={o.name:o for o in bpy.data.objects if o.type=='MESH'}
K=sorted({n[:-5] for n in ob if n.endswith('_LOD2')}); print('@@',K)
def patch(sel,lod,n,R,seed,sc_):
    r=random.Random(seed); L=[]
    for i in range(n):
        o=ob[r.choice(sel)+f'_LOD{lod}']; me=o.data.copy(); me.transform(o.matrix_basis.to_3x3().to_4x4()); v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); s=sc_*r.uniform(.8,1.35)
        me.transform(Matrix.Translation((-v[:,0].mean(),-v[:,1].mean(),-v[:,2].min()-.01))); a=r.random()*6.28; q=R*math.sqrt(r.random()); me.transform(Matrix.Translation((math.cos(a)*q,math.sin(a)*q,0))@Euler((r.uniform(-.1,.1),r.uniform(-.1,.1),r.random()*6.28)).to_matrix().to_4x4()@Matrix.Diagonal((s,s,s*r.uniform(1.1,1.7),1))); x=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(x); ph=r.random(); H=.34*sc_
        P.colors(x,lambda v,me:np.stack([v[:,2]*0+ph,np.clip(v[:,2]/H,0,1)*.35,np.clip(v[:,2]/H,0,1.3)**1.5*.28,np.clip(.35+v[:,2]/H*.8,0,1)],1)); L.append(x)
    return P.join(L)
big=[k for k in K if 'large' in k or 'tall' in k] or K; sm=[k for k in K if k not in big] or K
for nm,sel,n,R,s in(('grass_a',big,9,.62,1.25),('grass_b',big,6,.6,1.7),('grass_c',sm,14,.62,1.3)):
    a=patch(sel,2,n,R,1,s); b=P.deci(a,max(500,P.tris(a)//6)); P.export([a,b],nm)
print('@@ DONE')
