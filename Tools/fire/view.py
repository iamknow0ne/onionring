import numpy as np,sys
from PIL import Image
def bb(t): # heat to colour, soot glowing
    r=np.clip(1.25*t**1.1,0,9); g=np.clip(.62*t**2.4,0,9); b=np.clip(.22*t**4.6,0,9); return np.stack([r,g,b],-1)
def fr(d,i,ch=6):
    w,h=[int(x) for x in open(d+'/size.txt').read().split()[:2]] if __import__('os').path.exists(d+'/size.txt') else SZ[d]
    return np.fromfile(f'{d}/{i:03d}.raw','f4').reshape(h,w,ch)
SZ={'camp':(208,448),'wide':(480,256),'ball':(288,288),'puff':(256,256)}
def look(a,ex=1.0):
    L=a[...,0];T=a[...,1]/np.maximum(L,1e-5); I=1-np.exp(-L*ex); c=bb(T)*I[...,None]*1.6; bg=np.full(c.shape,.03); sm=np.clip(a[...,2]*.02,0,.6)[...,None]; c=bg*(1-sm)+.04*sm+c; return (np.clip(1-np.exp(-c*1.7),0,1)**.4545*255).astype('u1')
if __name__=='__main__':
    d=sys.argv[1]; ids=[int(x) for x in sys.argv[2].split(',')]; ex=float(sys.argv[3]) if len(sys.argv)>3 else 1
    A=[fr(d,i) for i in ids]; print([ (round(float(a[...,0].max()),2),round(float((a[...,1]/np.maximum(a[...,0],1e-5)).max()),2)) for a in A]); Image.fromarray(np.hstack([look(a,ex) for a in A])).save('v.png')
