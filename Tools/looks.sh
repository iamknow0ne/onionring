# menu for each class, then a staged kill for each weapon
C(){ python3 Tools/u.py cs "$1" >/dev/null; }
C 'Gloam.Inp.bot=true; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1; g.Apply(); return 1;'
for c in reaver arcanist; do C 'var g=Gloam.Game.I; g.Hub(); g.Preview("'$c'"); Gloam.Hud.I.Menu(); return 1;'; python3 Tools/u.py shot l_$c "" 1.5; done
k=0; for x in "warden knight" "reaver brute" "arcanist pilgrim" "reaver warder"; do set -- $x; k=$((k+1)); C 'var g=Gloam.Game.I; g.meta.cls="'$1'"; g.Begin(); Gloam.Hud.I.Card("",""); Gloam.Hud.I.Later(0,"",""); var e=Gloam.Enemy.Spawn("'$2'",Gloam.World.I.wicks[0]+new Vector3(2,0,-12),0,1); e.hp=e.maxHp*.5f; e.Alert(); Gloam.Bot.On(.9f); return 1;'; for i in 1 2 3 4 5 6 7 8 9 10 11 12; do sleep .6; [ "$(python3 Tools/u.py cs 'foreach(var a in Gloam.Actor.all) if(a.team==1&&a.alive&&(a.transform.position-Gloam.Player.I.transform.position).magnitude<20) return "y"; return "n";')" = n ] && break; done; python3 Tools/u.py shot k$k "" .1; done
sh Tools/sheet.sh l l_reaver l_arcanist k1 k2 k3 k4
