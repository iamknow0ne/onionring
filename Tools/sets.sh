# sets.sh <out> "head,body,hands,legs" "..." : armour on the figure, seen as the satchel shows it
O=$1; shift; N=""; k=0; for s in "$@"; do k=$((k+1)); python3 Tools/u.py cs 'var p=Gloam.Player.I; var q="'$s'".Split((char)44); for(int i=0;i<4;i++) p.worn[i]=new Gloam.Gear(q[i]); p.Outfit(); Gloam.Hud.I.KitAt(0,null,false); GameObject.Find("canvas").GetComponent<Canvas>().enabled=false; return 1;' >/dev/null; python3 Tools/u.py shot $O$k "" .9 >/dev/null; N="$N $O$k"; done; python3 Tools/u.py cs 'GameObject.Find("canvas").GetComponent<Canvas>().enabled=true; Gloam.Hud.I.SendMessage("Shut"); return 1;' >/dev/null
Tools/.venv/bin/python - $O $k <<'P'
import cv2,numpy as np,sys
n=int(sys.argv[2]); I=[]
for i in range(1,n+1): a=cv2.imread('Captures/%s%d.jpg'%(sys.argv[1],i)); h,w=a.shape[:2]; I.append(cv2.resize(a[int(h*.1):,int(w*.33):int(w*.68)],(450,650)))
while len(I)%4: I.append(I[0]*0)
cv2.imwrite('Captures/%s.jpg'%sys.argv[1],np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]),[1,86])
P
for i in $(seq 1 $k); do rm -f Captures/$O$i.jpg; done
