# boss.sh <class> <vael|gorrund|ysolde|aurenoth> [frames] [gap] [level]: start the boss fight directly
rm -f Captures/f.jpg Captures/f[0-9]*.jpg
python3 Tools/u.py cs 'var g=Gloam.Game.I; g.meta.cls="'$1'"; g.Begin(); Gloam.Scenes.Stop(); g.TestBoss("'$2'",'${5:-8}'); Gloam.Bot.On(.8f); '"${6:-}"' return 1;' | grep -v "^1$"
sleep 7; N=${3:-8}; for i in $(seq 1 $N); do python3 Tools/u.py shot f$i "" ${4:-1.5} | tail -n +2; done; cd Captures; ../Tools/.venv/bin/python -c "
import cv2,numpy as np
I=[cv2.resize(cv2.imread(f'f{i}.jpg'),(840,472)) for i in range(1,$N+1)]; cv2.imwrite('f.jpg',np.vstack([np.hstack(I[i:i+2]) for i in range(0,$N-1,2)]),[1,85])"
