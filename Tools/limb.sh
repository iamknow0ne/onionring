# limb.sh <out> "<weapon>:<light|heavy|art>:<foe>:<hp>" ...: one blow each, pictured from the side while it happens and after
cd "$(dirname "$0")/.."; python3 - "$@" <<'P'
import sys,time,os; sys.path.insert(0,'Tools'); import u
O=sys.argv[1]; C=u.cs; L=[]
C('AudioListener.volume=0; Gloam.Game.fast=1; Gloam.Inp.bot=true; Gloam.Inp.botDown.Clear(); Gloam.Inp.botHeld.Clear(); Gloam.Inp.botMove=Vector2.zero; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); g.Begin(); Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Dbg.cd=true; Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1f; g.Apply(); foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; return 1;'); time.sleep(1)
C('Gloam.Sky.I.hour=Gloam.Game.I.hour=%sf; Gloam.Game.I.Warp(new Vector3(20f,0,-428f)); return 1;'%os.environ.get('H','11')); time.sleep(2.5)
def shot(): f='%s_%d'%(O,len(L)); os.system('python3 Tools/u.py shot %s "" 0 >/dev/null'%f); L.append(f)
for q in sys.argv[2:]:
    w,k,foe,hp=q.split(':'); wait=float(os.environ.get('T','.55'))
    C('Gloam.Game.fast=1; Gloam.Gore.Clear(); foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ Gloam.Actor.all.Remove(a); GameObject.Destroy(a.gameObject); } foreach(var c in UnityEngine.Object.FindObjectsByType<Gloam.Corpse>()) GameObject.Destroy(c.gameObject); Gloam.Trail.I.Clear(); Gloam.Game.I.Warp(new Vector3(20f,0,-428f)); var p=Gloam.Player.I; p.yaw=60; p.wp[p.wi]=new Gloam.Wpn("%s",2,""); p.Dress(); return 1;'%w); time.sleep(.8)
    C('var p=Gloam.Player.I; p.yaw=60; var e=Gloam.Enemy.Spawn("%s",p.transform.position+p.Fwd*%s,p.yaw+180,1); e.dormant=true; e.maxHp=Mathf.Max(100,%s); e.hp=%s; Gloam.Warm_.At(e.transform.position+Vector3.up*1.05f,Quaternion.Euler(0,60+%s,0)*Vector3.forward*2.5f+Vector3.up*.35f); return 1;'%(foe,os.environ.get('D','1.7f'),hp,hp,os.environ.get('A','205'))); time.sleep(.9)
    C('Gloam.Game.fast=.12f; Gloam.Inp.botDown.Add("%s"); return 1;'%k); time.sleep(.5); C('Gloam.Inp.botDown.Clear(); return 1;')
    for i in range(40):
        time.sleep(.12)
        if C('var e=(Gloam.Enemy)null; foreach(var a in Gloam.Actor.all) if(a.team!=0) e=(Gloam.Enemy)a; return (e==null||!e.alive||e.hp<%s).ToString();'%hp)=='True': break
    time.sleep(.25); shot(); time.sleep(.9); shot(); C('Gloam.Game.fast=1; return 1;'); time.sleep(2.2); shot()
    print(q,C('string r=""; foreach(var a in Gloam.Actor.all) if(a.team!=0) r+=a.kind+" hp "+a.hp+" alive "+a.alive+" lost "+string.Join(",",System.Linq.Enumerable.Select(a.lost,x=>x?x.name:"-")); return r;'))
C('Gloam.Warm_.Look(0); return 1;')
os.system('Tools/.venv/bin/python - %s %s <<Q\nimport cv2,numpy as np,sys\nI=[cv2.resize(cv2.imread("Captures/"+f+".jpg"),(800,450),interpolation=cv2.INTER_AREA) for f in sys.argv[2:]]\ncv2.imwrite("Captures/"+sys.argv[1]+".jpg",np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]),[1,87])\nQ'%(O,' '.join(L)))
P
tail -n 3000 /tmp/gloam_editor.log | grep -E "^[A-Za-z]*Exception" -A 4 | head -14 | cut -c1-220
