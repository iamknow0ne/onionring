# reads photographed walls: relief for the meshes, and which stone every point belongs to (so a broken wall ends at whole stones)
import cv2,numpy as np,sys
from scipy import ndimage as nd
T='Assets/Gloam/Art/Tex/'
def go(n,k=1.0,N=1024):
    h=cv2.imread(f'{T}{n}/{n}_height.jpg',0).astype('f4')/255; h=cv2.resize(h,(N,N),interpolation=cv2.INTER_AREA); P=64; w=np.pad(h,P,'wrap'); lo=cv2.GaussianBlur(w,(0,0),46); d=cv2.GaussianBlur(w,(0,0),2.2)-lo; s=d.std()
    m=(d>-.25*s*k).astype('u1'); m=cv2.erode(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); dt=cv2.distanceTransform(m,cv2.DIST_L2,5); pk=(dt==cv2.dilate(dt,np.ones((41,41))))&(dt>9); mk,c=nd.label(cv2.dilate(pk.astype('u1'),np.ones((7,7)))); im=cv2.cvtColor((np.clip(-dt/dt.max()+1,0,1)*255).astype('u1'),cv2.COLOR_GRAY2BGR); ws=cv2.watershed(im,mk.astype('i4').copy()); L=np.where(ws<1,0,ws)
    # unwrap: the padded picture keeps every stone whole; note its middle and its top
    ids=np.unique(L); ids=ids[ids>0]; ce=np.array(nd.center_of_mass(np.ones_like(L),L,ids)); keep=(ce[:,0]>=P)&(ce[:,0]<P+N)&(ce[:,1]>=P)&(ce[:,1]<P+N)
    q=h-.75*cv2.GaussianBlur(w,(0,0),90)[P:-P,P:-P]; np.savez_compressed(f'Tools/dl/stone_{n}.npz',h=((q-np.median(q))/(np.percentile(q,97)-np.percentile(q,3))).astype('f4'),lab=L.astype('i2'),ids=ids.astype('i2'),ce=(ce-P).astype('f4')); rng=np.random.default_rng(1); col=rng.integers(60,255,(L.max()+1,3)).astype('u1'); a=cv2.resize(cv2.imread(f'{T}{n}/{n}_albedo.jpg'),(N,N)); v=(a*.5+col[L[P:-P,P:-P]]*.5).astype('u1'); print(n,len(ids),h.min(),h.max(),s); return cv2.resize(np.hstack([(h[...,None]*255).repeat(3,2).astype('u1'),v]),(1200,600))
def even(n,o,keep=.35): # stones much paler than the rest give a repeating picture away
    a=cv2.imread(f'{T}{n}/{n}_albedo.jpg').astype('f4'); P=128; w=np.pad(a,((P,P),(P,P),(0,0)),'wrap'); lo=cv2.GaussianBlur(w.mean(2),(0,0),34)[P:-P,P:-P]; k=(lo.mean()/lo)**(1-keep); cv2.imwrite('Assets/Gloam/Art/PropTex/'+o+'_albedo.png',(a*k[...,None]).clip(0,255).astype('u1'),[16,1])
    for k in('normal','mask'):
        import glob; f=[x for x in glob.glob(f'{T}{n}/{n}_{k}.*') if not x.endswith('.meta')][0]; cv2.imwrite(f'Assets/Gloam/Art/PropTex/{o}_{k}.png',cv2.imread(f,-1),[16,1])
if __name__=='__main__': even('rough_block_wall','wallB',.25); even('medieval_blocks_05','wallA',.5); cv2.imwrite('Captures/mas.jpg',np.vstack([go(n) for n in('medieval_blocks_05','castle_wall_slates','rough_block_wall')]))
