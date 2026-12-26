# smash.sh out: knock down two lengths of chapel wall and watch the pieces
cd "$(dirname "$0")/.."; python3 - $1 <<'P'
import sys,time,os; sys.path.insert(0,'Tools'); import u
u.cs('if(Gloam.Game.I.mode=="hub"){ Gloam.Inp.bot=true; Gloam.Game.I.meta=new Gloam.Meta(); Gloam.Game.I.Begin(); } Gloam.Dbg.god=true; Gloam.Dbg.clock=true; Gloam.Sky.I.hour=Gloam.Game.I.hour=15f; Gloam.Game.I.Warp(new Vector3(-37,0,-238)); foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; return 1;'); time.sleep(2)
print(u.cs('''int n=0; foreach(Transform t in Gloam.World.I.props) if((t.name.StartsWith("ruin_wall")||t.name.StartsWith("ruin_broken"))&&(t.position-new Vector3(-29.2f,10,-232)).magnitude<5){ var b=t.GetComponent<Gloam.Break>(); if(b){ b.Shatter(t.position+Vector3.up*1.5f,new Vector3(4,1,0)); n++; } } Gloam.Warm_.At(new Vector3(-29.2f,11.2f,-232),new Vector3(-6,1.6f,-5)); return n;''')); time.sleep(.3)
for i,w in enumerate((.1,2.5)): os.system('python3 Tools/u.py shot br%d "" %f >/dev/null'%(i,w))
u.cs('Gloam.Warm_.Look(0); return 1;')
P
Tools/.venv/bin/python -c "
import cv2,numpy as np
cv2.imwrite('Captures/$1.jpg',np.hstack([cv2.resize(cv2.imread('Captures/%s.jpg'%i),(1100,619)) for i in ('br0','br1')]))"
