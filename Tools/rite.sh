#!/bin/bash
# rite.sh <out> <weapon> <foe> <rite id> [hp] [cam: 0 own, or angle]: one act for two, held still at even steps
cd "$(dirname "$0")/.."; python3 - "$@" <<'P'
import sys,time,os; sys.path.insert(0,'Tools'); import u
O,W,F,R=sys.argv[1:5]; hp=sys.argv[5] if len(sys.argv)>5 else '1'; cam=sys.argv[6] if len(sys.argv)>6 else '0'; C=u.cs; N=int(os.environ.get('N','9')); L=[]
r=C('AudioListener.volume=0; Gloam.Game.fast=1; Gloam.Inp.bot=true; Gloam.Inp.botDown.Clear(); Gloam.Inp.botHeld.Clear(); Gloam.Inp.botMove=Vector2.zero; var g=Gloam.Game.I; if(g.mode!="run"){ g.meta=new Gloam.Meta(); g.Begin(); } Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1f; g.Apply(); foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; return 1;'); time.sleep(.5)
r=C('Gloam.Rite.hold=1e9f; if(Gloam.Rite.I) GameObject.Destroy(Gloam.Rite.I.gameObject); Gloam.Sky.I.hour=Gloam.Game.I.hour=%sf; Gloam.Gore.Clear(); foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ Gloam.Actor.all.Remove(a); GameObject.Destroy(a.gameObject); } foreach(var c in UnityEngine.Object.FindObjectsByType<Gloam.Corpse>()) if(!c.GetComponent<Gloam.Player>()) GameObject.Destroy(c.gameObject); Gloam.Trail.I.Clear(); Gloam.Game.I.Warp(new Vector3(20f,0,-428f)); var p=Gloam.Player.I; p.yaw=60; Gloam.Cam.I.Snap(60); p.wp[p.wi]=new Gloam.Wpn("%s",2,""); p.Dress(); p.blood=0; p.SetBlood(null,0); return 1;'%(os.environ.get('H','11'),W)); time.sleep(1.3)
back='true' if os.environ.get('B')=='1' else 'false'
print(C('var p=Gloam.Player.I; p.yaw=60; Gloam.Rite.force="%s"; Gloam.RitDef d=null; foreach(var q in Gloam.Rites.All) if(q.id=="%s") d=q; bool bk=d.back; var e=Gloam.Enemy.Spawn("%s",p.transform.position+p.Fwd*1.9f,p.yaw+(bk?0:180),1); e.dormant=true; e.lesson=true; if(%s>1){ e.maxHp=e.hp=%s; } else e.hp=1; if(!bk) e.broken=3; e.name="foe"; return 1;'%(R,R,F,hp,hp))); time.sleep(.7)
print(C('Gloam.Rite.hold=.0f; var p=Gloam.Player.I; Gloam.Enemy e=null; foreach(var a in Gloam.Actor.all) if(a.name=="foe") e=(Gloam.Enemy)a; bool bk=false; foreach(var q in Gloam.Rites.All) if(q.id=="%s") bk=q.back; var r=Gloam.Rite.Begin(p,e,bk,4); return r?("dur "+r.D.dur+" "+new Gloam.Poser(p).Info+(e.human?" | "+new Gloam.Poser(e).Info:"")):"no rite";'%R))
D=float(C('return Gloam.Rite.I?Gloam.Rite.I.D.dur:2f;')); ts=[float(x) for x in os.environ['TS'].split(',')] if 'TS' in os.environ else [D*(i+.6)/N for i in range(N)]
if cam!='0': C('Gloam.Rite.hold=.25f; return 1;'); time.sleep(.6); print(C('var r=Gloam.Rite.I; var p=Gloam.Player.I; Gloam.Warm_.At(Vector3.Lerp(p.transform.position,r.Victim.transform.position,.5f)+Vector3.up*%sf,Quaternion.Euler(0,p.yaw+%s,0)*Vector3.forward*%sf+Vector3.up*.25f); return 1;'%(os.environ.get('Y','1.05'),cam,os.environ.get('Z','2.9'))))
for t in ts:
    C('Gloam.Rite.hold=%sf; return 1;'%t); time.sleep(float(os.environ.get('G','.55'))); f='%s_%d'%(O,len(L)); os.system('python3 Tools/u.py shot %s "" 0 >/dev/null'%f); L.append(f)
C('Gloam.Rite.hold=1e9f; Gloam.Rite.force=null; return 1;'); time.sleep(1.5); f='%s_%d'%(O,len(L)); os.system('python3 Tools/u.py shot %s "" 0 >/dev/null'%f); L.append(f)
print(C('string r=""; foreach(var a in Gloam.Actor.all) if(a.team!=0) r+=a.kind+" hp "+a.hp+" alive "+a.alive; return r+" st "+Gloam.Player.I.State;')); C('Gloam.Warm_.Look(0); return 1;')
open('/tmp/rite_list','w').write(' '.join(L))
P
Tools/.venv/bin/python - $1 $(cat /tmp/rite_list) <<'Q'
import cv2,numpy as np,sys,os
I=[]
for f in sys.argv[2:]:
    a=cv2.imread("Captures/"+f+".jpg"); h,w=a.shape[:2]; a=a[int(h*.06):int(h*.98),int(w*.21):int(w*.79)]; I.append(cv2.resize(a,(560,500),interpolation=cv2.INTER_AREA)); os.remove("Captures/"+f+".jpg")
while len(I)%5: I.append(np.zeros_like(I[0]))
cv2.imwrite("Captures/"+sys.argv[1]+".jpg",np.vstack([np.hstack(I[i:i+5]) for i in range(0,len(I),5)]),[1,86])
Q
tail -n 3000 /tmp/gloam_editor.log | grep -E "^[A-Za-z]*Exception" -A 4 | sort | uniq -c | head -14 | cut -c1-260
