# ten more arms. Blender -b -P Tools/bl_arms3.py -- [names] [-prev]
import os; exec(open(os.path.abspath('Tools/bl_arms2.py')).read().split("WANT=[a for a")[0])
WANT=[a for a in sys.argv[sys.argv.index('--')+1:] if a[0]!='-'] if '--' in sys.argv else []
def on(n): return not WANT or n in WANT
def mv(o,m): o.data.transform(m); return o
def disc(c,r,th,mt,ax='X',n=18): return mv(lathe([(r*.7,-th/2),(r,-th*.25),(r,th*.25),(r*.7,th/2)],mt,n),Matrix.Translation(c)@(Matrix.Rotation(math.pi/2,4,'Y') if ax=='X' else Matrix.Rotation(math.pi/2,4,'X') if ax=='Y' else Matrix.Identity(4)))
def pommel(z,r,mt='gold'): return lathe([(.003,z-r*1.5),(r*.8,z-r*1.1),(r,z-r*.2),(r*.72,z+r*.7),(r*.5,z+r)],mt,12)
def studs(L,pts,r=.006,mt='gold'):
    for p in pts: q=bmesh.new(); bmesh.ops.create_icosphere(q,subdivisions=1,radius=r); bmesh.ops.transform(q,matrix=Matrix.Translation(p),verts=q.verts); L.append(obj(q,mt,True))
if on('rapier'):   # Glass Word
    L=[blade([(.0135,0),(.0125,.10),(.0105,.45),(.0080,.80),(.0050,.96),(.0006,1.03)],'steel',.0050,.17)]
    L+=[wrap(.016,.130,.0115,'gold',30,.0015),pommel(-.004,.021),lathe([(.0125,.008),(.0135,.012),(.0125,.018)],'dark',12)]
    bm=bmesh.new(); n=36; m=9; R=[]   # the cup, pierced in rows
    for i in range(m+1):
        t=i/m; r=.010+.058*math.sin(t*math.pi*.5)**.8; z=.176-.050*t**2.2; R.append([bm.verts.new((r*math.cos(a),r*math.sin(a),z)) for a in [2*math.pi*k/n for k in range(n)]])
    for i in range(m):
        for k in range(n):
            if i in(3,5) and k%4 in(1,2): continue
            bm.faces.new((R[i][k],R[i][(k+1)%n],R[i+1][(k+1)%n],R[i+1][k]))
    o=obj(bm,'steel',True); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.0028; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.modifier_apply(modifier='s'); L.append(o); L.append(ring((0,0,.126),(0,0,1),.068,.0030,'gold',40))
    L.append(tube([(0,-.125,.150),(0,-.118,.158),(0,-.05,.152),(0,0,.150),(0,.05,.152),(0,.118,.158),(0,.125,.150)],lambda t:.0040+.0026*abs(t-.5)*2,'gold',8)); L.append(tube([(0,.062,.140),(0,.074,.10),(0,.066,.045),(0,.040,.004),(0,.012,-.012)],.0038,'gold',8)); studs(L,[(0,-.128,.149),(0,.128,.149)],.0085); out(L,'rapier')
if on('falchion'):   # Low Tide
    P=[(.012*math.sin(i/24*math.pi)-.075*(i/24)**2.4,.145+.68*i/24) for i in range(25)]
    w=lambda t:(.040+.034*t**1.6)*(1 if t<.80 else max(.02,1-((t-.80)/.20)**1.55)); th=lambda t:.0092-.0035*t
    L=[sweep(P,edge1(w,th,.36,.42),'steel')]
    for s in(-1,1): L.append(sweep([(y-.012,z) for y,z in P[1:17]],lambda t,s=s:[(s*(.0046-.0012*t),.004),(s*(.0053-.0012*t),0),(s*(.0046-.0012*t),-.004)],'dark')); studs(L,[(s*.0052,P[k][0]-.004,P[k][1]) for k in(3,5,7)],.0055)
    L+=cross_wrap(.012,.118,.0128,.0165,'cord',6,'leather'); L+=[box((0,0,.130),(.028,.034,.022),'dark',.005),pommel(-.006,.022,'dark'),ring((0,-.004,-.036),(1,0,0),.012,.0032,'gold',16)]
    L.append(tube([(0,-.085,.150),(0,-.080,.138),(0,-.04,.131),(0,0,.130),(0,.04,.129),(0,.082,.118),(0,.092,.100)],lambda t:.0066-.002*abs(t-.5)*2,'dark',8)); studs(L,[(0,-.088,.152),(0,.093,.098)],.009,'gold'); out(L,'falchion')
if on('short'):   # Page
    L=[blade([(.022,0),(.020,.06),(.024,.20),(.030,.34),(.026,.45),(.014,.54),(.0008,.60)],'steel',.0075,.150)]
    for s in(-1,1): L.append(sweep([(0,.155),(0,.30),(0,.46)],lambda t,s=s:[(s*(.0086-.004*t),.0035*(1-t)+.0005),(s*(.0094-.004*t),0),(s*(.0086-.004*t),-.0035*(1-t)-.0005)],'gold'))
    L+=[wrap(.014,.118,.0125,'red',22,.0020),lathe([(.012,.0),(.016,.006),(.012,.014)],'gold',12),lathe([(.012,.116),(.016,.122),(.013,.128)],'gold',12),box((0,0,.139),(.030,.108,.020),'gold',.006),disc((0,0,-.018),.026,.018,'gold')]; studs(L,[(s*.011,0,-.018) for s in(-1,1)],.009,'red'); studs(L,[(0,-.057,.139),(0,.057,.139)],.0095); out(L,'short')
if on('pick'):   # Crow's Toll
    L=[lathe([(.0135+.0010*math.sin(i*.6),i*.045) for i in range(19)],'wood',10,.07),wrap(.02,.22,.0150,'leather',22),lathe([(.004,-.035),(.017,-.024),(.019,-.006),(.015,.012)],'dark',8,0,0,False)]
    hz=.80; B=[(.020+.215*t,hz+.004+.030*math.sin(t*math.pi*.8)-.085*t**2) for t in [i/16 for i in range(17)]]
    L.append(sweep(B,lambda t:[(.0135*(1-t)**.8+.0006,.0*t),(.0045*(1-t)+.0004,.019*(1-t)**.7+.0006),(-.0045*(1-t)-.0004,.019*(1-t)**.7+.0006),(-.0135*(1-t)**.8-.0006,0),(-.0045*(1-t)-.0004,-.016*(1-t)**.7-.0006),(.0045*(1-t)+.0004,-.016*(1-t)**.7-.0006)],'steel'))
    L+=[box((0,0,hz),(.040,.052,.058),'dark',.006),box((0,-.055,hz+.002),(.030,.062,.032),'dark',.005),box((0,-.094,hz+.002),(.046,.022,.046),'steel',.004)]
    for a in(-1,1):
        for b in(-1,1): q=blade([(.008,0),(.006,.008),(.0006,.018)],'steel',.008,0); L.append(mv(q,Matrix.Translation((a*.012,-.104,hz+.002+b*.012))@Matrix.Rotation(math.pi/2,4,'X')))
    L.append(blade([(.009,0),(.012,.025),(.006,.075),(.0006,.115)],'steel',.007,hz+.028)); 
    for s in(-1,1): L.append(box((s*.0165,0,hz-.115),(.005,.020,.18),'dark',.0015)); studs(L,[(s*.020,0,hz-.06),(s*.020,0,hz-.13)],.0055)
    L+=[ring((0,0,hz+.031),(0,0,1),.020,.0036,'gold',18),ring((0,0,hz-.031),(0,0,1),.020,.0036,'gold',18)]; out(L,'pick')
if on('glaive'):   # Long Harvest
    L=[lathe([(.0160+.0010*math.sin(i*.41),i*.05) for i in range(33)],'wood',10,.06),lathe([(.004,-.10),(.011,-.06),(.020,-.015),(.020,.05),(.016,.06)],'dark',8,0,0,False),wrap(.60,.86,.0180,'cord',30),wrap(1.02,1.14,.0180,'red',14)]
    Z0=1.66; P=[(.030*math.sin(i/28*math.pi*.9)-.100*(i/28)**2.3,Z0+.72*i/28) for i in range(29)]; w=lambda t:(.050+.030*math.sin(min(1,t*1.25)*math.pi*.62))*(1 if t<.74 else max(.02,1-((t-.74)/.26)**1.6)); th=lambda t:.0105-.0045*t
    L.append(sweep(P,edge1(w,th,.36,.40),'steel')); L.append(sweep([(-.030,Z0+.20),(-.055,Z0+.235),(-.062,Z0+.285)],lambda t:[(.0045*(1-t)+.0005,.011*(1-t)+.0005),(-.0045*(1-t)-.0005,.011*(1-t)+.0005),(0,-.011*(1-t)-.0005)],'steel'))
    for s in(-1,1): L.append(sweep([(y-.010,z) for y,z in P[2:20]],lambda t,s=s:[(s*(.0054-.0014*t),.004),(s*(.0062-.0014*t),0),(s*(.0054-.0014*t),-.004)],'gold')); L.append(box((s*.0175,0,1.50),(.004,.018,.26),'dark',.0012)); studs(L,[(s*.020,0,1.41+.09*k) for k in range(3)],.0058)
    L+=[lathe([(.0165,1.60),(.024,1.612),(.026,1.63),(.021,1.65),(.024,1.668),(.012,1.69)],'gold',14),disc((0,0,1.65),.036,.012,'gold','Z',24)]
    for k in range(7): a=k*.9; L.append(tube([(.021*math.cos(a),.021*math.sin(a),1.60),(.046*math.cos(a+.3),.046*math.sin(a+.3),1.54),(.036*math.cos(a+.6),.036*math.sin(a+.6),1.41-.025*(k%3))],lambda t:.0055*(1-t)+.0014,'red',5))
    out(L,'glaive')
if on('trident'):   # Drowned Fork
    random.seed(5); L=[lathe([(.0155+.0012*math.sin(i*.41),i*.05) for i in range(35)],'wood',10,.07),lathe([(.004,-.09),(.013,-.05),(.019,-.01),(.017,.05)],'gold',10),wrap(.55,.86,.0175,'cord',34)]
    Z0=1.72; L+=[lathe([(.017,Z0-.10),(.024,Z0-.09),(.021,Z0-.05),(.026,Z0-.02),(.022,Z0+.02),(.014,Z0+.05)],'gold',12),lathe([(.0185,Z0-.24),(.022,Z0-.23),(.0185,Z0-.10)],'dark',10)]
    def tine(P,r): return sweep(P,lambda t:[(r*(1-.55*t)*math.cos(a),r*(1-.55*t)*math.sin(a)) for a in [math.pi/3*k for k in range(6)]],'steel')
    for s in(-1,1): L.append(tine([(0,Z0),(s*.030,Z0+.012),(s*.070,Z0+.030),(s*.094,Z0+.075),(s*.096,Z0+.15),(s*.088,Z0+.26)],.0105)); L.append(mv(blade([(.004,0),(.021,.018),(.012,.060),(.0006,.105)],'steel',.0068,0),Matrix.Translation((0,s*.088,Z0+.25))@Matrix.Rotation(s*.06,4,'X')))
    L.append(tine([(0,Z0),(0,Z0+.10),(0,Z0+.33)],.0120)); L.append(blade([(.004,0),(.026,.022),(.015,.080),(.0006,.140)],'steel',.0080,Z0+.32))
    for s in(-1,1): L.append(tube([(0,s*.010,Z0+.02),(0,s*.034,Z0+.055),(0,s*.040,Z0+.10),(0,s*.018,Z0+.135),(0,s*.004,Z0+.12)],lambda t:.0050-.002*t,'gold',7))
    for k in range(26): a=random.uniform(0,6.28); z=random.uniform(Z0-.75,Z0-.10); r=.0175; q=bmesh.new(); bmesh.ops.create_cone(q,segments=6,radius1=random.uniform(.005,.010),radius2=.002,depth=.009,cap_ends=True); bmesh.ops.transform(q,matrix=Matrix.Translation((r*math.cos(a),r*math.sin(a),z))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y'),verts=q.verts); L.append(obj(q,'bone',True))
    for k in range(5): a=k*1.3; L.append(tube([(.02*math.cos(a),.02*math.sin(a),Z0-.09),(.04*math.cos(a+.6),.04*math.sin(a+.6),Z0-.20),(.024*math.cos(a+1.3),.024*math.sin(a+1.3),Z0-.36-.05*(k%2))],lambda t:.0042*(1-t)+.0012,'weed',5))
    out(L,'trident')
if on('censer'):   # the Choir's Censer: a lantern on a rod, and something still alight in it
    L=[lathe([(.0125,i*.05) for i in range(12)],'dark',10),wrap(.02,.20,.0140,'leather',22),lathe([(.003,-.05),(.014,-.036),(.019,-.014),(.014,.010)],'gold',10),lathe([(.0125,.52),(.021,.535),(.017,.55),(.024,.565),(.012,.58)],'gold',12)]
    zc=.675; L.append(lathe([(.012,zc-.095),(.040,zc-.088),(.052,zc-.070),(.050,zc-.060)],'gold',16)); L.append(lathe([(.050,zc+.058),(.054,zc+.066),(.040,zc+.090),(.024,zc+.112),(.016,zc+.140),(.006,zc+.175),(.001,zc+.200)],'gold',8,0,0,False)); q=bmesh.new(); bmesh.ops.create_icosphere(q,subdivisions=2,radius=.030); L.append(obj(q,'glow',True)); mv(L[-1],Matrix.Translation((0,0,zc)))
    for k in range(8): a=k*math.pi/4; c,s=math.cos(a),math.sin(a); L.append(tube([(.047*c,.047*s,zc-.062),(.060*c,.060*s,zc-.02),(.061*c,.061*s,zc+.02),(.049*c,.049*s,zc+.062)],.0046,'gold',7)); L.append(mv(blade([(.010,0),(.013,.012),(.006,.034),(.0006,.052)],'steel',.0060,0),Matrix.Translation((.060*c,.060*s,zc))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(math.pi/2,4,'Y')))
    for z in(-.022,.022): L.append(ring((0,0,zc+z),(0,0,1),.0605,.0030,'gold',32))
    for k in range(3): a=k*2.09; P3=[(.050*math.cos(a),.050*math.sin(a),zc-.07),(.075*math.cos(a+.2),.075*math.sin(a+.2),zc-.13),(.052*math.cos(a+.5),.052*math.sin(a+.5),zc-.17),(.018*math.cos(a+.6),.018*math.sin(a+.6),zc-.12)]; L.append(tube(P3,.0026,'dark',6))
    out(L,'censer')
if on('cleaver'):   # Butcher's Psalm
    L=[lathe([(.0165+.001*math.sin(i*.7),i*.045) for i in range(12)],'wood',12,.05),wrap(.03,.42,.0185,'leather',38),lathe([(.004,-.06),(.024,-.046),(.028,-.020),(.022,.010)],'dark',8,0,0,False),ring((0,0,-.085),(1,0,0),.022,.0050,'dark',18)]
    Z0=.50; H=1.02; n=26; bm=bmesh.new(); rows=[]; random.seed(12)
    for i in range(n+1):
        t=i/n; z=Z0+H*t; back=-.085-.010*math.sin(t*3); front=.135+.075*t-.02*math.sin(t*9)*.3+random.uniform(-.004,.004); 
        if t<.06: front*=.55+7.5*t
        if t>.93: back+=.9*(t-.93)
        th=.0125-.004*t; rows.append([bm.verts.new(p) for p in((0,front,z),(th*.5,front-.055,z),(th*.62,back+.012,z),(th*.42,back,z),(-th*.42,back,z),(-th*.62,back+.012,z),(-th*.5,front-.055,z))])
    for i in range(n):
        for k in range(7): bm.faces.new((rows[i][k],rows[i][(k+1)%7],rows[i+1][(k+1)%7],rows[i+1][k]))
    bm.faces.new(rows[0][::-1]); bm.faces.new(rows[-1]); L.append(obj(bm,'steel',False))
    for s in(-1,1):
        L.append(ring((s*.004,-.010,Z0+H*.84),(1,0,0),.034,.0060,'dark',22)); L.append(disc((s*.0052,-.010,Z0+H*.84),.028,.004,'black')); L.append(box((s*.0085,-.050,Z0+.40),(.006,.040,.62),'dark',.002)); studs(L,[(s*.0125,-.050,Z0+.14+.13*k) for k in range(5)],.0095); L.append(box((s*.0115,.01,Z0+.045),(.012,.17,.075),'dark',.004)); studs(L,[(s*.018,y,Z0+.045) for y in(-.05,.01,.07)],.0095,'gold')
        for k in range(3): L.append(tube([(s*.0075,.02+.045*k,Z0+.30+.10*k),(s*.0078,.05+.045*k,Z0+.36+.10*k)],.0018,'dark',5))
    out(L,'cleaver')
if on('fists'):   # Bare Argument: straps, iron, and an opinion
    L=[]
    for k in range(4): z=.047-.0315*k; L.append(box((0,.030,z),(.030,.026,.0285),'dark',.006)); L.append(mv(blade([(.0105,0),(.0095,.010),(.0006,.034)],'steel',.0105,0),Matrix.Translation((0,.042,z))@Matrix.Rotation(-math.pi/2,4,'X')))
    L+=[tube([(0,-.004,z) for z in(-.066,-.03,.03,.066)],.0120,'leather',12),box((.022,-.018,0),(.008,.070,.120),'dark',.004),box((.027,-.018,0),(.004,.040,.082),'gold',.006)]
    for s in(-1,1): L.append(tube([(0,.020,s*.066),(.006,-.020,s*.070),(.006,-.052,s*.040),(.004,-.056,0)],.0068,'leather',8))
    for k in range(3): L.append(ring((.004,-.062-.022*k,0),(0,1,0),.040-.002*k,.0070,'leather',22))
    studs(L,[(.031,-.018+y,z) for y in(-.022,.022) for z in(-.045,0,.045)],.0060); out(L,'fists')
if on('lance'):   # Road's End
    L=[lathe([(.0175,0),(.0190,.10),(.0175,.24)],'wood',12),wrap(.05,.21,.0195,'leather',16),lathe([(.004,-.42),(.020,-.40),(.030,-.30),(.026,-.12),(.019,-.02),(.0175,.02)],'wood',12),lathe([(.004,-.46),(.018,-.45),(.023,-.42),(.021,-.39)],'dark',12)]
    L.append(lathe([(.030,.27),(.105,.245),(.118,.250),(.110,.268),(.060,.330),(.034,.42)],'steel',20)); L.append(ring((0,0,.250),(0,0,1),.116,.0050,'gold',40)); studs(L,[(.088*math.cos(k*.785),.088*math.sin(k*.785),.262) for k in range(8)],.0085)
    L.append(lathe([(.034-.018*t,.40+1.62*t) for t in [i/20 for i in range(21)]],'wood',12,.03))
    for k in range(3): z0=.52+.42*k; P3=[]; [P3.append(((.0345-.018*((z0-.40+.34*i/28)/1.62))*math.cos(i*.45),(.0345-.018*((z0-.40+.34*i/28)/1.62))*math.sin(i*.45),z0+.34*i/28)) for i in range(29)]; L.append(tube(P3,.0052,'red',6))
    for z in(.46,.90,1.34,1.80): r=.034-.018*(z-.40)/1.62; L.append(lathe([(r,z-.012),(r+.005,z-.006),(r+.005,z+.006),(r,z+.012)],'dark',14))
    L+=[lathe([(.0165,1.98),(.022,1.99),(.021,2.05),(.012,2.08)],'dark',10),blade([(.012,0),(.024,.05),(.021,.12),(.012,.21),(.0006,.30)],'steel',.0120,2.04)]
    bm=bmesh.new(); n=12; V=[[bm.verts.new((.004*math.sin(i*1.1+j),.020+.30*i/n+.0,1.88-.16*j*(1-i/n)-.05*i/n+.018*math.sin(i*.9))) for j in(0,.5,1)] for i in range(n+1)]
    for i in range(n):
        for j in range(2): bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
    o=obj(bm,'red',True); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.003; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='s'); L.append(o); out(L,'lance')
src=open(os.path.abspath('Tools/bl_arms2.py')).read(); exec("if '-prev' in sys.argv:"+src.split("if '-prev' in sys.argv:")[1].replace("arms2.jpg","arms3.jpg").replace("glow=(1,.7,.35,0,.5)","glow=(1,.7,.35,0,.5),weed=(.05,.10,.05,0,.9),black=(.005,.005,.005,0,1)"))
