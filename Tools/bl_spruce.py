# trees grown by rule: snow-country spruces with skirts to the ground, winter birches, and dead alders; same five meshes per tree as the scanned pines
import bpy,sys,os,json,math; sys.path.insert(0,os.path.abspath('Tools'))
import numpy as np, bl_props as P
from mathutils import Vector,Matrix
T='Assets/Gloam/Art/PropTex/'; CARD=os.path.abspath(T+'cards'); os.makedirs(CARD,exist_ok=True)
ONLY=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list('defghij')
UPV=Vector((0,0,1)); V3=Vector
# sprites on the fir twig sheet (u0,v0,u1,v1 with v up; stem at the bottom), width over height
SP=json.load(open('Tools/twig_boxes.json'))
DET=0 # 1 draws the wood with fewer sides and joints; the dice fall the same way
class B:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.m=[];s.n=[];s.mats=[]
    def mi(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def tube(s,pts,rad,k,mat,vs=1.0,us=1.0):
        if DET and k<9: st=3 if len(pts)==7 else 2; ix=sorted(set(list(range(0,len(pts),st))+[len(pts)-1])); pts=[pts[i] for i in ix]; rad=[rad[i] for i in ix]; k=max(3,k-2)
        b=len(s.v); L=0; mi=s.mi(mat); prev=None; ref=V3((1,.013,.02)) if abs((pts[1]-pts[0]).normalized().x)<.9 else V3((0,1,.02))
        for i,p in enumerate(pts):
            t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); a=(ref-t*ref.dot(t)).normalized(); c=t.cross(a); ref=a; L+=(p-prev).length if prev else 0; prev=p
            for j in range(k+1): q=j/k*2*math.pi; d=a*math.cos(q)+c*math.sin(q); s.v.append(p+d*rad[i]); s.n.append(d); s.uv.append((j/k*us,L*vs))
        for i in range(len(pts)-1):
            for j in range(k): o=b+i*(k+1)+j; s.f.append((o,o+1,o+k+2,o+k+1)); s.m.append(mi)
    def card(s,p,d,side,L,w,box,mat,droop,nr,flip=False):
        # bent card: two spans, the tip hangs
        b=len(s.v); mi=s.mi(mat); u0,v0,u1,v1=box; 
        if flip: u0,u1=u1,u0
        q=p; dd=d.copy()
        for i in range(3):
            t=i/2
            for x,u in((-.5,u0),(.5,u1)): s.v.append(q+side*(x*w)); s.uv.append((u,v0+(v1-v0)*t)); s.n.append(nr)
            dd=(dd+V3((0,0,-droop))).normalized(); q=q+dd*(L/2)
        for i in(0,1): s.f.append((b+i*2,b+i*2+1,b+i*2+3,b+i*2+2)); s.m.append(mi)
    def obj(s,name):
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in s.v],[],s.f); 
        for m in s.mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.polygons.foreach_set('material_index',s.m); u=me.uv_layers.new(name='UVMap'); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); u.data.foreach_set('uv',np.array(s.uv,'f4')[li].ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); n=np.array([tuple(x) for x in s.n],'f4'); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-4); me.normals_split_custom_set(n[li].tolist()); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def leafy(m): return 'twig' in m
def vc(H,R0):
    def f(v,me):
        h=np.clip(v[:,2]/H,0,1); r=np.hypot(v[:,0],v[:,1]); R=np.maximum(.35,R0(h)); ph=np.modf(np.abs(np.sin(np.floor(v[:,0]*2.2)*12.9+np.floor(v[:,1]*2.2)*78.2+np.floor(v[:,2]*2)*37.7))*4375.5)[0]
        tw=np.zeros(len(v),'f4'); mi=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('material_index',mi); lt=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('loop_total',lt); li=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',li); idx=[i for i,m in enumerate(me.materials) if leafy(m.name)]; tw[li[np.isin(np.repeat(mi,lt),idx)]]=1
        return np.stack([ph,np.clip(r/R,0,1)*np.where(tw>0,1,.3),h**1.7*.55+np.clip(r/R,0,1)*.05,np.where(tw>0,np.clip(.26+.8*(r/R)**1.3,0,1),np.clip(.55+.45*(r/R),0,1))],1)
    return f
def thin(o,keep,scale):
    import bmesh; c=o.copy(); c.data=o.data.copy(); bpy.context.scene.collection.objects.link(c); me=c.data; mi=np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('material_index',mi); bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); tw={i for i,m in enumerate(me.materials) if leafy(m.name)}; seen=set(); rng=np.random.default_rng(3); dl=[]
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
    bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(me); bm.free(); return c
def spruce(seed,H,R,pw,step,skirt,gap,lean,old=0):
    r=np.random.default_rng(seed); b=B(); U=r.uniform
    tr=[]; x=y=0; dx,dy=lean*math.cos(seed),lean*math.sin(seed); n=16
    for i in range(n+1): t=i/n; tr.append(V3((dx*t*(1-t)*4+x,dy*t*(1-t)*4+y,H*t-.35*(i==0)))); x+=U(-.02,.02); y+=U(-.02,.02)
    r0=.0125*H+.05; rad=[(r0*(1-i/n)**.9+.012)*(1.55 if i==0 else 1.12 if i==1 else 1) for i in range(n+1)]; b.tube(tr,rad,9,'fir_tree_01_bark',.45,2)
    at=lambda z:(lambda k,f:tr[k].lerp(tr[k+1],f))(min(n-1,int(z/H*n)),z/H*n-min(n-1,int(z/H*n)))
    prof=lambda h:R*np.clip(1-h,0,1)**pw+.10
    if old: # dead lower limbs, bare and broken
        for i in range(26): z=U(.8,skirt+.6); a=U(0,6.283); L=U(.35,1.5); d=V3((math.cos(a),math.sin(a),U(-.35,.05))); p=at(z); b.tube([p,p+d*L*.5+V3((0,0,-.03)),p+d*L+V3((0,0,-.12*L))],[.022,.014,.004],4,'fir_tree_01_dead_branches',.8,.3)
    z=skirt; k=0; ga=2.39996; a=U(0,6)
    while z<H-.15:
        h=z/H; m=int(round(U(4.6,6.4)*(1 if h<.75 else .8)))
        for j in range(m):
            a+=2*math.pi/m+U(-.22,.22); q=float(prof(h))*U(.78,1.12)*(U(.35,.8) if r.random()<gap else 1); p=at(min(H-.02,z+U(-.12,.12))); 
            # young boughs reach up, old ones hang and lift again at the tip
            up=np.interp(h,[0,.35,.7,1],[-.44,-.30,.0,.95])+U(-.08,.08); hd=V3((math.cos(a),math.sin(a),0)); N=6; pts=[p]; dv=(hd+V3((0,0,up+.12))).normalized(); sag=np.interp(h,[0,.5,1],[.16,.12,.02])
            for i in range(N): dv=(dv+V3((0,0,-sag if i<3 else sag*1.05))+V3((U(-.05,.05),U(-.05,.05),0))).normalized(); pts.append(pts[-1]+dv*q/N)
            b.tube(pts,[.006+.010*q*(1-i/N)+.004*(i==0) for i in range(N+1)],3,'fir_tree_01_dead_branches',.8,.3)
            c=max(3,int(q*10)); sd=1
            for i in range(c+1):
                u=.14+.86*i/c; e=min(N-1,int(u*N)); f=u*N-e; pp=pts[e].lerp(pts[min(N,e+1)],min(1,f)); tg=(pts[e+1]-pts[e]).normalized(); sd=-sd; sidev=tg.cross(UPV).normalized(); 
                if i==c: d=tg; ln=min(.62,q*.5+.12)*U(.85,1.1)
                else: an=U(.75,1.2)*(1-.35*u); d=(tg*math.cos(an)+sidev*sd*math.sin(an)+V3((0,0,U(-.30,-.02)))).normalized(); ln=min(.85,(q*.42*(1-u)+.30))*U(.8,1.2)
                ln*=min(1,max(.4,(1-h)*7)); sp=SP[int(r.integers(len(SP)))]; upn=sidev.cross(tg).normalized(); 
                if upn.z<0: upn=-upn
                roll=U(-.5,.5); s0=d.cross(upn).normalized(); s1=(s0*math.cos(roll)+upn*math.sin(roll)).normalized(); nr=(upn*.75+hd*.35+UPV*.35+V3((U(-.2,.2),U(-.2,.2),0))).normalized(); b.card(pp,d,s1,ln,ln*sp[4],sp[:4],'fir_tree_01_twig',U(.05,.22),nr,r.random()<.5)
                if i<c and r.random()<.75: # a second spray hangs beneath and closes the bough
                    sp=SP[int(r.integers(len(SP)))]; d2=(d*.75+V3((0,0,-U(.35,.9)))+tg*.3).normalized(); s2=d2.cross(hd).normalized(); b.card(pp,d2,s2,ln*.8,ln*.8*sp[4],sp[:4],'fir_tree_01_twig',.12,(hd*.8+UPV*.25).normalized(),False)
        z+=step*U(.75,1.3)*np.interp(h,[0,.6,1],[1.1,1,.55]); 
    p=tr[-1]; [b.card(p+V3((0,0,-.35)),V3((U(-.06,.06),U(-.06,.06),1)).normalized(),V3((math.cos(q),math.sin(q),0)),.75,.75*SP[0][4],SP[0][:4],'fir_tree_01_twig',0,(V3((-math.sin(q),math.cos(q),.5))).normalized()) for q in(0,1.05,2.1)]
    return b,H,prof
def broad(seed,H,kind):
    # leafless broadleaf: a leader that forks, limbs of three orders, then sprays of fine twigs
    r=np.random.default_rng(seed); U=r.uniform; b=B(); bark,tw=('birch_bark','birch_twig') if kind=='birch' else ('alder_bark','alder_twig'); dead=kind=='alder'; W=[0]
    def limb(p,d,L,rd,lv):
        N=[14,8,6,5][lv]; pts=[p]; dv=d.normalized(); ds=[dv]
        for i in range(N):
            j=[.05,.11,.15,.18][lv]*(1.9 if dead else 1); up=[.05,.07,.03,-.02][lv] if kind=='birch' else [.02,.05,.04,.0][lv]; g=-.10*(i/N)**2*lv if kind=='birch' else 0
            dv=(dv+V3((U(-j,j),U(-j,j),U(-j,j)*.6+up+g))).normalized(); pts.append(pts[-1]+dv*L/N); ds.append(dv)
        e=.12 if lv<3 else .3; b.tube(pts,[max(.004,rd*(1-(1-e)*i/N)**1.05)*(1.5 if lv==0 and i==0 else 1.12 if lv==0 and i==1 else 1) for i in range(N+1)],[10,6,4,3][lv],bark,.42 if kind=='birch' else .5,[1 if kind=='birch' else 2,1,.5,.3][lv])
        for q in pts: W[0]=max(W[0],math.hypot(q.x,q.y))
        if lv<3:
            M=[int(H*(1.7 if not dead else 1.3)),5 if not dead else 4,3][lv]; s0=[.24,.18,.15][lv]
            for i in range(M):
                u=s0+(1-s0)*(i+U(.1,.9))/M; k=min(N-1,int(u*N)); q=pts[k].lerp(pts[k+1],u*N-k); dd=ds[k+1]; az=U(0,6.283); o=dd.orthogonal().normalized(); o=(Matrix.Rotation(az,3,dd)@o); an=U(.55,.95) if kind=='birch' else U(.7,1.35); nl=[H*.36*(1.12-u*.85),L*.55*(1.1-u*.6),L*.6*(1.1-u*.5)][lv]*U(.7,1.2)
                if dead and r.random()<.25: nl*=.35
                limb(q,dd*math.cos(an)+o*math.sin(an),nl,max(.006,rd*(1-.86*u)*[.42,.5,.55][lv]),lv+1)
        if lv>=1 and not(dead and r.random()<.35):
            C=[0,3,2,1][lv] if not dead else [0,2,2,1][lv]
            for i in range(C):
                u=.35+.65*(i+1)/C; k=min(N-1,int(u*N)-1 if u>=1 else int(u*N)); q=pts[k+1] if u>=1 else pts[k].lerp(pts[k+1],u*N-k); dd=ds[k+1]; o=Matrix.Rotation(U(0,6.283),3,dd)@dd.orthogonal().normalized(); d=(dd+o*(.15 if u>=1 else U(.4,.8))+V3((0,0,-.45 if kind=='birch' else .05))).normalized(); s=Matrix.Rotation(U(0,3.14),3,d)@d.orthogonal().normalized(); ln=U(.9,1.6) if kind=='birch' else U(.6,1.2); h=V3((q.x,q.y,0)); b.card(q,d,s,ln,ln*.8,(.1,0,.9,1),tw,.18 if kind=='birch' else .02,((h.normalized() if h.length>.1 else V3((1,0,0)))*.6+UPV*.6).normalized(),r.random()<.5)
    limb(V3((0,0,-.3)),V3((U(-.08,.08),U(-.08,.08),1)),H*(1 if not dead else .92),.011*H+.035 if kind=='birch' else .022*H+.05,0); R=W[0]*1.05; return b,None,(lambda h:np.maximum(.4,R*np.sin(np.clip(h*1.05+.12,0,1)*np.pi)**.6))
SPEC=dict(d=lambda:spruce(11,15.5,2.75,.86,.40,.55,.08,.12),e=lambda:spruce(12,11.5,1.75,.72,.34,.35,.10,.18),f=lambda:spruce(13,20,3.1,.95,.50,3.1,.22,.30,1),g=lambda:broad(21,12.5,'birch'),h=lambda:broad(26,9.5,'birch'),i=lambda:broad(31,8.0,'alder'),j=lambda:broad(37,6.0,'alder'))
def imat(m):
    b=bpy.path.abspath; nt=m.node_tree if m.use_nodes else None
    m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); out=nt.nodes.new('ShaderNodeOutputMaterial'); im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath(T+m.name+'_albedo.png')); em=nt.nodes.new('ShaderNodeEmission'); at=nt.nodes.new('ShaderNodeVertexColor'); at.layer_name='Col'; mul=nt.nodes.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=.7; nt.links.new(im.outputs[0],mul.inputs[6]); nt.links.new(at.outputs[1],mul.inputs[7]); nt.links.new(mul.outputs[2],em.inputs[0]); sh=em.outputs[0]
    if leafy(m.name): tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(im.outputs[1],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(sh,mx.inputs[2]); sh=mx.outputs[0]
    nt.links.new(sh,out.inputs[0])
for n in (ONLY if __name__=='__main__' else []):
    bpy.ops.wm.read_homefile(use_empty=True); sc=bpy.context.scene; DET=0; b,H,prof=SPEC[n](); a=b.obj('t'); H=max(v.co.z for v in a.data.vertices); DET=1; low=SPEC[n]()[0].obj('l'); DET=0
    con=n in 'def'; c=thin(low,.46 if con else .55,1.40 if con else 1.25); e=thin(low,.17 if con else .26,2.1 if con else 1.7); sha=P.shade(low,.62 if con else .16,.22 if con else .5,big=1.4 if con else 1.1)
    def lighter(o,t): # fewer sides on the wood, cards untouched
        return P.deci(o,t) if P.tris(o)>t else o
    e=lighter(e,3600)
    for o in(a,c,e): P.colors(o,vc(H,prof))
    W=max(max(abs(v.co.x),abs(v.co.y)) for v in a.data.vertices)*1.04
    for m in bpy.data.materials: imat(m)
    for o in sc.objects: o.hide_render=True
    a.hide_render=False; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=64; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('cc',bpy.data.cameras.new('cc')); sc.collection.objects.link(cam); cam.data.type='ORTHO'; cam.data.ortho_scale=H*1.02 if H*1.02>2*W else 2*W; cam.data.clip_end=200; sc.camera=cam; sc.render.resolution_y=1024; sc.render.resolution_x=int(1024*2*W/(H*1.02)); cam.data.sensor_fit='VERTICAL'; cam.data.ortho_scale=H*1.02; sc.render.resolution_percentage=100
    for i,ang in enumerate((0,math.pi/2)): cam.location=(math.sin(ang)*60,-math.cos(ang)*60,H*.51); cam.rotation_euler=(math.pi/2,0,ang); sc.render.filepath=f'{CARD}/_fir_tree_01_{n}_{i}.png'; bpy.ops.render.render(write_still=True)
    def cardm():
        k=B(); nm='fir_card_'+n
        for i,ang in enumerate((0,math.pi/2)):
            ex=V3((math.cos(ang),math.sin(ang),0)); s=len(k.v); mi=k.mi(nm)
            for x,z,u,w in((-W,0,0,0),(W,0,1,0),(W,H*1.02,1,1),(-W,H*1.02,0,1)): k.v.append(ex*x+V3((0,0,z))); k.uv.append(((u+i)*.5,w)); k.n.append(ex*(x/W)+V3((0,0,.45)))
            k.f.append((s,s+1,s+2,s+3)); k.m.append(mi)
        o=k.obj('card'); P.colors(o,lambda v,me:np.stack([v[:,2]*0+.5,v[:,2]*0,np.clip(v[:,2]/H,0,1)**1.7*.55,v[:,2]*0+1],1)); return o
    P.export([sha,a,c,e,cardm()],'fir_'+n)
print('@@ DONE')
