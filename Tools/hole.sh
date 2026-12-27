C(){ python3 Tools/u.py cs "$1" | grep -v "^1$"; }
C 'Gloam.Bot.Off(); Gloam.Inp.bot=true; Gloam.Inp.botMove=Vector2.zero; var g=Gloam.Game.I; if(g.mode!="run"){ g.meta=new Gloam.Meta(); g.Begin(); Gloam.Scenes.Stop(); } foreach(var a in Gloam.Actor.all.ToArray()) if(a.team!=0){ Gloam.Actor.all.Remove(a); GameObject.Destroy(a.gameObject); } Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Sky.I.hour=g.hour=11; g.Warp(new Vector3(270,0,150)); AudioListener.volume=.02f; foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; return 1;'; sleep 3
C 'var p=Gloam.Player.I.transform.position+new Vector3(0,0,4); Gloam.Warm_.p0=p; Gloam.Warm_.At(p,new Vector3(1.5f,2.2f,-2.9f)); Gloam.Game.fast=.4f; Gloam.Lake.Smash(p,2.4f); return "holes "+Gloam.Lake.Holes;'
python3 Tools/u.py shot ho0 "" .1 | tail -1; python3 Tools/u.py shot ho1 "" 2 | tail -1; python3 Tools/u.py shot ho2 "Gloam.Game.fast=1; return 1;" 5 | tail -1
C 'Gloam.Warm_.Look(0); Gloam.Lake.Smash(Gloam.Player.I.transform.position,2.6f); return 1;'; sleep .4; C 'return "falling y "+Gloam.Player.I.transform.position.y+" lake "+Gloam.World.I.lakeY+" holes "+Gloam.Lake.Holes;'; python3 Tools/u.py shot ho3 "" .1 | tail -1; C 'return "after y "+Gloam.Player.I.transform.position+" holes "+Gloam.Lake.Holes+" soak "+Gloam.Player.I.soak;'
Tools/.venv/bin/python - $1 <<'P'
import cv2,numpy as np,sys
I=[cv2.resize(cv2.imread(f"Captures/ho{i}.jpg"),(960,540)) for i in range(4)]; cv2.imwrite(f"Captures/{sys.argv[1]}.jpg",np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]),[1,88])
P
