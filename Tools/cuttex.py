# what a blade opens: end grain of a trunk (rings round the middle, bark at the rim), and flesh cut clean across
import sys; sys.path.insert(0,'Tools')
import numpy as np, cv2, math
from treetex import noise,ss,save,normal
N=1024; y,x=np.mgrid[0:N,0:N].astype('f4'); u=(x+.5)/N*2-1; v=(y+.5)/N*2-1; r=np.hypot(u,v); a=np.arctan2(v,u); q=np.random.default_rng(3)
def polar(seed,fa,fr,octs=3): # noise that follows the circle
    n=noise(1024,512,fa,fr,seed,octs); return cv2.remap(n,((a/(2*np.pi)+.5)*1023).astype('f4'),(np.clip(r,0,1)*511).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
w=polar(1,5,3)-.5; w2=polar(2,14,8)-.5; rr=r+w*.055+w2*.012; ph=rr*26+1.6*np.sin(rr*9); ring=ph%1; late=ss(.55,.97,ring)*(1-ss(.97,1,ring)); fib=polar(3,220,3,2); fine=noise(N,N,260,260,5,2)
heart=1-ss(.38,.52,rr+w*.1); base=np.dstack([.76-.17*heart,.575-.19*heart,.355-.155*heart]); c=base*(1-.30*late[...,None])*(.86+.20*fib[...,None]+.12*fine[...,None])
ck=np.zeros((N,N),'f4')
for i in range(9):
    t=q.random()*6.283; L=q.uniform(.25,.8); p=np.array([[512,512]]+[[512+512*L*k/12*math.cos(t+q.normal(0,.05)),512+512*L*k/12*math.sin(t+q.normal(0,.05))] for k in range(1,13)]); cv2.polylines(ck,[p.astype('i4')],False,1,int(q.integers(1,4)),cv2.LINE_AA)
ck=cv2.GaussianBlur(ck,(0,0),.8); c=c*(1-.7*ck[...,None]); bark=ss(.915,.945,r+w2*.05); inner=ss(.885,.915,r+w2*.05)*(1-bark); c=c*(1-inner[...,None])+np.array([.62,.36,.17])*inner[...,None]; c=c*(1-bark[...,None])+np.array([.15,.115,.09])*(.6+.8*fib[...,None])*bark[...,None]
h=.6-.10*late+.10*(fib-.5)+.06*(fine-.5)-.35*ck-.15*bark; save('cutwood',c,h,.22+.10*(1-late)-.1*bark,3)
# flesh: skin, a pale line of fat, bundles of muscle, dark vessels; bone is modelled
m1=noise(N,N,16,16,11,4); cell=noise(N,N,46,46,12,2); st=ss(.42,.60,cell); mus=np.dstack([.33+.14*m1,.032+.030*m1,.026+.020*m1])*(.62+.55*st[...,None]); fas=ss(.05,.0,np.abs(noise(N,N,9,9,13,3)-.5)); mus=mus*(1-.55*fas[...,None])+np.array([.62,.40,.34])*.55*fas[...,None]
wr=r+w2*.03+w*.03; fat=ss(.885,.92,wr)*(1-ss(.952,.965,wr)); skin=ss(.952,.965,wr); fl=mus*(1-fat[...,None])+np.array([.56,.33,.225])*(.75+.4*cell[...,None])*fat[...,None]; fl=fl*(1-skin[...,None])+np.array([.36,.20,.155])*skin[...,None]; ve=np.zeros((N,N),'f4')
for i in range(11): t=q.random()*6.283; d=q.uniform(.25,.82)*512; cv2.circle(ve,(int(512+d*math.cos(t)),int(512+d*math.sin(t))),int(q.integers(5,15)),1,-1,cv2.LINE_AA)
ve=cv2.GaussianBlur(ve,(0,0),1.6); fl=fl*(1-.88*ve[...,None])+np.array([.045,.004,.004])*.88*ve[...,None]; wet=noise(N,N,7,7,17,4); fl*=(.72+.5*wet[...,None]); save('cutflesh',fl,.5+.16*(st-.5)+.10*fas+.08*fat-.3*ve,.44+.20*wet,3.2)
# a skull opened: scalp, bone in two plates with marrow between, then folds
fo=noise(N,N,13,13,21,4)+.35*(noise(N,N,30,30,22,3)-.5); g=np.abs(((fo*7.5)%1)-.5)*2; gy=ss(.0,.55,g); br=np.array([.50,.27,.235])*(.42+.68*gy[...,None])*(.8+.4*noise(N,N,6,6,23,3)[...,None]); br*=(1-.75*ss(.028,.0,np.abs(u+w*.05))[...,None]); br=br*(1-.6*ss(.70,.775,wr)[...,None]); bo=ss(.775,.79,wr)*(1-ss(.945,.955,wr)); dip=ss(.83,.85,wr)*(1-ss(.895,.915,wr)); pit=ss(.45,.65,noise(N,N,150,150,24,2)); bc=np.array([.80,.72,.58])*(1-.0*dip[...,None]); bc=bc*(1-(.62*dip*pit)[...,None])+np.array([.36,.07,.05])*(.62*dip*pit)[...,None]; sc=ss(.945,.955,wr); sk=br*(1-bo[...,None])+bc*bo[...,None]; sk=sk*(1-sc[...,None])+np.array([.38,.12,.09])*sc[...,None]; sk=sk*(1-.35*ss(.5,.75,noise(N,N,5,5,25,4))[...,None]*np.array([.2,1,1])); save('cutskull',sk,.45+.30*gy*(1-bo)+.35*bo-.12*dip*pit,.46-.16*bo,3.2)
cv2.imwrite('Captures/ctx.jpg',np.hstack([cv2.resize((np.clip(i,0,1)[...,::-1]*255).astype('u1'),(700,700)) for i in(fl,sk)]))
