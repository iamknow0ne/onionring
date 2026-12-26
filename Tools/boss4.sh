#!/bin/bash
# boss4.sh <out>: two moments with each great foe
cd "$(dirname "$0")/.."; L=""; python3 Tools/u.py cs 'AudioListener.volume=0; Gloam.Inp.bot=true; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1; g.Apply(); return 1;' >/dev/null
for b in ${B:-vael gorrund ysolde aurenoth}; do python3 Tools/u.py cs 'var g=Gloam.Game.I; g.Hub(); g.meta.cls="warden"; g.Begin(); g.TestBoss("'$b'",12); Gloam.Player.I.maxHp=Gloam.Player.I.hp=900; Gloam.Bot.On(.9f); foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; return 1;' >/dev/null; sleep 9; for i in 1 2; do python3 Tools/u.py shot b_$b$i "" 1.6 >/dev/null; L="$L b_$b$i"; done; done
Tools/.venv/bin/python - $1 $L <<'P'
import cv2,numpy as np,sys
I=[cv2.resize(cv2.imread('Captures/%s.jpg'%f),(840,472)) for f in sys.argv[2:]]; cv2.imwrite('Captures/%s.jpg'%sys.argv[1],np.vstack([np.hstack(I[i:i+2]) for i in range(0,len(I),2)]),[1,86])
P
rm -f Captures/b_*; python3 Tools/u.py cs 'foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>(FindObjectsInactive.Include)) c.enabled=true; Gloam.Game.I.Hub(); return 1;' >/dev/null
