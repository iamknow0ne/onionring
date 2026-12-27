# snowfx.sh <out>: a roll, two blows into the ground, a body that falls, a blast and a horse, all on open snow; what each leaves
O=$1; C(){ python3 Tools/u.py cs "$1" | grep -v "^1$"; }; S(){ python3 Tools/u.py shot $1 "" ${2:-.2} | tail -1; }
C 'Gloam.Bot.Off(); Gloam.Inp.bot=true; Gloam.Inp.botDown.Clear(); Gloam.Inp.botHeld.Clear(); var g=Gloam.Game.I; if(g.mode!="run"){ g.meta=new Gloam.Meta(); g.Begin(); Gloam.Scenes.Stop(); } Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1f; g.Apply(); foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; Gloam.Sky.I.hour=g.hour=9f; g.Warp(new Vector3(100,0,300)); foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ Gloam.Actor.all.Remove(a); GameObject.Destroy(a.gameObject); } Gloam.Player.I.yaw=90; Gloam.Cam.I.Snap(90); AudioListener.volume=.02f; Gloam.Warm_.Look(0); return 1;'; sleep 2.5
C 'Gloam.Game.fast=.3f; Gloam.Inp.botMove=new Vector2(0,1); Gloam.Inp.botDown.Add("dodge"); return 1;'; sleep .5; C 'Gloam.Inp.botDown.Clear(); return 1;'; S sf0 .4; sleep 2; C 'Gloam.Inp.botMove=Vector2.zero; return 1;'; sleep 1
C 'var p=Gloam.Player.I.transform.position; Gloam.Warm_.p0=p; Gloam.Warm_.At(p-Vector3.right*2.2f,new Vector3(-1.2f,1.7f,-2.2f)); return 1;'; S sf1 1.2
C 'Gloam.Warm_.Look(0); Gloam.Inp.botDown.Add("heavy"); return 1;'; sleep .6; C 'Gloam.Inp.botDown.Clear(); return 1;'; S sf2 1.2; sleep 3; C 'Gloam.Inp.botDown.Add("heavy"); return 1;'; sleep .5; C 'Gloam.Inp.botDown.Clear(); return 1;'; sleep 4
C 'var p=Gloam.Player.I.transform.position; Gloam.Warm_.At(p+Vector3.right*1.4f,new Vector3(.6f,1.6f,-2f)); return 1;'; S sf3 1.2
C 'Gloam.Warm_.Look(0); var p=Gloam.Player.I.transform.position; var e=Gloam.Enemy.Spawn("knight",p+new Vector3(4,0,0),270,1); e.Hurt(new Gloam.Hit{src=Gloam.Player.I,dmg=9999,p=e.Center,dir=new Vector3(1,.2f,.2f).normalized,heavy=true}); return 1;'; sleep 6
C 'var p=Gloam.Player.I.transform.position; Gloam.Warm_.At(p+Vector3.right*4.6f,new Vector3(-.8f,2.3f,-2.6f)); return 1;'; S sf4 1.2
C 'Gloam.Warm_.Look(0); var p=Gloam.Player.I.transform.position+new Vector3(-7,0,1); p.y=Gloam.World.I.H(p.x,p.z); Gloam.Fx.Slam(p,3f); return 1;'; C 'Gloam.Warm_.At(Gloam.Player.I.transform.position+new Vector3(-7,0,1),new Vector3(2.4f,2.6f,-3.4f)); return 1;'; S sf5 .1; S sf6 3
C 'Gloam.Warm_.Look(0); Gloam.Game.fast=1; Gloam.Inp.bot=true; return "cake "+Gloam.Player.I.cake;'
Tools/.venv/bin/python - $O <<'P'
import cv2,numpy as np,sys,os
I=[cv2.resize(cv2.imread(f"Captures/sf{i}.jpg"),(960,540)) for i in range(7) if os.path.exists(f"Captures/sf{i}.jpg")]
if len(I)%2: I.append(I[0]*0)
cv2.imwrite(f"Captures/{sys.argv[1]}.jpg",np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]),[1,86])
P
