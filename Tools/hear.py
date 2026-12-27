# hear.py <file.f32> <rate>: peak, clipping, loudness over time, tonal balance
import numpy as np,sys
from scipy.signal import butter,sosfilt,welch
x=np.fromfile(sys.argv[1],'f4').reshape(-1,2)*(float(sys.argv[3]) if len(sys.argv)>3 else 1); sr=int(sys.argv[2]); m=x.mean(1); n=len(m); print(f'{n/sr:.1f}s  peak {abs(x).max():.2f}  over 1.0: {(abs(x)>1).mean()*100:.3f}%')
w=int(.4*sr); r=np.array([np.sqrt((x[i:i+w]**2).mean()) for i in range(0,n-w,w)]); db=20*np.log10(r+1e-9); print('loudness dB rms per .4s: p10 %.1f  median %.1f  p95 %.1f  max %.1f'%(*np.percentile(db,[10,50,95]),db.max()))
f,p=welch(m,sr,nperseg=8192); tot=p.sum()
for a,b in((20,60),(60,120),(120,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)): print(f'{a:>5}-{b:<5} {10*np.log10(p[(f>=a)&(f<b)].sum()/tot+1e-9):6.1f} dB')
