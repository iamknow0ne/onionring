# elem.sh: stages each reaction and films it -> Captures/elem.jpg
C(){ python3 Tools/u.py cs "$1" 2>&1 | grep -v "^1$"; }
C 'Gloam.Inp.bot=true; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); g.Begin(); Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Inp.botDown.Clear(); Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=.8f; g.Apply(); return 1;'; sleep 5
F='var p=Gloam.Player.I; var q=p.transform.position+p.Fwd*6; var r=Vector3.Cross(Vector3.up,p.Fwd); System.Action<string,Vector3> S=(k,o)=>{ var e=Gloam.Enemy.Spawn(k,q+o,p.yaw+180,1); e.dormant=true; e.maxHp=e.hp=400; };'
WP(){ C "Gloam.Game.I.Warp(new Vector3($1)); Gloam.Player.I.yaw=$2; Gloam.Cam.I.Snap($2); foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ Gloam.Actor.all.Remove(a); GameObject.Destroy(a.gameObject); } return 1;"; sleep ${3:-2.5}; }
WP "12,0,-440" 100
C "$F S(\"pilgrim\",r*1.2f); S(\"husk\",r*-1.4f); Gloam.Elem.Burst(\"fire\",q+Vector3.up*.2f,2.8f,30,p); return 1;"; python3 Tools/u.py shot e1 "" .9 | tail -n +2; python3 Tools/u.py shot e2 "" 3.5
C "$F foreach(var a in Gloam.Actor.all) if(a.team!=0) q=a.transform.position; Gloam.Elem.Burst(\"water\",q,4.5f,0,p); return 1;"; python3 Tools/u.py shot e3 "" .3
WP "-20,0,-436" 200
C "$F S(\"pilgrim\",r*1.2f); S(\"husk\",r*-1.4f); S(\"knight\",p.Fwd*1.2f); Gloam.Elem.Burst(\"water\",q,3,0,p); Gloam.Elem.Burst(\"ice\",q+Vector3.up*.2f,2.8f,18,p); return 1;"; python3 Tools/u.py shot e4 "" 1.2
C "$F foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ a.Hurt(new Gloam.Hit{dmg=30,p=a.Center,dir=p.Fwd,heavy=true,src=p}); break; } return 1;"; python3 Tools/u.py shot e5 "" .15
WP "-20,0,-428" 160
C "$F S(\"pilgrim\",r*1.4f); S(\"husk\",r*-1.6f); S(\"knight\",p.Fwd*1.5f); Gloam.Elem.Burst(\"water\",q,4,0,p); Gloam.Elem.Burst(\"storm\",q+Vector3.up*.2f,2.8f,40,p); return 1;"; python3 Tools/u.py shot e6 "" .02
WP "8,0,-452" 180
C "$F S(\"pilgrim\",r*1.4f); Gloam.Break.Pitch(q,null); Gloam.Break.Pitch(q+r*1.1f,null); Gloam.Break.Pitch(q-r*1.2f,null); return 1;"; python3 Tools/u.py shot e7 "" 1; C "$F Gloam.Elem.Burst(\"fire\",q+Vector3.up*.5f,1.5f,20,p); return 1;"; python3 Tools/u.py shot e8 "" .7; python3 Tools/u.py shot e9 "" 3
C 'var c=Gloam.World.I.poi["lake"].pos; Gloam.Game.I.Warp(c+new Vector3(0,0,-20)); Gloam.Player.I.yaw=0; Gloam.Cam.I.Snap(0); return 1;'; sleep 3
C "$F S(\"pilgrim\",Vector3.zero); return 1;"; sleep .6; C "$F Gloam.Elem.Burst(\"fire\",q+Vector3.up*.2f,2.8f,30,p); return 1;"; python3 Tools/u.py shot e10 "" .5; python3 Tools/u.py shot e11 "" 2; C "$F Gloam.Elem.Burst(\"ice\",q+Vector3.up*.2f,3.4f,18,p); return 1;"; python3 Tools/u.py shot e12 "" 1
sh Tools/sheet.sh elem e1 e2 e3 e4 e5 e6 e7 e8 e9 e10 e11 e12
