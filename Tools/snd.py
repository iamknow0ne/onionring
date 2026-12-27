# snd.py: the cutting table. Everything here starts from a recording; nothing is generated
import os,sys,json,subprocess,numpy as np
import scipy.io.wavfile as wf, scipy.signal as ss
from functools import lru_cache
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=ROOT+'/Tools/dl/snd'; OUT=ROOT+'/Assets/Gloam/Resources/A'; SR=44100; USED={}
rng=np.random.default_rng(11)
@lru_cache(maxsize=256)
def _raw(i,st=False):
    p=f'{D}/wav/{i}.wav'
    if not os.path.exists(p):
        q=f'{D}/nps/{i}.mp3'; r=subprocess.run(['ffmpeg','-v','error','-i',q,'-ac','2' if st else '1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; x=np.frombuffer(r,'f4'); return x.reshape(-1,2).copy() if st else x.copy()
    sr,x=wf.read(p); x=x.astype('f4')/(32768 if x.dtype==np.int16 else 2147483648 if x.dtype==np.int32 else 1); x=x.mean(1) if x.ndim>1 else x
    return ss.resample_poly(x,SR,sr).astype('f4') if sr!=SR else x
def L(i,a=0,b=None): USED[str(i)]=1; x=_raw(str(i)); x=x[int(a*SR):None if b is None else int(b*SR)]; return hp(x-x.mean(),28)
def f_(x,fc,t,o): return ss.sosfiltfilt(ss.butter(o,np.clip(np.array(fc)/(SR/2),1e-4,.98),t,output='sos'),x) if len(x)>60 else x
def hp(x,f,o=2): return f_(x,f,'high',o)
def lp(x,f,o=2): return f_(x,f,'low',o)
def bp(x,a,b,o=2): return f_(x,[a,b],'band',o)
def sh(x,f,db,high=True): # gentle shelf
    y=hp(x,f,1) if high else lp(x,f,1); return x+y*(10**(db/20)-1)
def dn(x,red=16,q=12,n=1024): # takes away the room: whatever is there in the quietest frames is turned down
    if len(x)<n*4: return x
    f,t,S=ss.stft(x,SR,nperseg=n,noverlap=n*3//4); A=np.abs(S); e=A.sum(0); k=e<=np.percentile(e,q); N=A[:,k].mean(1,keepdims=True)*1.7+1e-9; g=np.clip((A**2-N**2)/(A**2+1e-12),0,1)**.5; g=np.maximum(g,10**(-red/20)); g=ss.medfilt2d(g,(5,3)); _,y=ss.istft(S*g,SR,nperseg=n,noverlap=n*3//4); return y[:len(x)] if len(y)>=len(x) else np.pad(y,(0,len(x)-len(y)))
def env(x,ms=5): h=max(1,int(SR*ms/1000)); n=len(x)//h; return np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)+1e-14),h
def fade(x,a=.002,b=.03):
    x=x.copy(); n=min(len(x)//2,max(1,int(a*SR))); m=min(len(x)//2,max(1,int(b*SR))); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m)**1.5; return x
def trim(x,db=-46,pre=.003,post=.02):
    e,h=env(x,3); d=20*np.log10(e/e.max()); k=np.where(d>db)[0]; y=x[max(0,int(k[0]*h-pre*SR)):min(len(x),int(k[-1]*h+h+post*SR))]; return fade(y,.001,min(.22,len(y)/SR*.3))
def soft(x,k=9.,hold=.02): t=np.maximum(np.arange(len(x))/SR-hold,0); return x*np.exp(-t*k) # dies away
def onsets(x,gap=.12,rise=5,drop=24):
    e,h=env(x,4); d=20*np.log10(e); m=d.max(); fl=np.percentile(d,25); th=max(m-drop,fl+6); r=np.array([d[max(0,i-7):i].min() if i else d[0] for i in range(len(d))]); on=[]; last=-1e9
    for i in range(len(d)):
        if d[i]>th and d[i]-r[i]>rise and (i-last)*h/SR>gap: on.append(i); last=i
    return [int(max(0,i*h-.004*SR)) for i in on]
def cut(x,gap=.15,mx=.6,mn=.03,rise=5,drop=24,tail=-40): # every separate hit, loudest first
    o=onsets(x,gap,rise,drop); S=[]
    for k,a in enumerate(o):
        b=min(len(x),a+int(mx*SR),o[k+1]-int(.004*SR) if k+1<len(o) else len(x)); y=x[a:b]
        if len(y)<mn*SR: continue
        e,h=env(y,5); d=20*np.log10(e/e.max()); p=int(np.argmax(e)); q=[j for j in range(p,len(d)) if d[j]<tail]; y=y[:q[0]*h] if q else y
        if len(y)>=mn*SR: S.append(fade(y,.001,min(.16,len(y)/SR*.55)))
    S.sort(key=lambda y:-np.abs(y).max()); return S
def sp(x,r): # varispeed: slower is lower and longer, as with tape
    if abs(r-1)<.003: return x
    from fractions import Fraction
    f=Fraction(1/r).limit_denominator(60); return ss.resample_poly(x,f.numerator,f.denominator)
def nrm(x,g=1.): return x/(np.abs(x).max()+1e-9)*g
def gdb(x,db): return x*10**(db/20)
_kb,_ka=None,None
def loud(x,w=.05): # loudness as the ear weighs it (BS.1770 curve), over the loudest moment
    y=sh(hp(x,60,1),1700,4); n=int(w*SR); y=np.pad(y,(0,max(0,n-len(y)))); p=np.convolve(y**2,np.ones(n)/n,'valid'); return 10*np.log10(p.max()+1e-12)-.7
def lay(*p): # (sound, dB, seconds in)
    p=[q if len(q)==3 else (*q,0) for q in p]; p=[(fade(x,.0005,min(.6,len(x)/SR*.4)) if len(x)>.25*SR else x,g,t) for x,g,t in p]; n=max(len(x)+int(t*SR) for x,_,t in p); o=np.zeros(n)
    for x,g,t in p: i=int(t*SR); o[i:i+len(x)]+=nrm(x)*10**(g/20)
    return o
def punch(x,amt=.5,at=.004,rel=.06): # lets the first instant through and leans on what follows
    e=np.abs(x); a1=np.exp(-1/(SR*.001)); f=ss.lfilter([1-np.exp(-1/(SR*at))],[1,-np.exp(-1/(SR*at))],e); s=ss.lfilter([1-np.exp(-1/(SR*rel))],[1,-np.exp(-1/(SR*rel))],e); g=np.clip((f+1e-4)/(s+1e-4),.4,3)**amt; return x*g
def sat(x,d=1.5): return np.tanh(nrm(x)*d)/np.tanh(d)
def lim(x,c=.89):
    a=np.abs(x); n=int(.0015*SR); from scipy.ndimage import maximum_filter1d,uniform_filter1d; m=maximum_filter1d(a,2*n+1); g=np.minimum(1,c/(m+1e-9)); g=uniform_filter1d(g,n); return np.clip(x*g,-c,c)
def loop(x,sec,xf=1.5): # a length that joins its own beginning
    n=int(sec*SR); k=int(xf*SR); x=x[:n+k] if x.ndim==1 else x[:n+k]; t=np.linspace(0,1,k); 
    if x.ndim>1: t=t[:,None]
    y=x[:n].copy(); y[:k]=x[:k]*np.sqrt(t)+x[n:n+k]*np.sqrt(1-t); return y
def go(x,db=-15,pre=.004): # starts where the sound starts
    e,h=env(x,3); d=20*np.log10(e/e.max()); k=int(np.argmax(d>db)); return x[max(0,int(k*h-pre*SR)):]
COUNT={}
def out(name,V,lu=-16,a=.001,b=.03,cap=.89): # every take of a sound brought to the same loudness
    V=[v for v in V if v is not None and len(v)>200]; R=[]
    for k,x in enumerate(V):
        e,h=env(x,10); q=np.where(20*np.log10(e/e.max())>-52)[0]; x=x[:min(len(x),int((q[-1]+4)*h))]
        x=fade(np.asarray(x,'f8'),a,b); x=x*10**((lu-loud(x))/20); x=lim(x,cap); wf.write(f'{OUT}/{name}~{k}.wav',SR,(x*32767).astype('i2')); R.append((round(len(x)/SR,2),round(loud(x),1)))
    COUNT[name]=R; print(f'{name:12s} {len(V):2d}  ',' '.join(f'{d}s/{l}' for d,l in R[:6]),flush=True)
def sheet(names,fn,take=4,W=360,H=150): # a picture of the sounds, to check them by eye: low at the bottom, 0 to 14 kHz, two seconds wide
    import cv2,glob
    F=[]; [F.extend(sorted(glob.glob(f'{OUT}/{n}~*.wav'))[:take]) for n in names]; R=[]
    for f in F:
        sr,x=wf.read(f); x=x/32768.; x=x if x.ndim==1 else x[:,0]; _,_,S=ss.stft(np.pad(x,(0,600)),sr,nperseg=512,noverlap=512-96); d=20*np.log10(np.abs(S[:164])+1e-7); g=(np.clip((d+105)/75,0,1)*255).astype('u1')[::-1]; w=max(4,int(min(1,len(x)/sr/2)*W)); im=np.zeros((H,W,3),'u1'); im[:]=(26,22,20); im[:,:w]=cv2.applyColorMap(cv2.resize(g,(w,H),interpolation=cv2.INTER_AREA),cv2.COLORMAP_INFERNO); cv2.putText(im,os.path.basename(f)[:-4]+f' {len(x)/sr:.2f}s',(6,14),0,.42,(255,255,255),1,16); R.append(im)
    while len(R)%4: R.append(np.zeros((H,W,3),'u1'))
    cv2.imwrite(fn,np.vstack([np.hstack(R[i:i+4]) for i in range(0,len(R),4)]),[1,85])

def src(ids,fn,sec=12,W=900,H=120): # the recordings themselves, one line each, a mark every second
    import cv2; J=json.load(open(D+'/cc0.json')); R=[]
    for i in ids:
        x=_raw(str(i)); x=x/(np.abs(x).max()+1e-9); T=max(sec,1); y=x[:int(T*SR)]; _,_,S=ss.stft(np.pad(y,(0,600)),SR,nperseg=1024,noverlap=1024-256); d=20*np.log10(np.abs(S[:190])+1e-7); g=(np.clip((d+95)/70,0,1)*255).astype('u1')[::-1]; w=max(4,int(len(y)/SR/T*W)); im=np.zeros((H,W,3),'u1'); im[:]=(26,22,20); im[:,:w]=cv2.applyColorMap(cv2.resize(g,(w,H),interpolation=cv2.INTER_AREA),cv2.COLORMAP_INFERNO)
        for t in range(int(T)+1): im[-6:,min(W-1,int(t/T*W))]=255
        cv2.putText(im,f"{i} {(J.get(str(i)) or {'title':''})['title'][:50].encode('ascii','ignore').decode()} {len(x)/SR:.1f}s",(6,13),0,.42,(255,255,255),1,16); R.append(im)
    if len(R)%2: R.append(np.zeros((H,W,3),'u1'))
    cv2.imwrite(fn,np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,82])
