# a light copy of the horse for the browser edition: thinned, with each vertex tied to the browser rig's bones -> Tools/dl/horse/web.json
import numpy as np,json,fast_simplification as fs
from scipy.spatial import cKDTree
H=json.load(open('Tools/dl/horse/horse.json')); B=np.fromfile('Tools/dl/horse/horse.bin',dtype=np.uint8); names=[b['n'] for b in H['bones']]
def bone(n):
    s=0 if n.endswith('L') else 1
    if n in('root','hips'): return 0
    if n=='chest' or n.startswith('sh'): return 1
    if n.startswith('neck'): return 2
    if n in('head','jaw','earL','earR'): return 3
    if n in('tail0','tail1'): return 5
    if n.startswith('tail'): return 6
    f={'el':(0,0),'kn':(0,1),'ft':(0,2),'fh':(0,2),'hp':(2,0),'st':(2,0),'hk':(2,1),'rf':(2,2),'rh':(2,2)}[n[:2]]; return 7+3*(f[0]+s)+f[1]
MAP=np.array([bone(n) for n in names]); o=0; out={}; keep=dict(coat=4200,hoof=360,leather=1500,trim=120,plate=700,cloth=1500,gold=700,hair=0,eye=160)
for p in H['parts']:
    nv,nt=p['v'],p['t']; V=np.frombuffer(B[o:o+nv*64].tobytes(),'f4').reshape(nv,16); o+=nv*64; T=np.frombuffer(B[o:o+nt*12].tobytes(),'i4').reshape(nt,3); o+=nt*12
    P=V[:,:3]; N=V[:,3:6]; W=np.zeros((nv,20),'f4')
    for k in range(4): np.add.at(W,(np.arange(nv),MAP[V[:,8+k].astype(int)]),V[:,12+k])
    for l,sc in((0,1.),(1,.28)):
        n=int(keep[p['m']]*sc)
        if p['m']=='hair':
            import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; g=sp.coo_matrix((np.ones(nt*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(nv,nv)); _,lab=cc(g,False); ids=np.unique(lab[T[:,0]]); r=np.random.default_rng(3); take=np.zeros(lab.max()+1,bool); take[r.permutation(ids)[:int(len(ids)*(.46 if l==0 else .12))]]=1; comp=T[take[lab[T[:,0]]]]
            U,inv=np.unique(comp,return_inverse=True); v2,t2,idx=P[U].copy(),inv.reshape(-1,3),U; c=np.zeros((lab.max()+1,3)); n_=np.bincount(lab,minlength=lab.max()+1)
            side=v2.reshape(-1,2,3); mid=side.mean(1,keepdims=True); v2=(mid+(side-mid)*(1.5 if l==0 else 2.6)).reshape(-1,3) if len(v2)%2==0 else v2
        else:
            q=np.round(P*4000).astype(int); _,ui,inv=np.unique(q,axis=0,return_index=True,return_inverse=True); vv=P[ui]; tt=inv.reshape(-1)[T]; tt=tt[(tt[:,0]!=tt[:,1])&(tt[:,1]!=tt[:,2])&(tt[:,0]!=tt[:,2])]
            r=min(.999,max(0.,1-n/len(tt))); v2,t2=fs.simplify(vv.astype('f4'),tt.astype('i4'),r); idx=cKDTree(P).query(v2)[1]
        out['%s%d'%(p['m'],l)]=dict(p=np.round(v2,4).ravel().tolist(),n=np.round(N[idx],3).ravel().tolist(),t=np.asarray(t2).ravel().tolist(),w=[[[int(b),round(float(w[b]),3)] for b in np.argsort(-w)[:3] if w[b]>.01] for w in W[idx]]); print(p['m'],l,len(v2),len(t2))
json.dump(out,open('Tools/dl/horse/web.json','w'))
