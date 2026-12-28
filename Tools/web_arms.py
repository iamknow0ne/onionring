# my own Blender arms -> compact meshes for the browser edition. Blender -b -P Tools/web_arms.py -- <out.json>
import bpy,sys,os,math,json,base64,struct
OUT=sys.argv[sys.argv.index('--')+1]; sys.argv=sys.argv[:sys.argv.index('--')]
S2=open(os.path.abspath('Tools/bl_arms2.py')).read(); S3=open(os.path.abspath('Tools/bl_arms3.py')).read()
RES=[]; MAT=dict(steel=7,dark=10,gold=17,wood=11,leather=12,cord=12,red=12,glow=19,weed=11,black=18,stone=5,bone=15,skin=12)
G=globals()
exec(S2.split("WANT=[a for a")[0],G)
def wrap(z0,z1,r,mt,turns,th=.0032):
    turns=max(3,min(turns,10)); bm=bmesh.new(); N=turns*8; R=[]
    for i in range(N+1):
        t=i/N; a=t*turns*2*math.pi; c=Vector((math.cos(a)*r,math.sin(a)*r,z0+(z1-z0)*t)); d=Vector((math.cos(a),math.sin(a),0)); R.append([bm.verts.new(c+d*(th*math.cos(q))+Vector((0,0,(z1-z0)/turns*.52*math.sin(q)))) for q in (0,math.pi*.5,math.pi*1.5)])
    for i in range(N):
        for k in (0,2): bm.faces.new((R[i][k],R[i][(k+1)%3],R[i+1][(k+1)%3],R[i+1][k]))
    return obj(bm,mt,True)
def cross_wrap(z0,z1,rx,ry,mt,turns,under):
    L=[]; bm=bmesh.new(); n=10; R=[[bm.verts.new((rx*math.cos(a),ry*math.sin(a),z)) for a in [2*math.pi*k/n for k in range(n)]] for z in(z0,z1)]
    for k in range(n): bm.faces.new((R[0][k],R[0][(k+1)%n],R[1][(k+1)%n],R[1][k]))
    bm.faces.new(R[0][::-1]); bm.faces.new(R[1]); L.append(obj(bm,under,True))
    for s in(-1,1):
        P3=[]; N=turns*8
        for i in range(N+1): a=s*i/8*2*math.pi+(0 if s>0 else math.pi); P3.append((math.cos(a)*rx*1.08,math.sin(a)*ry*1.08,z0+(z1-z0)*i/N))
        L.append(tube(P3,.0042,mt,4))
    return L
def tris(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def out(L,name):
    V=[];I=[]; seen={}
    for o in L:
        mt=o.data.materials[0].name; t=tris(o); cap=700 if mt in('steel','stone') else 260
        if t>cap:
            m=o.modifiers.new('d','DECIMATE'); m.ratio=cap/t; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
        me=o.data; me.calc_loop_triangles(); M=o.matrix_world
        cn=[tuple(c.vector) for c in me.corner_normals]
        for tr in me.loop_triangles:
            ix=[]
            for li in tr.loops:
                p=M@me.vertices[me.loops[li].vertex_index].co; n=cn[li]; k=(mt,round(p.x,5),round(p.y,5),round(p.z,5),round(n[0],2),round(n[1],2),round(n[2],2)); j=seen.get(k)
                if j is None: j=seen[k]=len(V); V.append((p.y,p.z,p.x,n[1],n[2],n[0],mt))   # web: y up the weapon, x to the edge
                ix.append(j)
            I+=ix
    RES.append(dict(n=name,v=[[round(a,5) if not isinstance(a,str) else a for a in v] for v in V],i=I)); print('@@',name,len(V),len(I)//3,sorted(set(v[6] for v in V)),[round(min(v[1] for v in V),3),round(max(v[1] for v in V),3)])
    for o in L: bpy.data.objects.remove(o)
WANT=[]
def on(n): return n not in('twin','scythe')
body2=S2.split("WANT=[a for a")[1]; body2=body2[body2.index("if on('moon')"):]; body2=body2.split("if '-prev' in sys.argv:")[0]; exec(body2,G)
body3=S3.split("def on(n): return not WANT or n in WANT")[1]; body3=body3[:body3.rindex("src=open(")]; exec(body3,G)
json.dump(RES,open(OUT,'w')); print('WROTE',OUT)
