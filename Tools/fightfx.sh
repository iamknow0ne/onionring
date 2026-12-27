# fightfx.sh <out> "x,z" <hour>: fight three men on open ground with the bot, then look at the field from above and at one of the dead
O=$1; P=$2; C(){ python3 Tools/u.py cs "$1" | grep -v "^1$"; }; S(){ python3 Tools/u.py shot $1 "" ${2:-.2} | tail -1; }
C "Gloam.Bot.Off(); Gloam.Inp.bot=true; Gloam.Inp.botDown.Clear(); Gloam.Inp.botHeld.Clear(); var g=Gloam.Game.I; if(g.mode!=\"run\"){ g.meta=new Gloam.Meta(); g.Begin(); Gloam.Scenes.Stop(); } Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1f; g.Apply(); foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; Gloam.Sky.I.hour=g.hour=${3}f; g.Warp(new Vector3(${P%,*}f,0,${P#*,}f)); foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ Gloam.Actor.all.Remove(a); GameObject.Destroy(a.gameObject); } Gloam.Player.I.yaw=90; Gloam.Cam.I.Snap(90); AudioListener.volume=.02f; Gloam.Warm_.Look(0); return 1;"; sleep 2
C 'var p=Gloam.Player.I.transform.position; Gloam.Warm_.p0=p; for(int i=0;i<3;i++) Gloam.Enemy.Spawn(i==0?"knight":"husk",p+new Vector3(6,0,i*2-2),270,1); Gloam.Game.fast=.5f; Gloam.Bot.On(.9f); return 1;'; for i in 0 1 2 3; do S ff$i 3; done; sleep 12
C 'Gloam.Bot.Off(); Gloam.Inp.bot=true; Gloam.Inp.botMove=Vector2.zero; var p=Gloam.Player.I.transform.position; Gloam.Warm_.At(p,new Vector3(-3.5f,4.5f,-4.5f)); return 1;'; S ff4 1
C 'Gloam.Corpse b=null; foreach(var c in UnityEngine.Object.FindObjectsByType<Gloam.Corpse>()) if(c.rbs.Length>0&&c.rbs[0]) b=c; if(!b) return "no corpse"; Gloam.Warm_.At(b.rbs[0].position,new Vector3(-1.2f,1.6f,-1.6f)); return 1;'; S ff5 1
C 'Gloam.Warm_.Look(0); Gloam.Game.fast=1; return 1;'
Tools/.venv/bin/python - $O <<'P'
import cv2,numpy as np,sys
I=[cv2.resize(cv2.imread(f"Captures/ff{i}.jpg"),(960,540)) for i in range(6)]
cv2.imwrite(f"Captures/{sys.argv[1]}.jpg",np.vstack([np.hstack(I[i:i+2]) for i in range(0,6,2)]),[1,86])
P
