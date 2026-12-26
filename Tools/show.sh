C(){ python3 Tools/u.py cs "$1" >/dev/null; }
C 'Gloam.Inp.bot=true; var g=Gloam.Game.I; g.meta=new Gloam.Meta(); Gloam.Cfg.C.auto=false; Gloam.Cfg.C.resMin=Gloam.Cfg.C.resMax=1; g.Apply(); return 1;'
B(){ C 'var g=Gloam.Game.I; g.Hub(); g.meta.cls="'$1'"; g.Begin(); g.TestBoss("'$2'",12); Gloam.Player.I.maxHp=Gloam.Player.I.hp=900; Gloam.Bot.On(.9f); return 1;'; sleep 7; for i in 1 2 3 4; do python3 Tools/u.py shot h_$2$i "" .5 >/dev/null; done; }
B warden aurenoth
C 'Gloam.Game.I.boss.hp=5; return 1;'; sleep 6; python3 Tools/u.py shot h_win1 "" .1 >/dev/null; sleep 9; python3 Tools/u.py shot h_win2 "" .1 >/dev/null
B arcanist ysolde
sh Tools/sheet.sh h h_aurenoth1 h_aurenoth2 h_aurenoth3 h_aurenoth4 h_win1 h_win2 h_ysolde1 h_ysolde2 h_ysolde3 h_ysolde4
