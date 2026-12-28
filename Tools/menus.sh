# menus.sh [name...]: a picture of every menu page (editor, throwaway save). Run through Tools/cycle.sh
cd "$(dirname "$0")/.."; R='var f=System.Reflection.BindingFlags.NonPublic|System.Reflection.BindingFlags.Instance; var g=Gloam.Game.I; var p=Gloam.Player.I; var h=Gloam.Hud.I; System.Action<string,object[]> M=(n,a)=>h.GetType().GetMethod(n,f).Invoke(h,a);'
C(){ python3 Tools/u.py cs "$R $1"; }; S(){ python3 Tools/u.py shot $1 "" ${2:-1} >/dev/null; echo $1; }; W="${*:-title main mainrun ask select dark keep credits pause set vow end}"
for w in $W; do case $w in
 title) C 'Gloam.Inp.bot=true; Gloam.Hud.At="title"; M("Title_",null); return 1;'; S m_title 6;;
 main) C 'g.meta.hasRun=false; g.meta.stars=7; M("Main_",new object[]{null}); return 1;'; S m_main 3;;
 mainrun) C 'g.meta.hasRun=true; g.meta.run=new Gloam.RunSave{cls="hound",day=2,level=9,hour=13.4f,shards=11,flasks=3,vows=new[]{"might","wind"},vn=new[]{1,1},wp="twin:1::1|axe:0::0"}; M("Main_",new object[]{null}); return 1;'; S m_mainrun 2;;
 ask) C 'M("Main_",new object[]{"New expedition"}); foreach(var b in h.GetComponentsInChildren<UnityEngine.UI.Button>()) if(b.GetComponentInChildren<UnityEngine.UI.Text>()&&b.GetComponentInChildren<UnityEngine.UI.Text>().text.StartsWith("New")){ b.onClick.Invoke(); break; } return 1;'; S m_ask 1.5;;
 select) C 'M("Select_",null); return 1;'; S m_select 5;;
 dark) C 'M("Dark_",null); return 1;'; S m_dark 1.5;;
 keep) C 'g.meta.echo=2; g.meta.hp=2; M("Keep_",new object[]{null}); return 1;'; S m_keep 1.5;;
 credits) C 'M("Credits_",null); return 1;'; S m_credits 1.5;;
 pause) C 'Gloam.Cfg.C.tutDone=true; g.Begin(false); return 1;'; sleep 6; C 'if(Gloam.Scenes.On) Gloam.Scenes.Stop(); p.vow["might"]=2; p.vow["wind"]=1; g.Pause(true); return 1;'; S m_pause 1.5;;
 set) C 'h.Opt(false,0); return 1;'; S m_set 1.2;;
 vow) C 'g.Pause(false); g.Hold(true); h.Vows(new System.Collections.Generic.List<Gloam.VowDef>{Gloam.VowDef.All[0],Gloam.VowDef.All[3],Gloam.VowDef.All[5]},false,v=>{}); return 1;'; S m_vow 1.2;;
 kit*) i=${w#kit}; C "Gloam.Cfg.C.tutDone=true; if(g.mode!=\"run\"&&g.mode!=\"pause\"){ g.Begin(false); Gloam.Scenes.Stop(); } p=Gloam.Player.I; if(p.gbag.Count<6) foreach(var q in new[]{\"h_scale\",\"c_bone\",\"h_gilt\",\"c_gilt\",\"g_scale\",\"l_bone\",\"h_bone\"}) p.gbag.Add(Gloam.Gear.Of(new System.Random(q.Length+q[0]),q,1+q[2]%4)); foreach(var q in Gloam.SpellDef.All) p.Learn(q.id); h.KitAt($i,null,false); return 1;"; S m_kit$i 1.6;;
 shop) C 'var ms=UnityEngine.Object.FindObjectsByType<Gloam.Merchant>(); if(ms.Length==0) return "no merchant"; h.Shop(ms[0]); return 1;'; S m_shop 1.4;;
 wick) C 'h.Wick(g.near); return 1;'; S m_wick 1.4;;
 end) C 'h.End(false); return 1;'; S m_end 1.2;;
esac; done
