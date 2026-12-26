#!/bin/bash
# swing.sh <out> <weapon> <light|heavy|art> [hour] [foe]: one blow landing, in slow motion
cd "$(dirname "$0")/.."; O=$1; python3 Tools/u.py cs 'AudioListener.volume=0; Gloam.Game.fast=1; Gloam.Inp.bot=true; Gloam.Inp.botDown.Clear(); Gloam.Inp.botHeld.Clear(); Gloam.Inp.botMove=Vector2.zero; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); g.Begin(); Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1f; g.Apply(); foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; return 1;' >/dev/null; sleep 1
python3 Tools/u.py cs "Gloam.Sky.I.hour=Gloam.Game.I.hour=${4:-10}f; Gloam.Game.I.Warp(new Vector3(20f,0,-428f)); var p=Gloam.Player.I; p.yaw=60; Gloam.Cam.I.Snap(60); p.wp[p.wi]=new Gloam.Wpn(\"$2\",2,\"\"); p.Dress(); return 1;" >/dev/null; sleep 2
python3 Tools/u.py cs 'var p=Gloam.Player.I; foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ Gloam.Actor.all.Remove(a); GameObject.Destroy(a.gameObject); } var e=Gloam.Enemy.Spawn("'${5:-knight}'",p.transform.position+p.Fwd*1.9f,p.yaw+180,1); e.dormant=true; e.maxHp=e.hp=900; return 1;' >/dev/null; sleep 1.2
python3 Tools/u.py cs 'Gloam.Cam.I.yaw='${Y:-95}'; Gloam.Cam.I.pitch=9; Gloam.Game.fast='${S:-.05f}'; Gloam.Inp.botDown.Add("'$3'"); return 1;' >/dev/null; sleep ${W:-2}; python3 Tools/u.py cs 'Gloam.Inp.botDown.Clear(); return 1;' >/dev/null; L=""
for i in $(seq 1 ${N:-10}); do python3 Tools/u.py shot $O$i "" ${G:-.7} >/dev/null; L="$L $O$i"; done; python3 Tools/u.py cs 'Gloam.Game.fast=1; return 1;' >/dev/null
Tools/.venv/bin/python - $O $L <<'P'
import cv2,numpy as np,sys,os
I=[]
for f in sys.argv[2:]:
    a=cv2.imread('Captures/'+f+'.jpg'); h,w=a.shape[:2]; I.append(cv2.resize(a[int(h*.14):int(h*.94),int(w*.14):int(w*.86)],(800,500),interpolation=cv2.INTER_AREA)); os.remove('Captures/'+f+'.jpg')
cv2.imwrite('Captures/%s.jpg'%sys.argv[1],np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I)-1,2)]),[1,86])
P
