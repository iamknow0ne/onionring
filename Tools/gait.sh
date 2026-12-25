# gait.sh <out> <held> <mag> [n] [extra C#]: the horse from the side, a strip of stills in slow motion
python3 Tools/u.py cs 'Gloam.Cam.I.dist=2.5f; Gloam.Player.I.Lock=null; Gloam.Game.fast=1; Gloam.Cam.I.yaw='${6:-10}'; Gloam.Cam.I.pitch=2; Gloam.Inp.botLook=Vector2.zero; Gloam.Inp.botHeld.Clear(); string hk="'$2'"; if(hk.Length>4) Gloam.Inp.botHeld.Add("'$2'"); Gloam.Inp.botMove=new Vector2('$3'f,0); GameObject.Find("canvas").GetComponent<Canvas>().enabled=false; return 1;' >/dev/null; sleep ${7:-2.2}
python3 Tools/u.py cs 'Gloam.Game.fast=.04f; '"$5"' return 1;' >/dev/null; L=""; for i in $(seq 1 ${4:-6}); do python3 Tools/u.py shot $1_$i "" .15 | tail -1; done
python3 Tools/u.py cs 'Gloam.Game.fast=1; Gloam.Inp.botMove=Vector2.zero; Gloam.Inp.botHeld.Clear(); Gloam.Cam.I.dist=4.6f; GameObject.Find("canvas").GetComponent<Canvas>().enabled=true; return 1;' >/dev/null
Tools/.venv/bin/python - $1 ${4:-6} <<'P'
import cv2,numpy as np,sys
n=int(sys.argv[2]); I=[]
for i in range(1,n+1):
    a=cv2.imread('Captures/%s_%d.jpg'%(sys.argv[1],i)); h,w=a.shape[:2]; a=a[int(h*.12):int(h*.98),int(w*.17):int(w*.83)]; I.append(cv2.resize(a,(620,int(620*a.shape[0]/a.shape[1]))))
while len(I)%3: I.append(I[0]*0)
cv2.imwrite('Captures/%s.jpg'%sys.argv[1],np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]),[1,86])
P
rm -f Captures/$1_*.jpg
