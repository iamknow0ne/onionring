# A horse from anatomical landmarks: smooth-blended volumes -> one mesh, plus plate, cloth, saddle, hair; with skeleton and weights.
# metres, x forward, y left, z up; the body is symmetric, so only y>=0 is computed and then mirrored
import numpy as np, sys, os, struct, json
from skimage.measure import marching_cubes
from scipy import ndimage as nd
V=lambda *a:np.array(a,'f4')
O='Tools/dl/horse'; os.makedirs(O,exist_ok=True); h=float(os.environ.get('H','.009'))
X=np.arange(-1.20,1.62,h,dtype='f4'); Y=np.arange(-.03,.52,h,dtype='f4'); Z=np.arange(-.02,2.40,h,dtype='f4'); SH=(len(X),len(Y),len(Z)); print(SH)
def grid(lo,hi):
    a=[max(0,int((lo[i]-G[i][0])/h)) for i in range(3)]; b=[min(SH[i],int((hi[i]-G[i][0])/h)+2) for i in range(3)]; return tuple(slice(a[i],max(a[i]+1,b[i])) for i in range(3))
G=(X,Y,Z); import functools; M_=lambda l:functools.reduce(np.maximum,l)
def cone(a,b,ra,rb,sy=1.,sq=1.):   # tapered capsule, squashed sideways by sy, and by sq across its axis in the side plane
    a=np.asarray(a,'f4'); b=np.asarray(b,'f4'); m=max(ra,rb)*1.25+.16; s=grid(np.minimum(a,b)-m,np.maximum(a,b)+m); x,y,z=np.meshgrid(X[s[0]],Y[s[1]],Z[s[2]],indexing='ij',sparse=True)
    ab=b-a; L2=float(ab@ab); t=np.clip(((x-a[0])*ab[0]+(y-a[1])*ab[1]+(z-a[2])*ab[2])/max(L2,1e-9),0,1); dx=x-a[0]-t*ab[0]; dy=(y-a[1]-t*ab[1])/sy; dz=z-a[2]-t*ab[2]
    if sq!=1 and L2>1e-9:
        n=V(-ab[2],0,ab[0]); n/=np.linalg.norm(n)+1e-9; q=dx*n[0]+dz*n[2]; dx=dx+n[0]*q*(1/sq-1); dz=dz+n[2]*q*(1/sq-1)
    r=ra+(rb-ra)*t; return s,(np.sqrt(dx*dx+dy*dy+dz*dz)-r)*min(sy,1.,sq)**.5
def smin(D,part,k):
    s,d=part; q=D[s]; u=np.clip(.5+.5*(q-d)/k,0,1); D[s]=q+(d-q)*u-k*u*(1-u)
def smax_cut(D,part,k):
    s,d=part; q=D[s]; d=-d; u=np.clip(.5-.5*(q-d)/k,0,1); D[s]=q+(d-q)*u+k*u*(1-u)
J=dict(hipsC=V(-.46,0,1.36),chestC=V(.30,0,1.30),neck0=V(.52,0,1.44),neck1=V(.70,0,1.66),neck2=V(.86,0,1.86),poll=V(.985,0,2.02),muz=V(1.36,0,1.60),
 sh=V(.57,.15,1.16),el=V(.36,.155,.985),kn=V(.395,.145,.545),ft=V(.385,.14,.175),fh=V(.45,.14,.055),
 hp=V(-.55,.13,1.27),st=V(-.33,.175,.985),hk=V(-.695,.15,.575),rf=V(-.665,.145,.185),rh=V(-.595,.145,.055),dock=V(-.80,0,1.44))
body=np.full(SH,1.,'f4'); A=lambda k,*a,**q:smin(body,cone(*a,**q),k)
# barrel: deep chest, tucked flank
A(.02,(.30,0,1.225),(.02,0,1.205),.335,.345,sy=.80); A(.10,(.02,0,1.205),(-.34,0,1.265),.345,.275,sy=.86); A(.10,(-.34,0,1.29),(-.55,0,1.335),.27,.255,sy=1.02)
A(.08,(.40,0,1.52),(.18,0,1.49),.085,.09,sy=.62); A(.10,(.10,0,1.44),(-.30,0,1.485),.085,.10,sy=1.0)            # withers, back line
A(.08,(-.40,.05,1.49),(-.68,.045,1.40),.125,.115,sy=.95); A(.10,(-.62,.115,1.27),(-.72,.12,1.10),.165,.12,sy=.72)                    # croup, buttock
A(.10,(.50,.05,1.17),(.40,.05,1.02),.15,.13,sy=.9); A(.07,(.575,.075,1.10),(.52,.07,.99),.085,.07,sy=.9)                              # breast
A(.09,(.30,.175,1.42),(.55,.165,1.17),.10,.105,sy=.55); A(.07,(.52,.165,1.15),(.33,.17,1.03),.105,.10,sy=.62)                         # shoulder blade, upper arm
# neck: broad at the base, clean at the throat, with a crest
A(.13,(.40,0,1.37),(.67,0,1.66),.255,.195,sy=.62); A(.07,(.67,0,1.66),(.90,0,1.90),.195,.130,sy=.62); A(.06,(.90,0,1.90),(.985,0,1.985),.128,.098,sy=.68)
A(.05,(.42,0,1.63),(.72,0,1.915),.06,.055,sy=.8); A(.06,(.72,0,1.915),(.955,0,2.050),.055,.042,sy=.8)
# head: flat forehead, deep jaw, long nasal bone, soft muzzle
A(.05,(.985,0,1.985),(1.10,0,1.895),.092,.088,sy=.80); A(.04,(1.045,.045,1.855),(1.10,.043,1.80),.080,.066,sy=.42); A(.05,(1.10,0,1.905),(1.30,0,1.690),.078,.054,sy=.76); A(.035,(1.12,.018,1.80),(1.285,.016,1.625),.040,.030,sy=.8)
A(.035,(1.30,0,1.680),(1.345,0,1.625),.058,.050,sy=.84); A(.02,(1.352,.022,1.612),(1.365,.02,1.600),.036,.034,sy=.85); A(.018,(1.300,.0,1.592),(1.320,0,1.580),.030,.027,sy=1.05)
A(.018,(1.110,.060,1.925),(1.150,.058,1.895),.020,.018,sy=.8); A(.03,(1.135,.052,1.855),(1.245,.034,1.735),.016,.010)                       # brow, cheek ridge
A(.012,(.970,.050,2.045),(.962,.068,2.140),.034,.031,sy=.62); A(.012,(.962,.068,2.140),(.985,.074,2.232),.031,.005,sy=.6)                  # ear
smax_cut(body,cone((.998,.072,2.110),(1.000,.078,2.195),.019,.007,sy=.8),.012)
smax_cut(body,cone((1.386,.034,1.622),(1.372,.044,1.640),.0125,.009,sy=.9),.010); smax_cut(body,cone((1.372,.0,1.588),(1.300,.05,1.625),.004,.003),.010)   # nostril, mouth
smax_cut(body,cone((1.128,.074,1.903),(1.136,.074,1.897),.0135,.0135),.010)                                                                                    # eye socket
# fore leg
A(.05,J['el']+V(.01,0,.02),(.385,.15,.80),.112,.080,sy=.80); A(.035,(.385,.15,.80),J['kn']+V(0,0,.05),.080,.052,sy=.88); A(.025,J['kn']+V(.006,0,.035),J['kn']+V(.004,0,-.03),.056,.050,sy=.95)
A(.02,J['kn']-V(0,0,.05),J['ft']+V(0,0,.05),.037,.035,sy=.88); A(.014,J['kn']-V(.034,0,.06),J['ft']+V(-.034,0,.05),.016,.017); A(.02,J['ft']+V(-.004,0,.01),J['ft']+V(-.004,0,-.005),.048,.046,sy=.95); A(.02,J['ft'],J['fh']+V(-.012,0,.035),.041,.043)
# hind leg: heavy thigh, gaskin, sharp hock
A(.09,(-.52,.135,1.24),(-.37,.165,1.03),.200,.150,sy=.66); A(.09,(-.60,.135,1.16),(-.49,.160,.94),.175,.120,sy=.62); A(.06,J['st']+V(.0,0,.0),(-.47,.165,.84),.120,.105,sy=.68); A(.05,(-.47,.165,.84),J['hk']+V(.035,0,.05),.100,.055,sy=.76); A(.05,(-.68,.13,1.08),(-.61,.155,.80),.095,.055,sy=.72)
A(.022,J['hk']+V(.012,0,.02),J['hk']+V(.006,0,-.035),.056,.050,sy=.84); A(.018,J['hk']+V(-.045,0,.045),J['hk']+V(-.030,0,-.04),.021,.018); A(.018,(-.58,.155,.80),J['hk']+V(-.048,0,.050),.016,.013)
A(.02,J['hk']-V(-.004,0,.05),J['rf']+V(0,0,.05),.041,.038,sy=.87); A(.014,J['hk']+V(-.034,0,-.06),J['rf']+V(-.038,0,.05),.016,.018); A(.02,J['rf']+V(-.004,0,.01),J['rf']+V(-.004,0,-.005),.050,.048,sy=.95); A(.02,J['rf'],J['rh']+V(-.012,0,.035),.042,.044)
A(.05,(-.76,0,1.45),(-.86,0,1.37),.055,.036)       # dock
# muscle relief: shallow creases between groups
for c in [((.60,.20,1.30),(.44,.245,1.02),.018),((.23,.27,1.44),(.30,.29,1.10),.016),((-.40,.25,1.38),(-.28,.26,1.06),.018),((-.60,.215,1.16),(-.52,.215,.92),.013),((.78,.115,1.62),(.60,.15,1.38),.014),((.43,.205,.93),(.42,.19,.75),.008)]: smax_cut(body,cone(c[0],c[1],c[2],c[2]*.8),.045)
hoof=np.full(SH,1.,'f4')
for f in(J['fh'],J['rh']): smin(hoof,cone(f+V(.002,0,.035),f+V(.022,0,-.012),.050,.066,sy=.92),.01); s=grid(f-.2,f+.2); hoof[s]=np.maximum(hoof[s],-(Z[s[2]]-.004)[None,None,:])
def mesh(D,smooth=0):
    D=np.where(np.isfinite(D),D,1); D=nd.gaussian_filter(D,smooth) if smooth else D
    v,f,n,_=marching_cubes(D,0,spacing=(h,h,h),gradient_direction='ascent'); return v.astype('f4')+V(X[0],Y[0],Z[0]),f
def mirror(v,f):
    keep=(v[f][:,:,1]>-1e-4).any(1); f=f[keep]; v=v.copy(); v[:,1]=np.maximum(v[:,1],0); u,inv=np.unique(f,return_inverse=True); v=v[u]; f=inv.reshape(-1,3); area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1); f=f[area>1e-10]
    mid=v[:,1]<1e-5; m=v*V(1,-1,1); idx=np.arange(len(v))+len(v); idx[mid]=np.arange(len(v))[mid]; F=np.vstack([f,idx[f][:,::-1]]); V2=np.vstack([v,m]); u,inv=np.unique(F,return_inverse=True); return V2[u],inv.reshape(-1,3)
def normals(v,f):
    n=np.zeros_like(v); c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); [np.add.at(n,f[:,i],c) for i in range(3)]; return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def relax(v,f,it=2,lam=.5):
    from scipy.sparse import coo_matrix
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); A_=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(v),)*2).tocsr(); A_.data[:]=1; d=np.asarray(A_.sum(1)).ravel()
    for i in range(it*2): v=v+((A_@v)/d[:,None]-v)*(lam if i%2==0 else -lam*1.04)
    return v.astype('f4')
P={}
def put(n,D,s=.6,it=2): v,f=mesh(D,s); v,f=mirror(v,f); v=relax(v,f,it); P[n]=(v,f); print(n,len(v),len(f))
put('coat',body); put('hoof',hoof,.4,1)
# saddle: seat, pommel, cantle, flaps
sad=np.full(SH,1.,'f4'); smin(sad,cone((.20,0,1.565),(-.20,0,1.575),.055,.06,sy=2.6),.03); smin(sad,cone((.215,0,1.60),(.235,0,1.725),.050,.030,sy=2.3),.04); smin(sad,cone((-.215,0,1.60),(-.265,0,1.755),.055,.028,sy=3.8),.04); smax_cut(sad,cone((.10,0,1.70),(-.12,0,1.70),.095,.105,sy=1.9),.03)
put('saddle',sad,.8,3)
boss=np.full(SH,1.,'f4'); smin(boss,cone((1.066,0,1.952),(1.100,0,1.986),.034,.014),.006); smin(boss,cone((1.100,0,1.986),(1.180,0,2.085),.013,.003),.006); put('trim',boss,.3,1)
np.savez(O+'/sdf.npz',body=body.astype('f4'),X=X,Y=Y,Z=Z)
def obj(fn,ps):
    with open(fn,'w') as w:
        b=1
        for n in ps:
            v,f=P[n]; w.write('o '+n+'\n'); w.write(''.join('v %.5f %.5f %.5f\n'%tuple(p) for p in v)); w.write(''.join('f %d %d %d\n'%tuple(q+b) for q in f)); b+=len(v)
import pickle; pickle.dump((P,{k:v for k,v in J.items()}),open(O+'/parts.pkl','wb')); obj(O+'/horse.obj',list(P))
