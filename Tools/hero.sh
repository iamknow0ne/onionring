# hero.sh out hour: the hero from four sides, close
cd "$(dirname "$0")/.."; O=$1; H=${2:-11}; i=0; L=""; for F in "-.9f,.35f,-1.9f|1.05f" "1.1f,.3f,1.7f|1.05f" "-.35f,.2f,-.95f|1.45f" "2.4f,.6f,.3f|.95f"; do IFS='|' read V Y <<< "$F"; python3 Tools/u.py cs "Gloam.Inp.bot=true; Gloam.Dbg.god=true; Gloam.Dbg.clock=true; foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; Gloam.Sky.I.hour=Gloam.Game.I.hour=${H}f; var p=Gloam.Player.I; if((p.transform.position-new Vector3(${P:-26,0,-431})).sqrMagnitude>60) Gloam.Game.I.Warp(new Vector3(${P:-26,0,-431})); p.yaw=0; Gloam.Warm_.At(p.transform.position+Vector3.up*$Y,new Vector3($V)); return 1;" | grep -v '^1$'; python3 Tools/u.py shot h$i "" 2.2 >/dev/null; L="$L h$i"; i=$((i+1)); done; python3 Tools/u.py cs 'Gloam.Warm_.Look(0); return 1;' >/dev/null
Tools/.venv/bin/python - $O $L <<'P'
import cv2,numpy as np,sys
I=[cv2.imread('Captures/'+f+'.jpg')[:,240:1040] for f in sys.argv[2:]]; cv2.imwrite('Captures/'+sys.argv[1]+'.jpg',np.vstack([np.hstack(I[:2]),np.hstack(I[2:])]),[1,88])
P
