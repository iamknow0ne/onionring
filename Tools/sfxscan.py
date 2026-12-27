# sfxscan.py: measures every recording so the good ones can be told from the poor ones: length, noise under the sound, brightness, how many separate hits
import os,json,sys,numpy as np
from multiprocessing import Pool
import scipy.io.wavfile as wf, scipy.signal as ss
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'dl','snd')
def load(i):
    p=f'{D}/wav/{i}.wav'; sr,x=wf.read(p); x=x.astype('f4')/32768 if x.dtype==np.int16 else x.astype('f4')/2147483648; x=x.mean(1) if x.ndim>1 else x; return sr,x
def env(x,sr,ms=5):
    h=max(1,int(sr*ms/1000)); n=len(x)//h; return np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)+1e-12),h
def onsets(x,sr,gap=.12,k=4.0):
    e,h=env(x,sr); d=20*np.log10(e+1e-6); fl=np.percentile(d,20); m=np.max(d); th=max(m-26,fl+9); on=[]; last=-9
    p=np.convolve(d,np.ones(6)/6,'full')[:len(d)]
    for i in range(1,len(d)):
        ref=p[i-1] if i>6 else d[:i].min() if i else -90
        if d[i]>th and d[i]-ref>k and (i-last)*h/sr>gap: on.append(i*h); last=i
    return on
def one(i):
    try:
        sr,x=load(i)
        if len(x)<800 or np.abs(x).max()<1e-3: return i,None
        e,h=env(x,sr,10); d=20*np.log10(e+1e-6); f,t,S=ss.stft(x,sr,nperseg=2048,noverlap=1024); P=(np.abs(S)**2); w=P.sum(0); hot=w>=np.percentile(w,70); sp=P[:,hot].mean(1); c=np.cumsum(sp)/sp.sum()
        return i,dict(dur=round(len(x)/sr,2),peak=round(float(np.abs(x).max()),2),clip=int((np.abs(x)>.985).sum()),snr=round(float(np.percentile(d,97)-np.percentile(d,6)),1),cen=int((f*sp).sum()/sp.sum()),lo=int(f[np.searchsorted(c,.1)]),hi=int(f[np.searchsorted(c,.97)]),top=int(f[np.where(10*np.log10(sp/sp.max()+1e-12)>-75)[0].max()]),on=len(onsets(x,sr)))
    except Exception as ex: return i,None
if __name__=='__main__':
    L=[f[:-4] for f in os.listdir(D+'/wav') if f.endswith('.wav')]
    with Pool(8) as p: R=dict(p.imap_unordered(one,L,8))
    json.dump({k:v for k,v in R.items() if v},open(D+'/scan.json','w')); print(len(L),'scanned',sum(v is None for v in R.values()),'unreadable')
