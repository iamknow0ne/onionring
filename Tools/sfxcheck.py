# sfxcheck.py: listens with a ruler. For every clip: how late it starts, whether it clips, whether it ends abruptly, whether it hums or holds DC
import glob,collections; from snd import *
B=collections.defaultdict(list); W=[]
for f in sorted(glob.glob(OUT+'/*.wav')):
    n=os.path.basename(f)[:-4]; sr,x=wf.read(f); x=x/32768.; m=x if x.ndim==1 else x.mean(1); e,h=env(m,3); d=20*np.log10(e/e.max()+1e-9); late=int(np.argmax(d>-14))*3; end=np.abs(m[-int(.004*SR):]).max()/np.abs(m).max(); B[n.split('~')[0]].append((len(m)/sr,late,-99 if len(m)>13*SR else loud(m),np.abs(m).max(),end)); w=[]
    if not n.endswith('_loop') and end>.08: w.append(f'ends hard {end:.2f}')
    if abs(m.mean())>.002: w.append('dc')
    if (np.abs(x)>.999).sum()>3: w.append('clips')
    if sr!=SR: w.append(f'rate {sr}')
    if w: W.append(n+': '+', '.join(w))
for k,v in B.items(): a=np.array(v); print(f'{k:14s}{len(v):3d}  {a[:,0].min():.2f}-{a[:,0].max():.2f}s  late {int(a[:,1].max()):4d} ms  loud {a[:,2].min():.0f}..{a[:,2].max():.0f}')
print(len(W),'warnings',W[:20]); print(sum(len(v) for v in B.values()),'clips')
