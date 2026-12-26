# close.sh "<weapons>" [class]: weapon in hand, front and side, close -> Captures/close.jpg
python3 Tools/u.py cs 'Gloam.Inp.bot=true; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); g.meta.cls="'${2:-warden}'"; g.Begin(); Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Inp.botDown.Clear(); Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1; g.Apply(); return 1;' >/dev/null; sleep 4; L=""
for w in $1; do python3 Tools/u.py cs 'var p=Gloam.Player.I; p.wp[p.wi]=new Gloam.Wpn("'$w'",2,""); p.Dress(); Gloam.Cam.I.free=true; return 1;' >/dev/null; sleep 1; for a in 35 -60; do python3 Tools/u.py shot c_$w$a 'var p=Gloam.Player.I; var c=Camera.main; var q=p.transform.position+Quaternion.Euler(0,p.yaw+'$a',0)*Vector3.forward*2.9f+Vector3.up*1.35f; c.transform.position=q; c.transform.rotation=Quaternion.LookRotation(p.transform.position+Vector3.up*1.05f-q); c.fieldOfView=48; Gloam.Hud.I.gameObject.SetActive(true); return 1;' .5 >/dev/null; L="$L c_$w$a"; done; done
cd Captures; ../Tools/.venv/bin/python - $L <<'P'
import cv2,numpy as np,sys
I=[cv2.resize(cv2.imread(f+'.jpg')[40:720,290:970],(480,480)) for f in sys.argv[1:]]; n=4; cv2.imwrite('close.jpg',np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]),[1,86])
P
