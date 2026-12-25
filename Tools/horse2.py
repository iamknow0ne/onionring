# second half: thin the mesh, cut plate and leather from its own surface, hang the cloth, grow the hair, skin it, paint it, write it out for Unity
import numpy as np,pickle,json,cv2,os
from scipy import ndimage as nd
from scipy.spatial import cKDTree
import fast_simplification as fs
O='Tools/dl/horse'; P,J=pickle.load(open(O+'/parts.pkl','rb')); q=np.load(O+'/sdf.npz'); D,X,Y,Z=q['body'],q['X'],q['Y'],q['Z']; h=X[1]-X[0]; V=lambda *a:np.array(a,'f4'); r=np.random.default_rng(4)
def sdf(p): p=np.asarray(p,'f4'); q=p.reshape(-1,3); r_=nd.map_coordinates(D,[(q[:,0]-X[0])/h,(np.abs(q[:,1])-Y[0])/h,(q[:,2]-Z[0])/h],order=1,mode='nearest').reshape(p.shape[:-1]); return r_ if p.ndim>1 else float(r_)
def normals(v,f):
    n=np.zeros_like(v); c=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); [np.add.at(n,f[:,i],c) for i in range(3)]; return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
full=P['coat']; fn=normals(*full); _g=np.stack([sdf(full[0]+np.eye(3,dtype='f4')[c]*.01)-sdf(full[0]-np.eye(3,dtype='f4')[c]*.01) for c in range(3)],1); _s=(fn*_g).sum(1).mean(); print('outward',_s)
if _s<0: P={k:(v,f[:,::-1]) for k,(v,f) in P.items()}; full=P['coat']; fn=normals(*full)
ft=cKDTree(full[0])
def thin(m,n): v,f=fs.simplify(m[0].astype('f4'),m[1].astype('i4'),target_count=n); return v.astype('f4'),f.astype('i4')
M={}; N={}
v,f=thin(full,64000); M['coat']=(v,f); N['coat']=fn[ft.query(v,k=4)[1]].mean(1)
for n,c in(('hoof',3000),('saddle',7000),('trim',500)): M[n]=thin(P[n],c)
# cut a patch out of the skin along the line where a field crosses zero, lift it, and give it an edge
def patch(field,lift,edge,smooth=4):
    v,f=full; g=field(v); s=g<0; k=s[f].sum(1); keep=[f[k==3]]; nv=[v]; nn=[fn]; cache={}; cnt=len(v)
    def cut(a,b):
        nonlocal cnt
        key=(min(a,b),max(a,b))
        if key not in cache: t=g[a]/(g[a]-g[b]); nv.append((v[a]+(v[b]-v[a])*t)[None]); nn.append((fn[a]+(fn[b]-fn[a])*t)[None]); cache[key]=cnt; cnt+=1
        return cache[key]
    ex=[]
    for t in f[(k==1)|(k==2)]:
        for i in range(3):
            a,b,c=t[i],t[(i+1)%3],t[(i+2)%3]
            if s[a] and not s[b] and not s[c]: ex.append((a,cut(a,b),cut(a,c)))
            if not s[a] and s[b] and s[c]: ab,ac=cut(a,b),cut(a,c); ex+= [(ab,b,c),(ab,c,ac)]
    F=np.vstack(keep+[np.array(ex,'i4').reshape(-1,3)]); A=np.vstack(nv); B=np.vstack(nn); u,i=np.unique(F,return_inverse=True); A,B,F=A[u],B[u],i.reshape(-1,3)
    F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; B/=np.linalg.norm(B,axis=1,keepdims=True)+1e-9
    L=lift(A) if callable(lift) else lift; T=A+B*np.reshape(L,(-1,1)) if np.ndim(L) else A+B*L
    e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); S={(a,b) for a,b in e.tolist()}; bd=np.array([x for x in S if (x[1],x[0]) not in S],'i4'); n=len(T); low=T-B*edge; rim=[]; bn={}; W=[T]; w=n
    for a,b in bd:
        for x in(a,b):
            if x not in bn: bn[x]=w; w+=2; W.append(np.stack([T[x],low[x]]))
        rim+= [(bn[b],bn[a],bn[a]+1),(bn[b],bn[a]+1,bn[b]+1)]
    F2=np.vstack([F,np.array(rim,'i4').reshape(-1,3)]); W=np.vstack(W); return W.astype('f4'),F2
ab=lambda v:np.abs(v[:,1])
def face(v): a=(v[:,0]-.985)*.66-(v[:,2]-2.02)*.75; u=(v[:,0]-.985)*.75+(v[:,2]-2.02)*.66; e=np.sqrt((v[:,0]-1.132)**2+(ab(v)-.074)**2+(v[:,2]-1.900)**2); return np.maximum.reduce([-(a+.030),a-(.41-.9*ab(v)),-(u+.055)+.35*np.clip(a-.05,0,1)*0+.55*np.clip(.05-ab(v),0,1)*0,.036-e,.030-np.sqrt((v[:,0]-.965)**2+(ab(v)-.05)**2+(v[:,2]-2.05)**2)])
M['plate_face']=patch(face,lambda v:.011+.007*np.exp(-(ab(v)/.012)**2),.011)
def crest(v): t=(v[:,0]-.40)*.76+(v[:,2]-1.55)*.66; d=(v[:,2]-1.55)*.76-(v[:,0]-.40)*.66; return np.maximum.reduce([-(t-.09),t-.62,-(d-.005)+.22*np.clip(ab(v)-.05,0,1)])
lame=lambda v:(((v[:,0]-.40)*.76+(v[:,2]-1.55)*.66)/.066)%1
M['plate_neck']=patch(crest,lambda v:.012+.012*(1-lame(v))**1.5,.012)
def breast(v): return np.maximum.reduce([.93-v[:,2]+.25*ab(v),v[:,2]-1.36+.5*ab(v),.45-v[:,0]+.0*ab(v)])
_=lambda:patch(breast,lambda v:.050+.010*np.exp(-(ab(v)/.03)**2),.018)
M['flap']=patch(lambda v:np.maximum.reduce([np.abs(v[:,0]+.01)-.15-(1.5-v[:,2])*.13,1.03-v[:,2]+np.abs(v[:,0])*.35,v[:,2]-1.62]),.046,.012)
M['strap']=patch(lambda v:np.maximum(np.abs(v[:,0]-.15)-.040,v[:,2]-1.10),.010,.008)
def band(c,d,w,lo=None): d=V(*d)/np.linalg.norm(d); return lambda v:np.maximum(np.abs((v-V(*c))@d)-w,-1 if lo is None else lo(v))
for i,(c,d,w) in enumerate((((1.255,0,1.72),(.70,0,-.71),.013),((1.02,0,1.93),(.72,0,-.70),.012))): M['strap%d'%i]=patch(band(c,d,w,lambda v:np.maximum(.93-v[:,0],0*v[:,0]-1)),.006,.006)
# caparison: falls from the widest line of the flank, in folds
def cloth(x0,x1,zh,name,front):
    nx,nz=int((x1-x0)/.018),44; xs=np.linspace(x0,x1,nx); zs=Z; Yv=Y[Y>=0]; prof=np.zeros((nx,len(zs))); topz=np.zeros(nx)
    for i,x in enumerate(xs):
        s=nd.map_coordinates(D,np.stack(np.meshgrid([(x-X[0])/h],(Y-Y[0])/h,np.arange(len(Z)),indexing='ij')).reshape(3,-1),order=1).reshape(len(Y),len(Z)); ins=s<0; ys=np.where(ins.any(0),Y[np.clip(len(Y)-1-ins[::-1].argmax(0),0,len(Y)-1)],0); hi=np.where(ins.any(0))[0]; hi=hi[Z[hi]>1.0] if len(hi) else hi; topz[i]=Z[hi.max()] if len(hi) else 1.4; c=np.maximum.accumulate(np.where(Z>.92,ys,0)[::-1])[::-1]; prof[i]=np.maximum(c,.02)
    topz=nd.gaussian_filter1d(topz,1.5); prof=nd.gaussian_filter(prof,(2.0,2.0)); vv=[];uv=[]; 
    for sd in(1,-1):
        g=[]
        for i,x in enumerate(xs):
            hem=zh+.035*np.sin(x*9)+.02*np.sin(x*23); n=nz; zz=topz[i]+.022-(topz[i]+.022-hem)*np.linspace(0,1,n)**1.25; w=np.interp(zz,zs,prof[i])+.024; w[0]=0; w=np.where(zz>topz[i]-.02,np.minimum(w,np.sqrt(np.clip(1-((zz-topz[i]+.10)/.125)**2,0,1))*.26+.0),w); k=np.clip((1.18-zz)/(1.18-hem),0,1); fold=k**1.1*(.036*np.sin(x*31+1.3*np.sin(x*7))+.016*np.sin(x*67+zz*4)); w=w+fold*(w>.05)+k*.030; vv.append(np.stack([np.full(n,x)+k*.012*np.sin(zz*13),w*sd,zz],1)); uv.append(np.stack([np.full(n,x),zz],1))
    v=np.concatenate(vv).astype('f4'); F=[]
    for s in range(2):
        o=s*nx*nz
        for i in range(nx-1):
            for j in range(nz-1): a=o+i*nz+j; b=a+nz; t=[(a,b,a+1),(b,b+1,a+1)]; F+= t if s==0 else [(p,r_,q_) for p,q_,r_ in t]
    F=np.array(F,'i4'); v2=[v]; return v,F
M['cloth_rear']=cloth(-.90,-.20,.70,'r',False)
M['cloth_front']=cloth(.26,.64,.74,'f',True)
# close the front and the rump with a bib that wraps round
def wrap(sgn,cx,zt,zb,name):
    th=np.linspace(-1.25,1.25,46); zs_=np.linspace(0,1,40); vv=[]
    for t in th:
        for k in zs_:
            z=zt+(zb-zt)*k+.02*np.sin(t*7)*k; d=V(np.cos(t)*sgn,np.sin(t),0); lo,hi=0.,.62
            for _ in range(18):
                m=(lo+hi)/2; p=V(cx,0,max(z,.98))+d*m
                if sdf(p)<0: lo=m
                else: hi=m
            rad=max(lo,.05)+.030+k*.035+k**1.1*(.034*np.sin(t*15)+.013*np.sin(t*37)); p=V(cx,0,z)+d*rad; vv.append(p)
    v=np.array(vv,'f4'); n=len(zs_); rad=np.hypot(v[:,0]-cx,v[:,1]).reshape(len(th),n); R=np.maximum.accumulate(rad,1); R=nd.gaussian_filter(R,(1.2,1.5)); v[:,0]=cx+(v[:,0]-cx)*(R/rad).ravel(); v[:,1]*=(R/rad).ravel(); F=[]
    for i in range(len(th)-1):
        for j in range(n-1): a=i*n+j; b=a+n; F+= [(a,b,a+1),(b,b+1,a+1)]
    F=np.array(F,'i4'); return v,(F if sgn<0 else F)[:,::-1] if (normals(v,F)*(v-V(cx,0,0)*1-v*V(0,0,1))).sum(1).mean()<0 else F
M['cloth_bib']=wrap(1,.40,1.42,.76,'b'); M['cloth_rump']=wrap(-1,-.62,1.40,.72,'r')
# gold hems: the last rows of each cloth, laid just over it
def hem(n,rows,per,both):
    v,f=M[n]; nn=normals(v,f); j=np.arange(len(v))%per; col=np.arange(len(v))//per; keep=(j>=per-rows)
    if both: nc=(len(v)//per)//both; c=col%nc; keep|=((c>=nc-3) if n=='cloth_rear' else (c<3)|((c>=nc-3)&(v[:,2]>1.36)))
    else: keep|=(j<3)&(n=='cloth_bib')
    k=keep[f].all(1); F=f[k]; u,i=np.unique(F,return_inverse=True); return (v[u]+nn[u]*.004).astype('f4'),i.reshape(-1,3)
for n,p,b in(('cloth_rear',44,2),('cloth_front',44,2),('cloth_bib',40,0),('cloth_rump',40,0)): M['hem_'+n[6:]]=hem(n,4,p,b)
# hair: tapered strips
def strips(roots,dirs,lens,w,seg,grav,name,curl=.0):
    vv=[];ff=[];uu=[];hh=[]
    for i,(p,d,L) in enumerate(zip(roots,dirs,lens)):
        p=np.array(p,'f8'); d=np.array(d,'f8'); d/=np.linalg.norm(d); a=r.random()*6.28; side=np.cross(d,V(*(r.normal(0,1,3)))); side/=np.linalg.norm(side)+1e-9; b=len(vv); tile=r.integers(4)
        for j in range(seg+1):
            t=j/seg; ww=w*(1-.55*t**2)*(.75+.5*r.random()*0+.25); vv+= [p-side*ww/2,p+side*ww/2]; uu+= [((tile+.04)/4,1-t),((tile+.96)/4,1-t)]; hh+= [t,t]
            d=d+V(0,0,-1)*grav/seg*(1+t)+r.normal(0,.05,3)*curl; d/=np.linalg.norm(d); p=p+d*L/seg
            if name=='mane':
                for _ in range(3):
                    s_=float(sdf(p.astype('f4')))
                    if s_<.012+.01*(i%3)/3: e=1e-2; g=np.array([sdf(p+np.eye(3)[c]*e)-sdf(p-np.eye(3)[c]*e) for c in range(3)]); g/=np.linalg.norm(g)+1e-9; p=p+g*(.014+.01*(i%3)/3-s_)
            if j<seg: k=b+2*j; ff+= [(k,k+1,k+2),(k+1,k+3,k+2)]
    return np.array(vv,'f4'),np.array(ff,'i4'),np.array(uu,'f4'),np.array(hh,'f4')
cp=np.array([(.47,0,1.655),(.60,0,1.80),(.72,0,1.915),(.84,0,1.995),(.94,0,2.055),(.965,0,2.06)]); tt=np.linspace(0,1,150); cl=np.stack([np.interp(tt,np.linspace(0,1,len(cp)),cp[:,c]) for c in range(3)],1)
def top(p):
    z=p[2]+.12
    while sdf(V(p[0],p[1],z))>0 and z>1.2: z-=.004
    return z
ro=[];di=[];le=[]
for k in range(300): p=cl[r.integers(len(cl))].copy()+np.array([0,r.normal(0,.010),0]); p[2]=top(p)-.004; sd=1 if r.random()<.80 else -1; ro.append(p); di.append((r.normal(-.15,.15),sd*(.8+.3*r.random()),.55)); le.append(r.uniform(.24,.42))
for k in range(46): p=np.array([.985+r.normal(0,.010),r.normal(0,.016),2.06]); p[2]=top(p)-.004; ro.append(p); di.append((.9,r.normal(0,.35),.5)); le.append(r.uniform(.14,.24))
hair={}; hair['mane']=strips(ro,di,le,.034,9,3.0,'mane',.6)
ro=[J['dock']+V(-.045,r.normal(0,.020),-.02+r.normal(0,.018)) for _ in range(170)]; hair['tail']=strips(ro,[(-1,r.normal(0,.16),.10+r.normal(0,.16)) for _ in ro],[r.uniform(.75,1.12) for _ in ro],.045,12,3.6,'tail',.5)
fe=[];fd=[];fl=[]
for c in(J['ft'],J['rf']):
    for sd in(1,-1):
        for k in range(46): a=r.uniform(1.3,5.0); fe.append(V(c[0]+np.cos(a)*.042,sd*c[1]+np.sin(a)*.040,c[2]+r.uniform(-.02,.05))); fd.append((np.cos(a)*.5,np.sin(a)*.5,-.8)); fl.append(r.uniform(.09,.15))
_unused=strips(fe,fd,fl,.026,4,1.2,'f',.3)
for k,v in hair.items(): M[k]=v[:2]
# tubes: reins, cheek straps, stirrup leathers
def tube(pts,rad,n=8):
    p=np.array(pts,'f8'); t=np.linspace(0,1,len(p)); s=np.linspace(0,1,max(8,len(p)*8)); from_=np.stack([np.interp(s,t,p[:,c]) for c in range(3)],1); from_=nd.gaussian_filter1d(from_,3,axis=0,mode='nearest'); T=np.gradient(from_,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); a=np.cross(T,V(0,1,.01)); a/=np.linalg.norm(a,axis=1,keepdims=True)+1e-9; b=np.cross(T,a); vv=[from_[i]+rad*(np.cos(k*6.283/n)*a[i]+np.sin(k*6.283/n)*b[i]) for i in range(len(s)) for k in range(n)]; F=[]
    for i in range(len(s)-1):
        for k in range(n): A,B=i*n+k,i*n+(k+1)%n; F+= [(A,A+n,B),(B,A+n,B+n)]
    return np.array(vv,'f4'),np.array(F,'i4')
def join(L): vv=[];ff=[];b=0; [ (vv.append(v),ff.append(f+0)) for v,f in L]; o=[]; b=0; [ (o.append(f+b),) for b,f in zip(np.cumsum([0]+[len(v) for v in vv])[:-1],ff)]; return np.vstack(vv),np.vstack(o)
def sym(pts): return [[(x,sd*y,z) for x,y,z in pts] for sd in(1,-1)]
M['rein']=join([tube(p,.0065) for p in sym([(1.315,.052,1.635),(1.10,.10,1.70),(.80,.17,1.70),(.50,.17,1.74),(.30,.05,1.80)])]+[tube(p,.006) for p in sym([(1.315,.052,1.635),(1.20,.082,1.76),(1.07,.090,1.92),(1.0,.05,2.05)])])
M['steel']=join([tube(p,.007) for p in sym([(.05,.355,1.02),(.05,.360,.90),(.06,.395,.79),(.12,.400,.775),(.12,.330,.775),(.06,.325,.79),(.05,.350,.90)])]+[tube([(.05,.36,.90),(.05,.345,.80),(.05,.40,.80)],.004)]+[tube([(1.325+.022*np.cos(a),sd*.062,1.63+.022*np.sin(a)) for a in np.linspace(0,6.28,12)],.0045) for sd in(1,-1)])
M['strap_s']=join([tube(p,.012) for p in sym([(.03,.30,1.45),(.04,.345,1.25),(.05,.355,1.02)])])
# eyes
def ball(c,rad,n=14):
    a=np.linspace(0,np.pi,n); b=np.linspace(0,2*np.pi,n*2,endpoint=False); v=np.array([[np.sin(i)*np.cos(k),np.sin(i)*np.sin(k),np.cos(i)] for i in a for k in b])*rad+np.array(c); F=[]
    for i in range(n-1):
        for k in range(2*n): A,B=i*2*n+k,i*2*n+(k+1)%(2*n); F+= [(A,A+2*n,B),(B,A+2*n,B+2*n)]
    return v.astype('f4'),np.array(F,'i4')
M['eye']=join([ball((1.126,sd*.0655,1.901),.0155) for sd in(1,-1)])
# ---- skeleton
B=[('root',None,(0,0,0)),('hips','root',J['hipsC']),('chest','hips',(-.05,0,1.40)),('neck0','chest',(.46,0,1.46)),('neck1','neck0',(.66,0,1.67)),('neck2','neck1',(.84,0,1.88)),('head','neck2',(.985,0,2.00)),('jaw','head',(1.10,0,1.86)),('earL','head',(.962,.05,2.045)),('earR','head',(.962,-.05,2.045))]
B+=[('tail%d'%i,'hips' if i==0 else 'tail%d'%(i-1),(-.82-.035*i-(0 if i else 0),0,1.42-(.0 if i==0 else .06+.19*(i-1)))) for i in range(6)]
for s,sd in(('L',1),('R',-1)):
    S=lambda k:tuple(np.array(J[k])*V(1,sd,1)); B+=[('sh'+s,'chest',S('sh')),('el'+s,'sh'+s,S('el')),('kn'+s,'el'+s,S('kn')),('ft'+s,'kn'+s,S('ft')),('fh'+s,'ft'+s,S('fh')),('hp'+s,'hips',S('hp')),('st'+s,'hp'+s,S('st')),('hk'+s,'st'+s,S('hk')),('rf'+s,'hk'+s,S('rf')),('rh'+s,'rf'+s,S('rh'))]
IX={b[0]:i for i,b in enumerate(B)}; PO=np.array([b[2] for b in B],'f4')
seg=[('hips',(-.72,0,1.36),(-.25,0,1.36),.26),('chest',(-.10,0,1.33),(.40,0,1.33),.28),('neck0',(.47,0,1.46),(.66,0,1.67),.17),('neck1',(.66,0,1.67),(.84,0,1.88),.13),('neck2',(.84,0,1.88),(.96,0,1.99),.10),('head',(1.0,0,1.98),(1.36,0,1.62),.07),('tail0',J['dock'],(-.86,0,1.36),.03)]
for s,sd in(('L',1),('R',-1)):
    S=lambda k,dx=0,dz=0:np.array(J[k])*V(1,sd,1)+V(dx,0,dz)
    seg+=[('sh'+s,S('sh',-.03,-.02),S('el',.02,.03),.075),('el'+s,S('el'),S('kn'),.055),('kn'+s,S('kn'),S('ft'),.035),('ft'+s,S('ft'),S('fh'),.035),('fh'+s,S('fh'),S('fh',.02,-.03),.045),('hp'+s,S('hp',.03,-.03),S('st'),.10),('st'+s,S('st'),S('hk'),.07),('hk'+s,S('hk'),S('rf'),.038),('rf'+s,S('rf'),S('rh'),.035),('rh'+s,S('rh'),S('rh',.02,-.03),.045)]
def skin(v,pw=5.):
    D_=np.zeros((len(v),len(seg)),'f4')
    for i,(n,a,b,R) in enumerate(seg):
        a=np.array(a,'f4');b=np.array(b,'f4'); d=b-a; t=np.clip(((v-a)@d)/max(d@d,1e-9),0,1); D_[:,i]=np.maximum(np.linalg.norm(v-a-t[:,None]*d,axis=1)-R*.55,.004)/R**.35
        if n[-1] in'LR' and n[:2]!='ea': D_[:,i]+=np.where(v[:,1]*(1 if n[-1]=='L' else -1)<-.004,.5,0)
    w=(D_.min(1,keepdims=True)/D_)**pw; W=np.zeros((len(v),len(B)),'f4')
    for i,s in enumerate(seg): W[:,IX[s[0]]]+=w[:,i]
    return W
def one(v,*n): W=np.zeros((len(v),len(B)),'f4'); [W.__setitem__((slice(None),IX[k]),w) for k,w in n]; return W
WT={}
for n,(v,f) in M.items():
    if n=='coat':
        W=skin(v); f_=f; from scipy.sparse import coo_matrix; e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); A_=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(v),)*2).tocsr(); dg=np.maximum(np.asarray(A_.sum(1)).ravel(),1); W/=W.sum(1,keepdims=True)
        for _ in range(8): W=.4*W+.6*(A_@W)/dg[:,None]
        for s,sd in(('L',1),('R',-1)): m=(v[:,2]>2.035)&(v[:,1]*sd>.02); W[m]=0; W[m,IX['ear'+s]]=np.clip((v[m,2]-2.035)/.03,0,1); W[m,IX['head']]=1-W[m,IX['ear'+s]]
        cw,ct=W.copy(),cKDTree(v)
    elif n in('trim','plate_face','eye','strap0','strap1'): W=one(v,('head',1))
    elif n in('saddle','flap','strap','strap_s'): W=one(v,('chest',.62),('hips',.38))
    elif n=='steel': W=one(v,('chest',.62),('hips',.38)); m=v[:,0]>1; W[m]=0; W[m,IX['head']]=1
    elif n=='rein': W=cw[ct.query(v)[1]].copy(); m=v[:,0]>1.02; W[m]=0; W[m,IX['head']]=1; k=np.clip((v[:,0]-.3)/.72,0,1)[:,None]; bl=one(v,('chest',1))*(1-k)+one(v,('head',1))*k; W=np.where(m[:,None],W,bl)
    elif n=='tail':
        t=hair['tail'][3]; W=np.zeros((len(v),len(B)),'f4'); z=np.clip(t*5.0,0,4.999); i=z.astype(int); fr=z-i
        for j in range(len(v)): W[j,IX['tail%d'%i[j]]]=1-fr[j]; W[j,IX['tail%d'%min(5,i[j]+1)]]+=fr[j]
    elif n=='hoof' or n=='feather': W=skin(v,9.)
    else: W=cw[ct.query(v,k=6)[1]].mean(1)
    if n.startswith('cloth') or n.startswith('hem'):
        k=np.clip((1.20-v[:,2])/.5,0,1)[:,None]*.55; base=one(v,('hips',1)) if n.split('_')[1][0]=='r' else one(v,('chest',1)); W=W*(1-k)+base*k*0+W*k*0+k*(W*.35+base*.65)
    WT[n]=W/np.maximum(W.sum(1,keepdims=True),1e-9)
# ---- groups -> material, uv
def uvside(v): return np.stack([(v[:,0]+1.20)/2.82,(v[:,2]+.02+0*np.abs(v[:,1]))/2.42],1)
MAT=dict(coat='coat',hoof='hoof',trim='trim',plate_face='plate',plate_neck='plate',plate_breast='plate',saddle='leather',flap='leather',strap='leather',strap0='leather',strap1='leather',strap_s='leather',rein='leather',steel='plate',eye='eye',cloth_rear='cloth',cloth_front='cloth',cloth_bib='cloth',cloth_rump='cloth',hem_rear='gold',hem_front='gold',hem_bib='gold',hem_rump='gold',mane='hair',tail='hair',feather='hair')
G={}
for n,(v,f) in M.items():
    nn=N.get(n); nn=normals(v,f) if nn is None else nn
    if n in hair: # hair is lit as a mass, not as flat cards
        g=np.stack([sdf(v+np.eye(3,dtype='f4')[c]*.02)-sdf(v-np.eye(3,dtype='f4')[c]*.02) for c in range(3)],1); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-6
        if n=='tail': g=v-V(-1.0,0,0)*V(1,0,0)-v*V(0,0,1)+V(-.0,0,.3); g/=np.linalg.norm(g,axis=1,keepdims=True)
        nn=g; uv=hair[n][2]
    elif n=='coat': uv=uvside(v)
    elif n.startswith('cloth') or n.startswith('hem'): uv=np.stack([(v[:,0]+(np.abs(v[:,1]) if n.split('_')[1] in('bib','rump') else 0))*1.0,v[:,2]*1.0],1)
    elif n in('eye',): uv=np.stack([(v[:,0]-1.11)/.032,(v[:,2]-1.885)/.032],1)
    else: uv=np.stack([v[:,0]+v[:,1]*.7,v[:,2]+v[:,1]*.4],1)*1.6
    W=WT[n]; ix=np.argsort(-W,1)[:,:4]; ww=np.take_along_axis(W,ix,1); ww/=ww.sum(1,keepdims=True); G.setdefault(MAT[n],[]).append((v,nn,uv,ix,ww,f))
out=open(O+'/horse.bin','wb'); names=list(G); head=dict(bones=[dict(n=b[0],p=b[1] or '',x=[float(q) for q in b[2]]) for b in B],parts=[])
for m in names:
    L=G[m]; b=0; F=[]; 
    for l in L: F.append(l[5]+b); b+=len(l[0])
    v=np.vstack([l[0] for l in L]); nn=np.vstack([l[1] for l in L]); uv=np.vstack([l[2] for l in L]); ix=np.vstack([l[3] for l in L]); ww=np.vstack([l[4] for l in L]); F=np.vstack(F); head['parts'].append(dict(m=m,v=len(v),t=len(F))); print(m,len(v),len(F))
    out.write(np.concatenate([v,nn,uv,ix.astype('f4'),ww],1).astype('<f4').tobytes()); out.write(F.astype('<i4').tobytes())
out.close(); json.dump(head,open(O+'/horse.json','w'))
with open(O+'/horse.obj','w') as w:
    b=1
    for n,(v,f) in M.items(): w.write('o '+n+'\n'); w.write(''.join('v %.5f %.5f %.5f\n'%tuple(p) for p in v)); w.write(''.join('f %d %d %d\n'%tuple(q+b) for q in f)); b+=len(v)
