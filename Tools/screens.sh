# screens.sh: every new page, in the hub and in a run (throwaway save)
cd "$(dirname "$0")/.."; R='var f=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance; var g=Gloam.Game.I; var p=Gloam.Player.I; var h=Gloam.Hud.I;'
C(){ python3 Tools/u.py cs "$R $1"; }; S(){ python3 Tools/u.py shot $1 "" ${2:-1} >/dev/null; }
C 'var w=""; w="lvl "+p.level+" pts "+p.pts+" builds1 "+p.builds[1]+" | "+p.PackS(); return w;'
C 'Gloam.Inp.bot=true; g.meta.echo=14; Gloam.Tree.Take(System.Array.Find(Gloam.Tree.All,q=>q.id=="b1")); h.KitAt(2,"b1",false); return 1;'; S n_star 1.5
C 'h.KitAt(0,null,false); return 1;'; S n_gear 1.5
C 'h.KitAt(1,null,false); return 1;'; S n_char 1.5
C 'h.SendMessage("Shut"); p.motes=900; p.shards=9; h.Wick(g.inter.Find(q=>q.kind=="wick")); return 1;'; S n_wick 1.2
C 'h.SendMessage("Shut"); Gloam.Merchant.Make(p.transform.position+p.transform.forward*2,180,7); h.Shop(Gloam.Merchant.all[Gloam.Merchant.all.Count-1]); return 1;'; S n_shop 1.2
C 'h.SendMessage("Shut"); g.Hub(); return 1;' ; sleep 5; S n_hub 1; C 'h.KitAt(2,"b1",true); return 1;'; S n_hstar 1.5
