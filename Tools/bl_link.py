# one link of the star's chain: a bar bent and forge-welded, hammered flats, worn bright where it bears on the next
import bpy,sys,os,math; sys.path.insert(0,os.path.abspath('Tools'))
import numpy as np, bl_props as P
from mathutils import Vector,noise
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; iron=bpy.data.materials.new('iron')
def link(name,M,N):
    H=.75; R=1.0; per=2*math.pi*R+4*H; v=[];f=[];uv=[];ao=[]
    def path(s):
        s%=per
        if s<2*H: return Vector((-H+s,-R,0)),Vector((0,-1,0))
        s-=2*H
        if s<math.pi*R: a=-math.pi/2+s/R; return Vector((H+math.cos(a)*R,math.sin(a)*R,0)),Vector((math.cos(a),math.sin(a),0))
        s-=math.pi*R
        if s<2*H: return Vector((H-s,R,0)),Vector((0,1,0))
        s-=2*H; a=math.pi/2+s/R; return Vector((-H+math.cos(a)*R,math.sin(a)*R,0)),Vector((math.cos(a),math.sin(a),0))
    for i in range(M+1):
        s=per*i/M; c,o=path(s); weld=math.exp(-((s-H*1.2)/.16)**2); end=max(0,(abs(c.x)-H)/R)
        for j in range(N+1):
            b=2*math.pi*j/N; d=o*math.cos(b)+Vector((0,0,1))*math.sin(b); p=c+d*.26
            flat=1-.045*(1-abs(math.cos(b*4)))              # hammered to eight soft faces
            r=.27*flat*(1+.17*weld)+.016*noise.noise(p*3.1)+.009*noise.noise(p*8.3)-.012*max(0,noise.noise(p*1.7+Vector((9,2,4))))
            if math.cos(b)<-.4: r-=.045*end**6*(-math.cos(b))  # the bearing surface has worn a saddle
            v.append(c+d*r); uv.append((s/per*7,j/N*1.4)); ao.append(1-.38*max(0,-math.cos(b))*(.25+.75*end))
    for i in range(M):
        for j in range(N): a=i*(N+1)+j; f.append((a,a+N+1,a+N+2,a+1))
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(iron); me.polygons.foreach_set('use_smooth',[True]*len(f)); ul=me.uv_layers.new(name='UVMap'); li=[l.vertex_index for l in me.loops]
    for k,i in enumerate(li): ul.data[k].uv=uv[i]
    # both edges of the seam carry the same normal
    me.update(); n=np.array([w.normal[:] for w in me.vertices]).reshape(M+1,N+1,3); e=n[0]+n[-1]; n[0]=n[-1]=e; e=n[:,0]+n[:,-1]; n[:,0]=n[:,-1]=e; n/=np.linalg.norm(n,axis=2,keepdims=True); me.normals_split_custom_set_from_vertices(n.reshape(-1,3).tolist())
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o); A=np.array(ao); a=me.color_attributes.new('Col','BYTE_COLOR','CORNER'); c=np.stack([A*0+.5,A*0,A*0,A],1)[li]; a.data.foreach_set('color_srgb',c.astype('f4').ravel())
    vol=sum((me.vertices[q.vertices[0]].co.dot(q.normal))*q.area for q in me.polygons)
    if vol<0: me.flip_normals()
    print('@@',name,len(f)*2,'tris vol',vol); return o
P.export([link('a',72,16),link('b',36,10)],'ruin_link'); print('@@ DONE')
