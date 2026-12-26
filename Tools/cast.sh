# cast.sh <out>: every character side by side, for judging materials (game must be playing, at the hub)
python3 Tools/u.py cs 'foreach(var c in UnityEngine.Object.FindObjectsByType<Canvas>()) c.enabled=false; Gloam.Inp.bot=true; Gloam.Dbg.clock=true; Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1f; Gloam.Game.I.Apply(); return 1;' | grep -v "^1$"
S(){ sh Tools/studio.sh "$1" "0.1f,1.45f,-440.4f" 2.2 180; python3 Tools/u.py shot $2 "" 2.5 | tail -n +2; }
S '"pilgrim0","pilgrim1","pilgrim2","husk"' st1; S '"knight0","knight1","archer","caster"' st2; S '"warden","reaver","arcanist","mutant2"' st3; S '"gorrund","ysolde","aurenoth","mutant3"' st4; sh Tools/sheet.sh $1 st1 st2 st3 st4
