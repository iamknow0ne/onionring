# film2.sh <scene> <stills> <gap> : several scenes one after another -> Captures/s_<scene>.jpg
python3 Tools/u.py cs 'Gloam.Inp.bot=true; Gloam.Scenes.Film=true; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); g.Begin(); Gloam.Dbg.clock=true; Gloam.Dbg.god=true; return 1;' | grep -v "^1$"; sleep 6
for s in $1; do python3 Tools/u.py cs 'Gloam.Scenes.Stop(); Gloam.Scenes.Play("'$s'",null); return 1;' | grep -v "^1$"; for i in $(seq 1 $2); do python3 Tools/u.py shot f$i "" ${3:-.7} | tail -n +2; done; cd Captures; ../Tools/.venv/bin/python -c "
import cv2,numpy as np
I=[cv2.resize(cv2.imread(f'f{i}.jpg'),(840,472))[52:420] for i in range(1,$2+1)]; cv2.imwrite('s_$s.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,$2-1,2)]),[1,85])"; cd ..; done
