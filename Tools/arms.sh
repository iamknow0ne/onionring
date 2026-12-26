# arms.sh: each weapon in hand, idle and mid-swing -> Captures/arms.jpg
python3 Tools/u.py cs 'Gloam.Inp.bot=true; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); g.Begin(); Gloam.Dbg.clock=true; Gloam.Dbg.god=true; Gloam.Inp.botDown.Clear(); Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1; g.Apply(); return 1;' >/dev/null; sleep 5; L=""
for w in $1; do python3 Tools/u.py cs 'var p=Gloam.Player.I; p.wp[p.wi]=new Gloam.Wpn("'$w'",2,""); p.Dress(); Gloam.Hud.I.Slot(); return 1;' >/dev/null; python3 Tools/u.py shot a_$w "" 1.2 >/dev/null; python3 Tools/u.py cs 'Gloam.Inp.botDown.Add("light"); return 1;' >/dev/null; sleep .05; python3 Tools/u.py cs 'Gloam.Inp.botDown.Clear(); return 1;'; python3 Tools/u.py shot b_$w "" .05 >/dev/null; L="$L a_$w b_$w"; done
cd Captures; ../Tools/.venv/bin/python - $L <<'P'
import cv2,numpy as np,sys
I=[cv2.resize(cv2.imread(f+'.jpg')[250:720,300:980],(560,387)) for f in sys.argv[1:]]; cv2.imwrite('arms.jpg',np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]),[1,86])
P
