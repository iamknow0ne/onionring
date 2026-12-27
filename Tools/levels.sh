# levels.sh <names…>: plays each sound once, 3 m away, with music and air off, and measures how loud each really comes out (dB, loudest 100 ms, and peak)
N="$*"; Q=$(python3 -c "import sys; print('new[]{'+','.join('\"%s\"'%a for a in sys.argv[1:])+'}')" $N); C=$(echo $N | wc -w)
python3 Tools/u.py cs "Gloam.Inp.bot=true; var g=Gloam.Game.I; if(g.mode!=\"run\"){ g.meta=new Gloam.Meta(); g.Begin(); Gloam.Scenes.Stop(); } Gloam.Dbg.god=true; Gloam.Bot.Off(); Gloam.Sky.I.hour=g.hour=11; Gloam.Dbg.clock=true; Gloam.Cfg.C.sfx=1; Gloam.Cfg.C.music=0; Gloam.Cfg.C.amb=0; g.Warp(new Vector3(20,0,-428)); AudioListener.volume=.02f; return 1;" | grep -v "^1$"; sleep 4
python3 Tools/u.py cs "AudioListener.volume=.02f; Gloam.Rec.Go(); var n=$Q; var cm=Camera.main.transform; for(int i=0;i<n.Length;i++) Gloam.Audio.Play(n[i],cm.position+cm.forward*3,1,1,1+i*1.6f); return 1;" >/dev/null; sleep $((C*8/5+3)); python3 Tools/u.py cs 'Gloam.Cfg.C.music=.8f; Gloam.Cfg.C.amb=.9f; return Gloam.Rec.Stop("levels");'
Tools/.venv/bin/python - $N <<'P'
import numpy as np,sys
x=np.fromfile('Captures/levels.f32','f4').reshape(-1,2)*50; n=sys.argv[1:]; w=4800; r=np.sqrt(np.convolve((x**2).mean(1),np.ones(w)/w,'same')); 
b=int(1.6*48000); 
# where the grid starts: best alignment of energy with 1.6 s slots
o=max(range(0,3*48000,2400),key=lambda o: sum(1 for i in range(len(n)) if o+(i+1)*b<=len(r) and r[max(0,o+i*b-4000):o+i*b+100].max()*3<r[o+i*b:o+i*b+24000].max()))
for i,k in enumerate(n):
    s=r[o+i*b:o+(i+1)*b]; p=abs(x[o+i*b:o+(i+1)*b]).max() if len(s) else 0
    if len(s): print(f'{k:12s} {20*np.log10(s.max()+1e-6):6.1f} dB  peak {p:.2f}')
P
