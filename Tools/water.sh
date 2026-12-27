# water.sh <out> "x,z" <hour> <yaw> [walk s] [held] ["C# while walking"]: wade, and look at the water from behind, from close, and from above
O=$1; P=$2; H=$3; Y=$4; T=${5:-3}; C(){ python3 Tools/u.py cs "$1" | grep -v "^1$"; }
C "Gloam.Bot.Off(); Gloam.Inp.bot=true; Gloam.Inp.botDown.Clear(); Gloam.Inp.botHeld.Clear(); var g=Gloam.Game.I; if(g.mode!=\"run\"){ g.meta=new Gloam.Meta(); g.Begin(); Gloam.Scenes.Stop(); } Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1f; g.Apply(); foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; Gloam.Sky.I.hour=g.hour=${H}f; g.Warp(new Vector3(${P%,*}f,0,${P#*,}f)); foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ Gloam.Actor.all.Remove(a); GameObject.Destroy(a.gameObject); } Gloam.Player.I.yaw=$Y; Gloam.Cam.I.Snap($Y); AudioListener.volume=.02f; Gloam.Warm_.Look(0); return 1;"; sleep 2
C "Gloam.Inp.botMove=new Vector2(0,1); ${6:+Gloam.Inp.botHeld.Add(\"$6\");} Gloam.Game.fast=.35f; return 1;"; sleep $T; C "${7:-} return 1;"; python3 Tools/u.py shot wt0 "" .1 | tail -1
C "var p=Gloam.Player.I.transform.position; var f=Quaternion.Euler(0,Gloam.Player.I.yaw,0)*Vector3.forward; var s=Vector3.Cross(Vector3.up,f); Gloam.Warm_.At(p+Vector3.up*.35f,s*1.9f-f*.4f+Vector3.up*.75f); return 1;"; python3 Tools/u.py shot wt1 "" .2 | tail -1
C "var p=Gloam.Player.I.transform.position; var f=Quaternion.Euler(0,Gloam.Player.I.yaw,0)*Vector3.forward; Gloam.Warm_.At(p-f*.6f,-f*2.4f+Vector3.up*2.2f); return 1;"; python3 Tools/u.py shot wt2 "" .2 | tail -1
C 'Gloam.Inp.botMove=Vector2.zero; Gloam.Inp.botHeld.Clear(); return 1;'; python3 Tools/u.py shot wt3 "" 1.2 | tail -1
C "Gloam.Game.fast=1; Gloam.Warm_.Look(0); return \"ripples \"+Gloam.Ripple.Count+\" on \"+Gloam.Ripple.On+\" wade \"+Gloam.Player.I.wade+\" soak \"+Gloam.Player.I.soak;"; Tools/.venv/bin/python - $O <<'P'
import cv2,numpy as np,sys
I=[cv2.resize(cv2.imread(f"Captures/wt{i}.jpg"),(960,540)) for i in range(4)]; cv2.imwrite(f"Captures/{sys.argv[1]}.jpg",np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]),[1,88])
P
