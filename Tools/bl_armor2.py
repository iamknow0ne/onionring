# three more ways to dress: scale, bone, gilt. Blender -b -P Tools/bl_armor2.py
import os; exec(open(os.path.abspath('Tools/bl_armor.py')).read().split("def exp(l,name):")[0])
N0=len(PC); r=random.Random(77)
def grid(A,B,tree,n,m,off,rad=None,sm=10,front=Vector((0,-1,0)),R=.45,maxr=9):   # a smooth skin over the body: P(t,a) and the outward way there
    k,s,f=basis(A,B,front); G=np.zeros((m+1,n))
    for i in range(m+1):
        c=A+(B-A)*(i/m)
        for j in range(n):
            a=-pi+2*pi*j/n; d=f*math.cos(a)+s*math.sin(a)
            if rad: G[i,j]=rad(i/m,a); continue
            h=tree.ray_cast(c+d*R,-d,R); G[i,j]=(h[0]-c).length if h[0] else np.nan
    G=np.minimum(np.nan_to_num(G,nan=np.nanmedian(G)),maxr)
    if not rad:
        for _ in range(sm): G=np.maximum(G,(np.roll(G,1,1)+np.roll(G,-1,1))/2)
        for _ in range(4): G=np.vstack([G[:1],(G[:-2]+2*G[1:-1]+G[2:])/4,G[-1:]]); G=(np.roll(G,1,1)+2*G+np.roll(G,-1,1))/4
    def P_(t,a):
        x=min(max(t,0),1)*m; i=min(int(x),m-1); u=x-i; y=((a+pi)/(2*pi)*n)%n; j=int(y); w=y-j; q=(j+1)%n
        rr=(G[i,j]*(1-w)+G[i,q]*w)*(1-u)+(G[i+1,j]*(1-w)+G[i+1,q]*w)*u+off(t,a); d=f*math.cos(a)+s*math.sin(a); return A+(B-A)*t+d*rr,d
    return P_
def scales(name,P_,rows,cols,t0,t1,down,ln,wd,lift=.010,mir=False,keep=None,flat=.0025):   # rows of single scales, each lapped over the one below it; `down` is which way they hang
    V=[];F=[];U=[]
    for i in range(rows):
        t=t0+(t1-t0)*i/(rows-1); n=cols(t) if callable(cols) else cols
        for j in range(n):
            a=-pi+2*pi*(j+.5*(i%2))/n; a=(a+pi)%(2*pi)-pi
            if keep and not keep(t,a): continue
            c,o=P_(t,a); c2,_=P_(t,a+.05); s_=(c2-c).normalized(); d=(Vector(down)-o*Vector(down).dot(o)).normalized(); s_=(s_-d*s_.dot(d)).normalized(); l=ln*r.uniform(.94,1.08); w=wd*r.uniform(.95,1.05); tw=r.uniform(-.05,.05); d=(d+s_*tw).normalized(); b=len(V); u=r.random()*3
            for q,ww,h in((0,.80,0),(.34,1,.35),(.68,.86,.72),(1,.10,1)): m=c+d*l*q+o*(flat+lift*h*.55); V+=[tuple(m-s_*w*ww),tuple(m+o*(.0050*(1-abs(q-.45)))),tuple(m+s_*w*ww)]; U+=[(u,q*.09),(u+.03,q*.09),(u+.06,q*.09)]
            for k in range(3): q=b+k*3; F+=[(q,q+1,q+4,q+3),(q+1,q+2,q+5,q+4)]
    # outward winding
    p=[Vector(V[x]) for x in F[0]]; 
    raw(name,V,F,U,0,32,mir)
def tidy(k0):   # every scale must face out
    for o in PC[k0:]:
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
# ======== scale: the hide of something that burned
TA,TB=Vector((0,.018,.985)),Vector((0,.034,1.515)); TP=grid(TA,TB,torso,72,30,lambda t,a:.017+.010*max(0,math.cos(a))*g(t,.62,.30),sm=16)
scales('scalecoat__skin__scale',TP,15,lambda t:30,.03,.985,(0,0,-1),.058,.0235,.013)
SP=grid(Vector((0,.012,1.06)),Vector((0,.014,.70)),torso,72,14,lambda t,a:.0,rad=lambda t,a:.168+.020*abs(math.sin(a))+.085*t+folds(t,a,8,.012,3))
scales('scaleskirt__skirt__scale',SP,9,lambda t:int(30+8*t),.04,.92,(0,0,-1),.066,.0245,.030,keep=lambda t,a:abs(a)>.10+.30*t); shell('scalelining__skirt__leather',Vector((0,.012,1.07)),Vector((0,.014,.69)),torso,64,14,lambda t,a:-.006+folds(t,a,8,.012,3),rad=lambda t,a:.166+.020*abs(math.sin(a))+.085*t,rim=0,thick=.003,ln=ragged(6,.05),keep=lambda t,a:not(t>.05 and abs(a)<.07+.28*t),sharp=70)
sh=lambda t,a:.075-.012*t+.018*g(t,.15,.2); AP=grid(ua+ad*-.045+Z*.016,ua+ad*.215,armL,40,10,lambda t,a:0,rad=lambda t,a:.066+.040*(1-t)**1.2+.018*max(0,math.cos(a))*(1-t),front=Z)
scales('scalearm_l__LeftUpperArm*.75+LeftShoulder*.25__scale',AP,8,15,.02,.94,tuple(ad),.056,.0230,.013,mir=True)
LP=grid(la+fd*.030,ha-fd*.018,armL,36,10,lambda t,a:.012+.008*(1-t)); scales('scalecuff_l__LeftLowerArm__scale',LP,8,12,.0,.92,tuple(fd),.046,.0195,.010,mir=True)
QP=grid(ul+td*.10,ll-td*.02,legsL,40,12,lambda t,a:.014,sm=8); scales('scaleleg_l__LeftUpperLeg__scale',QP,8,16,.02,.93,(0,0,-1),.056,.0230,.011,mir=True,keep=lambda t,a:t>.12 or abs(a)<2)
KP=grid(ll+sd*.045,ft+sd*-.02,legsL,36,14,lambda t,a:.014+.006*g(a,0,.4),sm=8,maxr=.10); scales('scaleshin_l__LeftLowerLeg__scale',KP,10,12,.02,.93,(0,0,-1),.050,.0215,.011,mir=True)
for i,(q,rr) in enumerate(((.010,.040),(.085,.034),(.155,.028))): cone(f'scalespur{i}_l__LeftUpperArm*.75+LeftShoulder*.25__horn',ua+ad*q+Z*(.088-.018*i),ua+ad*(q+.050)+Z*(.088-.018*i+.066-.012*i)+Y*.030,rr*.62,9,1.5,True,(0,.0,.012),6,.85)
for i,q in enumerate((.10,.42,.70)): cone(f'scaleelb{i}_l__LeftLowerArm__horn',la+fd*(.045+q*.16)+Y*(.047-.006*i),la+fd*(.020+q*.16)+Y*(.108-.014*i),.0135,8,1.3,True,(0,0,.006),5,.85)
# the helm: the head of the thing, its brow ridges and its crest
DH=sup(.112,.138,.156,.24,2.3); da=lambda v,a:.010+.052*g(a,0,.36)*g(v,.30,.24)+.030*g(a,0,.22)*g(v,.10,.16)+.016*g(abs(a),.48,.14)*g(v,.42,.12)+.020*g(abs(a),pi,.5)*max(0,-v)
dome('drakehelm__Head__plate_scale',DH,-.95,pi/2-.001,n=84,m=44,add=da,keep=lambda v,a:not(abs(a)<.86-.30*max(0,-v) and v<.06),sharp=60)
def dhp(t,a): v=-.80+t*(pi/2+.62); r_,d=DH(v,a); return hc+d*(r_+da(v,a)+.001),d
scales('drakescales__Head__scale',dhp,13,lambda t:max(9,int(26*math.cos(-.80+t*(pi/2+.62))**.8)+4),0,.93,(0,.75,-.65),.040,.0175,.009,keep=lambda t,a:not(abs(a)<1.02 and t<.52) and not(abs(a)<.52 and t<.72))
for i in range(8):
    v=.62+i*.205; vv=min(v,pi/2); a=0 if v<pi/2 else pi; w=v if v<pi/2 else pi-v; r_,d=DH(w,a); c=hc+d*(r_+da(w,a)-.006); h=.030+.040*math.sin(min(1,(i+1)/6)*pi*.62); cone(f'drakecrest{i}__Head__horn',c,c+d*h+Y*(h*.95),.0125-.0007*i,8,.55,False,(0,-.004,.010),5,.8)
for i,(a,v,l,z_) in enumerate(((.78,.44,.135,.055),(1.02,.18,.105,.018),(1.20,-.10,.080,-.018))): r_,d=DH(v,a); c=hc+d*(r_+da(v,a)-.010); cone(f'drakehorn{i}_l__Head__horn',c,c+Vector((l*.34,l*1.0,z_)),.0195-.003*i,10,1,True,(.012,0,-.016),9,.85)
L=[]
for s_ in(-1,1):
    for k in range(7): a=s_*(.10+.115*k); r_,d=DH(.02,a); c=hc+d*(r_+da(.10,a)-.004)+Z*(.010-.004*k*0); l=(.040,.030,.024,.030,.020,.017,.014)[k]; L.append(rod([c,c-Z*l*.55+d*.002,c-Z*l+d*-.004],lambda t:.0058*(1-t)+.0005,6))
raw('draketeeth__Head__bone',*merge(L),0,60)
for s_ in(1,): r_,d=DH(.30,.47); c=hc+d*(r_+da(.30,.47)-.002); dome('drakeeye_l__Head__ember',sup(.013,.013,.0095,.0095),-pi/2+.05,pi/2-.05,n=12,m=6,c=c,thick=0,rim=0); q=PC[-1]; raw('drakeeye_r__Head__ember',[(-v.co.x,v.co.y,v.co.z) for v in q.data.vertices],[tuple(p.vertices)[::-1] for p in q.data.polygons],[(0,0)]*len(q.data.vertices),0,60)
tidy(N0); N1=len(PC)
# ======== bone: ribs over a black coat, a stag's skull, somebody's forearms
def flat(P3,w,th,out,n=8):   # a rib: a flattened rod whose broad face looks outward
    V=[];F=[];U=[];N=len(P3);ln=0
    for i,p in enumerate(P3):
        t=(P3[min(N-1,i+1)]-P3[max(0,i-1)]).normalized(); o=out(p); o=(o-t*o.dot(t)).normalized(); s_=t.cross(o); x=i/(N-1); ww=w(x) if callable(w) else w; ln+=(p-P3[i-1]).length if i else 0
        for k in range(n): a=2*pi*k/n; V.append(tuple(p+s_*math.cos(a)*ww+o*math.sin(a)*(th*(.6+.4*ww/.012)))); U.append((k*.006,ln))
    for i in range(N-1):
        for k in range(n): F.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    F+=[tuple(range(n))[::-1],tuple((N-1)*n+k for k in range(n))]; return V,F,U
of=lambda p:Vector((p.x,p.y-.026,0)).normalized(); BP=grid(TA,TB,torso,72,30,lambda t,a:.019+.012*max(0,math.cos(a))*g(t,.65,.3),sm=16); hgt=TB.z-TA.z
def bp(z,a): return BP((z-TA.z)/hgt,a)[0]
L=[]
for k in range(8):
    z0=1.455-.043*k; z1=z0-.060-.012*k; af=.10 if k<5 else .30+.16*(k-5); P3=[]
    for i in range(22): t=i/21; a=af+(pi-.10-af)*(1-t); z=z0+(z1-z0)*(1-abs(1-t*1.0))**1.35+.010*math.sin(t*pi); P3.append(bp(z,a))
    L.append(flat(P3,lambda x:.0118*(.62+.38*math.sin(min(1,x*1.15)*pi)) ,.0060,of))
raw('ribs_l__skin__bone',*merge(L),0,50,True)
L=[flat([bp(1.455-.012*i,0)+Vector((0,-.004,0)) for i in range(19)],lambda x:.021*(1-.35*x)*(1.25 if x<.12 else 1)*(1+.16*math.cos(x*38)),.0085,of,10)]; raw('sternum__skin__bone',*merge(L),0,50)
L=[]
for i in range(13): z=1.500-.036*i; c=bp(z,pi)+Vector((0,.004,0)); L.append(rod([c+Z*.013,c+Z*.006,c-Z*.006,c-Z*.013],lambda t:.0145,9)); L.append(rod([c+Y*.006,c+Y*.030-Z*.006,c+Y*(.050+.012*math.sin(i*.35))-Z*.020],lambda t:.0080*(1-t)+.0012,7)); [L.append(rod([c+X*s_*.010,c+X*s_*.030+Y*.004+Z*.004,c+X*s_*.044+Z*.002],lambda t:.0060*(1-t)+.0015,6)) for s_ in(-1,1)]
raw('spine__skin__bone',*merge(L),0,50)
L=[]
for s_ in(1,): L.append(flat([Vector((.012+.165*t,.030-.125*math.sin((1-t)*1.45)*.88-.012,1.515+.016*math.sin(t*pi)+.012*t)) for t in [i/12 for i in range(13)]],lambda x:.0105*(1.2-.4*math.sin(x*pi)),.0075,lambda p:Vector((0,-.5,1)).normalized()))
raw('collar_l__UpperChest*.6+LeftShoulder*.4__bone',*merge(L),0,50,True)
# a skull on each shoulder
def skull(C,ax,up,s,holes=True):
    x_=up.cross(ax).normalized(); L_=[]; K2=sup(.50,.62,.52,.50,2.2)
    def w(q): return C+(x_*q.x-ax*q.y*1.0+up*q.z)*s
    V=[];F=[];U=[]; n,m=30,20; ok={}
    for i in range(m+1):
        v=-1.05+(pi/2+1.045)*i/m
        for j in range(n): a=-pi+2*pi*j/n; r_,d=K2(v,a); r_*=1-.20*g(abs(a),1.15,.35)*g(v,-.35,.4)-.10*g(abs(a),1.0,.3)*g(v,.05,.3)+.07*g(a,0,.9)*g(v,.22,.10); r_*=1-.12*max(0,math.cos(a))*g(v,-.9,.35); V.append(tuple(w(Vector((d.x,d.y,d.z))*r_))); U.append((a*.05,v*.05)); ok[(i,j)]=not(((abs(a)-.42)/.23)**2+((v+.02)/.19)**2<1) and not(abs(a)<.13-.25*max(0,v+.33) and -.50<v<-.24)
    for i in range(m):
        for j in range(n):
            q=(j+1)%n
            if ok[(i,j)] and ok[(i,q)] and ok[(i+1,j)] and ok[(i+1,q)]: F.append((i*n+j,i*n+q,(i+1)*n+q,(i+1)*n+j))
    T_=[rod([w(Vector((math.sin(b)*.27,-math.cos(b)*.46,-.44))),w(Vector((math.sin(b)*.27,-math.cos(b)*.47,-.58)))],.030*s,5) for b in [-.75+.15*k for k in range(11)]]
    D_=[]
    for i in range(7):
        for j in range(12): b=2*pi*j/12; v=-1.2+2.7*i/6; D_.append(tuple(w(Vector((math.sin(b)*math.cos(v),-math.cos(b)*math.cos(v),math.sin(v)))*.36)))
    DF=[(i*12+j,i*12+(j+1)%12,(i+1)*12+(j+1)%12,(i+1)*12+j) for i in range(6) for j in range(12)]; return (V,F,U),T_,(D_,DF,[(0,0)]*len(D_))
sk,tt,dk=skull(ua+ad*.022+Z*.066,(ad*.86-Y*.42+Z*.10).normalized(),(Z*.92-ad*.22).normalized(),.128); raw('bonepauld_l__LeftUpperArm*.55+LeftShoulder*.45__bone',*sk,.004,50,True); raw('bonepteeth_l__LeftUpperArm*.55+LeftShoulder*.45__bone',*merge(tt),0,50,True); raw('bonepdark_l__LeftUpperArm*.55+LeftShoulder*.45__black',*dk,0,60,True)
L=[]   # long bones strapped along the arm and the shin
def longbone(a_,b_,rr): return rod([a_.lerp(b_,t) for t in(0,.03,.08,.16,.32,.5,.68,.84,.92,.97,1)],lambda t:rr*(.62+.75*g(t,0,.09)+.75*g(t,1,.09)),9)
for b in(-.95,-.32,.32,.95): c0,_=LP(.02,b); c1,_=LP(.93,b); L.append(longbone(c0+(_)*.004,c1+(_)*.004,.0125))
raw('bonearm_l__LeftLowerArm__bone',*merge(L),0,50,True); L=[]
for t in(.20,.62,.84): shell(f'boneband{int(t*100)}_l__LeftLowerArm__leather',(la+fd*.030).lerp(ha-fd*.018,t-.030),(la+fd*.030).lerp(ha-fd*.018,t+.030),armL,30,2,lambda t,a:.0225+.010*max(0,math.cos(a)),sm=10,mir=True,rim=.001,thick=.003)
for b in(-.62,0,.62): c0,_=KP(.02,b); c1,_=KP(.90,b); L.append(longbone(c0+_*.006,c1+_*.006,.0150 if b==0 else .0125))
raw('boneshin_l__LeftLowerLeg__bone',*merge(L),0,50,True)
for t in(.18,.55,.85): shell(f'bonestrap{int(t*100)}_l__LeftLowerLeg__leather',(ll+sd*.045).lerp(ft-sd*.02,t-.028),(ll+sd*.045).lerp(ft-sd*.02,t+.028),legsL,30,2,lambda t,a:.0215+.020*max(0,math.cos(a)),sm=10,mir=True,rim=.001,thick=.003,maxr=.12)
sk,tt,dk=skull(ll+Vector((0,-.050,.010)),Vector((0,-1,.10)).normalized(),Z,.094); raw('boneknee_l__LeftLowerLeg*.5+LeftUpperLeg*.5__bone',*sk,.003,50,True); raw('bonekdark_l__LeftLowerLeg*.5+LeftUpperLeg*.5__black',*dk,0,60,True)
L=[]   # finger bones laid over the glove
for f_ in range(4):
    c0=ha+fd*.030+Y*(-.030+.020*f_)+Z*.026; L.append(longbone(c0,c0+fd*.052-Z*.002,.0062))
raw('bonehand_l__LeftHand__bone',*merge(L),0,50,True)
L=[]   # a string of small bones at the belt
for i in range(17): a=-1.9+3.8*i/16; c=Vector((math.sin(a)*.196,.012-math.cos(a)*.182,1.035)); l=.050+.030*((i*7)%5)/4; L.append(longbone(c,c-Z*l+Vector((math.sin(a),-math.cos(a),0))*.012,.0062))
raw('bonebelt__Hips__bone',*merge(L),0,50)
# the stag
SK=sup(.108,.134,.146,.16,2.2); sa=lambda v,a:.010+.150*g(a,0,.27)*g(v,-.42,.34)+.060*g(a,0,.30)*g(v,-.10,.25)+.010*g(abs(a),.52,.14)*g(v,.20,.14)
dome('stagskull__Head__bone',SK,-.98,pi/2-.001,n=96,m=52,a0=-pi,a1=pi,add=sa,keep=lambda v,a:abs(a)<1.55+.7*max(0,v) and not(((abs(a)-.50)/.17)**2+((v-.03)/.13)**2<1) and not(abs(a)<.085 and -.70<v<-.50) and not(v<-.62 and abs(a)>.42) and not(v<-.35 and abs(a)>.95),thick=.005,sharp=55)
L=[]
for s_ in(-1,1):
    for k in range(6): a=s_*(.16+.035*k); v=-.80+.030*k; r_,d=SK(v,a); c=hc+d*(r_+sa(v,a)-.004)-Z*.0; L.append(rod([c+Z*.004,c-Z*.017],.0052,5))
raw('stagteeth__Head__bone',*merge(L),0,50)
base=hc+Vector((.056,.012,.128)); main=[base,base+Vector((.030,.030,.060)),base+Vector((.090,.062,.120)),base+Vector((.155,.062,.190)),base+Vector((.190,.030,.275)),base+Vector((.182,-.010,.355))]
def sm3(P_,n): 
    P_=[Vector(p) for p in P_]
    for _ in range(n): Q=[P_[0]]; [Q.extend([P_[i].lerp(P_[i+1],.25),P_[i].lerp(P_[i+1],.75)]) for i in range(len(P_)-1)]; Q.append(P_[-1]); P_=Q
    return P_
M=sm3(main,2); an=lambda R0:lambda t:R0*(1-t*.80)*(1+.10*math.sin(t*60)); L=[rod(M,an(.0150),9),rod([base-Z*.014,base,base+Z*.008],.0205,10)]
for i,tip in((3,(.030,-.080,.045)),(8,(.050,-.055,.090)),(12,(-.020,.070,.105)),(16,(.070,.035,.070))): c=M[min(i,len(M)-1)]; q=c+Vector(tip); L.append(rod(sm3([c,c.lerp(q,.5)+Vector((.012,0,-.014)),q],2),an(.0098),7))
raw('antler_l__Head__horn',*merge(L),0,50,True)
tidy(N1); N2=len(PC)
# ======== gilt: fluted plate, a face behind a sun
def fl(t,a,k=22,h=.0035): return h*abs(math.sin(a*k*.5))
shell('giltcuirass__skin__plate_gilt',Vector((0,.018,1.055)),Vector((0,.034,1.505)),torso,132,34,lambda t,a:cuo(t,a)+.002+.0045*abs(math.sin((a)*9))*g(t,.18,.22)-.002,sm=14,smz=5,rim=.006)
L=[]; sun=Vector((0,0,1.345)); 
def onc(x,z): a=math.atan2(x,.16); q,d=TP((z-TA.z)/hgt,a); return q+d*.024
for k in range(24):
    b=2*pi*k/24; l=.100 if k%2==0 else .068; P3=[onc(math.sin(b)*q,sun.z+math.cos(b)*q) for q in [.032+(l-.032)*i/7 for i in range(8)]]; L.append(flat(P3,lambda x:.0072*(1-x)+.0008,.0050,of,6))
L.append(flat([onc(math.sin(b)*.027,sun.z+math.cos(b)*.027) for b in [2*pi*k/28 for k in range(29)]],.0050,.0055,of,8)); L.append(flat([onc(0,sun.z+.020-.0057*i) for i in range(8)],lambda x:.0200*math.sin(max(.06,min(.94,x))*pi)**.6,.0050,of,8)); raw('sunburst__skin__trim',*merge(L),0,50)
for i in range(3): cap(f'giltpauld{i}_l__LeftUpperArm*{.40+.18*i:.2f}+LeftShoulder*{.60-.18*i:.2f}__plate_gilt',ua+ad*(-.010+.048*i)+Z*(.008-.004*i),(Z*.92+ad*.55) if i==0 else (Z*.75+ad*.85),.130-.009*i,1.36 if i==0 else 1.26,84,10,sx=1.06,sz=.92,flare=.13,mir=True,nz=0)
# three upswept feathers of plate on each shoulder
L=[]
for i in range(4):
    c=ua+ad*(-.030+.016*i)+Z*(.105-.004*i)+Y*(-.040+.034*i); q=c+ad*(.050+.030*i)+Z*(.115-.014*i)+Y*(.030+.020*i); P3=sm3([c-Z*.02,c+Z*.045+ad*.004,q],2); L.append(flat(P3,lambda x:.0200*math.sin(max(.10,min(.97,.25+.75*x))*pi)**.7+.0006,.0035,lambda p:(X*.75-Y*.55).normalized(),8))
raw('giltwing_l__LeftUpperArm*.35+LeftShoulder*.65__trim',*merge(L),0,50,True)
for i in range(3): shell(f'giltfauld{i}__Hips__plate_gilt',Vector((0,.012,1.075-i*.052)),Vector((0,.012,1.003-i*.052)),torso,120,5,lambda t,a,i=i:.030+.012*i-.010*t+.0035*abs(math.sin(a*11)),sm=18,rim=.004)
G2=sup(.107,.134,.152,.25,2.4); dome('gilthelm__Head__plate_gilt',G2,-1.02,pi/2-.001,n=112,m=54,add=lambda v,a:.010+.012*g(a,0,.05)*(1 if v>.2 else 0)+.0035*abs(math.sin(a*11))*max(0,v)*(1 if abs(a)>.12 else 0)+.012*max(0,-math.cos(a))*max(0,-v-.55),keep=lambda v,a:v>.10 or abs(a)>1.02)
# the mask: a calm face
def mf(v,a): return .010+.030*g(a,0,.13)*g(v,-.20,.22)*(1 if v<.05 else 1)+.012*g(a,0,.09)*g(v,.0,.16)+.010*g(abs(a),.40,.22)*g(v,.17,.07)-.012*g(abs(a),.40,.17)*g(v,.0,.09)+.010*g(abs(a),.55,.2)*g(v,-.30,.15)+.010*g(a,0,.24)*g(v,-.55,.05)+.008*g(a,0,.20)*g(v,-.66,.04)-.006*g(a,0,.25)*g(v,-.605,.02)+.014*g(a,0,.22)*g(v,-.90,.10)
dome('giltmask__Head__trim',G2,-1.05,.13,n=96,m=56,a0=-1.06,a1=1.06,add=mf,keep=lambda v,a:not(((abs(a)-.38)/.155)**2+((v+.005-.10*(abs(a)-.38))/.034)**2<1),sharp=70)
dome('giltdark__Head__black',G2,-.2,.12,m=4,a0=-.8,a1=.8,n=24,add=lambda v,a:-.010,thick=0,rim=0); L=[]
hC=hc+Vector((0,.085,.045))
for k in range(36):
    b=2*pi*k/36
    if abs(((b+pi)%(2*pi))-pi)>2.45: continue
    l=(.300,.215,.250)[k%3]; d=Vector((math.sin(b),0,math.cos(b))); L.append(flat([hC+d*(.150+(l-.150)*i/6)+Y*(.02*(i/6)**2) for i in range(7)],lambda x:.0100*(1-x)**.8+.0007,.0036,lambda p:-Y,6))
L.append(flat([hC+Vector((math.sin(b)*.152,0,math.cos(b)*.152)) for b in [-2.5+5.0*k/48 for k in range(49)]],.0085,.0060,lambda p:-Y,8)); L.append(flat([hC+Vector((math.sin(b)*.178,.001,math.cos(b)*.178)) for b in [-2.45+4.9*k/48 for k in range(49)]],.0040,.0045,lambda p:-Y,6)); raw('halo__Head__trim',*merge(L),0,50)
L=[rod([hC+Vector((s_*.075,-.030,.100)),hC+Vector((s_*.100,0,.113))],.006,6) for s_ in(-1,1)]+[rod([hC+Vector((s_*.105,-.03,-.040)),hC+Vector((s_*.146,0,-.040))],.006,6) for s_ in(-1,1)]; raw('halopins__Head__trim',*merge(L),0,50)
shell('giltvamb_l__LeftLowerArm__plate_gilt',la+fd*.045,ha-fd*.012,armL,72,14,lambda t,a:.012+.012*(1-t)**3+.0030*abs(math.sin(a*8)),sm=6,mir=True,front=Z); shell('giltcuff_l__LeftHand*.35+LeftLowerArm*.65__plate_gilt',ha-fd*.085,ha+fd*.02,armL,64,7,lambda t,a:.044-.030*t+.004*abs(math.sin(a*8))*(1-t),sm=8,mir=True,front=Z)
shell('giltgreave_l__LeftLowerLeg__plate_gilt',ll+sd*.055,ft+sd*-.01,legsL,80,18,lambda t,a:.013+.012*g(a,0,.22)+.006*g(t,.3,.3)+.0030*abs(math.sin(a*8)),sm=8,mir=True,maxr=.10); shell('giltcuisse_l__LeftUpperLeg__plate_gilt',ul+td*.17,ll-td*.045,legsL,80,14,lambda t,a:.014+.008*g(a,0,.25)+.0030*abs(math.sin(a*8)),sm=8,mir=True)
L=[]; kc=ll+Vector((0,-.098,.012)); [L.append(flat([kc+Vector((math.sin(b)*q,.030*(q/.06)**2*abs(math.sin(b)),math.cos(b)*q)) for q in(.010,.024,.038,(.066 if k%2 else .050))],lambda x:.0065*(1-x)+.0006,.0035,lambda p:-Y,6)) for k,b in enumerate([2*pi*k/14 for k in range(14)])]; raw('giltknee_l__LeftLowerLeg*.5+LeftUpperLeg*.5__trim',*merge(L),0,50,True)
shell('surcoatlow__skirt__tabard_white',Vector((0,.012,1.06)),Vector((0,.02,.36)),torso,84,30,lambda t,a:-.024+.170*t**1.35+folds(t,a,9,.024,5)*min(1,t*3),rim=0,thick=0,nz=.002,ln=ragged(9,.05),keep=lambda t,a:not(t>.06 and abs(a)<.04+.30*t),rad=lambda t,a:.160+.018*abs(math.sin(a)),sharp=70)
tidy(N2)
def exp(l,name):
    for x in bpy.context.view_layer.objects: x.select_set(x in l)
    bpy.context.view_layer.objects.active=l[0]; bpy.ops.export_scene.fbx(filepath=f'{OUT}/{name}.fbx',use_selection=True,object_types={'MESH'},axis_forward='-Z',axis_up='Y',bake_space_transform=True,apply_scale_options='FBX_SCALE_ALL',mesh_smooth_type='OFF',path_mode='STRIP')
NEW=PC[N0:]; exp(NEW,'armor2'); tr=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons); [print('@@',o.name,tr(o)) for o in NEW if '_r__' not in o.name]
for nm,a,b in(('scale',N0,N1),('bone',N1,N2),('gilt',N2,len(PC))): print('@@ SET',nm,sum(tr(o) for o in PC[a:b]))
# ---- a look at the three of them
COL=dict(scale=(.13,.19,.15),plate_scale=(.10,.14,.11),horn=(.16,.12,.09),bone=(.72,.65,.50),ember=(1,.35,.05),black=(.004,.004,.004),leather=(.16,.10,.06),leather_black=(.03,.03,.03),plate_gilt=(.75,.55,.25),trim=(.90,.62,.22),tabard_white=(.75,.72,.65),mail=(.35,.35,.38),cloth=(.2,.18,.15),plate=(.5,.5,.55))
body=[]
for nm in('Man_Body_Mesh','Man_Pants_Mesh','Man_Shoes_Mesh','Man_Pullover_Mesh','Man_Head_Mesh'):
    v,f=obj[nm]; me=bpy.data.meshes.new('b'); me.from_pydata(v,[],f); o=bpy.data.objects.new('b_'+nm,me); sc.collection.objects.link(o); m=bpy.data.materials.new('bd'); m.diffuse_color=(.05,.05,.055,1); me.materials.append(m); body.append(o)
for n,m in MATS.items(): c=COL.get(n,(.3,.3,.3)); m.diffuse_color=(*c,1); m.metallic=.6 if n.startswith(('plate','trim','scale')) else 0; m.roughness=.4
sc.render.engine='BLENDER_WORKBENCH'; sh_=sc.display.shading; sh_.light='STUDIO'; sh_.color_type='MATERIAL'; sh_.show_cavity=True; sh_.cavity_type='BOTH'; sh_.show_shadows=True; sh_.show_specular_highlight=True; sc.render.resolution_x,sc.render.resolution_y=620,1100; w_=bpy.data.worlds.new('w'); sc.world=w_; w_.color=(.12,.12,.13)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=2.35
for i,(a,b) in enumerate(((N0,N1),(N1,N2),(N2,len(PC)))):
    for k,o in enumerate(PC): o.hide_render=not(a<=k<b)
    for ang in(0.5,3.6):
        d=Vector((math.sin(ang),-math.cos(ang),.10)); cam.location=Vector((0,0,1.05))+d*4; cam.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=os.path.abspath(f'Captures/arm_{i}_{0 if ang<1 else 1}.png'); bpy.ops.render.render(write_still=True)
print('@@ DONE')
