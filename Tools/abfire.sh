# abfire.sh: frame time with thirty fires in view, with and without the flame cards, turn about (editor, playing)
F(){ python3 Tools/u.py cs 'return Time.frameCount+" "+Time.realtimeSinceStartup;' | head -1; }
R(){ A=($(F)); sleep 6; B=($(F)); python3 -c "print('$1 %.1f ms'%(1000*(${B[1]}-${A[1]})/(${B[0]}-${A[0]})))"; }
C(){ python3 Tools/u.py cs "$1" >/dev/null; }
C 'Gloam.Bot.Off(); Gloam.Inp.bot=true; var g=Gloam.Game.I; if(g.mode!="run"){ g.meta=new Gloam.Meta(); g.Begin(); Gloam.Scenes.Stop(); } Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=.6f; g.Apply(); g.Warp(new Vector3(20,0,-428)); Gloam.Player.I.yaw=60; Gloam.Cam.I.Snap(60); return 1;'; sleep 3
C 'var p=Gloam.Player.I; for(int i=0;i<30;i++) Gloam.Blaze.Light(Gloam.World.I.G(p.transform.position+Quaternion.Euler(0,60+UnityEngine.Random.Range(-35f,35f),0)*Vector3.forward*UnityEngine.Random.Range(4f,14f)),1f,200); return 1;'; sleep 1
for i in 1 2 3 4; do C 'Gloam.Flames.Show=true; return 1;'; R flames; C 'Gloam.Flames.Show=false; return 1;'; R bare; done; C 'Gloam.Flames.Show=true; return 1;'; python3 Tools/u.py cs 'return "cards "+Gloam.Flames.Count;'; python3 Tools/u.py shot x_heavy "" .5
