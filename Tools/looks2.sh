#!/bin/bash
# looks2.sh <out> "<set|h,c,g,l>:<weapon>:<class>" ...: the hero dressed in each, front three-quarter and back
cd "$(dirname "$0")/.."; python3 - "$@" <<'P'
import sys,time,os; sys.path.insert(0,'Tools'); import u
O=sys.argv[1]; C=u.cs; L=[]; H=os.environ.get('H','11')
C('AudioListener.volume=0; Gloam.Game.fast=1; Gloam.Inp.bot=true; Gloam.Inp.botDown.Clear(); Gloam.Inp.botMove=Vector2.zero; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); g.Begin(); Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Dbg.blind=true; Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1f; g.Apply(); foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; return 1;'); time.sleep(1)
C('Gloam.Sky.I.hour=Gloam.Game.I.hour=%sf; Gloam.Game.I.Warp(new Vector3(26,0,-431)); return 1;'%H); time.sleep(2)
for q in sys.argv[2:]:
    s,w,*cl=q.split(':'); ids=s.split(',') if ',' in s else [k+'_'+s for k in 'hcgl']
    if cl: C('Gloam.Game.I.Recast("%s"); return 1;'%cl[0]); time.sleep(.6)
    r=C('var p=Gloam.Player.I; p.yaw=%s; string[] id={"%s"}; for(int i=0;i<4;i++) if(Gloam.GearDef.Get(id[i])!=null) p.worn[i]=new Gloam.Gear(id[i]); p.Outfit(); p.wp[p.wi]=new Gloam.Wpn("%s"); p.Dress(); foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ Gloam.Actor.all.Remove(a); GameObject.Destroy(a.gameObject); } Gloam.Warm_.At(p.transform.position+Vector3.up*%sf,new Vector3(%s)); return p.worn[1].id;'%(os.environ.get('YAW','0'),'","'.join(ids),w,os.environ.get('Y','1.0'),os.environ.get('V','1.35f,.30f,2.35f')))
    time.sleep(1.8); f='%s_%d'%(O,len(L)); os.system('python3 Tools/u.py shot %s "" 0 >/dev/null'%f); L.append(f)
    if os.environ.get('BK','1')=='1': C('var p=Gloam.Player.I; Gloam.Warm_.At(p.transform.position+Vector3.up*1.0f,new Vector3(1.2f,.35f,-2.45f)); return 1;'); time.sleep(.6); f='%s_%d'%(O,len(L)); os.system('python3 Tools/u.py shot %s "" 0 >/dev/null'%f); L.append(f)
C('Gloam.Warm_.Look(0); return 1;'); open('/tmp/looks_list','w').write(' '.join(L))
P
Tools/.venv/bin/python - $1 $(cat /tmp/looks_list) <<'Q'
import cv2,numpy as np,sys,os
I=[]
for f in sys.argv[2:]:
    a=cv2.imread("Captures/"+f+".jpg"); h,w=a.shape[:2]; a=a[int(h*.02):int(h*.98),int(w*.31):int(w*.69)]; I.append(cv2.resize(a,(500,710),interpolation=cv2.INTER_AREA)); os.remove("Captures/"+f+".jpg")
K=int(os.environ.get('COL','4'))
while len(I)%K: I.append(np.zeros_like(I[0]))
cv2.imwrite("Captures/"+sys.argv[1]+".jpg",np.vstack([np.hstack(I[i:i+K]) for i in range(0,len(I),K)]),[1,88])
Q
