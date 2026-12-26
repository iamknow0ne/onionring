# savetest.sh: load a COPY of the real save in the editor, play on, save, load again (never touches the real file)
cd "$(dirname "$0")/.."; S="$HOME/Library/Application Support/hostin/Gloamreach"; cp "$S/gloamreach.json" "$S/gloamreach-test.json"
R='var f=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance; var g=Gloam.Game.I; var p=Gloam.Player.I;'
C(){ python3 Tools/u.py cs "$R $1"; }
D='return "lvl "+p.level+" pts "+p.pts+" day "+g.day+" hour "+g.hour.ToString("0.0")+" hp "+p.hp+" motes "+p.motes+" echo "+g.meta.echo+" tree "+g.meta.tree+" load "+p.weight+"/"+p.cap+" bag "+p.gbag.Count+" | "+p.PackS();'
C 'g.Begin(true); return 1;' >/dev/null; sleep 9; C "$D"
C 'p.at[0]+=1; if(p.pts>0) p.pts--; p.gbag.Add(new Gloam.Gear("h_crow")); p.builds[1]=p.Snap(); g.Save(); return "saved";'; C "$D"
C 'g.Hub(); return "hub";'; sleep 2; C 'g.meta=new Gloam.Meta(); g.GetType().GetMethod("Load",f).Invoke(g,null); g.Begin(true); return "again";'; sleep 9; C "$D"
