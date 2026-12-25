# fight.sh <class> "<enemy list>" [frames] [gap]: stage a fight at the landing and film stills
rm -f Captures/f.jpg Captures/f[0-9]*.jpg
L=$(echo $2 | sed 's/ /","/g'); N=${3:-6}
python3 Tools/u.py cs 'var g=Gloam.Game.I; g.meta.cls="'$1'"; g.Begin(); var q=Gloam.World.I.wicks[0]+new Vector3('${5:-0,0,-12}'); var ks=new[]{"'$L'"}; Gloam.Hud.I.Card("",""); for(int i=0;i<ks.Length;i++){ var e=Gloam.Enemy.Spawn(ks[i],q+new Vector3(i*2.2f-ks.Length*1.1f,0,-2),0,1); e.Alert(); } Gloam.Bot.On('${6:-.8f}'); return 1;' | grep -v "^1$"
sleep 1; for i in $(seq 1 $N); do python3 Tools/u.py shot f$i "" ${4:-1.1} | tail -n +2; done; cd Captures; ../Tools/.venv/bin/python -c "
import cv2,numpy as np
I=[cv2.resize(cv2.imread(f'f{i}.jpg'),(840,472)) for i in range(1,$N+1)]; cv2.imwrite('f.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,$N-1,2)]),[1,85])"
